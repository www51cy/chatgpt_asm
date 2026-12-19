"""Verify sealed §78 against sealed U1, no new machine computation."""
import collections, gzip, hashlib, itertools, json
from pathlib import Path
p = Path(__file__).resolve().parent
r = p/'run78'
b = p.parent/'result_relay/runs68/base_u1'
spec = json.loads((p.parent/'u1_evo/natural75.json').read_text())
result = json.loads((r/'result.json').read_text())
H = lambda x: hashlib.sha256(x).hexdigest()
for line in (r/'SHA256SUMS').read_text().splitlines():
    h,f = line.split(); assert H((r/f).read_bytes()) == h, f
for path,h in [(r/'states.jsonl.gz',result['states_hash']),(r/'events.json.gz',result['events_hash']), (b/'base_u1_states.jsonl.gz',spec['baseline']['states_hash']),(b/'base_u1_events.json.gz',spec['baseline']['events_hash'])]:
    assert H(gzip.open(path).read()) == h, path
count=0; max_nodes=0
with gzip.open(r/'states.jsonl.gz','rt') as a, gzip.open(b/'base_u1_states.jsonl.gz','rt') as z:
    for x,y in itertools.zip_longest(a,z):
        assert x == y and x is not None
        tick,nodes=json.loads(x); assert tick==count
        max_nodes=max(max_nodes,len(nodes)); count+=1
assert count==result['done']==result['issued']==68488 and max_nodes<=3
with (r/'attempts.jsonl').open() as f:
    for i in range(count):
        assert json.loads(next(f))==dict(event='attempt',tick=i,n=i+1)
        assert json.loads(next(f))==dict(event='done',tick=i,n=i+1)
    assert json.loads(next(f))==dict(event='arm_end',status='BUDGET_COMPLETE',issued=count,done=count)
    assert f.read()==''
A=json.load(gzip.open(r/'events.json.gz')); B=json.load(gzip.open(b/'base_u1_events.json.gz'))
ledger={}
for k in B:
    a,z=A[k],B[k]
    ledger[k]=dict(count=len(a),ordered_equal=a==z,multiset_equal=collections.Counter(json.dumps(x,sort_keys=True) for x in a)==collections.Counter(json.dumps(x,sort_keys=True) for x in z))
    assert ledger[k]['multiset_equal']
assert A['events']==B['events']
resource=collections.Counter((x['occupancy'],tuple(y[0] for y in x['events'])) for x in A['resource_events'])
assert resource=={(3,()):16501,(2,('ALLOC',)):1}
conflict={k:[x for x in A[k] if x['tick']==5269] for k in ('resource_events','order_events','trace')}
conflict['native_trace']=[x for x in B['trace'] if x['tick']==5269]
conflict['events']=[x for x in A['events'] if x[1]==5269]
# Count distinct ticks with within-tick order differences, not mere multiset equality.
for k in ('trace','flow_events'):
    groups=lambda seq:{t:list(g) for t,g in itertools.groupby(seq,key=lambda x:x['tick'])}
    a,z=groups(A[k]),groups(B[k]); assert set(a)==set(z)
    ledger[k]['different_order_ticks']=sum(a[t]!=z[t] for t in a)
    assert all(collections.Counter(json.dumps(x,sort_keys=True) for x in a[t])==collections.Counter(json.dumps(x,sort_keys=True) for x in z[t]) for t in a)
out=dict(ticks=count,attempt_rows=2*count+1,max_nodes=max_nodes,ledger=ledger,orders=len(A['order_events']),resource_events=len(A['resource_events']),resource_no_event_full=16501,resource_alloc=1,conflict=conflict,births=[x[1:5] for x in A['events'] if x[0]=='BIRTH'],states_hash=result['states_hash'],events_hash=result['events_hash'],raw_hashes_verified=True,full_machine_steps=0)
print(json.dumps(out,sort_keys=True,separators=(',',':')))
