"""Offline evidence verification. No machine steps."""
import collections,gzip,hashlib,json
from pathlib import Path
p=Path(__file__).resolve().parent; a=p/'original'; b=p.parent/'address_composition/original'
H=lambda x:hashlib.sha256(x).hexdigest()
R=[];E=[];S=[]
for d in (a,b):
 for l in (d/'SHA256SUMS').read_text().splitlines():
  h,f=l.split();assert H((d/f).read_bytes())==h
 r=json.loads((d/'result.json').read_text());R.append(r)
 for f,k in [('states.jsonl.gz','states_hash'),('events.json.gz','events_hash')]:assert H(gzip.open(d/f).read())==r[k]
 E.append(json.load(gzip.open(d/'events.json.gz')));S.append([json.loads(l) for l in gzip.open(d/'states.jsonl.gz','rt')]);assert len(S[-1])==r['issued']==r['done']
 with (d/'attempts.jsonl').open() as f:
  for t in range(r['done']):
   assert json.loads(next(f))==dict(event='attempt',tick=t,n=t+1);assert json.loads(next(f))==dict(event='done',tick=t,n=t+1)
   assert S[-1][t][0]==t and len(S[-1][t][1])<=3
  assert json.loads(next(f))==dict(event='arm_end',status=r['status'],issued=r['issued'],done=r['done']) and not f.read()
A,B=E;X,Y=S;common=min(map(len,S));diff=[t for t in range(common) if X[t]!=Y[t]]
assert R[0]['births'][:1]==R[1]['births'][:1]
def node(rows,t,u):return next(n for n in rows[t][1] if n[0]==u)
checks={(e['tick'],e['writer'],e['recipient'],e['ptr']):e for e in A['copy_checks'] if e['actual_read']}
caps={(e['tick'],tuple(e['pair'])):e for e in A['address_events'] if e['kind']=='capture'}
changes=collections.defaultdict(list)
for e in A['trace']:
 if e['op']==2:changes[e['child'] if e['arg']%2==0 else e['uid'],e['ptr']].append(e['tick'])
for e in A['generic_writes']:changes[e['uid'],e['address']].append(e['tick'])
for e in A['composition_events']:changes[e['child'],e['address']].append(e['tick'])
for e in A['dual_events']:changes[e['pair'][1],e['address']].append(e['tick'])
retained=[];bt=R[0]['births'][0][1]
for e in A['dual_events']:
 t=e['tick'];u,c=e['pair'];q=e['token'][1];ptr=e['new_token'][1];addr=e['address'];cap=caps[t,(u,c)]
 assert q!=ptr and addr==q-48 and cap['replaced']==e['token'] and cap['token']==e['new_token']
 assert (t,u,c,ptr) in checks and (e['token'][0],u,c,q) in checks
 assert e['new']==(e['old']+e['source_value'])%3
 n=node(X,t,c);assert n[3][q]==e['source_value'] and n[3][addr]==e['new']
 if e['old']!=e['new'] and c==1 and t<=bt and not any(t<k<=bt for k in changes[c,addr]) and all(node(X,i,c)[3][addr]==e['new'] for i in range(t,bt+1)):retained.append(e)
first=next(e for e in A['dual_events'] if e['old']!=e['new']);assert diff[0]==first['tick']
assert [n for n in X[diff[0]][1] if n[0]!=1]==[n for n in Y[diff[0]][1] if n[0]!=1]
assert [i for i,(a,b) in enumerate(zip(node(X,diff[0],1)[3],node(Y,diff[0],1)[3])) if a!=b]==[first['address']]
f=json.loads((p/'fixture93.json').read_text());assert f['isa_slots']==21 and [f[x]['cells'] for x in ('control','candidate','removal')]==[[2,0],[0,0],[2,0]]
out=dict(arms=[dict(done=r['done'],status=r['status'],births=[e[:5] for e in r['births']],checks=sum(x['tick']<common for x in e['copy_checks']),actual_reads=sum(x['actual_read'] and x['tick']<common for x in e['copy_checks']),blocks=sum(x['tick']<common for x in e['blocks']),address_events=dict(collections.Counter(x['kind'] for x in e['address_events'] if x['tick']<common)),terminal=[[n[0],n[5],sum(v is not None for v in n[3])] for n in r['terminal']]) for r,e in zip(R,E)],common=common,first_diff=diff[0],equal_rows=common-len(diff),first=first,dual=len(A['dual_events']),changed=sum(e['old']!=e['new'] for e in A['dual_events']),same_slot_composition=sum(e['tick'] in {c['tick'] for c in A['composition_events']} for e in A['dual_events']),retained=retained,birth_content_diff=[i for i in range(48) if node(X,bt,1)[3][i]!=node(Y,bt,1)[3][i]],raw_hashes_verified=True,attempt_rows=2*sum(r['done'] for r in R)+2,offline_steps=0)
print(json.dumps(out,sort_keys=True,separators=(',',':')))
