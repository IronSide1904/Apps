import re, pandas as pd
COLUMNS=['source','filing_type','section','clause_text','topic','model_line_affected','direction','confidence','suggested_assumption_change','evidence_grade']
KEYWORDS=[('capital expenditures|capex','Growth CAPEX','growth_capex_pct_revenue'),('backlog|remaining performance obligation','Backlog','revenue_growth'),('risk factor|competition','Risk','wacc'),('share-based compensation|stock compensation','SBC','diluted_shares'),('acquisition|business combination','M&A','scenario_probability'),('liquidity|operating cash','OCF','ocf_margin'),('gross margin','Gross Margin','gross_margin')]
def extract_relevant_clauses(filing_texts: dict) -> pd.DataFrame:
    rows=[]
    for ftype,text in (filing_texts or {}).items():
        if not text: continue
        sentences=re.split(r'(?<=[.!?])\s+', text[:200000])
        for s in sentences:
            low=s.lower()
            for pat,topic,line in KEYWORDS:
                if re.search(pat, low):
                    rows.append({'source':'SEC filing','filing_type':ftype,'section':'Auto-detected','clause_text':s[:700],'topic':topic,'model_line_affected':line,'direction':'review','confidence':'Medium' if len(s)>80 else 'Low','suggested_assumption_change':'review manually','evidence_grade':'Reported'})
                    break
            if len(rows)>=200: break
    return pd.DataFrame(rows, columns=COLUMNS)
