"""Exact read-version feedback and conditional product inheritance through G14 release. No advance."""
import collections as C,gzip,hashlib,json
from pathlib import Path
import verify_natural_once as v
import organization_trace as o
from verify_causal_comparison import effective,life
H=Path(__file__).resolve().parent;A=H/'g14_parent_exit_11';G14=(0,7);G15A=(1,8);G15B=(2,9);G15={G15A,G15B}
def load(p):return json.loads(p.read_text())
def sha(b):return hashlib.sha256(b).hexdigest()
def ident(q):return tuple(q['identity'])
def main():
 a=load(A/'audit_result.json');r=load(A/'result.json');seed=load(H/'g15_feedback_causal_10/next_g14_parent_exit_seed.json')
 assert a['status']=='FULL_G14_PARENT_EXIT_RECONSTRUCTION' and a['verified_ticks']==r['committed']
 c=load(A/'start.json')['payload']['config'];start=seed['start'];cut=a['old_release_complete']
 births={b['tick']:b for b in a['life'] if b['kind']=='SEAL'}
 labels={};nodes={};roots={};counts=C.defaultdict(C.Counter);last_alive={};birth_nodes=set();bridges=[];own=[];timeline=[];skipped=C.Counter()
 versions={};direct_links={};birth_direct={};direct_consumers=[];direct_pending=[];exact_old_consumers=[];maxima=C.Counter();coincident=[]
 source_history={};birthmap={tuple(b['handle']):b for b in births.values()};last_tick=start
 def addroot(cohort,d,actual,prior,t,version,writer):
  if prior is None or prior==actual:skipped[cohort]+=1;return
  root=len(roots);key=(t,*d,root)
  roots[root]=dict(cohort=cohort,target=d,actual=actual,alternative=prior,tick=t,version=version,writer=writer)
  nodes[key]=dict(tick=t,target=d,actual=actual,alternative=prior,parents=[],actors=[],read_addresses=[])
  labels.setdefault(d,{})[root]=(prior,key);last_alive[root]=t
 def cohort_name(prefix,writer):
  return prefix+('_g14' if writer==G14 else '_g15a' if writer==G15A else '_g15b' if writer==G15B else '_other')
 def snapshot(t,kind):
  timeline.append(dict(tick=t,kind=kind,cohort_pairs=dict(C.Counter(roots[root]['cohort'] for lab in labels.values() for root in lab))))
 def setversion(d,w,t):
  versions[d]=dict(tick=t,target=d,before=w['before'],value=w['value'],accepted=w['accepted'])
 for w in seed['exact_sole_producer_versions_alive_at_cut']:
  d=tuple(w['target']);writer={ident(q) for q in w['accepted']};assert len(writer)==1;writer=next(iter(writer))
  setversion(d,w,w['tick']);addroot(cohort_name('previous_cut',writer),d,w['value'],w['before'],start,w,writer)
 snapshot(start,'start')
 for seg in r['segments']:
  p=A/seg['file'];assert v.sha_file(p)==seg['gzip_sha256'];dh=hashlib.sha256();n=0
  for line in gzip.open(p,'rb'):
   dh.update(line);n+=1;z=json.loads(line);t=z['tick']+1;assert t==last_tick+1;last_tick=t;e=z['event'];pre=e['pre_rel'];post=z['after']['bodies']
   for j,f,x,y in e['input_changes']+e['gate_changes']:
    if x!=y:
     dst=o.key(j,pre[j],f//5);labels.pop(dst,None);versions.pop(dst,None);direct_links.pop(dst,None)
   for j,ep in e['releases']:
    for table in (labels,versions,direct_links):
     for d in list(table):
      if d[:2]==(j,ep):table.pop(d)
   changes={};vchange={};dchange={}
   eff=effective(c,z)
   for dst,w in eff.items():
    qs=w['accepted'];actual=w['value'];reads={ad for q in qs for ad,_ in q['reads']};actors={ident(q) for q in qs}
    if dst in labels:changes[dst]={}
    if dst in direct_links:dchange[dst]=None
    vchange[dst]=w
    if cut is not None and t>=cut:
     # Direct actual production by a parent using an exact other G15 produced version.
     for ad in reads:
      src=o.key(ad//40,pre[ad//40],ad%40);vv=versions.get(src);qs0=[q for q in qs if any(x==ad for x,_ in q['reads'])]
      if vv is None:continue
      assert all(val==vv['value'] for q in qs0 for x,val in q['reads'] if x==ad)
      writers={ident(q) for q in vv['accepted']}
      if writers=={G14} and vv['tick']<=cut:
       exact_old_consumers.append(dict(tick=t,source=src,source_version=vv,target=dst,actual=actual,actors=sorted(actors),accepted=qs))
      if pre[dst[0]]['status']==1 and len(actors)==1 and actors<=G15 and len(writers)==1 and writers<=G15 and actors!=writers:
       assert list(actors)[0]==tuple(pre[dst[0]]['parent'])
       alt=o.common_alt(qs,ad,vv['before'],actual) if vv['before'] is not None else None
       rec=dict(tick=t,target=dst,source=src,source_version=vv,actual=actual,alternative=alt,writer=list(actors)[0],source_writer=list(writers)[0],accepted=qs)
       direct_pending.append(rec);dchange.setdefault(dst,[])
       if dchange[dst] is None:dchange[dst]=[]
       dchange[dst].append(rec)
      bv=birth_direct.get(src)
      if bv and vv['tick']==bv['tick'] and src[:2] in {ident(q) for q in qs0}:
       altlist=[dict(prior=rec['alternative'],conditional_output=o.common_alt(qs,ad,rec['alternative'],actual)) for rec in bv['links'] if rec['alternative'] is not None]
       direct_consumers.append(dict(tick=t,source=src,target=dst,actual=actual,source_version=vv,links=bv['links'],postbirth_conditional=altlist,accepted=qs))
    # Separate conditional version-DAG propagation, holding other actual reads and words fixed.
    candidates={root for ad in reads for root in labels.get(o.key(ad//40,pre[ad//40],ad%40),{})}
    root_by_addr={}
    for root in candidates:
     cohort=roots[root]['cohort'];rd={ad:labels[o.key(ad//40,pre[ad//40],ad%40)][root] for ad in reads if root in labels.get(o.key(ad//40,pre[ad//40],ad%40),{})}
     if any(root in labels.get(o.key(q['actor'],pre[q['actor']],g),{}) for q in qs for g in range(q['window'],q['window']+5)):
      counts[cohort]['word_overlap_excluded']+=1;continue
     vals=[]
     for q in qs:
      assert o.calc(q,q['reads'])==actual
      vals.append(o.calc(q,[[ad,rd[ad][0] if ad in rd else x] for ad,x in q['reads']]))
     if len(set(vals))!=1 or vals[0]==actual:continue
     parents=sorted({lab[1] for lab in rd.values()});key=(t,*dst,root);assert key not in nodes
     nodes[key]=dict(tick=t,target=dst,actual=actual,alternative=vals[0],parents=parents,actors=sorted(actors),read_addresses=sorted(rd),proposals=qs)
     changes.setdefault(dst,{})[root]=(vals[0],key);counts[cohort]['effective_target_root_pairs']+=1
     root_by_addr[root]=set(rd)
     if pre[dst[0]]['status']==1:counts[cohort]['pending_target_root_pairs']+=1
     for ad,lab in rd.items():
      src=o.key(ad//40,pre[ad//40],ad%40)
      if (src,lab[1]) in birth_nodes and any(ident(q)==src[:2] and any(ad0==ad for ad0,_ in q['reads']) for q in qs):
       own.append(dict(tick=t,source=src,target=dst,root=root,actual=actual,alternative=vals[0],node=key,source_node=lab[1]))
    # Do not treat roots on the same operand as independent: retain possible two-address witnesses only.
    if len(qs)==1 and pre[dst[0]]['status']==1:
     for r1,ad1 in sorted(root_by_addr.items()):
      if roots[r1]['writer']!=G15A:continue
      for r2,ad2 in sorted(root_by_addr.items()):
       if roots[r2]['writer']!=G15B or ad1&ad2:continue
       coincident.append(dict(tick=t,target=dst,root_a=r1,root_b=r2,reads_a=sorted(ad1),reads_b=sorted(ad2),proposal=qs[0]))
   for d,l in changes.items():
    if l:labels[d]=l
    else:labels.pop(d,None)
   for d,w in vchange.items():setversion(d,w,t)
   for d,ls in dchange.items():
    if ls:direct_links[d]=ls
    else:direct_links.pop(d,None)
   if cut is not None and t==cut:
    snapshot(t,'before_exit_root_injection')
    for x in a['exit_all_versions']:
     d=tuple(x['target']);vv=x['version'];writer=tuple(x['sole_writer'])
     assert v.fs(c,post[d[0]])[d[2]]==vv['value'];w=versions.get(d);assert w and w['tick']==vv['tick']+1 and w['value']==vv['value']
     addroot(cohort_name('exit',writer),d,vv['value'],vv['before'],t,vv,writer)
    snapshot(t,'g14_exit')
   if t in births:
    b=births[t];h=tuple(b['handle'])
    for f,actual in enumerate(b['material']):
     d=(*h,f)
     for root,(alt,node) in labels.get(d,{}).items():
      assert actual==nodes[node]['actual'] and alt!=actual
      bridges.append(dict(tick=t,target=d,root=root,actual=actual,alternative=alt,node=node))
      birth_nodes.add((d,node))
     if d in direct_links:
      vv=versions[d];assert vv['value']==actual
      birth_direct[d]=dict(tick=vv['tick'],birth_tick=t,target=d,actual=actual,links=direct_links[d])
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
 out=dict(status='EXACT_G14_EXIT_G15_PRODUCT_AND_COPRODUCTION_DATAFLOW',roots=roots,root_counts=dict(C.Counter(x['cohort'] for x in roots.values())),skipped_no_prior=skipped,counts=dict(counts),timeline=timeline,last_alive=last_alive,
  final_birth_bridges=bridges,own_birth_version_consumers=own,direct_pending_other_g15_version_reads=direct_pending,direct_other_g15_birth_version_links=list(birth_direct.values()),direct_birth_version_own_consumers=direct_consumers,
  exact_old_g14_version_effective_reads_after_exit=exact_old_consumers,two_g15_distinct_address_conditional_pending_witnesses=coincident,
  witness_dag={':'.join(map(str,key)):nodes[key] for key in sorted(keep)},native_calls=0,
  boundary='Actual exact-version readers and writers are factual; conditional alternatives hold other actual words and reads fixed. A pending child is accessible only to its parent, so other G15 contribution requires actual upstream read. Conditional root cohorts and distinct address witnesses do not establish independence of mechanisms or full intervened trajectories.')
 (A/'g16_coproduction_bridge.json').write_text(json.dumps(out,indent=2,sort_keys=True)+'\n')
 print('root counts',out['root_counts'],'timeline',timeline,flush=True)
 print('birth bridges',C.Counter((roots[x['root']]['cohort'],tuple(x['target'][:2])) for x in bridges),'own',C.Counter((roots[x['root']]['cohort'],tuple(x['source'][:2])) for x in own),flush=True)
 print('actual pending direct reads',len(direct_pending),'retained links',len(birth_direct),'actual child consumers',len(direct_consumers),'old reads',len(exact_old_consumers),'distinct conditional inputs',len(coincident),flush=True)
if __name__=='__main__':main()
