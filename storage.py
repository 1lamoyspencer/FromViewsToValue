import json
from analytics import PLATFORMS, METRICS, number

def fresh(): return dict(version=1,platform='Instagram',periods=[],posts=[],goals=[],actions={})
def dump(data): return json.dumps(data,allow_nan=False,indent=2)
def load(raw):
    if len(raw)>5_000_000: raise ValueError('File is too large.')
    d=json.loads(raw)
    if not isinstance(d,dict) or d.get('version')!=1 or d.get('platform') not in PLATFORMS: raise ValueError('Not a supported save file.')
    for k in ['periods','posts','goals']:
        if not isinstance(d.get(k),list) or any(not isinstance(x,dict) for x in d[k]): raise ValueError('Invalid '+k)
    if not isinstance(d.get('actions'),dict) or any(not isinstance(x,dict) for x in d['actions'].values()): raise ValueError('Invalid actions')
    for row in d['periods']+d['posts']:
        for k in METRICS+['start','end']:
            if row.get(k) is not None and number(row[k]) is None: raise ValueError('Invalid metric '+k)
    for g in d['goals']:
        if number(g.get('target')) is None or number(g['target'])<=0 or g.get('metric') not in ['followers','gained','interactions','comments','shares','saves']: raise ValueError('Invalid goal')
    from datetime import date
    for r in d['periods']:
        if date.fromisoformat(r['from'])>date.fromisoformat(r['to']): raise ValueError('Invalid period')
    for r in d['posts']:
        if not isinstance(r.get('title'),str): raise ValueError('Invalid post title')
    for a in d['actions'].values():
        if a.get('status') not in ['Planned','In progress','Completed'] or not isinstance(a.get('action'),str): raise ValueError('Invalid action')
    for r in d['periods']+d['posts']:
        for k in METRICS+['start','end']:
            if r.get(k) is not None: r[k]=number(r[k])
    for g in d['goals']: g['target']=number(g['target'])
    dump(d)
    return d
