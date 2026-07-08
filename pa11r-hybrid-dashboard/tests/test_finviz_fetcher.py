import os
from unittest.mock import patch, Mock
import pandas as pd
from data_sources.finviz_fetcher import parse_human_number, fetch_finviz_ticker_snapshot, fetch_finviz_export

def test_parse_human_number():
    assert parse_human_number('1.2B') == 1200000000
    assert parse_human_number('450M') == 450000000
    assert parse_human_number('800K') == 800000
    assert parse_human_number('3.4%') == 0.034
    assert parse_human_number('-') is None

def test_missing_token_snapshot(monkeypatch):
    monkeypatch.delenv('FINVIZ_AUTH_TOKEN', raising=False)
    with patch('data_sources.finviz_fetcher._secret', return_value=None):
        snap=fetch_finviz_ticker_snapshot('AAPL')
    assert snap['available'] is False

def test_html_login_detected(monkeypatch):
    monkeypatch.setenv('FINVIZ_AUTH_TOKEN','bad')
    resp=Mock(status_code=200, text='<html>login</html>')
    with patch('requests.get', return_value=resp):
        try: fetch_finviz_export()
        except ValueError as e: assert 'invalid' in str(e)

def test_valid_csv_parsed(monkeypatch):
    monkeypatch.setenv('FINVIZ_AUTH_TOKEN','ok')
    resp=Mock(status_code=200, text='Ticker,Market Cap,Change\nAAPL,1.2B,3.4%\n')
    with patch('requests.get', return_value=resp):
        df=fetch_finviz_export()
    assert df.loc[0,'market_cap'] == 1200000000
