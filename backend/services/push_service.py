"""
Sending a notification, and knowing when to stop.

This is the carrier for the one message in the app that is worthless late:
"the market dropped, here is what you said you would do". An hour later the
reader has already sold.

Three rules the code enforces rather than documents:

1. **No keys means no push, not a crash.** A deployment without VAPID keys
   serves a completely working app that simply never offers notifications.
   Push is the last thing that should be able to take the site down.

2. **A dead subscription is retired, not retried.** Push services answer
   404 or 410 when a browser is gone for good — uninstalled, cleared, or
   expired. Retrying those on every market move is how a notification
   backlog turns into an outbound-traffic bill, and on Render's free tier
   outbound traffic is what gets a service suspended.

3. **One failure never costs the others their message.** Each subscription
   is sent independently. A reader whose laptop subscription has expired
   must still get it on their phone.

What this file deliberately does NOT do is decide WHETHER to notify. That
belongs with the thing that knows the reader's own stated loss tolerance,
because a 0.4% wobble does not need a notification and an app that sends
one teaches the reader to turn notifications off.
"""
import json
import logging
from datetime import datetime, timezone
from typing import Optional

from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession

from backend.config import settings
from backend.models.push_subscription import PushSubscription

logger = logging.getLogger("lumos.push")

# The push services' way of saying "this browser is gone for good".
_GONE_STATUSES = {404, 410}

# Known browser Web Push service host suffixes. Accepting arbitrary URLs as
# push endpoints lets any signed-in user turn the server into a blind SSRF
# client against internal services or metadata endpoints.
ALLOWED_PUSH_HOST_SUFFIXES = (
    "fcm.googleapis.com",
    "android.googleapis.com",
    "updates.push.services.mozilla.com",
    "push.services.mozilla.com",
    "web.push.apple.com",
    "notify.windows.com",
    "push.samsungosp.com",
)


def is_valid_push_endpoint(endpoint: str) -> bool:
    """True only for https:// endpoints on known browser push services."""
    import ipaddress
    from urllib.parse import urlparse

    if not isinstance(endpoint, str) or not endpoint or len(endpoint) > 2048:
        return False
    if any(ch.isspace() or ord(ch) < 32 or ord(ch) == 127 for ch in endpoint):
        return False
    try:
        parsed = urlparse(endpoint)
    except ValueError:
        return False
    if parsed.scheme != "https":
        return False
    if parsed.username or parsed.password:
        return False
    if parsed.port not in (None, 443):
        return False
    host = (parsed.hostname or "").lower().rstrip(".")
    if not host:
        return False
    # Reject raw IP addresses (v4/v6 loopback, private, link-local, etc.)
    try:
        ipaddress.ip_address(host)
        return False
    except ValueError:
        pass
    return any(
        host == suffix or host.endswith(f".{suffix}")
        for suffix in ALLOWED_PUSH_HOST_SUFFIXES
    )


def is_configured() -> bool:
    """Whether this deployment can send at all."""
    return bool(
        settings.VAPID_PUBLIC_KEY
        and settings.VAPID_PRIVATE_KEY
        and settings.VAPID_SUBJECT
    )


def public_key() -> Optional[str]:
    """The applicationServerKey a browser needs. Public by design."""
    return settings.VAPID_PUBLIC_KEY or None


class _NoRedirectSession:
    """Lazy factory for a requests.Session that refuses HTTP redirects so an
    allowed push host cannot bounce a request onto an internal address."""

    @staticmethod
    def build():
        import requests

        session = requests.Session()
        session.max_redirects = 0
        return session


def _send_one(subscription: PushSubscription, payload: dict) -> str:
    """
    Push to one browser. Returns one of:
      * "sent"  — push service accepted the message
      * "gone"  — push service answered 404/410; retire this subscription
      * "error" — transient failure; do not retire and do not count as sent

    Synchronous on purpose: pywebpush uses `requests`, so the caller runs
    this in a thread rather than pretending it is async and blocking the
    event loop for every subscriber in turn.
    """
    from pywebpush import WebPushException, webpush

    if not is_valid_push_endpoint(subscription.endpoint):
        logger.warning("refusing push to disallowed endpoint host")
        return "gone"

    try:
        webpush(
            subscription_info={
                "endpoint": subscription.endpoint,
                "keys": {"p256dh": subscription.p256dh, "auth": subscription.auth},
            },
            data=json.dumps(payload),
            vapid_private_key=settings.VAPID_PRIVATE_KEY,
            vapid_claims={"sub": settings.VAPID_SUBJECT},
            # The push service may hold a message this long if the device is
            # offline. Beyond about an hour this notification is no longer
            # about anything: the number it refers to has moved on, and a
            # stale alarm is worse than a missed one.
            ttl=3600,
            timeout=10,
            requests_session=_NoRedirectSession.build(),
        )
        return "sent"
    except WebPushException as exc:
        status = getattr(getattr(exc, "response", None), "status_code", None)
        if status in _GONE_STATUSES:
            # Not an error worth alarm: this is the normal end of a browser's
            # life. Logged at info so a cleared cache does not read as a fault.
            logger.info("subscription gone (%s) — retiring", status)
            return "gone"
        logger.warning("push failed (status=%s, err=%s)", status, type(exc).__name__)
        return "error"
    except Exception as exc:
        # Never let one subscriber's failure reach the caller: the caller is
        # usually a market event handler serving everybody at once.
        logger.warning("push raised unexpectedly (%s)", type(exc).__name__)
        return "error"


async def send_to_user(
    db: AsyncSession, user_id: int, *, title: str = "", body: str = "",
    url: str = "/", tag: str = "lumos", localize=None,
    subscriptions: Optional[list[PushSubscription]] = None,
) -> int:
    """
    Notify live browsers this user has installed (or a pre-filtered subset
    when `subscriptions` is supplied, e.g. outside the cooldown window).
    Returns how many were actually sent.

    Retired subscriptions are marked rather than deleted, so the row still
    says this reader once granted permission — which is the difference
    between "never asked" and "asked and it lapsed" when deciding whether
    to invite them again.
    """
    if not is_configured():
        return 0

    import asyncio

    if subscriptions is None:
        rows = (await db.execute(
            select(PushSubscription).where(
                PushSubscription.user_id == user_id,
                PushSubscription.failed_at.is_(None),
            )
        )).scalars().all()
    else:
        rows = [s for s in subscriptions if s.failed_at is None]
    if not rows:
        return 0

    sent = 0
    retire: list[int] = []
    for sub in rows:
        # Each browser in its own language: one reader's phone may be in
        # Turkish and their laptop in German, and the text was built once in
        # the first browser's language and sent to both.
        if localize is not None:
            title, body = localize(sub.lang)
        payload = {"title": title, "body": body, "url": url, "tag": tag}
        outcome = await asyncio.to_thread(_send_one, sub, payload)
        if outcome == "gone":
            retire.append(sub.id)
        elif outcome == "sent":
            sent += 1

    if retire:
        await db.execute(
            update(PushSubscription)
            .where(PushSubscription.id.in_(retire))
            .values(failed_at=datetime.now(timezone.utc))
        )
        await db.commit()

    return sent
