from unittest.mock import patch, Mock
from data_sources.sec_edgar_fetcher import get_cik_for_ticker, extract_core_financials_from_companyfacts

def test_get_cik_for_ticker_mock():
    import pandas as pd
    with patch('data_sources.sec_edgar_fetcher.fetch_ticker_cik_map', return_value=pd.DataFrame([{'ticker':'AAPL','cik_str':'0000320193'}])):
        assert get_cik_for_ticker('aapl') == '0000320193'

def test_missing_companyfacts_tags():
    out=extract_core_financials_from_companyfacts({'facts':{'us-gaap':{}}})
    assert out['revenue']['value'] is None
