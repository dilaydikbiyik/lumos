import asyncio
import logging
from datetime import datetime, timezone

from fastapi import APIRouter, Depends, Query, Request
from pydantic import BaseModel, Field
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from backend.auth import permissions as perms
from backend.db.database import get_db
from backend.limiter import limiter
from backend.middleware.require_role import require_permission
from backend.models.holding import Holding
from backend.models.user import User
from backend.services import clerk_service

router = APIRouter()
logger = logging.getLogger("lumos.admin")


@router.get("/stats")
@limiter.limit("30/minute")
async def admin_stats(
    request: Request,
    user_id: str = Depends(require_permission(perms.STATS_READ)),
    db: AsyncSession = Depends(get_db),
):
    """Operations summary: user/holding volume, today's AI usage."""
    total_users = (await db.execute(select(func.count(User.id)))).scalar()
    profiled_users = (await db.execute(
        select(func.count(User.id)).where(User.risk_score.is_not(None))
    )).scalar()
    total_holdings = (await db.execute(select(func.count(Holding.id)))).scalar()

    today = datetime.now(timezone.utc).date().isoformat()
    messages_today = (await db.execute(
        select(func.coalesce(func.sum(User.quota_used), 0)).where(User.quota_date == today)
    )).scalar()

    # Every user in a bucket, so the buckets sum to total_users; those who
    # have not chosen a path are counted as "none" rather than left out.
    by_path = {(path or "none"): count for path, count in (await db.execute(
        select(User.investment_path, func.count(User.id)).group_by(User.investment_path)
    )).all()}

    return {
        "total_users": total_users,
        "profiled_users": profiled_users,
        "total_holdings": total_holdings,
        "ai_messages_today": messages_today,
        "users_by_path": by_path,
    }


class PlanUpdate(BaseModel):
    plan: str = Field(min_length=1, max_length=32)


class RoleUpdate(BaseModel):
    role: str = Field(min_length=1, max_length=32)


@router.patch("/users/{clerk_user_id}/plan")
@limiter.limit("30/minute")
async def set_user_plan(
    request: Request,
    clerk_user_id: str,
    body: PlanUpdate,
    admin_id: str = Depends(require_permission(perms.PLANS_WRITE)),
    db: AsyncSession = Depends(get_db),
):
    """
    Billing integration point: a payment webhook (Stripe/Iyzico) or an
    admin flips the plan — model chain and quota adapt automatically.
    """
    from fastapi import HTTPException

    from backend.i18n import t
    from backend.middleware.language import get_language
    from backend.repositories import user_repository
    from backend.services.ai_tiers import AI_TIERS

    lang = get_language(request)
    if body.plan not in AI_TIERS:
        raise HTTPException(status_code=422, detail=t("admin.unknownPlan", lang))

    # Look up, never create: a typo in the id used to make a new account.
    user = await user_repository.get_by_clerk_id(db, clerk_user_id)
    if user is None:
        raise HTTPException(status_code=404, detail=t("admin.userNotFound", lang))
    previous = user.plan
    user.plan = body.plan
    # Recorded so a store event cannot lower an admin grant (and so a later
    # store "expired" cannot drop it to free) — services/billing.py.
    user.plan_source = None if body.plan == "free" else "admin"
    user.plan_ends_at = None
    if body.plan == "free":
        user.subscription_id = None
        user.billing_portal_url = None
    await db.flush()
    logger.info(
        "plan_changed actor=%s target=%s from=%s to=%s",
        admin_id, clerk_user_id, previous, body.plan,
    )
    return {"clerk_user_id": clerk_user_id, "plan": user.plan}


# ── Role administration ───────────────────────────────────────────────────────

@router.get("/roles")
async def list_roles(
    user_id: str = Depends(require_permission(perms.USERS_READ)),
):
    """The role table itself, so the client never hard-codes what a role means."""
    return {
        "roles": [
            {"name": r.name, "permissions": list(r.permissions)}
            for r in perms.describe_roles()
        ],
        "assignable": list(perms.ASSIGNABLE_ROLES),
    }


@router.get("/users")
@limiter.limit("30/minute")
async def list_users(
    request: Request,
    q: str = Query("", max_length=200),
    limit: int = Query(50, ge=1, le=200),
    user_id: str = Depends(require_permission(perms.USERS_READ)),
    db: AsyncSession = Depends(get_db),
):
    """
    Who exists and what they can do. Deliberately thin: identity, access and
    the two numbers that explain a support ticket — never someone's holdings.
    """
    limit = max(1, min(limit, 200))
    stmt = select(User).order_by(User.id.desc()).limit(limit)
    if q.strip():
        # "_" and "%" are wildcards in LIKE; escaped, so searching for "_"
        # finds ids containing an underscore rather than every user.
        term = q.strip().replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")
        needle = f"%{term}%"
        stmt = select(User).where(
            User.email.ilike(needle, escape="\\") | User.clerk_user_id.ilike(needle, escape="\\")
        ).order_by(User.id.desc()).limit(limit)

    rows = (await db.execute(stmt)).scalars().all()

    # Clerk owns identity, so the email column stays empty until someone asks
    # for it. Filling the gaps here and writing them back means this costs one
    # outbound call the first time a row is listed and nothing afterwards —
    # and never anything on a signed-in user's own requests.
    missing = [u.clerk_user_id for u in rows if not u.email]
    if missing:
        profiles = await asyncio.to_thread(clerk_service.fetch_profiles, missing)
        for u in rows:
            profile = profiles.get(u.clerk_user_id)
            if profile and profile.get("email"):
                u.email = profile["email"]
        if profiles:
            await db.flush()

    return [
        {
            "clerk_user_id": u.clerk_user_id,
            "email": u.email,
            "role": u.role,
            "plan": u.plan,
            "market": u.market,
            "has_profile": u.risk_score is not None,
        }
        for u in rows
    ]


@router.patch("/users/{clerk_user_id}/role")
@limiter.limit("30/minute")
async def set_user_role(
    clerk_user_id: str,
    body: RoleUpdate,
    request: Request,
    admin_id: str = Depends(require_permission(perms.ROLES_WRITE)),
    db: AsyncSession = Depends(get_db),
):
    """
    Grant or withdraw access from inside the app.

    Two guards, both about not locking everyone out of a running system:
    an admin cannot demote themselves (the classic way to lose the only
    account that can undo it), and the last remaining admin cannot be
    demoted by anyone.
    """
    from fastapi import HTTPException

    from backend.i18n import t
    from backend.middleware.language import get_language
    from backend.repositories import user_repository

    lang = get_language(request)

    if body.role not in perms.ASSIGNABLE_ROLES:
        raise HTTPException(
            status_code=422,
            detail=t("error.unknown_role", lang,
                     roles=", ".join(perms.ASSIGNABLE_ROLES)),
        )

    target = await user_repository.get_by_clerk_id(db, clerk_user_id)
    if target is None:
        raise HTTPException(status_code=404, detail=t("admin.userNotFound", lang))

    if target.role == perms.ADMIN and body.role != perms.ADMIN:
        if clerk_user_id == admin_id:
            raise HTTPException(
                status_code=409, detail=t("error.self_demote", lang)
            )
        # Lock admin rows before counting so two admins demoting each other
        # concurrently cannot both commit and leave zero admins.
        admin_ids = (await db.execute(
            select(User.id).where(User.role == perms.ADMIN).with_for_update()
        )).scalars().all()
        if len(admin_ids) <= 1:
            raise HTTPException(
                status_code=409, detail=t("error.last_admin", lang)
            )

    previous = target.role
    target.role = body.role
    await db.flush()

    # Who changed whose access, and when. A role change that leaves no trace
    # is the one thing about RBAC you cannot reconstruct afterwards.
    logger.info(
        "role_changed actor=%s target=%s from=%s to=%s",
        admin_id, clerk_user_id, previous, body.role,
    )
    return {
        "clerk_user_id": clerk_user_id,
        "role": target.role,
        "permissions": sorted(perms.permissions_for(target.role)),
    }
