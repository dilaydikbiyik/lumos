"""
Debt before investing.

Paying off high-interest debt is a guaranteed return equal to its interest
rate. No portfolio offers a guaranteed return at all, let alone one that high.
So when a user carries credit-card debt, the honest answer is "clear this
first" — even though it means telling them not to use the rest of the app yet.

Nothing here is a judgement call by an LLM: it is the same compound-interest
arithmetic applied to both sides, and the user sees both numbers.
"""

from backend.markets import get_market_pack
from backend.services import assumptions


def annual_rate_from_monthly(monthly_pct: float) -> float:
    """Compounded annual cost of a monthly rate."""
    return round(((1 + monthly_pct / 100) ** 12 - 1) * 100, 1)


def check(
    debt: float | None,
    budget: float,
    card_monthly_rate_pct: float | None = None,
    portfolio_annual_growth_pct: float | None = None,
    market: str = "TR",
) -> dict | None:
    """
    Compare paying the debt against investing the same money for one year.

    Returns None when there is nothing to say — no debt, or an amount too small
    to be worth interrupting the user over.

    Both the card rate and the materiality floor are FACTS ABOUT A COUNTRY and
    come from the market pack. They used to be module constants carrying
    Turkish values: a German cardholder was shown their debt costing 65% a
    year rather than ~12%, and a €3,000 balance was waved through as
    immaterial because the floor was a raw 5,000 in whatever currency.
    """
    pack = get_market_pack(market)
    if not debt or debt < pack.material_debt:
        return None

    if card_monthly_rate_pct is None:
        card_monthly_rate_pct = pack.card_monthly_rate_pct
    if portfolio_annual_growth_pct is None:
        portfolio_annual_growth_pct = assumptions.portfolio_growth_pct(market)

    debt_annual_pct = annual_rate_from_monthly(card_monthly_rate_pct)

    # Compare like with like: one year, on the amount the user could apply to
    # either side. Investing more than the debt leaves a genuine remainder.
    applied = min(debt, budget)
    interest_avoided = applied * debt_annual_pct / 100
    investment_gain = applied * portfolio_annual_growth_pct / 100
    advantage = interest_avoided - investment_gain

    # Only interrupt the user with "clear debt first" when repayment actually
    # beats the baseline investment return; never render a negative advantage.
    if advantage <= 0:
        return None

    # Covering the debt entirely still leaves something to start with.
    leftover = max(budget - debt, 0.0)

    return {
        "debt": round(debt, 2),
        "budget": round(budget, 2),
        "applied": round(applied, 2),
        "debt_annual_pct": debt_annual_pct,
        "portfolio_annual_pct": portfolio_annual_growth_pct,
        "interest_avoided": round(interest_avoided, 2),
        "investment_gain": round(investment_gain, 2),
        # How much better repayment is, over one year, in the user's currency.
        "advantage": round(advantage, 2),
        "leftover_after_repayment": round(leftover, 2),
        "covers_debt": budget >= debt,
        "assumptions": {
            "card_monthly_rate_pct": card_monthly_rate_pct,
            "annual_inflation_pct": assumptions.annual_inflation_pct(market),
        },
    }
