"""Exact-version conditional dataflow across the two old-body exits and G15 births.
All operations and non-labelled reads fixed to actual archived trajectory; zero advance calls."""
import collections as C,gzip,hashlib,json
from pathlib import Path
import verify_natural_once as v
import organization_trace as o
from verify_causal_comparison import effective
H=Path(__file__).resolve().parent;A=H/'g14_successor_turnover_09';G14=(0,7);FIRST=(1,8);SECOND=(2,9)
def load(p):return json.loads(p.read_text())
def sha(b):return hashlib.sha256(b).hexdigest()
def main():
 a=load(A/'audit_result.json');r=load(A/'result.json');seed=load(H/'pending_factorial_08/next_g14_turnover_seed.json')
 assert a['status']=='FULL_G14_SUCCESSOR_TURNOVER_RECONSTRUCTION' and a['verified_ticks']==r['committed']==6930
 c=load(A/'start.json')['payload']['config'];start=seed['start'];cut=a['old_release_complete']
 births={b['tick']:b for b in a['life'] if b['kind']=='SEAL'};assert [b['handle'] for b in births.values()]==[list(FIRST),list(SECOND)]
 labels={};nodes={};roots={};counts=C.defaultdict(C.Counter);last_alive={};birth_nodes=set();bridges=[];own=[];timeline=[];skipped=C.Counter();last_tick=start
 def addroot(cohort,d,actual,prior,t,version):
  if prior is None or prior==actual:skipped[cohort]+=1;return
  root=len(roots);key=(t,*d,root)
  roots[root]=dict(cohort=cohort,target=d,actual=actual,alternative=prior,tick=t,version=version)
  nodes[key]=dict(tick=t,target=d,actual=actual,alternative=prior,parents=[],actors=[],via_first_child=False)
  labels.setdefault(d,{})[root]=(prior,key);last_alive[root]=t
 def snapshot(t,kind):
  timeline.append(dict(tick=t,kind=kind,cohort_pairs=dict(C.Counter(roots[root]['cohort'] for lab in labels.values() for root in lab))))
 for w in seed['exact_g14_postbirth_products_alive_at_cut']:
  d=tuple(w['target']);assert all(tuple(q['identity'])==G14 for q in w['accepted'])
  addroot('previous_cut',d,w['value'],w['before'],start,w)
 snapshot(start,'start')
 for seg in r['segments']:
  p=A/seg['file'];assert v.sha_file(p)==seg['gzip_sha256'];dh=hashlib.sha256();n=0
  for line in gzip.open(p,'rb'):
   dh.update(line);n+=1;z=json.loads(line);t=z['tick']+1;assert t==last_tick+1;last_tick=t;e=z['event'];pre=e['pre_rel'];post=z['after']['bodies']
   for j,f,x,y in e['input_changes']+e['gate_changes']:
    if x!=y:labels.pop(o.key(j,pre[j],f//5),None)
   for j,ep in e['releases']:
    for d in list(labels):
     if d[:2]==(j,ep):labels.pop(d)
   changes={}
   for dst,w in effective(c,z).items():
    qs=w['accepted'];actual=w['value'];reads={ad for q in qs for ad,_ in q['reads']}
    if dst in labels:changes[dst]={}
    candidates={root for ad in reads for root in labels.get(o.key(ad//40,pre[ad//40],ad%40),{})}
    for root in candidates:
     cohort=roots[root]['cohort'];rd={ad:labels[o.key(ad//40,pre[ad//40],ad%40)][root] for ad in reads if root in labels.get(o.key(ad//40,pre[ad//40],ad%40),{})}
     if any(root in labels.get(o.key(q['actor'],pre[q['actor']],g),{}) for q in qs for g in range(q['window'],q['window']+5)):
      counts[cohort]['word_overlap_excluded']+=1;continue
     vals=[]
     for q in qs:
      assert o.calc(q,q['reads'])==actual
      vals.append(o.calc(q,[[ad,rd[ad][0] if ad in rd else x] for ad,x in q['reads']]))
     if len(set(vals))!=1 or vals[0]==actual:continue
     parents=sorted({lab[1] for lab in rd.values()});actors=sorted({tuple(q['identity']) for q in qs})
     key=(t,*dst,root);assert key not in nodes
     via=FIRST in actors or any(nodes[p]['via_first_child'] for p in parents)
     nodes[key]=dict(tick=t,target=dst,actual=actual,alternative=vals[0],parents=parents,actors=actors,via_first_child=via,proposals=qs)
     changes.setdefault(dst,{})[root]=(vals[0],key);counts[cohort]['effective_target_root_pairs']+=1
     if pre[dst[0]]['status']==1:counts[cohort]['pending_target_root_pairs']+=1
     for ad,lab in rd.items():
      src=o.key(ad//40,pre[ad//40],ad%40)
      if (src,lab[1]) in birth_nodes and any(tuple(q['identity'])==src[:2] and any(ad0==ad for ad0,_ in q['reads']) for q in qs):
       own.append(dict(tick=t,source=src,target=dst,root=root,actual=actual,alternative=vals[0],node=key,via_first_child=via,source_node=lab[1]))
   for d,l in changes.items():
    if l:labels[d]=l
    else:labels.pop(d,None)
   if t==cut:
    snapshot(t,'before_inject_second_exit')
    for x in a['exit_versions']:
     if not x['old_sole_writer']:continue
     d=tuple(x['target']);vv=x['version'];assert v.fs(c,post[d[0]])[d[2]]==vv['value']
     addroot('second_exit_g14',d,vv['value'],vv['before'],t,vv)
    snapshot(t,'second_exit')
   if t in births:
    b=births[t];h=tuple(b['handle'])
    if h==FIRST:
     for x in a['direct_g14_birth_fields']:
      if tuple(x['child'])!=FIRST:continue
      d=(*h,x['field']);vv=x['version'];assert b['material'][x['field']]==vv['value']
      addroot('first_child_birth_g14',d,vv['value'],vv['before'],t,vv)
    for f,actual in enumerate(b['material']):
     d=(*h,f)
     for root,(alt,node) in labels.get(d,{}).items():
      assert actual==nodes[node]['actual'] and alt!=actual
      bridges.append(dict(tick=t,target=d,root=root,actual=actual,alternative=alt,node=node,via_first_child=nodes[node]['via_first_child']))
      birth_nodes.add((d,node))
    snapshot(t,'birth_'+str(h))
   for lab in labels.values():
    for root in lab:last_alive[root]=t
  assert n==seg['count'] and dh.hexdigest()==seg['logical_sha256']
 assert last_tick==r['last_tick']
 snapshot(last_tick,'end')
 keep=set();todo=[x['node'] for x in bridges+own]+[x['source_node'] for x in own]
 while todo:
  n=todo.pop()
  if n in keep:continue
  keep.add(n);todo.extend(nodes[n]['parents'])
 out=dict(status='EXACT_G14_PRODUCT_CONDITIONAL_SUCCESSOR_DATAFLOW',roots=roots,root_counts=dict(C.Counter(x['cohort'] for x in roots.values())),skipped_no_prior=skipped,counts=dict(counts),timeline=timeline,last_alive=last_alive,final_birth_bridges=bridges,own_birth_version_consumers=own,witness_dag={':'.join(map(str,key)):nodes[key] for key in sorted(keep)},native_calls=0,
    boundary='Independent arithmetic under actual accepted words and nonlabelled reads fixed; simultaneous tracked read substitutions, same-value and word overlap excluded. Source roots with absent prior excluded. Exact versions and actual accepted readers are factual; substituted outputs are conditional, not actual intervened trajectories; no general functional identity or necessity.')
 (A/'g14_recursive_bridge.json').write_text(json.dumps(out,indent=2,sort_keys=True)+'\n')
 print('root counts',out['root_counts'],'skips',skipped,'timeline',timeline,flush=True)
 print('birth bridges',C.Counter((roots[x['root']]['cohort'],tuple(x['target'][:2]),x['via_first_child']) for x in bridges),'own',C.Counter((roots[x['root']]['cohort'],tuple(x['source'][:2]),x['via_first_child']) for x in own),flush=True)
 print('first->second bridges',[(x['root'],x['target'],x['actual'],x['alternative']) for x in bridges if roots[x['root']]['cohort']=='first_child_birth_g14' and tuple(x['target'][:2])==SECOND and x['via_first_child']],flush=True)
if __name__=='__main__':main()
