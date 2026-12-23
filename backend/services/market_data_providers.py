"""
Commercial market-data provider adapters (EODHD and Twelve Data).

Lumos's free development default is yfinance, which is not commercially
licensed for paid global distribution. This module provides clean,
pooled-HTTP adapters for licensed providers that cover Lumos's exact market
footprint (US, BIST/.IS, XETRA/.DE, LSE/.L, and FX pairs):

  - EODHD (https://eodhd.com) — single API for US, .IS, .XETRA, .LSE, FOREX
  - Twelve Data (https://twelvedata.com) — global equities, ETFs, and FX

When no commercial key is configured (or MARKET_DATA_PROVIDER="yfinance"),
this module stays completely dormant and market_data.py continues to use
yfinance with its 3-tier cache.
"""
from __future__ import annotations

from datetime import date, timedelta
import logging
import threading
from typing import Any, Optional

import httpx
import pandas as pd

from backend.config import settings

logger = logging.getLogger("lumos.market_data.providers")

_client_lock = threading.Lock()
_http_client: Optional[httpx.Client] = None

_PERIOD_DAYS: dict[str, int] = {
    "5d": 10,
    "1mo": 35,
    "3mo": 100,
    "6mo": 195,
    "1y": 375,
    "2y": 745,
    "3y": 1110,
    "5y": 1845,
    "10y": 3670,
    "max": 7300,
}


def _get_http_client() -> httpx.Client:
    global _http_client
    with _client_lock:
        if _http_client is None or _http_client.is_closed:
            _http_client = httpx.Client(
                timeout=15.0,
                limits=httpx.Limits(max_connections=16, max_keepalive_connections=8),
            )
        return _http_client


def _period_start_date(period: str) -> str:
    days = _PERIOD_DAYS.get(period, 375)
    return (date.today() - timedelta(days=days)).isoformat()


def active_provider_name() -> str:
    """Resolve the active price-history provider from configuration."""
    mode = settings.MARKET_DATA_PROVIDER
    if mode == "yfinance":
        return "yfinance"
    if mode == "eodhd":
        return "eodhd" if settings.EODHD_API_KEY else "yfinance"
    if mode == "twelvedata":
        return "twelvedata" if settings.TWELVEDATA_API_KEY else "yfinance"
    # "auto": prefer licensed providers in order, else fall back to yfinance
    if settings.EODHD_API_KEY:
        return "eodhd"
    if settings.TWELVEDATA_API_KEY:
        return "twelvedata"
    return "yfinance"


def is_commercial_configured() -> bool:
    return active_provider_name() != "yfinance"


def data_source_metadata() -> dict[str, Any]:
    """Transparency metadata describing the active price source and delay."""
    provider = active_provider_name()
    return {
        "provider": provider,
        "licensed": provider != "yfinance",
        "delay": "eod" if provider != "yfinance" else "delayed",
    }


def to_eodhd_symbol(ticker: str) -> Optional[str]:
    """Map Lumos/Yahoo-style ticker symbols to EODHD exchange notation."""
    if not ticker or ticker.startswith("^") or ticker.endswith("=F"):
        return None
    if ticker.endswith("=X"):
        pair = ticker[:-2].upper()
        return f"{pair}.FOREX" if len(pair) == 6 else None
    if ticker.endswith(".IS"):
        return ticker
    if ticker.endswith(".DE"):
        return f"{ticker[:-3]}.XETRA"
    if ticker.endswith(".L"):
        return f"{ticker[:-2]}.LSE"
    if "." in ticker:
        return ticker
    return f"{ticker}.US"


def to_twelvedata_params(ticker: str) -> Optional[tuple[str, Optional[str]]]:
    """Map Lumos/Yahoo-style ticker symbols to (symbol, exchange) for Twelve Data."""
    if not ticker or ticker.startswith("^") or ticker.endswith("=F"):
        return None
    if ticker.endswith("=X"):
        pair = ticker[:-2].upper()
        return (f"{pair[:3]}/{pair[3:]}", None) if len(pair) == 6 else None
    if ticker.endswith(".IS"):
        return (ticker[:-3], "BIST")
    if ticker.endswith(".DE"):
        return (ticker[:-3], "XETRA")
    if ticker.endswith(".L"):
        return (ticker[:-2], "LSE")
    if "." in ticker:
        return None
    return (ticker, None)


def fetch_eodhd_history(
    tickers: list[str],
    period: str = "1y",
    adjusted: bool = True,
) -> dict[str, pd.Series]:
    """Fetch daily close series from EODHD for each supported ticker."""
    api_key = settings.EODHD_API_KEY
    if not api_key:
        return {}

    start = _period_start_date(period)
    client = _get_http_client()
    result: dict[str, pd.Series] = {}

    for ticker in tickers:
        symbol = to_eodhd_symbol(ticker)
        if not symbol:
            continue
        try:
            resp = client.get(
                f"https://eodhd.com/api/eod/{symbol}",
                params={"api_token": api_key, "fmt": "json", "from": start},
            )
            if resp.status_code != 200:
                logger.warning("eodhd symbol=%s status=%s", symbol, resp.status_code)
                continue
            rows = resp.json()
            if not isinstance(rows, list) or not rows:
                continue
            dates: list[str] = []
            values: list[float] = []
            price_field = "adjusted_close" if adjusted else "close"
            for row in rows:
                if not isinstance(row, dict):
                    continue
                d = row.get("date")
                val = row.get(price_field)
                if val is None:
                    val = row.get("close")
                if d and val is not None:
                    dates.append(str(d))
                    values.append(float(val))
            if dates:
                series = pd.Series(values, index=pd.to_datetime(dates), name=ticker).sort_index()
                if not series.empty:
                    result[ticker] = series
        except Exception as exc:
            logger.warning("eodhd fetch failed for %s (%s)", ticker, type(exc).__name__)
    return result


def fetch_twelvedata_history(
    tickers: list[str],
    period: str = "1y",
) -> dict[str, pd.Series]:
    """Fetch daily close series from Twelve Data for each supported ticker."""
    api_key = settings.TWELVEDATA_API_KEY
    if not api_key:
        return {}

    start = _period_start_date(period)
    client = _get_http_client()
    result: dict[str, pd.Series] = {}

    for ticker in tickers:
        mapped = to_twelvedata_params(ticker)
        if mapped is None:
            continue
        symbol, exchange = mapped
        params: dict[str, str] = {
            "symbol": symbol,
            "interval": "1day",
            "start_date": start,
            "order": "ASC",
            "apikey": api_key,
        }
        if exchange:
            params["exchange"] = exchange
        try:
            resp = client.get("https://api.twelvedata.com/time_series", params=params)
            if resp.status_code != 200:
                logger.warning("twelvedata symbol=%s status=%s", symbol, resp.status_code)
                continue
            payload = resp.json()
            rows = payload.get("values") if isinstance(payload, dict) else None
            if not isinstance(rows, list) or not rows:
                continue
            dates: list[str] = []
            values: list[float] = []
            for row in rows:
                if not isinstance(row, dict):
                    continue
                d = row.get("datetime")
                val = row.get("close")
                if d and val is not None:
                    dates.append(str(d))
                    values.append(float(val))
            if dates:
                series = pd.Series(values, index=pd.to_datetime(dates), name=ticker).sort_index()
                if not series.empty:
                    result[ticker] = series
        except Exception as exc:
            logger.warning("twelvedata fetch failed for %s (%s)", ticker, type(exc).__name__)
    return result


def fetch_commercial_history(
    tickers: list[str],
    period: str = "1y",
    adjusted: bool = True,
) -> dict[str, pd.Series]:
    """Dispatch to the configured commercial provider, or {} when dormant."""
    provider = active_provider_name()
    if provider == "eodhd":
        return fetch_eodhd_history(tickers, period=period, adjusted=adjusted)
    if provider == "twelvedata":
        return fetch_twelvedata_history(tickers, period=period)
    return {}
