"""Offline natural comparison and local content-law counterfactuals, no Pool.step."""
import collections,gzip,hashlib,json,sys
from pathlib import Path
p=Path(__file__).resolve().parent;root=p.parents[2];a=p/'original';b=p.parent/'relation_branch/original'
sys.path.insert(0,str(root/'bases/U1/G14J/source'))
from asm_core.state import flat,unpack,candidate_step
H=lambda x:hashlib.sha256(x).hexdigest()
R=[];E=[];S=[]
for d in (a,b):
 for l in (d/'SHA256SUMS').read_text().splitlines():
  h,f=l.split();assert H((d/f).read_bytes())==h
 r=json.loads((d/'result.json').read_text());R.append(r)
 for name,k in [('states.jsonl.gz','states_hash'),('events.json.gz','events_hash')]:assert H(gzip.open(d/name).read())==r[k]
 S.append([json.loads(l) for l in gzip.open(d/'states.jsonl.gz','rt')]);E.append(json.load(gzip.open(d/'events.json.gz')))
 assert len(S[-1])==r['done']==r['issued']==68488 and all(t==i and len(n)<=3 for i,(t,n) in enumerate(S[-1]))
 with (d/'attempts.jsonl').open() as f:
  for t in range(68488):
   assert json.loads(next(f))==dict(event='attempt',tick=t,n=t+1)
   assert json.loads(next(f))==dict(event='done',tick=t,n=t+1)
  assert json.loads(next(f))==dict(event='arm_end',status='BUDGET_COMPLETE',issued=68488,done=68488);assert not f.read()
A,B=E;X,Y=S;diff=[i for i in range(68488) if X[i]!=Y[i]]
def node(rows,t,u):return next((n for n in rows[t][1] if n[0]==u),None)
checks={(x['tick'],x['writer'],x['recipient'],x['ptr']):x for x in A['copy_checks'] if x['actual_read']}
changes=collections.defaultdict(list)
# Native provenance omits content writes. Conservatively include every WRITE dispatch.
for x in A['trace']:
 if x['op']==2:changes[x['child'] if x['arg']%2==0 else x['uid'],x['ptr']].append(x['tick'])
for x in A['provenance']:changes[x['recipient'],x['ptr']].append(x['tick'])
for x in A['generic_writes']:changes[x['uid'],x['address']].append(x['tick'])
for x in A['composition_events']:changes[x['child'],x['address']].append(x['tick'])
J=json.loads((p/'protocol87.json').read_text());tape=(root/J['inputs']['original']['path']).read_text()
assert H(tape.encode())==J['inputs']['original']['sha256']
births={x[3]:x[1] for x in R[0]['births']};w=[];retained=0
for e in A['composition_events']:
 t,u,c,ptr,addr=e['tick'],e['uid'],e['child'],e['ptr'],e['address']
 assert checks[t,u,c,ptr]['source']['value']==e['incoming'] and addr==ptr-48
 assert e['new']==(e['old']+e['displaced'])%3 and e['incoming']!=e['displaced']
 assert node(X,t,c)[3][addr]==e['new'] and node(X,t,c)[3][ptr]==e['incoming']
 if e['new']==e['old'] or c not in births:continue
 bt=births[c]
 if any(t<k<=bt for k in changes[c,addr]):continue
 n=node(X,bt,c)
 if not all(node(X,i,c) is not None and node(X,i,c)[3][addr]==e['new'] for i in range(t,bt+1)):continue
 retained+=1
 # Local content-law response, not a whole-machine intervention.
 if any(bt+1 in changes[c,k] for k in range(48)):continue
 before=n[3][:48];actual=list(flat(candidate_step(unpack(before),tape[bt+1])))
 assert actual==node(X,bt+1,c)[3][:48]
 cf=before.copy();cf[addr]=e['old'];other=list(flat(candidate_step(unpack(cf),tape[bt+1])))
 w.append(dict(event=e,birth=bt,changed_outputs=[i for i in range(48) if actual[i]!=other[i]]))
assert R[0]['births'][:4]==R[1]['births'][:4]
first=diff[0];e=next(e for e in A['composition_events'] if e['old']!=e['new']);assert first==e['tick']
assert [n for n in X[first][1] if n[0]!=e['child']]==[n for n in Y[first][1] if n[0]!=e['child']]
n=node(X,first,e['child']);m=node(Y,first,e['child']);assert [k for k in range(92) if n[3][k]!=m[3][k]]==[e['address']]
f=json.loads((p/'fixture87.json').read_text());assert f['isa_slots']==21 and [f[x]['child'][41] for x in ('control','candidate','removal')]==[2,0,2]
rec=json.loads((p/'recovery87.json').read_text());assert rec['done']==7798 and H((p/'recovery/nonempty.json').read_bytes())==rec['nonempty_sha256']
with (p/'recovery/attempts.jsonl').open() as f:
 count=0
 for arm,lo,hi in [('recovery',4097,11892),('original',11893,11893),('restored',11893,11893)]:
  for t in range(lo,hi+1):
   count+=1;assert json.loads(next(f))==['attempt',arm,t,count];assert json.loads(next(f))==['done',arm,t,count]
 assert json.loads(next(f))==['end',7798,7798] and not f.read()
out=dict(ticks=68488,first_diff=first,equal_rows=68488-len(diff),composition_count=len(A['composition_events']),changed=sum(e['old']!=e['new'] for e in A['composition_events']),pair_counts=[[list(k),v] for k,v in sorted(collections.Counter((e['uid'],e['child']) for e in A['composition_events']).items())],retained_to_birth=retained,local_law_witnesses=w,local_law_nonzero=sum(bool(e['changed_outputs']) for e in w),arms=[dict(births=[x[:5] for x in r['births']],checks=len(ev['copy_checks']),actual_reads=sum(x['actual_read'] for x in ev['copy_checks']),blocks=len(ev['blocks']),terminal=[[n[0],n[5],sum(v is not None for v in n[3])] for n in r['terminal']]) for r,ev in zip(R,E)],first=e,recovery=rec,raw_hashes_verified=True,full_machine_steps=0)
print(json.dumps(out,sort_keys=True,separators=(',',':')))
