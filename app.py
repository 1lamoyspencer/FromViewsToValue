import streamlit as st
import pandas as pd
import plotly.express as px
from datetime import date,timedelta
from analytics import *
from recommendations import recommend
from projections import project,monthly_rate
from storage import fresh,dump,load
from styles import CSS
st.set_page_config(page_title='From Views to Value',page_icon='📈',layout='wide')
st.markdown(CSS,unsafe_allow_html=True)
PAGES=['Performance Overview','Content Analysis','Personalized Recommendations','Growth Projections','Goals & Progress','Strategy Planner','My Stats','How to Use & Understand']
if 'data' not in st.session_state: st.session_state.data=fresh()
if 'mode' not in st.session_state: st.session_state.mode='home'
if 'page' not in st.session_state: st.session_state.page=PAGES[0]
def go(mode,page=PAGES[0]):
    st.session_state.mode=mode; st.session_state.page=page

def fmt(v,suffix=''):
    return 'Not available' if v is None or pd.isna(v) else f'{v:,.1f}'.removesuffix('.0')+suffix

def chart(fig):
    fig.update_layout(template='plotly_white',margin=dict(l=10,r=10,t=20,b=10),font_color='#302050',showlegend=False)
    st.plotly_chart(fig,use_container_width=True)

def metric_inputs(prefix,platform):
    keys=['views','impressions','likes','comments','shares','saves','gained','visits','watch_minutes']
    labels=['Views','Impressions (appearances)','Likes / reactions','Comments','Shares','Saves / favorites','New followers / subscribers gained','Profile visits','Watch time (minutes)']
    if platform=='YouTube': keys=[k for k in keys if k not in ['saves','visits']]
    out={}
    for k,label in zip(['views','impressions','likes','comments','shares','saves','gained','visits','watch_minutes'],labels):
        if k in keys: out[k]=st.number_input(label,min_value=0,value=None,step=1,key=prefix+k,placeholder='Optional')
    return out

if st.session_state.mode=='home':
    st.markdown('<div class="hero"><p>UNDERSTAND · IMPROVE · GROW</p><h1>Turn your social media performance into your next move.</h1><p>Discover what works, improve your content strategy and build a realistic growth plan.</p></div>',unsafe_allow_html=True)
    a,b=st.columns(2); a.button('Get Started',type='primary',use_container_width=True,on_click=go,args=('personal','My Stats')); b.button('Explore Demo',use_container_width=True,on_click=go,args=('demo',))
    for c,t,desc in zip(st.columns(3),['Understand','Improve','Grow'],['Find strengths and weaknesses.','Get practical next steps.','Set goals and explore future growth.']):
        with c: st.subheader(t); st.write(desc)
    st.caption('No account required. Enter your own numbers or explore real example data. Save your progress to your device.')
    st.stop()

data=st.session_state.data; demo=st.session_state.mode=='demo'
with st.sidebar:
    st.title('From Views to Value')
    st.caption('Demo Data · Instagram' if demo else 'My workspace · '+data['platform'])
    st.radio('Workspace',PAGES,key='page',label_visibility='collapsed')
    st.button('Home',on_click=go,args=('home',),use_container_width=True)
    st.button('Use my stats' if demo else 'Explore Demo',on_click=go,args=('personal','My Stats') if demo else ('demo',),use_container_width=True)
    if not demo: st.download_button('Save my progress',dump(data),'my-growth-journey.json','application/json',use_container_width=True)
    st.caption('Personal data is temporary until you download a save file.')
page=st.session_state.page
periods=sorted(data['periods'],key=lambda r:r.get('to','')) if not demo else []
cur=periods[-1] if periods else {}; prev=periods[-2] if len(periods)>1 else {}
def days(r):
    try:return (date.fromisoformat(r['to'])-date.fromisoformat(r['from'])).days+1
    except (ValueError,KeyError,TypeError):return 0
comparable=prev if days(cur)==days(prev) and days(cur)>0 and prev.get('to','')<cur.get('from','') else {}
d=posts_frame(load_demo().to_dict('records') if demo else data['posts'])
if demo: cur={k:totals(d,k) for k in METRICS}; cur['interactions']=totals(d,'interactions')
else: cur={**cur,'interactions':interactions(cur)}
recs=recommend(cur,comparable,d)
start,end=number(cur.get('start')),number(cur.get('end'))
rate=monthly_rate(start,end,days(cur))
st.title(page)
if demo: st.info('Demo Data: real Instagram post observations. Account totals, dates, content categories and historical growth are not available in this dataset.')

def show_rec(r):
    with st.container(border=True):
        st.markdown('**'+r['kind']+' · '+r['title']+'**'); st.write(r['why']); st.write('**Next step:** '+r['action']); st.caption('Measure success: '+r['measure'])

def value_for(metric):
    return end if metric=='followers' else number(cur.get(metric))

if page=='Performance Overview':
    if not demo and not periods: st.info('Add a reporting period in My Stats to see your account performance. Individual posts are analyzed separately.')
    for col,(label,val,suf) in zip(st.columns(4),[('Total followers',end,''),('New followers gained',cur.get('gained'),''),('Follower growth rate',change(end,start),'%'),('Total interactions',cur.get('interactions'),'')]): col.metric(label,fmt(val,suf))
    st.caption('Follower growth is net change in account size. New followers gained is a separate count. Interactions include only reported metrics.')
    if not demo and data['goals']:
        g=data['goals'][0]; v=value_for(g['metric']); st.subheader('Goal progress'); st.write(fmt(v)+' / '+fmt(g['target']));
        if v is not None: st.progress(min(1,v/g['target']))
    else: st.caption('Goal progress: set a personal goal and enter the relevant statistics.')
    st.subheader('Strengths & opportunities')
    rows=[]
    for k in ['likes','comments','shares','saves','gained']:
        v=number(cur.get(k)); old=number(comparable.get(k)); delta=change(v,old)
        if delta is not None: rows.append({'Metric':k.title(),'Change (%)':delta})
    if rows:
        chart(px.bar(pd.DataFrame(rows),x='Change (%)',y='Metric',orientation='h',color_discrete_sequence=['#8054D7'])); st.caption('Compared with your previous non-overlapping period of equal length.')
    elif len(d):
        x=d[['likes','comments','shares','saves']].mean().dropna().rename('Average per post').reset_index(names='Metric')
        if len(x): chart(px.bar(x,x='Average per post',y='Metric',orientation='h',color_discrete_sequence=['#8054D7']))
        st.caption('Interaction mix, not a quality score. Different actions naturally occur at different rates.')
    else: st.info('Add comparable reporting periods or posts to identify strengths and weaknesses.')
    if len(d) and d.gained.notna().any():
        st.subheader('Post performance versus your average'); avg=d.gained.mean(); top=d.dropna(subset=['gained']).nlargest(8,'gained'); fig=px.bar(top,x='title',y='gained',labels={'gained':'Followers gained','title':'Post'},color_discrete_sequence=['#8054D7']); fig.add_hline(y=avg,annotation_text='Post average'); chart(fig)
    if demo:
        st.metric('Followers gained per 1,000 impressions',fmt(ratio(cur['gained'],cur['impressions'],1000))); st.caption('Impressions are appearances, not unique people. This is not a sales conversion rate.')
    st.subheader('Your next move'); show_rec(recs[0])
elif page=='Content Analysis':
    if d.empty: st.info('Add individual posts in My Stats to compare content.'); st.stop()
    choices={'Followers gained':'gained','Interactions':'interactions','Followers per 1,000 impressions':'gains_per_1000_impressions','Followers per 1,000 views':'gains_per_1000_views'}
    choices={k:v for k,v in choices.items() if d[v].notna().any()}
    if not choices: st.info('Add post results to compare performance.'); st.stop()
    metric=choices[st.selectbox('What matters most to you?',list(choices))]
    search=st.text_input('Find a post by title, caption or hashtag')
    filtered=d
    if search: filtered=d[d[[k for k in ['title','caption','hashtags'] if k in d]].fillna('').astype(str).agg(' '.join,axis=1).str.contains(search,case=False,regex=False)]
    top=filtered.dropna(subset=[metric]).nlargest(10,metric)
    if top.empty: st.info('No matching results.'); st.stop()
    chart(px.bar(top,x=metric,y='title',orientation='h',labels={metric:next(k for k,v in choices.items() if v==metric),'title':'Post'},color_discrete_sequence=['#8054D7']))
    st.caption('Higher counts may reflect greater exposure. Compare normalized rates when available; patterns do not establish causes.')
    pick=st.selectbox('Inspect a post',top.index,format_func=lambda i:str(top.loc[i,'title'])); row=top.loc[pick]; st.write(str(row.get('caption','') or 'No caption provided.')); st.write('**Try next:** Test one element of a successful post and compare results with similar posts.')
    with st.expander('Explore all matching records'): st.dataframe(filtered[[k for k in ['title','category','format','gained','likes','comments','shares','saves','views','impressions'] if k in filtered]],hide_index=True)
elif page=='Personalized Recommendations':
    st.subheader('Top actions');
    for r in recs[:3]: show_rec(r)
    for kind in ['Continue','Improve','Test']:
        with st.expander(kind+' strategies'):
            selected=[r for r in recs if r['kind']==kind]
            if not selected: st.caption('Not enough evidence for this category yet.')
            for r in selected: show_rec(r)
    st.subheader('Weekly action plan')
    for i,r in enumerate(recs[:3]): st.write(f'**Day {1+i*2}:** '+r['action'])
    st.write('**Day 7:** Review comparable results and record what changed.')
    if not demo: st.caption('Track these actions in Strategy Planner.')
elif page=='Growth Projections':
    if demo or end is None: st.info('A current follower count is needed for projections. Enter a reporting period in My Stats.'); st.stop()
    if rate is not None: st.write('Observed equivalent 30-day growth: '+fmt(rate,'%'))
    else: st.caption('No historical growth rate available. Choose an assumption to explore a scenario.')
    assumed=st.slider('Assumed monthly growth (%)',-100.0,100.0,float(max(-100,min(100,rate or 0))),0.5)
    months=st.select_slider('Time period (months)',options=list(range(1,13)),value=6)
    values=project(end,assumed,months); st.metric('Projected followers',fmt(values[-1]),fmt(values[-1]-end))
    chart(px.line(x=list(range(months+1)),y=values,markers=True,labels={'x':'Months from now','y':'Followers'},color_discrete_sequence=['#8054D7']))
    st.caption('Constant monthly growth scenario, not a forecast or guarantee. The historical rate is based on the latest reporting period only.')
elif page=='Goals & Progress':
    if demo: st.info('Goals require personal account totals or a personal reporting period. Switch to My Stats to create a goal.'); st.stop()
    metric=st.selectbox('Goal metric',['followers','gained','interactions','comments','shares','saves']); v=value_for(metric)
    if metric=='followers' and end is not None and rate is not None and rate>0: suggestion=max(1,round(end*(1+rate/100))); st.caption('Suggested 30-day target based on your latest growth rate: '+fmt(suggestion))
    elif v is not None and comparable and metric!='followers' and number(comparable.get(metric)) is not None: suggestion=max(1,round(max(v,number(comparable.get(metric))))); st.caption('Suggested target: match your better comparable period.')
    else: suggestion=max(1,round(v or 1)); st.caption('No evidence-based growth target available yet. Choose your own.')
    with st.form('goal'):
        target=st.number_input('Target',min_value=1,value=suggestion); due=st.date_input('Target date',date.today()+timedelta(days=30)); submit=st.form_submit_button('Save goal')
        if submit: data['goals'].append({'metric':metric,'target':target,'due':due.isoformat(),'baseline':v,'created':date.today().isoformat()}); st.rerun()
    for i,g in enumerate(data['goals']):
        with st.container(border=True):
            val=value_for(g['metric']); st.write('**'+g['metric'].title()+' · target '+fmt(g['target'])+'**'); st.caption('Target date: '+str(g.get('due','')))
            if val is not None: st.progress(min(1,val/g['target'])); st.write(fmt(val)+' achieved · '+fmt(max(0,g['target']-val))+' remaining')
            else: st.caption('Add the relevant metric to see progress.')
            if st.button('Remove goal',key='remove'+str(i)): data['goals'].pop(i); st.rerun()
elif page=='Strategy Planner':
    st.subheader('Compare content approaches')
    group=st.selectbox('Compare by',['category','format','posting week']); metric=st.selectbox('Measure',['gained','interactions','gains_per_1000_impressions','gains_per_1000_views'])
    if group=='posting week' and 'date' in d: d=d.assign(**{'posting week':pd.to_datetime(d.date,errors='coerce').dt.to_period('W').astype('string')})
    comp=compare(d,group,metric)
    if len(comp):
        chart(px.bar(comp,x=group,y='mean',hover_data=['count'],labels={'mean':'Average per post'},color_discrete_sequence=['#8054D7'])); st.dataframe(comp,hide_index=True); st.caption('Compare sample sizes and exposure before deciding what to continue or change.')
        if len(comp)>1:
            a,b=st.columns(2); first=a.selectbox('Strategy A',comp[group].tolist()); second=b.selectbox('Strategy B',comp[group].tolist(),index=1); st.write(f'{first}: {comp.loc[comp[group]==first,"mean"].iloc[0]:.2f} vs {second}: {comp.loc[comp[group]==second,"mean"].iloc[0]:.2f} per post.')
    else: st.info('No comparable labels or metrics available. Add dated posts, categories or formats in My Stats.')
    st.subheader('Track your actions')
    if demo: st.caption('Switch to personal mode to save and track recommendations.'); st.stop()
    for r in recs[:3]:
        key=r['title']+' · '+r['kind'];
        if st.button('Add to plan: '+key,key='add'+key): data['actions'].setdefault(key,{'action':r['action'],'status':'Planned','metric':'Followers gained','before':None,'after':None}); st.rerun()
    for i,(key,a) in enumerate(list(data['actions'].items())):
        with st.container(border=True):
            st.write('**'+key+'**'); st.write(a['action']); a['status']=st.selectbox('Status',['Planned','In progress','Completed'],index=['Planned','In progress','Completed'].index(a['status']),key=f'status{i}'); a['metric']=st.text_input('Metric and comparable period',a.get('metric',''),key=f'metric{i}'); a['before']=st.number_input('Before',min_value=0.0,value=number(a.get('before')),key=f'before{i}'); a['after']=st.number_input('After',min_value=0.0,value=number(a.get('after')),key=f'after{i}'); st.write('Change: '+fmt(change(a['after'],a['before']),'%'))
            if st.button('Remove action',key=f'del{i}'): del data['actions'][key]; st.rerun()
elif page=='My Stats':
    if demo: st.button('Start my own dashboard',on_click=go,args=('personal','My Stats')); st.stop()
    st.caption('Only enter information you have. Missing values are not treated as zero.')
    platform=st.selectbox('Platform',PLATFORMS,index=PLATFORMS.index(data['platform']))
    if platform!=data['platform']:
        st.warning('Each save file represents one platform. Save your existing workspace before switching.')
        if st.button('Start a new '+platform+' workspace'): st.session_state.data=fresh(); st.session_state.data['platform']=platform; st.rerun()
        st.stop()
    quick,detail,save=st.tabs(['Quick entry','Detailed entry','Save / import'])
    with quick:
        with st.form('period',clear_on_submit=True):
            a,b=st.columns(2); begin=a.date_input('Period start',date.today()-timedelta(days=29)); finish=b.date_input('Period end',date.today()); start_count=a.number_input('Starting followers',min_value=0,value=None,step=1); end_count=b.number_input('Current followers',min_value=0,value=None,step=1)
            values=metric_inputs('period_',platform)
            if st.form_submit_button('Save reporting period',type='primary'):
                if finish<begin: st.error('End date must be on or after start date.')
                else: data['periods']=[r for r in data['periods'] if (r['from'],r['to'])!=(begin.isoformat(),finish.isoformat())]; data['periods'].append(dict(values,**{'from':begin.isoformat(),'to':finish.isoformat(),'start':start_count,'end':end_count})); st.success('Period saved. Open Performance Overview.'); st.rerun()
        for i,r in enumerate(data['periods']):
            st.write(r['from']+' to '+r['to']);
            if st.button('Delete period',key=f'perioddel{i}'): data['periods'].pop(i); st.rerun()
    with detail:
        with st.form('post',clear_on_submit=True):
            title=st.text_input('Post title'); dt=st.date_input('Published date'); category=st.text_input('Content category (optional)'); form=st.selectbox('Format',['','Photo','Carousel','Short video','Long video','Live','Text','Other']); caption=st.text_area('Caption (optional)'); values=metric_inputs('post_',platform)
            if st.form_submit_button('Add post',type='primary'):
                data['posts'].append(dict(values,title=title or 'Post '+str(len(data['posts'])+1),date=dt.isoformat(),category=category,format=form,caption=caption)); st.rerun()
        for i,r in enumerate(data['posts']):
            st.write(r['title']);
            if st.button('Delete post',key=f'postdel{i}'): data['posts'].pop(i); st.rerun()
    with save:
        st.download_button('Download personal save file',dump(data),'my-growth-journey.json','application/json'); upload=st.file_uploader('Import a saved workspace',type=['json']);
        if upload and st.button('Replace current workspace with imported file'):
            try: st.session_state.data=load(upload.getvalue()); st.rerun()
            except (ValueError,TypeError,KeyError) as e: st.error('Could not import: '+str(e))
        st.caption('Import replaces current data. Download your existing workspace first. Files contain your entered information; keep them private.')
else:
    st.subheader('Start in five steps')
    for i,t in enumerate(['Choose your platform and enter a reporting period.','Add individual posts for more specific comparisons.','Review your performance and recommended next steps.','Set a goal and track your strategy.','Download your progress before leaving.'],1): st.write(f'{i}. {t}')
    st.subheader('What do these numbers mean?')
    for t,desc in [('Impressions','Number of appearances, not unique people.'),('Views','Platform-defined video or content views; not necessarily equivalent to impressions.'),('Interactions','Reported likes, comments, shares and saves.'),('Follower growth','Net change divided by starting follower count.'),('Followers per 1,000 impressions','Follower gains divided by impressions, multiplied by 1,000.'),('Projections','Hypothetical outcomes under a constant growth assumption.')]:
        with st.expander(t): st.write(desc)
    st.caption('Recommendations are experiments to test, not proven causes of growth. No account connection or AI is used.')
