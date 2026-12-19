import json,sys,copy
from pathlib import Path
from prior import DriftProbe
from run import tape
N=65000

def state(p):
 return [(u,tuple(getattr(n,k) if k!='mem' else tuple(n.mem) for k in n.__slots__)) for u,n in p.nodes.items()]
def active(p):return {p.active_key(n) for n in p.nodes.values()}-{None}
def run(out):
 s=tape('T3');p=DriftProbe(s);changes=[];prev=(set(),set());witness=None;retired=None;blocks=[];firstval=None
 for t in range(N):
  before=len(p.blocks);old=active(p);p.step(t);new=active(p)
  if (set(p.validated),new)!=prev:
   changes.append(dict(tick=t,validated=sorted(p.validated),active=sorted(new),leases=[(k,len(v)) for k,v in sorted(p.leases.items())]));prev=(set(p.validated),new)
  if p.blocks[before:]:blocks.extend(p.blocks[before:]);witness=witness if witness is not None else t
  if firstval is None and p.validated:firstval=t
  if retired is None and old-new:retired=(t+1,sorted(old-new)[0])
 print('baseline',firstval,witness,retired,len(blocks),flush=True)
 assert witness is not None and retired is not None
 a=DriftProbe(s)
 for t in range(witness):a.step(t)
 block=blocks[0];uid=block['uid'];key=a.active_key(a.nodes[uid]);assert key and block['address'] in a.leases[key]
 arms={'control':a,'validated_remove':copy.deepcopy(a),'lease_cell_remove':copy.deepcopy(a),'sham':copy.deepcopy(a)}
 arms['validated_remove'].validated.remove(key);arms['lease_cell_remove'].leases[key].remove(block['address'])
 # sham removes then restores the same cell before stepping
 arms['sham'].leases[key].remove(block['address']);arms['sham'].leases[key].add(block['address'])
 results={};first={};birth_witness={k:[] for k in arms};control=a;cut=witness;end=min(N,cut+12000)
 for t in range(cut,end):
  for name,q in arms.items():
   ec=len(q.events);q.step(t)
   for e in q.events[ec:]:
    if e[0]=='BIRTH':birth_witness[name].append(dict(event=e,memory=list(q.nodes[e[3]].mem)))
   if t==cut:results[name]={'node_state':state(q),'blocks_at_tick':[x for x in q.blocks if x['tick']==t],'gate_at_tick':[x for x in q.generic_writes if x['tick']==t],'validated':sorted(q.validated),'leases':[(k,sorted(v)) for k,v in sorted(q.leases.items())]}
  for name,q in arms.items():
   if state(q)!=state(control) and name not in first:first[name]=t
 print('intervention',first,flush=True)
 rcut,rkey=retired;a=DriftProbe(s)
 for t in range(rcut):a.step(t)
 b=copy.deepcopy(a);assert rkey not in active(a);b.validated.discard(rkey);b.leases.pop(rkey,None);reactivations=[];div=None;eventdiv=None
 for t in range(rcut,N):
  a.step(t);b.step(t)
  if rkey in active(a):reactivations.append(t)
  if state(a)!=state(b) and div is None:div=t
  if (a.events!=b.events or a.removed!=b.removed) and eventdiv is None:eventdiv=t
 result=dict(horizon=N,first_validation=firstval,first_block=block,key=key,baseline_blocks=len(blocks),lifecycle=changes,intervention_cut=cut,intervention_end=end,first_node_divergence=first,first_tick=results,birth_witness=birth_witness,arm_terminal={k:dict(nodes=state(q),validated=sorted(q.validated),leases=[(x,sorted(v)) for x,v in sorted(q.leases.items())]) for k,q in arms.items()},arm_births={k:[e[1] for e in q.events if e[0]=='BIRTH'] for k,q in arms.items()},retired=dict(cut=rcut,key=rkey,reactivations=reactivations,first_node_divergence=div,first_event_divergence=eventdiv,births=[e[1] for e in a.events if e[0]=='BIRTH'],removed=a.removed))
 out.write_text(json.dumps(result,ensure_ascii=False,indent=2));print('DONE',cut,end,first,retired,div,eventdiv,flush=True)
if __name__=='__main__':run(Path(sys.argv[1]))
