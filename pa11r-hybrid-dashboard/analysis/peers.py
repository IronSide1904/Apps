import pandas as pd
from data_sources.yfinance_fetcher import fetch_yfinance_snapshot
OVERRIDES={'AAPL':['MSFT','GOOGL','NVDA'],'MSFT':['AAPL','GOOGL','ORCL'],'NVDA':['AMD','AVGO','INTC'],'TSLA':['F','GM','RIVN'],'AMD':['NVDA','INTC','QCOM']}
def select_peer_candidates(ticker, sector, industry): return OVERRIDES.get(ticker.upper(), [])
def build_peer_comparison(ticker, peers):
    rows=[]
    for p in [ticker]+(peers or []):
        s=fetch_yfinance_snapshot(p); rows.append({'Ticker':p,'Market cap':s.get('market_cap'),'EV':s.get('enterprise_value'),'Beta':s.get('beta'),'Price':s.get('price'),'Revenue growth':None,'Gross margin':None,'Operating margin':None,'FCF yield':None,'Short float':None})
    return pd.DataFrame(rows)
