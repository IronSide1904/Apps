from __future__ import annotations
import os, re
from functools import lru_cache
import pandas as pd
import requests
from bs4 import BeautifulSoup
from dotenv import load_dotenv
from config import SEC_CONFIG


def _secret(name: str):
    try:
        import streamlit as st
        return st.secrets.get(name)
    except Exception:
        return None


def get_sec_user_agent() -> str:
    load_dotenv()
    return str(_secret("SEC_USER_AGENT") or os.getenv("SEC_USER_AGENT") or "PA-11R Hybrid contact@example.com")


def _headers():
    return {"User-Agent": get_sec_user_agent(), "Accept-Encoding": "gzip, deflate", "Host": "data.sec.gov"}


@lru_cache(maxsize=1)
def fetch_ticker_cik_map() -> pd.DataFrame:
    try:
        r = requests.get(SEC_CONFIG["ticker_cik_url"], headers={"User-Agent": get_sec_user_agent()}, timeout=SEC_CONFIG["timeout"])
        r.raise_for_status()
        df = pd.DataFrame.from_dict(r.json(), orient="index")
        df["ticker"] = df["ticker"].str.upper()
        df["cik_str"] = df["cik_str"].astype(int).astype(str).str.zfill(10)
        return df
    except Exception:
        return pd.DataFrame(columns=["ticker", "cik_str", "title"])


def get_cik_for_ticker(ticker: str) -> str | None:
    df = fetch_ticker_cik_map()
    hit = df[df["ticker"] == ticker.upper()]
    return None if hit.empty else str(hit.iloc[0]["cik_str"])


def fetch_company_submissions(cik: str) -> dict:
    try:
        r = requests.get(f'{SEC_CONFIG["base_url"]}/submissions/CIK{cik}.json', headers=_headers(), timeout=SEC_CONFIG["timeout"])
        r.raise_for_status(); return r.json()
    except Exception as exc:
        return {"error": str(exc)}


def fetch_company_facts(cik: str) -> dict:
    try:
        r = requests.get(f'{SEC_CONFIG["base_url"]}/api/xbrl/companyfacts/CIK{cik}.json', headers=_headers(), timeout=SEC_CONFIG["timeout"])
        r.raise_for_status(); return r.json()
    except Exception as exc:
        return {"error": str(exc)}


def get_latest_filings(cik: str, forms=("10-K", "10-Q", "8-K", "DEF 14A")) -> list[dict]:
    sub = fetch_company_submissions(cik)
    recent = sub.get("filings", {}).get("recent", {})
    rows=[]
    for i, form in enumerate(recent.get("form", [])):
        if form in forms:
            acc = recent.get("accessionNumber", [None])[i]
            doc = recent.get("primaryDocument", [None])[i]
            clean = acc.replace("-", "") if acc else ""
            rows.append({"accession_number": acc, "form": form, "filing_date": recent.get("filingDate", [None])[i], "report_date": recent.get("reportDate", [None])[i], "primary_document": doc, "filing_url": f"https://www.sec.gov/Archives/edgar/data/{int(cik)}/{clean}/{doc}"})
    return rows


def download_filing_text(filing_url: str) -> str:
    try:
        r = requests.get(filing_url, headers={"User-Agent": get_sec_user_agent()}, timeout=SEC_CONFIG["timeout"])
        r.raise_for_status()
        soup = BeautifulSoup(r.text, "lxml")
        for tag in soup(["script", "style"]): tag.decompose()
        return re.sub(r"\s+", " ", soup.get_text(" ")).strip()
    except Exception:
        return ""

_TAGS = {
 "revenue":["Revenues","RevenueFromContractWithCustomerExcludingAssessedTax","SalesRevenueNet"],
 "gross_profit":["GrossProfit"], "operating_income":["OperatingIncomeLoss"], "net_income":["NetIncomeLoss"],
 "operating_cash_flow":["NetCashProvidedByUsedInOperatingActivities"], "capex":["PaymentsToAcquirePropertyPlantAndEquipment"],
 "depreciation_amortization":["DepreciationDepletionAndAmortization","DepreciationAndAmortization"], "assets":["Assets"],
 "liabilities":["Liabilities"], "cash":["CashAndCashEquivalentsAtCarryingValue"], "debt":["LongTermDebtAndFinanceLeaseObligationsCurrentAndNoncurrent","LongTermDebt"],
 "shares":["WeightedAverageNumberOfDilutedSharesOutstanding"], "sbc":["ShareBasedCompensation"], "stock_repurchases":["PaymentsForRepurchaseOfCommonStock"],
 "dividends":["PaymentsOfDividends"], "goodwill":["Goodwill"], "intangibles":["FiniteLivedIntangibleAssetsNet"], "backlog":["RevenueRemainingPerformanceObligation"]}

def _latest_unit(facts, tags):
    usgaap = facts.get("facts", {}).get("us-gaap", {})
    for tag in tags:
        units = usgaap.get(tag, {}).get("units", {})
        vals = units.get("USD") or units.get("shares") or next(iter(units.values()), []) if units else []
        vals = [v for v in vals if v.get("val") is not None]
        if vals:
            v = sorted(vals, key=lambda x: x.get("filed", ""))[-1]
            return {"value": v.get("val"), "period": v.get("fy") or v.get("end"), "form": v.get("form"), "filed": v.get("filed"), "source": "SEC companyfacts", "confidence": "reported"}
    return {"value": None, "period": None, "form": None, "filed": None, "source": "SEC companyfacts", "confidence": "unavailable"}

def extract_core_financials_from_companyfacts(companyfacts: dict) -> dict:
    return {k: _latest_unit(companyfacts, v) for k, v in _TAGS.items()}
