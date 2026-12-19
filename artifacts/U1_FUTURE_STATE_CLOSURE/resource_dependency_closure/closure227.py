"""Finite resource decomposition test on sealed machine histories. No machine step.
Resource units are anonymous: inferred release->allocation matchings are NOT logged
physical identities. Static placements are deliberately relaxed (cross-domain allocation
allowed, no scheduling restrictions); any independent partition must pass this test.
"""
import collections as C,csv,gzip,hashlib,itertools,json
from pathlib import Path
from checkpoint import _decode,verify_checkpoint
T=Path(__file__).resolve().parent; F=T.parent
A=F/'coexisting_branch_condition/run200'; R=F/'postproduction_feedback/run226'; P=F/'cross_source_generator_composition/run224'; Q=F/'material_history_separation/run225'
H=lambda b:hashlib.sha256(b).hexdigest()
def read(p):return json.loads(gzip.decompress(p.read_bytes()))
def norm(x):return json.loads(json.dumps(x))
def cp(p):
 c=read(p);verify_checkpoint(c);return c,_decode(c['payload']['pool_state'])
def verify(d,prefix=None):
 rows=[l.split(None,1) for l in (d/'SHA256SUMS').read_text().splitlines()];
 if prefix is not None:rows=[(h,n) for h,n in rows if n.startswith(prefix)]
 for h,n in rows:
  p=d/n;b=p.read_bytes() if p.exists() else gzip.decompress(Path(str(p)+'.gz').read_bytes());assert H(b)==h,(d,n)
 return len(rows)
def rows(d):
 with gzip.open(d/'states.jsonl.gz','rt') as s:
  for l in s:yield json.loads(l)
def suffix(d):
 for seg in sorted(d.glob('seg[0-9][0-9]')):yield from rows(seg)
def segverify(d):
 prev=None; count=0
 for seg in sorted(d.glob('seg[0-9][0-9]')):
  a,s=cp(seg/'start.json.gz');z,e=cp(seg/'end.json.gz'); status=json.loads((seg/'status.json').read_text());assert status['state']=='COMMITTED' and (status['start'],status['end'])==(a['payload']['next_tick'],z['payload']['next_tick']);assert status['start_checkpoint']==a['sha256'] and status['end_checkpoint']==z['sha256'];assert prev is None or a==prev;prev=z
  ev=read(seg/'events.json.gz');assert all(norm(e[k][:len(s[k])])==norm(s[k]) and ev[k]==dict(offset=len(s[k]),records=norm(e[k][len(s[k]):])) for k in ev)
  with gzip.open(seg/'attempts.jsonl.gz','rt') as f:
   for t in range(status['start'],status['end']):assert json.loads(next(f))==['attempt',t] and json.loads(next(f))==['done',t];count+=1
   assert not f.read()
 return prev,count

def analyze(label,E,frames,initial,cap,terminal):
 # Actual lifecycle ledger includes explicit non-HALT resource exchange.
 events=[(x[1],x[0],x[2],x[3] if x[0]=='ALLOC' else -1) for x in E['events'] if x[0] in ('ALLOC','RECLAIM')]+[(x['tick'],'EXCHANGE',x['retired'],-1) for x in E['exchange_events']]
 events.sort();assert len({x[0] for x in events})==len(events), 'same-tick ordering needs additional evidence'
 lifecycle={t:(k,u,v) for t,k,u,v in events}; resident=set(initial); unique={frozenset(resident)}; occupancy=C.Counter();free={-i-1 for i in range(cap-len(initial))}; histories=[(frozenset(free),())]; allocations=[]; old={}; release_ticks={}; alluids=set(initial); observed=0; handoff_rows=[]
 for t,ns in frames:
  assert t==observed;observed+=1
  if t in lifecycle:
   k,u,v=lifecycle[t];old[t]=set(resident)
   if k=='ALLOC':
    assert u in resident and v not in alluids and len(resident)<cap;allocations.append((t,u,v));alluids.add(v);resident.add(v)
    histories=[(f-{p},h+(p,)) for f,h in histories for p in f]
   else:
    assert u in resident;resident.remove(u);release_ticks[u]=t;histories=[(f|{u},h) for f,h in histories]
   assert all(len(f)==cap-len(resident) for f,_ in histories)
  assert resident=={x[0] for x in ns},(label,t,resident,[x[0] for x in ns]);assert len(resident)<=cap
  unique.add(frozenset(resident));occupancy[len(resident)]+=1
 assert observed==terminal and len(histories)>0
 # Forced handoff: only one last-release owner across every feasible anonymous token matching.
 force=C.Counter();possible=[]
 for i,(t,u,v) in enumerate(allocations):
  p=sorted({h[i] for _,h in histories});possible.append(p);s=p[0] if len(p)==1 else None
  if s is not None and s>=0:force[tuple(sorted((s,v)))]+=1
  handoff_rows.append([label,t,u,v,';'.join(map(str,p)),len(p),s if s is not None and s>=0 else '',t-release_ticks[s] if s is not None and s>=0 else ''])
 # Real program writes, matched to copy checks and native trace, including same-value deliveries.
 idx=C.Counter((x['tick'],x['writer'],x['recipient'],x['ptr'],x['pc']) for x in E['copy_checks'] if x['writer']!=x['recipient']);tr=C.Counter((x['tick'],x['uid'],x['child'],x['ptr'],x['pc'],x['reg']) for x in E['trace'] if x['op']==2 and x['arg']==0)
 pairs=C.Counter();changed=C.Counter();directed=C.Counter()
 for p in E['provenance']:
  if p['selfwrite']:continue
  k=(p['tick'],p['writer'],p['recipient'],p['ptr'],p['instruction_pc']);assert idx[k]>0;idx[k]-=1
  tk=k+(p['new'],);assert tr[tk]>0,(label,tk);tr[tk]-=1
  edge=tuple(sorted((p['writer'],p['recipient'])));pairs[edge]+=1;changed[edge]+=p['changed'];directed[p['writer'],p['recipient']]+=1
 assert not any(idx.values())
 births=C.Counter(tuple(sorted(x[2:4])) for x in E['events'] if x[0]=='BIRTH');work=C.Counter(tuple(sorted((x['retired'],x['uid']))) for x in E['work_events'] if x['kind']=='grant' and 'retired' in x);work.update(tuple(sorted(x['pair'])) for x in E['pending_slot_events'] if x['kind']=='charge')
 # Enumerate *all* fixed UID placements in singleton-capacity domain A and capacity-2 domain B.
 # No local allocation rules imposed; occupancy only is a necessary, relaxed admission condition.
 us=sorted(alluids);bit={u:1<<i for i,u in enumerate(us)};U=(1<<len(us))-1;masks={sum(bit[u] for u in group) for group in unique};valid=[];edgekeys=sorted(pairs.keys()|births.keys()|force.keys()|work.keys());weights=[(bit[a],bit[b],pairs[a,b],changed[a,b],births[a,b],force[a,b],work[a,b]) for a,b in edgekeys]
 for m in range(1,U):
  if any((m&x).bit_count()>1 or (x&~m).bit_count()>cap-1 for x in masks):continue
  cost=[0]*5
  for a,b,*w in weights:
   if bool(m&a)!=bool(m&b):cost=[x+y for x,y in zip(cost,w)]
  valid.append((m,*cost))
 assert valid, label
 minima=[min(x[i] for x in valid) for i in range(1,6)]; joint=[x for x in valid if not any(x[1:])];opt=min(valid,key=lambda x:(x[1],x[3],x[4],x[5],x[0]));one=[u for u in us if opt[0]&bit[u]]
 # All resource-domain crossings, not evidence of physical tokens or independence of causal effects.
 cuts=[[label,';'.join(map(str,[u for u in us if m&bit[u]])),*cost] for m,*cost in valid];edges=[[label,a,b,pairs[a,b],changed[a,b],births[a,b],force[a,b],work[a,b]] for a,b in edgekeys]
 result=dict(label=label,ticks=terminal,nodes=len(us),allocations=len(allocations),births=sum(births.values()),retirements=len(release_ticks),occupancy=dict(occupancy),distinct_residencies=len(unique),anonymous_matchings=len(histories),forced_release_alloc=sum(force.values()),program_writes=sum(pairs.values()),changed_program_writes=sum(changed.values()),work_grants=sum(work.values()),tested=(1<<len(us))-2,feasible=len(valid),zero_interface=len(joint),minima=minima,minimum_program_cut=dict(domain_one=one,cost=list(opt[1:])))
 # Canonical paths of anonymous capacity units: start at initial resident and
 # then initial allocations ordered by time. All later handoffs are forced.
 roots=initial+[v for (_,_,v),p in zip(allocations,possible) if all(x<0 for x in p)]
 assert len(roots)==cap and all(len(p)==1 or all(x<0 for x in p) for p in possible)
 successor={}
 for (_,_,v),p in zip(allocations,possible):
  if len(p)==1 and p[0]>=0:assert p[0] not in successor;successor[p[0]]=v
 paths=[];owner={}
 for i,u in enumerate(roots):
  path=[]
  while True:
   assert u not in owner;owner[u]=i;path.append(u)
   if u not in successor:break
   u=successor[u]
  paths.append(path)
 assert set(owner)==alluids
 # Verify the feasible one-unit domains are precisely the resource paths, not
 # an assumption of actual persistent physical token labels.
 assert {m for m,*_ in valid}=={sum(bit[u] for u in path) for path in paths}
 mat=[[sum(n for (u,v),n in directed.items() if owner[u]==i and owner[v]==j) for j in range(cap)] for i in range(cap)]
 assert sum(map(sum,mat))==sum(pairs.values())
 result['resource_paths']=paths;result['directed_program_matrix']=mat
 result['cross_resource_path_program_writes']=sum(mat[i][j] for i in range(cap) for j in range(cap) if i!=j)
 pathrows=[[label,i,';'.join(map(str,path)),j,mat[i][j]] for i,path in enumerate(paths) for j in range(cap)]
 return result,handoff_rows,cuts,edges,pathrows

def write(name,h,r):
 with (T/name).open('w',newline='') as f:w=csv.writer(f,lineterminator='\n');w.writerow(h);w.writerows(r)
def main():
 counts={str(d.relative_to(F)):verify(d) for d in (A,R,P)};counts[str(Q.relative_to(F))+" (both only)"]=verify(Q,"both/")
 c,s=cp(A/'start.json.gz');initial=[_decode(n)['uid'] for n in c['payload']['nodes']];cap=s['capacity'];assert cap==3
 end,e=cp(A/'end.json.gz');E=read(A/'events.json.gz');assert E==norm({k:v for k,v in e.items() if isinstance(v,list)})
 inputs=[('200',E,list(rows(A)),68488)]
 for label,d,start,stop in [('224',P,16384,22132),('225-both',Q/'both',18432,22132),('226',R,57344,68488)]:
  end,n=segverify(d);assert n==stop-start;S=_decode(end['payload']['pool_state']);c0,s0=cp(d/'start.json.gz');assert S['capacity']==cap
  if label=='225-both':
   pre=inputs[1][2][:start];prior=inputs[1][1]
  else:pre=inputs[0][2][:start];prior=E
  # Confirm inherited lifecycle/receipt prefix against archived source, not a fresh natural run.
  for k in ('events','exchange_events','copy_checks','provenance','trace','work_events','pending_slot_events'):
   assert norm(s0[k])==prior[k][:len(s0[k])],(label,k)
  assert [_decode(n)['uid'] for n in c0['payload']['nodes']]==[r[0] for r in pre[-1][1]]
  inputs.append((label,norm({k:v for k,v in S.items() if isinstance(v,list)}),pre+list(suffix(d)),stop))
 result=[];hand=[];cuts=[];edges=[];paths=[]
 for label,e,frames,stop in inputs:
  a,b,c,d,g=analyze(label,e,frames,initial,cap,stop);result.append(a);hand+=b;cuts+=c;edges+=d;paths+=g;print(json.dumps(a),flush=True)
 write('handoffs227.csv',['history','allocation_tick','producer','new_uid','possible_last_release_or_initial','possibilities','forced_retired_uid','gap'],hand)
 write('placements227.csv',['history','capacity_one_uids','cross_program_writes','cross_changed_program_writes','cross_births','cross_forced_handoffs','cross_work_grants'],cuts)
 write('interfaces227.csv',['history','uid_a','uid_b','program_writes','changed_program_writes','births','forced_handoffs','work_grants'],edges)
 write('resource_paths227.csv',['history','source_path','source_uids','target_path','program_writes'],paths)
 # Equal-horizon comparison, using the original prefix, not an additional partition enumeration.
 def limited(e,z):
  return dict(lifecycle=[x for x in e['events'] if x[1]<z and x[0] in ('ALLOC','RECLAIM','BIRTH')],exchange=[x for x in e['exchange_events'] if x['tick']<z],program_pairs=sorted((u,v,n) for (u,v),n in C.Counter((x['writer'],x['recipient']) for x in e['provenance'] if not x['selfwrite'] and x['tick']<z).items()))
 prefix=limited(E,22132); restored=limited(inputs[2][1],22132); modified=limited(inputs[1][1],22132)
 comparison={label:{k:prefix[k]==v[k] for k in prefix} for label,v in [('224',modified),('225-both',restored)]}
 assert all(comparison['225-both'].values()) and not comparison['224']['lifecycle']
 (T/'verified227.json').write_text(json.dumps(dict(equal_horizon_22132=comparison,input_head='e15ea6d3fbf46f07cb7d74fcc1b3068e369c1443',original_manifests=counts,scope='relaxed finite static partition of observed resident histories; anonymous capacity tokens; no dynamics or independent causal intervention',results=result),sort_keys=True,indent=2)+'\n')
if __name__=='__main__':main()
