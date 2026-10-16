"""Presentation preferences and a small, prerequisite-aware next-step list."""
from core.learning import connect, lessons
LEVELS = {'beginner': 'Finding my feet', 'intermediate': 'Building confidence', 'pro': 'Working professionally'}
THEMES = ('system', 'light', 'dark')
def setting(database, key, value=None):
    with connect(database) as db:
        if value is not None:
            db.execute('INSERT INTO preferences VALUES (?, ?) ON CONFLICT(key) DO UPDATE SET value=excluded.value', (key,value))
        row=db.execute('SELECT value FROM preferences WHERE key=?',(key,)).fetchone()
    return row[0] if row else {'level':'auto','theme':'system'}.get(key,'')
def study_routes():
    from pathlib import Path
    import json
    return json.loads((Path(__file__).resolve().parents[1]/'data/current-study.json').read_text())

def recommend(records, selected, limit=3, focus=None):
    content=lessons()
    lane=study_routes().get(focus,{})
    if lane:
        lookup={x['id']:x for x in content}
        focused=[lookup[id] for id in lane['concepts'] if records.get(id,0)<5]
        focused.sort(key=lambda x:not (0<records.get(x['id'],0)<5))
        return [dict(x,reason='Pick up where you left off' if records.get(x['id'],0) else 'Your focused practice route') for x in focused[:limit]]
    eligible=[x for x in content if records.get(x['id'],0)<5 and (records.get(x['id'],0)>0 or all(records.get(k,0)>=5 for k in x.get('prerequisites',[])))]
    eligible.sort(key=lambda x:(not (0<records.get(x['id'],0)<5), x['path']!=selected))
    return [dict(x, reason='Pick up where you left off' if records.get(x['id'],0) else 'Your chosen direction' if x['path']==selected else 'Build a useful foundation') for x in eligible[:limit]]
def experience(database):
    choice=setting(database,'level')
    if choice in LEVELS:return choice
    from core.learning import progress
    records=progress(database)
    known={x['id'] for x in lessons()}
    completed=sum(stage==5 for concept,stage in records.items() if concept in known)
    fraction=completed/len(known) if known else 0
    return 'pro' if fraction>=.65 else 'intermediate' if fraction>=.25 else 'beginner'

def adapted(item,level):
    result=dict(item)
    result.update(item.get('voices',{}).get(level,{}))
    return result
