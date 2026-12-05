import streamlit as st
import pandas as pd
from datetime import date
from uuid import uuid4
import json
st.set_page_config(page_title='From Views to Value',page_icon='📊',layout='wide')
st.title('From Views to Value')
st.caption('Your content. Your numbers. Your next move.')
for k,v in {'posts':[], 'profile':{}, 'plans':[]}.items():
    if k not in st.session_state: st.session_state[k]=v
s=st.session_state
with st.sidebar:
    st.header('Creator workspace')
    page=st.radio('Navigate',['Creator profile','Record content','Analytics','Strategy','Content planner','Workspace backup'])
    st.caption('Data stays in this browser session. Save a workspace backup before closing.')
    if s.profile: st.write(s.profile.get('niche',''), '·',s.profile.get('goal',''))
metrics=['Views','Likes','Comments','Shares','Saves','New followers','Clicks','Sales']
formats=['Short video','Long video','Photo','Carousel','Story','Text','Live','Other']
platforms=['Instagram','TikTok','YouTube','Facebook','LinkedIn','X','Pinterest','Other']
goals=['Engagement','Follower growth','Sales','Traffic','Awareness']
def choose(options,value): return options.index(value) if value in options else 0
def ratio(a,b): return 100*a/b if b else None
def fmt(x): return 'N/A' if x is None or pd.isna(x) else f'{x:.2f}%'
def frame():
    d=pd.DataFrame(s.posts)
    if d.empty:return d
    for metric in metrics:
        d[metric]=pd.to_numeric(d[metric],errors='coerce')
    d['Interactions']=d[['Likes','Comments','Shares','Saves']].sum(axis=1,min_count=4)
    for name,num in [('Engagement','Interactions'),('Follower conversion','New followers'),('Click rate','Clicks'),('Sales per view','Sales')]:
        d[name]=d[num].div(d.Views.where(d.Views>0))*100
    return d
if page=='Creator profile':
    st.header('Tell us about your content')
    p=s.profile
    with st.form('creator_profile_form'):
        niche=st.text_input('Content niche (any niche)',p.get('niche',''))
        audience=st.text_input('Target audience',p.get('audience',''))
        platform=st.selectbox('Main platform',platforms,index=choose(platforms,p.get('platform')))
        goal=st.selectbox('Primary goal',goals,index=choose(goals,p.get('goal')))
        followers=st.number_input('Current followers',min_value=0,value=p.get('followers',0))
        frequency=st.number_input('Target posts per week',min_value=1,value=p.get('frequency',3))
        if st.form_submit_button('Save profile'):
            if not niche.strip():st.error('Enter your niche.')
            else:
                s.profile=dict(niche=niche,audience=audience,platform=platform,goal=goal,followers=followers,frequency=frequency);st.success('Profile saved.')
elif page=='Record content':
    st.header('Record your post performance')
    st.caption('Enter cumulative statistics for each post at a comparable age, such as seven days after posting. Leave unavailable metrics blank; zero means measured zero.')
    options=['New post']+[p['id'] for p in s.posts]
    lookup={p['id']:p for p in s.posts}
    selected=st.selectbox('Add or edit',options,format_func=lambda x: 'New post' if x=='New post' else lookup[x]['Title']+' · '+lookup[x]['Date'])
    p=lookup.get(selected,{})
    with st.form('post'+selected):
        title=st.text_input('Post title',p.get('Title',''))
        topic=st.text_input('Topic or content category',p.get('Topic',''))
        a,b,c=st.columns(3)
        platform=a.selectbox('Platform',platforms,index=choose(platforms,p.get('Platform',s.profile.get('platform'))))
        form=b.selectbox('Format',formats,index=choose(formats,p.get('Format')))
        day=c.date_input('Publication date',date.fromisoformat(p.get('Date',date.today().isoformat())))
        hour=st.selectbox('Posting hour (local time)',list(range(24)),index=p.get('Hour',12),format_func=lambda x:f'{x:02}:00')
        cols=st.columns(4); values={}
        for i,m in enumerate(metrics):values[m]=cols[i%4].number_input(m,min_value=0,value=p.get(m),step=1,key=selected+m)
        if st.form_submit_button('Save post'):
            if not title.strip() or not topic.strip() or values['Views'] is None:st.error('Enter title, topic and views.')
            else:
                record=dict(id=p.get('id',str(uuid4())),Title=title,Topic=topic,Platform=platform,Format=form,Date=day.isoformat(),Hour=hour,**values)
                s.posts=[x for x in s.posts if x['id']!=record['id']]+[record];st.success('Post saved.');st.rerun()
    if selected!='New post' and st.checkbox('Confirm deletion') and st.button('Delete post'):
        s.posts=[x for x in s.posts if x['id']!=selected];st.rerun()
    if s.posts:st.dataframe(frame().drop(columns='id'),hide_index=True)
elif page in ['Analytics','Strategy']:
    d=frame()
    if d.empty:st.info('Record your first post to unlock personal analytics. No example data is used.')
    else:
        a,b=st.columns(2)
        ps=a.multiselect('Platforms',sorted(d.Platform.unique()),default=sorted(d.Platform.unique()))
        fs=b.multiselect('Formats',sorted(d.Format.unique()),default=sorted(d.Format.unique()))
        d=d[d.Platform.isin(ps)&d.Format.isin(fs)]
        if d.empty:st.warning('No posts match these filters.');st.stop()
        goal=st.selectbox('Evaluate against goal',goals,index=choose(goals,s.profile.get('goal')))
        target={'Engagement':'Engagement','Follower growth':'Follower conversion','Sales':'Sales per view','Traffic':'Click rate','Awareness':'Views'}[goal]
        if page=='Analytics':
            st.header('Your performance overview')
            cols=st.columns(4);cols[0].metric('Posts',len(d));cols[1].metric('Total views',f'{d.Views.sum():,}')
            for col,label,num in [(cols[2],'Engagement per view','Interactions'),(cols[3],'Follower conversion','New followers')]:
                valid=d.dropna(subset=[num]);col.metric(label,fmt(ratio(valid[num].sum(),valid.Views.sum())))
            st.caption('Engagement = likes + comments + shares + saves divided by views. Rates use only posts with the required metrics. Views are not unique people.')
            st.subheader('Performance by publication date');st.line_chart(d.groupby('Date').Views.sum())
            a,b=st.columns(2)
            for col,group in [(a,'Format'),(b,'Topic')]:
                col.subheader('Average '+target.lower()+' by '+group.lower());col.bar_chart(d.groupby(group)[target].mean().dropna())
            st.subheader('Interaction breakdown');st.bar_chart(d[['Likes','Comments','Shares','Saves']].sum(min_count=1).dropna())
            st.subheader('Post comparison');st.dataframe(d.sort_values(target,ascending=False).drop(columns='id'),hide_index=True)
        else:
            st.header('Your next content strategy')
            st.write('Niche:',s.profile.get('niche','Not set'),' | Audience:',s.profile.get('audience','Not set'))
            valid=d.dropna(subset=[target]);
            if valid.empty:st.warning('Enter the metrics needed for this goal to receive evidence-based recommendations.')
            else:
                best=valid.sort_values(target,ascending=False).iloc[0]
                st.success(f"Your highest observed {target.lower()} is from '{best.Title}' ({best.Format}, {best.Topic}): {best[target]:.2f}"+('%' if target!='Views' else ' views'))
                st.write(f"Test another {best.Format.lower()} about {best.Topic} for your {s.profile.get('audience') or 'target audience'}. Change one element, such as the opening hook, and compare {target.lower()}.")
                for group in ['Format','Topic','Hour']:
                    stats=valid.groupby(group)[target].agg(['mean','count']);eligible=stats[stats['count']>=2]
                    if len(eligible)>=2:
                        winner=eligible['mean'].idxmax();st.write(f'Among groups with at least two posts, {group.lower()} {winner} has the highest average {target.lower()}. Test it again before changing your schedule.')
                if len(valid)<5:st.warning('Small sample: collect more comparable posts before drawing conclusions.')
            tips={'Engagement':'Ask a specific question or create a useful reference worth saving.','Follower growth':'Test a clear reason to follow and a recurring series.','Sales':'Test a product demonstration and clear purchase instructions.','Traffic':'Test a specific link call to action and track clicks.','Awareness':'Test a clear opening hook and shareable topic.'}
            st.subheader('Next experiment');st.write(tips[goal]);st.write(f"Adapt this experiment to {s.profile.get('niche') or 'your niche'}. Compare posts on the same platform at the same age.")
            st.caption('Recommendations are rule-based experiments, not causal findings or industry benchmarks.')
elif page=='Content planner':
    st.header('Plan your next experiment')
    with st.form('plan'):
        day=st.date_input('Planned date');idea=st.text_input('Content idea');hook=st.text_input('Opening hook');cta=st.text_input('Call to action');metric=st.selectbox('Success metric',metrics)
        if st.form_submit_button('Add plan'):
            if idea.strip():s.plans.append(dict(Date=str(day),Idea=idea,Hook=hook,CTA=cta,Metric=metric));st.success('Plan added.')
            else:st.error('Enter an idea.')
    for i,p in enumerate(s.plans):
        with st.expander(p['Date']+' · '+p['Idea']):
            st.write(p)
            if st.button('Remove plan',key=f'plan{i}'):s.plans.pop(i);st.rerun()
else:
    st.header('Save your workspace')
    st.download_button('Download workspace backup',json.dumps({'profile':s.profile,'posts':s.posts,'plans':s.plans},indent=2),'creator_workspace.json','application/json')
    st.caption('Optional backup of your own manually entered information. No external analytics files are required.')
    f=st.file_uploader('Restore your own workspace backup',type=['json'])
    if f and st.button('Restore workspace (replaces current data)'):
        try:
            obj=json.load(f);assert isinstance(obj['profile'],dict) and isinstance(obj['posts'],list) and isinstance(obj['plans'],list)
            for p in obj['posts']:
                assert all(k in p for k in ['id','Title','Topic','Platform','Format','Date','Hour']+metrics)
                assert p['Views'] is not None and all(p[m] is None or (type(p[m]) is int and p[m]>=0) for m in metrics)
                date.fromisoformat(p['Date']);assert 0<=p['Hour']<24
            for p in obj['plans']:assert all(k in p for k in ['Date','Idea','Hook','CTA','Metric'])
            s.profile=obj['profile'];s.posts=obj['posts'];s.plans=obj['plans'];st.success('Restored.')
        except Exception:st.error('Invalid workspace backup.')
