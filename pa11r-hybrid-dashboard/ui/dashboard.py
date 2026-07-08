from __future__ import annotations
from datetime import datetime
import pandas as pd
import streamlit as st
from data_sources.loader import load_company_dataset
from models.financial_model import build_historical_financial_table
from models.dcf_model import run_dcf, build_dcf_sensitivity_table
from models.reverse_dcf import run_reverse_dcf
from models.sotp_model import run_sotp
from models.scoring import build_scorecard
from analysis.clauses import extract_relevant_clauses
from analysis.capex_ocf_nopat import analyze_capex_ocf_nopat_quality
from analysis.operating_leverage import analyze_operating_leverage
from analysis.ma_strategy import analyze_ma_strategy
from analysis.management import analyze_management_and_board
from analysis.guidance import analyze_guidance_accuracy
from analysis.compensation import analyze_compensation_alignment
from analysis.moat import analyze_moat
from analysis.peers import select_peer_candidates, build_peer_comparison
from analysis.risks import analyze_risks_and_thesis_breakers
from ui.charts import price_action_chart, dcf_sensitivity_heatmap, fcf_chart, bar_chart
from ui.components import fmt_money

def render_dashboard():
    st.set_page_config(page_title='PA-11R Hybrid', layout='wide')
    st.title('PA-11R Hybrid: Retail Valuation Cockpit')
    with st.sidebar:
        ticker=st.text_input('Ticker', 'AAPL').upper().strip(); benchmark=st.text_input('Benchmark', 'SPY'); peer_override=st.text_input('Peer overrides (comma-separated)', '')
        refresh=st.button('Refresh data'); debug=st.toggle('Debug mode', value=False)
    with st.spinner('Loading layered SEC → Finviz → yfinance dataset...'):
        dataset=load_company_dataset(ticker)
    hist=build_historical_financial_table(dataset); clauses=extract_relevant_clauses(dataset.get('filing_texts',{}))
    base={'revenue_cagr':0.06,'ocf_margin':0.18,'maintenance_capex_pct_revenue':0.03,'growth_capex_pct_revenue':0.02,'diluted_shares':float(hist['Diluted Shares'].iloc[-1] or 1),'net_debt':float(hist['Net Debt'].iloc[-1] or 0)}
    reverse=run_reverse_dcf(dataset['market_data'], hist, base)
    tabs=st.tabs(['Snapshot','Thesis & Scorecard','Interactive DCF Lab','Reverse DCF','Clause / Note Map','CAPEX / NOPAT / OCF Quality','Operating Leverage','M&A Strategy','Management & Board','Guidance Tracker','Compensation & SBC','Moat Analyzer','Peers & Valuation','Risks & Thesis Breakers','Final Decision'])
    with tabs[0]:
        c=st.columns(4); vals=[('Ticker',ticker),('Company',dataset.get('company')),('Sector',dataset.get('sector')),('Industry',dataset.get('industry')),('Price',fmt_money(dataset['market_data'].get('price'))),('Market Cap',fmt_money(dataset['market_data'].get('market_cap'))),('Enterprise Value',fmt_money(dataset['market_data'].get('enterprise_value'))),('Shares Float',dataset['market_data'].get('shares_float')),('Short Float',dataset['market_data'].get('short_float'))]
        for i,(k,v) in enumerate(vals): c[i%4].metric(k, v if v is not None else 'Data unavailable')
        st.dataframe(hist, use_container_width=True)
        fig=price_action_chart(dataset.get('price_history')); st.plotly_chart(fig, use_container_width=True) if fig else st.info('Not enough data available.')
        st.caption('Data source status: '+', '.join(dataset.get('sources') or ['Fallback/manual unavailable object']))
    with tabs[2]:
        st.subheader('Interactive DCF Lab')
        a={}
        cols=st.columns(3); a['revenue_cagr']=cols[0].slider('Revenue CAGR',-0.10,0.40,base['revenue_cagr'],0.01); a['ocf_margin']=cols[1].slider('OCF margin',0.00,0.50,base['ocf_margin'],0.01); a['wacc']=cols[2].slider('WACC',0.05,0.20,0.095,0.005)
        a['terminal_growth']=cols[0].slider('Terminal growth',0.00,0.06,0.025,0.005); a['terminal_multiple']=cols[1].slider('Terminal multiple',5.0,30.0,15.0,0.5); a['margin_of_safety']=cols[2].slider('Margin of safety',0.0,0.6,0.3,0.05)
        a.update({k:base[k] for k in ['maintenance_capex_pct_revenue','growth_capex_pct_revenue','diluted_shares','net_debt']})
        dcf=run_dcf(hist,dataset['market_data'],a); st.metric('Fair value / share', fmt_money(dcf['fair_value_per_share'])); st.metric('Buy zone', fmt_money(dcf['buy_price_after_margin_of_safety'])); st.write(dcf['warnings'])
        st.dataframe(pd.DataFrame([{'Assumption':'Revenue CAGR','Base':base['revenue_cagr'],'User':a['revenue_cagr'],'Market-implied':reverse['implied_revenue_cagr'],'Difference':a['revenue_cagr']-reverse['implied_revenue_cagr']}]), use_container_width=True)
        st.dataframe(pd.DataFrame([{'timestamp':datetime.utcnow().isoformat(),'assumption':'revenue_cagr','old_value':base['revenue_cagr'],'new_value':a['revenue_cagr'],'reason':'slider update','linked_clause':'optional Clause Map selection','confidence':'user-set','scenario':'base','fair_value_impact':dcf['fair_value_per_share']}]))
        fig=dcf_sensitivity_heatmap(build_dcf_sensitivity_table(a,[.08,.095,.11,.125],[.01,.02,.03,.04])); st.plotly_chart(fig, use_container_width=True)
        st.plotly_chart(fcf_chart(hist, dcf['forecast_table']), use_container_width=True)
    dcf=locals().get('dcf') or run_dcf(hist,dataset['market_data'],base)
    quality=analyze_capex_ocf_nopat_quality(hist,clauses); op=analyze_operating_leverage(hist,None); ma=analyze_ma_strategy(dataset.get('filing_texts',{}),hist); mgmt=analyze_management_and_board(dataset.get('filing_texts',{}),dataset.get('submissions',{})); guide=analyze_guidance_accuracy(dataset.get('filing_texts',{}),hist); comp=analyze_compensation_alignment(dataset.get('filing_texts',{}),hist); moat=analyze_moat(dataset,hist,dataset.get('filing_texts',{}),None,clauses); risks=analyze_risks_and_thesis_breakers(dataset.get('filing_texts',{}),clauses,hist); score=build_scorecard(dcf,reverse,moat,mgmt,ma,comp,quality,op,dataset['market_data'])
    with tabs[1]: st.metric('PA-11R Score', score['total_score']); st.metric('Recommendation', score['recommendation']); st.dataframe(score['scorecard'], use_container_width=True)
    with tabs[3]: st.json(reverse)
    with tabs[4]: st.dataframe(clauses, use_container_width=True) if not clauses.empty else st.info('Not enough data available.')
    with tabs[5]: st.json({k:v for k,v in quality.items() if k!='table'})
    with tabs[6]: st.json(op)
    with tabs[7]: st.write(ma['summary']); st.dataframe(ma['timeline'])
    with tabs[8]: st.json(mgmt)
    with tabs[9]: st.write(guide['summary']); st.dataframe(guide['table'])
    with tabs[10]: st.write(comp['summary']); st.dataframe(comp['sbc_table'])
    with tabs[11]: st.metric('Moat score', moat['moat_score']); st.metric('Classification', moat['classification']); st.write(moat['terminal_value_implication']); st.dataframe(moat['moat_sources']); fig=bar_chart(moat['moat_sources'],'moat_source','score_1_to_10','Moat source scores'); st.plotly_chart(fig, use_container_width=True) if fig else None; st.json(moat['new_entrant_test'])
    with tabs[12]:
        peers=[p.strip().upper() for p in peer_override.split(',') if p.strip()] or select_peer_candidates(ticker,dataset.get('sector'),dataset.get('industry'))
        st.dataframe(build_peer_comparison(ticker, peers), use_container_width=True)
    with tabs[13]: st.json(risks)
    with tabs[14]: st.metric('Final Decision', score['recommendation']); st.write(score['position_size_guidance']); st.write('Moat support:', moat['terminal_value_implication']); [st.warning(w) for w in (moat.get('red_flags',[])+dcf.get('warnings',[])) if 'terminal value' in w]
    if debug:
        st.divider(); st.subheader('Debug'); st.json({'warnings':dataset.get('warnings'),'cik':dataset.get('cik'),'filings':dataset.get('filings'),'finviz_status':dataset.get('finviz_status')})
