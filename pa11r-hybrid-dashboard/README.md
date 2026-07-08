# PA-11R Hybrid Dashboard

PA-11R Hybrid is a retail-friendly valuation cockpit with institutional-quality evidence behind it. It layers SEC/EDGAR primary-source evidence, optional Finviz Elite enrichment, yfinance fallback data, DCF/reverse DCF modeling, moat analysis, management/M&A/compensation review, peer comparison, and a Buy / Watchlist / Avoid decision.

## Setup

```bash
pip install -r requirements.txt
streamlit run app.py
```

## Optional secrets

Create a local `.env` file. Do not commit it.

```env
FINVIZ_AUTH_TOKEN=PASTE_NEW_FINVIZ_TOKEN_HERE
SEC_USER_AGENT="Your Name your.email@example.com"
```

For Streamlit Cloud, use `.streamlit/secrets.toml`:

```toml
FINVIZ_AUTH_TOKEN = "PASTE_NEW_FINVIZ_TOKEN_HERE"
SEC_USER_AGENT = "Your Name your.email@example.com"
```

Finviz is optional. If the token is missing, invalid, expired, rate-limited, or returns HTML/login content, the app returns a clean unavailable object and continues with SEC and yfinance data.

## Data priority

1. SEC/EDGAR official data for filings, CIK mapping, company facts, financial evidence, and filing text.
2. Finviz Elite as optional enhancement for float, short float, relative volume, sector/industry, and snapshot fields.
3. yfinance fallback for price, OHLCV, market cap, enterprise value, shares, cash/debt, and financial statements.
4. Manual/default unavailable objects when data is missing.

## Run tests

```bash
pytest
```

## Notes

The app is intentionally simple: it is not an institutional terminal. It presents evidence-backed valuation, assumptions, risks, and decision support in a retail-friendly workflow.
