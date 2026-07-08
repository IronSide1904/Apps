import pandas as pd

def run_sotp(segment_data: pd.DataFrame, assumptions: dict) -> dict:
    if segment_data is None or segment_data.empty:
        return {'available':False,'summary':'Manual segment assumptions required.','segment_values':pd.DataFrame(),'enterprise_value':None}
    df=segment_data.copy(); df['multiple']=df.get('multiple', assumptions.get('default_multiple',3)); df['segment_value']=df['revenue']*df['multiple']
    return {'available':True,'summary':'SOTP uses provided segment revenue and multiples.','segment_values':df,'enterprise_value':df['segment_value'].sum()}
