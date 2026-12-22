"""
Single source of truth for the planning assumptions used across the app's
projection tools (goal planner, rent-vs-buy).

MARKET-LINKED, NOT GUESSED: the dominant number — inflation — is read LIVE from
the TCMB CPI series (via inflation_service; falls back to the bundled static
CPI file when the EVDS key is absent, still a measured figure, not a hand-picked
one). Housing, rent and portfolio growth are then expressed as small, documented
REAL spreads over that live inflation, so every rate moves with the actual
market instead of being frozen at a stale guess.

Everything still degrades safely: if inflation can't be read at all, the tools
use INFLATION_FALLBACK_PCT. These remain PLANNING assumptions, not forecasts;
the real spreads are the only hand-set inputs and they live here, in one spot.
"""

import logging
from datetime import date
from typing import Optional

logger = logging.getLogger("lumos.assumptions")


# Fallback inflation used only when no CPI data can be read at all.
INFLATION_FALLBACK_PCT = 40.0

# Real (inflation-adjusted) spreads — the only hand-set inputs. Housing and rent
# broadly track inflation in Turkey; a diversified portfolio is assumed to beat
# it by a modest long-run real premium. Conservative and easy to tune here.
PORTFOLIO_REAL_SPREAD_PCT = 3.0
HOUSING_REAL_SPREAD_PCT = 0.0
RENT_REAL_SPREAD_PCT = 0.0

# Mortgage terms are policy-driven, not inflation-derived — kept explicit.
MORTGAGE_RATE_PCT = 39.0
MORTGAGE_TERM_YEARS = 10

# ── Property transaction and ownership costs ────────────────────────────────
# Buying a home costs materially more than its price, and leaving these out
# flatters the "buy" side of every comparison. They are statutory or
# convention-driven rather than market-derived, so they are set here and shown
# to the user as assumptions.
#
# These are RATES SET BY REGULATION OR CUSTOM AND THEY CHANGE. Verify against
# the current tariff before treating any output as decision-grade.
#
# Title deed fee (tapu harcı): 4% of the declared value in total, split by law
# 2% buyer / 2% seller. Who actually pays is a matter of agreement between the
# parties, and in second-hand sales the buyer commonly absorbs all 4% — so the
# conservative default charges the buyer the full amount. This is an ASSUMPTION
# about market practice, not a legal requirement.
TITLE_DEED_FEE_PCT = 4.0
# Agency commission: the regulation caps it at 2% from each side, and the agent
# invoices VAT on top of that. Kept as two numbers because the VAT rate is set
# centrally and moves independently of the commission cap.
AGENCY_COMMISSION_PCT = 2.0
VAT_PCT = 20.0
# Recurring ownership costs as a share of home value per year: building dues,
# compulsory earthquake insurance (DASK) and upkeep. Renters pay dues too in
# many buildings, so only the ownership-specific part belongs here.
ANNUAL_UPKEEP_PCT = 1.0


def _pack(market: str = "TR"):
    from backend.markets import get_market_pack

    return get_market_pack(market)


def annual_inflation_pct(market: str = "TR") -> float:
    """Live trailing-12-month CPI inflation for a market; fallback if unavailable."""
    fallback = _pack(market).inflation_fallback_pct
    try:
        from backend.services import inflation_service
        v = inflation_service.trailing_annual_inflation_pct(market)
        if v is not None and v > -50.0:
            return round(v, 1)
    except Exception as exc:  # data layer down → don't break the calculator
        # A silent fallback makes a static number look like a live one; say so.
        logger.warning(
            "live inflation unavailable for %s (%s) — using fallback %.1f%%",
            market, type(exc).__name__, fallback,
        )
    return fallback


def inflation_as_of(market: str = "TR") -> str | None:
    """Month the market's inflation figure is measured through (YYYY-MM)."""
    try:
        from backend.services import inflation_service

        return inflation_service.index_as_of(market)
    except Exception as exc:
        # None here makes the UI drop the "measured through March 2026" line
        # beside a figure it still shows. A number whose date silently
        # disappeared is exactly the kind of staleness this module exists to
        # surface, so the failure is recorded even though it degrades safely.
        logger.warning("inflation as-of unavailable for %s (%s)",
                       market, type(exc).__name__)
        return None


# A CPI release lands a few weeks after the month it measures, so one or two
# months behind is simply how the data works. Beyond that the reading is old
# enough that a reader deserves to be told rather than left to notice a date.
STALE_INFLATION_MONTHS = 4


def inflation_months_behind(market: str = "TR",
                            today: Optional[date] = None) -> Optional[int]:
    """
    How many months old the market's inflation reading is, or None if unknown.

    Eurostat's German HICP dataset stopped at 2025-12 while TCMB and the BLS
    were both current — printing "2.0%" beside a nine-month-old month and
    saying nothing is exactly the kind of quiet staleness this app exists to
    call out.
    """
    as_of = inflation_as_of(market)
    if not as_of:
        return None
    try:
        year, month = (int(part) for part in as_of.split("-")[:2])
    except (ValueError, TypeError):
        return None
    now = today or date.today()
    return max((now.year - year) * 12 + (now.month - month), 0)


def inflation_is_stale(market: str = "TR", today: Optional[date] = None) -> bool:
    behind = inflation_months_behind(market, today)
    return behind is not None and behind >= STALE_INFLATION_MONTHS


def _apply_spread(base_pct: float, real_spread_pct: float) -> float:
    """Compound a real spread onto a nominal base (Fisher): (1+b)(1+s)−1."""
    return round(((1 + base_pct / 100) * (1 + real_spread_pct / 100) - 1) * 100, 1)


def _period_ordinal(period: str) -> tuple[int, int]:
    """(per_year, ordinal_index) for 'YYYY-MM' or 'YYYY-Qn' keys."""
    if "-Q" in period:
        y, q = period.split("-Q", 1)
        return 4, int(y) * 4 + (int(q) - 1)
    y, m = period.split("-", 1)
    return 12, int(y) * 12 + (int(m) - 1)


def _yoy_from_index(index: dict) -> float | None:
    """
    Trailing 12-month (or 4-quarter) change from a {period: value} index.

    Uses actual calendar span rather than array-index counting: if a single
    month is missing (e.g. US BLS October 2025), stepping back 12 entries
    spans 13 months and overstates annual growth. Annualises by the exact
    elapsed calendar span when snapping to an adjacent available period.
    """
    if not index or len(index) < 2:
        return None
    periods = sorted(index)
    latest = periods[-1]
    per_year, latest_ord = _period_ordinal(latest)
    target_ord = latest_ord - per_year
    # Closest available period at or before target_ord (or exact match).
    prior = None
    for p in reversed(periods[:-1]):
        _, p_ord = _period_ordinal(p)
        if p_ord <= target_ord:
            prior = p
            break
    if prior is None or not index.get(prior):
        return None
    _, prior_ord = _period_ordinal(prior)
    actual_span = latest_ord - prior_ord
    if actual_span <= 0:
        return None
    ratio = index[latest] / index[prior]
    if ratio <= 0:
        return None
    return round((ratio ** (per_year / actual_span) - 1) * 100, 1)


def portfolio_growth_pct(market: str = "TR") -> float:
    return _apply_spread(annual_inflation_pct(market), _pack(market).portfolio_real_spread_pct)


# How far back the long-run housing rate looks.
HOUSING_GROWTH_YEARS = 10


def _annualized_from_index(index: dict, years: int = HOUSING_GROWTH_YEARS) -> float | None:
    """
    Annualised growth over the last `years` of a {period: value} index,
    measured by true calendar span (resilient to missing periods).

    Uses what the index covers when it is shorter, but never less than five
    years; below that the caller's spread over inflation applies.
    """
    if not index or len(index) < 2:
        return None
    periods = sorted(index)
    latest = periods[-1]
    per_year, latest_ord = _period_ordinal(latest)
    target_ord = latest_ord - years * per_year
    # Pick the closest available period at or after target_ord (or earliest if shorter).
    first_key = periods[0]
    for p in periods:
        _, p_ord = _period_ordinal(p)
        if p_ord >= target_ord:
            first_key = p
            break
    _, first_ord = _period_ordinal(first_key)
    actual_span = latest_ord - first_ord
    if actual_span < 5 * per_year:
        return None
    first, last = index.get(first_key), index.get(latest)
    if not first or not last or first <= 0 or last <= 0:
        return None
    return round(((last / first) ** (per_year / actual_span) - 1) * 100, 1)


def housing_growth_pct(market: str = "TR") -> float:
    """
    Housing growth — measured where a real house PRICE index exists, and a
    documented spread over inflation where it doesn't. Germany publishes one
    quarterly; the US does not without a Case-Shiller key, and a rent index
    is not a substitute for it.
    """
    pack = _pack(market)
    if pack.housing_index_source == "eurostat":
        from backend.services import eurostat_service

        measured = _annualized_from_index(eurostat_service.get_house_price_index(market) or {})
        if measured is not None:
            return measured
    return _apply_spread(annual_inflation_pct(market), pack.housing_real_spread_pct)


def rent_growth_pct(market: str = "TR") -> float:
    """Measured rent growth where a rent index exists, else a spread over CPI."""
    pack = _pack(market)
    if pack.rent_index_source != "none":
        from backend.services import inflation_service

        measured = _yoy_from_index(inflation_service.get_rent_index(market))
        if measured is not None:
            return measured
    return _apply_spread(annual_inflation_pct(market), pack.rent_real_spread_pct)


_MORTGAGE_READERS = {
    "fred": lambda: __import__(
        "backend.services.fred_service", fromlist=["x"]).get_mortgage_rate_pct(),
    "bundesbank": lambda: __import__(
        "backend.services.bundesbank_service", fromlist=["x"]).get_mortgage_rate_pct(),
}


def mortgage_rate_pct(market: str = "TR") -> float:
    """
    The rate a buyer in this market is actually quoted.

    Read live where a free source publishes it — Freddie Mac's 30-year fixed
    for the US, the Bundesbank's effective rate on new housing loans for
    Germany. Türkiye has no keyless series we could find, so it keeps the
    documented pack constant, which the UI shows as an assumption either way.
    A source that goes quiet falls back to the same constant rather than to
    another country's rate.
    """
    pack = _pack(market)
    reader = _MORTGAGE_READERS.get(pack.mortgage_rate_source)
    if reader:
        try:
            live = reader()
            if live and 0 < live < 100:
                return round(live, 2)
        except Exception as exc:
            logger.warning("live mortgage rate failed for %s (%s)",
                           market, type(exc).__name__)
    return pack.mortgage_rate_pct


def mortgage_rate_is_live(market: str = "TR") -> bool:
    """Whether the rate above came from a source rather than the constant."""
    pack = _pack(market)
    reader = _MORTGAGE_READERS.get(pack.mortgage_rate_source)
    if not reader:
        return False
    try:
        live = reader()
        return bool(live and 0 < live < 100)
    except Exception as exc:
        # False makes the UI label the rate an assumption rather than a live
        # reading, which is the honest fallback — but it is also what a
        # permanently broken reader looks like from outside, indistinguishable
        # from a market that never had a source. The log tells them apart.
        logger.warning("mortgage rate liveness check failed for %s (%s)",
                       market, type(exc).__name__)
        return False


def mortgage_term_years(market: str = "TR") -> int:
    return _pack(market).mortgage_term_years


def transfer_tax_pct(market: str = "TR") -> float:
    return _pack(market).transfer_tax_pct


def agency_commission_with_vat_pct(market: str = "TR") -> float:
    """Agency commission as actually invoiced — the rate plus VAT on top."""
    pack = _pack(market)
    return round(pack.agency_commission_pct * (1 + pack.vat_pct / 100), 2)


def annual_upkeep_pct(market: str = "TR") -> float:
    return _pack(market).annual_upkeep_pct


def gross_rental_yield(market: str = "TR") -> float:
    return _pack(market).gross_rental_yield


def real_value(nominal_amount: float, years: float,
               inflation_pct: float | None = None, market: str = "TR") -> float:
    """Today's purchasing power of a future nominal amount."""
    if inflation_pct is None:
        inflation_pct = annual_inflation_pct(market)
    return nominal_amount / (1 + inflation_pct / 100) ** years


def real_rate_pct(nominal_pct: float, inflation_pct: float | None = None,
                  market: str = "TR") -> float:
    """
    Fisher real rate: what a nominal growth rate is worth after inflation.

    Used by the invariant test asserting that portfolio growth beats
    inflation by exactly the documented real spread. It was briefly deleted
    as dead code — nothing in production calls it — which would have
    removed that check along with it. A helper only a test calls is not
    clutter when the test it serves verifies something real.
    """
    if inflation_pct is None:
        inflation_pct = annual_inflation_pct(market)
    return round(((1 + nominal_pct / 100) / (1 + inflation_pct / 100) - 1) * 100, 2)
