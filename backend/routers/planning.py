import asyncio
import logging

from typing import Literal

from fastapi import APIRouter, Depends, Query, Request
from pydantic import BaseModel, Field
from backend.schemas.limits import MAX_AMOUNT
from sqlalchemy.ext.asyncio import AsyncSession

from backend.db.database import get_db
from backend.limiter import limiter
from backend.middleware.verify_clerk import get_current_user
from backend.schemas.planning import (
    AssetProjectionRequest,
    PortfolioProjectionRequest,
    RegionProjectionRequest,
    GoalPlanRequest,
    GoalProgressRequest,
    ListingBridgeRequest,
    RentVsBuyRequest,
)
from backend.repositories import user_repository
from backend.middleware.language import language
from backend.services.goal_planner import progress_and_drift, required_monthly_contribution
from backend.services.listing_bridge import build_listing_links
from backend.services.rent_vs_buy import compare_rent_vs_buy

logger = logging.getLogger("lumos.planning")

router = APIRouter()


async def _market_of(db: AsyncSession, user_id: str) -> str:
    """
    The user's market drives every rate below. Mortgage rates, transfer taxes
    and inflation are facts about a country, not constants: running a German
    buyer through Türkiye's 39% mortgage produced a confident wrong answer.
    """
    user = await user_repository.get_or_create(db, user_id)
    return user.market or "TR"


@router.post("/rent-vs-buy")
@limiter.limit("20/minute")
async def rent_vs_buy(
    request: Request,
    body: RentVsBuyRequest,
    user_id: str = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
    lang: str = Depends(language),
):
    """Rent or buy? — two honest side-by-side projections of the SAME home."""
    market = await _market_of(db, user_id)
    return await asyncio.to_thread(
        compare_rent_vs_buy,
        body.down_payment, body.monthly_rent, body.years, body.home_price,
        None, None, None,
        body.mortgage_annual_rate_pct,
        body.mortgage_term_years,
        body.down_payment_includes_costs,
        market,
        lang,
    )


@router.post("/goal-plan")
@limiter.limit("20/minute")
async def goal_plan(
    request: Request,
    body: GoalPlanRequest,
    user_id: str = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Required monthly contribution to hit a target amount by a deadline."""
    market = await _market_of(db, user_id)
    return await asyncio.to_thread(
        required_monthly_contribution,
        body.target_amount, body.years, body.current_savings, None, market,
    )


@router.post("/goal-progress")
@limiter.limit("20/minute")
async def goal_progress(
    request: Request,
    body: GoalProgressRequest,
    user_id: str = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Drift check: at the user's actual contribution rate, will they make the deadline?"""
    market = await _market_of(db, user_id)
    return await asyncio.to_thread(
        progress_and_drift,
        body.target_amount, body.years_remaining,
        body.current_savings, body.actual_monthly_contribution, None, market,
    )


# /region-intelligence and /projection/region used to live here. They read
# TCMB's NUTS2 series directly and deflated by Turkish CPI with no market
# argument at all, so a German caller would have been served Turkish regions
# as if they were their own. `/province-intelligence` and
# `/projection/province` below replace them exactly, dispatching on the
# market's DECLARED housing source, and are what the client has always
# called. Keeping the older pair mounted meant keeping a country hardcoded
# in a reachable, authenticated route.


@router.get("/population-trend")
@limiter.limit("20/minute")
async def population_trend(
    request: Request,
    user_id: str = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
    lang: str = Depends(language),
):
    """
    Where people are actually moving — the one thing about a region a
    beginner can check that is not a price.

    Deliberately a SEPARATE endpoint from the housing breakdown rather than a
    column inside it, because the two are different granularities: housing is
    81 provinces in Türkiye, population is 26 NUTS-2 regions. Merging them
    would attach a three-province trend to one province's prices.
    """
    from backend.services import population_signal

    market = await _market_of(db, user_id)
    return await asyncio.to_thread(population_signal.rank_regions, market, lang)


@router.post("/listing-links")
@limiter.limit("20/minute")
async def listing_links(
    request: Request,
    body: ListingBridgeRequest,
    user_id: str = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Filter-ready deep links to real estate portals — no scraping, no listing data stored."""
    
    user = await user_repository.get_or_create(db, user_id)
    return {"links": build_listing_links(body.il, body.ilce, body.asset_type, market=user.market, detail=body.detail)}


async def _scenario_context(db, user_id: str, lang: str):
    """
    The current-context sentence for a scenario card, or None.

    None rather than filler: a card with no sentence reads fine, a card with
    an invented one is the app making something up next to numbers it went to
    some trouble to measure honestly.
    """
    from backend.services.news_service import context_sentence

    try:
        user = await user_repository.get_or_create(db, user_id)
        return await asyncio.to_thread(
            context_sentence, user.investment_path or "hybrid",
            user.market or "TR", lang,
        )
    except Exception as exc:
        # A headline-flavoured sentence is decoration on a planning screen;
        # failing the whole request for it would be the wrong trade. But an
        # upstream that has been down for a week looks identical to a quiet
        # news day from the outside, so the miss is at least recorded.
        logger.warning("news context sentence unavailable (%s)", type(exc).__name__)
        return None


@router.post("/projection/asset")
@limiter.limit("15/minute")
async def asset_projection(
    request: Request,
    body: AssetProjectionRequest,
    user_id: str = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
    lang: str = Depends(language),
):
    """
    Future scenarios — not a forecast: the distribution of every N-year
    window in the asset's own history (bad/typical/good), applied to the
    user's own amount.
    """
    from backend.services.projection import project_asset

    market = await _market_of(db, user_id)
    # project_asset fetches yfinance price history (blocking HTTP)
    result = await asyncio.to_thread(
        project_asset, body.ticker.upper(), body.amount, body.years, lang, market
    )

    # One calm sentence about right now, BESIDE the band and never into it.
    # The band is the distribution of this asset's own history; letting a
    # model touch those figures would turn a measurement into a forecast,
    # which is the one thing every projection here refuses to be.
    result["context"] = await _scenario_context(db, user_id, lang)
    return result


@router.post("/projection/portfolio")
@limiter.limit("15/minute")
async def portfolio_projection(
    request: Request,
    body: PortfolioProjectionRequest,
    user_id: str = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
    lang: str = Depends(language),
):
    """
    Combined portfolio scenario band — the weighted whole-portfolio
    distribution over its own history, not a single asset (shows the
    effect of diversification).
    """
    from backend.services.projection import project_portfolio

    total = sum(body.weights.values())
    if not 0.95 <= total <= 1.05:
        from fastapi import HTTPException
        from backend.i18n import t
        raise HTTPException(status_code=422,
                            detail=t("projection.weights_sum", lang, total=f"{total:.2f}"))
    market = await _market_of(db, user_id)
    return await asyncio.to_thread(
        project_portfolio, body.weights, body.amount, body.years, lang, market
    )


@router.get("/typical-home")
@limiter.limit("30/minute")
async def typical_home_price(
    request: Request,
    user_id: str = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """What an ordinary home costs in the reader's market, with source and
    date — the default for every example amount on the property pages."""
    from backend.services.typical_home import typical_home

    market = await _market_of(db, user_id)
    return await asyncio.to_thread(typical_home, market)


@router.get("/province-intelligence")
@limiter.limit("20/minute")
async def province_intelligence(
    request: Request,
    # The windows the table offers; anything else was silently turned into 3.
    horizon_years: int = Query(3, ge=1, le=5),
    user_id: str = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
    lang: str = Depends(language),
):
    """
    Sub-national housing breakdown, ranked by 1/3/5-year nominal + real
    appreciation: 81 provinces in Türkiye (TCMB unit prices, TL/m²) or 50
    states plus DC in the US (FHFA index via FRED). The payload says which
    kind of number it carries.
    """
    from backend.i18n import t as translate
    from backend.services.province_intelligence import rank_provinces

    if horizon_years not in (1, 3, 5):
        from fastapi import HTTPException
        raise HTTPException(status_code=422, detail=translate("error.invalidInput", lang))
    market = await _market_of(db, user_id)
    result = await asyncio.to_thread(rank_provinces, horizon_years, market, lang)

    # Which window the READER should be looking at. A table ranked over one
    # year and a table ranked over five answer different questions, and a
    # default of three was answering neither: somebody who can wait twenty
    # years should not be shown last year's movers, and somebody who needs
    # the money in three should not be shown a twenty-year story.
    user = await user_repository.get_or_create(db, user_id)
    suggested = {"short": 1, "medium": 3, "long": 5}.get(user.time_horizon or "", 3)
    result["suggested_horizon"] = suggested
    result["horizon_note"] = translate(
        f"region.horizon.{user.time_horizon or 'unknown'}", lang, years=suggested
    )
    return result


@router.post("/projection/province")
@limiter.limit("15/minute")
async def province_projection(
    request: Request,
    body: RegionProjectionRequest,  # region_code carries an area code here (MUGLA, CA)
    user_id: str = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
    lang: str = Depends(language),
):
    """Area scenario band — window distribution over that area's own history."""
    from backend.services.province_intelligence import project_province

    market = await _market_of(db, user_id)
    return await asyncio.to_thread(
        project_province, body.region_code.upper(), body.amount, body.years,
        market, lang,
    )


@router.get("/budget-split")
@limiter.limit("30/minute")
async def budget_split_plan(
    request: Request,
    user_id: str = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
    lang: str = Depends(language),
):
    """
    "I have this much — what goes where?"

    The entry point for the hybrid and undecided paths. A single-world path
    still gets an answer, but the whole budget is planned inside the world
    that reader chose: that is the point of having chosen it.

    Rule-based and explained, like every other planning engine here. Someone
    told to put six tenths of their savings into a flat deserves the
    reasoning in terms they can push back on.
    """
    from backend.i18n import t as translate
    from backend.markets import get_market_pack
    from backend.services import budget_split as split_service

    user = await user_repository.get_or_create(db, user_id)
    pack = get_market_pack(user.market or "TR")

    # What is already in property. Without this the plan keeps telling
    # somebody who has just bought a flat to put another 40% into property —
    # the moment a plan stops being believable, and the moment they most need
    # the rest of it replanned.
    from backend.services.path_portfolio import committed_property

    committed = await committed_property(db, user)

    result = split_service.split(
        budget=user.budget or 0,
        risk_score=user.risk_score,
        # Outgoings, NOT income: the reserve is six months of spending.
        monthly_outgoings=user.monthly_outgoings,
        entry_threshold=pack.property_entry_threshold,
        committed_property=committed,
        path=user.investment_path or "hybrid",
    )

    payload = result.as_dict()
    payload["reasons"] = [
        translate(key, lang, months=split_service.RESERVE_MONTHS)
        for key in payload["reasons"]
    ]
    payload["currency"] = pack.currency
    payload["path"] = user.investment_path or "hybrid"
    return payload


@router.get("/property-vs-portfolio")
@limiter.limit("20/minute")
async def property_vs_portfolio_compare(
    request: Request,
    region: str,
    # A negative amount was computed (a property worth -7.79); an unknown
    # period silently became five years.
    amount: float = Query(..., gt=0, le=MAX_AMOUNT),
    period: Literal["1y", "3y", "5y"] = "5y",
    user_id: str = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
    lang: str = Depends(language),
):
    """
    The same amount, the same window, both worlds — as it actually went.

    Backward-looking on both sides on purpose: a forecast comparison would be
    two guesses dressed as an answer, and whichever side had the friendlier
    assumptions would always win.
    """
    from backend.services import property_vs_portfolio
    from backend.services.portfolio_engine import build_portfolio

    user = await user_repository.get_or_create(db, user_id)
    market = user.market or "TR"

    # The portfolio side is the reader's OWN allocation, not a generic index:
    # the question is "this amount in property or in MY portfolio".
    # Without property funds: the comparison is property against the
    # market portfolio, and a REIT inside it would put property on both sides.
    portfolio = await asyncio.to_thread(
        lambda: build_portfolio(user.risk_score or 5.0, amount, market, lang,
                                include_reits=False)
    )
    weights = {a.ticker: a.weight for a in portfolio.allocations}

    return await asyncio.to_thread(
        property_vs_portfolio.compare,
        amount=amount, region_code=region, weights=weights,
        period=period, market=market, lang=lang,
    )


@router.get("/yield-comparison")
async def yield_comparison(
    user_id: str = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
    lang: str = Depends(language),
):
    """Rent yield against dividend yield, with rent NET of upkeep."""
    from backend.services import property_vs_portfolio

    user = await user_repository.get_or_create(db, user_id)
    return property_vs_portfolio.yield_comparison(
        market=user.market or "TR", lang=lang
    )


@router.get("/home-routes")
async def home_routes(
    user_id: str = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
    lang: str = Depends(language),
):
    """
    The ways into a home in THIS market, and what each one protects.

    Rent-versus-buy is an incomplete question in Türkiye, where a large
    number of people get into a home through savings-based financing
    instead. The calculator said nothing about it, so the app was silent on
    the route a sizeable part of its own audience is taking.

    No company is named anywhere in the content, deliberately — a test
    enforces it. Describing a licensed category is education; naming a firm
    in a piece about what happens when firms fail is not the same thing.
    """
    from backend.content import home_routes as content

    user = await user_repository.get_or_create(db, user_id)
    market = user.market or "TR"
    routes = content.for_market(market, lang)

    return {
        "market": market,
        "available": routes is not None,
        "routes": routes or [],
    }


@router.get("/fund-facts")
async def fund_facts(
    user_id: str = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
    lang: str = Depends(language),
):
    """
    What a fund is in THIS market, and what its protections do not cover.

    Written after the September 2026 liquidations, when 131 funds were
    closed to trading at once. The app had taught only one kind of
    liquidity — how fast an asset sells — and nothing about the wrapper
    freezing while the asset inside stays perfectly sound.

    Market-keyed because the structure genuinely differs: Sondervermögen in
    Germany, SIPC and the custody rules in the US, the Capital Markets Law
    in Türkiye. The lesson that separation is not a value guarantee is the
    same everywhere, and the thing people misread is different in each.
    """
    from backend.content import fund_facts as content

    user = await user_repository.get_or_create(db, user_id)
    market = user.market or "TR"
    facts = content.for_market(market, lang)

    return {
        "market": market,
        "available": facts is not None,
        "facts": facts or [],
    }


@router.get("/purchase-checks")
async def purchase_checks(
    user_id: str = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
    lang: str = Depends(language),
):
    """
    What to check before buying property in THIS market.

    Market-keyed, not language-keyed. The broker guide was written for
    Türkiye and keyed by language, so a German reader was told to verify an
    SPK licence — a checklist is even less forgiving, since these are the
    checks that stop somebody buying a plot they cannot build on.
    """
    from backend.content import purchase_checks as content

    user = await user_repository.get_or_create(db, user_id)
    market = user.market or "TR"
    checks = content.for_market(market, lang)

    return {
        "market": market,
        "available": checks is not None,
        "checks": checks or [],
    }


class ListingEvalRequest(BaseModel):
    area_code: str
    size_m2: float = Field(..., gt=0, le=100_000)
    asking_price: float = Field(..., gt=0, le=MAX_AMOUNT)


@router.post("/listing-eval")
@limiter.limit("20/minute")
async def listing_eval(
    request: Request,
    body: ListingEvalRequest,
    user_id: str = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
    lang: str = Depends(language),
):
    """
    "Is this listing a fair price?" — the asking price per m² against what
    the area actually trades at.

    Refuses in markets that publish an INDEX rather than a price level,
    because dividing an asking price by an index number produces a number
    that means nothing. A wrong verdict here costs somebody a fair property
    or an unfair price.
    """
    from backend.services import listing_eval as service

    market = await _market_of(db, user_id)
    return await asyncio.to_thread(
        service.evaluate,
        area_code=body.area_code, size_m2=body.size_m2,
        asking_price=body.asking_price, market=market, lang=lang,
    )

@router.get("/gold-facts")
async def gold_facts(
    user_id: str = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
    lang: str = Depends(language),
):
    """
    What a reader is actually holding when they hold gold.

    The app has recommended gold in every portfolio it has ever built —
    GLD in Türkiye and the US, 4GLD.DE in Germany — and has never said
    what the holding IS. That gap is widest exactly where this app's
    readers are: in Türkiye most people's gold is metal in a drawer or a
    number in a bank app, and neither behaves like the fund the app
    recommends.

    The structural point the fund lesson cannot teach: in Europe the
    common gold product is an ETC, a debt security of its issuer, NOT a
    fund. A reader who learned "funds are segregated" and applies it to a
    gold ETC has drawn exactly the wrong conclusion, so the German text
    says so plainly and sends them to the prospectus.
    """
    from backend.content import gold_facts as content

    user = await user_repository.get_or_create(db, user_id)
    market = user.market or "TR"
    facts = content.for_market(market, lang)

    return {
        "market": market,
        "available": facts is not None,
        "facts": facts or [],
    }


@router.get("/crypto-facts")
async def crypto_facts(
    user_id: str = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
    lang: str = Depends(language),
):
    """
    The asset the app refuses to recommend, explained anyway.

    Users have been able to record a crypto holding since the first
    migration, and the app has never said anything about it. Silence
    beside a recorded asset reads as endorsement, and the people most
    drawn to crypto are exactly this app's readers — the ones who enjoy
    risk and have the least protection explained to them.

    The copy gives the methodological reason it stays out of every
    recommended portfolio rather than a moral one, because the reason IS
    methodological: the projection guard refuses bands that rest on too
    few independent periods, and crypto's record cannot supply them.
    """
    from backend.content import crypto_facts as content

    user = await user_repository.get_or_create(db, user_id)
    market = user.market or "TR"
    facts = content.for_market(market, lang)

    return {
        "market": market,
        "available": facts is not None,
        "facts": facts or [],
    }


@router.get("/alternatives")
@limiter.limit("20/minute")
async def role_alternatives(
    request: Request,
    user_id: str = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
    lang: str = Depends(language),
):
    """
    For each fund the portfolio can hold, the funds that could have played
    the same role and what measurably differs. Reads the market and the
    language — nothing about the reader. See services/role_alternatives.py.
    """
    from backend.services import role_alternatives as service

    user = await user_repository.get_or_create(db, user_id)
    return await asyncio.to_thread(service.alternatives, user.market or "TR", lang)
