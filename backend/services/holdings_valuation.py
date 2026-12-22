"""
Live holding valuation — answers "my SPY doubled, will I see it?".

Value-source priority (returned with an honesty label):
  1. manual   — a user-entered current value overrides everything
  2. live     — exchange assets: current yfinance price × units
                (units derived from the purchase-date price if not given)
  3. index    — real estate/land: estimate via the TCMB national housing
                index ratio ("index-based estimate" — not a parcel claim)
  4. purchase — with no source at all, the purchase amount (no change shown)

Fail-open: if data sources fail we quietly fall back to purchase basis —
the holdings list never breaks.
"""
import logging
from datetime import date
from typing import Any, Optional, cast

from backend.services import evds_service, fx_service
from backend.services.market_data import fetch_price_history

logger = logging.getLogger("lumos.valuation")

EXCHANGE_TYPES = {"stock", "fund", "etf", "gold", "crypto"}
REAL_ESTATE_TYPES = {"real_estate", "land"}

NATIONAL_KFE_SERIES = "TP.KFE.TR"

# What a pre-currency-column row was denominated in. Every such row was
# created while the app served only Türkiye, and their amounts reconcile
# exactly against lira budgets.
LEGACY_CURRENCY = "TRY"

# Which currency a symbol is quoted in. Resolved from the exchange suffix
# because it is deterministic and free; an unsuffixed US listing is the
# default. A wrong guess here becomes a wrong portfolio value, so anything
# unrecognised falls through to the lookup service rather than being assumed.
_SUFFIX_CURRENCY = {
    ".IS": "TRY",   # Borsa İstanbul
    ".DE": "EUR",   # Xetra / German venues
    ".F": "EUR",    # Frankfurt
    ".PA": "EUR", ".AS": "EUR", ".MI": "EUR",
    ".L": "GBP",    # London
    ".SW": "CHF",
    ".TO": "CAD",
}


# Every symbol the app itself recommends, so resolving one never needs the
# network. The lookup call this replaced ran inside the valuation loop and is
# rate-limited upstream; when it stalled, a holding silently stopped being
# valued and reverted to showing its purchase price.
_KNOWN_CURRENCY = {
    "SPY": "USD", "QQQ": "USD", "VOO": "USD", "VTI": "USD", "VXUS": "USD",
    "GLD": "USD", "VNQ": "USD", "SCHH": "USD", "BND": "USD", "BIL": "USD",
    "AGG": "USD", "IEF": "USD", "TLT": "USD",
}


def ticker_currency(ticker: str) -> Optional[str]:
    """
    ISO 4217 the symbol is quoted in.

    Deliberately offline: a listing suffix and a table of the app's own
    universe answer every symbol we recommend. Only a genuinely unfamiliar
    ticker reaches the network.

    Returns None when even that fails. It used to return "USD", which is the
    same mistake the caller already refuses to make two lines further down —
    "unknown rate must mean can't value this, never an assumed 1.0". A guessed
    currency is worse than a guessed rate: a bare BIST symbol valued as
    dollars overstates a Turkish holding roughly fortyfold, and nothing on
    screen says the currency was a guess.
    """
    symbol = (ticker or "").upper()
    if symbol in _KNOWN_CURRENCY:
        return _KNOWN_CURRENCY[symbol]
    for suffix, currency in _SUFFIX_CURRENCY.items():
        if symbol.endswith(suffix):
            return currency
    try:
        from backend.services import ticker_lookup

        info = ticker_lookup.lookup(symbol)
        if info and info.get("currency"):
            return info["currency"].upper()
    except Exception as exc:
        logger.warning("currency lookup failed for %s (%s)",
                       symbol, type(exc).__name__)
    logger.warning("unknown listing currency for %s — holding left unvalued", symbol)
    return None


def _price_on_or_before(series, target: date) -> Optional[float]:
    """Closest closing price at or before the target date."""
    try:
        import pandas as pd

        eligible = series[cast(Any, pd.DatetimeIndex(series.index)).date <= target]
        if len(eligible) == 0:
            return None
        return float(eligible.iloc[-1])
    except Exception as exc:
        # An empty window is an ordinary answer (the asset predates the
        # series) and returns None above. Reaching HERE means the series is
        # shaped wrong — a tz-naive index, a frame where a series was
        # expected — which shows up to the reader as a holding valued at its
        # purchase price forever, with nothing on screen to explain it.
        logger.warning("price lookup failed for target %s (%s)",
                       target, type(exc).__name__)
        return None


def _exchange_values(holdings, user_currency: str = "TRY") -> dict[int, dict]:
    """
    Live values for exchange assets — one batched yfinance call, then a
    currency step that used to be missing entirely.

    A price is quoted in the asset's own currency; the user typed what they
    paid in theirs. Multiplying units by a dollar price and comparing the
    result to a lira amount reported a break-even SPY position as a 97% loss.
    Everything below is converted into the user's currency before it is shown
    or compared.
    """
    tickers = sorted({
        h.ticker for h in holdings
        if h.asset_type in EXCHANGE_TYPES and h.ticker
    })
    if not tickers:
        return {}

    try:
        history = fetch_price_history(tickers, period="10y")
    except Exception as exc:
        logger.warning("live valuation skipped — market data unavailable: %s", exc)
        return {}

    out: dict[int, dict] = {}
    for h in holdings:
        if h.asset_type not in EXCHANGE_TYPES or not h.ticker:
            continue
        series = history.get(h.ticker)
        if series is None or series.empty:
            continue

        latest = float(series.iloc[-1])
        asset_ccy = ticker_currency(h.ticker)
        if asset_ccy is None:
            # Same rule as the unknown FX rate below: say nothing rather than
            # report a number in a currency we guessed.
            continue
        # NULL means the row predates the currency column, i.e. it was written
        # when the app was Türkiye-only. Reading it as the user's CURRENT
        # market would let a market switch silently rewrite history: the same
        # 100.000 TRY position read as EUR reports a different return in a
        # different currency. Legacy rows are backfilled; this constant is the
        # stable answer for any that are not.
        held_ccy = (getattr(h, "currency", None) or LEGACY_CURRENCY).upper()

        # Today's rate turns the quote into the currency the user thinks in.
        to_held_now = fx_service.rate(asset_ccy, held_ccy)
        if to_held_now is None:
            # Unknown rate must mean "can't value this", never an assumed 1.0.
            continue

        units = h.quantity
        if units is None and h.purchase_date is not None:
            entry_price = _price_on_or_before(series, h.purchase_date)
            # The purchase amount is in the user's currency, the entry price in
            # the asset's — convert at the rate that applied ON THAT DAY, not
            # today's, or the unit count absorbs every FX move since.
            to_held_then = fx_service.rate(asset_ccy, held_ccy, h.purchase_date)
            if entry_price and entry_price > 0 and to_held_then:
                units = h.purchase_amount / (entry_price * to_held_then)

        if units is None:
            # No units and no purchase date — not enough data for live tracking
            continue

        live_value = round(units * latest * to_held_now, 2)
        out[h.id] = {
            "value": live_value,
            "source": "live",
            "currency": held_ccy,
            "change_pct": round((live_value / h.purchase_amount - 1) * 100, 1)
            if h.purchase_amount else None,
        }
    return out


def _national_housing_index(market: str) -> dict[str, float]:
    """
    The national house-price index for a market, keyed YYYY-MM.

    Dispatched on the pack's DECLARED source, the same way inflation and the
    regional tables are. It used to call TCMB unconditionally, so a German
    reader's flat was revalued with the TURKISH housing index — a number
    with no relationship to their property, presented as an estimate of it.
    """
    from backend.markets import get_market_pack

    pack = get_market_pack(market)
    source = pack.housing_index_source

    if source == "tcmb_evds":
        return evds_service.fetch_series(
            NATIONAL_KFE_SERIES,
            start="01-01-2010",
            end=date.today().strftime("%d-%m-%Y"),
        ) or {}
    if source == "fred":
        from backend.services import fred_service

        return fred_service.get_national_hpi() or {}
    if source == "eurostat":
        from backend.services import eurostat_service

        raw = eurostat_service.get_house_price_index(market) or {}
        # Eurostat keys are quarterly ("2022-Q3"); normalise to quarter-end
        # "YYYY-MM" ("2022-09") so lexicographical comparison against
        # purchase_date.strftime("%Y-%m") never rejects the purchase year
        # ('Q' > '1' in ASCII).
        normalised: dict[str, float] = {}
        for k, v in raw.items():
            if "-Q" in k:
                year, q = k.split("-Q", 1)
                normalised[f"{year}-{int(q) * 3:02d}"] = v
            else:
                normalised[k[:7]] = v
        return normalised
    return {}


def _real_estate_values(holdings, market: str = "TR") -> dict[int, dict]:
    """
    Estimated current value for real estate/land, via the market's OWN
    national house-price index. Labelled `source: "index"` so the caller can
    say it is an estimate rather than a price anyone quoted.
    """
    re_holdings = [
        h for h in holdings
        if h.asset_type in REAL_ESTATE_TYPES and h.purchase_date is not None
    ]
    if not re_holdings:
        return {}

    try:
        index = _national_housing_index(market)
    except Exception as exc:
        logger.warning("index valuation skipped for %s — source unavailable: %s",
                       market, type(exc).__name__)
        return {}

    if not index:
        return {}

    months = sorted(index)
    latest_val = index[months[-1]]

    out: dict[int, dict] = {}
    for h in re_holdings:
        purchase_month = h.purchase_date.strftime("%Y-%m")
        # closest index point at or before the purchase month
        base_months = [m for m in months if m <= purchase_month]
        if not base_months:
            continue
        base_val = index[base_months[-1]]
        if base_val <= 0:
            continue
        ratio = latest_val / base_val
        est = round(h.purchase_amount * ratio, 2)
        out[h.id] = {
            "value": est,
            "source": "index",
            "change_pct": round((ratio - 1) * 100, 1),
            # Which index produced this, so the UI can name it rather than
            # presenting an estimate as if someone had valued the property.
            "index_market": market,
        }
    return out


def enrich_holdings(holdings, user_currency: str = "TRY",
                    market: str = "TR") -> dict[int, dict]:
    """
    Map of holding.id -> {"value", "source", "change_pct"}.
    Priority: manual > live/index > purchase (absent entries mean purchase).

    `user_currency` is the currency every returned value is expressed in, so
    a total can be summed without adding dollars to lira.
    """
    enrichment: dict[int, dict] = {}
    enrichment.update(_exchange_values(holdings, user_currency))
    # Property is revalued with the index of the country its money is in: a
    # flat bought in lira does not follow the German index because its owner
    # switched the app to Germany.
    by_market: dict[str, list] = {}
    for h in holdings:
        by_market.setdefault(_market_of_currency(_held_currency(h), market), []).append(h)
    for m, group in by_market.items():
        enrichment.update(_real_estate_values(group, m))

    # manual overrides everything
    for h in holdings:
        if h.manual_current_value is not None:
            enrichment[h.id] = {
                "value": h.manual_current_value,
                "source": "manual",
                "change_pct": round((h.manual_current_value / h.purchase_amount - 1) * 100, 1)
                if h.purchase_amount else None,
            }

    # Every value in the reader's currency. Values above are in the currency
    # each holding was recorded in; after a market switch that is not the
    # reader's, and a TR reader's 150,000 TL showed as 150,000 EUR in
    # Germany. A holding whose rate is unknown is left out of totals rather
    # than counted at an assumed 1.0.
    target = (user_currency or "").upper()
    for h in holdings:
        held = _held_currency(h)
        if not target or held == target:
            continue
        rate = fx_service.rate(held, target)
        info = enrichment.get(h.id) or {"value": h.purchase_amount, "source": "purchase",
                                        "change_pct": None}
        enrichment[h.id] = {**info, "value": round(info["value"] * rate, 2) if rate else 0.0,
                            "converted_from": held, "rate_unknown": rate is None}
    return enrichment


def _held_currency(h) -> str:
    return (getattr(h, "currency", None) or LEGACY_CURRENCY).upper()


def _market_of_currency(currency: str, default: str) -> str:
    from backend.markets import MARKET_PACKS

    for code, pack in MARKET_PACKS.items():
        if pack.currency == currency:
            return code
    return default


def current_value(holding, enrichment: dict[int, dict]) -> float:
    """Best known value for a single holding."""
    info = enrichment.get(holding.id)
    if info:
        return info["value"]
    return holding.purchase_amount


def purchase_in(holding, user_currency: str) -> float:
    """What the holding cost, in the reader's currency at today's rate —
    0.0 when the rate is unknown (never counted at parity). Without it a
    switched reader's summary set 100,000 TL invested beside a value of
    EUR 1,734 and read as a 98% loss."""
    held = _held_currency(holding)
    target = (user_currency or held).upper()
    if held == target:
        return holding.purchase_amount
    rate = fx_service.rate(held, target)
    return holding.purchase_amount * rate if rate else 0.0
