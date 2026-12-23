"""
Browser subscriptions: handing out the public key, and taking a grant back.

The subscription flow is three steps and only the middle one is ours. The
browser asks the OS for permission, the browser talks to its own push
service and gets an endpoint, and then it tells us. We never see the
permission dialog and cannot trigger it from here.
"""
import asyncio
import logging
from datetime import datetime, timedelta, timezone
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query, Request
from pydantic import BaseModel, Field, field_validator
from sqlalchemy import delete, or_, select, update
from sqlalchemy.ext.asyncio import AsyncSession
from typing import Literal

from backend.config import settings
from backend.i18n import t
from backend.limiter import limiter
from backend.services.behavior_coach import drop_message, rise_message

from backend.db.database import get_db
from backend.middleware.language import language
from backend.middleware.verify_clerk import get_current_user
from backend.models.device_push_token import DevicePushToken
from backend.models.push_subscription import PushSubscription
from backend.models.user import User
from backend.repositories import user_repository
from backend.services import native_push_service, push_service

router = APIRouter()
logger = logging.getLogger("lumos.push")

# Cap active push subscriptions per reader to prevent outbound amplification.
MAX_SUBSCRIPTIONS_PER_USER = 10


class SubscriptionKeys(BaseModel):
    p256dh: str = Field(min_length=1, max_length=255)
    auth: str = Field(min_length=1, max_length=255)


class SubscribeRequest(BaseModel):
    endpoint: str = Field(min_length=1, max_length=2000)
    keys: SubscriptionKeys

    @field_validator("endpoint")
    @classmethod
    def _check_endpoint(cls, value: str) -> str:
        if not push_service.is_valid_push_endpoint(value):
            raise ValueError("Invalid push service endpoint")
        return value


class DeviceTokenRequest(BaseModel):
    platform: Literal["ios", "android"]
    token: str = Field(min_length=16, max_length=512)

    @field_validator("token")
    @classmethod
    def _check_token(cls, value: str) -> str:
        if not native_push_service.is_valid_device_token("ios", value):
            raise ValueError("Invalid native push device token")
        return value


@router.get("/public-key")
async def get_public_key():
    """
    The applicationServerKey, and whether this deployment can send at all.

    `available: false` is the honest answer for a deployment with no VAPID
    keys, and the frontend uses it to not offer notifications rather than
    offering them and failing at the last step — which would spend the
    reader's permission on nothing.
    """
    return {
        "available": push_service.is_configured(),
        "public_key": push_service.public_key(),
        "native_available": native_push_service.is_configured(),
    }


@router.post("/subscribe")
@limiter.limit("10/minute")
async def subscribe(
    request: Request,
    body: SubscribeRequest,
    user_id: str = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
    lang: str = Depends(language),
):
    """
    Record one browser's grant, or update it in place.

    Keyed on the ENDPOINT, not the user: browsers reissue endpoints, and a
    reader who reinstalls would otherwise accumulate dead rows that get
    retried on every market move. The endpoint is also how a device moving
    between two accounts on a shared phone lands on the right user rather
    than notifying the previous one.
    """
    user = await user_repository.get_or_create(db, user_id)

    existing = (await db.execute(
        select(PushSubscription).where(PushSubscription.endpoint == body.endpoint)
    )).scalar_one_or_none()

    if existing:
        existing.user_id = user.id
        existing.p256dh = body.keys.p256dh
        existing.auth = body.keys.auth
        existing.lang = lang
        # A re-subscribe is the browser saying it is alive again, so an
        # earlier retirement is lifted rather than leaving the reader
        # permanently silent after one lapsed grant.
        existing.failed_at = None
    else:
        # Cap active subscriptions per reader so nobody can accumulate
        # unbounded fan-out rows; evict the oldest row if at the cap.
        active_ids = (await db.execute(
            select(PushSubscription.id)
            .where(
                PushSubscription.user_id == user.id,
                PushSubscription.failed_at.is_(None),
            )
            .order_by(PushSubscription.id.asc())
        )).scalars().all()
        if len(active_ids) >= MAX_SUBSCRIPTIONS_PER_USER:
            evict = active_ids[: len(active_ids) - MAX_SUBSCRIPTIONS_PER_USER + 1]
            await db.execute(
                delete(PushSubscription).where(PushSubscription.id.in_(evict))
            )

        # In a savepoint: a double tap or a retried request can insert the
        # same endpoint twice, and the unique constraint then failed the
        # second one with a 500. Update the winning row with the latest keys.
        from sqlalchemy.exc import IntegrityError

        try:
            async with db.begin_nested():
                db.add(PushSubscription(
                    user_id=user.id, endpoint=body.endpoint,
                    p256dh=body.keys.p256dh, auth=body.keys.auth, lang=lang,
                ))
        except IntegrityError:
            winner = (await db.execute(
                select(PushSubscription).where(PushSubscription.endpoint == body.endpoint)
            )).scalar_one_or_none()
            if winner:
                winner.user_id = user.id
                winner.p256dh = body.keys.p256dh
                winner.auth = body.keys.auth
                winner.lang = lang
                winner.failed_at = None

    await db.commit()
    return {"subscribed": True}


@router.delete("/subscribe")
@limiter.limit("10/minute")
async def unsubscribe(
    request: Request,
    endpoint: str = Query(..., min_length=1, max_length=2000),
    user_id: str = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """
    Withdraw a grant, for real.

    DELETED rather than flagged. `failed_at` means "the push service says
    this browser is gone"; a reader turning notifications off is a
    different fact, and conflating them would let a re-subscribe silently
    revive something they switched off on purpose.
    """
    user = await user_repository.get_or_create(db, user_id)
    await db.execute(
        delete(PushSubscription).where(
            PushSubscription.endpoint == endpoint,
            PushSubscription.user_id == user.id,
        )
    )
    await db.commit()
    return {"subscribed": False}


@router.post("/device-token")
@limiter.limit("10/minute")
async def register_device_token(
    request: Request,
    body: DeviceTokenRequest,
    user_id: str = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
    lang: str = Depends(language),
):
    """Register or refresh a native mobile push token (APNs on iOS, FCM on Android)."""
    user = await user_repository.get_or_create(db, user_id)

    existing = (await db.execute(
        select(DevicePushToken).where(DevicePushToken.token == body.token)
    )).scalar_one_or_none()

    if existing:
        existing.user_id = user.id
        existing.platform = body.platform
        existing.lang = lang
        existing.failed_at = None
    else:
        active_ids = (await db.execute(
            select(DevicePushToken.id)
            .where(
                DevicePushToken.user_id == user.id,
                DevicePushToken.failed_at.is_(None),
            )
            .order_by(DevicePushToken.id.asc())
        )).scalars().all()
        if len(active_ids) >= MAX_SUBSCRIPTIONS_PER_USER:
            evict = active_ids[: len(active_ids) - MAX_SUBSCRIPTIONS_PER_USER + 1]
            await db.execute(
                delete(DevicePushToken).where(DevicePushToken.id.in_(evict))
            )

        from sqlalchemy.exc import IntegrityError

        try:
            async with db.begin_nested():
                db.add(DevicePushToken(
                    user_id=user.id,
                    platform=body.platform,
                    token=body.token,
                    lang=lang,
                ))
        except IntegrityError:
            winner = (await db.execute(
                select(DevicePushToken).where(DevicePushToken.token == body.token)
            )).scalar_one_or_none()
            if winner:
                winner.user_id = user.id
                winner.platform = body.platform
                winner.lang = lang
                winner.failed_at = None

    await db.commit()
    return {"registered": True}


@router.delete("/device-token")
@limiter.limit("10/minute")
async def unregister_device_token(
    request: Request,
    token: str = Query(..., min_length=16, max_length=512),
    user_id: str = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Remove a native mobile push token for the current user."""
    user = await user_repository.get_or_create(db, user_id)
    await db.execute(
        delete(DevicePushToken).where(
            DevicePushToken.token == token,
            DevicePushToken.user_id == user.id,
        )
    )
    await db.commit()
    return {"registered": False}


# The minimum move worth waking somebody for. Same threshold the chart uses
# to decide whether to show a grounding note at all: below this the honest
# response is silence, and an app that pings about a 0.4% wobble teaches the
# reader to turn notifications off — which costs the coach its only carrier.
MARKET_SWEEP_MIN_PCT = 5.0

# A browser told something within this window is left alone. The sweep runs
# on whatever schedule the external cron happens to use, and without this a
# cron set to five minutes would send the same drop twelve times an hour.
NOTIFY_COOLDOWN_HOURS = 20


@router.post("/market-sweep")
@limiter.limit("10/minute")
async def market_sweep(
    request: Request,
    db: AsyncSession = Depends(get_db),
):
    """
    Check every subscribed reader's own portfolio and notify the ones whose
    money actually moved.

    Triggered by an EXTERNAL cron, because a free Render instance has no
    scheduler — and because the same request keeps the instance awake, which
    it needs anyway. One free uptime pinger does both jobs.

    Authenticated by a shared secret rather than a user token: there is no
    user making this request. An empty CRON_SECRET disables the endpoint
    outright instead of leaving it open, since an unauthenticated sweep
    would let anyone make the app notify every reader at will.

    Per-reader, never broadcast. "The market dropped" is not a fact about
    somebody who holds nothing, and the message itself is keyed to the loss
    tolerance THEY stated.
    """
    secret = settings.CRON_SECRET
    # Constant-time: a plain != leaks how many leading characters matched.
    import hmac

    if not secret or not hmac.compare_digest(request.headers.get("X-Lumos-Cron", ""), secret):
        raise HTTPException(status_code=404)

    web_ready = push_service.is_configured()
    native_ready = native_push_service.is_configured()
    if not (web_ready or native_ready):
        return {"checked": 0, "notified": 0, "reason": "push not configured"}

    cutoff = datetime.now(timezone.utc) - timedelta(hours=NOTIFY_COOLDOWN_HOURS)
    subs: list[PushSubscription] = []
    if web_ready:
        subs = list((await db.execute(
            select(PushSubscription).where(
                PushSubscription.failed_at.is_(None),
                or_(PushSubscription.last_notified_at.is_(None),
                    PushSubscription.last_notified_at < cutoff),
            )
        )).scalars().all())

    device_tokens: list[DevicePushToken] = []
    if native_ready:
        device_tokens = list((await db.execute(
            select(DevicePushToken).where(
                DevicePushToken.failed_at.is_(None),
                or_(DevicePushToken.last_notified_at.is_(None),
                    DevicePushToken.last_notified_at < cutoff),
            )
        )).scalars().all())

    checked = 0
    notified = 0
    # Grouped by user so a reader with a phone and a laptop costs one price
    # lookup rather than two.
    by_user_web: dict[int, list[PushSubscription]] = {}
    for sub in subs:
        by_user_web.setdefault(sub.user_id, []).append(sub)
    by_user_native: dict[int, list[DevicePushToken]] = {}
    for dev in device_tokens:
        by_user_native.setdefault(dev.user_id, []).append(dev)

    # Batch-load all candidate users and their holdings up front (2 queries
    # total instead of 2*N inside the sweep loop).
    user_ids = list(dict.fromkeys([*by_user_web, *by_user_native]))
    users_by_id: dict[int, User] = {}
    holdings_by_user: dict[int, list] = {}
    if user_ids:
        from backend.models.holding import Holding

        user_rows = (await db.execute(
            select(User).where(User.id.in_(user_ids))
        )).scalars().all()
        users_by_id = {u.id: u for u in user_rows}
        holding_rows = (await db.execute(
            select(Holding).where(Holding.user_id.in_(user_ids))
        )).scalars().all()
        for h in holding_rows:
            holdings_by_user.setdefault(h.user_id, []).append(h)

    for uid in user_ids:
        web_rows = by_user_web.get(uid, [])
        native_rows = by_user_native.get(uid, [])
        checked += 1
        user = users_by_id.get(uid)
        if user is None:
            continue
        try:
            if _portfolio_move_pct is _DEFAULT_PORTFOLIO_MOVE_PCT:
                user_holdings = holdings_by_user.get(uid) or []
                if not user_holdings:
                    continue
                move = await _portfolio_move_pct_for_holdings(user_holdings, user.market or "TR")
            else:
                move = await _portfolio_move_pct(db, uid, user.market or "TR")
        except Exception:
            # One reader's missing price data must not end the sweep for
            # everybody after them.
            logger.warning("sweep: move unavailable for user %s", uid)
            continue

        if move is None or abs(move) < MARKET_SWEEP_MIN_PCT:
            continue

        compose = drop_message if move < 0 else rise_message
        localize = lambda lang, _c=compose, _lt=user.loss_tolerance or "medium": (  # noqa: E731
            t("push.move_title", lang), _c(_lt, lang=lang)
        )
        sent_web = 0
        if web_rows:
            sent_web = await push_service.send_to_user(
                db, uid,
                localize=localize,
                url="/holdings",
                tag="lumos-market-move",
                subscriptions=web_rows,
            )
        sent_native = 0
        if native_rows:
            sent_native = await native_push_service.send_to_user(
                db, uid,
                localize=localize,
                url="/holdings",
                tag="lumos-market-move",
                tokens=native_rows,
            )

        if sent_web or sent_native:
            notified += 1
            now = datetime.now(timezone.utc)
            if sent_web and web_rows:
                await db.execute(
                    update(PushSubscription)
                    .where(
                        PushSubscription.id.in_([r.id for r in web_rows]),
                        PushSubscription.failed_at.is_(None),
                    )
                    .values(last_notified_at=now)
                )
            if sent_native and native_rows:
                await db.execute(
                    update(DevicePushToken)
                    .where(
                        DevicePushToken.id.in_([r.id for r in native_rows]),
                        DevicePushToken.failed_at.is_(None),
                    )
                    .values(last_notified_at=now)
                )
            await db.commit()

    return {"checked": checked, "notified": notified}


async def _portfolio_move_pct_for_holdings(
    holdings: list, market: str = "TR"
) -> Optional[float]:
    from backend.markets import get_market_pack
    from backend.services.portfolio_history import portfolio_value_history

    if not holdings:
        return None
    ccy = get_market_pack(market).currency
    history = await asyncio.to_thread(
        portfolio_value_history, holdings, 30, ccy, market
    )
    series = history.get("series") or []
    if len(series) < 2:
        return None
    return history.get("change_pct")


async def _portfolio_move_pct(db: AsyncSession, user_id: int,
                              market: str = "TR") -> Optional[float]:
    """The reader's OWN portfolio move over the last month, in their own
    currency, or None. It defaulted to lira for everybody: a US reader's -4.1%
    month read as -2.4% once the lira's fall was netted in, on the one number
    that decides whether they are told about a drop."""
    from backend.repositories import holding_repository

    holdings = await holding_repository.list_for_user(db, user_id)
    return await _portfolio_move_pct_for_holdings(holdings, market)


_DEFAULT_PORTFOLIO_MOVE_PCT = _portfolio_move_pct
