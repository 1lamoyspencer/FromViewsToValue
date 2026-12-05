import streamlit as st
import pandas as pd
import plotly.express as px
import json, math
from datetime import date,timedelta
st.set_page_config(page_title='From Views to Value',page_icon='📈',layout='wide')
PURPLE='#7C3AED'
FIELDS=['Views','Interactions','Followers','New followers','Likes','Comments','Shares','Saves','Profile visits','Link clicks','Sales','Revenue','Expenses']
def num(x):
    x=str(x).strip().replace(',','').upper()
    if not x:return None
    m=1000 if x.endswith('K') else 1000000 if x.endswith('M') else 1
    n=float(x.rstrip('KM'))*m
    if not math.isfinite(n) or n<0:raise ValueError('Enter a positive number or zero.')
    return n
def rate(a,b):return a/b*100 if a is not None and b is not None and b>0 else None
def fmt(x):return 'Not entered' if x is None or pd.isna(x) else f'{x:,.0f}'
def scenario(v,g,n,r):return sum(v*(1+g/100)**i for i in range(1,n+1))*r/100
def earnings(v,eligible,rpm,click,purchase,order):return v*eligible/100*rpm/1000,v*click/100*purchase/100*order
def record(platform,day,days,basis,kind,title,category,values):
    r=dict(platform=platform,day=str(day),days=days,basis=basis,kind=kind,title=title,category=category)
    r.update({f:num(values.get(f,'')) for f in FIELDS})
    if all(r[f] is None for f in FIELDS):raise ValueError('Enter at least one number.')
    if r['Interactions'] is None and all(r[f] is not None for f in ['Likes','Comments','Shares','Saves']):r['Interactions']=sum(r[f] for f in ['Likes','Comments','Shares','Saves'])
    return r
def demo():
    rows=[]
    for i,(v,e,f) in enumerate([(6000,420,80),(8333,500,110),(10000,500,150)]):
        rows.append(record('Instagram',date.today()-timedelta(days=30*(2-i)),30,'Views','Account','','',dict(Views=v,Interactions=e,Followers=2200+i*150,**{'New followers':f,'Likes':e-150,'Comments':50,'Shares':60,'Saves':40,'Revenue':120+i*30})))
    for i,(v,e,c) in enumerate([(3000,240,'Tutorial'),(9000,360,'Entertainment'),(2500,250,'Tutorial'),(4000,360,'Lifestyle')]):rows.append(record('Instagram',date.today()-timedelta(days=i),30,'Views','Post',f'Example {i+1}',c,dict(Views=v,Interactions=e)))
    return rows

def main():
    st.markdown('''<style>.block-container{max-width:1150px;padding-top:2rem}.hero{background:linear-gradient(120deg,#0f172a,#7c3aed);color:white;padding:42px;border-radius:24px;margin-bottom:18px}.hero h1{color:white;font-size:2.5rem}.hero p{color:#ede9fe;font-size:1.15rem}[data-testid=stMetric]{border:1px solid #ddd6fe;border-radius:16px;padding:16px}.stButton button{border-radius:12px;min-height:44px}</style>''',unsafe_allow_html=True)
    s=st.session_state
    for k,v in dict(records=[],goals=[],page='Home',example=False).items():
        if k not in s:s[k]=v
    if s.pop('next_dashboard',False):s.page='My Dashboard'
    pages=['Home','My Dashboard','Plan My Growth','Potential Earnings','What Should I Post?','My Stats','How to Use & Understand']
    def go(p,example=None):
        s.page=p
        if example is not None:s.example=example
    st.sidebar.title('From Views to Value');page=st.sidebar.radio('Menu',pages,key='page');st.sidebar.toggle('Example mode',key='example')
    if s.example:st.info('Example mode: fictional numbers, not your personal results.')
    if page=='Home':
        st.markdown('<div class="hero"><h1>Getting views but not sure what they mean?</h1><p>Find out what’s working, what isn’t and how to grow your social media.</p></div>',unsafe_allow_html=True)
        a,b=st.columns(2);a.button('Get Started',type='primary',on_click=go,args=('My Stats',False),use_container_width=True);b.button('Try an Example First',on_click=go,args=('My Dashboard',True),use_container_width=True)
        for c,(h,t) in zip(st.columns(3),[('1. Enter your numbers','Copy your social media statistics.'),('2. Understand your results','See what your numbers mean.'),('3. Grow with confidence','Find out what to do next.')]):
            with c:st.subheader(h);st.write(t)
        st.button('How to Use & Understand',on_click=go,args=('How to Use & Understand',));return
    if page=='How to Use & Understand':
        st.title(page);q=st.text_input('Search for something you don’t understand')
        lessons={'Getting started':'Choose My Stats, enter numbers for one reporting period, then select Show me my results. Try example mode first if you prefer.','Where to find your numbers':'Instagram: Professional dashboard or Insights. TikTok: TikTok Studio or Analytics. YouTube: YouTube Studio > Analytics. Facebook: Professional dashboard or Meta Business Suite. Menus may vary by account.','Views and impressions':'Views count viewing events; impressions count displays. Neither necessarily counts unique people. Keep these measures separate.','Interactions and engagement':'Likes, comments, shares and saves are examples of interactions. 500 interactions / 10,000 views = 5 interactions per 100 views.','Reading charts':'Bars compare amounts; lines show changes over time; a scatter chart compares two measures. Read the explanation below each chart.','Predictions and goals':'Scenarios assume the rates you choose continue. Net follower growth subtracts unfollows. Predictions are not guarantees.','Potential earnings':'Enter your own payment and sales assumptions. Estimates are gross revenue, not guaranteed income.','Content suggestions':'Add individual posts and categories to compare what works. Suggestions are experiments, not proven causes.','Missing numbers and saving':'Blank means unknown, not zero. Download a backup before leaving; data is stored in this session only.'}
        for h,t in lessons.items():
            if q.lower() in (h+' '+t).lower():
                with st.expander(h):st.write(t)
        return
    if page=='My Stats':
        st.title('Tell us about your social media')
        if s.example:st.button('Enter my own numbers',on_click=go,args=('My Stats',False));return
        kind=st.radio('What are these numbers for?',['Account','Post'],horizontal=True)
        with st.form('entry',clear_on_submit=False):
            a,b=st.columns(2);platform=a.selectbox('Which platform?',['Instagram','TikTok','YouTube','Facebook','LinkedIn','X','Other']);days=b.selectbox('Time period (days)',[30,7,90]);day=a.date_input('Period ending / post date',date.today());basis=b.radio('Which number are you reporting?',['Views','Impressions'])
            title=st.text_input('Post name') if kind=='Post' else '';category=st.selectbox('Content topic',['Tutorial','Entertainment','Lifestyle','Product','News','Other']) if kind=='Post' else ''
            vals={};labels=[f'How many {basis.lower()}?', 'How many interactions?', 'How many followers now?', 'How many new followers?']
            for f,l in zip(FIELDS[:4],labels):vals[f]=st.text_input(l,placeholder='Optional · e.g. 10K',help='Copy the matching statistic from your platform analytics for the selected period.')
            with st.expander('Add more statistics (optional)'):
                for f in FIELDS[4:]:vals[f]=st.text_input(f+(' ($)' if f in ['Revenue','Expenses'] else ''),placeholder='Leave blank if unknown')
            if st.form_submit_button('Show me my results',type='primary'):
                try:s.records.append(record(platform,day,days,basis,kind,title,category,vals));s.next_dashboard=True;st.rerun()
                except ValueError as e:st.error(str(e))
        
        st.button('Open My Dashboard',on_click=go,args=('My Dashboard',))
        if s.records:
            st.dataframe(pd.DataFrame(s.records),hide_index=True);idx=st.selectbox('Choose a saved entry',range(len(s.records)),format_func=lambda i:f'{i+1}: {s.records[i]["platform"]} · {s.records[i]["day"]}')
            with st.expander('Edit entry'):
                with st.form('edit'):
                    old=s.records[idx];ed={f:st.text_input(f,value='' if old[f] is None else str(old[f]),key=f'edit{idx}{f}') for f in FIELDS}
                    if st.form_submit_button('Save changes'):
                        try:s.records[idx]=record(old['platform'],old['day'],old['days'],old['basis'],old['kind'],old['title'],old['category'],ed);st.rerun()
                        except ValueError as e:st.error(str(e))
            if st.button('Delete selected entry'):s.records.pop(idx);st.rerun()
        st.download_button('Save backup',json.dumps(dict(records=s.records,goals=s.goals)),'my-stats.json');u=st.file_uploader('Restore saved backup (JSON)',type='json')
        if u and st.button('Restore and replace current data'):
            try:
                raw=json.load(u);rr=[record(r['platform'],r['day'],r['days'],r['basis'],r['kind'],r['title'],r['category'],{f:'' if r.get(f) is None else r[f] for f in FIELDS}) for r in raw['records']];gg=[dict(target=int(g['target']),months=int(g['months'])) for g in raw.get('goals',[])];assert all(g['target']>0 and g['months']>0 for g in gg);s.records=rr;s.goals=gg;st.success('Backup restored.')
            except Exception:st.error('This backup could not be read.')
        st.caption('Session only. Save a backup before leaving.');return
    rows=demo() if s.example else s.records
    if not rows and page in ['My Dashboard','What Should I Post?']:
        st.title('Your results start here');st.button('Add my numbers',on_click=go,args=('My Stats',False));st.button('Try an example',on_click=go,args=(page,True));return
    r={f:None for f in FIELDS};hist=[];posts=[];basis='Views'
    if rows:
        a,b,c=st.columns(3);platform=a.selectbox('Platform',sorted({x['platform'] for x in rows}));subset=[x for x in rows if x['platform']==platform];basis=b.selectbox('Measure',sorted({x['basis'] for x in subset}));subset=[x for x in subset if x['basis']==basis];days=c.selectbox('Reporting days',sorted({x['days'] for x in subset}));subset=[x for x in subset if x['days']==days];hist=sorted([x for x in subset if x['kind']=='Account'],key=lambda x:x['day']);posts=[x for x in subset if x['kind']=='Post'];r=(hist or posts)[-1]
    er=rate(r['Interactions'],r['Views']);fr=rate(r['New followers'],r['Views'])
    if page=='My Dashboard':
        st.title('My Dashboard');st.caption('Latest account entry' if hist else 'Latest individual post');st.write('Here’s what your numbers mean.')
        for c,f in zip(st.columns(4),['Views','Interactions','New followers','Revenue']):c.metric(basis if f=='Views' else f,fmt(r[f]))
        if er is not None:st.info(f'You received {er:.1f} interactions for every 100 {basis.lower()}. This measures actions, not unique people.')
        if hist:
            z=pd.DataFrame(hist);m=st.selectbox('What would you like to compare?',[f for f in FIELDS if z[f].notna().any()]);st.plotly_chart(px.line(z,x='day',y=m,markers=True,color_discrete_sequence=[PURPLE]),use_container_width=True);st.caption('Each point is a saved reporting period. Compare equal, preferably non-overlapping periods.')
        a,b=st.columns(2)
        mix={f:r[f] for f in ['Likes','Comments','Shares','Saves'] if r[f] is not None}
        with a:
            st.subheader('How people respond')
            if sum(mix.values())>0:st.plotly_chart(px.pie(names=list(mix),values=list(mix.values()),hole=.6),use_container_width=True);st.caption('Shows the mix of recorded actions.')
            else:st.info('Add likes, comments, shares or saves to see this chart.')
        with b:
            st.subheader('Are views paying off?');rates={f:rate(r[f],r['Views']) for f in ['Interactions','New followers','Profile visits','Sales']};rates={k:v for k,v in rates.items() if v is not None}
            if rates:st.plotly_chart(px.bar(x=list(rates),y=list(rates.values()),labels={'x':'Action','y':f'Actions per 100 {basis.lower()}'},color_discrete_sequence=[PURPLE]),use_container_width=True);st.caption('More views do not automatically mean more sales or followers.')
            else:st.info('Add visibility and action counts.')
        if len(hist)>1:
            p=hist[-2];old=rate(p['Interactions'],p['Views'])
            if r['Views'] is not None and p['Views'] is not None and r['Views']>p['Views'] and er is not None and old is not None and er<old:st.warning('Your visibility grew, but interactions per view fell. Try a stronger opening or a question in your next posts.')
        st.button('Show me what to post',on_click=go,args=('What Should I Post?',));st.download_button('Download my results',pd.DataFrame(rows).to_csv(index=False),'results.csv')
    elif page=='Plan My Growth':
        st.title('Plan My Growth');st.write('Explore what could happen if your numbers improve.')
        v=st.number_input('Monthly views or impressions',min_value=0.0,value=float((r['Views'] or 0)*30/r.get('days',30)));g=st.slider('What if my monthly visibility changes by (%)?',-30,100,20);f=st.number_input('New follows per 100 views or impressions',min_value=0.0,value=float(fr or 0));n=st.select_slider('How far ahead?',[1,2,3],value=3,format_func=lambda x:f'{x*30} days');vals=[v*(1+g/100)**i for i in range(n+1)];st.plotly_chart(px.line(x=list(range(n+1)),y=vals,markers=True,labels={'x':'Month','y':'Monthly visibility'},color_discrete_sequence=[PURPLE]),use_container_width=True);st.metric('Potential new followers',fmt(scenario(v,g,n,f)));st.caption('Assumes the chosen rates continue. Gross follows, not net growth. Missing rates default to zero for this adjustable scenario only.')
        st.subheader('Set a follower goal');current=st.number_input('Current followers',min_value=0,value=int(r['Followers'] or 0));target=st.number_input('Goal followers',min_value=1,value=max(1000,current+100));months=st.number_input('Months to reach goal',min_value=1,value=3);st.progress(float(min(1,current/target)));st.metric('Net followers needed each month',fmt(math.ceil(max(0,target-current)/months)));st.caption('Net means new follows minus unfollows.')
        if not s.example:
            if st.button('Save goal'):s.goals.append(dict(target=target,months=months));st.success('Goal saved for this session.')
            for i,goal in enumerate(s.goals):
                st.write(f'Goal: {goal["target"]:,} followers in {goal["months"]} months');st.progress(float(min(1,current/goal['target'])))
                if st.button('Remove goal',key=f'goal{i}'):s.goals.pop(i);st.rerun()
    elif page=='Potential Earnings':
        st.title('How much could I earn?');st.caption('Use your own assumptions. These are not platform payment rates.')
        v=st.number_input('Monthly views',min_value=0.0,value=float((r['Views'] or 0)*30/r.get('days',30)) if basis=='Views' else 0.0);eligible=st.slider('Percent of views eligible for payment',0,100,50);rpm=st.number_input('Payment per 1,000 eligible views ($)',min_value=0.0,value=0.0);click=st.slider('Percent of views leading to a click',0.0,100.0,2.0);purchase=st.slider('Percent of clicks leading to a sale',0.0,100.0,3.0);order=st.number_input('Average sale ($)',min_value=0.0,value=25.0);a,b=earnings(v,eligible,rpm,click,purchase,order);st.metric('Possible ad revenue',f'${a:,.2f}');st.metric('Possible sales revenue',f'${b:,.2f}');st.metric('Combined possible revenue',f'${a+b:,.2f}');st.caption('Before costs, taxes and fees. Views alone do not guarantee payment.')
        if r['Revenue'] is not None and r['Expenses'] is not None:st.metric('Reported profit',f'${r["Revenue"]-r["Expenses"]:,.2f}')
    else:
        st.title('What Should I Post?');st.write('Try small experiments and measure what changes.')
        if er is not None:st.info(f'Your latest entry has {er:.1f} interactions per 100 {basis.lower()}. Try asking a question and compare the next result.')
        if fr is not None:st.write(f'You recorded {fr:.2f} new follows per 100 {basis.lower()}. Test a clearer reason to follow your account.')
        z=pd.DataFrame([dict(title=p['title'],category=p['category'],visibility=p['Views'],response=rate(p['Interactions'],p['Views'])) for p in posts]).dropna() if posts else pd.DataFrame()
        if len(z)>=2:
            fig=px.scatter(z,x='visibility',y='response',hover_name='title',color='category',labels={'visibility':basis,'response':'Interactions per 100'});fig.add_vline(x=z.visibility.median(),line_dash='dot');fig.add_hline(y=z.response.median(),line_dash='dot');st.plotly_chart(fig,use_container_width=True);st.caption('Top right: strong visibility and response. Top left: strong response but less visibility. Lines show your own typical results, not industry standards.');best=z.loc[z.response.idxmax()];st.success(f'Try another {best.category.lower()} post: {best.title} had the highest recorded response rate. One result is not proof.');st.dataframe(z.groupby('category').response.agg(['mean','count']),use_container_width=True)
        else:st.info('Add at least two individual posts with views and interactions for content comparisons.')
        st.subheader('A simple weekly plan');st.write('Monday: test a useful tip. Wednesday: ask a question. Friday: try a shareable post. Sunday: review your results.');st.caption('Suggested experiment, not an AI-generated or guaranteed strategy.')
if __name__=='__main__':main()
