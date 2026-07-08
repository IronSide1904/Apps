from __future__ import annotations
import pandas as pd

def fetch_price_history(ticker: str, period="5y") -> pd.DataFrame:
    try:
        import yfinance as yf
        return yf.Ticker(ticker).history(period=period).reset_index()
    except Exception:
        return pd.DataFrame()

def fetch_yfinance_snapshot(ticker: str) -> dict:
    base={"available":False,"source":"yfinance","ticker":ticker.upper(),"price":None,"market_cap":None,"enterprise_value":None,"sector":None,"industry":None,"beta":None,"shares_outstanding":None,"cash":None,"debt":None,"error":None}
    try:
        import yfinance as yf
        info = yf.Ticker(ticker).get_info()
        base.update({"available": True, "price": info.get("currentPrice") or info.get("regularMarketPrice"), "market_cap": info.get("marketCap"), "enterprise_value": info.get("enterpriseValue"), "sector": info.get("sector"), "industry": info.get("industry"), "beta": info.get("beta"), "shares_outstanding": info.get("sharesOutstanding"), "cash": info.get("totalCash"), "debt": info.get("totalDebt"), "company": info.get("longName") or info.get("shortName")})
    except Exception as exc:
        base["error"] = str(exc)
    return base

def fetch_yfinance_financials(ticker: str) -> dict:
    try:
        import yfinance as yf
        t = yf.Ticker(ticker)
        return {"available": True, "income_statement": t.financials, "cashflow": t.cashflow, "balance_sheet": t.balance_sheet, "source": "yfinance"}
    except Exception as exc:
        return {"available": False, "source": "yfinance", "error": str(exc)}
