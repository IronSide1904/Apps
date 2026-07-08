def analyze_risks_and_thesis_breakers(filing_texts, clauses, historicals):
    risks=[]
    if clauses is not None and not clauses.empty:
        risks=clauses[clauses['topic'].eq('Risk')]['clause_text'].head(5).tolist()
    return {'risk_score':6 if risks else 4,'top_risks':risks or ['Risk factor extraction unavailable; manual review required.'],'thesis_breakers':['Revenue growth, margins, cash conversion, or moat evidence deteriorates.'],'bear_case_implications':['Raise WACC, lower terminal multiple, and reduce scenario probability.']}
