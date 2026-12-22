"""
Request language — read once, threaded everywhere the backend speaks.

The device's UI language arrives as X-Lumos-Lang (set by the frontend's API
interceptor). Anything unknown or absent falls back to Turkish, the reference
locale, so an old client keeps behaving exactly as before.
"""

from contextvars import ContextVar

from fastapi import Request

SUPPORTED = {"tr", "en", "de"}

# The request's language, for the few places that need it without being able
# to declare a dependency — chiefly user creation, which happens inside the
# repository layer on whichever endpoint the new account happens to hit first.
language_var: ContextVar[str] = ContextVar("request_language", default="tr")


def _parse_lang(raw: str | None) -> str:
    lang = (raw or "tr").lower()[:5]
    return lang if lang in SUPPORTED else "tr"


class LanguageMiddleware:
    """Pure ASGI middleware — sets the request language ContextVar without
    BaseHTTPMiddleware's per-request task-group overhead."""

    def __init__(self, app):
        self.app = app

    async def __call__(self, scope, receive, send):
        if scope["type"] != "http":
            return await self.app(scope, receive, send)
        raw = None
        for name, value in scope.get("headers") or ():
            if name.lower() == b"x-lumos-lang":
                raw = value.decode("latin-1", errors="ignore")
                break
        token = language_var.set(_parse_lang(raw))
        try:
            await self.app(scope, receive, send)
        finally:
            language_var.reset(token)


def get_language(request: Request) -> str:
    return _parse_lang(request.headers.get("X-Lumos-Lang"))


# Same reader, spelled as a dependency: `lang: str = Depends(language)` keeps
# routers from having to take a Request just to learn what to speak.
language = get_language


def current_language() -> str:
    """The language of the request being handled, or the default outside one."""
    return language_var.get()
