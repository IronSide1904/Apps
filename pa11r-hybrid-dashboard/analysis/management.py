def analyze_management_and_board(filing_texts, submissions):
    text=' '.join((filing_texts or {}).values()).lower(); founder='founder' in text
    return {'management_score':6 if founder else 5,'style':'Founder-compounder' if founder else 'Unknown','summary':'Management assessment is evidence-limited; review proxy and MD&A.','strengths':['Founder involvement mentioned.'] if founder else [],'red_flags':[],'model_implications':['Poor credibility should reduce conviction and scenario probability.']}
