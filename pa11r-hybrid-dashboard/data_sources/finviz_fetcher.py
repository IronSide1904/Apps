from __future__ import annotations

from io import StringIO
import os
import re
import pandas as pd
import requests
from dotenv import load_dotenv

from config import FINVIZ_COLUMNS, FINVIZ_CONFIG


def _secret(name: str):
    try:
        import streamlit as st
        return st.secrets.get(name) if hasattr(st, "secrets") else None
    except Exception:
        return None


def get_finviz_auth_token() -> str | None:
    """Load Finviz token safely from Streamlit secrets, environment, or .env."""
    token = _secret("FINVIZ_AUTH_TOKEN")
    if token:
        return str(token)
    token = os.getenv("FINVIZ_AUTH_TOKEN")
    if token:
        return token
    load_dotenv()
    return os.getenv("FINVIZ_AUTH_TOKEN")


def unavailable_snapshot(ticker: str, error: str) -> dict:
    keys = ["company", "sector", "industry", "market_cap", "shares_outstanding", "shares_float", "relative_volume", "average_volume", "volume", "price", "change", "atr", "beta", "short_float"]
    return {"available": False, "source": "finviz", "error": error, "ticker": ticker.upper(), **{k: None for k in keys}}


def build_finviz_export_url(columns=None, filters=None) -> tuple[str, dict]:
    token = get_finviz_auth_token()
    explicit = [str(v) for v in FINVIZ_COLUMNS.values() if v]
    params = {"v": FINVIZ_CONFIG["view"], "f": filters or FINVIZ_CONFIG["default_filters"], "ft": FINVIZ_CONFIG["filter_type"]}
    if columns or explicit:
        params["c"] = columns or ",".join(explicit)
    if token:
        params["auth"] = token
    return FINVIZ_CONFIG["base_url"], params


def fetch_finviz_export(columns: str | None = None, filters: str = "geo_usa") -> pd.DataFrame:
    if not get_finviz_auth_token():
        raise ValueError("FINVIZ_AUTH_TOKEN missing or invalid")
    url, params = build_finviz_export_url(columns, filters)
    try:
        resp = requests.get(url, params=params, timeout=FINVIZ_CONFIG["timeout"])
        text = resp.text or ""
        low = text[:500].lower()
        if resp.status_code in {401, 403} or "login" in low or "<html" in low:
            raise ValueError("FINVIZ_AUTH_TOKEN missing or invalid")
        if resp.status_code == 429 or "rate limit" in low:
            raise ValueError("Finviz rate limit")
        if not text.strip():
            raise ValueError("Finviz empty response")
        df = pd.read_csv(StringIO(text))
        if df.empty or len(df.columns) == 0:
            raise ValueError("Finviz invalid or empty CSV")
        return normalize_finviz_dataframe(df)
    except requests.Timeout as exc:
        raise ValueError("Finviz request timed out") from exc
    except requests.RequestException as exc:
        raise ValueError(f"Finviz network error: {exc}") from exc
    except pd.errors.ParserError as exc:
        raise ValueError("Finviz invalid CSV") from exc


def parse_human_number(value):
    if value is None or (isinstance(value, float) and pd.isna(value)):
        return None
    if isinstance(value, (int, float)):
        return value
    s = str(value).strip().replace(",", "")
    if s in {"", "-", "N/A", "nan", "None"}:
        return None
    pct = s.endswith("%")
    if pct:
        s = s[:-1]
    m = re.fullmatch(r"([-+]?\d*\.?\d+)([KMBT])?", s, re.I)
    if not m:
        try:
            return float(s)
        except ValueError:
            return value
    num = float(m.group(1)); suffix = (m.group(2) or "").upper()
    mult = {"K": 1e3, "M": 1e6, "B": 1e9, "T": 1e12}.get(suffix, 1)
    out = num * mult
    return out / 100 if pct else out


def normalize_finviz_dataframe(df: pd.DataFrame) -> pd.DataFrame:
    out = df.copy()
    out.columns = [re.sub(r"[^a-z0-9]+", "_", c.strip().lower()).strip("_") for c in out.columns]
    for col in out.columns:
        if col not in {"ticker", "company", "sector", "industry"}:
            out[col] = out[col].map(parse_human_number)
    return out


def fetch_finviz_ticker_snapshot(ticker: str) -> dict:
    try:
        df = fetch_finviz_export()
        if "ticker" not in df.columns:
            return unavailable_snapshot(ticker, "Finviz ticker column unavailable; provide explicit column IDs or broad export URL")
        row = df[df["ticker"].astype(str).str.upper() == ticker.upper()]
        if row.empty:
            return unavailable_snapshot(ticker, "Ticker not found in Finviz export")
        r = row.iloc[0].to_dict()
        snap = unavailable_snapshot(ticker, None)
        snap["available"] = True; snap["error"] = None
        aliases = {"market_cap":"market_cap", "shares_outstanding":"shares_outstanding", "shares_float":"shares_float", "relative_volume":"relative_volume", "average_volume":"average_volume", "volume":"volume", "current_volume":"volume", "short_float":"short_float"}
        for k in list(snap.keys()):
            if k in r: snap[k] = r[k]
        for src, dst in aliases.items():
            if src in r: snap[dst] = r[src]
        return snap
    except Exception as exc:
        return unavailable_snapshot(ticker, str(exc))
