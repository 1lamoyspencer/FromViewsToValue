import re
from datetime import date, timedelta
import pandas as pd
import plotly.express as px
import streamlit as st
from PIL import Image, ImageOps
import pytesseract

st.set_page_config(page_title='From Views to Value', page_icon='📈', layout='wide')
st.markdown('''<style>.block-container{max-width:1100px;padding-top:2rem} [data-testid="stMetric"]{background:white;border:1px solid #e2e8f0;border-radius:18px;padding:20px;box-shadow:0 4px 18px #0f172a08} .hero{background:linear-gradient(110deg,#1d4ed8,#2563eb,#0f766e);padding:28px;border-radius:20px;color:white;margin-bottom:18px}.hero h1{color:white;margin:0;padding:0}.hero p{color:#e0f2fe;margin:8px 0 0} .stButton button{border-radius:12px;min-height:44px} h2,h3{letter-spacing:-.025em}</style>''',unsafe_allow_html=True)
FIELDS=['Exposure','Likes','Comments','Shares','Saves','Interactions','New followers','Sales']
LABELS={'Exposure':r'views|impressions|video views|post views','Likes':r'likes','Comments':r'comments','Shares':r'shares','Saves':r'saves','Interactions':r'(?:total |content )?interactions|engagements','New followers':r'new followers|followers gained|follows','Sales':r'sales|purchases'}
def number(v):
    v=v.strip().replace(',','').replace(' ','').upper()
    if not v:return None
    if not re.fullmatch(r'\d+(?:\.\d+)?[KM]?',v):raise ValueError('Use positive counts or zero, e.g. 1200 or 1.2K.')
    n=float(v.rstrip('KM'))*({'K':1000,'M':1000000}.get(v[-1],1))
    if not n.is_integer():raise ValueError('Counts must be whole numbers.')
    return int(n)
def extract(raw):
    out={}
    for field,label in LABELS.items():
        matches=re.findall(r'(?im)^\s*(?:'+label+r')\s*:?\s*(\d[\d,.]*\s*[KM]?)\s*$',raw)
        if len(set(matches))==1:
            try:out[field]=number(matches[0])
            except ValueError:pass
    return out

def rate(r):
    return 100*r['Interactions']/r['Exposure'] if pd.notna(r['Interactions']) and pd.notna(r['Exposure']) and r['Exposure']>0 else None

def tips(r=None,prev=None):
    if r is not None:
        a=rate(r); b=rate(prev) if prev is not None else None
        if a is not None and b is not None and r['Exposure']>prev['Exposure'] and a<b:return 'Your visibility rose, but interactions per 100 exposures fell. Try a clearer opening and a question that invites responses.'
        if pd.notna(r['Saves']) and r['Saves']>0:return 'People are saving your content. Test another useful guide or checklist and compare the results.'
        if a is not None:return f'You recorded {a:.2f} interactions per 100 {r["basis"].lower()}. Test a clear call to action and compare your next update.'
    return 'Try a useful tip, a relatable story or a clear invitation to follow. Compare your next update to see what changes.'

s=st.session_state
if 'records' not in s:s.records=[]
if 'page' not in s:s.page='Dashboard'
def navigate(p):s.page=p
st.markdown('<div class="hero"><h1>From Views to Value</h1><p>Understand your content. Make better decisions.</p></div>',unsafe_allow_html=True)
st.radio('Navigation',['Dashboard','Update Stats','Content Tips'],horizontal=True,key='page',label_visibility='collapsed')
if s.page=='Update Stats':
    st.header('Update your performance')
    mode=st.radio('How would you like to add your stats?',['Upload screenshot','Enter statistics'],horizontal=True)
    if mode=='Upload screenshot':
        upload=st.file_uploader('Choose an analytics screenshot',type=['png','jpg','jpeg','webp'])
        if upload and st.button('Read screenshot',type='primary'):
            try:
                im=Image.open(upload); im.thumbnail((2400,2400)); raw=pytesseract.image_to_string(ImageOps.autocontrast(ImageOps.grayscale(im)),config='--psm 6',timeout=15)
                found=extract(raw)
                for f in FIELDS:s['value_'+f]=str(found[f]) if f in found else ''
                if found:st.success('Numbers found. Check them below before saving.')
                else:st.warning('No reliable numbers found. Enter them below instead.')
                with st.expander('Recognized text'):st.text(raw)
            except Exception:st.warning('Screenshot could not be read. You can enter your numbers below.')
    st.caption('Enter only what you know. Blank means unknown, not zero.')
    with st.form('update'):
        c,d=st.columns(2)
        with c: end=st.date_input('Period ending',date.today(),max_value=date.today()); basis=st.radio('Exposure type',['Views','Impressions'],horizontal=True)
        with d: days=st.selectbox('Reporting period',[7,30],format_func=lambda n:f'{n} days')
        c,d=st.columns(2)
        with c: exposure=st.text_input('Views or impressions',key='value_Exposure',placeholder='Optional'); interactions=st.text_input('Total interactions',key='value_Interactions',placeholder='Optional')
        with d: follows=st.text_input('New followers',key='value_New followers',placeholder='Optional'); shares=st.text_input('Shares',key='value_Shares',placeholder='Optional')
        with st.expander('More statistics (optional)'):
            extra={f:st.text_input(f,key='value_'+f,placeholder='Optional') for f in ['Likes','Comments','Saves','Sales']}
        if st.form_submit_button('Save and analyze',type='primary'):
            try:
                vals={f:number(v) for f,v in {'Exposure':exposure,'Interactions':interactions,'New followers':follows,'Shares':shares,**extra}.items()}
                if all(v is None for v in vals.values()):raise ValueError('Enter at least one statistic.')
                if vals['Interactions'] is None and all(vals[f] is not None for f in ['Likes','Comments','Shares','Saves']):vals['Interactions']=sum(vals[f] for f in ['Likes','Comments','Shares','Saves'])
                rec=dict(end=end.isoformat(),days=days,basis=basis,**vals)
                s.records=[r for r in s.records if (r['end'],r['days'],r['basis'])!=(rec['end'],days,basis)]+[rec]
                st.success('Saved!')
            except ValueError as e:st.error(str(e))
    st.button('View dashboard',on_click=navigate,args=('Dashboard',))
    if s.records:
        with st.expander('Manage saved updates'):
            for i,r in enumerate(s.records):
                if st.button(f"Delete {r['end']} · {r['days']} days · {r['basis']}",key=f'del{i}'):
                    s.records.pop(i);st.rerun()
elif s.page=='Dashboard':
    st.header('Your performance')
    if not s.records:
        st.info('Add your first update to see your results. No sample data is loaded.')
        st.button('Add my stats',type='primary',on_click=navigate,args=('Update Stats',))
    else:
        df=pd.DataFrame(s.records).sort_values('end'); c,d=st.columns(2)
        with c: group=st.selectbox('Compare matching periods',sorted(set(zip(df.days,df.basis))),format_func=lambda x:f'{x[0]} days · {x[1]}')
        df=df[(df.days==group[0])&(df.basis==group[1])].copy()
        with d: ending=st.selectbox('Latest update to show',list(df.end)[::-1])
        df=df[df.end<=ending];r=df.iloc[-1];prev=df.iloc[-2] if len(df)>1 and (date.fromisoformat(r.end)-date.fromisoformat(df.iloc[-2].end)).days==r.days else None
        def fmt(v):return '—' if pd.isna(v) else f'{int(v):,}'
        a=rate(r); cols=st.columns(4)
        for col,label,v in zip(cols,[r.basis,'Engagement rate','New followers','Shares'],[fmt(r.Exposure),'—' if a is None else f'{a:.2f}%',fmt(r['New followers']),fmt(r.Shares)]):col.metric(label,v)
        st.caption('Engagement rate = interactions ÷ views or impressions. — means unavailable.')
        with st.container(border=True):
            st.subheader('What does this mean?');st.write(tips(r,prev))
        with st.container(border=True):
            st.subheader('Performance over time'); metric=st.selectbox('Show metric',FIELDS,format_func=lambda x:r.basis if x=='Exposure' else x)
            chart=df.dropna(subset=[metric]);
            if len(chart):
                fig=px.line(chart,x='end',y=metric,markers=True,labels={'end':'Period ending',metric:r.basis if metric=='Exposure' else metric});fig.update_traces(line_color='#2563EB');fig.update_layout(margin=dict(t=10,b=10,l=10,r=10));st.plotly_chart(fig,use_container_width=True)
                if len(chart)>1:st.caption(f'Typical recorded period (median): {chart[metric].median():,.1f}.')
            else:st.caption('No values entered for this metric.')
        with st.container(border=True):
            st.subheader('How people interact')
            parts={f:r[f] for f in ['Likes','Comments','Shares','Saves'] if pd.notna(r[f])}
            if parts and sum(parts.values())>0:
                fig=px.pie(names=list(parts),values=list(parts.values()),hole=.65,color_discrete_sequence=['#2563EB','#14B8A6','#F59E0B','#94A3B8']);fig.update_layout(margin=dict(t=10,b=10,l=10,r=10));st.plotly_chart(fig,use_container_width=True);st.caption('Share of entered interaction types only; missing types are excluded.')
            else:st.caption('Add likes, comments, shares or saves to see a breakdown.')
        st.download_button('Download performance summary',df.to_csv(index=False),'performance.csv','text/csv')
else:
    st.header('Content tips');st.caption('Simple experiments to try next.')
    goal=st.selectbox('What would you like to improve?',['More views','More engagement','More followers','More sales'])
    advice={'More views':'Test two different opening hooks on similar topics.','More engagement':'Ask a specific question or share a useful checklist.','More followers':'Create a recurring series and give viewers a reason to follow.','More sales':'Show a product benefit and include a clear purchase instruction.'}
    st.info(advice[goal]);st.write('Compare matching reporting periods after trying your idea. These suggestions are not predictions.')
with st.expander('About this dashboard'):
    st.write('Created by Lamoy Spencer. Inspired by Assignment 2: visibility and engagement efficiency are distinct; median performance can be more representative than averages. Account totals cannot identify individual viral posts or establish causation. Sales are optional and extend the original research. No original dataset or AI service is used. Updates are stored only in this session.')
