"""Zero-step verify exact cut, actual native grant and productive reexpression."""
from run187 import *
from checkpoint import _decode,_canonical_bytes
from collections import Counter,defaultdict
import csv
from engineering.candidates.u1_effective_source_inheritance import effective_source_address

def main():
 spec=load(S);assert H(Path(T/'run187.py').read_bytes())==spec['runner'];assert H((T/'input_64435.json.gz').read_bytes())==spec['input_sha256']
 initial=load(T/'input_64435.json.gz');s=_decode(verify_checkpoint(initial)['pool_state']);c=load(O/'common/end.json.gz');p=exact(c,s,C);assert p._next_tick==CUT
 assert ranked(p.relation_builders[PAIR])[:2]==[tuple(spec['winner']),tuple(spec['runner_up'])]
 old=load(RAW/'events.json.gz');ref={}
 with gzip.open(RAW/'states.jsonl.gz','rt') as f:
  for line in f:
   t,r=json.loads(line)
   if START<=t<END:ref[t]=r
 totals=0;ends={};events={};res={};matrix=[];csvrows=[]
 for arm in ('common','keep','withdraw'):
  d=O/arm;st=load(d/'start.json.gz');en=load(d/'end.json.gz');a,b=(START,CUT) if arm=='common' else (CUT,END);verify_checkpoint(st);verify_checkpoint(en);assert st['payload']['next_tick']==a and en['payload']['next_tick']==b
  # Confirm exact one-field intervention, not just memory equality.
  refcp=initial if arm=='common' else c
  x=_decode(refcp['payload']['pool_state']);y=_decode(st['payload']['pool_state'])
  if arm=='withdraw':assert x['relation_builders'][PAIR].pop(spec['winner'][1])==(spec['winner'][0],spec['winner'][2],spec['winner'][3])
  assert x==y and st['payload']['nodes']==refcp['payload']['nodes'] and st['payload']['rng_state']==refcp['payload']['rng_state']
  z=exact(en,s,C);e=load(d/'events.json.gz');assert all(enc(getattr(z,k))==enc(v) for k,v in e.items());assert set(e)=={k for k,v in vars(z).items() if isinstance(v,list)}
  diffs=[]
  with gzip.open(d/'attempts.jsonl.gz','rt') as log,gzip.open(d/'states.jsonl.gz','rt') as f:
   for t in range(a,b):
    assert json.loads(next(log))==['attempt',t] and json.loads(next(log))==['done',t];totals+=2;r=json.loads(next(f));assert r[0]==t
    if r[1]!=ref[t]:diffs.append(t)
   assert not log.read() and not f.read() and r[1]==row(z)
  assert load(d/'status.json')['different_node_ticks']==len(diffs)
  if arm!='withdraw':assert not diffs
  if arm=='common':assert all(enc(v)==enc(old[k][:len(v)]) for k,v in e.items());continue
  if arm=='keep':assert _canonical_bytes(en)==_canonical_bytes(load(RAW/'end.json.gz')) and enc(e)==enc(old)
  ends[arm]=row(z);events[arm]=e
  birth=[r for r in e['events'] if r[0]=='BIRTH'];grant=[r for r in e['delivery_events'] if r['kind']=='grant' and r['tick']>=CUT];assert len(grant)==1 and (grant[0]['relation_tick'],grant[0]['destination'],grant[0]['source'],grant[0]['stride'])==tuple(spec['winner' if arm=='keep' else 'runner_up'])
  tr=defaultdict(list);checks=defaultdict(list)
  for r in e['trace']:tr[r['tick']].append(r)
  for r in e['copy_checks']:checks[r['tick']].append(r)
  ds=[r for r in e['delivery_events'] if r['kind']=='advance' and r['pair']==[13,14]];assert len(ds)==90 and len({r['address'] for r in ds})==90
  prev=None;qual=Counter();tokens={r['tick']:r for r in e['delivery_address_events'] if r['pair']==[13,14]}
  for r in ds:
   t=r['tick'];addr=r['address'];v=r['source']['value'];src=effective_source_address(dict(writer=13,source=r['source']),tr[r['source']['tick']]);assert r['target']==(addr+grant[0]['stride'])%92
   assert any(q['uid']==13 and q['op']==2 and q['arg']==0 and q['child']==14 and q['ptr']==addr and q['reg']==v for q in tr[t])
   cross=(r['source']['op']==1 and src is not None and 48<=src<92 and 48<=addr<92 and src!=addr)
   cont=bool(prev and prev['target']==addr and prev['stride']==r['stride']);copy=any(q['writer']==13 and q['recipient']==14 and q['ptr']==addr and q['source']==r['source'] for q in checks[t]);eligible=cross and cont and copy
   qual.update(dict(cross_program=int(cross),continuation=int(cont),both=int(cross and cont),copy_check=int(copy),all_three=int(eligible)))
   if t in tokens:assert eligible and tokens[t]['previous_tick']==prev['tick']
   csvrows.append(dict(arm=arm,tick=t,stride=r['stride'],address=addr,target=r['target'],source_tick=r['source']['tick'],source_pc=r['source']['pc'],source_address=src,value=v,previous_target=None if prev is None else prev['target'],cross_program=cross,continuation=cont,copy_check=copy,eligible=eligible,token=t in tokens));prev=r
  assert all(t in {r['tick'] for r in ds} for t in tokens)
  role=next(r for r in e['production_role_events'] if r['pair']==[13,14] and r['kind']=='contract')['cells'];m=next(r[3] for r in ends[arm] if r[0]==14)
  certified=[r for r in e['copy_checks'] if r['writer']==13 and r['recipient']==14 and r['actual_read']]
  assert (13,14) in z.validated if arm=='keep' else (13,14) not in z.validated
  assert [r['tick'] for r in certified]==([67793,67891] if arm=='keep' else [])
  res[arm]=dict(validated_pair=(13,14) in z.validated,certified_ticks=[r['tick'] for r in certified],relation_branches=len(e['relation_branch_events']),births=len(birth),grant=grant[0],advances=len(ds),advance_first=ds[0],distinct_addresses=len(set(r['address'] for r in ds)),feedback=sum(r['kind']=='consume' for r in e['feedback_events']),tokens=len(tokens),carry=len(e['carry_events']),qualification=dict(qual),role_matches=sum(m[i]==v for i,v in role),content=sum(v is not None for v in m[:48]),program=sum(v is not None for v in m[48:]),missing=[i for i,v in enumerate(m) if v is None],first_node_difference=diffs[0] if diffs else None,different_node_ticks=len(diffs))
 assert totals==2*spec['budget'];assert [res[a]['grant']['stride'] for a in ('keep','withdraw')]==[31,57];assert [res[a]['feedback'] for a in ('keep','withdraw')]==[8,0]
 assert [r for r in events['keep']['events'] if r[0]=='BIRTH']==[r for r in events['withdraw']['events'] if r[0]=='BIRTH']
 for uid in sorted(r[0] for r in ends['keep']):
  a,b=[next(r[3] for r in ends[arm] if r[0]==uid) for arm in ('keep','withdraw')];matrix.append(dict(uid=uid,keep=a,withdraw=b,differences=[i for i,(v,w) in enumerate(zip(a,b)) if v!=w]))
 result=dict(steps=spec['budget'],attempt_done_rows=totals,copy_checks_replayed=load(T/'replay187.json')['copy_checks'],builder_updates=load(T/'replay187.json')['updates'],natural_promotions=len(load(T/'replay187.json')['promotions']),grants_replayed=len(load(T/'replay187.json')['grants']),arms=res,exact_birth_records=True,checkpoint_restore='PASS',matrix_noninterference='PASS',baseline_checkpoint_and_ledgers='PASS',scope='Same fixed physics, one-time deletion of maximum existing builder; older relation has actual conditional productive ability, not natural reactivation, not preservation of old role or recursive accumulation. Three token bridge conditions are checked, not a pure independent mediation experiment.')
 write(T/'evidence187.json',result);write(T/'matrix187.json',matrix)
 with (T/'delivery187.csv').open('w',newline='') as f:
  w=csv.DictWriter(f,fieldnames=list(csvrows[0]));w.writeheader();w.writerows(csvrows)
 with (O/'SHA256SUMS').open('w') as f:
  for q in sorted(O.rglob('*')):
   if q.is_file() and q.name!='SHA256SUMS':
    name=str(q.relative_to(O));b=q.read_bytes()
    if q.name in ('attempts.jsonl.gz','start.json.gz','end.json.gz'):name=name.removesuffix('.gz');b=gzip.decompress(b)
    f.write(H(b)+'  '+name+'\n')
 print(enc(result))
if __name__=='__main__':main()
