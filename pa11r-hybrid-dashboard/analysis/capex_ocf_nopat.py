def analyze_capex_ocf_nopat_quality(historicals, clauses):
    flags=[]; rev=float(historicals.get('Revenue',[0]).iloc[-1] or 0); ocf=float(historicals.get('OCF',[0]).iloc[-1] or 0); cap=float(historicals.get('Total CAPEX',[0]).iloc[-1] or 0); nopat=float(historicals.get('NOPAT',[0]).iloc[-1] or 0)
    if rev and cap/rev>0.15: flags.append('CAPEX intensity is high; verify maintenance vs growth split.')
    if nopat and ocf/nopat<0.8: flags.append('OCF conversion trails NOPAT; review working capital and one-time cash items.')
    score=max(1,8-len(flags)*2)
    return {'summary':'Cash conversion and reinvestment reviewed using reported/proxy financials.','quality_score':score,'red_flags':flags,'model_implications':['Use D&A as maintenance CAPEX proxy when no split is disclosed.'],'suggested_dcf_adjustments':['Reduce OCF margin or raise CAPEX if red flags persist.']}
