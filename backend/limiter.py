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


def reader_key(request: Request) -> str:
    auth = request.headers.get("authorization", "")
    if auth.lower().startswith("bearer "):
        subject = _subject(auth[7:])
        if subject:
            return f"user:{subject}"
    forwarded = request.headers.get("x-forwarded-for", "")
    if forwarded:
        # The RIGHTMOST entry: the one Render's proxy appended. The leftmost
        # is whatever the client chose to send.
        return f"ip:{forwarded.split(',')[-1].strip()}"
    return f"ip:{request.client.host if request.client else 'unknown'}"


limiter = Limiter(key_func=reader_key)
