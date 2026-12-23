"""
Native push notification delivery for Capacitor iOS (APNs) and Android (FCM v1).

Uses PyJWT + cryptography + httpx (all already in requirements) instead of
heavy vendor SDKs. Stays completely dormant when APNs/FCM credentials are
empty, and retires permanently unregistered device tokens on 410 / UNREGISTERED
just like Web Push does.
"""
from __future__ import annotations

import asyncio
from datetime import datetime, timezone
import importlib.util
import json
import logging
import re
import threading
import time
from typing import Any, Optional

import httpx
import jwt
from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession

from backend.config import settings
from backend.models.device_push_token import DevicePushToken

logger = logging.getLogger("lumos.native_push")

_TOKEN_RE = re.compile(r"^[A-Za-z0-9:._-]{16,512}$")
_FCM_SCOPE = "https://www.googleapis.com/auth/firebase.messaging"

_lock = threading.Lock()
_apns_jwt_cache: tuple[str, float] = ("", 0.0)
_fcm_token_cache: tuple[str, float] = ("", 0.0)


def reset_runtime_state() -> None:
    global _apns_jwt_cache, _fcm_token_cache
    with _lock:
        _apns_jwt_cache = ("", 0.0)
        _fcm_token_cache = ("", 0.0)


def is_valid_device_token(platform: str, token: str) -> bool:
    if platform not in ("ios", "android"):
        return False
    if not isinstance(token, str) or not _TOKEN_RE.match(token):
        return False
    return True


def _parse_fcm_service_account() -> Optional[dict[str, str]]:
    raw = (settings.FCM_SERVICE_ACCOUNT_JSON or "").strip()
    if not raw:
        return None
    try:
        data = json.loads(raw)
    except ValueError:
        logger.warning("FCM_SERVICE_ACCOUNT_JSON is not valid JSON")
        return None
    if not isinstance(data, dict):
        return None
    project_id = data.get("project_id")
    client_email = data.get("client_email")
    private_key = data.get("private_key")
    if not (isinstance(project_id, str) and project_id
            and isinstance(client_email, str) and client_email
            and isinstance(private_key, str) and private_key):
        return None
    return {
        "project_id": project_id,
        "client_email": client_email,
        "private_key": private_key.replace("\\n", "\n"),
        "token_uri": str(data.get("token_uri") or "https://oauth2.googleapis.com/token"),
    }


def apns_configured() -> bool:
    return bool(
        settings.APNS_KEY_P8
        and settings.APNS_KEY_ID
        and settings.APNS_TEAM_ID
        and settings.APNS_BUNDLE_ID
    )


def fcm_configured() -> bool:
    return _parse_fcm_service_account() is not None


def is_configured() -> bool:
    return apns_configured() or fcm_configured()


def _apns_bearer_token() -> str:
    """Return a cached ES256 APNs provider JWT (valid 60m, refreshed at 45m)."""
    global _apns_jwt_cache
    now = time.time()
    with _lock:
        tok, exp = _apns_jwt_cache
        if tok and now < exp:
            return tok

    key_pem = settings.APNS_KEY_P8.replace("\\n", "\n")
    issued_at = int(now)
    token = jwt.encode(
        {"iss": settings.APNS_TEAM_ID, "iat": issued_at},
        key_pem,
        algorithm="ES256",
        headers={"kid": settings.APNS_KEY_ID},
    )
    with _lock:
        _apns_jwt_cache = (token, now + 45 * 60)
    return token


def _fcm_access_token(sa: dict[str, str]) -> str:
    """Exchange a signed RS256 JWT for an FCM HTTP v1 OAuth2 access token."""
    global _fcm_token_cache
    now = time.time()
    with _lock:
        tok, exp = _fcm_token_cache
        if tok and now < exp:
            return tok

    iat = int(now)
    assertion = jwt.encode(
        {
            "iss": sa["client_email"],
            "scope": _FCM_SCOPE,
            "aud": sa["token_uri"],
            "iat": iat,
            "exp": iat + 3600,
        },
        sa["private_key"],
        algorithm="RS256",
    )
    resp = httpx.post(
        sa["token_uri"],
        data={
            "grant_type": "urn:ietf:params:oauth:grant-type:jwt-bearer",
            "assertion": assertion,
        },
        timeout=10.0,
    )
    resp.raise_for_status()
    body = resp.json()
    access_token = str(body["access_token"])
    expires_in = int(body.get("expires_in", 3600))
    with _lock:
        _fcm_token_cache = (access_token, now + max(60, expires_in - 300))
    return access_token


def _send_apns(device_token: str, payload: dict[str, Any]) -> str:
    """Send one push via Apple Push Notification service (HTTP/2)."""
    if not apns_configured():
        return "error"
    host = (
        "https://api.sandbox.push.apple.com"
        if settings.APNS_USE_SANDBOX
        else "https://api.push.apple.com"
    )
    headers = {
        "authorization": f"bearer {_apns_bearer_token()}",
        "apns-topic": settings.APNS_BUNDLE_ID,
        "apns-push-type": "alert",
        "apns-priority": "10",
        "apns-expiration": str(int(time.time()) + 3600),
    }
    if payload.get("tag"):
        headers["apns-collapse-id"] = str(payload["tag"])[:64]

    body = {
        "aps": {
            "alert": {
                "title": payload.get("title", ""),
                "body": payload.get("body", ""),
            },
            "sound": "default",
        },
        "url": payload.get("url", "/"),
    }
    use_h2 = importlib.util.find_spec("h2") is not None
    try:
        with httpx.Client(http2=use_h2, timeout=10.0) as client:
            resp = client.post(
                f"{host}/3/device/{device_token}",
                headers=headers,
                json=body,
            )
    except Exception as exc:
        logger.warning("apns request failed (%s)", type(exc).__name__)
        return "error"

    if resp.status_code == 200:
        return "sent"
    if resp.status_code == 410:
        return "gone"
    if resp.status_code == 400:
        try:
            reason = str(resp.json().get("reason", ""))
        except ValueError:
            reason = ""
        if reason in ("BadDeviceToken", "Unregistered", "DeviceTokenNotForTopic"):
            return "gone"
    logger.warning("apns failed (status=%s)", resp.status_code)
    return "error"


def _send_fcm(device_token: str, payload: dict[str, Any]) -> str:
    """Send one push via Firebase Cloud Messaging HTTP v1."""
    sa = _parse_fcm_service_account()
    if sa is None:
        return "error"
    try:
        access_token = _fcm_access_token(sa)
        resp = httpx.post(
            f"https://fcm.googleapis.com/v1/projects/{sa['project_id']}/messages:send",
            headers={
                "Authorization": f"Bearer {access_token}",
                "Content-Type": "application/json",
            },
            json={
                "message": {
                    "token": device_token,
                    "notification": {
                        "title": payload.get("title", ""),
                        "body": payload.get("body", ""),
                    },
                    "data": {
                        "url": str(payload.get("url", "/")),
                        "tag": str(payload.get("tag", "lumos")),
                    },
                }
            },
            timeout=10.0,
        )
    except Exception as exc:
        logger.warning("fcm request failed (%s)", type(exc).__name__)
        return "error"

    if resp.status_code == 200:
        return "sent"
    if resp.status_code == 404:
        return "gone"
    if resp.status_code == 400:
        text = resp.text
        if "UNREGISTERED" in text or "INVALID_ARGUMENT" in text:
            return "gone"
    logger.warning("fcm failed (status=%s)", resp.status_code)
    return "error"


def _send_one(device: DevicePushToken, payload: dict[str, Any]) -> str:
    """Route by platform: iOS -> APNs (or FCM fallback), Android -> FCM."""
    if device.platform == "ios":
        if apns_configured():
            return _send_apns(device.token, payload)
        if fcm_configured():
            return _send_fcm(device.token, payload)
        return "error"
    if device.platform == "android":
        if fcm_configured():
            return _send_fcm(device.token, payload)
        return "error"
    return "gone"


async def send_to_user(
    db: AsyncSession,
    user_id: int,
    *,
    title: str = "",
    body: str = "",
    url: str = "/",
    tag: str = "lumos",
    localize=None,
    tokens: Optional[list[DevicePushToken]] = None,
) -> int:
    """Send a notification to all live native devices registered for a user."""
    if not is_configured():
        return 0

    if tokens is None:
        rows = (await db.execute(
            select(DevicePushToken).where(
                DevicePushToken.user_id == user_id,
                DevicePushToken.failed_at.is_(None),
            )
        )).scalars().all()
    else:
        rows = [row for row in tokens if row.failed_at is None]
    if not rows:
        return 0

    sent = 0
    retire: list[int] = []
    for dev in rows:
        if localize is not None:
            title, body = localize(dev.lang)
        payload = {"title": title, "body": body, "url": url, "tag": tag}
        outcome = await asyncio.to_thread(_send_one, dev, payload)
        if outcome == "gone":
            retire.append(dev.id)
        elif outcome == "sent":
            sent += 1

    if retire:
        await db.execute(
            update(DevicePushToken)
            .where(DevicePushToken.id.in_(retire))
            .values(failed_at=datetime.now(timezone.utc))
        )
        await db.commit()

    return sent
