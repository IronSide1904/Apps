import pandas as pd
from models.dcf_model import run_dcf

def test_dcf_runs_and_updates():
    h=pd.DataFrame([{'Revenue':100,'Diluted Shares':10,'Net Debt':0}])
    low=run_dcf(h, {'price':5}, {'revenue_cagr':0.02})['fair_value_per_share']
    high=run_dcf(h, {'price':5}, {'revenue_cagr':0.10})['fair_value_per_share']
    assert high > low
