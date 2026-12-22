"""
Portfolio explainer — uses the configured AI provider for plain-language summaries.
"""

from pathlib import Path
from typing import Optional

from backend.schemas.portfolio import PortfolioRecommendResponse
from backend.services import cache as cache_service
from backend.services.ai_service import ai_text_cache_key, generate_text

_REIT_PROMPT_PATH = Path(__file__).parent.parent / "prompts" / "reit_explain_prompt.txt"
_REIT_PROMPT_TEMPLATE = _REIT_PROMPT_PATH.read_text()


_LANGUAGE_NAMES = {"tr": "TURKISH", "en": "ENGLISH", "de": "GERMAN"}


def _respond_in(lang: str) -> str:
    """The reader's language, not the app's — they are separate choices."""
    return _LANGUAGE_NAMES.get(lang, _LANGUAGE_NAMES["tr"])


def _portfolio_prompt(portfolio: PortfolioRecommendResponse, user_profile: dict,
                      lang: str = "tr", currency: str = "TRY",
                      market: str = "TR") -> str:
    alloc_lines = "\n".join(
        f"  - {a.name} ({a.ticker}): {a.weight * 100:.1f}%"
        for a in portfolio.allocations
    )
    profile_lines = "\n".join(f"  - {k}: {v}" for k, v in user_profile.items() if v)
    # For a hybrid reader the portfolio is the MARKET PART of their plan,
    # not their budget: calling 15,100 "a budget of" told a reader with
    # 20,000 that the app had the wrong number.
    plan = (portfolio.metadata or {}).get("plan")
    if plan:
        rest = ("an emergency reserve and a property share" if plan.get("property_amount")
                else "an emergency reserve")
        money_line = (
            f"and this portfolio is the market part of their plan: "
            f"{portfolio.budget:,.0f} {currency} of a total budget of "
            f"{plan['total_budget']:,.0f} {currency} (the rest is {rest}, "
            f"planned separately), ")
    else:
        money_line = f"and a budget of {portfolio.budget:,.0f} {currency}, "
    return (
        f"The user has a risk score of {portfolio.risk_score}/10 "
        f"{money_line}"
        f"investing in the {market} market.\n"
        f"Their profile:\n{profile_lines or '  (no extra profile data)'}\n\n"
        f"Their recommended portfolio allocation:\n{alloc_lines}\n\n"
        "Write a 4–5 sentence explanation for someone who has NEVER invested before:\n"
        "1. What this mix is in plain words (explain any finance term inline, e.g. "
        "'fund (a ready-made basket of investments)').\n"
        "2. WHY this specific balance fits THEIR risk score and goal — reference their "
        "profile, don't be generic.\n"
        "3. One honest sentence about what could go wrong (e.g. temporary drops) and why "
        "the mix is designed to soften it — calm, not alarming.\n"
        f"Respond in {_respond_in(lang)} — that is the language the reader chose; "
        "even though this prompt is English, write the whole answer in it. Do NOT "
        "append a legal disclaimer; the app already shows one right below this text."
    )


def _reit_prompt(portfolio: PortfolioRecommendResponse, user_profile: dict,
                 lang: str = "tr", market: str = "TR") -> str:
    # The reader's own market's funds and currency. The prompt named VNQ and
    # SCHH to every reader — US-domiciled funds a German broker must refuse —
    # and quoted a US return figure.
    from backend.markets import get_market_pack

    pack = get_market_pack(market)
    reit_funds = ", ".join(f"{a['name']} ({a['ticker']})" for a in pack.reit_assets) or "REIT funds"
    return _REIT_PROMPT_TEMPLATE.format(
        risk_score=portfolio.risk_score,
        budget=f"{portfolio.budget:,.0f}",
        currency=pack.currency,
        market=pack.name,
        reit_funds=reit_funds,
        time_horizon=user_profile.get("time_horizon", "medium"),
        loss_tolerance=user_profile.get("loss_tolerance", "medium"),
        goal=user_profile.get("goal", "growth"),
        experience=user_profile.get("experience", "beginner"),
        language=_respond_in(lang),
    )


def has_cached_portfolio_explanation(portfolio: PortfolioRecommendResponse, user_profile: dict,
                                     lang: str = "tr", currency: str = "TRY",
                                     market: str = "TR") -> bool:
    prompt = _portfolio_prompt(portfolio, user_profile, lang, currency, market)
    return cache_service.get(ai_text_cache_key(prompt)) is not None


def has_cached_reit_explanation(portfolio: PortfolioRecommendResponse, user_profile: dict,
                                lang: str = "tr", market: str = "TR") -> bool:
    prompt = _reit_prompt(portfolio, user_profile, lang, market)
    return cache_service.get(ai_text_cache_key(prompt)) is not None


def explain_portfolio(portfolio: PortfolioRecommendResponse, user_profile: dict,
                      lang: str = "tr", currency: str = "TRY",
                      market: str = "TR", tier: Optional[str] = None) -> str:
    """Generate a plain-language portfolio explanation."""
    prompt = _portfolio_prompt(portfolio, user_profile, lang, currency, market)
    return generate_text(prompt, cache=True, language=lang, tier=tier)


def explain_reit_inclusion(portfolio: PortfolioRecommendResponse, user_profile: dict,
                           lang: str = "tr", market: str = "TR",
                           tier: Optional[str] = None) -> str:
    """Generate a personalised REIT explanation (3 sentences per prompt template)."""
    filled_prompt = _reit_prompt(portfolio, user_profile, lang, market)
    return generate_text(filled_prompt, cache=True, language=lang, tier=tier)
