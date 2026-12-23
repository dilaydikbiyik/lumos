"""
Commercial market-data provider adapter tests (EODHD & Twelve Data).
"""
from unittest.mock import MagicMock, patch

import pandas as pd

from backend.config import settings
from backend.services import market_data, market_data_providers


def test_symbol_normalization_across_markets():
    assert market_data_providers.to_eodhd_symbol("SPY") == "SPY.US"
    assert market_data_providers.to_eodhd_symbol("ISCTR.IS") == "ISCTR.IS"
    assert market_data_providers.to_eodhd_symbol("EUNL.DE") == "EUNL.XETRA"
    assert market_data_providers.to_eodhd_symbol("VWRL.L") == "VWRL.LSE"
    assert market_data_providers.to_eodhd_symbol("USDTRY=X") == "USDTRY.FOREX"
    assert market_data_providers.to_eodhd_symbol("GC=F") is None

    assert market_data_providers.to_twelvedata_params("SPY") == ("SPY", None)
    assert market_data_providers.to_twelvedata_params("ISCTR.IS") == ("ISCTR", "BIST")
    assert market_data_providers.to_twelvedata_params("EUNL.DE") == ("EUNL", "XETRA")
    assert market_data_providers.to_twelvedata_params("VWRL.L") == ("VWRL", "LSE")
    assert market_data_providers.to_twelvedata_params("USDTRY=X") == ("USD/TRY", None)


def test_active_provider_selection_and_metadata():
    with patch.object(settings, "MARKET_DATA_PROVIDER", "auto"), \
         patch.object(settings, "EODHD_API_KEY", ""), \
         patch.object(settings, "TWELVEDATA_API_KEY", ""):
        assert market_data_providers.active_provider_name() == "yfinance"
        assert market_data_providers.data_source_metadata()["licensed"] is False

    with patch.object(settings, "MARKET_DATA_PROVIDER", "auto"), \
         patch.object(settings, "EODHD_API_KEY", "eod-key"), \
         patch.object(settings, "TWELVEDATA_API_KEY", "td-key"):
        assert market_data_providers.active_provider_name() == "eodhd"
        assert market_data_providers.data_source_metadata()["licensed"] is True

    with patch.object(settings, "MARKET_DATA_PROVIDER", "twelvedata"), \
         patch.object(settings, "EODHD_API_KEY", "eod-key"), \
         patch.object(settings, "TWELVEDATA_API_KEY", "td-key"):
        assert market_data_providers.active_provider_name() == "twelvedata"


def test_eodhd_history_fetches_and_parses_adjusted_closes():
    fake_resp = MagicMock()
    fake_resp.status_code = 200
    fake_resp.json.return_value = [
        {"date": "2026-10-01", "close": 100.0, "adjusted_close": 99.5},
        {"date": "2026-10-02", "close": 102.0, "adjusted_close": 101.5},
    ]
    fake_client = MagicMock()
    fake_client.get.return_value = fake_resp

    with patch.object(settings, "EODHD_API_KEY", "eod-secret"), \
         patch.object(market_data_providers, "_get_http_client", return_value=fake_client):
        res = market_data_providers.fetch_eodhd_history(["SPY"], period="1mo", adjusted=True)

    assert "SPY" in res
    assert list(res["SPY"].values) == [99.5, 101.5]
    assert fake_client.get.call_args.args[0].endswith("/SPY.US")


def test_twelvedata_history_fetches_and_parses_closes():
    fake_resp = MagicMock()
    fake_resp.status_code = 200
    fake_resp.json.return_value = {
        "values": [
            {"datetime": "2026-10-01", "close": "50.25"},
            {"datetime": "2026-10-02", "close": "51.00"},
        ]
    }
    fake_client = MagicMock()
    fake_client.get.return_value = fake_resp

    with patch.object(settings, "TWELVEDATA_API_KEY", "td-secret"), \
         patch.object(market_data_providers, "_get_http_client", return_value=fake_client):
        res = market_data_providers.fetch_twelvedata_history(["ISCTR.IS"], period="1mo")

    assert "ISCTR.IS" in res
    assert list(res["ISCTR.IS"].values) == [50.25, 51.0]
    assert fake_client.get.call_args.kwargs["params"]["exchange"] == "BIST"


def test_market_data_prefers_commercial_and_skips_yfinance_when_complete():
    series = {"SPY": pd.Series([500.0, 505.0], index=pd.to_datetime(["2026-10-01", "2026-10-02"]))}

    with patch.object(settings, "MARKET_DATA_PROVIDER", "auto"), \
         patch.object(settings, "EODHD_API_KEY", "eod-secret"), \
         patch.object(market_data.cache_service, "get", return_value=None), \
         patch.object(market_data.cache_service, "set"), \
         patch.object(market_data_providers, "fetch_commercial_history", return_value=series) as m_comm, \
         patch.object(market_data.yf, "download") as m_yf:
        out = market_data.fetch_price_history(["SPY"], period="1mo")

    assert "SPY" in out
    m_comm.assert_called_once()
    m_yf.assert_not_called()
