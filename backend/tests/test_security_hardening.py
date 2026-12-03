"""
Defensive security hardening tests:
- Oversized request body rejection (HTTP 413 DoS protection)
- Standard security headers + no-store caching on authenticated responses
- Oversized Bearer JWT rejection without hitting JWKS
- Daily AI quota enforcement on POST /chat/extract-profile
- Per-user holdings cap on POST /holdings
"""
import asyncio
from unittest.mock import patch

import pytest
from fastapi import HTTPException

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
            asyncio.run(vc.get_current_user(_Req()))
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
