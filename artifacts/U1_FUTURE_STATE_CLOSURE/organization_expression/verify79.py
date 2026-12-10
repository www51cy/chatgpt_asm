import gzip,json,hashlib,collections
from pathlib import Path
p=Path(__file__).resolve().parent
H=lambda x:hashlib.sha256(x).hexdigest()
R={}; E={}; S={}
for arm in ('native','candidate'):
 d=p/arm
 for l in (d/'SHA256SUMS').read_text().splitlines():
  h,f=l.split();assert H((d/f).read_bytes())==h
 r=R[arm]=json.loads((d/'result.json').read_text())
 for name,key in [('states.jsonl.gz','states_hash'),('events.json.gz','events_hash')]:assert H(gzip.open(d/name).read())==r[key]
 E[arm]=json.load(gzip.open(d/'events.json.gz')); S[arm]=[json.loads(l) for l in gzip.open(d/'states.jsonl.gz','rt')]
 assert len(S[arm])==r['done']==r['issued'];assert all(t==i and len(n)<=3 for i,(t,n) in enumerate(S[arm]))
 with (d/'attempts.jsonl').open() as f:
  for i in range(r['done']):
   assert json.loads(next(f))==dict(event='attempt',tick=i,n=i+1)
   assert json.loads(next(f))==dict(event='done',tick=i,n=i+1)
  assert json.loads(next(f))==dict(event='arm_end',status=r['status'],issued=r['issued'],done=r['done']);assert f.read()==''
common=min(map(len,S.values())); dif=[i for i in range(common) if S['native'][i]!=S['candidate'][i]]; t=dif[0] if dif else None
assert R['native']['births'][:2]==R['candidate']['births'][:2]
def at(e,k,t):return [x for x in e.get(k,[]) if (x['tick'] if isinstance(x,dict) else x[1])==t]
def summary(arm):
 r=R[arm];e=E[arm];return dict(done=r['done'],status=r['status'],births=[x[:5] for x in r['births']],terminal_nodes=[[n[0],n[1],n[2],n[5],n[10],n[11]] for n in r['terminal']],common_births=sum(x[1]<common for x in r['births']),checks=sum(x['tick']<common for x in e['copy_checks']),actual_reads=sum(x['actual_read'] for x in e['copy_checks'] if x['tick']<common),blocks=sum(x['tick']<common for x in e['blocks']),states_hash=r['states_hash'],events_hash=r['events_hash'],world_event_types=dict(collections.Counter(x[0] for x in e['events'])))
out=dict(common=common,equal_rows=common-len(dif),first_difference=t,arms={a:summary(a) for a in R},first_conflict={a:{k:at(E[a],k,t) for k in ('events','trace','flow_events','generic_writes','blocks','order_events','resource_events')} for a in R},first_before={a:S[a][t-1] for a in R},first_after={a:S[a][t] for a in R},raw_hashes_verified=True,full_machine_steps=0)
print(json.dumps(out,ensure_ascii=False,sort_keys=True,separators=(',',':')))
