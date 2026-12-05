import math
import pandas as pd
METRICS=['views','impressions','likes','comments','shares','saves','gained','visits','watch_minutes']
PLATFORMS=['Instagram','TikTok','Facebook','YouTube']
def number(v):
    try:
        x=float(v)
        return x if math.isfinite(x) and x>=0 else None
    except (TypeError,ValueError): return None
def ratio(a,b,scale=100):
    return a/b*scale if a is not None and b is not None and b>0 else None
def change(a,b):
    return ratio(a-b,b) if a is not None and b is not None else None
def interactions(r):
    vals=[number(r.get(k)) for k in ['likes','comments','shares','saves']]
    return sum(v for v in vals if v is not None) if any(v is not None for v in vals) else None
def load_demo():
    from pathlib import Path
    d=pd.read_csv(Path(__file__).parent/'data/demo_data.csv')
    return d.rename(columns={'Impressions':'impressions','Likes':'likes','Comments':'comments','Shares':'shares','Saves':'saves','Follows':'gained','Profile Visits':'visits','Caption':'caption','Hashtags':'hashtags'}).assign(title=['Post '+str(i+1) for i in range(len(d))])
def posts_frame(rows):
    d=pd.DataFrame(rows)
    for k in METRICS:
        d[k]=pd.to_numeric(d[k],errors='coerce') if k in d else float('nan')
    d['interactions']=d[['likes','comments','shares','saves']].sum(axis=1,min_count=1)
    for exposure in ['views','impressions']:
        d['gains_per_1000_'+exposure]=d.gained.div(d[exposure].where(d[exposure]>0))*1000
    return d
def totals(d,k):
    return float(d[k].sum(min_count=1)) if k in d and d[k].notna().any() else None
def compare(d,group,metric):
    if group not in d or metric not in d: return pd.DataFrame()
    x=d.dropna(subset=[group,metric]); x=x[x[group].astype(str).str.strip()!='']
    return x.groupby(group)[metric].agg(['mean','count']).sort_values('mean',ascending=False).reset_index()
