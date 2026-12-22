"""
Defensive security hardening tests:
- Oversized request body rejection (HTTP 413 DoS protection)
- Standard security headers + no-store caching on authenticated responses
- Oversized Bearer JWT rejection without hitting JWKS
- Daily AI quota enforcement on POST /chat/extract-profile
- Per-user holdings cap on POST /holdings
"""
import asyncio
from typing import cast
from unittest.mock import patch

import pytest
from fastapi import HTTPException
from starlette.requests import Request

from backend.config import settings
from backend.main import MAX_REQUEST_BODY_BYTES
from backend.middleware import verify_clerk as vc
from backend.routers import holdings as holdings_router


def test_oversized_request_body_is_rejected_with_413(client):
    huge = b'{"message":"' + (b"a" * (MAX_REQUEST_BODY_BYTES + 1024)) + b'"}'
    res = client.post(
        "/feedback",
        content=huge,
        headers={"Content-Type": "application/json"},
    )
    assert res.status_code == 413


def test_security_headers_present_and_no_store_on_authenticated_requests(client):
    pub = client.get("/health")
    assert pub.headers.get("x-content-type-options") == "nosniff"
    assert pub.headers.get("x-frame-options") == "DENY"
    assert pub.headers.get("referrer-policy") == "no-referrer"
    assert "camera=()" in (pub.headers.get("permissions-policy") or "")
    assert pub.headers.get("x-permitted-cross-domain-policies") == "none"

    authed = client.get("/users/me", headers={"Authorization": "Bearer dummy-test-token"})
    assert authed.headers.get("cache-control") == "no-store"


def test_oversized_jwt_rejected_without_fetching_jwks(monkeypatch):
    fetched = []

    async def fake_jwks(force=False):
        fetched.append(force)
        return {"keys": []}

    monkeypatch.setattr(vc, "_get_jwks", fake_jwks)

    class _Req:
        headers = {}

    async def _creds(_req):
        from fastapi.security import HTTPAuthorizationCredentials

        return HTTPAuthorizationCredentials(scheme="Bearer", credentials="x" * 9000)

    with patch.object(vc, "_security", side_effect=_creds):
        with pytest.raises(HTTPException) as err:
            asyncio.run(vc.get_current_user(cast(Request, _Req())))
    assert err.value.status_code == 401
    assert fetched == []


def test_extract_profile_enforces_daily_quota(client, monkeypatch):
    monkeypatch.setattr(settings, "APP_ENV", "production")
    monkeypatch.setattr(
        "backend.repositories.user_repository.consume_quota",
        lambda *_a, **_kw: asyncio.sleep(0, result=False),
    )
    with patch("backend.services.ai_service._dispatch") as dispatch:
        res = client.post(
            "/chat/extract-profile",
            json={"messages": [{"role": "user", "content": "50.000 TL"}]},
        )
    assert res.status_code == 429
    dispatch.assert_not_called()


def test_holdings_per_user_cap_prevents_unbounded_growth(client, monkeypatch):
    monkeypatch.setattr(holdings_router, "MAX_HOLDINGS_PER_USER", 2)
    payload = {"asset_type": "cash", "name": "Reserve", "purchase_amount": 1000}
    assert client.post("/holdings", json=payload).status_code == 201
    assert client.post("/holdings", json=payload).status_code == 201
    third = client.post("/holdings", json=payload)
    assert third.status_code == 422


def test_chunked_oversized_body_returns_413_not_500(client):
    """Streaming/chunked requests without Content-Length must still return 413
    rather than hitting UnhandledErrorMiddleware and returning 500."""
    chunk = b"a" * (64 * 1024)

    def body_gen():
        yield b'{"message":"'
        for _ in range(10):  # 640 KB > 512 KB cap
            yield chunk
        yield b'"}'

    res = client.post(
        "/feedback",
        content=body_gen(),
        headers={"Content-Type": "application/json"},
    )
    assert res.status_code == 413


def test_rate_limiter_ignores_forged_jwt_sub_on_unauthenticated_webhooks():
    """Forged Bearer JWTs with random `sub` values must not bypass rate limits
    on webhook or cron endpoints."""
    import base64
    import json
    from types import SimpleNamespace
    from backend.limiter import reader_key

    payload_b64 = base64.urlsafe_b64encode(json.dumps({"sub": "random_attacker_1"}).encode()).decode().rstrip("=")
    forged_jwt = f"eyJhbGciOiJub25lIn0.{payload_b64}.sig"

    for path in ("/billing/webhook/revenuecat", "/billing/webhook/lemonsqueezy", "/push/market-sweep"):
        req = cast(Request, SimpleNamespace(
            url=SimpleNamespace(path=path),
            headers={"authorization": f"Bearer {forged_jwt}", "x-forwarded-for": "1.2.3.4"},
            client=SimpleNamespace(host="127.0.0.1"),
        ))
        assert reader_key(req) == "ip:1.2.3.4"


def test_recommend_enforces_daily_quota_on_uncached_explanation(client, monkeypatch):
    """When quota is exhausted, /recommend must not invoke LLM calls (blocking
    quota bypass via varying budget) while still returning the deterministic portfolio."""
    monkeypatch.setattr(settings, "APP_ENV", "production")
    monkeypatch.setattr(
        "backend.repositories.user_repository.consume_quota",
        lambda *_a, **_kw: asyncio.sleep(0, result=False),
    )
    with patch("backend.services.explainer.has_cached_portfolio_explanation", return_value=False), \
         patch("backend.services.ai_service._dispatch") as dispatch:
        res = client.post("/recommend", json={"risk_score": 5.0, "budget": 123456})
    assert res.status_code == 200
    assert res.json()["allocations"]
    assert res.json()["plain_explanation"] == ""
    dispatch.assert_not_called()


def test_chat_request_caps_total_character_length(client):
    """Reject conversations exceeding the total-character cap even when each
    individual message is under 4,000 characters."""
    msgs = [{"role": "user", "content": "x" * 3500} for _ in range(10)]  # 35,000 > 24,000
    res = client.post("/chat", json={"messages": msgs})
    assert res.status_code == 422


def test_invalid_tickers_rejected_across_schemas(client):
    bad = "SPY; rm -rf /"
    assert client.post("/backtest", json={"weights": {bad: 1.0}, "budget": 10000, "period": "1y"}).status_code == 422
    assert client.post("/planning/projection/asset", json={"ticker": bad, "amount": 10000, "years": 1}).status_code == 422
    assert client.post("/holdings", json={
        "asset_type": "stock", "name": "Bad", "ticker": bad, "purchase_amount": 1000,
    }).status_code == 422


def test_news_rss_rejects_doctype_and_entity_payloads():
    from backend.services.news_service import _parse_rss

    evil = '<!DOCTYPE foo [<!ENTITY xxe "boom">]><rss><channel><item><title>&xxe;</title></item></channel></rss>'
    assert _parse_rss(evil) == []


def test_push_endpoint_rejects_control_chars_and_whitespace():
    from backend.services.push_service import is_valid_push_endpoint

    assert is_valid_push_endpoint("https://fcm.googleapis.com/fcm/send/abc123") is True
    assert is_valid_push_endpoint("https://fcm.googleapis.com/fcm/send/abc\r\n123") is False
    assert is_valid_push_endpoint("https://fcm.googleapis.com/fcm/send/abc 123") is False


def test_billing_production_allowlists_revenuecat_env_and_rejects_exact_replay(monkeypatch):
    from types import SimpleNamespace
    from backend.services import billing

    monkeypatch.setattr(settings, "APP_ENV", "production")
    monkeypatch.setattr(settings, "ALLOW_SANDBOX_BILLING", False)

    # Non-PRODUCTION environment (including missing or lowercase sandbox) ignored
    assert billing.revenuecat_changes({"event": {
        "type": "INITIAL_PURCHASE", "app_user_id": "u1",
        "entitlement_ids": ["pro"], "environment": "sandbox",
    }}) == []
    assert billing.revenuecat_changes({"event": {
        "type": "INITIAL_PURCHASE", "app_user_id": "u1",
        "entitlement_ids": ["pro"],
    }}) == []

    # Exact timestamp replay (<=) rejected
    u = SimpleNamespace(
        plan="free", plan_source=None, plan_ends_at=None,
        subscription_id=None, billing_portal_url=None, billing_event_marks={},
    )
    ev = {
        "user_id": "u1", "source": billing.REVENUECAT, "subscription_id": "s1",
        "portal_url": None, "ends_at": None, "event_ms": 1000, "plan": "pro",
    }
    assert billing.apply_change(u, ev) is True
    assert billing.apply_change(u, ev) is False  # exact replay rejected
    assert billing.apply_change(u, {**ev, "event_ms": None}) is False  # missing timestamp bypass rejected


def test_clerk_jwt_verifies_issuer_and_azp_in_production(monkeypatch):
    import time
    import jwt
    from cryptography.hazmat.primitives.asymmetric import rsa
    from jwt.algorithms import RSAAlgorithm

    private = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    jwk = RSAAlgorithm.to_jwk(private.public_key(), as_dict=True) | {"kid": "k1", "alg": "RS256", "use": "sig"}
    jwks = {"keys": [jwk]}

    monkeypatch.setattr(settings, "APP_ENV", "production")
    monkeypatch.setattr(settings, "CLERK_JWT_ISSUER", "https://clerk.lumos.app/.well-known/jwks.json")
    monkeypatch.setattr(settings, "FRONTEND_URL", "https://lumos.app")

    good = jwt.encode(
        {"sub": "user_1", "exp": int(time.time()) + 300, "iss": "https://clerk.lumos.app", "azp": "https://lumos.app"},
        private, algorithm="RS256", headers={"kid": "k1"},
    )
    assert vc._decode(good, jwks)["sub"] == "user_1"

    wrong_iss = jwt.encode(
        {"sub": "user_1", "exp": int(time.time()) + 300, "iss": "https://evil.clerk.dev"},
        private, algorithm="RS256", headers={"kid": "k1"},
    )
    with pytest.raises(jwt.InvalidTokenError):
        vc._decode(wrong_iss, jwks)

    wrong_azp = jwt.encode(
        {"sub": "user_1", "exp": int(time.time()) + 300, "iss": "https://clerk.lumos.app", "azp": "https://evil.example"},
        private, algorithm="RS256", headers={"kid": "k1"},
    )
    with pytest.raises(jwt.InvalidTokenError):
        vc._decode(wrong_azp, jwks)


def test_what_if_calls_real_generate_text_without_type_error():
    """Regression for live crash: answer_what_if passed language= to generate_text."""
    from backend.services.what_if import answer_what_if
    import numpy as np
    import pandas as pd

    dates = pd.bdate_range("2025-01-01", periods=252)
    rng = np.random.default_rng(1)
    fake_hist = lambda tickers, period="1y": {  # noqa: E731
        t: pd.Series(100 * np.cumprod(1 + rng.normal(0.0002, 0.01, 252)), index=dates)
        for t in tickers
    }

    with patch("backend.services.volatility.fetch_price_history", side_effect=fake_hist), \
         patch("backend.services.what_if._dispatch", return_value='{"budget_delta": 10000, "risk_score_delta": 0, "understood": true}'), \
         patch("backend.services.ai_service._dispatch", return_value="Portföy dengesi korundu."):
        res = answer_what_if("10.000 TL eklesem?", 5.0, 100_000, lang="tr", tier="plus")
    assert res["understood"] is True
    assert res["answer"] == "Portföy dengesi korundu."


def test_client_errors_accepts_anonymous_redacts_pii_and_hashes_ip(caplog):
    """Public/pre-auth crashes must be accepted without a Clerk token,
    strip query strings/emails/JWTs before logging, never log raw IP, and
    return empty 204."""
    import logging
    from fastapi.testclient import TestClient
    from backend.main import app

    # Use a bare TestClient WITHOUT auth overrides to verify true anonymous access
    prev_overrides = dict(app.dependency_overrides)
    app.dependency_overrides.clear()
    try:
        with caplog.at_level(logging.ERROR, logger="lumos.client"):
            res = TestClient(app).post(
                "/client-errors",
                headers={"X-Forwarded-For": "203.0.113.77"},
                json={
                    "message": "Crash for alice@example.com with Bearer eyJhbGciOiJSUzI1NiJ9.eyJzdWIiOiJ1MSJ9.sig",
                    "stack": "at App (sk_live_secret123456)\nline2",
                    "path": "/privacy?token=supersecret#frag",
                    "component": "OnboardingPage",
                },
            )
    finally:
        app.dependency_overrides.update(prev_overrides)

    assert res.status_code == 204
    assert res.content == b""
    assert caplog.records
    msg = caplog.records[-1].getMessage()
    assert "alice@example.com" not in msg
    assert "eyJhbGciOiJSUzI1NiJ9" not in msg
    assert "sk_live_secret123456" not in msg
    assert "supersecret" not in msg
    assert "203.0.113.77" not in msg
    assert "ip_hash=" in msg
    assert "/privacy" in msg


def test_recommend_with_reits_consumes_single_quota_unit(client, monkeypatch):
    """Uncached /recommend with REITs must consume 1 quota unit total, not 2."""
    monkeypatch.setattr(settings, "APP_ENV", "production")
    calls = []

    async def fake_consume(db, uid, quota):
        calls.append((uid, quota))
        return True

    monkeypatch.setattr("backend.repositories.user_repository.consume_quota", fake_consume)
    # Real-estate path with budget below physical property threshold includes REITs
    client.patch("/users/me/investment-path", json={"investment_path": "real_estate"})
    with patch("backend.routers.recommend.has_cached_portfolio_explanation", return_value=False), \
         patch("backend.routers.recommend.has_cached_reit_explanation", return_value=False), \
         patch("backend.routers.recommend.explain_portfolio", return_value=""), \
         patch("backend.routers.recommend.explain_reit_inclusion", return_value=""):
        res = client.post("/recommend", json={"risk_score": 6.0, "budget": 600000})
    assert res.status_code == 200
    assert res.json()["includes_reits"] is True
    assert len(calls) == 1


def test_multi_origin_allowed_in_cors_and_clerk_azp(monkeypatch):
    """Comma-separated ALLOWED_ORIGINS / FRONTEND_URL must be admitted by both
    production CORS and Clerk `azp` verification."""
    import time
    import jwt
    from cryptography.hazmat.primitives.asymmetric import rsa
    from jwt.algorithms import RSAAlgorithm
    from backend.main import production_origins

    private = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    jwk = RSAAlgorithm.to_jwk(private.public_key(), as_dict=True) | {"kid": "k2", "alg": "RS256", "use": "sig"}
    jwks = {"keys": [jwk]}

    monkeypatch.setattr(settings, "APP_ENV", "production")
    monkeypatch.setattr(settings, "CLERK_JWT_ISSUER", "https://clerk.lumos.app/.well-known/jwks.json")
    monkeypatch.setattr(settings, "FRONTEND_URL", "https://lumos.app/")
    monkeypatch.setattr(settings, "ALLOWED_ORIGINS", "https://www.lumos.app, https://beta.lumos.app/")

    origins = production_origins()
    assert "https://lumos.app" in origins
    assert "https://www.lumos.app" in origins
    assert "https://beta.lumos.app" in origins

    for azp in ("https://lumos.app", "https://www.lumos.app", "https://beta.lumos.app"):
        tok = jwt.encode(
            {"sub": "user_2", "exp": int(time.time()) + 300, "iss": "https://clerk.lumos.app", "azp": azp},
            private, algorithm="RS256", headers={"kid": "k2"},
        )
        assert vc._decode(tok, jwks)["sub"] == "user_2"


def test_alembic_include_object_protects_unmanaged_cache_table():
    """Alembic autogenerate must ignore the out-of-band `cache_entries` table."""
    import ast
    from pathlib import Path

    env_path = Path(__file__).resolve().parents[2] / "alembic" / "env.py"
    source = env_path.read_text()
    tree = ast.parse(source)
    selected: list[ast.stmt] = [
        node for node in tree.body
        if (isinstance(node, ast.Assign) and any(
            isinstance(t, ast.Name) and t.id == "_UNMANAGED_TABLES" for t in node.targets
        ))
        or (isinstance(node, ast.FunctionDef) and node.name == "include_object")
    ]
    assert len(selected) == 2, "alembic/env.py must define _UNMANAGED_TABLES and include_object"
    mod = ast.Module(body=selected, type_ignores=[])
    ns: dict = {}
    exec(compile(mod, str(env_path), "exec"), ns)
    assert ns["include_object"](None, "cache_entries", "table", True, None) is False
    assert ns["include_object"](None, "users", "table", True, None) is True
    assert ns["include_object"](None, "cache_entries", "column", True, None) is True
