import json,csv,gzip,hashlib,collections
from pathlib import Path
if not __debug__:raise RuntimeError('assertions required')
here=Path(__file__).resolve().parent
def load(k):return json.loads((here/k).read_bytes())
def rows(k):return list(csv.DictReader(gzip.open(here/k,'rt')))
e=json.loads(gzip.decompress((here/'../../U1_FUTURE_STATE_CLOSURE/coexisting_branch_condition/run200/events.json.gz').read_bytes()))
g=[[r[k] for k in ('tick','producer','uid','relation_tick','destination','source','stride')] for r in e['delivery_events'] if r['kind']=='grant']
assert len(g)==6 and g==load('roles.json')['grants']==load('blind.json')['grants']
c=load('blind.json')['counts']
assert c==dict(rows=53660,different_from_clean=1132,pre_errors=0,post_errors=0),c
assert hashlib.sha256((here/'root.json').read_bytes()).hexdigest()==load('journal.json')['root']
ctrl,first,last=map(rows,['contrast.csv.gz','history.csv.gz','roles.csv.gz'])
assert len(ctrl)==1132 and len(first)==len(last)==12223
a={x['index']:x for x in ctrl}
spread=collections.Counter()
for x,y in zip(first,last,strict=True):
    assert x['row']==y['row'] and y['predicted_ptr']==y['observed_ptr'] and y['actual_pc']==y['expected_pc'] and y['material_match']=='1'
    if y['fill_hit']=='1':
        r=a.get(y['row'])
        spread[y['uid'],int(r is not None),int(x['fill_hit'])]+=1
        if r:assert r['lost_fill']=='1'
assert sum(spread.values())==1290 and sum(n for (_,lost,_),n in spread.items() if lost)==453
assert sum(n for (_,lost,h),n in spread.items() if lost and h)==273
print('verified',sorted(spread.items()))
