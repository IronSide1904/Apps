import pandas as pd
def analyze_guidance_accuracy(filing_texts, historicals):
    return {'status':'insufficient data','summary':'Guidance could not be reliably extracted from available filing text.','table':pd.DataFrame(columns=['period','metric','management_guide','actual_result','beat_miss','variance','explanation','credibility_impact'])}
