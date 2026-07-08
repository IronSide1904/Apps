import plotly.express as px
import plotly.graph_objects as go
import pandas as pd

def price_action_chart(df):
    if df is None or df.empty: return None
    return px.line(df, x=df.columns[0], y='Close', title='Price action') if 'Close' in df else None

def dcf_sensitivity_heatmap(df):
    if df is None or df.empty: return None
    z=df.drop(columns=['WACC'], errors='ignore')
    return px.imshow(z, x=z.columns, y=df['WACC'] if 'WACC' in df else None, title='DCF sensitivity')

def fcf_chart(hist, forecast):
    fig=go.Figure()
    if hist is not None and not hist.empty: fig.add_bar(x=hist.get('Period',['Latest']), y=hist.get('FCF',[0]), name='Historical FCF')
    if forecast is not None and not forecast.empty: fig.add_scatter(x=forecast['Year'], y=forecast['FCF'], name='Projected FCF')
    return fig

def bar_chart(df, x, y, title):
    if df is None or df.empty or x not in df or y not in df: return None
    return px.bar(df, x=x, y=y, title=title)
