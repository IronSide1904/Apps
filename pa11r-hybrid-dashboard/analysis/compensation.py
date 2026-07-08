import pandas as pd
def analyze_compensation_alignment(filing_texts, historicals):
    rev=float(historicals.get('Revenue',[0]).iloc[-1] or 0); sbc=float(historicals.get('SBC',[0]).fillna(0).iloc[-1] if 'SBC' in historicals else 0); flags=[]
    if rev and sbc/rev>0.1: flags.append('Heavy SBC as a percentage of revenue.')
    return {'alignment_score':max(1,7-len(flags)*2),'summary':'Compensation and SBC reviewed; proxy details may be unavailable.','compensation_table':pd.DataFrame(columns=['executive','salary','bonus','equity_awards','metrics']),'sbc_table':pd.DataFrame([{'SBC':sbc,'SBC % Revenue':sbc/rev if rev else None}]),'red_flags':flags,'model_implications':['Persistent dilution should lower per-share fair value.']}
