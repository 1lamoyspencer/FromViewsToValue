import streamlit as st
import pandas as pd
from datetime import date
import json

st.set_page_config(page_title='From Views to Value', page_icon='✨', layout='wide')
METRICS=['Views','Likes','Comments','Shares','Saves','New followers','Clicks','Sales']
FORMATS=['Short video','Long video','Photo','Carousel','Story','Text','Live','Other']
PLATFORMS=['Instagram','TikTok','YouTube','Facebook','LinkedIn','Pinterest','X','Other']
GOALS={'Grow my audience':'New followers','Get more interactions':'Interactions','Get more views':'Views','Get more website visits':'Clicks','Make more sales':'Sales'}
for k,v in {'creator':{},'records':[],'overview':{},'schedule':[]}.items():
    if k not in st.session_state: st.session_state[k]=v
s=st.session_state
st.title('From Views to Value')
st.caption('Understand your content. Know what to try next.')
with st.sidebar:
    st.header('Your creator space')
    page=st.radio('Go to',['Home','Add numbers','Insights','Content ideas','Planner','Settings'],label_visibility='collapsed')
    st.caption('Your information stays in this session. Download a backup in Settings before leaving.')
    if s.creator: st.write(s.creator.get('niche',''))

def profile():
    p=s.creator
    with st.form('creator_settings_form'):
        niche=st.text_input('What do you create content about?',p.get('niche',''),placeholder='e.g. cooking, gaming, fashion, gardening')
        audience=st.text_input('Who do you create for? (optional)',p.get('audience',''))
        platform=st.selectbox('Main platform',PLATFORMS,index=PLATFORMS.index(p.get('platform','Instagram')))
        goal=st.selectbox('What matters most to you?',list(GOALS),index=list(GOALS).index(p.get('goal','Grow my audience')))
        if st.form_submit_button('Save my preferences'):
            s.creator=dict(niche=niche.strip(),audience=audience.strip(),platform=platform,goal=goal);st.success('Preferences saved.')

def frame():
    d=pd.DataFrame(s.records,columns=['Post','Topic','Format','Date','Platform']+METRICS)
    for m in METRICS: d[m]=pd.to_numeric(d[m],errors='coerce')
    d['Interactions']=d[['Likes','Comments','Shares','Saves']].sum(axis=1,min_count=4)
    return d

def number(x): return 'Not entered' if x is None or pd.isna(x) else f'{x:,.0f}'
def totals(d): return {m:d[m].sum(min_count=1) for m in METRICS+['Interactions']}
def overview_values():
    t=s.overview.get('numbers',{}).copy()
    a=[t.get(m) for m in ['Likes','Comments','Shares','Saves']]
    t['Interactions']=sum(a) if all(x is not None for x in a) else None
    return t

def coach(t):
    goal=s.creator.get('goal','Grow my audience'); m=GOALS[goal]; v=t.get('Views'); n=t.get(m)
    if n is None or pd.isna(n): st.info(f'Add your {m.lower()} to see how your content supports your goal.')
    elif m=='Views': st.write(f'Your recorded content received {number(n)} views. Test a new opening hook and compare views over the same length of time.')
    elif v is not None and not pd.isna(v) and v>0:
        st.write(f'For every 100 recorded views, you recorded {100*n/v:.2f} {m.lower()}. Use this as your own starting point, not an industry benchmark.')
    else: st.write(f'You recorded {number(n)} {m.lower()}. Add views to understand the result in context.')
    tips={'New followers':'Give viewers a specific reason to follow, such as a recurring series.','Interactions':'Ask a specific question or make a useful guide worth saving.','Views':'Try a clear opening hook that tells viewers what they will learn.','Clicks':'Tell viewers exactly what they will find when they visit your link.','Sales':'Show the product benefit and make the purchase instructions clear.'}
    st.markdown('**Try this next**');st.write(tips[m]);st.caption('Suggested experiment, not a guarantee or a diagnosis of why your content performed this way.')

def cards(t):
    for col,m in zip(st.columns(4),['Views','New followers','Interactions','Sales']): col.metric(m,number(t.get(m)))

if page=='Home':
    st.header('How is your content doing?')
    if not s.creator:
        with st.expander('Personalize your dashboard',expanded=True): profile()
    d=frame()
    if d.empty and not s.overview:
        st.info('Start with your weekly or monthly numbers in Add numbers. You do not need to enter every post.')
    else:
        choices=(['Account overview'] if s.overview else [])+(['Recorded posts'] if not d.empty else [])
        source=st.radio('Show numbers from',choices,horizontal=True,key='home_source')
        t=overview_values() if source=='Account overview' else totals(d)
        st.caption(s.overview.get('period','') if source=='Account overview' else f'{len(d)} recorded posts; totals may include repeat viewers.')
        cards(t);st.subheader('What this means for you');coach(t)
        if source=='Recorded posts': st.subheader('Views by post date');st.line_chart(d.groupby('Date')['Views'].sum(min_count=1))
        else:
            vals={m:t.get(m) for m in ['Likes','Comments','Shares','Saves'] if t.get(m) is not None}
            if vals: st.bar_chart(pd.Series(vals,name='Interactions'))
elif page=='Add numbers':
    st.header('Add your numbers')
    mode=st.radio('How would you like to enter your information?',['Quick overview','Multiple posts','Single post'],horizontal=True)
    st.caption('Only enter numbers you know. Blank means unavailable; zero means you measured zero.')
    if mode=='Quick overview':
        st.write('Copy the totals from your social media account for a week or month. No individual posts needed.')
        old=s.overview.get('numbers',{})
        with st.form('quick_totals_form'):
            period=st.text_input('Time period',s.overview.get('period','This week'))
            cols=st.columns(2); vals={m:cols[i%2].number_input(m,min_value=0,value=old.get(m),step=1) for i,m in enumerate(METRICS)}
            if st.form_submit_button('Save overview'):
                if all(v is None for v in vals.values()): st.warning('Enter at least one number.')
                else: s.overview={'period':period,'numbers':vals};st.success('Saved! Your Home page and Insights are updated.');coach(overview_values())
    else:
        platform=st.selectbox('Platform',PLATFORMS,index=PLATFORMS.index(s.creator.get('platform','Instagram')))
        st.caption('Use posts measured at a similar age, for example seven days after publishing.')
        if mode=='Multiple posts':
            st.write('Add or paste several rows at once. Only a post name is required. Add the numbers you have.')
            cols=['Post','Topic','Format','Date']+METRICS
            existing=[{k:r.get(k) for k in cols} for r in s.records if r['Platform']==platform]
            base=pd.DataFrame(existing or [{'Post':'','Topic':'','Format':None,'Date':None,**{m:None for m in METRICS}} for _ in range(3)],columns=cols)
            base['Date']=pd.to_datetime(base['Date']).dt.date
            for m in METRICS: base[m]=pd.to_numeric(base[m],errors='coerce').astype('float64')
            with st.form('bulk_posts_form_'+platform):
                edited=st.data_editor(base,num_rows='dynamic',hide_index=True,use_container_width=True,column_config={'Format':st.column_config.SelectboxColumn(options=FORMATS),'Date':st.column_config.DateColumn(),**{m:st.column_config.NumberColumn(min_value=0,step=1,format='%d') for m in METRICS}},key='bulk_editor_'+platform)
                if st.form_submit_button('Save table (replaces posts for this platform)'):
                    rows=[];bad=False
                    for _,r in edited.iterrows():
                        if pd.isna(r['Post']) or not str(r['Post']).strip():
                            if any(pd.notna(r[m]) for m in METRICS): bad=True
                            continue
                        if any(pd.notna(r[m]) and (r[m]<0 or r[m]%1!=0) for m in METRICS): bad=True;continue
                        rows.append({'Post':str(r['Post']).strip(),'Topic':str(r['Topic']) if pd.notna(r['Topic']) and str(r['Topic']).strip() else 'Unspecified','Format':r['Format'] if pd.notna(r['Format']) else 'Other','Date':str(r['Date']) if pd.notna(r['Date']) else 'Unknown','Platform':platform,**{m:int(r[m]) if pd.notna(r[m]) else None for m in METRICS}})
                    if bad: st.error('Give each filled row a post name and use whole, nonnegative numbers.')
                    else: s.records=[r for r in s.records if r['Platform']!=platform]+rows;st.success(f'Saved {len(rows)} posts for {platform}.')
        else:
            with st.form('single_post_form',clear_on_submit=True):
                name=st.text_input('Post name');topic=st.text_input('Topic (optional)');a,b=st.columns(2);fmt=a.selectbox('Format',FORMATS);day=b.date_input('Posted on')
                cols=st.columns(2);vals={m:cols[i%2].number_input(m,min_value=0,value=None,step=1) for i,m in enumerate(METRICS)}
                if st.form_submit_button('Add post'):
                    if not name.strip():st.error('Enter a post name.')
                    else:s.records.append(dict(Post=name,Topic=topic or 'Unspecified',Format=fmt,Date=str(day),Platform=platform,**vals));st.success('Post added.')
elif page=='Insights':
    st.header('Find out what works')
    d=frame()
    if s.overview:
        with st.expander('Your account overview',expanded=d.empty):cards(overview_values());coach(overview_values())
    if d.empty:st.info('Add multiple posts to compare topics and formats. Account totals alone cannot tell which post performed best.')
    else:
        a,b=st.columns(2);p=a.selectbox('Platform',sorted(d.Platform.unique()));m=b.selectbox('Compare by',list(GOALS.values()),index=list(GOALS.values()).index(GOALS[s.creator.get('goal','Grow my audience')]))
        d=d[d.Platform==p];valid=d.dropna(subset=[m]);cards(totals(d))
        if valid.empty:st.info('Enter this metric to compare posts.')
        else:
            best=valid.loc[valid[m].idxmax()];st.write(f"Your highest recorded {m.lower()} came from **{best['Post']}** ({number(best[m])}).")
            if len(valid)<3:st.caption('You have only a few comparable posts. Treat this as an early observation.')
            for group in ['Format','Topic']:
                st.subheader(f'Average {m.lower()} by {group.lower()}');stats=valid.groupby(group)[m].agg(['mean','count']);st.bar_chart(stats['mean']);st.caption('Number of posts: '+', '.join(f'{k}: {v}' for k,v in stats['count'].items()))
            st.subheader('Your posts');st.dataframe(valid[['Post','Topic','Format',m]].sort_values(m,ascending=False),hide_index=True)
            coach(totals(d))
        st.caption('Compare posts at similar ages. Interaction totals require likes, comments, shares and saves; missing numbers are not treated as zero.')
elif page=='Content ideas':
    st.header('What should I post next?')
    niche=s.creator.get('niche') or 'your niche';aud=s.creator.get('audience') or 'your audience';goal=s.creator.get('goal','Grow my audience');m=GOALS[goal]
    d=frame();d=d[d.Platform==s.creator.get('platform','Instagram')].dropna(subset=[m]);topic=niche
    if not d.empty:
        best=d.loc[d[m].idxmax()];topic=best['Topic'] if best['Topic']!='Unspecified' else niche;st.write(f"Build on your post '{best['Post']}', which has your highest recorded {m.lower()} on your main platform.")
    else:st.caption('Starter ideas based on your preferences, not proven performance.')
    cta={'New followers':'Follow for the next part.','Interactions':'Tell me your experience or save this for later.','Views':'Share this with someone who needs it.','Clicks':'Visit the link for the full guide.','Sales':'See the product details and how to order.'}[m]
    for title,hook in [(f'3 things to know about {topic}',f'Here are three things I wish I knew about {topic}.'),(f'A behind-the-scenes look at {topic}',f'Here is what really goes into {topic}.'),(f'A common question about {topic}',f'If you have ever wondered about {topic}, start here.')]:
        with st.container(border=True):st.subheader(title);st.write('For: '+aud);st.write('Opening: '+hook);st.write('Call to action: '+cta)
    st.caption('Rule-based idea starters. Adapt them to your voice and test the results.')
elif page=='Planner':
    st.header('Plan your next posts')
    with st.form('planner_form',clear_on_submit=True):
        day=st.date_input('When?');idea=st.text_input('What will you post?');hook=st.text_input('Opening line (optional)');cta=st.text_input('What should viewers do? (optional)')
        if st.form_submit_button('Add to plan'):
            if idea.strip():s.schedule.append(dict(Date=str(day),Idea=idea,Opening=hook,Action=cta));st.success('Added.')
            else:st.warning('Enter an idea.')
    for i,p in enumerate(s.schedule):
        with st.expander(p['Date']+' · '+p['Idea']):
            st.write(p['Opening']);st.write(p['Action'])
            if st.button('Remove',key=f'remove_plan_{i}'):s.schedule.pop(i);st.rerun()
else:
    st.header('Your preferences');profile();st.subheader('Keep your information')
    st.download_button('Save workspace backup',json.dumps({k:s[k] for k in ['creator','records','overview','schedule']},indent=2),'creator_workspace.json','application/json')
    st.caption('Optional personal backup only. No CSV or analytics uploads are needed.')
    f=st.file_uploader('Restore a workspace backup',type=['json'])
    if f and st.button('Restore (replace current workspace)'):
        try:
            o=json.load(f);assert isinstance(o['creator'],dict) and isinstance(o['overview'],dict) and isinstance(o['records'],list) and isinstance(o['schedule'],list)
            p=o['creator'];assert p.get('platform','Instagram') in PLATFORMS and p.get('goal','Grow my audience') in GOALS
            for r in o['records']:
                assert all(k in r for k in ['Post','Topic','Format','Date','Platform']+METRICS) and r['Platform'] in PLATFORMS
                assert all(r[m] is None or (type(r[m]) is int and r[m]>=0) for m in METRICS)
            if o['overview']:assert isinstance(o['overview']['period'],str) and all(v is None or (type(v) is int and v>=0) for v in o['overview']['numbers'].values())
            for p in o['schedule']:assert all(isinstance(p[k],str) for k in ['Date','Idea','Opening','Action'])
            for k in ['creator','records','overview','schedule']:s[k]=o[k]
            st.success('Workspace restored.')
        except Exception:st.error('This is not a valid backup for this version.')
