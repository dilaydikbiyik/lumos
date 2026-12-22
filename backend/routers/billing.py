"""
Plans, checkout and the two stores' webhooks.

GET  /billing/plans        what each plan buys, and whether the web can sell it
GET  /billing/me           the reader's plan, where it came from, how to manage it
POST /billing/checkout     a hosted Lemon Squeezy checkout for plus or pro
POST /billing/webhook/lemonsqueezy   signed; moves the plan
POST /billing/webhook/revenuecat     shared secret; moves the plan

The webhooks answer 200 to anything they do not act on, so a store does not
retry an event that is not ours forever; they answer 401 only to a request
that failed verification.
"""
import asyncio
import json
import logging
from typing import Literal

from fastapi import APIRouter, Depends, HTTPException, Request
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from backend.config import settings
from backend.db.database import get_db
from backend.i18n import t
from backend.limiter import limiter
from backend.middleware.language import language
from backend.middleware.verify_clerk import get_current_user
from backend.models.user import User
from backend.repositories import user_repository
from backend.services import billing
from backend.services.ai_tiers import public_tiers

logger = logging.getLogger("lumos.billing")
router = APIRouter()


@router.get("/plans")
async def plans():
    return {"plans": public_tiers(), "web_checkout": billing.web_checkout_enabled()}


@router.get("/me")
@limiter.limit("30/minute")
async def my_plan(
    request: Request,
    user_id: str = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    user = await user_repository.get_or_create(db, user_id)
    portal_url = user.billing_portal_url
    if (
        user.plan != "free"
        and user.plan_source == billing.LEMONSQUEEZY
        and user.subscription_id
        and settings.LEMONSQUEEZY_API_KEY
    ):
        fresh = await asyncio.to_thread(billing.fetch_portal_url, user.subscription_id)
        if fresh:
            portal_url = fresh
    return {"plan": user.plan, "source": user.plan_source, "ends_at": user.plan_ends_at,
            "portal_url": portal_url}


class CheckoutRequest(BaseModel):
    plan: Literal["plus", "pro"]


@router.post("/checkout")
@limiter.limit("10/minute")
async def checkout(request: Request, body: CheckoutRequest,
                   user_id: str = Depends(get_current_user),
                   db: AsyncSession = Depends(get_db), lang: str = Depends(language)):
    if not billing.web_checkout_enabled():
        raise HTTPException(status_code=503, detail=t("billing.unavailable", lang))
    user = await user_repository.get_or_create(db, user_id)
    if user.plan_source == billing.REVENUECAT and user.plan != "free":
        # Already subscribed in the App Store: a second subscription on the
        # web would charge them twice for one plan.
        raise HTTPException(status_code=409, detail=t("billing.alreadyApple", lang))
    if user.plan_source == billing.LEMONSQUEEZY and user.plan != "free":
        # A second checkout is a second subscription, charged alongside the
        # first. Changing plan goes through the store's customer portal.
        raise HTTPException(status_code=409, detail=t("billing.alreadyWeb", lang))
    if user.plan_source == "admin" and user.plan != "free":
        order = {"free": 0, "plus": 1, "pro": 2}
        if order.get(body.plan, 0) <= order.get(user.plan, 0):
            raise HTTPException(status_code=409, detail=t("billing.alreadyWeb", lang))
    return_url = f"{settings.FRONTEND_URL.rstrip('/')}/plans?paid=1"
    try:
        url = await asyncio.to_thread(billing.create_checkout, user_id, user.email,
                                      body.plan, return_url)
    except Exception as exc:
        logger.warning("checkout failed (%s)", type(exc).__name__)
        raise HTTPException(status_code=503, detail=t("billing.unavailable", lang))
    return {"url": url}


async def _get_locked_user(db: AsyncSession, clerk_user_id: str) -> User | None:
    res = await db.execute(
        select(User).where(User.clerk_user_id == clerk_user_id).with_for_update()
    )
    return res.scalar_one_or_none()


async def _apply(db: AsyncSession, change: dict | None) -> dict:
    if not change:
        return {"handled": False}
    user = await _get_locked_user(db, change["user_id"])
    if user is None:
        logger.warning("billing event for unknown user")
        return {"handled": False}
    changed = billing.apply_change(user, change)
    await db.flush()
    logger.info("billing %s plan=%s applied=%s", change["source"], change["plan"], changed)
    return {"handled": changed}


async def _apply_many(db: AsyncSession, changes: list[dict]) -> dict:
    if not changes:
        return {"handled": False}

    # On RevenueCat TRANSFER events without entitlement_ids, inherit the active
    # RevenueCat plan (and any cancellation end date) from the source account(s)
    # after lapsing any expired plans, before revoking them.
    inherited_plan: str | None = None
    inherited_sub: str | None = None
    inherited_ends_at: str | None = None
    order = {"free": 0, "plus": 1, "pro": 2}
    if any(c.get("plan") == "__inherit__" for c in changes):
        for c in changes:
            if c.get("transfer_role") != "from":
                continue
            src_user = await _get_locked_user(db, c["user_id"])
            if src_user:
                billing.lapse_if_ended(src_user)
            if src_user and src_user.plan_source == billing.REVENUECAT and src_user.plan != "free":
                if order.get(src_user.plan, 0) > order.get(inherited_plan or "free", 0):
                    inherited_plan = src_user.plan
                    inherited_sub = src_user.subscription_id
                    inherited_ends_at = src_user.plan_ends_at

    any_changed = False
    for change in changes:
        effective = change
        if change.get("plan") == "__inherit__":
            if not inherited_plan:
                continue
            effective = {
                **change,
                "plan": inherited_plan,
                "subscription_id": change.get("subscription_id") or inherited_sub,
                "ends_at": change.get("ends_at") or inherited_ends_at,
            }
        res = await _apply(db, effective)
        any_changed = any_changed or res["handled"]
    return {"handled": any_changed}


@router.post("/webhook/lemonsqueezy")
@limiter.limit("60/minute")
async def lemonsqueezy_webhook(request: Request, db: AsyncSession = Depends(get_db)):
    raw = await request.body()
    if not billing.lemonsqueezy_signature_ok(raw, request.headers.get("X-Signature", "")):
        raise HTTPException(status_code=401)
    try:
        payload = json.loads(raw)
    except ValueError:
        return {"handled": False}
    return await _apply(db, billing.lemonsqueezy_change(payload))


@router.post("/webhook/revenuecat")
@limiter.limit("60/minute")
async def revenuecat_webhook(request: Request, db: AsyncSession = Depends(get_db)):
    if not billing.revenuecat_auth_ok(request.headers.get("Authorization", "")):
        raise HTTPException(status_code=401)
    try:
        payload = await request.json()
    except ValueError:
        return {"handled": False}
    return await _apply_many(db, billing.revenuecat_changes(payload))
