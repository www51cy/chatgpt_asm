"""Independent per-tick reconstruction, exact G16/G15 products and both contributor expiries. No candidate calls."""
import collections as C,gzip,hashlib,json,sys,csv
import time as walltime
from pathlib import Path
import verify_natural_once as v
import organization_trace as o
HERE=Path(__file__).resolve().parent;OUT=HERE/'g16_double_exit_12'
START=287652;END=295490;OLD={(1,8),(2,9)};G16=(0,8);SURVIVOR={G16}
def load(p):return json.loads(p.read_text())
def sha(x):return hashlib.sha256(x).hexdigest()
def shape(l,strict=False):
 a=tuple(l['root']['actor']);b=tuple(l['middle']['actor']);roles={a:'A',b:'B'}
 out=[]
 for k in ('root','middle','last'):
  p=l[k];d=tuple(p['target']);x=[p['mode'],sorted({q['raw'][0]-235 if q['raw'][0]>=235 else q['raw'][0]%6 for q in p['accepted']}),roles.get(d[:2],'other')]
  if strict:x.append(d[2])
  out.append(x)
 return v.canon(out)
class Observer(o.Observer):
 def __init__(self):
  super().__init__();self.cut=None;self.after=C.Counter();self.forms=C.Counter();self.strict=C.Counter();self.pending=[];self.before=C.Counter();self.before_strict=C.Counter();self.actor_pairs=C.defaultdict(C.Counter);self.before_examples={};self.after_examples={}
 def example(self,cycle,kind,r):
  super().example(cycle,kind,r)
  if kind!='return_path':return
  if r['pending']:self.pending.append(r)
  if self.cut is None and tuple(r['middle']['actor']) in OLD:
   self.before[shape(r)]+=1;self.before_strict[shape(r,True)]+=1
   self.before_examples.setdefault(shape(r),r)
   self.actor_pairs['old_middle_before'][str((tuple(r['root']['actor']),tuple(r['middle']['actor'])))]+=1
  if self.cut is not None and r['root']['tick']>self.cut and not {tuple(r['root']['actor']),tuple(r['middle']['actor'])}&OLD:
   self.after['new_only_paths']+=1;self.after['pending_paths']+=r['pending'];self.after['firstfill_paths']+=r['firstfill']
   self.forms[shape(r)]+=1;self.strict[shape(r,True)]+=1
   self.after_examples.setdefault(shape(r),r)
   self.actor_pairs['new_only_after'][str((tuple(r['root']['actor']),tuple(r['middle']['actor'])))]+=1
def run(arm,tape):
 folder=OUT
 while not (folder/'start.json').exists() or not (folder/'identity.json').exists():walltime.sleep(1)
 ident=load(folder/'identity.json');c=load(folder/'start.json')['payload']['config'];s=load(folder/'start.json')['payload']['state']
 seed=load(HERE/'g14_parent_exit_11/next_g16_double_contributor_turnover_seed.json')
 assert ident['initial']['start_checkpoint_sha256']==seed['checkpoint_sha256']==v.sha_file(folder/'start.json')==v.checkpoint_sha(c,s)
 for name,hh in ident['pins']['sources'].items():assert v.sha_file(HERE.parents[4]/name)==hh,name
 attempts_digest=hashlib.sha256()
 obs=Observer();versions={};life={};release_times={};births={};versions_at_birth={};own_reads=C.defaultdict(C.Counter);own_examples=C.defaultdict(list);prods=C.defaultdict(C.Counter);prod_examples=C.defaultdict(list);lifecycle=[];pending_writes=C.defaultdict(list);tickrows=[]
 initial_gen={G16:16,(1,8):15,(2,9):15};exit_versions=[]
 for j,b in enumerate(s['bodies']):
  if b['status']:
   h=o.hid(j,b);life[h]=dict(generation=initial_gen[h],parent=b['parent'],start=True)
   for f,x in enumerate(v.fs(c,b)):
    if x is not None:versions[o.key(j,b,f)]=dict(tick=START-1,phase='cut',before=None,value=x,id=[START-1,'cut',j,b['epoch'],f],producers=[])
 def upd(j,b,f,a,n,t,phase,ps=()):
  if a!=n:versions[o.key(j,b,f)]=dict(tick=t,phase=phase,before=a,value=n,id=[t,phase,j,b['epoch'],f],producers=list(ps))
 # Replace cut placeholders with authenticated exact effective G14 and G15 versions from the parent ledger.
 for w in seed['exact_sole_producer_versions_alive_at_cut']:
  dst=tuple(w['target']);vv=versions[dst];assert vv['value']==w['value'] and w['before']!=w['value']
  assert len({tuple(q['identity']) for q in w['accepted']})==1 and all(tuple(q['identity']) in SURVIVOR|OLD for q in w['accepted'])
  versions[dst]=dict(tick=w['tick']-1,phase='write',before=w['before'],value=w['value'],id=[w['tick']-1,'write',*dst],producers=[dict(actor=q['identity'],window=q['window'],raw=q['raw'],reads=q['reads']) for q in w['accepted']])
 direct_birth_consumers=[];sole_birth_fields=[];g16_after_both_release=C.defaultdict(C.Counter);first_post_exit={};pending_by_child=C.defaultdict(C.Counter);exit_all_versions=[];points=0;count=0
 seen_segments=[]
 def stream_segments():
  while True:
   pp=folder/'progress.json'
   if pp.exists():
    for seg in load(pp)['segments'][len(seen_segments):]:
     yield seg;seen_segments.append(seg)
   if (folder/'result.json').exists():
    rr=load(folder/'result.json')
    if len(seen_segments)==len(rr['segments']):return
   walltime.sleep(1)
 for seg in stream_segments():
  fp=folder/seg['file'];assert v.sha_file(fp)==seg['gzip_sha256'] and s['tick']==seg['first_tick']
  dh=hashlib.sha256();num=0
  for line in gzip.open(fp,'rb'):
   dh.update(line);num+=1;z=json.loads(line);t=s['tick'];e=z['event'];pre=e['pre_rel'];post=z['after']['bodies']
   assert z['tick']==t and e['status']=='COMMIT' and e['token']==tape[t-START]
   for receipt in (dict(phase='attempt',tick=t,token=e['token'],before_sha=z['before_sha']),dict(phase='return',tick=t,status='COMMIT',after_sha=z['after_sha'])):
    attempts_digest.update((v.canon(receipt)+'\n').encode())
   v.verify(dict(z,config=c,before=s));count+=1
   i0=[v.fs(c,b) for b in s['bodies']];i1=[v.fs(c,b) for b in pre];i2=[v.fs(c,b) for b in post]
   ch=C.defaultdict(list);gates=C.defaultdict(set)
   for j,f,a,b in e['input_changes']:ch[j].append((f,a,b))
   for j,f,a,b in e['gate_changes']:
    if a!=b:gates[j].add(f//5)
   for j,b in enumerate(pre):
    if b['status'] not in (2,3):continue
    buf=s['bodies'][j]['trits'].copy();fs=set()
    for f,a,n in ch[j]:
     assert buf[f]==a;buf[f]=n
     if a!=n:fs.add(f//5)
    for f in fs|gates[j]:
     x=v.val(buf[f*5:f*5+5]);upd(j,b,f,i0[j][f],x,t,'input')
     if f in gates[j]:upd(j,b,f,x,i1[j][f],t,'gate')
     else:assert x==i1[j][f]
   for j,ep in e['releases']:
    h=(j,ep);release_times[h]=t+1;lifecycle.append(dict(kind='RELEASE',tick=t+1,handle=h))
   if obs.cut is None and OLD<=set(release_times):obs.cut=t+1
   groups=C.defaultdict(list);updates=[]
   for q in e['accepted']:
    if q['kind']=='WRITE':groups[('WRITE',q['target'])].append(q)
   after_cut=obs.cut is not None and t+1>obs.cut
   effect=0
   for (_,addr),qs in groups.items():
    j,f=divmod(addr,40);p=i1[j][f];x=i2[j][f];assert all(q['value']==x for q in qs)
    if p==x:continue
    effect+=1;dst=o.key(j,pre[j],f);actors={o.hid(q['actor'],pre[q['actor']]) for q in qs}
    ps=[dict(actor=o.hid(q['actor'],pre[q['actor']]),window=q['window'],raw=q['raw'],reads=q['reads']) for q in qs]
    updates.append((j,pre[j],f,p,x,t,'write',ps))
    if pre[j]['status']==1:
     pending_writes[dst].append(dict(tick=t+1,before=p,value=x,actors=sorted(actors)))
     pm=pending_by_child[str(dst[:2])];pm['effective_targets']+=1;pm['first_fills']+=p is None
     for actor in actors:
      pm[str(actor)+'_effective_targets']+=1;pm[str(actor)+'_first_fills']+=p is None;pm[str(actor)+'_sole_effective_targets']+=actors=={actor}
    if after_cut:
     assert not OLD&actors
     for actor in actors&SURVIVOR:
      g=g16_after_both_release[str(actor)];g['effective_targets']+=1;g['sole_effective_targets']+=actors=={actor};g['pending_targets']+=pre[j]['status']==1;g['pending_first_fills']+=pre[j]['status']==1 and p is None
      first_post_exit.setdefault(str(actor),dict(tick=t+1,target=dst,before=p,value=x,accepted=qs))
    for actor in actors:
     k=str(actor);m=prods[k];m['effective_targets']+=1;m['after_old_release']+=after_cut;m['sole_targets']+=actors=={actor}
     m['self_targets']+=dst[:2]==actor;m['other_targets']+=dst[:2]!=actor;m['pending_targets']+=pre[j]['status']==1
     m['pending_firstfill']+=pre[j]['status']==1 and p is None
     m['relative_only']+=all(q['raw'][0]>=235 for q in qs if o.hid(q['actor'],pre[q['actor']])==actor)
     ownqs=[q for q in qs if o.hid(q['actor'],pre[q['actor']])==actor]
     if len(prod_examples[k])<3:prod_examples[k].append(dict(tick=t+1,target=dst,before=p,after=x,accepted=ownqs))
     # Check exact same version as at birth, phase-sensitive and identity-sensitive, not mere equal values.
     for read_addr in sorted(set(a for q in ownqs for a,_ in q['reads'])):
      u,g=divmod(read_addr,40);src=o.key(u,pre[u],g);vv=versions.get(src);bv=versions_at_birth.get(src)
      if actor!=src[:2] or not bv or not vv or vv['id']!=bv['id']:continue
      assert all(a!=read_addr or z0==vv['value'] for q in ownqs for a,z0 in q['reads'])
      co=own_reads[k];co['exact_birth_version_effective_target_reads']+=1
      if vv['phase']=='write' and len({tuple(q['actor']) for q in vv['producers']})==1:
       rec=dict(tick=t+1,child=actor,source=src,source_version=vv,target=dst,actual=x,accepted=qs,condition_if_prewrite=o.common_alt(qs,read_addr,vv['before'],x) if vv['before'] is not None and len(actors)==1 else None)
       direct_birth_consumers.append(rec)
      co['after_old_release']+=after_cut
      if vv['phase']=='write' and vv['before'] is not None and len(actors)==1:
       alt=o.common_alt(qs,read_addr,vv['before'],x)
       if alt is not None:
        co['conditional_sensitive_to_prewrite']+=1
        if len(own_examples[k])<12:own_examples[k].append(dict(tick=t+1,source=src,source_version=vv,output=dst,actual=x,alternative=alt,proposals=qs))
   obs.observe(t,pre,post,groups,versions,life,updates)
   for u in updates:upd(*u)
   if obs.cut==t+1:
    for j,b in enumerate(post):
     if b['status'] not in (1,2,3):continue
     for f,x in enumerate(i2[j]):
      if x is None:continue
      src=o.key(j,b,f);vv=versions.get(src);link=obs.links.get(src)
      if vv is None:continue
      assert vv['value']==x
      ps={tuple(q['actor']) for q in vv['producers']}
      loops=[l for l in (link['loops'] if link and link['id']==vv['id'] else []) if OLD & {tuple(l['root']['actor']),tuple(l['middle']['actor'])}]
      if vv['phase']=='write' and len(ps)==1 and vv['before'] is not None:exit_all_versions.append(dict(target=src,version=vv,sole_writer=list(ps)[0]))
      if (bool(ps) and ps<=OLD and vv['before'] is not None) or loops:
       exit_versions.append(dict(target=src,version=vv,old_sole_writer=bool(ps) and ps<=OLD,return_paths=loops))
   seen=set()
   for q in e['accepted']:
    if q['kind'] not in ('ALLOC','SEAL'):continue
    j=q['target'];b=post[j];h=o.hid(j,b);parent=tuple(b['parent']);k=(q['kind'],h)
    if k in seen:continue
    seen.add(k);entry=dict(kind=q['kind'],tick=t+1,handle=h,parent=parent)
    if q['kind']=='ALLOC':
     life[h]=dict(generation=life[parent]['generation']+1,parent=parent,start=False)
    else:
     assert h in life;material=i2[j];assert all(x is not None for x in material)
     vs={}
     for f,x in enumerate(material):
      src=o.key(j,b,f);vv=versions[src];assert vv['value']==x
      vs[f]=vv;versions_at_birth[src]=vv
     for f,vv in vs.items():
      if vv['phase']=='write' and len({tuple(q['actor']) for q in vv['producers']})==1:
       sole_birth_fields.append(dict(child=h,birth_tick=t+1,field=f,version=vv))
     entry.update(generation=life[h]['generation'],material=material,final_versions=vs);births[h]=entry
     obs.seal(t,j,b,versions,life)
    lifecycle.append(entry)
   tickrows.append(dict(tick=t+1,old_released=len(OLD&set(release_times)),effective_targets=effect,occupied=sum(b['status']!=0 for b in post),live=sum(b['status']==2 for b in post)))
   s=z['after']
  assert num==seg['count'] and dh.hexdigest()==seg['logical_sha256'] and v.checkpoint_sha(c,s)==seg['end_checkpoint_sha256']
  print(arm,'verified',count,'tick',s['tick'],flush=True)
 r=load(folder/'result.json');assert r['reason'] in ('BUDGET','EXTINCTION') and r['attempted']==r['committed']<=7838
 while not (folder/'attempts_identity.json').exists():walltime.sleep(1)
 ar=(folder/'attempts.jsonl.gz').read_bytes();ai=load(folder/'attempts_identity.json')
 assert sha(ar)==ai['gzip_sha256'] and sha(gzip.decompress(ar))==ai['logical_sha256']==attempts_digest.hexdigest()
 assert r['natural_calls']==r['attempted'] and r['counterfactual_calls']==r['old_native_calls']==0
 assert count==r['committed'] and s['tick']==r['last_tick']==START+count and v.checkpoint_sha(c,s)==v.sha_file(folder/'end.json')==r['terminal_sha256']
 org=obs.result()
 # Exact last pending write disposition, including pending-only, not sealed.
 disposition=[]
 for path in obs.pending:
  dst=tuple(path['last']['target']);writes=pending_writes[dst];time=path['last']['tick']
  later=[w for w in writes if w['tick']>time]
  at_birth=dst[:2] in births and births[dst[:2]]['final_versions'][dst[2]]['tick']+1==time
  disposition.append(dict(target=dst,tick=time,first_overwrite=later[0] if later else None,final_at_birth=at_birth))
 out=dict(status='FULL_G16_DOUBLE_EXIT_RECONSTRUCTION',arm=arm,verified_ticks=count,additional_candidate_calls=0,
  releases=[dict(handle=h,tick=t) for h,t in release_times.items()],old_release_complete=obs.cut,life=lifecycle,productions=dict(prods),production_examples=dict(prod_examples),
  birth_exact_version_consumption=dict(own_reads),birth_consumer_examples=dict(own_examples),organization=org,organization_after_both_release=dict(obs.after),post_release_forms=dict(obs.forms),post_release_strict_forms=dict(obs.strict),
  pending_disposition=disposition,old_middle_before_paths=sum(obs.before.values()),old_middle_before_forms=len(obs.before),old_middle_before_strict_forms=len(obs.before_strict),role_pair_counts=dict(obs.actor_pairs),common_role_forms=len(set(obs.before)&set(obs.forms)),common_strict_role_forms=len(set(obs.before_strict)&set(obs.strict)),exit_versions=exit_versions,common_examples=[dict(shape=x,before=obs.before_examples[x],after=obs.after_examples[x]) for x in sorted(set(obs.before)&set(obs.forms))[:20]],terminal_sha256=r['terminal_sha256'],terminal=s,
  sole_birth_fields=sole_birth_fields,sole_birth_consumers=direct_birth_consumers,g16_after_both_release=dict(g16_after_both_release),first_post_exit=first_post_exit,pending_by_child=dict(pending_by_child),exit_all_versions=exit_all_versions,
  boundary='70 exact prior effective G16/G15 products imported at cut; all other old materials opaque. Conditional local arithmetic is not a new intervention; actual per-tick reconstruction shares frozen ROM. Release window excludes second G15 release tick. Same-valued writes never create new version. Birth fields/consumption verified by exact version, not merely numerical equality.' )
 (folder/'audit_result.json').write_text(json.dumps(out,indent=2,sort_keys=True)+'\n')
 with (folder/'tick_summary.csv').open('w') as f:
  w=csv.DictWriter(f,fieldnames=list(tickrows[0]));w.writeheader();w.writerows(tickrows)
 print(arm,'release',out['releases'],'births',[(b['handle'],b['parent'],b['tick']) for b in lifecycle if b['kind']=='SEAL'],'after',out['organization_after_both_release'],flush=True)
 return out

def main(src):
 x=json.loads(gzip.decompress(Path(src).read_bytes()));tape=dict(x['payload']['pool_state']['items'])['_input_tape'];assert sha(tape.encode())=='0e38f9619b72950fb391ac99b4e22483b7f1c25b478dc43cc1fcd1827dec5063'
 tape=list(map(ord,tape[13700:21538]));seed=load(HERE/'g14_parent_exit_11/next_g16_double_contributor_turnover_seed.json');assert len(tape)==7838 and sha(''.join(map(chr,tape)).encode())==seed['tape_slice_utf8_sha256']
 run('natural',tape)
if __name__=='__main__':main(sys.argv[1])
