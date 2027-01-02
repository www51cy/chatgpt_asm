"""Zero-transition search of exact-version conditional propagation from first newborn's final return fields to second newborn.
All simultaneously tracked changed read values substituted; no word overlap; all accepted writers agree. This is not a full alternative trajectory."""
import collections as C,gzip,hashlib,json
from pathlib import Path
import verify_natural_once as v
import organization_trace as o
HERE=Path(__file__).resolve().parent;OUT=HERE/'paired_turnover_05'
FIRST=(1,7);SECOND=(2,8);G12=(0,6)
def load(p):return json.loads(p.read_text())
def run(arm):
 p=OUT/arm;a=load(p/'audit_result.json');r=load(p/'result.json');c=load(p/'start.json')['payload']['config']
 b1,b2=a['organization']['births'];assert tuple(b1['handle'])==FIRST and tuple(b2['handle'])==SECOND
 roots={};labels={};nodes={};metrics=C.Counter();own_production=C.Counter();target_bridge=[];post_birth=[];seen_birth=False;root_uses=C.Counter();initial_root_uses=[];label_timeline=[];last_alive={};pending_candidates=[];last_propagation={};alloc_tick=next(x['tick'] for x in a['life'] if x['kind']=='ALLOC' and tuple(x['handle'])==SECOND)
 for f in b1['final_fields']:
  for l in f['loops']:
   assert tuple(l['middle']['actor'])==G12
   key=(f['field'],l['alternative'])
   roots.setdefault(key,l)
 def stamp(t,k,d,root):return (t,k,*d,*root)
 def serial(k):return ':'.join(map(str,k))
 def add(d,root,alt,t,kind,prev,actor,actual,q):
  n=stamp(t,kind,d,root);nodes[n]=dict(tick=t,kind=kind,target=d,root=root,alternative=alt,actual=actual,parents=prev,actors=actor,proposals=q)
  return (alt,n)
 for seg in r['segments']:
  if seg['first_tick']+seg['count']<b1['tick']:continue
  raw=p/seg['file'];assert v.sha_file(raw)==seg['gzip_sha256']
  for line in gzip.open(raw,'rb'):
   z=json.loads(line);t=z['tick']+1;e=z['event'];pre=e['pre_rel'];post=z['after']['bodies']
   if t<b1['tick']:continue
   for j,f,x,y in e['input_changes']+e['gate_changes']:
    if x!=y:labels.pop((j,pre[j]['epoch'],f//5),None)
   for j,ep in e['releases']:
    for k in list(labels):
     if k[:2]==(j,ep):labels.pop(k)
   gs=C.defaultdict(list);updates={};begin=set()
   for q in e['accepted']:
    if q['kind']=='WRITE':gs[q['target']].append(q)
   for dst,qs in gs.items():
    j,f=divmod(dst,40);target=o.key(j,pre[j],f);actual=qs[0]['value'];prior=v.fs(c,pre[j])[f]
    assert all(q['value']==actual for q in qs)
    if prior==actual:continue
    for candidate in pending_candidates:
     if tuple(candidate['target'])==target and candidate['tick']<t and candidate.get('first_overwrite') is None and pre[j]['status']==1:
      candidate['first_overwrite']=dict(tick=t,before=prior,actual=actual,proposals=qs)
    if target in labels:updates[target]={}
    actors=sorted({o.hid(q['actor'],pre[q['actor']]) for q in qs})
    all_reads={ad for q in qs for ad,_ in q['reads']}
    candidates=set()
    for ad in all_reads:
     u,g=divmod(ad,40);candidates|=set(labels.get(o.key(u,pre[u],g),{}))
    for root in candidates:
     changed={}
     for ad in all_reads:
      u,g=divmod(ad,40);src=o.key(u,pre[u],g);lab=labels.get(src,{}).get(root)
      if lab:changed[ad]=lab
     assert changed
     # Reject if any tracked version also alters any accepted writer's own operation word.
     word_conflict=False
     for q in qs:
      for g in range(q['window'],q['window']+5):
       if root in labels.get(o.key(q['actor'],pre[q['actor']],g),{}):word_conflict=True
     if word_conflict:continue
     vals=[]
     for q in qs:
      assert o.calc(q,q['reads'])==actual
      rs=[[ad,changed[ad][0] if ad in changed else x] for ad,x in q['reads']]
      vals.append(o.calc(q,rs))
     if len(set(vals))!=1 or vals[0]==actual:continue
     prev=sorted({k[1] for k in changed.values()})
     updates.setdefault(target,{})[root]=add(target,root,vals[0],t,'write',prev,actors,actual,qs)
     metrics['propagated_effective_target_root_pairs']+=1
     last_propagation[str(root)]=dict(tick=t,target=target,actual=actual,alternative=vals[0])
     if target[:2]==SECOND and pre[j]['status']==1:pending_candidates.append(dict(tick=t,target=target,root=root,actual=actual,alternative=vals[0],node=updates[target][root][1],first_overwrite=None))
     if FIRST in actors:
      own_production[str(root)]+=1
      for ad,(_,node) in changed.items():
       if nodes[node]['kind']=='birth1':
        root_uses[str(root)]+=1
        if len(initial_root_uses)<12:initial_root_uses.append(dict(tick=t,target=target,root=root,actual=actual,alternative=vals[0]))
     if t>b2['tick'] and SECOND in actors:
      for ad,(_,node) in changed.items():
       if node in second_birth_nodes:
        post_birth.append(dict(tick=t,target=target,root=root,actual=actual,alternative=vals[0],source_birth_field=nodes[node]['target'],node=updates[target][root][1]))
   for d,l in updates.items():
    if l:labels[d]=l
    else:labels.pop(d,None)
   if t==b1['tick']:
    for root,l in roots.items():
     f,alt=root;d=(*FIRST,f);x=v.fs(c,post[FIRST[0]])[f];assert x==l['last']['actual'] and x!=alt
     labels.setdefault(d,{})[root]=add(d,root,alt,t,'birth1',[],[FIRST],x,[])
   if t==b2['tick']:
    second_birth_nodes=set()
    for q in pending_candidates:q['final_birth_value']=v.fs(c,post[SECOND[0]])[q['target'][2]]
    for f in range(40):
     d=(*SECOND,f)
     for root,(alt,node) in labels.get(d,{}).items():
      x=v.fs(c,post[SECOND[0]])[f];assert x==nodes[node]['actual'] and x!=alt
      target_bridge.append(dict(field=f,root=root,actual=x,alternative=alt,node=node));second_birth_nodes.add(node)
    seen_birth=True
   for root in roots:
    n=sum(root in ls for ls in labels.values())
    if n:last_alive[str(root)]=dict(tick=t,fields=n)
   if t in (b1['tick'],alloc_tick,b2['tick'],r['last_tick']):
    label_timeline.append(dict(tick=t,live_fields=len(labels),root_field_pairs=sum(len(x) for x in labels.values())))
 assert seen_birth
 # Keep exact DAG of all second-birth and post-birth witnesses.
 keep=set();todo=[x['node'] for x in target_bridge+post_birth+pending_candidates]
 while todo:
  n=todo.pop()
  if n in keep:continue
  keep.add(n);todo.extend(nodes[n]['parents'])
 out=dict(arm=arm,root_fields=sorted({f for f,_ in roots}),root_count=len(roots),root_own_sensitive_consumptions=dict(root_uses),own_production_by_root=dict(own_production),metrics=dict(metrics),
  second_birth_fields=sorted({x['field'] for x in target_bridge}),second_birth_bridges=target_bridge,second_birth_own_sensitive_consumptions=post_birth,
  direct_root_own_use_examples=initial_root_uses,label_timeline=label_timeline,last_alive=last_alive,last_propagation=last_propagation,pending_candidates=pending_candidates,second_allocation_tick=alloc_tick,witness_dag={serial(n):nodes[n] for n in sorted(keep)},native_calls=0,
  boundary='Only actual versioned effective writes; tracked alternatives propagated simultaneously for same root into actual accepted read sets, conditional on read addresses, word/eligibility/arbitration and nontracked values; no historical counterfactual guarantee. No labels constructed from values that are no longer exact versions. INPUT/GATE effective changes clear label. Failed propagation not absence of every possible bridge.')
 return out
f=run('natural');a=run('intervened')
(OUT/'recursive_bridge.json').write_text(json.dumps(dict(status='POSTBIRTH_TO_NEXT_BIRTH_EXACT_VERSION_CONDITIONAL_BRIDGE',natural=f,intervened=a,native_calls=0),indent=2,sort_keys=True)+'\n')
for x in (f,a):print(x['arm'],'roots',x['root_count'],'first own',x['root_own_sensitive_consumptions'],'all',x['metrics'],'second',x['second_birth_fields'],'second own',len(x['second_birth_own_sensitive_consumptions']))
