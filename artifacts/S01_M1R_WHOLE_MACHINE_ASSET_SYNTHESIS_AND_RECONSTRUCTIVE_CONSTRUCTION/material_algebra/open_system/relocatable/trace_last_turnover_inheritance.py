"""Trace exact old-collaborator output/return versions resident at release through new birth.
No machine transitions. Conditional same-rule read substitutions, actual word/eligibility fixed."""
import collections as C,gzip,json,hashlib,sys
from pathlib import Path
import verify_natural_once as v
import organization_trace as o
HERE=Path(__file__).resolve().parent;OUT=HERE/'last_producer_turnover_06';OLD=(0,6)
def load(p):return json.loads(p.read_text())
def serialize(k):return ':'.join(map(str,k))
def run():
 a=load(OUT/'audit_result.json');r=load(OUT/'result.json');c=load(OUT/'start.json')['payload']['config'];cut=a['old_release_complete']
 assert a['verified_ticks']==r['committed'] and cut is not None
 labels={};nodes={};roots={};pending=[];birth_bridges=[];birth_nodes=set();own_post=[];last_alive={};last_change={};counts=C.Counter();kill=C.Counter();role_counts=C.defaultdict(C.Counter);timeline=[]
 def add(d,root,alt,t,kind,prev,actor,actual,qs):
  n=(t,kind,*d,root);assert n not in nodes
  nodes[n]=dict(tick=t,kind=kind,target=d,root=root,alternative=alt,actual=actual,parents=prev,actors=actor,proposals=qs)
  return alt,n
 for rec in a['exit_versions']:
  d=tuple(rec['target']);vv=rec['version'];alts=C.defaultdict(list)
  if rec['old_sole_writer'] and vv['phase']=='write' and vv['before'] is not None and vv['before']!=vv['value']:
   alts[vv['before']].append('old_direct_write')
  for l in rec['return_paths']:
   if l['alternative']!=vv['value']:alts[l['alternative']].append('old_involved_return_loop')
  for alt,types in sorted(alts.items()):
   root=len(roots);roots[root]=dict(target=d,actual=vv['value'],alternative=alt,types=sorted(set(types)),version=vv,return_paths=[l for l in rec['return_paths'] if l['alternative']==alt])
   labels.setdefault(d,{})[root]=add(d,root,alt,cut,'release_root',[],[],vv['value'],[])
 def checkpoint(t,kind):
  timeline.append(dict(tick=t,kind=kind,live_fields=len(labels),root_field_pairs=sum(len(x) for x in labels.values())))
 checkpoint(cut,'release')
 births={tuple(b['handle']):b for b in a['life'] if b['kind']=='SEAL' and b['tick']>cut}
 for seg in r['segments']:
  if seg['first_tick']+seg['count']<=cut:continue
  p=OUT/seg['file'];assert v.sha_file(p)==seg['gzip_sha256']
  for line in gzip.open(p,'rb'):
   z=json.loads(line);t=z['tick']+1
   if t<=cut:continue
   e=z['event'];pre=e['pre_rel'];post=z['after']['bodies']
   for j,f,x,y in e['input_changes']+e['gate_changes']:
    if x!=y:
     d=(j,pre[j]['epoch'],f//5)
     for root in labels.get(d,{}):kill['input_gate_root_field']+=1
     labels.pop(d,None)
   for j,ep in e['releases']:
    for d in list(labels):
     if d[:2]==(j,ep):kill['released_root_field']+=len(labels.pop(d))
   gs=C.defaultdict(list);updates={}
   for q in e['accepted']:
    if q['kind']=='WRITE':gs[q['target']].append(q)
   for target,qs in gs.items():
    j,f=divmod(target,40);dst=o.key(j,pre[j],f);actual=qs[0]['value'];old=v.fs(c,pre[j])[f]
    assert all(q['value']==actual for q in qs)
    if old==actual:continue
    for b in pending:
     if tuple(b['target'])==dst and b['tick']<t and b['overwrite'] is None and pre[j]['status']==1:
      b['overwrite']=dict(tick=t,before=old,actual=actual,proposals=qs)
    if dst in labels:updates[dst]={}
    actors=sorted({o.hid(q['actor'],pre[q['actor']]) for q in qs});reads={ad for q in qs for ad,_ in q['reads']};candidates=set()
    for ad in reads:
     u,g=divmod(ad,40);candidates|=set(labels.get(o.key(u,pre[u],g),{}))
    for root in candidates:
     changed={}
     for ad in reads:
      u,g=divmod(ad,40);lab=labels.get(o.key(u,pre[u],g),{}).get(root)
      if lab:changed[ad]=lab
     if any(root in labels.get(o.key(q['actor'],pre[q['actor']],g),{}) for q in qs for g in range(q['window'],q['window']+5)):
      counts['word_overlap_excluded']+=1;continue
     vals=[]
     for q in qs:
      assert o.calc(q,q['reads'])==actual
      vals.append(o.calc(q,[[ad,changed[ad][0] if ad in changed else x] for ad,x in q['reads']]))
     if len(set(vals))!=1 or vals[0]==actual:counts['not_common_sensitive']+=1;continue
     prev=sorted({y[1] for y in changed.values()});lab=add(dst,root,vals[0],t,'write',prev,actors,actual,qs)
     updates.setdefault(dst,{})[root]=lab
     counts['effective_target_root_pairs']+=1;role_counts[str(root)][str(actors)]+=1
     last_change[root]=dict(tick=t,target=dst,actual=actual,alternative=vals[0])
     if pre[j]['status']==1:pending.append(dict(tick=t,target=dst,root=root,actual=actual,alternative=vals[0],node=lab[1],overwrite=None))
     for ad,(_,node) in changed.items():
      u,g=divmod(ad,40);src=o.key(u,pre[u],g)
      if node in birth_nodes and any(o.hid(q['actor'],pre[q['actor']])==src[:2] and any(x==ad for x,_ in q['reads']) for q in qs):own_post.append(dict(tick=t,target=dst,root=root,actual=actual,alternative=vals[0],node=lab[1],source=src))
   for d,l in updates.items():
    kill['effective_write_unpropagated_root_field']+=len(set(labels.get(d,{}))-set(l))
    if l:labels[d]=l
    else:labels.pop(d,None)
   for h,b in births.items():
    if b['tick']!=t:continue
    checkpoint(t,'birth')
    for f,x in enumerate(b['material']):
     d=(*h,f)
     for root,(alt,node) in labels.get(d,{}).items():
      assert nodes[node]['actual']==x and x!=alt
      birth_bridges.append(dict(tick=t,target=d,root=root,actual=x,alternative=alt,node=node));birth_nodes.add(node)
   for q in e['accepted']:
    if q['kind']=='ALLOC':checkpoint(t,'allocation')
   for d,l in labels.items():
    for root in l:last_alive[root]=t
   if not labels and timeline[-1]['kind']!='all_roots_lost' and not any(x['kind']=='all_roots_lost' for x in timeline):checkpoint(t,'all_roots_lost')
 checkpoint(r['last_tick'],'end')
 keep=set();todo=[x['node'] for x in pending+birth_bridges+own_post]
 while todo:
  n=todo.pop()
  if n in keep:continue
  keep.add(n);todo.extend(nodes[n]['parents'])
 out=dict(status='EXACT_EXIT_VERSION_CONDITIONAL_INHERITANCE',release_tick=cut,roots=roots,roots_count=len(roots),counts=counts,coverage=kill,actor_roles=dict(role_counts),timeline=timeline,last_alive=last_alive,last_effective_propagation=last_change,
 pending_contributions=pending,final_birth_contributions=birth_bridges,own_postbirth_consumption=own_post,witness_dag={serialize(n):nodes[n] for n in sorted(keep)},native_calls=0,
 boundary='Actual exact old-collaborator produced or return-loop versions held at release. Conditional local propagation of simultaneous tracked read changes; actual program word, eligibility and nontracked inputs fixed. Missing bridge is a bounded result, not general negative or full trajectory counterfactual.')
 (OUT/'exit_inheritance.json').write_text(json.dumps(out,indent=2,sort_keys=True)+'\n')
 print('exit roots',len(roots),'counts',dict(counts),'pending',len(pending),'birth',len(birth_bridges),'own',len(own_post),'timeline',timeline,flush=True)
if __name__=='__main__':run()
