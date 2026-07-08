import pandas as pd
from models.reverse_dcf import run_reverse_dcf

def test_reverse_runs():
    out=run_reverse_dcf({'enterprise_value':1000}, pd.DataFrame([{'Revenue':100}]), {'revenue_cagr':0.05})
    assert 'implied_revenue_cagr' in out
