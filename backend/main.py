from contextlib import asynccontextmanager
from enum import Enum
from typing import Callable, cast

from fastapi import APIRouter, FastAPI, Request, Response
from fastapi.middleware.cors import CORSMiddleware
from slowapi.errors import RateLimitExceeded


from backend.config import settings
from backend.limiter import limiter

# Error monitoring — activates only when SENTRY_DSN is configured; a fresh
# clone without an account runs exactly as before.
if settings.SENTRY_DSN:
    import sentry_sdk

    sentry_sdk.init(
        dsn=settings.SENTRY_DSN,
        environment=settings.APP_ENV,
        traces_sample_rate=0.1,
        send_default_pii=False,  # never ship user content to a third party
    )
from backend.middleware.error_handler import UnhandledErrorMiddleware, register_error_handlers
from backend.middleware.language import LanguageMiddleware
from backend.middleware.request_id import RequestIDMiddleware
from backend.routers import (admin, backtest, billing, chat, client_errors, coach, feedback,
                             health, holdings, news, planning, practice, profile,
                             push, recommend, stocks, users)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Startup / shutdown lifecycle.

    Schema is owned by Alembic — run `alembic upgrade head` before starting
    (the Dockerfile CMD does this automatically).
    """
    # Admin bootstrap: promote any IDs listed in ADMIN_CLERK_IDS to admin.
    # Safe to run on every start (idempotent — won't downgrade existing admins).
    if settings.ADMIN_CLERK_IDS:
        import logging
        from backend.db.database import AsyncSessionLocal
        from backend.repositories import user_repository

        _log = logging.getLogger("lumos.startup")
        ids = [uid.strip() for uid in settings.ADMIN_CLERK_IDS.split(",") if uid.strip()]
        async with AsyncSessionLocal() as db:
            for clerk_id in ids:
                try:
                    user = await user_repository.get_or_create(db, clerk_id)
                    if user.role != "admin":
                        user.role = "admin"
                        await db.flush()
                        _log.info("Admin promoted: %s", clerk_id)
                    await db.commit()
                except Exception as exc:
                    _log.warning("Admin bootstrap failed for %s: %s", clerk_id, exc)
                    await db.rollback()

    # Warm the daily news digest in the background. Building it costs an RSS
    # fetch plus an LLM call — around 15 seconds — and the cache is wiped by
    # every deploy because Render's disk is ephemeral. Without this, the first
    # visitor after each deploy pays that entire cost while staring at a
    # dashboard that looks broken. Fire-and-forget: never blocks startup, and
    # a failure just means the first reader warms it the old way.
    # Production only: the warm exists to protect the first real visitor after
    # a deploy. In tests and local dev there is no such visitor, and firing it
    # everywhere spent a live LLM call on every app start — including inside
    # CI, where it also broke a test that asserts the model is never called.
    # Drop expired rows from the durable cache. They are dead weight the
    # moment they expire, and nothing else removes them — without this the
    # table grows for the life of the deployment. Cheap (one indexed DELETE),
    # synchronous-but-fast, and a failure is logged rather than fatal.
    try:
        import asyncio as _sweep_asyncio
        from backend.services import cache_store

        def _do_sweep():
            if cache_store.is_enabled():
                return cache_store.sweep()
            return None

        removed = await _sweep_asyncio.to_thread(_do_sweep)
        if removed is not None:
            import logging as _sweep_logging

            _sweep_logging.getLogger("lumos.startup").info(
                "durable cache: swept %s expired rows", removed)
    except Exception as exc:  # never let cache maintenance stop the app booting
        import logging as _sweep_err_log

        _sweep_err_log.getLogger("lumos.startup").warning(
            "durable cache sweep failed (%s)", type(exc).__name__
        )

    import asyncio as _asyncio
    import logging as _logging

    warm_task = None
    housing_task = None
    if settings.APP_ENV == "production":
        _warm_log = _logging.getLogger("lumos.startup")

        async def _warm_news_digest():
            from backend.services.news_service import get_daily_digest

            # Only the default market and language are warmed. The digest is
            # now cached per path x market x language, and warming all 27
            # combinations would mean 27 AI calls on every cold start to save
            # a handful of readers a few seconds.
            for path in ("hybrid", "stocks", "real_estate"):
                try:
                    await _asyncio.to_thread(get_daily_digest, path, "TR", "tr")
                    _warm_log.info("News digest warmed: %s", path)
                except Exception as exc:
                    _warm_log.warning("News digest warm failed (%s): %s", path, type(exc).__name__)

        async def _warm_housing_indices():
            """
            Warm EVERY market's regional table, not just one.

            This used to warm the US alone, because 51 FRED series is the
            most obviously expensive case. But the complaint from the app was
            that the area table loads late "in the markets" — plural — and
            Türkiye's 81 provinces and Germany's Bundesbank segments are
            fetched on the request path exactly the same way. Measured cold:
            TR 1.8s, DE 4.2s, and that is before a sleeping free instance has
            finished waking up.

            Driven by each pack's DECLARED regional source, so a new market
            is warmed by existing. Failures are per-market and logged: one
            source being down must not cost the others their warm.
            """
            from backend.markets import MARKET_PACKS
            from backend.services.province_intelligence import rank_provinces

            for code, pack in MARKET_PACKS.items():
                if pack.regional_housing_source == "none":
                    continue
                try:
                    result = await _asyncio.to_thread(
                        rank_provinces, 3, code, "en"
                    )
                    _warm_log.info(
                        "regional table warmed: %s (%d areas, source=%s)",
                        code, len(result.get("provinces") or []),
                        pack.regional_housing_source,
                    )
                except Exception as exc:
                    _warm_log.warning("regional warm failed for %s: %s",
                                      code, type(exc).__name__)

        warm_task = _asyncio.create_task(_warm_news_digest())
        housing_task = _asyncio.create_task(_warm_housing_indices())

    yield

    pending = [task for task in (warm_task, housing_task) if task is not None]
    for task in pending:
        task.cancel()
    if pending:
        await _asyncio.gather(*pending, return_exceptions=True)


_is_prod = settings.APP_ENV == "production"

app = FastAPI(
    title="Lumos — Smart Investment Assistant",
    description="AI-powered portfolio recommendation API",
    version="1.0.0",
    lifespan=lifespan,
    docs_url=None if _is_prod else "/docs",
    redoc_url=None if _is_prod else "/redoc",
    openapi_url=None if _is_prod else "/openapi.json",
)


MAX_REQUEST_BODY_BYTES = 512 * 1024  # 512 KB — fits max 80-msg chat, blocks OOM floods


class MaxBodySizeMiddleware:
    """Reject oversized request bodies with HTTP 413 before buffering into RAM."""

    def __init__(self, app, max_bytes: int = MAX_REQUEST_BODY_BYTES):
        self.app = app
        self.max_bytes = max_bytes

    async def __call__(self, scope, receive, send):
        if scope["type"] != "http":
            return await self.app(scope, receive, send)

        for name, value in scope.get("headers") or ():
            if name.lower() == b"content-length":
                try:
                    if int(value) > self.max_bytes:
                        return await self._reject(send)
                except ValueError:
                    return await self._reject(send)
                break

        received = 0
        too_large = False
        response_started = False

        async def guarded_receive():
            nonlocal received, too_large
            message = await receive()
            if message.get("type") == "http.request":
                chunk = message.get("body", b"")
                received += len(chunk)
                if received > self.max_bytes:
                    too_large = True
                    raise _BodyTooLarge()
            return message

        async def tracked_send(message):
            nonlocal response_started
            if message.get("type") == "http.response.start":
                response_started = True
            await send(message)

        try:
            await self.app(scope, guarded_receive, tracked_send)
        except _BodyTooLarge:
            if too_large and not response_started:
                await self._reject(send)

    @staticmethod
    async def _reject(send):
        body = b'{"detail":"Payload too large"}'
        await send({
            "type": "http.response.start",
            "status": 413,
            "headers": [
                (b"content-type", b"application/json"),
                (b"content-length", str(len(body)).encode()),
            ],
        })
        await send({"type": "http.response.body", "body": body})


class _BodyTooLarge(BaseException):
    """Internal control-flow signal caught exclusively by MaxBodySizeMiddleware
    so inner `except Exception` JSON-body handlers cannot turn 413 into 400/500."""
    pass


class SecurityHeadersMiddleware:
    """Attach standard HTTP security headers on every API response."""

    def __init__(self, app):
        self.app = app

    async def __call__(self, scope, receive, send):
        if scope["type"] != "http":
            return await self.app(scope, receive, send)

        has_auth = any(
            name.lower() == b"authorization" for name, _ in (scope.get("headers") or ())
        )

        async def send_with_headers(message):
            if message["type"] == "http.response.start":
                headers = list(message.get("headers") or [])
                existing = {k.lower() for k, _ in headers}
                extras = [
                    (b"x-content-type-options", b"nosniff"),
                    (b"x-frame-options", b"DENY"),
                    (b"referrer-policy", b"no-referrer"),
                    (b"permissions-policy", b"camera=(), microphone=(), geolocation=()"),
                    (b"x-permitted-cross-domain-policies", b"none"),
                ]
                if has_auth:
                    extras.append((b"cache-control", b"no-store"))
                if _is_prod:
                    extras.append(
                        (b"strict-transport-security", b"max-age=31536000; includeSubDomains")
                    )
                for name, value in extras:
                    if name not in existing:
                        headers.append((name, value))
                message = {**message, "headers": headers}
            await send(message)

        await self.app(scope, receive, send_with_headers)

# ── Rate Limiting ─────────────────────────────────────────────────────────────
app.state.limiter = limiter
# cast: slowapi's handler signature is narrower than the generic
# (Request, Exception) Starlette expects — cast sidesteps the type check
async def _rate_limited(request: Request, exc: Exception) -> Response:
    """429 in the reader's language, in the `detail` field the client reads.
    slowapi's own handler answers {"error": "Rate limit exceeded…"} in
    English, which the app showed as a generic failure."""
    from fastapi.responses import JSONResponse as _JSON

    from backend.i18n import t
    from backend.middleware.language import get_language

    return _JSON(status_code=429, content={"detail": t("error.rateLimited", get_language(request))},
                 headers={"Retry-After": "60"})


app.add_exception_handler(
    RateLimitExceeded, cast(Callable[[Request, Exception], Response], _rate_limited),
)

# ── Validation errors, in the reader's language ─────────────────────────────
#
# FastAPI answers a bad field with Pydantic's own English ("Input should be
# greater than 0"), and the client printed it as-is to Turkish and German
# readers — reachable from a long holding name, a rent-vs-buy term past 30
# years, or letters typed into an amount. The reader gets one translated
# sentence; the field-level detail stays in `errors` for the client and logs.
from fastapi.exceptions import RequestValidationError  # noqa: E402
from fastapi.responses import JSONResponse  # noqa: E402


async def _validation_error(request: Request, exc: RequestValidationError) -> JSONResponse:
    from backend.i18n import t
    from backend.middleware.language import get_language

    errors = [{"field": ".".join(str(p) for p in e.get("loc", ())[1:]), "type": e.get("type")}
              for e in exc.errors()]
    # The sentence fits the kind of mistake: the general one talks about
    # amounts and length, which misled a reader whose choice was not on the
    # list.
    kinds = {e["type"] or "" for e in errors}
    if kinds and all(k in ("literal_error", "enum") for k in kinds):
        key = "error.invalidChoice"
    elif kinds and all(k.startswith("string_too") for k in kinds):
        key = "error.invalidLength"
    else:
        key = "error.invalidInput"
    return JSONResponse(status_code=422, content={
        "detail": t(key, get_language(request)),
        "errors": errors,
    })


app.add_exception_handler(
    RequestValidationError,
    cast(Callable[[Request, Exception], Response], _validation_error),
)

# ── Middleware stack (Starlette applies add_middleware in reverse order) ──────
# MaxBodySizeMiddleware sits INSIDE UnhandledErrorMiddleware so a chunked
# _BodyTooLarge is converted directly into HTTP 413 instead of being caught as
# an unhandled HTTP 500 + Sentry event. Both sit inside CORS so errors remain
# readable cross-origin.
app.add_middleware(MaxBodySizeMiddleware)
app.add_middleware(UnhandledErrorMiddleware)
app.add_middleware(SecurityHeadersMiddleware)
app.add_middleware(RequestIDMiddleware)
app.add_middleware(LanguageMiddleware)

# ── CORS ──────────────────────────────────────────────────────────────────────
#
# Development used to list ports one by one — 5173, 5174, 5175. Vite picks the
# next free port when one is busy, so a developer who already had something on
# those got 5176 and a CORS failure that names no cause: the request simply
# fails, the console blames the fetch, and nothing points at a port list in a
# backend file. Any loopback port is allowed in development instead.
#
# PRODUCTION IS UNCHANGED and stays an exact match on the configured frontend
# URL. The regex below is a development convenience and must never be the
# production rule — "any localhost" is harmless on a laptop and meaningless
# to a deployed API.
_DEV_ORIGIN_PATTERN = r"^https?://(localhost|127\.0\.0\.1)(:\d+)?$"
_is_dev = settings.APP_ENV == "development"

# The store builds. A Capacitor app does not load from the website; it serves
# its bundled UI from its own origin — capacitor://localhost on iOS and
# https://localhost on Android (Capacitor's default androidScheme). With only
# FRONTEND_URL allowed, every API request from the App Store and Play Store
# builds would have been refused by CORS while the web build kept working:
# a blank app on a reviewer's phone with nothing pointing at the cause.
#
# Exact strings, NOT the development regex: the bare origins the shell uses,
# no ports. Auth is a bearer token in a header rather than a cookie, so an
# origin match grants nothing on its own.
NATIVE_APP_ORIGINS = ("capacitor://localhost", "https://localhost")


def production_origins() -> list[str]:
    origins = settings.allowed_web_origins()
    for native in NATIVE_APP_ORIGINS:
        if native not in origins:
            origins.append(native)
    return origins


app.add_middleware(
    CORSMiddleware,
    allow_origins=[] if _is_dev else production_origins(),
    allow_origin_regex=_DEV_ORIGIN_PATTERN if _is_dev else None,
    allow_credentials=True,
    allow_methods=["GET", "POST", "PATCH", "DELETE", "OPTIONS"],
    allow_headers=["Authorization", "Content-Type", "Accept-Language", "X-Lumos-Lang", "X-Request-ID"],
)

# ── Global error handlers ─────────────────────────────────────────────────────
register_error_handlers(app)

# ── Routers ───────────────────────────────────────────────────────────────────
#
# Every router is mounted TWICE: once under /api/v1 and once at the bare path
# it has always been served from.
#
# The version prefix is the point — it is what lets a breaking change ship as
# /api/v2 while existing clients keep working. The unprefixed mount is the
# migration path, not a second API: the frontend and the backend deploy
# independently (Vercel and Render), so for a window after either one ships
# there is an old client talking to a new server. Removing the legacy mount in
# the same release that adds the prefix would make that window an outage.
#
# The legacy mount is deprecated. It can go once the deployed frontend has
# been on /api/v1 long enough that no cached bundle is still calling the old
# paths — a week is generous, since the service worker updates on next load.
API_V1 = "/api/v1"

_ROUTERS: list[tuple[APIRouter, str, list[str | Enum]]] = [
    (health.router, "", ["Health"]),
    (chat.router, "/chat", ["Chat"]),
    (profile.router, "/profile", ["Profile"]),
    (recommend.router, "/recommend", ["Recommend"]),
    (users.router, "/users", ["Users"]),
    (holdings.router, "/holdings", ["Holdings"]),
    (backtest.router, "/backtest", ["Backtest"]),
    (news.router, "/news", ["News"]),
    (coach.router, "/coach", ["Coach"]),
    (planning.router, "/planning", ["Planning"]),
    (practice.router, "/practice", ["Practice"]),
    (admin.router, "/admin", ["Admin"]),
    (feedback.router, "/feedback", ["Feedback"]),
    (client_errors.router, "/client-errors", ["Client"]),
    (push.router, "/push", ["Push"]),
    (stocks.router, "/stocks", ["Stocks"]),
    (billing.router, "/billing", ["Billing"]),
]

for _router, _prefix, _tags in _ROUTERS:
    app.include_router(_router, prefix=f"{API_V1}{_prefix}", tags=_tags)
    # Hidden from the schema so the docs describe ONE API rather than showing
    # every endpoint twice and leaving a reader to guess which to use.
    app.include_router(_router, prefix=_prefix, tags=_tags, include_in_schema=False)
