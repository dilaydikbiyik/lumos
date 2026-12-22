"""
Time Machine — historical simulation of a portfolio allocation.

Answers "what if you had built this portfolio N years ago?" with honest
worst-case framing (max drawdown, longest stagnation) so beginners see
the character of what they are buying, not just the happy line.
"""
import logging
from typing import cast

import pandas as pd

from backend.markets import get_market_pack
from backend.services import inflation_service
from backend.services.fx_history import in_home_currency
from backend.services.market_data import fetch_price_history
from backend.services.portfolio_series import build_normalized_series

logger = logging.getLogger("lumos.backtest")

# A period counts as "stagnation" when price stays within this band
STAGNATION_BAND = 0.05  # ±5%
TRADING_DAYS_PER_MONTH = 21


def _max_drawdown(series: pd.Series) -> dict:
    """Deepest peak-to-trough fall and how long recovery took."""
    running_max = series.cummax()
    drawdown = series / running_max - 1.0
    trough_idx = drawdown.idxmin()
    depth = float(drawdown.min())
    peak_value = float(running_max.loc[trough_idx])
    trough_value = float(series.loc[trough_idx])

    # Recovery: trading days after the trough until the previous peak is regained
    if depth >= 0.0:
        recovery_days: int | None = 0
    else:
        after = series.loc[trough_idx:]
        recovered = after[after >= peak_value]
        recovery_days = (
            len(after.loc[:recovered.index[0]]) - 1 if not recovered.empty else None
        )

    return {
        "max_drawdown_pct": round(depth * 100, 2),
        "recovery_trading_days": recovery_days,  # None = never recovered in window
        "drawdown_peak_value": round(peak_value, 2),
        "drawdown_trough_value": round(trough_value, 2),
        "drawdown_loss_amount": round(max(peak_value - trough_value, 0.0), 2),
    }


def _longest_stagnation_months(series: pd.Series) -> float:
    """
    Longest stretch (in months) where price never left a ±5% band around
    the stretch's starting price — "the asset went nowhere".
    """
    values = series.to_numpy()
    if len(values) == 0:
        return 0.0
    longest = 0
    start = 0
    anchor = values[0]

    for i, value in enumerate(values):
        if anchor <= 0 or abs(value / anchor - 1.0) > STAGNATION_BAND:
            longest = max(longest, i - start)
            start = i
            anchor = value
    longest = max(longest, len(values) - start)

    return round(longest / TRADING_DAYS_PER_MONTH, 1)


def run_backtest(weights: dict[str, float], budget: float, period: str = "5y",
                 market: str = "TR") -> dict:
    """
    Simulate holding a weighted portfolio over the period.

    Args:
        weights: ticker -> weight (should sum to ~1)
        budget:  starting amount (user's own money — makes the numbers real)
        period:  yfinance period string ("1y", "3y", "5y")

    Returns:
        dict with final value, total return, per-asset character metrics,
        and a downsampled value series for charting.
    """
    # In the reader's currency before anything is combined: see fx_history.
    history = in_home_currency(fetch_price_history(list(weights), period=period),
                               get_market_pack(market).currency, period)

    # Renormalized, coverage-guarded portfolio series (starts at 1.0) —
    # prevents partial yfinance data from misrepresenting the return.
    portfolio = build_normalized_series(history, weights)
    value_series = portfolio * budget

    # Per-asset frame for character metrics (aligned on common dates)
    frame = pd.DataFrame({t: s for t, s in history.items() if s is not None and not s.empty}).dropna()

    drawdown = _max_drawdown(value_series)

    per_asset = {}
    for ticker in weights:
        if ticker not in frame:
            continue
        s = cast(pd.Series, frame[ticker])
        per_asset[ticker] = {
            **_max_drawdown(s),
            "longest_stagnation_months": _longest_stagnation_months(s),
            "total_return_pct": round((float(s.iloc[-1] / s.iloc[0]) - 1) * 100, 2),
        }

    # Downsample to ~120 points for the frontend chart, always keeping the final close
    step = max(len(value_series) // 120, 1)
    sampled = value_series.iloc[::step]
    if len(value_series) > 0 and sampled.index[-1] != value_series.index[-1]:
        sampled = pd.concat([sampled, value_series.iloc[[-1]]])
    chart = [
        {"date": str(idx.date() if isinstance(idx, pd.Timestamp) else idx), "value": round(float(v), 2)}
        for idx, v in sampled.items()
    ]

    total_return_pct = round((float(value_series.iloc[-1]) / budget - 1) * 100, 2)

    # Real (inflation-adjusted) return — deflated by the ACTUAL covered span
    # of the overlapping price series, not the nominal requested period (if a
    # young fund shortened a 5y backtest to 2y, deflating by 5y of CPI would
    # manufacture a huge fake loss).
    requested_years = {"1y": 1, "3y": 3, "5y": 5}.get(period, 1)
    try:
        span_days = (pd.Timestamp(value_series.index[-1]) - pd.Timestamp(value_series.index[0])).days
        actual_years = max(round(span_days / 365.25, 2), 1 / 12) if span_days > 0 else float(requested_years)
    except Exception:
        actual_years = float(requested_years)
    deflate_years = min(actual_years, float(requested_years)) if actual_years < requested_years * 0.9 else float(requested_years)
    start_month, end_month = inflation_service.inflation_window(deflate_years, market)
    try:
        # Deflated by the READER'S inflation. This omitted the market, so
        # "the honest number most apps hide" was deflated by Turkish
        # inflation for every US and German reader — roughly 2% a month
        # against their real 0.55%, which turns a genuine gain into a
        # fabricated loss. Dishonest in exactly the place that claims
        # otherwise.
        real_pct = inflation_service.real_return_pct(
            total_return_pct, start_month, end_month, market)
    except (ValueError, KeyError, ZeroDivisionError):   # no inflation data for the window
        real_pct = None

    return {
        "period": period,
        "actual_years": round(deflate_years, 2),
        "start_value": budget,
        "final_value": round(float(value_series.iloc[-1]), 2),
        "total_return_pct": total_return_pct,
        "real_return_pct": real_pct,
        **drawdown,
        "worst_value": round(float(value_series.min()), 2),
        "per_asset": per_asset,
        "chart": chart,
    }
