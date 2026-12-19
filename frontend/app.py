"""InsightForge Streamlit UI. Run from repository root."""
import sys
from pathlib import Path
import json
import requests
import pandas as pd
import plotly.express as px
import streamlit as st

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from config.settings import settings

st.set_page_config(page_title='InsightForge', page_icon='◈', layout='wide')
BASE = f'http://{settings.api_host}:{settings.api_port}'
st.markdown('''<style>
.block-container{max-width:1450px;padding-top:2.5rem;padding-bottom:3rem}
[data-testid="stSidebar"]{border-right:1px solid #253149}
[data-testid="stMetric"]{background:#131d2e;border:1px solid #29364c;border-radius:14px;padding:18px}
[data-testid="stMetricValue"]{font-size:1.8rem;color:#a5b4fc}
.stButton button,.stDownloadButton button{border-radius:9px;min-height:42px}
.hero{padding:32px;border:1px solid #344261;border-radius:20px;background:linear-gradient(115deg,#18233c,#25234d);margin-bottom:24px}
.hero h1{font-size:2.5rem;margin:8px 0;color:#f1f5f9}.hero p{color:#b8c5df;margin:0}.eyebrow{font-size:12px;letter-spacing:2px;color:#a5b4fc;font-weight:700}
</style>''', unsafe_allow_html=True)

def api(method, path, binary=False, **kwargs):
    try:
        r = requests.request(method, BASE+path, timeout=300 if method=='POST' else 30, **kwargs)
        r.raise_for_status()
        return r.content if binary else r.json()
    except requests.RequestException as exc:
        raise RuntimeError(f'Backend request failed: {exc}') from exc

@st.cache_data(ttl=15, show_spinner=False)
def health():
    try: return api('GET','/health')
    except RuntimeError: return None

def reports():
    return api('GET','/reports',params={'limit':100,'offset':0})

def hero(title, subtitle):
    # Only call with static, developer-authored strings.
    st.markdown(f'<div class="hero"><div class="eyebrow">INSIGHTFORGE / INTELLIGENCE WORKSPACE</div><h1>{title}</h1><p>{subtitle}</p></div>',unsafe_allow_html=True)

def metrics(r):
    a,b,c,d=st.columns(4)
    a.metric('Execution time',f"{r.get('execution_time',0):.1f}s")
    b.metric('Evidence retrieved',r.get('evidence_count',0))
    c.metric('Claim support',f"{r.get('support_rate',0):.1f}%")
    d.metric('Revision rounds',r.get('revision_count',0))
    st.caption('Claim support is the internal fact-checker verdict rate, not independently measured accuracy.')

def evidence(r):
    claims=(r.get('fact_check_data') or {}).get('verified_claims',[])
    labels=r.get('citation_labels') or {}
    sources=(r.get('report_data') or {}).get('citations',[])
    source_map={s.get('evidence_id'):s for s in sources}
    if claims:
        counts=pd.Series([c.get('status','unknown') for c in claims]).value_counts().rename_axis('status').reset_index(name='count')
        st.plotly_chart(px.pie(counts,names='status',values='count',hole=.65, color='status',color_discrete_map={'supported':'#34d399','unsupported':'#f87171','uncertain':'#fbbf24','contradicted':'#fb7185'}),use_container_width=True)
        status=st.selectbox('Filter claims',['All']+sorted(counts.status.tolist()),key='claim_'+r['id'])
        for c in claims:
            if status!='All' and c.get('status')!=status: continue
            with st.expander(f"{c.get('status','unknown').upper()} · {c.get('statement','')}"):
                st.write(c.get('explanation',''))
                for eid in c.get('evidence_ids',[]):
                    s=source_map.get(eid)
                    if s and str(s.get('url','')).startswith(('https://','http://')):
                        st.link_button(f"{labels.get(eid,'Source')} · {s.get('title','Source')}",s['url'])
                    else: st.caption(f'Evidence ID: {eid} (not in final report citations)')
    else: st.info('No verified claims stored for this report.')
    st.subheader('Report sources')
    for s in sources:
        st.write(f"[{labels.get(s.get('evidence_id'),'Source')}] {s.get('title','')}")
        if str(s.get('url','')).startswith(('https://','http://')): st.link_button('Open source',s['url'])
    st.caption('Full retrieved evidence excerpts are not persisted by the current backend.')

def dataset(r):
    data=r.get('data_analysis') or {}; m=data.get('metrics') or {}
    if not m: st.info('No dataset analysis available.'); return
    a,b,c,d=st.columns(4)
    a.metric('Rows',m.get('total_rows',0)); b.metric('Columns',m.get('total_columns',0)); c.metric('Missing values',m.get('total_missing_values',0)); d.metric('Duplicates',m.get('duplicate_rows',0))
    st.write(data.get('summary',''))
    for insight in data.get('insights',[]): st.write('• '+insight)
    numeric=m.get('numeric_statistics',{})
    if numeric: st.dataframe(pd.DataFrame(numeric).T,use_container_width=True)
    cats=m.get('categorical_statistics',{})
    if cats:
        col=st.selectbox('Categorical column',list(cats),key='cat_'+r['id']); vals=cats[col].get('top_values',{})
        if isinstance(vals,dict) and vals:
            df=pd.DataFrame({'Category':list(vals),'Records':list(vals.values())}); st.plotly_chart(px.bar(df,x='Records',y='Category',orientation='h'),use_container_width=True)
        elif vals: st.write(vals)

def logs(r):
    st.subheader('Recorded execution trace')
    for i,log in enumerate(r.get('agent_logs') or [],1):
        with st.container(border=True): st.text(f'{i:02d}  {log}')
    for err in r.get('errors') or []: st.warning(err)
    st.caption('Historical logs only. Live progress, per-agent timing and token usage require backend instrumentation.')

def report_view(r):
    doc=r.get('report_data') or {}; st.header(doc.get('title',r.get('title','Research report'))); st.caption(f"{r.get('status','unknown').upper()} · {r.get('execution_mode','local')} · {r.get('created_at','')}")
    metrics(r)
    overview,ev,ds,trace=st.tabs(['Intelligence report','Evidence & verification','Dataset analysis','Execution trace'])
    with overview:
        for key,title in [('executive_summary','Executive summary'),('market_overview','Market overview'),('competitor_analysis','Competitor analysis'),('data_analysis','Data analysis'),('opportunities','Opportunities'),('risks','Risks'),('recommendations','Recommendations'),('limitations','Limitations')]:
            value=doc.get(key)
            if value:
                st.subheader(title)
                if isinstance(value,list):
                    for item in value: st.write('• '+str(item))
                else: st.write(value)
    with ev: evidence(r)
    with ds: dataset(r)
    with trace: logs(r)
    a,b=st.columns(2)
    with a: st.download_button('Download JSON',json.dumps(r,indent=2,default=str),file_name='insightforge-report.json',mime='application/json',use_container_width=True)
    with b:
        if st.button('Prepare PDF',use_container_width=True,key='pdf_'+r['id']):
            try: st.session_state['pdf_'+r['id']]=api('GET',f"/reports/{r['id']}/pdf",binary=True)
            except RuntimeError as e: st.error(str(e))
        pdf=st.session_state.get('pdf_'+r['id'])
        if pdf and pdf.startswith(b'%PDF'): st.download_button('Download PDF',pdf,file_name='insightforge-report.pdf',mime='application/pdf',use_container_width=True)

h=health()
with st.sidebar:
    st.title('◈ InsightForge'); st.caption('AGENTIC INTELLIGENCE PLATFORM')
    page=st.radio('Workspace',['New Research','Research History','Agent Observability','Evidence Explorer','Evaluation Lab','System Status'],label_visibility='collapsed')
    st.divider()
    if h: st.success('Backend connected'); st.caption(f"{h.get('execution_mode','local')} · {h.get('llm_provider','unknown')}")
    else: st.error('Backend unavailable')
    st.caption('AI-generated intelligence · verify before use')

try:
    if page=='New Research':
        hero('Research smarter.','Multi-agent research, evidence verification and actionable business intelligence.')
        a,b,c=st.columns(3); a.metric('Agent roles','06'); b.metric('Verification','Enabled'); c.metric('Export','PDF / JSON')
        with st.container(border=True):
            st.subheader('Start an investigation')
            examples=['Analyze the Indian EV market and emerging competitors.','Compare cloud data platforms for a growing business.','Investigate opportunities and risks in the Indian fintech market.']
            cols=st.columns(3)
            for i,example in enumerate(examples):
                if cols[i].button(['EV market','Cloud platforms','Fintech'][i],use_container_width=True): st.session_state['query']=example
            query=st.text_area('Research question',key='query',height=130,max_chars=5000,placeholder='What business question would you like to investigate?')
            upload=st.file_uploader('Optional CSV dataset (max 5 MB)',type=['csv'])
            if upload:
                try: st.dataframe(pd.read_csv(upload,nrows=5),use_container_width=True); upload.seek(0)
                except Exception: st.warning('Preview unavailable; check CSV format.'); upload.seek(0)
            if st.button('Generate intelligence report',type='primary',use_container_width=True,disabled=not h or len(query.strip())<10):
                if upload and upload.size>5*1024*1024: st.error('CSV exceeds 5 MB.')
                else:
                    with st.spinner('Research workflow running. Waiting for backend response…'):
                        if upload: r=api('POST','/research/upload',data={'query':query},files={'file':(upload.name,upload.getvalue(),'text/csv')})
                        else: r=api('POST','/research',json={'query':query})
                        st.session_state['latest_report']=r
        st.caption('Supervisor → Parallel researchers → Market analyst → Optional data analyst → Fact checker → Report writer. Unresolved claims may trigger bounded revisions.')
        if st.session_state.get('latest_report'): report_view(st.session_state['latest_report'])
    elif page in ('Research History','Agent Observability','Evidence Explorer'):
        hero(page,{'Research History':'Browse and manage saved investigations.','Agent Observability':'Inspect recorded workflow traces and aggregate performance.','Evidence Explorer':'Inspect claim verdicts and linked report sources.'}[page])
        items=reports()
        if not items: st.info('Generate your first research report to populate this workspace.')
        else:
            if page=='Agent Observability':
                df=pd.DataFrame(items); a,b,c=st.columns(3); a.metric('Recent reports',len(df)); b.metric('Mean duration',f"{df.execution_time.mean():.1f}s"); c.metric('Mean support rate',f"{df.support_rate.mean():.1f}%")
                st.plotly_chart(px.bar(df,x='title',y='execution_time',labels={'execution_time':'Seconds','title':'Report'}),use_container_width=True)
            search=st.text_input('Search reports'); items=[r for r in items if search.lower() in (r.get('title','')+' '+r.get('query','')).lower()]
            if items:
                chosen=st.selectbox('Select investigation',items,format_func=lambda r:f"{r.get('title','Untitled')} · {r.get('created_at','')}")
                r=api('GET',f"/reports/{chosen['id']}")
                if page=='Research History':
                    report_view(r)
                    if st.checkbox('Confirm deletion',key='delete_'+r['id']) and st.button('Delete report'):
                        api('DELETE',f"/reports/{r['id']}"); st.session_state.pop('latest_report',None); st.rerun()
                elif page=='Agent Observability': metrics(r); logs(r)
                else: evidence(r)
            else: st.info('No matching reports.')
    elif page=='Evaluation Lab':
        hero('Evaluation Lab','Measure reliability against a single-agent baseline.')
        st.info('Benchmark integration pending. No evaluation scores are available yet.')
        st.table(pd.DataFrame({'Metric':['Citation accuracy','Answer coverage','Latency','Token cost'],'Measurement':['Human-reviewed citation support','Reference answer rubric','Wall-clock seconds','Recorded provider usage']}))
    else:
        hero('System Status','Inspect backend connectivity and configuration.')
        if st.button('Refresh status'): health.clear(); st.rerun()
        if h: st.json(h)
        else: st.error(f'Cannot reach {BASE}')
        st.caption('FastAPI · LangGraph · SQLite · Streamlit · Plotly')
except RuntimeError as exc: st.error(str(exc))
