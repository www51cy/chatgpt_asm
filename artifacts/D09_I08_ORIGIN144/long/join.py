"""Check counterfactual seam against the archived 4304-unit trajectory."""
import json,gzip,base64,hashlib
from pathlib import Path
if not __debug__: raise RuntimeError
def H(x):return hashlib.sha256(x).hexdigest()
def read(n):return gzip.open('../resident_history/'+n+'.gz')
def rows(path):return map(json.loads,gzip.open(path))
ctrl=next(x for x in rows('controls.jsonl.gz') if x['i']==48)
assert base64.b64decode(ctrl['image'])==read('removed-start.bin').read()
out={}
for arm in ('actual','removed'):
    cp=read(arm+'-start.bin').read();start=prev=H(cp)
    assert prev==ctrl['control' if arm=='removed' else 'actual']
    writes=0;filled=set();grants=[]
    for i,x in enumerate(map(json.loads,read(arm+'.jsonl')),49):
        b=base64.b64decode(x['state']);assert x['i']==i-1 and x['before']==prev and H(b)==x['after']
        q=x['q'];prev=H(b)
        if not q:continue
        if q.get('grant'):grants.append([i,q['grant']])
        if q['i']==1 and q['j']==2 and q['op']==2 and q['arg']%2==0 and q['v']!=3:
            writes+=1;filled.add(q['ptr'])
    assert i==4352 and read(arm+'-end.bin').read()==b
    out[arm]=dict(start=start,end=prev,writes=writes,addresses=len(filled),grants=grants)
print(json.dumps(out,indent=2))
