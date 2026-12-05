import json, re, math
from datetime import date, timedelta
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
from PIL import Image, ImageOps
import pytesseract

st.set_page_config(page_title='From Views to Value',layout='wide',page_icon='📈')
F=['Exposure','Interactions','New followers','Profile visits','Likes','Comments','Shares','Saves','Sales']
PARTS=['Likes','Comments','Shares','Saves']
BLUE='#2563eb'; TEAL='#0d9488'; COLORS=[BLUE,TEAL,'#f59e0b','#94a3b8']

def count(v):
    v=str(v).strip().replace(',','').upper()
    if not v:return None
    if not re.fullmatch(r'\d+(?:\.\d+)?[KM]?',v):raise ValueError('Use counts such as 1200 or 1.2K.')
    n=float(v.rstrip('KM'))*{'K':1000,'M':1000000}.get(v[-1],1)
    if not math.isfinite(n) or not n.is_integer() or n>10**12:raise ValueError('Enter a valid whole count.')
    return int(n)

def validate(r):
    end=date.fromisoformat(r['end']); days=int(r['days'])
    if days not in (7,30) or r['basis'] not in ('Views','Impressions') or r['kind'] not in ('Account','Post'):raise ValueError('Invalid record type.')
    out={k:str(r[k]) for k in ['platform','basis','kind','title','format']};out.update(end=end.isoformat(),days=days)
    out.update({f:count('' if r.get(f) is None else r[f]) for f in F})
    if all(out[f] is None for f in F):raise ValueError('Enter at least one statistic.')
    if out['Interactions'] is None and all(out[f] is not None for f in PARTS):out['Interactions']=sum(out[f] for f in PARTS)
    return out

def ratio(a,b):return 100*a/b if pd.notna(a) and pd.notna(b) and b>0 else None

def frame(records):
    d=pd.DataFrame(records,columns=['end','days','platform','basis','kind','title','format']+F).sort_values('end')
    for f in F:d[f]=pd.to_numeric(d[f],errors='coerce')
    d['Engagement rate']=[ratio(a,b) for a,b in zip(d.Interactions,d.Exposure)]
    return d

def demo():
    rows=[]
    for i,(v,e,f,p) in enumerate([(18000,1260,180,650),(24000,1560,220,800),(36000,1800,240,1200),(48000,2160,250,1600)]):
        rows.append(validate(dict(end=(date.today()-timedelta(days=30*(3-i))).isoformat(),days=30,platform='Instagram',basis='Views',kind='Account',title='',format='',Exposure=v,Interactions=e,**{'New followers':f,'Profile visits':p,'Likes':e-300,'Comments':100,'Shares':120,'Saves':80})))
    for i,(v,e,fmt) in enumerate([(3000,240,'Reel'),(9000,360,'Reel'),(2500,250,'Carousel'),(4000,360,'Carousel'),(1500,90,'Photo')]):
        rows.append(validate(dict(end=(date.today()-timedelta(days=i)).isoformat(),days=30,platform='Instagram',basis='Views',kind='Post',title=f'Example post {i+1}',format=fmt,Exposure=v,Interactions=e,Saves=20+i*10,Shares=10+i*5)))
    return rows

def extract(raw):
    labels={'Exposure':'views|impressions|video views','Interactions':'interactions|total interactions|content interactions','New followers':'new followers|followers gained|follows','Profile visits':'profile visits',**{f:f.lower() for f in PARTS+['Sales']}}
    result={}
    for f,label in labels.items():
        matches=re.findall(r'(?im)^\s*(?:'+label+r')\s*:?\s*(?:\n\s*)?(\d[\d,.]*[KM]?)\s*$',raw)
        if len(set(matches))==1:
            try:result[f]=count(matches[0])
            except ValueError:pass
    return result

def fmt(x):return '—' if pd.isna(x) else f'{x:,.0f}'
def chart(fig):
    fig.update_layout(template='plotly_white',height=320,margin=dict(l=15,r=15,t=20,b=15),font=dict(color='#334155'),paper_bgcolor='white',plot_bgcolor='white',legend=dict(orientation='h'))
    st.plotly_chart(fig,use_container_width=True)

def actions(r,p=None):
    out=[]; a=r['Engagement rate']
    if p is not None and pd.notna(a) and pd.notna(p['Engagement rate']) and r.Exposure>p.Exposure and a<p['Engagement rate']:
        out.append(('Turn reach into response',f'Exposure rose from {fmt(p.Exposure)} to {fmt(r.Exposure)}, but engagement fell from {p["Engagement rate"]:.2f}% to {a:.2f}%.','Test a question or stronger opening in the next three posts.','Engagement rate'))
    if pd.notna(r['Profile visits']) and r['Profile visits']>0 and pd.notna(r['New followers']):
        out.append(('Improve profile appeal',f'{fmt(r["New followers"])} follows and {fmt(r["Profile visits"])} profile visits: {ratio(r["New followers"],r["Profile visits"]):.1f} follows per 100 visits (not a tracked conversion).','Test a clearer bio and pinned introduction.','Follows per 100 visits'))
    if pd.notna(r.Saves) and r.Saves>0:out.append(('Build useful content',f'{fmt(r.Saves)} saves recorded.','Test a checklist or tutorial and compare saves per exposure.','Save rate'))
    if pd.notna(a):out.append(('Measure response efficiency',f'{a:.2f} interactions per 100 {r.basis.lower()}.','Compare the next period after testing one call to action.','Engagement rate'))
    return out

st.markdown('''<style>.stApp{background:#f1f5f9;color:#172554}.block-container{max-width:1280px;padding-top:2rem} .hero{background:linear-gradient(115deg,#111e42,#244a9b 75%,#0d9488);padding:32px;border-radius:24px;color:white;margin-bottom:20px}.hero h1{color:white;font-size:36px;margin:0}.hero p{color:#dbeafe;margin:8px 0} [data-testid="stMetric"]{background:white;border:1px solid #e2e8f0;border-radius:18px;padding:18px;box-shadow:0 6px 20px #0f172a09} [data-testid="stVerticalBlockBorderWrapper"]{background:white;border-radius:18px} .stButton button{border-radius:12px;min-height:44px} h2,h3{letter-spacing:-.035em}</style><div class="hero"><p>CREATOR INTELLIGENCE / PERFORMANCE STUDIO</p><h1>From Views to Value</h1><p>Turn attention into impact.</p></div>''',unsafe_allow_html=True)
s=st.session_state
if 'records' not in s:s.records=[]
if 'page' not in s:s.page='Overview'
if 'demo_mode' not in s:s.demo_mode=False
if 'next_page' in s:s.page=s.pop('next_page')
if 'next_demo' in s:s.demo_mode=s.pop('next_demo')
st.toggle('Explore fictional demo data',key='demo_mode')
if s.demo_mode:st.info('Demo mode · fictional examples, separate from your own records.')
page=st.radio('Navigation',['Overview','Analytics','Forecast & Goals','Action Plan','My Data'],horizontal=True,key='page',label_visibility='collapsed')
records=demo() if s.demo_mode else s.records
if page=='My Data':
    st.header('Your data')
    if s.demo_mode:st.info('Switch off demo mode to enter or edit your own data.');st.stop()
    mode=st.radio('Choose entry method',['Enter statistics','Upload screenshot'],horizontal=True)
    if mode=='Upload screenshot':
        u=st.file_uploader('Analytics screenshot',type=['png','jpg','jpeg','webp'])
        if u and st.button('Read screenshot'):
            try:
                im=Image.open(u);im.thumbnail((2400,2400));raw=pytesseract.image_to_string(ImageOps.autocontrast(ImageOps.grayscale(im)),timeout=15)
                found=extract(raw)
                for f in F:s['input_'+f]=str(found.get(f,''))
                st.info('Confirm detected values. Blank means unknown. Select the correct platform and exposure type.')
                with st.expander('Recognized text'):st.text(raw)
            except Exception:st.warning('Screenshot could not be read. Enter the numbers manually.')
    kind=st.radio('What are these numbers for?',['Account','Post'],horizontal=True)
    with st.form('entry'):
        c=st.columns(3);platform=c[0].selectbox('Platform',['Instagram','TikTok','YouTube','Facebook','Other']);end=c[1].date_input('Period ending / post date',date.today());days=c[2].selectbox('Reporting days',[30,7]);basis=st.radio('Exposure type',['Views','Impressions'],horizontal=True)
        title=st.text_input('Post name') if kind=='Post' else '';form=st.selectbox('Format',['Reel','Video','Carousel','Photo','Story','Other']) if kind=='Post' else ''
        st.caption('Enter only what you know. All statistics are optional.');cols=st.columns(3);v={}
        for i,f in enumerate(F):v[f]=cols[i%3].text_input(basis if f=='Exposure' else f,key='input_'+f,placeholder='Optional')
        if st.form_submit_button('Save & analyze',type='primary'):
            try:
                r=validate(dict(end=end.isoformat(),days=days,platform=platform,basis=basis,kind=kind,title=title,format=form,**v));s.records.append(r);s.next_page='Overview';st.rerun()
            except ValueError as e:st.error(str(e))
    if s.records:
        st.subheader('Manage saved records');st.dataframe(frame(s.records),hide_index=True,use_container_width=True)
        idx=st.selectbox('Select record to edit or delete',range(len(s.records)),format_func=lambda i:f'{i+1} · {s.records[i]["platform"]} · {s.records[i]["end"]} · {s.records[i]["kind"]}')
        with st.expander('Edit selected record'):
            with st.form('edit'):
                old=s.records[idx];ed={f:st.text_input(f,value=str(old[f]) if old[f] is not None else '',key='edit_'+str(idx)+f) for f in F}
                if st.form_submit_button('Save changes'):
                    try:s.records[idx]=validate(dict(old,**ed));st.rerun()
                    except ValueError as e:st.error(str(e))
        if st.button('Delete selected record'):s.records.pop(idx);st.rerun()
        st.download_button('Download backup',json.dumps(s.records),'creator-backup.json')
    u=st.file_uploader('Restore JSON backup',type=['json'])
    if u and st.button('Replace current records with backup'):
        try:
            raw=json.load(u)
            if not isinstance(raw,list):raise ValueError('Expected a list of records.')
            s.records=[validate(r) for r in raw];st.success('Backup restored.');st.rerun()
        except Exception as e:st.error(f'Invalid backup: {e}')
    st.caption('Records are session-based. Download a backup before closing the app.');st.stop()
if not records:
    st.header('Your next move starts here');st.write('Add your own numbers or explore the fictional demo to see charts, forecasts and recommendations.');a,b=st.columns(2)
    if a.button('Add my stats',type='primary'):s.next_page='My Data';st.rerun()
    if b.button('Explore demo'):s.next_demo=True;st.rerun()
    st.stop()
d=frame(records);a,b,c=st.columns(3);platform=a.selectbox('Platform',sorted(d.platform.unique()));d=d[d.platform==platform];basis=b.selectbox('Exposure type',sorted(d.basis.unique()));d=d[d.basis==basis];days=c.selectbox('Reporting days',sorted(d.days.unique()));d=d[d.days==days];kind=st.radio('Analyze',['Account','Post'],horizontal=True,index=0 if 'Account' in set(d.kind) else 1);d=d[d.kind==kind]
if d.empty:st.info('No matching records. Change the filters.');st.stop()
span=st.date_input('Date range',(date.fromisoformat(d.end.min()),date.fromisoformat(d.end.max())),key='range_'+platform+basis+str(days)+kind)
if len(span)==2:d=d[(d.end>=span[0].isoformat())&(d.end<=span[1].isoformat())]
if d.empty:st.info('No records in this range.');st.stop()
r=d.iloc[-1];p=d.iloc[-2] if len(d)>1 else None
metrics=[f for f in F if d[f].notna().any()]
if page=='Overview':
    st.header('Performance snapshot');st.caption(f'Latest {kind.lower()} record · {r.end}')
    for col,f in zip(st.columns(4),['Exposure','Engagement rate','New followers','Profile visits']):
        val=r[f];delta=None
        if p is not None and pd.notna(val) and pd.notna(p[f]):delta=f'{val-p[f]:+.2f} pts' if f=='Engagement rate' else f'{val-p[f]:+,.0f}'
        col.metric(basis if f=='Exposure' else f, f'{val:.2f}%' if f=='Engagement rate' and pd.notna(val) else fmt(val),delta)
    a,b=st.columns(2)
    with a:
        with st.container(border=True):
            st.subheader('Performance history');m=st.selectbox('Metric',metrics+(['Engagement rate'] if d['Engagement rate'].notna().any() else []));z=d.dropna(subset=[m]);chart(px.line(z,x='end',y=m,markers=True,color_discrete_sequence=[BLUE]) if len(z)>1 else px.bar(z,x='end',y=m,color_discrete_sequence=[BLUE]))
    with b:
        with st.container(border=True):
            st.subheader('Latest performance');z={f:r[f] for f in F if pd.notna(r[f])};chart(px.bar(x=list(z.values()),y=list(z),orientation='h',labels={'x':'Count','y':''},color_discrete_sequence=[TEAL]))
    a,b=st.columns(2)
    with a:
        with st.container(border=True):
            st.subheader('Audience response');z={f:r[f] for f in PARTS if pd.notna(r[f])}
            if sum(z.values())>0:chart(px.pie(names=list(z),values=list(z.values()),hole=.65,color_discrete_sequence=COLORS));st.caption('Recorded interaction types only.')
            else:st.info('Add likes, comments, shares or saves to see the mix.')
    with b:
        with st.container(border=True):
            st.subheader('Actions per 1,000 '+basis.lower());z={f:10*ratio(r[f],r.Exposure) for f in F[1:] if ratio(r[f],r.Exposure) is not None}
            if z:chart(px.bar(x=list(z),y=list(z.values()),color_discrete_sequence=[BLUE],labels={'x':'','y':'Actions per 1,000'}))
            else:st.info('Add exposure and one response count.')
    st.subheader('Your biggest opportunity');tips=actions(r,p if kind=='Account' else None)
    if tips:st.write(tips[0][1]);st.write(tips[0][2])
    else:st.info('Add response counts for more specific recommendations.')
elif page=='Analytics':
    st.header('Discover what works');st.caption('Compare like-for-like records. Account totals and posts are never combined.')
    z=d.dropna(subset=['Exposure','Engagement rate'])
    if len(z):
        fig=px.scatter(z,x='Exposure',y='Engagement rate',hover_data=['end','title'],color_discrete_sequence=[BLUE]);fig.add_vline(x=z.Exposure.median(),line_dash='dot');fig.add_hline(y=z['Engagement rate'].median(),line_dash='dot');chart(fig);st.caption('Dotted lines show personal medians, not industry benchmarks.')
        st.metric('Typical exposure (median)',fmt(z.Exposure.median()));st.write(f'Mean exposure: {fmt(z.Exposure.mean())}. Maximum: {fmt(z.Exposure.max())}.')
        if len(z)>=4:
            z=z.sort_values('Exposure').copy();z['Exposure group']=pd.qcut(z.Exposure.rank(method='first'),4,labels=['Low','Medium-low','Medium-high','High']);g=z.groupby('Exposure group',observed=True)['Engagement rate'].median().reset_index();chart(px.bar(g,x='Exposure group',y='Engagement rate',color_discrete_sequence=[TEAL]));st.caption('Relative groups; ties may be split. Association is not causation.')
    else:st.info('Add exposure and interactions to analyze efficiency.')
    if kind=='Post':
        m=st.selectbox('Compare formats by',metrics);g=d.groupby('format')[m].agg(['mean','count']).dropna().reset_index();chart(px.bar(g,x='mean',y='format',orientation='h',hover_data=['count'],labels={'mean':'Average '+m},color_discrete_sequence=[BLUE]));st.dataframe(d[['title','format']+metrics],hide_index=True)
    else:st.info('Select Post records to compare formats and individual content.')
elif page=='Forecast & Goals':
    st.header('Plan your next move')
    if kind!='Account':st.info('Select Account records for time-based forecasts.');st.stop()
    m=st.selectbox('Project metric',metrics);z=d.dropna(subset=[m]).drop_duplicates('end',keep='last');base=float(z[m].iloc[-1])*30/days
    growth=st.slider('Assumed monthly growth (%)',-30,50,0);future=[base*(1+growth/100)**i for i in range(4)]
    for c,i in zip(st.columns(3),range(1,4)):c.metric(f'{i*30} days · monthly pace',fmt(future[i]))
    fig=go.Figure();fig.add_scatter(x=[0,30,60,90],y=future,name='What-if scenario',line=dict(color=BLUE,dash='dash'),mode='lines+markers')
    if len(z)>=3:
        x=(pd.to_datetime(z.end)-pd.to_datetime(z.end.iloc[-1])).dt.days.to_numpy();y=z[m].to_numpy()*30/days;slope,intercept=np.polyfit(x,y,1);fig.add_scatter(x=list(x),y=list(y),name='Actual monthly pace',mode='lines+markers',line=dict(color=BLUE));fig.add_scatter(x=[0,30,60,90],y=[max(0,intercept+slope*i) for i in [0,30,60,90]],name='Linear trend estimate',line=dict(color=TEAL,dash='dot'))
    chart(fig);st.caption('Monthly pace normalized from reporting days. Scenarios and linear extrapolations are not guarantees. Overlapping periods are not independent.')
    st.subheader('What-if simulator');v=st.number_input('Monthly exposure',min_value=0,value=int(r.Exposure*30/days) if pd.notna(r.Exposure) else 0);er=st.number_input('Interactions per 100 exposures',min_value=0.0,value=float(r['Engagement rate']) if pd.notna(r['Engagement rate']) else 0.0);fr=st.number_input('Follows per 100 exposures',min_value=0.0,value=float(ratio(r['New followers'],r.Exposure) or 0));a,b=st.columns(2);a.metric('Potential interactions / month',fmt(v*er/100));b.metric('Potential gross follows / month',fmt(v*fr/100))
    st.subheader('Follower milestone');a,b,c=st.columns(3);current=a.number_input('Current followers',min_value=0,value=0);target=b.number_input('Target followers',min_value=1,value=1000);months=c.number_input('Months to target',min_value=1,value=6);net=st.number_input('Current monthly net follower growth',value=0);remaining=max(0,target-current);st.progress(min(1,current/target));a,b,c=st.columns(3);a.metric('Followers needed',fmt(remaining));b.metric('Required monthly net growth',fmt(math.ceil(remaining/months)));c.metric('Months at current pace',str(math.ceil(remaining/net)) if net>0 else ('0' if remaining==0 else '—'));st.caption('Net growth includes unfollows; enter it separately from gross follows.')
else:
    st.header('Your action plan');tips=actions(r,p if kind=='Account' else None)
    if not tips:st.info('Add exposure and response metrics to unlock specific actions.')
    for title,evidence,action,metric in tips:
        with st.container(border=True):st.subheader(title);st.write(evidence);st.markdown('**Try next:** '+action);st.caption('Measure: '+metric)
    if kind=='Post' and len(d)>=2 and d['Engagement rate'].notna().any():
        best=d.loc[d['Engagement rate'].idxmax()];st.write(f'Highest recorded engagement rate: {best.title or best.format} ({best["Engagement rate"]:.2f}%). Test a similar post; one result is not proof of a repeatable effect.')
st.download_button('Export filtered performance',d.to_csv(index=False),'performance.csv')
