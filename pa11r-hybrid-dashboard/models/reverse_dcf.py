from __future__ import annotations
import pandas as pd

def run_reverse_dcf(market_data: dict, historicals: pd.DataFrame, base_assumptions: dict) -> dict:
    revenue=float(historicals.get('Revenue', pd.Series([100])).iloc[-1] or 100); ev=market_data.get('enterprise_value') or market_data.get('market_cap') or revenue*5
    ev_sales=ev/revenue if revenue else 0; implied=max(min((ev_sales/5-1)*0.08+0.06,0.40),-0.10); margin=min(max(ev_sales/40,0.05),0.35)
    case='Bear' if implied<0.03 else 'Base' if implied<0.10 else 'Bull' if implied<0.20 else 'Extreme Bull'
    user=base_assumptions.get('revenue_cagr',0.06)
    interp='Positive evidence exists, but market expectations may already be higher than your adjusted case.' if implied>user else 'User case is at or above market-implied growth.'
    return {'implied_revenue_cagr':implied,'implied_nopat_margin':margin,'implied_ocf_margin':margin+0.03,'implied_terminal_multiple':max(ev_sales*3,8),'market_case':case,'interpretation':interp,'gap_vs_user_case':{'revenue_cagr':user-implied}}
