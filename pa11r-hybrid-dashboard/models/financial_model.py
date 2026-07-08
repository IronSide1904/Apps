from __future__ import annotations
import pandas as pd

def build_historical_financial_table(dataset: dict) -> pd.DataFrame:
    sec=dataset.get('financials',{}).get('sec',{})
    def val(k): return (sec.get(k) or {}).get('value')
    revenue=val('revenue') or 100.0; gp=val('gross_profit') or revenue*0.5; ebit=val('operating_income') or revenue*0.15
    ocf=val('operating_cash_flow') or revenue*0.18; capex=abs(val('capex') or revenue*0.04); da=val('depreciation_amortization') or capex*0.6
    maint=min(capex, da); shares=val('shares') or dataset.get('market_data',{}).get('shares_outstanding') or 1
    debt=val('debt') or dataset.get('market_data',{}).get('debt') or 0; cash=val('cash') or dataset.get('market_data',{}).get('cash') or 0
    row={"Period": (sec.get('revenue') or {}).get('period') or 'Latest',"Revenue":revenue,"Gross Profit":gp,"Gross Margin":gp/revenue if revenue else None,"OPEX":max(gp-ebit,0),"EBITDA":ebit+da,"EBIT":ebit,"NOPAT":ebit*(1-0.21),"Net Income":val('net_income'),"OCF":ocf,"Adjusted OCF":ocf,"Maintenance CAPEX":maint,"Growth CAPEX":max(capex-maint,0),"Total CAPEX":capex,"FCF":ocf-capex,"Adjusted FCF":ocf-capex,"SBC":val('sbc'),"Diluted Shares":shares,"Net Debt":debt-cash}
    return pd.DataFrame([row])
