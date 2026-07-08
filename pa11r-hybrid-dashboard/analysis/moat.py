import pandas as pd
SOURCES=['Switching costs','Network effects','Scale advantage','Brand / trust','Technology / IP / patents','Distribution advantage','Data advantage','Regulatory barriers','Cost advantage','Ecosystem / platform lock-in','Customer embeddedness','Capital intensity / entry barriers']
def run_new_entrant_test(dataset, filing_texts, peers=None):
    text=' '.join((filing_texts or {}).values()).lower(); adv=[]
    for k in ['regulatory','certification','patent','scale','brand','integration','distribution']:
        if k in text: adv.append(k)
    score=min(10,3+len(adv))
    return {'entry_barrier_score':score,'summary':'New entrant barriers are proxy-scored from filings and business evidence.','entrant_risks':['Could underprice if switching costs are low.'],'incumbent_advantages':adv,'model_implications':['Higher entry barriers can support terminal multiple and lower risk premium.']}
def analyze_moat(dataset, historicals, filing_texts, peers=None, clauses=None):
    text=' '.join((filing_texts or {}).values()).lower(); rows=[]
    for s in SOURCES:
        key=s.split()[0].lower(); evidence='Proxy-based evidence found.' if key in text else 'No direct KPI disclosed.'; score=6 if key in text else 3
        rows.append({'moat_source':s,'score_1_to_10':score,'evidence':evidence,'counter_evidence':'Missing direct metrics such as churn, retention, or pricing power.','confidence':'Medium' if score>3 else 'Low','model_implication':'Adjust terminal growth/multiple only with supporting evidence.'})
    df=pd.DataFrame(rows); avg=float(df['score_1_to_10'].mean()); cls='Wide moat' if avg>=8 else 'Narrow moat' if avg>=6 else 'Emerging moat' if avg>=4.5 else 'Weak moat' if avg>=3 else 'No moat'
    return {'moat_score':round(avg,1),'classification':cls,'summary':'Moat score connects qualitative claims to measurable or proxy evidence; missing KPIs are not hallucinated.','moat_sources':df,'new_entrant_test':run_new_entrant_test(dataset, filing_texts, peers),'evidence':df[df.score_1_to_10>3]['moat_source'].tolist(),'counter_evidence':['Direct retention/churn/pricing-power evidence may be unavailable.'],'red_flags':['Warning: This valuation depends heavily on terminal value, but moat evidence is weak or unproven.'] if avg<4 else [],'peer_context':'Peer context unavailable or proxy-based.','dcf_implications':['Weak moat should cap terminal growth/multiple and raise margin of safety.'],'terminal_value_implication':'Do not use aggressive terminal value assumptions without durable moat evidence.','confidence':'Low' if avg<4 else 'Medium'}
