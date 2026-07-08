def fmt_money(x):
    if x is None: return 'Data unavailable'
    try:
        x=float(x)
        for s,m in [('T',1e12),('B',1e9),('M',1e6),('K',1e3)]:
            if abs(x)>=m: return f'${x/m:,.2f}{s}'
        return f'${x:,.2f}'
    except Exception: return str(x)
def safe_write(st, label, value): st.metric(label, value if value not in (None,'') else 'Data unavailable')
