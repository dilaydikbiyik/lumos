"""
Shared test fixtures.

- client:  FastAPI TestClient — Clerk auth bypassed, isolated in-memory DB
- mock_ai: patches the AI dispatch so no provider is ever called
"""
# Before ANY backend import: settings are built at import time, and they must
# not read the developer's .env — CI has none, and a suite that sees
# different settings locally cannot vouch for CI. See backend/config.py.
import os

os.environ.setdefault("LUMOS_IGNORE_DOTENV", "1")

import pytest
from unittest.mock import patch
from fastapi.testclient import TestClient
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from backend.db.database import Base, get_db
from backend.main import app
from backend.middleware.verify_clerk import get_current_user

FAKE_USER_ID = "user_test_123"

# In-memory SQLite shared across connections (StaticPool keeps one connection)
_test_engine = create_async_engine(
    "sqlite+aiosqlite:///:memory:",
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
_TestSession = sessionmaker(_test_engine, class_=AsyncSession, expire_on_commit=False)


async def _override_get_db():
    async with _TestSession() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise


@pytest.fixture
def client():
    app.dependency_overrides[get_current_user] = lambda: FAKE_USER_ID
    app.dependency_overrides[get_db] = _override_get_db

    # A CLEAN database per test, not merely a created one.
    #
    # The engine is module-level and in-memory on a StaticPool, so every test
    # in the session shared one database and rows outlived the test that
    # wrote them. That is invisible until a test asserts on an EMPTY state:
    # `FAKE_USER_ID` arrived in later files already carrying a risk profile
    # and holdings that another file had created, so "a user with no
    # holdings sees the honest refusal" silently stopped testing anything.
    # Two tests had to be given their own user ids to work around it.
    #
    # Dropping first also means a test that leaves bad data behind fails its
    # own assertions rather than some unrelated test three files later.
    import asyncio

    # Rows are DELETED rather than the schema dropped and rebuilt: both give
    # a clean database, but per-test DDL took the suite from 12 seconds to
    # 44, and a slow suite is one people stop running.
    async def _reset():
        async with _test_engine.begin() as conn:
            await conn.run_sync(Base.metadata.create_all)
            for table in reversed(Base.metadata.sorted_tables):
                await conn.execute(table.delete())

    asyncio.run(_reset())

    with TestClient(app) as c:
        yield c
    app.dependency_overrides.clear()


@pytest.fixture(autouse=True)
def _reset_rate_limiter():
    """
    Every test starts with a fresh rate-limit budget.

    slowapi keys on the client address, and TestClient presents the same one
    to every test in the run. Without this, the fourth test to touch a limited
    endpoint gets a 429 and fails for a reason that has nothing to do with
    what it was checking — and, worse, the failure moves when tests are
    reordered.
    """
    from backend.limiter import limiter
    from backend.services import ai_service

    limiter.reset()
    ai_service.reset_runtime_state()
    yield
    ai_service.reset_runtime_state()


@pytest.fixture(autouse=True)
def _no_network_chat_context():
    """Chat RAG context never hits real market data in tests."""
    with patch("backend.services.chat_context.build_market_context", return_value=""):
        yield


@pytest.fixture(autouse=True, scope="session")
def _private_cache(tmp_path_factory):
    """Tests get a cache of their own. They wrote into the developer's
    backend/.cache, and with the flat test exchange rates below that left
    dollar volatilities filed under a lira key — the app then served them to
    a real local run as if they had been converted."""
    import diskcache

    from backend.services import cache as cache_service

    original = cache_service._cache
    cache_service._cache = diskcache.Cache(str(tmp_path_factory.mktemp("lumos-cache")))
    yield
    cache_service._cache.close()
    cache_service._cache = original


@pytest.fixture(autouse=True)
def _no_real_market_provider():
    """The suite never reaches the real price provider.

    Tests that did not fake prices used to be served from the developer's
    disk cache; once tests got a cache of their own they went to the network
    on every run — passing while the provider answered, failing (and taking
    minutes of timeouts) on a day it did not, here or in CI. A test that
    needs prices fakes them; anything else gets an immediate failure that
    the code under test must already handle.
    """
    import yfinance

    def refused(*args, **kwargs):
        raise ConnectionError("no market provider in tests")

    class _NoTicker:
        def __init__(self, *args, **kwargs):
            pass

        def history(self, *args, **kwargs):
            raise ConnectionError("no market provider in tests")

        @property
        def info(self):
            raise ConnectionError("no market provider in tests")

        fast_info = info

    with patch.object(yfinance, "download", side_effect=refused), \
         patch.object(yfinance, "Ticker", _NoTicker):
        yield


@pytest.fixture(autouse=True)
def _flat_exchange_rates():
    """Currency conversion never hits the network in tests: every rate is a
    flat 1.0, so mocked dollar prices keep their shape for a lira reader.
    test_fx_history patches this narrowly to test the conversion itself."""
    import pandas as pd

    def flat(tickers, period="1y", adjusted=True):
        idx = pd.bdate_range("1990-01-01", "2030-12-31")
        return {t: pd.Series(1.0, index=idx) for t in tickers}

    with patch("backend.services.fx_history.fetch_price_history", side_effect=flat):
        yield


@pytest.fixture(autouse=True)
def _no_network_valuation():
    """Holding valuation never hits yfinance/EVDS in tests — purchase basis.
    Valuation-specific tests patch these narrowly themselves."""
    with patch("backend.services.holdings_valuation.fetch_price_history",
               side_effect=ConnectionError("no network in tests")), \
         patch("backend.services.holdings_valuation.evds_service.fetch_series",
               side_effect=ConnectionError("no network in tests")):
        yield


@pytest.fixture(autouse=True)
def mock_ai(request):
    """
    No test reaches a real AI provider. Requestable by name for assertions.

    This was opt-in, and only 5 of the 18 test files that touch an AI path
    asked for it — so the rest were calling Gemini for real, with the keys
    from the developer's .env. The suite still passed, because the failover
    chain handles a 401 or a 429 gracefully, which is exactly what made it
    invisible: the only symptoms were burnt quota and a runtime that wandered
    between 10 and 90 seconds depending on how the provider felt.

    Autouse, so it is on by default and a new test cannot forget it. Tests
    that need the real chain patch the SDK client below this layer
    (test_gemini_fallback), and tests with their own reply patch `_dispatch`
    themselves — an inner patch wins over this one.
    """
    # Tests of `_dispatch` ITSELF must see the real function. They mark
    # themselves rather than the fixture guessing, so the opt-out is visible
    # at the test that takes it.
    if request.node.get_closest_marker("real_dispatch"):
        yield None
        return

    with patch(
        "backend.services.ai_service._dispatch",
        return_value="Mocked AI reply ⚠️ educational purposes only",
    ) as m:
        yield m
