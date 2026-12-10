"""Offline verify native-address tokens and actual downstream consumers; zero machine steps."""
import collections,gzip,hashlib,json,bisect
from pathlib import Path
p=Path(__file__).resolve().parent; a=p/'original'; b=p.parent/'material_composition/original'
H=lambda x:hashlib.sha256(x).hexdigest()
R=[];E=[];S=[]
for d in (a,b):
 for line in (d/'SHA256SUMS').read_text().splitlines():
  h,f=line.split();assert H((d/f).read_bytes())==h,f
 r=json.loads((d/'result.json').read_text());R.append(r)
 for f,k in [('states.jsonl.gz','states_hash'),('events.json.gz','events_hash')]:assert H(gzip.open(d/f).read())==r[k]
 E.append(json.load(gzip.open(d/'events.json.gz')));S.append([json.loads(l) for l in gzip.open(d/'states.jsonl.gz','rt')]);assert len(S[-1])==r['issued']==r['done']==68488 and r['status']=='BUDGET_COMPLETE'
 with (d/'attempts.jsonl').open() as f:
  for t in range(68488):
   assert json.loads(next(f))==dict(event='attempt',tick=t,n=t+1);assert json.loads(next(f))==dict(event='done',tick=t,n=t+1)
   assert S[-1][t][0]==t and len(S[-1][t][1])<=3
  assert json.loads(next(f))==dict(event='arm_end',status='BUDGET_COMPLETE',issued=68488,done=68488) and not f.read()
A,B=E;X,Y=S;ev=A['address_events'];c=collections.Counter(x['kind'] for x in ev);state={};captures={};depth={};w=[];by=collections.defaultdict(list)
for x in A['trace']:by[x['uid']].append(x)
ts={k:[e['tick'] for e in v] for k,v in by.items()}
flow={(x['tick'],x['uid']):x for x in A['flow_events'] if x['op']==3 and x['arg']==2}
checks={(x['tick'],x['writer'],x['recipient'],x['ptr']):x for x in A['copy_checks'] if x['actual_read']}
byread=collections.defaultdict(list)
for x in checks.values():byread[x['writer'],x['source']['tick'],x['ptr']].append(x)
for e in ev:
 k=tuple(e['pair']);t=e['tick'];tok=tuple(e['token']);u,v=k
 if e['kind']=='capture':
  assert state.get(k)==(tuple(e['replaced']) if e['replaced'] is not None else None)
  assert tok[0]==t and (t,u,v,tok[1]) in checks;state[k]=tok;captures[k,tok]=e
  depth.setdefault((k,tok),0)
 elif e['kind']=='release':assert state.pop(k)==tok
 else:
  assert state.pop(k)==tok and tok[0]<t
  assert flow[t,u]['next_ptr']==e['native'] and e['result']==(e['native']+tok[1])%92 and e['native']!=e['result']
  assert next(n for n in X[t][1] if n[0]==u)[7]==e['result']
  i=bisect.bisect_right(ts[u],t);read=by[u][i] if i<len(ts[u]) else None
  if read and read['op']==1 and read['ptr']==e['result']:
   n=next(n for n in X[read['tick']][1] if n[0]==u);assert n[8]==n[3][e['result']]
   transfers=[x for x in byread[u,read['tick'],e['result']] if x['recipient']==v]
   w.append(dict(event=e,read=read,transfers=transfers))
   for x in transfers:depth[k,(x['tick'],x['ptr'])]=depth[k,tok]+1
recur=[(x,y) for x in w for y in x['transfers'] if (tuple(x['event']['pair']),(y['tick'],y['ptr'])) in captures]
assert R[0]['births'][:3]==R[1]['births'][:3]
diff=[t for t in range(68488) if X[t]!=Y[t]];assert diff[0]==next(e['tick'] for e in ev if e['kind']=='consume')
f=json.loads((p/'fixture90.json').read_text());assert [f[x]['ptr'] for x in ('control','candidate','removal')]==[2,91,2]
out=dict(ticks=68488,counts=dict(c),first_diff=diff[0],equal_rows=68488-len(diff),direct_reads=len(w),validated_read_consumers=sum(bool(x['transfers']) for x in w),recaptured_transfers=len(recur),max_recapture_chain=max(depth[k] for k in captures),remaining=[list(k)+list(v) for k,v in state.items()],first_consume=next(e for e in ev if e['kind']=='consume'),first_recap=dict(witness=recur[0][0],transfer=recur[0][1]) if recur else None,arms=[dict(births=[x[:5] for x in r['births']],checks=len(e['copy_checks']),actual_reads=sum(x['actual_read'] for x in e['copy_checks']),blocks=len(e['blocks']),terminal=[[n[0],n[5],sum(v is not None for v in n[3])] for n in r['terminal']]) for r,e in zip(R,E)],fixture_slots=18,raw_hashes_verified=True,offline_machine_steps=0)
print(json.dumps(out,sort_keys=True,separators=(',',':')))
