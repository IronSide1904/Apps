FINVIZ_CONFIG = {
    "enabled": True,
    "base_url": "https://elite.finviz.com/export",
    "default_filters": "geo_usa",
    "view": "111",
    "filter_type": "4",
    "timeout": 20,
    "cache_minutes": 60,
}

FINVIZ_COLUMNS = {
    "ticker": None,
    "company": None,
    "sector": None,
    "industry": None,
    "market_cap": None,
    "shares_outstanding": None,
    "shares_float": None,
    "relative_volume": None,
    "average_volume": None,
    "volume": None,
    "price": None,
    "change": None,
    "atr": None,
    "beta": None,
    "short_float": None,
}

SEC_CONFIG = {
    "enabled": True,
    "base_url": "https://data.sec.gov",
    "ticker_cik_url": "https://www.sec.gov/files/company_tickers.json",
    "timeout": 20,
    "cache_minutes": 360,
}

DCF_DEFAULTS = {
    "forecast_years": 5,
    "wacc": 0.095,
    "terminal_growth": 0.025,
    "terminal_multiple": 15.0,
    "tax_rate": 0.21,
    "margin_of_safety": 0.30,
}

DEBUG_MODE = False
