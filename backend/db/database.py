import re
from typing import Any

from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.orm import DeclarativeBase
from backend.config import settings


def normalize_db_url(url: str) -> str:
    """
    Accept connection strings exactly as providers hand them out.

    Neon/Heroku-style URLs say `postgresql://` and carry libpq params
    (`sslmode`, `channel_binding`) that the asyncpg driver rejects —
    a pasted-verbatim string must work rather than crash the app.
    """
    if url.startswith("postgres://"):
        url = "postgresql://" + url[len("postgres://"):]
    if url.startswith("postgresql://"):
        url = "postgresql+asyncpg://" + url[len("postgresql://"):]
    if url.startswith("postgresql+asyncpg://"):
        url = re.sub(r"[?&]channel_binding=[^&]*", "", url)
        url = url.replace("sslmode=", "ssl=")
        # stripping the first param may leave "...&x=y" without a "?"
        if "?" not in url and "&" in url:
            url = url.replace("&", "?", 1)
        url = url.rstrip("?")
    return url


_db_url = normalize_db_url(settings.DATABASE_URL)
_engine_kwargs: dict[str, Any] = {
    "echo": settings.DB_ECHO,
}
if not _db_url.startswith("sqlite"):
    # Serverless Postgres (Neon) drops idle connections server-side; pre-ping
    # and recycle prevent stale connections from failing the next request.
    _engine_kwargs["pool_pre_ping"] = True
    _engine_kwargs["pool_recycle"] = 300
    _engine_kwargs["pool_size"] = 10
    _engine_kwargs["max_overflow"] = 20
    _engine_kwargs["pool_timeout"] = 15

engine = create_async_engine(_db_url, **_engine_kwargs)

AsyncSessionLocal = async_sessionmaker(
    engine,
    class_=AsyncSession,
    expire_on_commit=False,
)


class Base(DeclarativeBase):
    pass


async def get_db():
    """FastAPI dependency — yields an async DB session."""
    async with AsyncSessionLocal() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise
