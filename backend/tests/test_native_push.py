"""
Native mobile push (APNs + FCM HTTP v1) registration, delivery, sweep, and erasure tests.
"""
import asyncio
import json
from unittest.mock import MagicMock, patch

import pytest
from sqlalchemy import select

from backend.config import settings
from backend.models.device_push_token import DevicePushToken
from backend.services import native_push_service
from backend.tests.conftest import _TestSession


_IOS_TOKEN = "a1b2c3d4e5f60718293a4b5c6d7e8f90a1b2c3d4e5f60718293a4b5c6d7e8f90"
_ANDROID_TOKEN = "fcm_token_example_1234567890:APA91bHun4MxP5egoKMwt2KZFBaFUH-1RYqx"


@pytest.fixture
def apns_configured():
    native_push_service.reset_runtime_state()
    with patch.object(settings, "APNS_KEY_P8", "fake-p8-key"), \
         patch.object(settings, "APNS_KEY_ID", "ABC1234567"), \
         patch.object(settings, "APNS_TEAM_ID", "TEAM123456"), \
         patch.object(settings, "APNS_BUNDLE_ID", "app.lumos.mobile"):
        yield
    native_push_service.reset_runtime_state()


@pytest.fixture
def fcm_configured():
    native_push_service.reset_runtime_state()
    sa = json.dumps({
        "project_id": "lumos-prod",
        "client_email": "push@lumos-prod.iam.gserviceaccount.com",
        "private_key": "fake-rsa-key",
    })
    with patch.object(settings, "FCM_SERVICE_ACCOUNT_JSON", sa):
        yield
    native_push_service.reset_runtime_state()


def test_public_key_reports_native_availability_without_leaking_secrets(client, apns_configured):
    res = client.get("/push/public-key")
    assert res.status_code == 200
    body = res.json()
    assert body["native_available"] is True
    assert "fake-p8-key" not in res.text
    assert "TEAM123456" not in res.text


def test_register_upsert_and_unregister_device_token(client):
    r1 = client.post("/push/device-token", json={"platform": "ios", "token": _IOS_TOKEN})
    assert r1.status_code == 200
    assert r1.json()["registered"] is True

    # Re-registering the same token updates in place (no duplicates).
    r2 = client.post(
        "/push/device-token",
        json={"platform": "ios", "token": _IOS_TOKEN},
        headers={"X-Lumos-Lang": "en"},
    )
    assert r2.status_code == 200

    async def _rows():
        async with _TestSession() as s:
            return (await s.execute(select(DevicePushToken))).scalars().all()

    rows = asyncio.run(_rows())
    assert len(rows) == 1
    assert rows[0].lang == "en"

    r3 = client.request("DELETE", "/push/device-token", params={"token": _IOS_TOKEN})
    assert r3.status_code == 200
    assert r3.json()["registered"] is False
    assert asyncio.run(_rows()) == []


@pytest.mark.parametrize("payload", [
    {"platform": "windows", "token": _IOS_TOKEN},
    {"platform": "ios", "token": "short"},
    {"platform": "android", "token": "bad token with spaces 1234567890"},
])
def test_device_token_rejects_invalid_platform_or_format(client, payload):
    res = client.post("/push/device-token", json=payload)
    assert res.status_code == 422


def test_apns_delivery_handles_sent_and_gone(apns_configured):
    ok_resp = MagicMock(status_code=200)
    gone_resp = MagicMock(status_code=410)

    fake_client = MagicMock()
    fake_client.__enter__.return_value = fake_client
    fake_client.post.side_effect = [ok_resp, gone_resp]

    with patch.object(native_push_service, "_apns_bearer_token", return_value="jwt.tok"), \
         patch("httpx.Client", return_value=fake_client):
        assert native_push_service._send_apns(_IOS_TOKEN, {"title": "Hi", "body": "Body"}) == "sent"
        assert native_push_service._send_apns(_IOS_TOKEN, {"title": "Hi", "body": "Body"}) == "gone"


def test_fcm_delivery_handles_sent_and_unregistered(fcm_configured):
    ok_resp = MagicMock(status_code=200)
    gone_resp = MagicMock(status_code=404, text="UNREGISTERED")

    with patch.object(native_push_service, "_fcm_access_token", return_value="oauth-tok"), \
         patch("httpx.post", side_effect=[ok_resp, gone_resp]):
        assert native_push_service._send_fcm(_ANDROID_TOKEN, {"title": "Hi", "body": "Body"}) == "sent"
        assert native_push_service._send_fcm(_ANDROID_TOKEN, {"title": "Hi", "body": "Body"}) == "gone"


def test_market_sweep_notifies_native_tokens_even_without_vapid(client, apns_configured):
    client.post("/push/device-token", json={"platform": "ios", "token": _IOS_TOKEN})

    async def fake_move(*_args, **_kwargs):
        return -7.5

    with patch.object(settings, "CRON_SECRET", "cron-secret"), \
         patch.object(settings, "VAPID_PUBLIC_KEY", ""), \
         patch.object(settings, "VAPID_PRIVATE_KEY", ""), \
         patch("backend.routers.push._portfolio_move_pct", side_effect=fake_move), \
         patch.object(native_push_service, "_send_one", return_value="sent") as m_send:
        first = client.post("/push/market-sweep", headers={"X-Lumos-Cron": "cron-secret"})
        second = client.post("/push/market-sweep", headers={"X-Lumos-Cron": "cron-secret"})

    assert first.status_code == 200
    assert first.json()["notified"] == 1
    assert m_send.call_count == 1
    # Cooldown prevents double notification on the immediate second sweep.
    assert second.json()["notified"] == 0


def test_deleting_account_erases_device_push_tokens(client):
    client.post("/push/device-token", json={"platform": "android", "token": _ANDROID_TOKEN})
    res = client.request("DELETE", "/users/me", json={"confirm_user_id": "user_test_123"})
    assert res.status_code == 200

    async def _count():
        async with _TestSession() as s:
            return len((await s.execute(select(DevicePushToken))).scalars().all())

    assert asyncio.run(_count()) == 0
