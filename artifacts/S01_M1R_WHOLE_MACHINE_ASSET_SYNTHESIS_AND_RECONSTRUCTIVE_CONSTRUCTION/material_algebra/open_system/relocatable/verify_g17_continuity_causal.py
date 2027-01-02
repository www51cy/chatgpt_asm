"""Independent reconstruction of matched G17 birth continuity trajectories. No candidate calls."""
import collections as C,gzip,hashlib,json,csv
from pathlib import Path
import verify_natural_once as v
import organization_trace as o
from verify_causal_comparison import effective,modes,life,field
H=Path(__file__).resolve().parent;F=H/'g16_double_exit_12';A=H/'g17_continuity_causal_13'
START=291141;END=292135;CHILD=(2,10);ROOT=(1,9,17)
def load(p):return json.loads(p.read_text())
def sha(b):return hashlib.sha256(b).hexdigest()
seed=load(F/'next_g17_birth_continuity_causal_seed.json');c=seed['factual_checkpoint']['payload']['config']
def read(folder,arm):
 s=seed[arm+'_checkpoint']['payload']['state'];r=load(folder/'result.json');out=[];dh=hashlib.sha256()
 for seg in r['segments']:
  if seg['first_tick']+seg['count']<START or seg['first_tick']>=END:continue
  fp=folder/seg['file'];assert v.sha_file(fp)==seg['gzip_sha256'];h=hashlib.sha256();n=0
  for line in gzip.open(fp,'rb'):
   h.update(line);n+=1;z=json.loads(line)
   if z['tick']+1==START:assert z['after']==s and z['after_sha']==v.checkpoint_sha(c,s)
   if not START<=z['tick']<END:continue
   assert z['tick']==s['tick'] and z['event']['status']=='COMMIT'
   v.verify(dict(z,config=c,before=s));out.append(dict(z,before=s));s=z['after'];dh.update(line)
  assert n==seg['count'] and h.hexdigest()==seg['logical_sha256']
  if START<seg['first_tick']+seg['count']<=END:assert v.checkpoint_sha(c,s)==seg['end_checkpoint_sha256']
 assert len(out)==994 and s['tick']==END
 expected=seed['factual_terminal_sha256'] if arm=='factual' else r['terminal_sha256']
 assert v.checkpoint_sha(c,s)==expected
 if arm=='factual':assert dh.hexdigest()==seed['factual_suffix_logical_sha256']
 else:assert v.sha_file(folder/'end.json')==expected
 return out,s
def shape(loop,strict=False):
 a=tuple(loop['root']['actor']);b=tuple(loop['middle']['actor']);roles={a:'A',b:'B',CHILD:'C'}
 out=[]
 for z in ('root','middle','last'):
  q=loop[z];target=tuple(q['target']);x=[q['mode'],sorted({p['raw'][0]-235 if p['raw'][0]>=235 else p['raw'][0]%6 for p in q['accepted']}),roles.get(target[:2],'other')]
  if strict:x.append(target[2])
  out.append(x)
 return v.canon(out)
class Observer(o.Observer):
 def __init__(self):super().__init__();self.pending=[]
 def example(self,cycle,kind,r):
  super().example(cycle,kind,r)
  if kind=='return_path' and r['pending']:self.pending.append(r)
def summarize(rows,common_start):
 s=rows[0]['before'];obs=Observer();versions={};newborn_versions={};birth=None;lifecycle=[];metrics=C.Counter();own=C.Counter();own_examples=[];child_stats=C.Counter();common=C.Counter();forms=C.Counter();common_forms=C.Counter();birth_versions={};direct_parent_fields=[];direct_parent_reads=[];root_overwrite=[];root_reads=[];root_words=[];pending=C.defaultdict(list)
 life_map={(0,8):dict(generation=16,parent=[2,9]),(1,9):dict(generation=17,parent=[0,8]),(2,9):dict(generation=15,parent=[0,7])}
 for j,b in enumerate(s['bodies']):
  for f,x in enumerate(v.fs(c,b)):
   if x is not None:versions[o.key(j,b,f)]=dict(tick=START-1,phase='cut',before=None,value=x,id=[START-1,'cut',j,b['epoch'],f],producers=[])
 def upd(j,b,f,a,n,t,phase,ps=()):
  if a!=n:versions[o.key(j,b,f)]=dict(tick=t,phase=phase,before=a,value=n,id=[t,phase,j,b['epoch'],f],producers=list(ps))
 for z in rows:
  t=z['tick'];e=z['event'];pre=e['pre_rel'];post=z['after']['bodies'];i0=[v.fs(c,b) for b in s['bodies']];i1=[v.fs(c,b) for b in pre];i2=[v.fs(c,b) for b in post]
  ch=C.defaultdict(list);gates=C.defaultdict(set)
  for j,f,a,b in e['input_changes']:ch[j].append((f,a,b))
  for j,f,a,b in e['gate_changes']:
   if a!=b:gates[j].add(f//5)
  for key,phase in [('input_changes','INPUT'),('gate_changes','GATE')]:
   changes=[q for q in e[key] if q[0]==1 and q[1]//5==17 and q[2]!=q[3] and pre[1]['epoch']==9]
   if changes:root_overwrite.append(dict(tick=t+1,phase=phase,changes=changes))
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
  groups=C.defaultdict(list);updates=[]
  for q in e['accepted']:
   if q['kind']=='WRITE':groups[('WRITE',q['target'])].append(q)
  for (_,addr),qs in groups.items():
   j,f=divmod(addr,40);p=i1[j][f];x=i2[j][f];assert all(q['value']==x for q in qs)
   if p==x:continue
   dst=o.key(j,pre[j],f);actors={o.hid(q['actor'],pre[q['actor']]) for q in qs};mode=modes(qs)
   ps=[dict(actor=o.hid(q['actor'],pre[q['actor']]),window=q['window'],raw=q['raw'],reads=q['reads']) for q in qs]
   updates.append((j,pre[j],f,p,x,t,'write',ps));metrics['effective_targets']+=1;metrics['mode_'+mode]+=1
   if pre[j]['status']==1:
    metrics['pending_effective']+=1;metrics['pending_firstfill']+=p is None
    pending[dst].append(dict(tick=t+1,before=p,actual=x,accepted=ps))
   if dst==ROOT:root_overwrite.append(dict(tick=t+1,phase='WRITE',before=p,actual=x,accepted=qs))
   for q in qs:
    if any(ad==57 for ad,_ in q['reads']) and len(root_reads)<20:root_reads.append(dict(tick=t+1,target=dst,actual=x,proposal=q))
    if o.hid(q['actor'],pre[q['actor']])==ROOT[:2] and q['window']<=17<q['window']+5 and len(root_words)<20:root_words.append(dict(tick=t+1,target=dst,actual=x,proposal=q))
   if CHILD in actors and birth and t+1>birth['tick']:
    child_stats['effective_targets']+=1;role='self' if dst[:2]==CHILD else 'other';child_stats[role]+=1
    ownqs=[q for q in qs if o.hid(q['actor'],pre[q['actor']])==CHILD]
    child_stats['relative_only']+=all(q['raw'][0]>=235 for q in ownqs)
    if t+1>common_start:
     common['effective_targets']+=1;common[role]+=1;common['relative_only']+=all(q['raw'][0]>=235 for q in ownqs)
    for q in ownqs:
     sig=v.canon([q['word'][0],role,'relative' if q['raw'][0]>=235 else 'legacy']);forms[sig]+=1
     if t+1>common_start:common_forms[sig]+=1
    for ad in sorted({a for q in ownqs for a,_ in q['reads']}):
     u,g=divmod(ad,40);src=o.key(u,pre[u],g);vv=versions.get(src);bv=newborn_versions.get(src)
     if src[:2]!=CHILD or not vv or not bv or vv['id']!=bv['id']:continue
     if vv['phase']=='write' and {tuple(q['actor']) for q in vv['producers']}=={(0,8)}:
      direct_parent_reads.append(dict(tick=t+1,source=src,target=dst,actual=x,version=vv,proposals=qs,conditional=o.common_alt(qs,ad,vv['before'],x) if vv['before'] is not None and len(actors)==1 else None))
     own['exact_birth_version_effective_target_reads']+=1
     assert all(a!=ad or val==vv['value'] for q in ownqs for a,val in q['reads'])
     if len(actors)==1 and vv['before'] is not None and o.common_alt(qs,ad,vv['before'],x) is not None:
      own['conditional_sensitive_to_prewrite']+=1
      if len(own_examples)<12:own_examples.append(dict(tick=t+1,source=src,target=dst,actual=x,alternative=o.common_alt(qs,ad,vv['before'],x),version=vv,proposals=qs))
  obs.observe(t,pre,post,groups,versions,life_map,updates)
  for u in updates:upd(*u)
  for ev in life(z):
   lifecycle.append(ev);h=tuple(ev['handle'])
   if ev['kind']=='ALLOC':life_map[h]=dict(parent=ev['parent'],generation=life_map[tuple(ev['parent'])]['generation']+1)
   if ev['kind']=='SEAL':
    j=h[0];obs.seal(t,j,post[j],versions,life_map)
    for f,x in enumerate(ev['material']):
     src=o.key(j,post[j],f);vv=versions[src];assert vv['value']==x;newborn_versions[src]=vv
    if h==CHILD:
     birth=ev
     birth_versions={str(f):newborn_versions[(*CHILD,f)] for f in range(40)}
     direct_parent_fields=[f for f in range(40) if birth_versions[str(f)]['phase']=='write' and {tuple(q['actor']) for q in birth_versions[str(f)]['producers']}=={(0,8)}]
  s=z['after']
 org=obs.result();disposition=[]
 for l in obs.pending:
  dst=tuple(l['last']['target']);time=l['last']['tick'];writes=pending[dst];later=[w for w in writes if w['tick']>time]
  final=dst in newborn_versions and newborn_versions[dst]['tick']+1==time
  disposition.append(dict(target=dst,tick=time,first_overwrite=later[0] if later else None,retained_at_birth=final))
 return dict(metrics=metrics,life=lifecycle,birth=birth,child_postbirth=child_stats,common_window_child=common,child_forms=forms,common_window_forms=common_forms,birth_exact_version_consumption=own,birth_consumer_examples=own_examples,organization=org,pending_disposition=disposition,root_first_overwrite=root_overwrite[0] if root_overwrite else None,root_first_effective_reader=root_reads[0] if root_reads else None,root_first_effective_word_user=root_words[0] if root_words else None,birth_versions=birth_versions,direct_parent_fields=direct_parent_fields,direct_parent_reads=direct_parent_reads)
def main():
 ident=load(A/'identity.json');assert all(v.sha_file(H.parents[4]/name)==hh for name,hh in ident['pins']['sources'].items())
 f,fe=read(F,'factual');a,ae=read(A,'alternative');r=load(A/'result.json')
 assert r['reason']=='BUDGET' and r['attempted']==r['committed']==r['counterfactual_calls']==994 and r['natural_calls']==r['remaining_budget']==0
 assert v.sha_file(A/'start.json')==seed['alternative_checkpoint_sha256']
 raw=(A/'attempts.jsonl.gz').read_bytes();id=load(A/'attempts_identity.json');assert sha(raw)==id['gzip_sha256'] and sha(gzip.decompress(raw))==id['logical_sha256']
 receipts=[]
 for u,z in zip(f,a):
  assert u['tick']==z['tick'] and u['event']['token']==z['event']['token']
  receipts.extend([dict(phase='attempt',tick=z['tick'],token=z['event']['token'],before_sha=z['before_sha']),dict(phase='return',tick=z['tick'],status='COMMIT',after_sha=z['after_sha'])])
 assert [json.loads(l) for l in gzip.decompress(raw).splitlines()]==receipts
 assert sha(''.join(chr(z['event']['token']) for z in a).encode())==seed['fixed_token_utf8_sha256']
 def birth(rows):return next((e for z in rows for e in life(z) if e['kind']=='SEAL' and tuple(e['handle'])==CHILD),None)
 fb,ab=birth(f),birth(a);assert fb and fb['tick']==292091
 # Same first actual accepted target with simultaneous word-15 offer difference.
 fq=seed['factual_first_proposal'];aq=seed['static_alternative_first_offer']
 fe0=f[0]['event'];ae0=a[0]['event']
 assert fq in fe0['accepted'] and aq in ae0['accepted']
 assert f[0]['tick']+1==seed['cut_tick']+1
 fo={v.canon(q):q for q in fe0['offers']};ao={v.canon(q):q for q in ae0['offers']}
 assert [fo[k] for k in sorted(set(fo)-set(ao))]==seed['static_removed_offers']
 assert [ao[k] for k in sorted(set(ao)-set(fo))]==seed['static_added_offers']
 first_accepted_diff=dict(removed=[q for q in fe0['accepted'] if q not in ae0['accepted']],added=[q for q in ae0['accepted'] if q not in fe0['accepted']])
 # The factual first feedback output is an actual effective write, not merely accepted.
 ef=effective(c,f[0]);ea=effective(c,a[0])
 # Accepted alternative value is 0, possibly a same-value write. Distinguish acceptance from effective change.
 assert ef[(0,8,24)]['value']==2 and v.fs(c,a[0]['after']['bodies'][0])[24]==0
 first_actual_value=dict(factual_before=v.fs(c,fe0['pre_rel'][0])[24],alternative_before=v.fs(c,ae0['pre_rel'][0])[24],factual_after=2,alternative_after=0,factual_effective=(0,8,24) in ef,alternative_effective=(0,8,24) in ea)


 common_start=max(fb['tick'],ab['tick']) if ab else END
 ff=summarize(f,common_start);aa=summarize(a,common_start);m=C.Counter();first=None;tickrows=[]
 for y,z in zip(f,a):
  fy=effective(c,y);az=effective(c,z);d={k for k in set(fy)|set(az) if fy.get(k,{}).get('before')!=az.get(k,{}).get('before') or fy.get(k,{}).get('value')!=az.get(k,{}).get('value')}
  same=y['after']==z['after'];m['different_after_ticks']+=not same;m['differing_effective_ticks']+=bool(d);m['different_effective_target_records']+=len(d)
  if d and first is None:first=dict(tick=y['tick']+1,records=[dict(target=k,factual=fy.get(k),alternative=az.get(k)) for k in sorted(d)])
  tickrows.append(dict(tick=y['tick']+1,same_state=same,field_diffs=sum(x!=q for b,d0 in zip(y['after']['bodies'],z['after']['bodies']) for x,q in zip(v.fs(c,b),v.fs(c,d0))),effective_targets_factual=len(fy),effective_targets_alternative=len(az),different_effective_records=len(d)))
 fields=[i for i,(x,y) in enumerate(zip(fb['material'],ab['material'])) if x!=y] if ab else None
 def forms(x,strict=False):return {shape(l,strict) for b in x['organization']['births'] for q in b['final_fields'] for l in q['loops']}
 out=dict(status='FULL_G17_BIRTH_CONTINUITY_CAUSAL_RECONSTRUCTED',verified_factual=994,verified_alternative=994,additional_candidate_calls=0,shared_rom=True,factual=ff,alternative=aa,comparison=m,first_effective_difference=first,first_accepted_difference=first_accepted_diff,common_window_start=common_start,birth_differing_fields=fields,common_birth_return_forms=sorted(forms(ff)&forms(aa)),common_strict_birth_return_forms=sorted(forms(ff,True)&forms(aa,True)),
 terminal=dict(factual_sha256=seed['factual_terminal_sha256'],alternative_sha256=r['terminal_sha256'],field_differences=tickrows[-1]['field_diffs'],trit_differences=sum(x!=y for b,d in zip(fe['bodies'],ae['bodies']) for x,y in zip(b['trits'],d['trits'])),factual=fe,alternative=ae),
 boundary='Both arms have identical fixed physics, future input and complete state except actual prewrite restoration. Return path tracking treats all initial material opaque, including externally edited field; only postcut actual writes create roots. Exact conditional local sensitivity is not a new trajectory intervention. Edit is also word operand; no unique mediation or functional necessity/identity proof.')
 predicted={q['target'][2]:q for q in seed['conditional_birth_predictions']}
 out['conditional_prediction_vs_actual_birth']=[dict(field=f,factual=fb['material'][f],predicted=predicted[f]['conditional_alternative'],actual_alt=ab['material'][f] if ab else None,matched=bool(ab and ab['material'][f]==predicted[f]['conditional_alternative'])) for f in sorted(predicted)]
 for q in out['conditional_prediction_vs_actual_birth']:assert q['factual']==predicted[q['field']]['actual']
 # Match the predeclared actual child's exact birth-version own consumer, not just equal output.
 goal=seed['conditional_own_prediction'];gt=goal['tick'];gd=tuple(goal['target'])
 fact_eff=effective(c,f[gt-START-1]);alt_eff=effective(c,a[gt-START-1]);assert fact_eff[gd]['value']==goal['actual']
 assert any(x['tick']==gt and tuple(x['target'])==gd and tuple(x['source'])==(2,10,9) for x in ff['direct_parent_reads'])
 def at_goal(x):
  return [q for q in x['direct_parent_reads'] if q['tick']==gt and tuple(q['target'])==gd and tuple(q['source'])==(2,10,9)]
 out['conditional_own_prediction_vs_actual']=dict(tick=gt,target=gd,source_field=9,factual=fact_eff[gd],conditional_alternative=goal['alternative'],alternative_same_target=alt_eff.get(gd),actual_alt_exact_birth_consumer=at_goal(aa),actual_factual_exact_birth_consumer=at_goal(ff),matched_exact_birth_output=any(x['actual']==goal['alternative'] for x in at_goal(aa)))
 out['first_actual_value']=first_actual_value
 out['first_after_state_differences']=[dict(handle=[j,b['epoch']],field=i,factual=x,alternative=y) for j,(b,b2) in enumerate(zip(f[0]['after']['bodies'],a[0]['after']['bodies'])) for i,(x,y) in enumerate(zip(v.fs(c,b),v.fs(c,b2))) if x!=y]
 out['first_after_metadata_equal']=all({k:v0 for k,v0 in b.items() if k!='trits'}=={k:v0 for k,v0 in b2.items() if k!='trits'} for b,b2 in zip(f[0]['after']['bodies'],a[0]['after']['bodies']))
 out['factual_natural_terminal_preserved']=v.sha_file(F/'end.json')==load(F/'result.json')['terminal_sha256']=='a8ad4fb28c54c4f183b7f201bc0325db116203769d234167d39ec0711f10ede7'
 assert out['factual_natural_terminal_preserved']
 (A/'comparison.json').write_text(json.dumps(out,indent=2,sort_keys=True)+'\n')
 with (A/'tick_comparison.csv').open('w') as o0:
  w=csv.DictWriter(o0,fieldnames=list(tickrows[0]));w.writeheader();w.writerows(tickrows)
 for label,z in [('factual',ff),('alternative',aa)]:
  print(label,'birth',z['birth'],'production',z['child_postbirth'],'common',z['common_window_child'],'org',z['organization']['cycles'],'final',[(b['tick'],[f['field'] for f in b['final_fields']]) for b in z['organization']['births']],'own',z['birth_exact_version_consumption'],flush=True)
 print('comparison',m,'birth_fields_diff',fields,'terminal_fielddiff',out['terminal']['field_differences'],'terminal_trits',out['terminal']['trit_differences'])
if __name__=='__main__':main()
