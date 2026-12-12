"""Read-only verification of completed §160, no machine steps."""
import collections,csv,gzip,hashlib,json
from pathlib import Path
P=Path(__file__).resolve().parent
R=P/'run160'; A=R/'candidate'
def load(f):
    with gzip.open(f,'rt') as h: return json.load(h)
def states(f):
    with gzip.open(f,'rt') as h: return dict(map(json.loads,h))
for line in (R/'SHA256SUMS').read_text().splitlines():
    h,n=line.split(); f=(R if n in ('preflight.json','start-delta.json') else A)/n
    b=f.read_bytes() if f.exists() else gzip.decompress(f.with_name(n+'.gz').read_bytes())
    assert hashlib.sha256(b).hexdigest()==h,n
s=states(A/'states.jsonl.gz'); e=load(A/'events.json.gz'); c=states(P.parent/'witnessed_writer_handoff/run159/candidate/states.jsonl.gz')
assert list(s)==list(range(22566,27217)); assert all(s[t]==v for t,v in c.items())
with gzip.open(A/'attempts.jsonl.gz','rt') as f:
    for t in s: assert json.loads(next(f))==['attempt',t] and json.loads(next(f))==['done',t]
    assert not f.read()
w=[x for x in e['trace'] if x['uid']==10 and x['pc']==3 and x['op']==2 and x['arg']%2==0]
a=[x for x in e['refusal_events'] if x['uid']==10]
assert len(w)==22 and all(x['child']==-1 for x in w)
assert len(a)==156 and all(x['occupancy']==3 for x in a)
assert [x['kind'] for x in e['capability_succession_events']]==['writer_receipt']
assert not any(x[0]=='ALLOC' and x[2]==10 for x in e['events'])
assert not any(x[0]=='BIRTH' and x[2]==10 for x in e['events'])
assert all(len(n[3])==92 for ns in s.values() for n in ns)
with (P/'actual160.csv').open('w',newline='') as f:
    wr=csv.writer(f);wr.writerow(['tick','event','uid','pc','ptr','reg','child','occupancy']);wr.writerows(sorted([[x['tick'],'native_WRITE',10,x['pc'],x['ptr'],x['reg'],x['child'],len(s[x['tick']])] for x in w]+[[x['tick'],'native_ALLOC_refusal',10,x['pc'],'','','',x['occupancy']] for x in a]))
with (P/'matrix160.csv').open('w',newline='') as f:
    wr=csv.writer(f);wr.writerow(['tick','uid','parent','live','fault','child']+[f'm{i}' for i in range(92)])
    for t in (26182,26192,26195,26244,27216):
        for n in s[t]:wr.writerow([t,n[0],n[1],n[5],n[11],n[9],*n[3]])
summary=dict(steps=len(s),common_control_rows=len(c),native_writes=len(w),first_write=w[0]['tick'],last_write=w[-1]['tick'],full_refusals=len(a),first_refusal=a[0]['tick'],last_refusal=a[-1]['tick'],receipts=e['capability_succession_events'],writer_expressions=0,resource_handoffs=0,successor_allocations=0,successor_births=0,capacity_max=max(map(len,s.values())),max_slots=max(collections.Counter(x['tick'] for k in ('trace','flow_events') for x in e[k]).values()),matrix_rows=15,matrix_cells=1380,verdict='NO_RESOURCE_HANDOFF')
(P/'raw_evidence160.json').write_text(json.dumps(summary,sort_keys=True,indent=2)+'\n');print(json.dumps(summary,sort_keys=True))
