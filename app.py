import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import json, html
from datetime import date,timedelta
st.set_page_config(page_title='From Views to Value',page_icon='📈',layout='wide')
st.markdown('''<style>
.stApp{background:#F8FAFC;color:#0F172A;font-family:Inter,Arial,sans-serif}.block-container{max-width:1450px;padding:2rem 2.5rem}h1,h2,h3{letter-spacing:-.035em;color:#0F172A}[data-testid=stSidebar]{background:#fff;border-right:1px solid #E2E8F0}[data-testid=stVerticalBlockBorderWrapper]{background:white;border-radius:16px;box-shadow:0 4px 20px #0f172a08}.hero{background:linear-gradient(120deg,#EFF6FF,#F0FDFA);padding:24px;border-radius:16px;margin:12px 0 20px;border-left:4px solid #2563EB}.eyebrow{font-size:12px;letter-spacing:1.5px;font-weight:700;color:#2563EB}.kpi{background:white;border-radius:16px;padding:20px;box-shadow:0 4px 20px #0f172a09;min-height:145px}.num{font-size:32px;font-weight:750;letter-spacing:-1px}.muted{color:#475569;font-size:13px}.stButton button{border-radius:10px;min-height:44px}button:focus-visible{outline:3px solid #2563EB;outline-offset:3px}@media(max-width:768px){.block-container{padding:1rem}.num{font-size:26px}}
</style>''',unsafe_allow_html=True)
MET=['Impressions','Views','Likes','Comments','Saves','Shares','Profile visits','Follows','Sales','Revenue']
COL=['Date','Platform','Topic','Format']+MET
for k,v in {'posts':[], 'periods':[], 'profile':{'Niche':'','Audience':'','Goal':'Audience growth','Platform':'Instagram'},'plan':[],'target':100,'target_metric':'Follows'}.items():
 if k not in st.session_state: st.session_state[k]=v
S=st.session_state

def frame(rows):
 d=pd.DataFrame(rows,columns=COL if not rows else None)
 for m in MET:
  if m not in d:d[m]=np.nan
  d[m]=pd.to_numeric(d[m],errors='coerce')
 return d

def total(d,m):return d[m].sum(min_count=1) if m in d else np.nan

def rate(d,nums,den):
 if d.empty:return np.nan
 valid=d[nums+[den]].notna().all(axis=1)&(d[den]>0)
 x=d.loc[valid]; return 100*x[nums].sum().sum()/x[den].sum() if len(x) else np.nan

def fmt(x,percent=False):return '—' if pd.isna(x) else (f'{x:,.2f}%' if percent else f'{x:,.0f}')

def chart(fig):
 fig.update_layout(template='plotly_white',font=dict(color='#334155',family='Arial'),margin=dict(l=12,r=12,t=30,b=12),height=320,legend_title_text='',colorway=['#2563EB','#14B8A6','#F59E0B'],paper_bgcolor='white',plot_bgcolor='white');fig.update_xaxes(showgrid=False);fig.update_yaxes(gridcolor='#E2E8F0');return st.plotly_chart(fig,use_container_width=True)

def card(label,val,prev=np.nan,percent=False,context=''):
 delta='No comparable previous period';color='#475569'
 if pd.notna(val) and pd.notna(prev):
  change=val-prev if percent else (100*(val-prev)/prev if prev else np.nan)
  if pd.notna(change):delta=f'{change:+.1f} '+('pp' if percent else '%')+' vs prior period';color='#15803D' if change>0 else '#C2410C' if change<0 else '#475569'
 st.markdown(f'<div class="kpi"><div class="muted">{html.escape(label)}</div><div class="num">{fmt(val,percent)}</div><div style="color:{color};font-size:13px;font-weight:600">{delta}</div><div class="muted">{html.escape(context)}</div></div>',unsafe_allow_html=True)

def clean(rows):
 out=[]
 for r in rows:
  if not any(pd.notna(r.get(m)) for m in MET):continue
  if any(pd.notna(r.get(m)) and (not np.isfinite(float(r[m])) or float(r[m])<0) for m in MET):raise ValueError('Statistics must be nonnegative finite numbers.')
  if any(pd.notna(r.get(m)) and float(r[m])%1 for m in MET if m!='Revenue'):raise ValueError('Counts must be whole numbers.')
  out.append({k:(None if pd.isna(v) else str(v) if k in ['Date','Start','End'] else v.item() if hasattr(v,'item') else v) for k,v in r.items()})
 return out

st.sidebar.markdown('### ◈ From Views to Value\nContent intelligence')
page=st.sidebar.radio('Workspace',['Overview','Add performance','Content insights','Content studio','Planner','My goals','Settings & research'],label_visibility='collapsed')
st.sidebar.caption('Research-informed • Your data only')
if page=='Add performance':
 st.title('Add performance');st.caption('Start with totals. Add individual posts only when you want deeper insights.')
 a,b=st.tabs(['Quick account overview','Multiple posts'])
 with a:
  with st.form('quick'):
   c1,c2,c3=st.columns(3);start=c1.date_input('Start',date.today()-timedelta(days=6));end=c2.date_input('End',date.today());platform=c3.text_input('Platform',S.profile['Platform'])
   st.caption('Paste or type totals. Leave unavailable statistics blank.')
   cols=st.columns(3);r={'Start':start,'End':end,'Platform':platform}
   for i,m in enumerate(MET):r[m]=cols[i%3].number_input(m,min_value=0.0,value=None,step=1.0,format='%.2f' if m=='Revenue' else '%.0f',key='quick_'+m)
   if st.form_submit_button('Save account overview',type='primary'):
    try:
     if start>end or not platform.strip():raise ValueError('Choose a valid period and platform.')
     rows=clean([r]);
     if not rows:raise ValueError('Enter at least one statistic.')
     if any(p['Platform'].casefold()==platform.casefold() and p['Start']<=str(end) and p['End']>=str(start) for p in S.periods):raise ValueError('This overlaps an existing period for this platform. Edit or delete it below first.')
     S.periods+=rows;st.success('Overview saved.')
    except ValueError as e:st.error(str(e))
  if S.periods:
   st.dataframe(pd.DataFrame(S.periods),hide_index=True);idx=st.selectbox('Remove a saved overview',range(len(S.periods)),format_func=lambda i:f"{S.periods[i]['Platform']} · {S.periods[i]['Start']} to {S.periods[i]['End']}")
   if st.button('Delete selected overview'):S.periods.pop(idx);st.rerun()
 with b:
  st.write('Paste multiple rows from a spreadsheet or enter posts here. Edit or delete existing rows in the same table.')
  d=frame(S.posts);d['Date']=pd.to_datetime(d['Date'],errors='coerce').dt.date
  edited=st.data_editor(d,num_rows='dynamic',hide_index=True,use_container_width=True,key='post_editor',column_config={'Date':st.column_config.DateColumn('Post date'),**{m:st.column_config.NumberColumn(m,min_value=0,step=1,format='%d') for m in MET if m!='Revenue'}})
  if st.button('Save all posts',type='primary'):
   try:
    rows=clean(edited.to_dict('records'))
    if any(not r.get('Date') or not r.get('Platform') for r in rows):raise ValueError('Every post needs a date and platform.')
    S.posts=rows;st.success('Posts saved. Exact repeats are retained; review them in Insights.')
   except ValueError as e:st.error(str(e))
elif page in ['Overview','Content insights']:
 st.title('Performance overview' if page=='Overview' else 'Content insights');st.caption('Understand attention, audience response and meaningful outcomes.')
 if not S.posts and not S.periods:
  st.markdown('<div class="hero"><div class="eyebrow">YOUR GROWTH STARTS HERE</div><h2>Make your next move count.</h2>Choose Add performance in the sidebar to enter your account totals. No sample data or uploads required.</div>',unsafe_allow_html=True);st.stop()
 source=st.radio('Data source (kept separate to avoid double counting)',['Account overviews','Individual posts'],index=0 if S.periods else 1,horizontal=True)
 post=source=='Individual posts';d=frame(S.posts if post else S.periods)
 if d.empty:st.info('No records in this source yet.');st.stop()
 d['When']=pd.to_datetime(d['Date' if post else 'End']);d['Begin']=pd.to_datetime(d['Date' if post else 'Start']);lo=d.Begin.min().date();hi=d.When.max().date()
 c1,c2,c3=st.columns(3);dates=c1.date_input('Date range',(lo,hi));platforms=c2.multiselect('Platforms',sorted(d.Platform.dropna().unique()));den=c3.selectbox('Exposure measure',['Impressions','Views'],index=0 if d.Impressions.notna().any() else 1)
 if len(dates)!=2:st.stop()
 if platforms:d=d[d.Platform.isin(platforms)]
 if post:
  with st.expander('Advanced filters'):
   for col in ['Format','Topic']:
    choices=st.multiselect(col,sorted(d[col].dropna().unique()));d=d[d[col].isin(choices)] if choices else d
 start,end=map(pd.Timestamp,dates);days=(end-start).days+1;x=d[(d.Begin>=start)&(d.When<=end)].copy();p=d[(d.Begin>=start-pd.Timedelta(days=days))&(d.When<start)]
 if x.empty:st.info('No complete records in this date range. Account periods are not prorated.');st.stop()
 if not post:st.caption('Only complete reporting periods within the selected dates are included. Platform totals may overlap in audience.')
 actions=['Likes','Comments','Saves','Shares'];er=rate(x,actions,den);old=rate(p,actions,den);ex=total(x,den);follow=total(x,'Follows');visit=rate(x,['Profile visits'],den)
 if pd.notna(er) and pd.notna(old):story=f'Audience response per {den.lower()[:-1]} {"increased" if er>old else "decreased" if er<old else "held steady"} compared with the prior period.'
 else:story='Separate visibility from audience response to understand the value of your content.'
 st.markdown(f'<div class="hero"><div class="eyebrow">YOUR PERFORMANCE STORY</div><h2>{story}</h2>Goal: {html.escape(S.profile["Goal"])} · {len(x)} recorded {"posts" if post else "periods"}</div>',unsafe_allow_html=True)
 for c,args in zip(st.columns(4),[(den,ex,total(p,den),False,'Recorded exposure'),('Engagement rate',er,old,True,'All four interaction counts required'),('Profile visit rate',visit,rate(p,['Profile visits'],den),True,'Visits per 100 exposures'),('New follows',follow,total(p,'Follows'),False,'Recorded follower activity')]):
  with c:card(*args)
 st.caption('Missing metrics are not zero. Rates use only records with all required counts and positive exposure. Prior comparisons use an equal-length date window; incomplete coverage can affect comparisons.')
 left,right=st.columns([2,1]);metric=left.selectbox('Trend metric',[den,'Likes','Saves','Shares','Follows','Sales','Revenue'])
 with left:
  with st.container(border=True):
   st.subheader('Performance over time');t=x.groupby('When')[metric].sum(min_count=1).dropna().reset_index()
   if len(t):
    fig=px.line(t,x='When',y=metric,markers=True);peak=t.loc[t[metric].idxmax()];fig.add_annotation(x=peak.When,y=peak[metric],text='Recorded peak',showarrow=True);chart(fig)
   else:st.info('No recorded values for this metric.')
 with right:
  with st.container(border=True):
   st.subheader('Executive summary');st.markdown('**What happened?**');st.write(f'{fmt(ex)} recorded {den.lower()} and {fmt(er,True)} engagement rate.');st.markdown('**Why it matters**');st.write('Exposure and response are different measures. High visibility does not guarantee strong engagement.');st.markdown('**Next action**');st.write('Test a clear reason to follow or visit your profile.' if S.profile['Goal']=='Audience growth' else 'Test a content change aligned with your goal and compare equivalent periods.')
 c1,c2,c3=st.columns(3)
 for c,label,num,base in [(c1,'Save rate','Saves',den),(c2,'Share rate','Shares',den),(c3,'Follow-per-visit ratio','Follows','Profile visits')]:
  with c:card(label,rate(x,[num],base),rate(p,[num],base),True,'Ratio of recorded counts, not a conversion probability' if num=='Follows' else 'Actions per 100 exposures')
 if post:
  x['Engagement rate']=100*x[actions].sum(axis=1,min_count=4)/x[den].where(x[den]>0);valid=x.dropna(subset=[den,'Engagement rate']);med=x[den].median();st.subheader('Beyond viral numbers');st.write(f'Typical post: {fmt(med)} {den.lower()} (median). Average: {fmt(x[den].mean())}.')
  if x[den].notna().sum()>=4:
   q1,q3=x[den].quantile([.25,.75]);out=x[x[den]>q3+1.5*(q3-q1)];st.write(f'{len(out)} unusually high-exposure posts by the 1.5×IQR rule. Review rather than discard them.')
  a,b=st.columns(2)
  with a:
   st.subheader('Exposure vs response')
   if len(valid)>=2:
    fig=px.scatter(valid,x=den,y='Engagement rate',hover_data=['Topic','Platform','Format']);fig.add_vline(x=med,line_dash='dash',annotation_text='Median');chart(fig)
    if len(valid)>=3 and valid[den].nunique()>1 and valid['Engagement rate'].nunique()>1:st.caption(f"Pearson r = {valid[den].corr(valid['Engagement rate']):.2f}. Association only; exposure is also the rate denominator.")
   else:st.info('Add at least two complete posts.')
  with b:
   st.subheader('Content comparison');group=st.selectbox('Group by',['Format','Topic','Platform']);g=x.groupby(group)[metric].agg(['mean','count']).dropna().reset_index().sort_values('mean');
   if len(g):chart(px.bar(g,x='mean',y=group,orientation='h',hover_data=['count'],labels={'mean':f'Average {metric}'}));choice=st.selectbox('Explore a group',['All']+g[group].tolist());st.dataframe(x if choice=='All' else x[x[group]==choice],hide_index=True)
   else:st.info('Add content labels and metrics to compare.')
  if len(valid)>=8 and valid[den].nunique()>=4:
   valid=valid.copy();valid['Exposure group']=pd.qcut(valid[den],4,duplicates='drop').astype(str);g=valid.groupby('Exposure group',sort=False)['Engagement rate'].median().reset_index();st.subheader('Engagement by relative exposure group');chart(px.bar(g,x='Exposure group',y='Engagement rate'))
  if x[COL].duplicated().any():st.warning('Exact repeated records found. Review them in Add performance; they are not automatically removed.')
 else:st.info('For content comparisons, anomalies and exposure relationships, add individual posts in bulk. Account totals cannot reveal post-level patterns.')
 st.subheader('Recorded audience actions');g=pd.DataFrame({'Action':actions,'Count':[total(x,m) for m in actions]}).dropna();
 if len(g):chart(px.bar(g,x='Action',y='Count',color_discrete_sequence=['#14B8A6']))
 st.caption('Sales and revenue are optional extensions; recorded outcomes do not establish attribution.');st.write(f'Sales: {fmt(total(x,"Sales"))} · Revenue (entered currency): {fmt(total(x,"Revenue"))}')
 st.download_button('Export filtered report (CSV)',x.to_csv(index=False),'performance_report.csv','text/csv')
elif page=='Content studio':
 st.title('Content studio');n=S.profile['Niche'] or 'your niche';aud=S.profile['Audience'] or 'your audience';d=frame(S.posts);topic=n
 if len(d) and d.Saves.notna().any():
  r=d.loc[d.Saves.idxmax()];topic=r.get('Topic') or n;st.caption('Starting from your highest recorded save count; not proof of future success.')
 for title,hook,cta in [(f'3 practical tips about {topic}',f'Here are three things {aud} can try today.','Save this for later.'),(f'A common mistake in {topic}','Avoid this common mistake.','Share your experience below.'),(f'A behind-the-scenes look at {topic}','Here is what you do not usually see.','Follow for the next part.')]:
  with st.container(border=True):st.subheader(title);st.write('Hook: '+hook);st.write('Call to action: '+cta);st.caption('Suggested experiment, not a prediction.');
  if st.button('Add to planner',key=title):S.plan.append({'Date':str(date.today()),'Idea':title,'Status':'Planned'});st.success('Added.')
elif page=='Planner':
 st.title('Content planner');d=st.data_editor(pd.DataFrame(S.plan,columns=['Date','Idea','Status']),num_rows='dynamic',hide_index=True)
 if st.button('Save planner'):S.plan=d.fillna('').to_dict('records');st.success('Saved.')
elif page=='My goals':
 st.title('My goals');m=st.selectbox('Metric',['Follows','Impressions','Views','Sales','Saves'],index=['Follows','Impressions','Views','Sales','Saves'].index(S.target_metric));target=st.number_input('Target',min_value=1,value=int(S.target));S.target=target;S.target_metric=m;source=st.radio('Source',['Account overviews','Individual posts']);v=total(frame(S.periods if source=='Account overviews' else S.posts),m);st.write(f'{fmt(v)} / {target:,} {m.lower()} across all recorded dates');
 if pd.notna(v):st.progress(min(1,float(v)/target))
else:
 st.title('Settings & research')
 with st.form('profile_settings'):
  niche=st.text_input('Niche',S.profile['Niche']);aud=st.text_input('Audience',S.profile['Audience']);goals=['Audience growth','Visibility','Engagement','Sales','Community','Brand partnerships'];goal=st.selectbox('Goal',goals,index=goals.index(S.profile['Goal']));platform=st.text_input('Default platform',S.profile['Platform']);
  if st.form_submit_button('Save profile'):S.profile=dict(Niche=niche,Audience=aud,Goal=goal,Platform=platform);st.success('Saved.')
 st.subheader('Research foundation');st.write('Lamoy Spencer · Independent Study · Assignment 2. The analysis used 102 records after excluding 17 exact repeats under an explicit assumption. Median impressions were 4,343.5 versus mean 5,920.3. Pearson correlations were 0.840 for impressions and interactions, −0.240 for impressions and engagement rate, and 0.853 for profile visits and follows. These findings motivate median benchmarks, exposure comparisons and separate audience-action metrics. They are not universal benchmarks. No original dataset is loaded.');st.write('Impressions are displays, not unique people. Ratios are not matched-user conversions. Sales and revenue were unavailable in the research. Correlation does not establish causation.')
 st.subheader('Your data');st.caption('Session-only storage. Download a backup before closing or refreshing the browser.');st.download_button('Download workspace backup',json.dumps({k:S[k] for k in ['posts','periods','profile','plan','target','target_metric']},default=str),'workspace.json','application/json')
