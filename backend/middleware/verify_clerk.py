"""
Clerk session tokens, verified on every authenticated request.

PyJWT against Clerk's published keys (JWKS), RS256 only — a token signed with
any other algorithm, or with a key that is not in the set, is refused before
its claims are read. python-jose did this job until 2026-11-25; it is
unmaintained and one of its advisories has no fixed release.

Two properties beyond "the signature is valid":

  * The keys are fetched at most once an hour, and a failed verification
    triggers a refetch (a key may have rotated) only if the last fetch is at
    least a minute old. Refetching on every failure let anyone with a forged
    token make this server call Clerk on every request.
  * The reason a token failed is logged, never returned: the response says
    only that verification failed.
"""
import asyncio
import logging
import time
from typing import Any, Optional

import httpx
import jwt
from fastapi import HTTPException, Request
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from jwt import PyJWK, PyJWKSet

from backend.config import settings

logger = logging.getLogger("lumos.verify_clerk")

_security = HTTPBearer(auto_error=False)

# CLERK_JWT_ISSUER is already the full JWKS URL
_JWKS_URL = settings.CLERK_JWT_ISSUER

_JWKS_TTL_SECONDS = 3600
_JWKS_MIN_REFETCH_SECONDS = 60
_jwks_cache: dict | None = None
_jwks_keyset_cache: PyJWKSet | None = None
_jwks_fetched_at: float = 0.0
_jwks_lock: asyncio.Lock | None = None
_jwks_lock_loop: asyncio.AbstractEventLoop | None = None


def _get_lock() -> asyncio.Lock:
    """One asyncio.Lock per running event loop (safe across pytest's asyncio.run calls)."""
    global _jwks_lock, _jwks_lock_loop
    loop = asyncio.get_running_loop()
    if _jwks_lock is None or _jwks_lock_loop is not loop:
        _jwks_lock = asyncio.Lock()
        _jwks_lock_loop = loop
    return _jwks_lock


async def _get_jwks(force: bool = False) -> dict:
    global _jwks_cache, _jwks_keyset_cache, _jwks_fetched_at
    now = time.monotonic()
    cached = _jwks_cache
    if cached is not None:
        fresh = now - _jwks_fetched_at < _JWKS_TTL_SECONDS
        recently = now - _jwks_fetched_at < _JWKS_MIN_REFETCH_SECONDS
        if (fresh and not force) or (force and recently):
            return cached

    async with _get_lock():
        now = time.monotonic()
        cached = _jwks_cache
        if cached is not None:
            fresh = now - _jwks_fetched_at < _JWKS_TTL_SECONDS
            recently = now - _jwks_fetched_at < _JWKS_MIN_REFETCH_SECONDS
            if (fresh and not force) or (force and recently):
                return cached
        url = settings.CLERK_JWT_ISSUER or _JWKS_URL
        try:
            async with httpx.AsyncClient() as client:
                r = await client.get(url, timeout=5)
                r.raise_for_status()
                data: dict = r.json()
        except httpx.HTTPError as exc:
            logger.warning("JWKS fetch failed (%s)", type(exc).__name__)
            if _jwks_cache is not None:
                return _jwks_cache
            raise HTTPException(status_code=503, detail="Authentication service unavailable")
        _jwks_cache = data
        _jwks_keyset_cache = None
        _jwks_fetched_at = now
        return data


def _keyset_for(jwks: dict) -> PyJWKSet:
    global _jwks_keyset_cache
    if jwks is _jwks_cache and _jwks_keyset_cache is not None:
        return _jwks_keyset_cache
    parsed = PyJWKSet.from_dict(jwks)
    if jwks is _jwks_cache:
        _jwks_keyset_cache = parsed
    return parsed


def _expected_issuer() -> Optional[str]:
    """Derive the expected Clerk `iss` claim from the JWKS URL."""
    url = (settings.CLERK_JWT_ISSUER or _JWKS_URL or "").strip()
    suffix = "/.well-known/jwks.json"
    if url.endswith(suffix):
        return url[: -len(suffix)].rstrip("/")
    return None


def _allowed_azp_origins() -> set[str]:
    origins = {"capacitor://localhost", "https://localhost"}
    origins.update(settings.allowed_web_origins())
    return origins


def _decode(token: str, jwks: dict) -> dict:
    """Verify `token` against the key its header names. RS256 only."""
    kid = jwt.get_unverified_header(token).get("kid")
    if not isinstance(kid, str) or not kid:
        raise jwt.InvalidTokenError("missing signing key id")
    key: Optional[PyJWK] = None
    for candidate in _keyset_for(jwks).keys:
        if candidate.key_id == kid:
            key = candidate
            break
    if key is None:
        raise jwt.InvalidTokenError("no matching signing key")

    expected_iss = _expected_issuer()
    is_prod = settings.APP_ENV == "production"
    require_claims = ["exp", "sub", "iss"] if (is_prod and expected_iss) else ["exp", "sub"]
    decode_options: Any = {"verify_aud": False, "require": require_claims}

    if expected_iss and is_prod:
        payload = jwt.decode(
            token, key.key, algorithms=["RS256"],
            issuer=expected_iss, options=decode_options,
        )
    else:
        payload = jwt.decode(
            token, key.key, algorithms=["RS256"],
            options=decode_options,
        )

    # Even outside production, if a token carries an `iss` claim and we know
    # the configured issuer, reject a mismatched issuer.
    if expected_iss and "iss" in payload:
        if str(payload["iss"]).rstrip("/") != expected_iss:
            raise jwt.InvalidIssuerError("issuer mismatch")

    # In production, if Clerk includes `azp` (authorized party / origin), ensure
    # the token was minted for one of our own web or native origins.
    if is_prod and "azp" in payload and payload["azp"]:
        azp = str(payload["azp"]).rstrip("/")
        if azp not in _allowed_azp_origins():
            raise jwt.InvalidTokenError("unauthorized party (azp)")

    return payload


async def get_current_user(request: Request) -> str:
    """
    FastAPI dependency.
    Verifies the Clerk JWT from the Authorization header.
    Returns the Clerk user_id (sub claim) on success.
    Raises HTTP 401 on failure.
    """
    credentials: Optional[HTTPAuthorizationCredentials] = await _security(request)

    if not credentials:
        raise HTTPException(status_code=401, detail="Missing authentication token")

    token = credentials.credentials
    if not token or len(token) > 8192:
        raise HTTPException(status_code=401, detail="Token verification failed")

    try:
        try:
            payload = _decode(token, await _get_jwks())
        except jwt.ExpiredSignatureError:
            # An expired token will still be expired after a JWKS refresh;
            # reject immediately without hitting Clerk.
            raise
        except jwt.InvalidTokenError as exc:
            # The signing key may have rotated since we cached the JWKS —
            # refresh (at most once a minute) before rejecting. Log the reason
            # only: the token itself must never reach a log stream.
            logger.info("jwt verification failed (%s) — retrying with fresh JWKS", type(exc).__name__)
            payload = _decode(token, await _get_jwks(force=True))
        user_id = payload.get("sub")
        if not isinstance(user_id, str) or not user_id:
            raise HTTPException(status_code=401, detail="Invalid token payload")
        return user_id
    except jwt.InvalidTokenError as exc:
        logger.info("jwt rejected (%s)", type(exc).__name__)
        raise HTTPException(status_code=401, detail="Token verification failed")
