from __future__ import annotations
import pandas as pd
from .finviz_fetcher import fetch_finviz_ticker_snapshot
from .sec_edgar_fetcher import get_cik_for_ticker, fetch_company_submissions, fetch_company_facts, get_latest_filings, download_filing_text, extract_core_financials_from_companyfacts
from .yfinance_fetcher import fetch_price_history, fetch_yfinance_snapshot, fetch_yfinance_financials

def load_company_dataset(ticker: str) -> dict:
    ticker=ticker.upper().strip(); warnings=[]; sources=[]
    yf_snap=fetch_yfinance_snapshot(ticker); finviz=fetch_finviz_ticker_snapshot(ticker); hist=fetch_price_history(ticker); yf_fin=fetch_yfinance_financials(ticker)
    if yf_snap.get("available"): sources.append("yfinance")
    else: warnings.append("yfinance snapshot unavailable")
    if finviz.get("available"): sources.append("finviz")
    else: warnings.append(f"Finviz unavailable: {finviz.get('error')}")
    cik=get_cik_for_ticker(ticker); submissions={}; facts={}; core={}; filings=[]; texts={}
    if cik:
        sources.append("SEC/EDGAR"); submissions=fetch_company_submissions(cik); facts=fetch_company_facts(cik); core=extract_core_financials_from_companyfacts(facts); filings=get_latest_filings(cik)
        for f in filings:
            if f["form"] in {"10-K","10-Q","DEF 14A"} and f["form"] not in texts:
                texts[f["form"]]=download_filing_text(f["filing_url"])
    else: warnings.append("SEC CIK unavailable")
    market={**yf_snap, **{k:v for k,v in finviz.items() if v is not None}}
    def first(*vals):
        return next((v for v in vals if v not in (None,"")), None)
    return {"ticker":ticker,"cik":cik,"company":first(finviz.get("company"), yf_snap.get("company")),"sector":first(finviz.get("sector"), yf_snap.get("sector")),"industry":first(finviz.get("industry"), yf_snap.get("industry")),"market_data":market,"price_history":hist,"financials":{"sec":core,"yfinance":yf_fin},"filings":{"latest_10k":next((x for x in filings if x['form']=='10-K'),{}),"latest_10q":next((x for x in filings if x['form']=='10-Q'),{}),"latest_proxy":next((x for x in filings if x['form']=='DEF 14A'),{}),"latest_8ks":[x for x in filings if x['form']=='8-K'][:5]},"filing_texts":texts,"submissions":submissions,"sources":sources,"warnings":warnings,"finviz_status":finviz}
