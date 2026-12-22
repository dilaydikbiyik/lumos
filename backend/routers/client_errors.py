"""
Crashes that happen in the reader's browser.

The backend has had Sentry wired for a while; the frontend never did, so a
React crash — the kind that replaces the whole screen with an error boundary —
left no trace anywhere but that reader's own console. The todo said to set
SENTRY_DSN "on Render and Vercel (the code is already wired)", and the Vercel
half of that was not true: setting it there would have been a no-op while
looking like coverage.

Reported THROUGH the backend rather than by adding a Sentry SDK to the client.
The bundle is already 359 KB and the backend is already instrumented, so a
second SDK would buy duplicate machinery at a real download cost for every
reader. It also means a crash report goes to an origin this app controls
rather than straight to a third party from the reader's browser.

DELIBERATELY THIN. No cookies, no local storage, no form contents — a crash
in this app happens on screens holding income, debts and holdings, and a
stack trace is quite enough to fix a bug without carrying any of that.
"""

import hashlib
import logging
import re
import secrets

from fastapi import APIRouter, Request
from pydantic import BaseModel, Field

from backend.limiter import ip_key, limiter

logger = logging.getLogger("lumos.client")

router = APIRouter()

# Ephemeral per-process salt so logged client IP hashes correlate bursts within
# a deployment without persisting raw IP addresses or creating cross-restart
# tracking identifiers.
_IP_HASH_SALT = secrets.token_hex(16)

_EMAIL_RE = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
_JWT_RE = re.compile(r"eyJ[A-Za-z0-9_-]{8,}\.[A-Za-z0-9_-]{8,}\.[A-Za-z0-9_-]*")
_BEARER_RE = re.compile(r"(?i)\bBearer\s+[A-Za-z0-9._~+/=-]{8,}")
_KEY_RE = re.compile(r"\b(?:sk|pk)_(?:live|test)_[A-Za-z0-9_-]{8,}\b")


class ClientError(BaseModel):
    message: str = Field(min_length=1, max_length=500)
    # Truncated rather than rejected: a stack that arrives shortened is still
    # the line that crashed, and refusing it would lose the only report.
    stack: str = Field(default="", max_length=4000)
    # Where it happened, so a crash on one screen is not chased across all of
    # them. Path only — query strings and fragments are stripped server-side.
    path: str = Field(default="", max_length=200)
    component: str = Field(default="", max_length=200)


def _sanitize(value: str) -> str:
    """Collapse newlines/control chars and redact emails/tokens before logging."""
    single = " ".join(value.replace("\r", " ").replace("\n", " ").split())
    single = _JWT_RE.sub("[redacted-jwt]", single)
    single = _BEARER_RE.sub("Bearer [redacted]", single)
    single = _KEY_RE.sub("[redacted-key]", single)
    single = _EMAIL_RE.sub("[redacted-email]", single)
    return single


def _clean_path(value: str) -> str:
    bare = value.split("?", 1)[0].split("#", 1)[0]
    return _sanitize(bare)


def _client_ip_hash(request: Request) -> str:
    raw = ip_key(request)
    return hashlib.sha256(f"{_IP_HASH_SALT}:{raw}".encode()).hexdigest()[:12]


@router.post("", status_code=204)
@limiter.limit("5/minute")
async def report_client_error(
    request: Request,
    body: ClientError,
):
    """
    Record a crash the error boundary caught (signed-in or anonymous).

    Accepts unauthenticated reports so crashes on public routes (/, /privacy,
    /terms) or before Clerk initializes are still visible. Keyed strictly by
    proxy-aware client IP (see backend/limiter.py _IP_ONLY_PREFIXES) at
    5/minute, scrubs tokens/emails/query strings, hashes client IP before
    logging, and returns empty 204 so no error detail echoes back.
    """
    logger.error(
        "client crash on %s [%s] ip_hash=%s: %s | stack=%s",
        _clean_path(body.path) or "?",
        _sanitize(body.component) or "?",
        _client_ip_hash(request),
        _sanitize(body.message),
        _sanitize(body.stack),
    )
    return None
