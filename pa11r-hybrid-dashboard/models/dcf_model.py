from __future__ import annotations
import pandas as pd
from config import DCF_DEFAULTS

def _last(df, col, default):
    try: return float(df[col].dropna().iloc[-1])
    except Exception: return default

def run_dcf(historicals: pd.DataFrame, market_data: dict, assumptions: dict) -> dict:
    a={**DCF_DEFAULTS, **(assumptions or {})}; years=int(a.get('forecast_years',5)); rev=_last(historicals,'Revenue',100.0)
    f=[]; pv=0.0; wacc=float(a.get('wacc',0.095)); g=float(a.get('terminal_growth',0.025))
    ocfm=float(a.get('ocf_margin',0.18)); mcap=float(a.get('maintenance_capex_pct_revenue',0.03)); gcap=float(a.get('growth_capex_pct_revenue',0.02))
    for y in range(1,years+1):
        rev*=1+float(a.get('revenue_cagr',0.06)); fcf=rev*(ocfm-mcap-gcap-float(a.get('working_capital_pct_revenue',0.0)))
        pv+=fcf/((1+wacc)**y); f.append({'Year':y,'Revenue':rev,'FCF':fcf,'PV FCF':fcf/((1+wacc)**y)})
    terminal_fcf=f[-1]['FCF']*(1+g); warnings=[]
    if wacc<=g: tv=0; warnings.append('WACC must exceed terminal growth; terminal value set to 0.')
    else: tv=terminal_fcf/(wacc-g)
    pv_tv=tv/((1+wacc)**years); ev=pv+pv_tv; net_debt=float(a.get('net_debt', _last(historicals,'Net Debt',0)))
    eq=ev-net_debt; shares=float(a.get('diluted_shares', _last(historicals,'Diluted Shares', market_data.get('shares_outstanding') or 1))) or 1
    fv=eq/shares; price=market_data.get('price') or 0
    term_weight=pv_tv/ev if ev else 0
    if term_weight>0.75: warnings.append('Warning: This valuation depends heavily on terminal value; verify moat evidence supports it.')
    return {'forecast_table':pd.DataFrame(f),'enterprise_value':ev,'equity_value':eq,'fair_value_per_share':fv,'buy_price_after_margin_of_safety':fv*(1-float(a.get('margin_of_safety',0.3))),'upside_downside_pct':(fv/price-1) if price else None,'terminal_value_weight_pct':term_weight,'warnings':warnings}

def build_dcf_sensitivity_table(base_assumptions: dict, wacc_range: list[float], terminal_growth_range: list[float]) -> pd.DataFrame:
    rows=[]
    for w in wacc_range:
        row={'WACC':w}
        for g in terminal_growth_range:
            a={**base_assumptions,'wacc':w,'terminal_growth':g}
            row[f'{g:.1%}']=run_dcf(pd.DataFrame([{'Revenue':100,'Diluted Shares':1,'Net Debt':0}]), {'price':0}, a)['fair_value_per_share']
        rows.append(row)
    return pd.DataFrame(rows)
