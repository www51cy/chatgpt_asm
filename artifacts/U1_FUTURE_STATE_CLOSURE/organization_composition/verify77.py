"""Offline comparison; no machine steps."""
import gzip,json,hashlib,collections
from pathlib import Path
p=Path(__file__).resolve().parent
root=p.parents[2]; a=p/'run77'; b=p.parent/'result_relay/runs68/base_u1'
H=lambda x:hashlib.sha256(x).hexdigest()
for line in (a/'SHA256SUMS').read_text().splitlines():
 h,f=line.split();assert H((a/f).read_bytes())==h
r=json.loads((a/'result.json').read_text()); spec=json.loads((p.parent/'u1_evo/natural75.json').read_text())
for path,h in [(a/'states.jsonl.gz',r['states_hash']),(a/'events.json.gz',r['events_hash']),(b/'base_u1_states.jsonl.gz',spec['baseline']['states_hash']),(b/'base_u1_events.json.gz',spec['baseline']['events_hash'])]:assert H(gzip.open(path).read())==h
A=json.load(gzip.open(a/'events.json.gz'));B=json.load(gzip.open(b/'base_u1_events.json.gz'))
first=None;equal=0;common=0
for la,lb in zip(gzip.open(a/'states.jsonl.gz','rt'),gzip.open(b/'base_u1_states.jsonl.gz','rt')):
 x,y=json.loads(la),json.loads(lb);assert x[0]==y[0];common+=1
 if x==y:equal+=1
 elif first is None:first=x[0]
assert common==r['done'];assert first is not None
birth=lambda E:[x for x in E['events'] if x[0]=='BIRTH']
assert birth(A)==birth(B)[:len(birth(A))]
ledger=[json.loads(l) for l in (a/'attempts.jsonl').open()]
assert len(ledger)==2*r['done']+1
for t in range(r['done']):
 assert ledger[2*t]==dict(event='attempt',tick=t,n=t+1)
 assert ledger[2*t+1]==dict(event='done',tick=t,n=t+1)
assert ledger[-1]==dict(event='arm_end',status=r['status'],issued=r['issued'],done=r['done'])
def at(E,k):return [x for x in E.get(k,[]) if (x['tick'] if isinstance(x,dict) else x[1])==first]
def stats(E):return dict(births=[x[1:5] for x in birth(E)],common_births=sum(x[1]<common for x in birth(E)),copy_checks=sum(x['tick']<common for x in E['copy_checks']),actual_read=sum(x['actual_read'] for x in E['copy_checks'] if x['tick']<common),blocks=sum(x['tick']<common for x in E['blocks']))
out=dict(common=common,equal=equal,first_divergence=first,first_order=A['order_events'][0],order_count=len(A['order_events']),order_groups=[[*k,v] for k,v in sorted(collections.Counter((tuple(e['native']),tuple(e['order'])) for e in A['order_events']).items())],candidate=stats(A),native=stats(B),first_conflict={k:{'candidate':at(A,k),'native':at(B,k)} for k in ['order_events','trace','flow_events','generic_writes','blocks','events']},original_hashes_verified=True,attempt_ledger_verified=True,full_machine_steps=0)
print(json.dumps(out,sort_keys=True,separators=(',',':')))
