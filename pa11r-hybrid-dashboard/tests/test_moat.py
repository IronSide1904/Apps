import pandas as pd
from analysis.moat import analyze_moat

def test_moat_unavailable_and_warning():
    out=analyze_moat({'ticker':'X'}, pd.DataFrame([{'Revenue':100}]), {})
    assert out['classification'] in ['Weak moat','No moat','Emerging moat']
    assert any('terminal value' in x for x in out['red_flags'])
