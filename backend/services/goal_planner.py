"""
Goal-based investing — "800.000 TL for a house deposit in 3 years" turned into
a concrete monthly contribution plan, with drift detection.

Growth defaults come from the single source of truth (assumptions.py) so this
tool and rent-vs-buy stay coherent, and results are also reported in REAL
(inflation-adjusted) terms — a nominal target erodes over the horizon.
"""

import math

from backend.services import assumptions


def required_monthly_contribution(
    target_amount: float,
    years: float,
    current_savings: float = 0.0,
    annual_growth_pct: float | None = None,
    market: str = "TR",
) -> dict:
    """
    Standard future-value-of-annuity solve: how much must be added each
    month, given existing savings grow at annual_growth_pct, to reach
    target_amount by the deadline.
    """
    if annual_growth_pct is None:
        annual_growth_pct = assumptions.portfolio_growth_pct(market)
    annual_growth_pct = max(float(annual_growth_pct), -99.0)
    inflation_pct = assumptions.annual_inflation_pct(market)
    months = max(round(years * 12), 1)
    monthly_rate = (1 + annual_growth_pct / 100) ** (1 / 12) - 1

    future_value_of_current = current_savings * (1 + monthly_rate) ** months

    remaining = target_amount - future_value_of_current
    if remaining <= 0:
        return {
            "monthly_contribution": 0.0,
            "already_on_track": True,
            "projected_shortfall_or_surplus": round(-remaining, 2),
            "target_real_value": round(assumptions.real_value(target_amount, years, inflation_pct, market), 2),
            "annual_inflation_pct": inflation_pct,
            "inflation_as_of": assumptions.inflation_as_of(market),
            "annual_growth_pct": annual_growth_pct,
        }

    if monthly_rate == 0:
        monthly_contribution = remaining / months
    else:
        # Future value of an ordinary annuity, solved for payment
        monthly_contribution = remaining * monthly_rate / ((1 + monthly_rate) ** months - 1)

    # Round UP to the next kuruş: "follow the plan" must guarantee reaching
    # the target — rounding down leaves the user a hair short at the deadline.
    monthly_contribution = math.ceil(monthly_contribution * 100) / 100

    return {
        "monthly_contribution": monthly_contribution,
        "already_on_track": False,
        "projected_shortfall_or_surplus": 0.0,
        # What the nominal target is worth in today's money at the deadline —
        # a reminder that a fixed TL goal loses purchasing power over time.
        "target_real_value": round(assumptions.real_value(target_amount, years, inflation_pct, market), 2),
        "annual_inflation_pct": inflation_pct,
        "inflation_as_of": assumptions.inflation_as_of(market),
        # Surfaced so the UI can say what rate the plan assumed: a monthly
        # figure with no stated growth rate is a number the user must take on
        # faith, which is exactly what this app refuses to ask of them.
        "annual_growth_pct": annual_growth_pct,
        "months": months,
    }


def progress_and_drift(
    target_amount: float,
    years_remaining: float,
    current_savings: float,
    actual_monthly_contribution: float,
    annual_growth_pct: float | None = None,
    market: str = "TR",
) -> dict:
    """
    Given what the user is ACTUALLY contributing, project whether they'll
    hit the goal on time, early, or late — "bu tempoda hedefin 8 ay gecikir".
    """
    if annual_growth_pct is None:
        annual_growth_pct = assumptions.portfolio_growth_pct(market)
    annual_growth_pct = max(float(annual_growth_pct), -99.0)
    inflation_pct = assumptions.annual_inflation_pct(market)
    months = max(round(years_remaining * 12), 1)
    monthly_rate = (1 + annual_growth_pct / 100) ** (1 / 12) - 1

    # Project forward with the user's real contribution rate
    balance = current_savings
    for _ in range(months):
        balance = balance * (1 + monthly_rate) + actual_monthly_contribution
    projected_at_deadline = balance

    progress_pct = (
        round(max(min(current_savings / target_amount, 1.0), 0.0) * 100, 1)
        if target_amount > 0
        else 0.0
    )

    delay_months = 0
    reachable = True
    if projected_at_deadline < target_amount:
        # Keep simulating beyond the deadline until target is reached
        extra_months = 0
        balance = projected_at_deadline
        while balance < target_amount and extra_months < 600:  # 50-year safety cap
            balance = balance * (1 + monthly_rate) + actual_monthly_contribution
            extra_months += 1
        # The cap is not a delay. With nothing saved and nothing added the
        # target is never reached, and the page printed "about 600 months
        # late" as if it were a measurement.
        reachable = balance >= target_amount
        delay_months = extra_months if reachable else None

    return {
        "progress_pct": progress_pct,
        "projected_value_at_deadline": round(projected_at_deadline, 2),
        "projected_value_real": round(assumptions.real_value(projected_at_deadline, years_remaining, inflation_pct, market), 2),
        "on_track": projected_at_deadline >= target_amount,
        "delay_months": delay_months,
        "reachable": reachable,
        "annual_inflation_pct": inflation_pct,
        "inflation_as_of": assumptions.inflation_as_of(market),
        "annual_growth_pct": annual_growth_pct,
    }
