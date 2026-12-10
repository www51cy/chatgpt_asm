"""Offline compare sealed node/ledger streams and reconstruct physical latch history."""
import collections,gzip,hashlib,itertools,json
from pathlib import Path
p=Path(__file__).resolve().parent; a=p/'original'; b=p.parent/'relation_branch/original'
H=lambda x:hashlib.sha256(x).hexdigest()
R=[]; E=[]
for d in (a,b):
 for line in (d/'SHA256SUMS').read_text().splitlines():
  h,f=line.split();assert H((d/f).read_bytes())==h
 r=json.loads((d/'result.json').read_text()); R.append(r)
 for name,key in [('states.jsonl.gz','states_hash'),('events.json.gz','events_hash')]:assert H(gzip.open(d/name).read())==r[key]
 E.append(json.load(gzip.open(d/'events.json.gz')))
 assert r['done']==r['issued']==68488 and r['status']=='BUDGET_COMPLETE'
 with (d/'attempts.jsonl').open() as f:
  for t in range(68488):
   assert json.loads(next(f))==dict(event='attempt',tick=t,n=t+1)
   assert json.loads(next(f))==dict(event='done',tick=t,n=t+1)
  assert json.loads(next(f))==dict(event='arm_end',status='BUDGET_COMPLETE',issued=68488,done=68488);assert not f.read()
A,B=E; assert R[0]['births']==R[1]['births']; assert not B.pop('relation_branch_events')
e=A.pop('latch_events'); assert A==B
by=collections.defaultdict(list)
for x in e:by[x['tick']].append(x)
checks={(x['tick'],x['writer'],x['recipient'],x['ptr']):x for x in A['copy_checks'] if x['actual_read']}
state={}; periods={}; max_slots=0; n=0
with gzip.open(a/'states.jsonl.gz','rt') as f,gzip.open(b/'states.jsonl.gz','rt') as g:
 for l,r in itertools.zip_longest(f,g):
  assert l==r and l is not None
  t,rows=json.loads(l);assert t==n and len(rows)<=3;n+=1
  nodes={x[0]:x for x in rows}
  for x in by.get(t,[]):
   pair=tuple(x['pair']); token=x['token'];u,c=pair
   if x['kind']=='capture':
    assert state.get(pair)==x['replaced'] and token[0]==t and token[2]!=token[3]
    assert checks[t,u,c,token[1]]['source']['value']==token[3]
    assert nodes[u][3][token[1]]==nodes[c][3][token[1]]==token[3]
    state[pair]=token; periods.setdefault(pair,[t,0,0])[1]+=1
   else:
    assert x['kind']=='release' and state.pop(pair)==token;periods[pair][2]=t
  max_slots=max(max_slots,len(state))
assert n==68488 and not state
for pair,(lo,count,hi) in periods.items():
 assert not any(x['uid']==pair[0] and x['op']==6 and lo<x['tick']<=hi for x in A['trace'])
f=json.loads((p/'fixture86.json').read_text());assert f['isa_slots']==27 and [f[x]['load'] for x in ('control','candidate','removal')]==[2,1,2]
out=dict(ticks=n,old_ledgers_equal=len(B),births=[x[:5] for x in R[0]['births']],captures=sum(x['kind']=='capture' for x in e),consumes=sum(x['kind']=='consume' for x in e),releases=sum(x['kind']=='release' for x in e),max_slots=max_slots,periods=[dict(pair=k,first=v[0],captures=v[1],release=v[2],loads=0) for k,v in sorted(periods.items())],fixture_slots=27,raw_hashes_verified=True,attempt_rows=2*(2*n+1),full_machine_steps=0)
print(json.dumps(out,sort_keys=True,separators=(',',':')))
