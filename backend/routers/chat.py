import asyncio
import logging
from typing import Literal

from fastapi import APIRouter, Depends, HTTPException, Request
from pydantic import BaseModel, Field, ValidationError
from backend.schemas.limits import MAX_AMOUNT
from sqlalchemy.ext.asyncio import AsyncSession

from backend.config import settings
from backend.db.database import get_db
from backend.limiter import limiter
from backend.i18n import t
from backend.markets import get_market_pack
from backend.middleware.language import get_language
from backend.middleware.verify_clerk import get_current_user
from backend.repositories import user_repository
from backend.schemas.user_profile import RiskProfileAnswers
from backend.services import forecast_language
from backend.services.ai_service import chat as ai_chat, extract_profile

logger = logging.getLogger("lumos.chat")


def _note_if_predictive(reply: str, surface: str) -> None:
    """
    MEASURED, NOT ENFORCED — and the distinction is deliberate.

    advisor_prompt.txt forbids predicting market direction, and
    forecast_language can detect it. The news digest has that rule enforced:
    an item is dropped. A chat reply is not dropped, for two measured
    reasons.

    First, the cost is not comparable. A dropped news sentence leaves a card
    that renders fine without one — it returns None by design. A dropped
    chat reply leaves somebody who asked a question with nothing, which is
    worse than an imperfect answer.

    Second, the rule is not precise enough for long prose. Checked against
    this app's 239 translated strings it fired on 12; adding negation
    handling brought that to 3, and those 3 are the word's non-market
    senses ("unpredictable income", "when will you need this money"). On a
    one-sentence digest item that residue is acceptable. A chat reply is
    many sentences, so the chance one of them trips it grows with the
    length of the answer — and the longest, most careful answers would be
    the likeliest to be destroyed.

    So it is logged. The prompt's rule becomes measurable rather than
    merely stated, and if it turns out to fire often that is worth knowing
    before deciding to enforce it. Markers only, never the reply text.
    """
    if forecast_language.is_forecast(reply):
        logger.info("chat reply reads as predictive surface=%s markers=%s",
                    surface, forecast_language.markers_in(reply))


router = APIRouter()


class WhatIfRequest(BaseModel):
    question: str = Field(..., min_length=3, max_length=500)
    risk_score: float = Field(..., ge=1, le=10)
    budget: float = Field(..., gt=0, le=MAX_AMOUNT)


class ChatMessage(BaseModel):
    role: Literal["user", "assistant"]
    content: str = Field(..., min_length=1, max_length=4000)


class ChatRequest(BaseModel):
    # Cap history length — blocks context-stuffing and runaway token cost
    messages: list[ChatMessage] = Field(..., min_length=1, max_length=80)


class ChatResponse(BaseModel):
    reply: str


@router.post("", response_model=ChatResponse)
@limiter.limit("20/minute")
async def chat_endpoint(
    request: Request,
    body: ChatRequest,
    user_id: str = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Multi-turn chat with the Lumos AI assistant. Requires a valid Clerk JWT."""
    from backend.services.ai_tiers import get_tier

    user = await user_repository.get_or_create(db, user_id)
    tier = get_tier(user.plan)
    # In development use the settings limit (9999) instead of the tier limit
    effective_quota = settings.DAILY_MESSAGE_QUOTA if settings.APP_ENV == "development" else tier["daily_quota"]
    allowed = await user_repository.consume_quota(db, user_id, effective_quota)
    if not allowed:
        raise HTTPException(
            status_code=429,
            detail=(
                t("error.quota", get_language(request), quota=tier["daily_quota"])
            ),
        )
    messages = [m.model_dump() for m in body.messages]
    # ai_chat uses blocking I/O (httpx sync + google-genai SDK) — run in a
    # thread pool so the async event loop stays free for other requests.
    reply = await asyncio.to_thread(
        ai_chat, messages, user.plan, "profiling", "",
        get_language(request), user.market or "TR", user_id,
    )
    _note_if_predictive(reply, "profiling")
    return {"reply": reply}


def _advisor_context(user) -> str:
    """
    A compact 'USER CONTEXT' block so the advisor answers personally.

    English on purpose: this is instruction text for the model, not copy for
    the reader. Written in Turkish it pulled replies into Turkish however the
    system prompt was set, which is how an English reader ended up chatting
    with a Turkish advisor.
    """
    lines = []
    if user.risk_score is not None:
        lines.append(f"- Risk score: {user.risk_score}/10")
    if user.budget:
        currency = get_market_pack(user.market).currency
        lines.append(f"- Budget: {user.budget:,.0f} {currency}")
    if user.time_horizon:
        lines.append(f"- Time horizon: {user.time_horizon}")
    if user.goal:
        lines.append(f"- Goal: {user.goal}")
    if user.experience:
        lines.append(f"- Experience: {user.experience}")
    if user.investment_path:
        lines.append(f"- Chosen path: {user.investment_path}")
    if user.primary_fear:
        lines.append(f"- Fear stated at onboarding: {user.primary_fear}")
    if user.market:
        lines.append(f"- Market they invest in: {user.market}")
    if not lines:
        return "\n\nUSER CONTEXT: (this user has not completed a risk profile yet.)\n"
    return "\n\nUSER CONTEXT (this user's real profile):\n" + "\n".join(lines) + "\n"


@router.post("/advisor", response_model=ChatResponse)
@limiter.limit("20/minute")
async def advisor_endpoint(
    request: Request,
    body: ChatRequest,
    user_id: str = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Free-form education assistant reachable from anywhere (NOT the risk quiz)."""
    from backend.services.ai_tiers import get_tier

    user = await user_repository.get_or_create(db, user_id)
    tier = get_tier(user.plan)
    effective_quota = settings.DAILY_MESSAGE_QUOTA if settings.APP_ENV == "development" else tier["daily_quota"]
    allowed = await user_repository.consume_quota(db, user_id, effective_quota)
    if not allowed:
        raise HTTPException(
            status_code=429,
            detail=(
                t("error.quota", get_language(request), quota=tier["daily_quota"])
            ),
        )
    messages = [m.model_dump() for m in body.messages]
    context = _advisor_context(user)
    # ai_chat is synchronous (blocking I/O) — run off the event loop
    reply = await asyncio.to_thread(
        ai_chat, messages, user.plan, "advisor", context,
        get_language(request), user.market or "TR", user_id,
    )
    _note_if_predictive(reply, "advisor")
    return {"reply": reply}


@router.post("/extract-profile", response_model=RiskProfileAnswers)
@limiter.limit("10/minute")
async def extract_profile_endpoint(
    request: Request,
    body: ChatRequest,
    user_id: str = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """
    Extract structured risk-profile answers from a completed profiling
    conversation (frontend calls this after seeing [PROFILE_COMPLETE]).
    Validation against RiskProfileAnswers happens via the response model.
    """
    from backend.services.ai_tiers import get_tier

    user = await user_repository.get_or_create(db, user_id)
    tier = get_tier(user.plan)
    effective_quota = settings.DAILY_MESSAGE_QUOTA if settings.APP_ENV == "development" else tier["daily_quota"]
    allowed = await user_repository.consume_quota(db, user_id, effective_quota)
    if not allowed:
        raise HTTPException(
            status_code=429,
            detail=t("error.quota", get_language(request), quota=tier["daily_quota"]),
        )
    messages = [m.model_dump() for m in body.messages]
    currency = get_market_pack(user.market or "TR").currency
    answers = await asyncio.to_thread(extract_profile, messages, get_language(request), currency)
    try:
        return RiskProfileAnswers(**answers)
    except ValidationError:
        raise HTTPException(
            status_code=422,
            detail=t("profile.extractIncomplete", get_language(request)),
        )


@router.post("/what-if")
@limiter.limit("15/minute")
async def what_if_endpoint(
    request: Request,
    body: WhatIfRequest,
    user_id: str = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """
    "What if?" assistant — tool-use: the AI never invents the math; it calls
    portfolio_engine for a real before/after and only narrates the result.
    """
    from backend.services.what_if import answer_what_if

    from backend.services.ai_tiers import get_tier

    # The reader's plan decides the quota here too, as in the two chats: a
    # paying reader was held to the free allowance on the what-if.
    user = await user_repository.get_or_create(db, user_id)
    tier = get_tier(user.plan)
    effective_quota = settings.DAILY_MESSAGE_QUOTA if settings.APP_ENV == "development" else tier["daily_quota"]
    allowed = await user_repository.consume_quota(db, user_id, effective_quota)
    if not allowed:
        raise HTTPException(
            status_code=429,
            detail=t("error.quota", get_language(request), quota=tier["daily_quota"]),
        )

    return await asyncio.to_thread(answer_what_if, body.question, body.risk_score,
                                   body.budget, user.market or "TR",
                                   get_language(request), user.investment_path,
                                   user.monthly_outgoings)
