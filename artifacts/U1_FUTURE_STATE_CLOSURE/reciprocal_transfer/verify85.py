"""Offline comparison of §85 with sealed §83 original; zero machine ticks."""
import gzip,json,hashlib,collections
from pathlib import Path
p=Path(__file__).resolve().parent;a=p/'original';b=p.parent/'relation_branch/original';H=lambda x:hashlib.sha256(x).hexdigest()
R=[];E=[];S=[]
for d in (a,b):
 for l in (d/'SHA256SUMS').read_text().splitlines():
  h,f=l.split();assert H((d/f).read_bytes())==h
 r=json.loads((d/'result.json').read_text());R.append(r)
 for name,key in [('states.jsonl.gz','states_hash'),('events.json.gz','events_hash')]:assert H(gzip.open(d/name).read())==r[key]
 S.append([json.loads(l) for l in gzip.open(d/'states.jsonl.gz','rt')]);E.append(json.load(gzip.open(d/'events.json.gz')))
 assert len(S[-1])==r['done']==r['issued'] and all(i==t and len(n)<=3 for i,(t,n) in enumerate(S[-1]))
 with (d/'attempts.jsonl').open() as f:
  for t in range(r['done']):
   assert json.loads(next(f))==dict(event='attempt',tick=t,n=t+1)
   assert json.loads(next(f))==dict(event='done',tick=t,n=t+1)
  assert json.loads(next(f))==dict(event='arm_end',status=r['status'],issued=r['issued'],done=r['done']);assert not f.read()
A,B=E;X,Y=S;common=min(map(len,S));diff=[i for i in range(common) if X[i]!=Y[i]]
assert R[0]['births'][:2]==R[1]['births'][:2]
def node(t,u):return next((n for n in X[t][1] if n[0]==u),None)
checks={(e['tick'],e['writer'],e['recipient'],e['ptr']):e for e in A['copy_checks'] if e['actual_read']}
reads=collections.defaultdict(list)
for e in A['trace']:
 if e['op']==1:reads[e['uid'],e['ptr']].append(e)
changes=collections.defaultdict(list)
for e in A['generic_writes']:
 if e['changed']:changes[e['uid'],e['address']].append(e['tick'])
for e in A['provenance']:
 if e['changed']:changes[e['recipient'],e['ptr']].append(e['tick'])
for e in A['exchange_events']:changes[e['uid'],e['ptr']].append(e['tick'])
w=[]
for e in A['exchange_events']:
 t,u,c,ptr=e['tick'],e['uid'],e['child'],e['ptr'];v=checks[t,u,c,ptr]
 assert v['source']['value']==e['child_after'] and e['parent_before']==e['child_after'] and e['child_before']==e['parent_after'] and e['parent_before']!=e['child_before']
 assert node(t,u)[3][ptr]==e['parent_after'] and node(t,c)[3][ptr]==e['child_after']
 r=next((r for r in reads[u,ptr] if r['tick']>t),None)
 if r and not any(t<k<=r['tick'] for k in changes[u,ptr]):
  n=node(r['tick'],u)
  if n and n[8]==e['parent_after']:w.append(dict(exchange=e,read=r,post_reg=n[8]))
assert diff[0]==A['exchange_events'][0]['tick']
f=json.loads((p/'fixture85.json').read_text());assert f['isa_slots']==24 and [f[x]['reg'] for x in ('control','candidate','removal')]==[2,1,2]
out=dict(common=common,first_diff=diff[0],equal_rows=common-len(diff),exchanges=len(A['exchange_events']),addresses=sorted({e['ptr'] for e in A['exchange_events']}),first_exchange=A['exchange_events'][0],first_read_witness=w[0] if w else None,read_witnesses=len(w),arms=[dict(done=r['done'],status=r['status'],births=[e[:5] for e in r['births']],checks=sum(x['tick']<common for x in e['copy_checks']),actual_reads=sum(x['tick']<common and x['actual_read'] for x in e['copy_checks']),blocks=sum(x['tick']<common for x in e['blocks'])) for r,e in zip(R,E)],fixture_slots=24,raw_hashes_verified=True,machine_steps=0)
print(json.dumps(out,sort_keys=True,separators=(',',':')))
