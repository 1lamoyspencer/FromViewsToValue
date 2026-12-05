from analytics import number,change,compare

def recommend(current,previous,d):
    out=[]
    def add(kind,title,why,action,measure): out.append(dict(kind=kind,title=title,why=why,action=action,measure=measure))
    for k,action in [('comments','Ask a specific question in your caption.'),('saves','Test a checklist or tutorial.'),('shares','Test useful or relatable content people may share.'),('gained','Test a clear reason to follow your account.')]:
        a,b=number(current.get(k)),number(previous.get(k)); delta=change(a,b)
        if delta is not None and delta<0: add('Improve',k.title()+' declined',f'{abs(delta):.1f}% below your previous comparable period.',action,'Compare '+k+' in the next equal-length period.')
        elif delta is not None and delta>0: add('Continue',k.title()+' increased',f'{delta:.1f}% above your previous comparable period.','Repeat one element of your recent approach.','Compare '+k+' in the next equal-length period.')
    for group in ['category','format']:
        c=compare(d,group,'gained')
        if len(c)>1:
            top=c.iloc[0]; add('Test','Explore '+str(top[group]),f'Highest observed average follower gains ({top["mean"]:.1f}, {top["count"]} posts).','Repeat one element in comparable posts.','Compare followers gained per post; consider exposure differences.')
    if len(d)>1 and d.gained.notna().any():
        top=d.loc[d.gained.idxmax()]; add('Test','Learn from '+str(top.get('title','your top post')),f'It gained {top.gained:,.0f} followers, the highest recorded count.','Review its caption or format and test one element.','Compare follower gains and gains per 1,000 impressions or views.')
    if not out: add('Test','Establish a baseline','There is not enough comparable history to diagnose changes.','Record another comparable period or several individual posts.','Track follower gains and interactions consistently.')
    return out
