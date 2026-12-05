from pathlib import Path
import pandas as pd
import streamlit as st
import plotly.express as px
st.set_page_config(page_title='From Views to Value',page_icon='📈',layout='wide')
st.title('From Views to Value')
st.caption('Understand your performance. Decide what to do next.')
metrics=['Impressions','Total Engagement','Profile Visits','Follows']
if 'posts' not in st.session_state: st.session_state.posts=[]
page=st.sidebar.radio('Explore',['Home','My Dashboard','My Stats','How to Use & Understand'])
if page=='Home':
    st.header('Getting views but not sure what they mean?')
    st.write('Discover which content works, where attention is being lost, and what to test next.')
    st.info('Get Started: open My Stats to enter your numbers, or My Dashboard to explore the Assignment 2 research example.')
    st.stop()
if page=='How to Use & Understand':
    st.header('How to use this dashboard')
    st.write('1. Enter individual posts from the same platform and comparable reporting periods. 2. Choose My Dashboard and your data source. 3. Compare posts and choose one suggested experiment. 4. Record results from comparable future posts.')
    for k,v in {'Impressions':'Times content appeared, not unique people.','Engagement':'Likes, comments, shares and saves combined.','Engagement rate':'Engagement actions divided by impressions, multiplied by 100.','Follows per 1,000 impressions':'New follows divided by impressions, multiplied by 1,000. This compares posts of different sizes.','Profile visits':'Visits to your profile attributed to a post.','Business value':'Follower growth and engagement are useful signals, but do not prove revenue or sales.'}.items():
        with st.expander(k): st.write(v)
    st.stop()
if page=='My Stats':
    st.header('Add your post statistics')
    st.caption('Use comparable Instagram post statistics. Leave unknown optional numbers blank.')
    with st.form('add'):
        title=st.text_input('Post name or caption',max_chars=500)
        v=st.number_input('Impressions',min_value=1,step=1)
        vals={m:st.text_input(m,help='Enter a whole number, or leave blank if unknown.') for m in metrics[1:]}
        if st.form_submit_button('Save post'):
            try:
                row={m:int(x.replace(',','')) if x.strip() else None for m,x in vals.items()}
                if any(x is not None and x<0 for x in row.values()):raise ValueError()
                st.session_state.posts.append(dict(row,Impressions=v,Caption=title or f'Post {len(st.session_state.posts)+1}',Hashtags=''))
                st.success('Saved. Open My Dashboard and select My posts.')
            except ValueError: st.error('Use nonnegative whole numbers.')
    if st.session_state.posts:
        st.dataframe(pd.DataFrame(st.session_state.posts),hide_index=True)
        st.download_button('Download my posts',pd.DataFrame(st.session_state.posts).to_csv(index=False),'my_posts.csv')
        if st.button('Remove last post'): st.session_state.posts.pop();st.rerun()
    st.caption('Your entries are stored for this session only. Download a copy before leaving.')
    st.stop()
source=st.radio('Choose your data',['Assignment 2 research example','My posts'],horizontal=True)
if source=='Assignment 2 research example':
    d=pd.read_csv(Path(__file__).with_name('research.csv'))
    st.caption('102 cleaned Instagram research records. These are not your personal results.')
else:
    d=pd.DataFrame(st.session_state.posts)
    if d.empty: st.info('Add a post in My Stats first.');st.stop()
    for m in metrics: d[m]=pd.to_numeric(d[m],errors='coerce')
d['Post']=[f'Post {i+1}' for i in range(len(d))]
d['Engagement rate']=d['Total Engagement']/d.Impressions*100
d['Follows per 1,000']=d.Follows/d.Impressions*1000
median=d.Impressions.median()
d['Visibility']=d.Impressions.apply(lambda x:'Higher impressions' if x>=median else 'Lower impressions')
a,b=st.columns(2)
with a: group=st.selectbox('Filter by visibility',['All posts','Higher impressions','Lower impressions'])
with b: query=st.text_input('Search captions or hashtags')
if group!='All posts':d=d[d.Visibility==group]
if query:d=d[(d.Caption.fillna('')+' '+d.Hashtags.fillna('')).str.contains(query,case=False,regex=False)]
if d.empty:st.warning('No matching posts. Clear the search or change the filter.');st.stop()
def total(m):
    return d[m].sum() if d[m].notna().all() else None
cols=st.columns(4)
for c,m in zip(cols,metrics):
    n=total(m);c.metric(m,f'{n:,.0f}' if n is not None else 'Incomplete')
st.caption('Totals cover selected posts. Impressions are appearances, not unique people.')
st.header('Understand your performance')
rank=st.selectbox('What matters most to you?',['Follows per 1,000','Engagement rate','Follows','Impressions'])
r=d.dropna(subset=[rank]).sort_values(rank,ascending=False)
if not r.empty:
    st.plotly_chart(px.bar(r.head(5),x=rank,y='Post',orientation='h',title='Top posts for your goal',color_discrete_sequence=['#7C3AED']).update_yaxes(autorange='reversed'),use_container_width=True)
    best=r.iloc[0];st.write(f"**What it means:** {best.Post} leads the selected posts on {rank.lower()} ({best[rank]:,.2f}).")
    st.write('**What to do:** Review its topic, opening and call to action. Test one element in your next comparable post; the ranking does not prove what caused success.')
    chosen=st.selectbox('Read a post caption',r.Post.tolist());st.write(str(r.loc[r.Post==chosen,'Caption'].iloc[0]))
else:st.info('Enter the relevant metric to compare posts.')
valid=d.dropna(subset=['Engagement rate'])
if not valid.empty:
    st.plotly_chart(px.scatter(valid,x='Impressions',y='Engagement rate',hover_name='Post',title='Do more impressions mean stronger engagement?',color_discrete_sequence=['#2563EB']),use_container_width=True)
    st.caption('A high position means more engagement actions per impression. A far-right position means more visibility.')
    if len(valid)>=2 and valid.Visibility.nunique()==2:
        g=valid.groupby('Visibility')['Engagement rate'].median()
        st.write(f"**What it means:** Typical engagement rate is {g['Higher impressions']:.2f}% for higher-impression posts and {g['Lower impressions']:.2f}% for lower-impression posts.")
        st.write('**What to do:** '+('Test wider distribution of lower-impression content that engages well.' if g['Lower impressions']>g['Higher impressions'] else 'Study higher-impression posts for content ideas to test.'))
    else:st.write('Add or select posts with different impression counts to compare visibility and engagement.')
f=d.dropna(subset=['Follows'])
if not f.empty:
    g=f.groupby('Visibility')[['Follows','Impressions']].sum();g['Follows per 1,000']=g.Follows/g.Impressions*1000
    st.plotly_chart(px.bar(g.reset_index(),x='Visibility',y='Follows per 1,000',title='Which visibility group turns attention into follows?',color_discrete_sequence=['#0D9488']),use_container_width=True)
    st.write('**What to do:** Test a clearer reason to follow on posts with weaker follower efficiency. Compare follows per 1,000 impressions afterward.')
st.header('Choose your next move')
if not r.empty:
    st.success(f'Use {r.iloc[0].Post} as inspiration for a controlled content experiment aligned with your selected goal.')
    st.write('Keep the topic or format comparable, change one element, and measure '+rank.lower()+' on your next posts. Repeat only if results support the change.')
    if rank!='Impressions':st.caption('More views alone do not establish business value. Sales and revenue are not measured here.')
if source.startswith('Assignment'):
    with st.expander('Assignment 2 research findings'):
        st.write('The original analysis found that impressions and total engagement were positively associated, while impressions and engagement rate were negatively associated. Profile visits and follows were positively associated. These are associations, not causal effects. The dataset has no sales or revenue measures.')
with st.expander('Explore selected posts'):
    st.dataframe(d[['Post','Caption']+metrics+['Engagement rate','Follows per 1,000']],hide_index=True)
