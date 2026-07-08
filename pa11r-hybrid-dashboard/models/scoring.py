import pandas as pd
def build_scorecard(dcf, reverse, moat, management, ma, comp, quality, op_lev, market_data):
    upside=dcf.get('upside_downside_pct') or 0; val_score=8 if upside>0.3 else 6 if upside>0 else 3
    if moat.get('moat_score',0)<4 and upside<0.8: val_score=min(val_score,6)
    cats=[('Business quality',6,0.15),('Financial quality',quality.get('quality_score',5),0.15),('Operating leverage',6,0.10),('Moat',moat.get('moat_score',5),0.10),('Management',management.get('management_score',5),0.10),('Capital allocation / M&A',ma.get('ma_quality_score',5),0.10),('SBC / alignment',comp.get('alignment_score',5),0.08),('Valuation',val_score,0.12),('Positioning / price action',5,0.10)]
    total=sum(s*10*w for _,s,w in cats); rec='Buy' if total>=70 and upside>0 else 'Watchlist' if total>=50 else 'Avoid'
    df=pd.DataFrame([{'Category':c,'Score':s,'Weight':w,'Weighted':s*10*w} for c,s,w in cats])
    return {'total_score':round(total,1),'recommendation':rec,'conviction':'Very High' if total>80 else 'High' if total>70 else 'Medium' if total>55 else 'Low','position_size_guidance':'Size only after evidence quality, valuation upside, and moat support align.','scorecard':df}
