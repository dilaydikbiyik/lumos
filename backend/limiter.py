"""
Rate limiting, per READER.

It was keyed by the connecting address, and behind Render's proxy that is
the proxy: every reader shared one bucket, so about ten active people on a
10/minute endpoint locked each other out. The key is the signed-in account
(the token's subject, read without verifying — verification happens in the
route, and a forged subject only chooses which bucket a request that will
be rejected anyway counts against). Unauthenticated calls fall back to the
forwarded client address.
"""
import base64
import json

from slowapi import Limiter
from starlette.requests import Request


def _subject(token: str) -> str | None:
    try:
        parts = token.split(".")
        if len(parts) != 3 or len(parts[1]) > 4096:
            return None
        payload = parts[1]
        payload += "=" * (-len(payload) % 4)
        sub = json.loads(base64.urlsafe_b64decode(payload)).get("sub")
        if isinstance(sub, str) and 1 <= len(sub) <= 128:
            return sub
        return None
    except Exception:
        return None


# Unauthenticated / shared-secret paths where an Authorization header is NOT a
# verified Clerk JWT (e.g. RevenueCat webhook auth, cron secret, public error
# beacon). Keying by an unverified JWT `sub` on these paths would let an
# attacker forge a fresh random `sub` per request and bypass rate limits.
_IP_ONLY_PREFIXES = (
    "/billing/webhook/",
    "/api/v1/billing/webhook/",
    "/push/market-sweep",
    "/api/v1/push/market-sweep",
    "/client-errors",
    "/api/v1/client-errors",
    "/health",
    "/api/v1/health",
)


def ip_key(request: Request) -> str:
    forwarded = request.headers.get("x-forwarded-for", "")
    if forwarded:
        # The RIGHTMOST entry: the one Render's proxy appended. The leftmost
        # is whatever the client chose to send.
        return f"ip:{forwarded.split(',')[-1].strip()}"
    return f"ip:{request.client.host if request.client else 'unknown'}"


def reader_key(request: Request) -> str:
    url = getattr(request, "url", None)
    path = (getattr(url, "path", None) or "")
    if any(path.startswith(prefix) for prefix in _IP_ONLY_PREFIXES):
        return ip_key(request)
    auth = request.headers.get("authorization", "")
    if auth.lower().startswith("bearer "):
        subject = _subject(auth[7:])
        if subject:
            return f"user:{subject}"
    return ip_key(request)


limiter = Limiter(key_func=reader_key)
