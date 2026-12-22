"""
Billing: who has paid for which plan, and the two stores that tell us.

The plan table (ai_tiers.py) already decides what a plan buys — models,
daily quota. This module only decides WHICH plan a reader is on, from:

  * Lemon Squeezy (web) — a merchant of record: it sells, charges and pays
    the VAT in Türkiye, the US and Germany, and accepts an individual
    seller in Türkiye, which Stripe does not;
  * RevenueCat (iOS) — over Apple's in-app purchase, which the App Store
    requires for a digital subscription.

Each store's events are verified (an HMAC signature for Lemon Squeezy, a
shared Authorization value for RevenueCat) and only ever move a plan that
store granted: cancelling on the web never downgrades a plan bought in the
App Store, and the reverse.

A cancelled subscription keeps its plan until the paid period ends; the
store sends a separate "expired" event then, which returns the reader to
free. If that event never comes (a refund, a lost delivery), the plan lapses
on its own once plan_ends_at has passed — see lapse_if_ended.

Stores retry failed deliveries, so events arrive late and out of order. Two
rules keep a stale one from undoing a newer one:

  * every event carries the store's own timestamp, and one older than the
    last event applied from that store is dropped;
  * an event that ENDS a plan (expiry, cancellation) only acts on the
    subscription the reader is currently on — the expiry of an old
    subscription never cancels the one that replaced it.

A plan granted by an admin ("admin") is never lowered by a store event.
"""
import hashlib
import hmac
import logging
from datetime import datetime, timezone
from typing import Optional

from backend.config import settings

logger = logging.getLogger("lumos.billing")

LEMONSQUEEZY = "lemonsqueezy"
REVENUECAT = "revenuecat"
_LS_API = "https://api.lemonsqueezy.com/v1"

# Lemon Squeezy subscription statuses that still grant the plan. past_due is
# the store's retry window: the reader keeps access while their card is
# retried, which is what the store's own dunning emails promise them.
_LS_ACTIVE = {"active", "on_trial", "past_due", "cancelled"}
_LS_ENDED = {"expired", "unpaid", "paused"}

_RC_GRANT = {"INITIAL_PURCHASE", "RENEWAL", "PRODUCT_CHANGE", "UNCANCELLATION",
             "NON_RENEWING_PURCHASE", "SUBSCRIPTION_EXTENDED"}
_RC_END = {"EXPIRATION"}
_RC_CANCEL = {"CANCELLATION"}


def web_checkout_enabled() -> bool:
    return bool(settings.LEMONSQUEEZY_API_KEY and settings.LEMONSQUEEZY_STORE_ID
                and _variant_for("plus") and _variant_for("pro"))


def _variant_for(plan: str) -> str:
    return {"plus": settings.LEMONSQUEEZY_VARIANT_PLUS,
            "pro": settings.LEMONSQUEEZY_VARIANT_PRO}.get(plan, "")


def plan_for_variant(variant_id) -> Optional[str]:
    variant = str(variant_id or "")
    for plan in ("plus", "pro"):
        if variant and variant == _variant_for(plan):
            return plan
    return None


def create_checkout(clerk_user_id: str, email: Optional[str], plan: str,
                    return_url: str) -> str:
    """A hosted checkout URL for this reader and plan. The user id travels as
    custom data and comes back in every webhook, which is how a payment is
    tied to an account without trusting anything the browser says."""
    import httpx

    variant = _variant_for(plan)
    if not variant or not web_checkout_enabled():
        raise ValueError("web checkout is not configured")
    body = {"data": {
        "type": "checkouts",
        "attributes": {
            "checkout_data": {"custom": {"user_id": clerk_user_id},
                              **({"email": email} if email else {})},
            "product_options": {"redirect_url": return_url},
        },
        "relationships": {
            "store": {"data": {"type": "stores", "id": str(settings.LEMONSQUEEZY_STORE_ID)}},
            "variant": {"data": {"type": "variants", "id": str(variant)}},
        },
    }}
    res = httpx.post(f"{_LS_API}/checkouts", json=body, timeout=20, headers={
        "Accept": "application/vnd.api+json",
        "Content-Type": "application/vnd.api+json",
        "Authorization": f"Bearer {settings.LEMONSQUEEZY_API_KEY}",
    })
    res.raise_for_status()
    return res.json()["data"]["attributes"]["url"]


def _is_production_billing() -> bool:
    """True when sandbox/test-mode billing events must be refused."""
    return settings.APP_ENV == "production" and not settings.ALLOW_SANDBOX_BILLING


def fetch_portal_url(subscription_id: str) -> Optional[str]:
    """Fetch a fresh Lemon Squeezy customer portal URL (their pre-signed URLs
    expire after 24 hours). Cached for 6 hours so a live click always lands
    within the valid window without hitting Lemon Squeezy on every page load."""
    import httpx

    from backend.services import cache as cache_service

    if not (settings.LEMONSQUEEZY_API_KEY and subscription_id):
        return None
    cache_key = f"ls_portal:{subscription_id}"
    cached = cache_service.get(cache_key)
    if isinstance(cached, str) and cached:
        return cached
    try:
        res = httpx.get(
            f"{_LS_API}/subscriptions/{subscription_id}",
            timeout=10,
            headers={
                "Accept": "application/vnd.api+json",
                "Authorization": f"Bearer {settings.LEMONSQUEEZY_API_KEY}",
            },
        )
        if res.status_code != 200:
            return None
        url = (res.json().get("data") or {}).get("attributes", {}).get("urls", {}).get("customer_portal")
        if isinstance(url, str) and url:
            cache_service.set(cache_key, url, ttl=6 * 3600)
            return url
    except Exception as exc:
        logger.warning("portal url refresh failed (%s)", type(exc).__name__)
    return None


def cancel_web_subscription(subscription_id: str) -> bool:
    """Cancel a Lemon Squeezy subscription (account deletion). True when the
    store confirmed, the subscription no longer exists, or it is already
    cancelled/expired there."""
    import httpx

    if not (settings.LEMONSQUEEZY_API_KEY and subscription_id):
        return False
    headers = {
        "Accept": "application/vnd.api+json",
        "Authorization": f"Bearer {settings.LEMONSQUEEZY_API_KEY}",
    }
    try:
        res = httpx.delete(f"{_LS_API}/subscriptions/{subscription_id}", timeout=20, headers=headers)
    except httpx.HTTPError as exc:
        logger.warning("subscription cancel failed (%s)", type(exc).__name__)
        return False
    if res.status_code == 404:
        return True
    if res.status_code in (400, 422):
        # Lemon Squeezy refuses DELETE on an already-cancelled subscription.
        # Check current status so a reader who cancelled first is not blocked
        # from deleting their account.
        try:
            check = httpx.get(f"{_LS_API}/subscriptions/{subscription_id}", timeout=10, headers=headers)
            if check.status_code == 200:
                status = (check.json().get("data") or {}).get("attributes", {}).get("status")
                if status in ("cancelled", "expired"):
                    return True
        except Exception as exc:
            logger.debug("subscription status recheck failed (%s)", type(exc).__name__)
        logger.warning("subscription cancel refused (%s)", res.status_code)
        return False
    if res.status_code >= 400:
        logger.warning("subscription cancel refused (%s)", res.status_code)
        return False
    return True


def _iso_ms(value) -> Optional[int]:
    """Epoch milliseconds from an ISO-8601 string, or None."""
    if not isinstance(value, str) or not value:
        return None
    try:
        dt = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError:
        return None
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    return int(dt.timestamp() * 1000)


def lemonsqueezy_signature_ok(raw_body: bytes, signature: str) -> bool:
    secret = settings.LEMONSQUEEZY_WEBHOOK_SECRET
    if not secret or not signature:
        return False
    expected = hmac.new(secret.encode(), raw_body, hashlib.sha256).hexdigest()
    return hmac.compare_digest(expected, signature)


def revenuecat_auth_ok(header: str) -> bool:
    """RevenueCat sends the configured value as the Authorization header,
    with or without a "Bearer " prefix depending on how it was entered."""
    secret = settings.REVENUECAT_WEBHOOK_AUTH
    if not secret:
        return False
    value = header or ""
    return hmac.compare_digest(value, secret) or hmac.compare_digest(value, f"Bearer {secret}")


def lemonsqueezy_change(payload: dict) -> Optional[dict]:
    """What a Lemon Squeezy event means for the plan, or None to ignore it."""
    if not isinstance(payload, dict):
        return None
    meta = payload.get("meta") or {}
    data = payload.get("data") or {}
    if not isinstance(meta, dict) or not isinstance(data, dict):
        return None
    if data.get("type") != "subscriptions":
        return None
    attrs = data.get("attributes") or {}
    if not isinstance(attrs, dict):
        return None
    if _is_production_billing() and (meta.get("test_mode") is True or attrs.get("test_mode") is True):
        logger.info("ignoring Lemon Squeezy test_mode webhook in production")
        return None
    user_id = (meta.get("custom_data") or {}).get("user_id")
    status = attrs.get("status")
    if not isinstance(user_id, str) or not user_id or not status:
        return None
    change = {"user_id": user_id, "source": LEMONSQUEEZY,
              "subscription_id": str(data.get("id") or ""),
              "portal_url": (attrs.get("urls") or {}).get("customer_portal"),
              "ends_at": attrs.get("ends_at") if status == "cancelled" else None,
              "event_ms": _iso_ms(attrs.get("updated_at"))}
    if status in _LS_ENDED:
        return {**change, "plan": "free"}
    if status in _LS_ACTIVE:
        plan = plan_for_variant(attrs.get("variant_id"))
        return {**change, "plan": plan} if plan else None
    return None


def _rc_entitlement_plan(event: dict) -> Optional[str]:
    entitlements = set(event.get("entitlement_ids") or [])
    return "pro" if "pro" in entitlements else "plus" if "plus" in entitlements else None


def revenuecat_changes(payload: dict) -> list[dict]:
    """What a RevenueCat event means for one or more users' plans.

    Most events affect one `app_user_id`. A `TRANSFER` (iOS Restore Purchases
    onto another account) carries `transferred_from` and `transferred_to` lists
    and moves the entitlement from the old account(s) to the new one(s).
    """
    if not isinstance(payload, dict):
        return []
    event = payload.get("event") or {}
    if not isinstance(event, dict):
        return []
    if _is_production_billing() and str(event.get("environment") or "").upper() != "PRODUCTION":
        logger.info("ignoring non-PRODUCTION RevenueCat webhook in production (env=%s)",
                    event.get("environment"))
        return []
    kind = event.get("type")
    if not kind:
        return []

    event_ms = (
        event.get("event_timestamp_ms")
        if isinstance(event.get("event_timestamp_ms"), int)
        else None
    )
    sub_id = event.get("original_transaction_id") or event.get("id")
    plan = _rc_entitlement_plan(event)

    if kind == "TRANSFER":
        from_ids = [
            u for u in (event.get("transferred_from") or [])
            if isinstance(u, str) and u and not u.startswith("$RCAnonymousID:")
        ]
        to_ids = [
            u for u in (event.get("transferred_to") or [])
            if isinstance(u, str) and u and not u.startswith("$RCAnonymousID:")
        ]
        if not from_ids and not to_ids:
            return []
        changes: list[dict] = []
        for uid in from_ids:
            changes.append({
                "user_id": uid,
                "source": REVENUECAT,
                "subscription_id": sub_id,
                "portal_url": None,
                "ends_at": None,
                "event_ms": event_ms,
                "plan": "free",
                "force_transfer": True,
                "transfer_role": "from",
            })
        for uid in to_ids:
            changes.append({
                "user_id": uid,
                "source": REVENUECAT,
                "subscription_id": sub_id,
                "portal_url": None,
                "ends_at": None,
                "event_ms": event_ms,
                "plan": plan or "__inherit__",
                "force_transfer": True,
                "transfer_role": "to",
            })
        return changes

    user_id = event.get("app_user_id")
    if not isinstance(user_id, str) or not user_id:
        return []
    change = {
        "user_id": user_id,
        "source": REVENUECAT,
        "subscription_id": sub_id,
        "portal_url": None,
        "ends_at": None,
        "event_ms": event_ms,
    }
    if kind in _RC_END:
        return [{**change, "plan": "free"}]
    if kind in _RC_CANCEL:
        ms = event.get("expiration_at_ms")
        now_ms = int(datetime.now(timezone.utc).timestamp() * 1000)
        if isinstance(ms, (int, float)) and ms <= now_ms:
            # Immediate refund / already-elapsed cancellation: drop to free now.
            return [{**change, "plan": "free"}]
        ends = (
            datetime.fromtimestamp(ms / 1000, tz=timezone.utc).isoformat()
            if isinstance(ms, (int, float))
            else None
        )
        return [{**change, "plan": plan or "__keep__", "ends_at": ends}]
    if kind in _RC_GRANT and plan:
        return [{**change, "plan": plan}]
    return []


def revenuecat_change(payload: dict) -> Optional[dict]:
    """Single-user convenience wrapper around `revenuecat_changes`."""
    changes = revenuecat_changes(payload)
    return changes[0] if changes else None


def apply_change(user, change: dict) -> bool:
    """Set the plan on `user`. False when the event is ignored: it belongs to
    a plan this store did not grant, it is older than one already applied,
    or it ends a subscription the reader is no longer on."""
    source = change["source"]
    marks = dict(user.billing_event_marks or {})
    prev_mark = marks.get(source) or 0
    event_ms = change.get("event_ms")
    if prev_mark:
        if event_ms is None and not change.get("force_transfer"):
            return False
        if event_ms is not None and event_ms <= prev_mark:
            return False

    target_plan = change["plan"]
    if target_plan == "__keep__":
        if user.plan_source == source and user.plan != "free":
            target_plan = user.plan
        else:
            return False

    ends = target_plan == "free" or change.get("ends_at") is not None
    if (
        not change.get("force_transfer")
        and ends
        and user.plan_source == source
        and user.subscription_id
        and change.get("subscription_id")
        and change["subscription_id"] != user.subscription_id
    ):
        return False  # an old subscription ending; the current one is untouched

    if target_plan == "free":
        if user.plan_source not in (None, source):
            return False
        user.plan = "free"
        user.plan_source = None
        user.plan_ends_at = None
        user.subscription_id = None
        user.billing_portal_url = None
    else:
        if user.plan_source not in (None, source) and user.plan != "free":
            # Paying in the other store, or granted by an admin: keep the
            # better of the two. If the other store's plan is already cancelled
            # (ends_at set) and not admin-granted, allow a same-tier switch to
            # the new store so access does not drop when the old store expires.
            order = {"free": 0, "plus": 1, "pro": 2}
            cur_rank = order.get(user.plan, 0)
            new_rank = order.get(target_plan, 0)
            same_tier_after_cancel = (
                new_rank == cur_rank
                and user.plan_source != "admin"
                and user.plan_ends_at is not None
                and change.get("ends_at") is None
            )
            if new_rank < cur_rank or (new_rank == cur_rank and not same_tier_after_cancel):
                return False
        switching_source = user.plan_source != source
        user.plan = target_plan
        user.plan_source = source
        user.plan_ends_at = change.get("ends_at")
        if switching_source:
            user.subscription_id = change.get("subscription_id")
            user.billing_portal_url = change.get("portal_url") or None
        else:
            user.subscription_id = change.get("subscription_id") or user.subscription_id
            if change.get("portal_url"):
                user.billing_portal_url = change["portal_url"]

    if event_ms is not None:
        marks[source] = event_ms
        user.billing_event_marks = marks  # reassigned: JSON columns track assignment
    return True


def lapse_if_ended(user, now: Optional[datetime] = None) -> bool:
    """Return a store plan to free once its paid period is over.

    The store's "expired" event normally does this. A refund, or a delivery
    that never arrives, would otherwise leave the plan paid for ever. Admin
    grants have no end date and are untouched."""
    if user.plan == "free" or user.plan_source not in (LEMONSQUEEZY, REVENUECAT):
        return False
    ends_ms = _iso_ms(user.plan_ends_at)
    now_ms = int((now or datetime.now(timezone.utc)).timestamp() * 1000)
    if ends_ms is None or ends_ms > now_ms:
        return False
    user.plan = "free"
    user.plan_source = None
    user.plan_ends_at = None
    user.subscription_id = None
    user.billing_portal_url = None
    return True
