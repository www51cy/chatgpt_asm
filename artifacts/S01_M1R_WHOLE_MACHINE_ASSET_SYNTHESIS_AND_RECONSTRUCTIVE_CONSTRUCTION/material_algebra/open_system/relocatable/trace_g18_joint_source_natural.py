"""Actual distinct fresh two-writer source -> pending version -> birth -> own effective use.
Reads raw events only. Retain rejected/overwritten paths and separate joint arithmetic from full trajectory."""
import collections as C,gzip,hashlib,itertools,json
from pathlib import Path
import verify_natural_once as v
import organization_trace as o
from verify_causal_comparison import effective,life
from measure_joint_source_birth_baselines import baseline
H=Path(__file__).resolve().parent;F=H/'g18_joint_source_natural_14'
SCOPE={(1,9),(2,10)};OLD=(0,8);START=295490
def load(p):return json.loads(p.read_text())
def main():
 r=load(F/'result.json');a=load(F/'audit_result.json');seed=load(H/'g17_continuity_causal_13/next_g18_joint_source_natural_seed.json')
 assert a['verified_ticks']==r['committed'] and a['terminal_sha256']==r['terminal_sha256']
 c=load(F/'start.json')['payload']['config'];end=r['last_tick'];release=next((q['tick'] for q in a['releases'] if tuple(q['handle'])==OLD),None)
 if release is None:
  out=dict(status='BOUNDED_NO_G16_RELEASE',additional_native_calls=0,verified_ticks=a['verified_ticks'],release=None,terminal_sha256=r['terminal_sha256'])
  (F/'joint_source_trace.json').write_text(json.dumps(out,indent=2,sort_keys=True)+'\n');return
 children={tuple(q['handle']) for q in a['life'] if q['kind']=='SEAL' and q['tick']>release and tuple(q['parent']) in SCOPE}
 roots={};versions={};links={};births={};pairs=[];pair_disposition={};own_reads=[];own_word_uses=[];old_reads=[];old_pending=[];old_final=[];prod=C.defaultdict(C.Counter);life_events=[];last=release
 for x in a['exit_all_versions']:
  q=x['version'];d=tuple(x['target'])
  roots[d]=dict(tick=q['tick']+1,value=q['value'],before=q['before'],writers=[tuple(x['sole_writer'])])
  versions[d]=dict(roots[d],target=d,producers=q['producers'])
 old_links={};terminal_exact={};first_joint_read=None;last_sha=None
 def writers(w):return {tuple(q['identity']) for q in w['accepted']}
 def invalidate(d,t,reason):
  for p in links.get(d,[]):
   x=pair_disposition[p['pair_id']]
   if 'first_overwrite' not in x:x['first_overwrite']=dict(tick=t,phase=reason)
  versions.pop(d,None);links.pop(d,None);old_links.pop(d,None)
 # primary acceptance is fixed; additional full pair and actual read records explain where it fails.
 for seg in r['segments']:
  if seg['first_tick']+seg['count']<=release or seg['first_tick']>=end:continue
  p=F/seg['file'];assert v.sha_file(p)==seg['gzip_sha256'];h=hashlib.sha256();n=0
  for line in gzip.open(p,'rb'):
   h.update(line);n+=1;z=json.loads(line);t=z['tick']+1
   if not release<t<=end:continue
   assert t==last+1
   if last_sha:assert z['before_sha']==last_sha
   last=t;last_sha=z['after_sha'];e=z['event'];pre=e['pre_rel'];post=z['after']['bodies']
   for j,g,x,y in e['input_changes']+e['gate_changes']:
    if x!=y:invalidate(o.key(j,pre[j],g//5),t,'INPUT_GATE')
   for j,ep in e['releases']:
    for d in list(versions):
     if d[:2]==(j,ep):invalidate(d,t,'RELEASE')
   nv={};nl={};nol={}
   for dst,w in effective(c,z).items():
    qs=w['accepted'];ac=writers(w);actual=w['value'];rec=dict(tick=t,**w)
    nv[dst]=dict(rec,writers=sorted(ac));nl[dst]=[];nol[dst]=[]
    for actor in ac:prod[str(actor)]['effective_targets']+=1
    rd={ad for q in qs for ad,_ in q['reads']};candidates=[];pending=pre[dst[0]]['status']==1 and dst[:2] in children
    for ad in sorted(rd):
     src=o.key(ad//40,pre[ad//40],ad%40);vv=versions.get(src)
     if vv is None:continue
     qs0=[q for q in qs if any(x==ad for x,y in q['reads'])]
     assert all(x!=ad or y==vv['value'] for q in qs0 for x,y in q['reads'])
     if vv['writers']==[OLD] or vv['writers']==[list(OLD)]:
      rr=dict(tick=t,source=src,source_version=vv,target=dst,actual=actual,accepted=qs)
      old_reads.append(rr)
      if pending:old_pending.append(rr);nol[dst].append(rr)
     if pending and len(ac)==1 and len(vv['writers'])==1 and tuple(vv['writers'][0]) in SCOPE and vv['tick']>release:
      alt=o.common_alt(qs,ad,vv['before'],actual) if vv['before'] is not None else None
      candidates.append((ad,src,vv,alt))
     bv=births.get(src)
     if bv and bv['version']['tick']==vv['tick'] and src[:2] in {tuple(q['identity']) for q in qs0}:
      for lk in bv['links']:
       aa=o.common_alt(qs,ad,lk['alt_a'],actual) if lk['alt_a'] is not None else None
       bb=o.common_alt(qs,ad,lk['alt_b'],actual) if lk['alt_b'] is not None else None
       ab=o.common_alt(qs,ad,lk['alt_both'],actual) if lk['alt_both'] is not None else None
       own_reads.append(dict(tick=t,source=src,target=dst,actual=actual,source_version=vv,accepted=qs,pair_id=lk['pair_id'],alt_a=aa,alt_b=bb,alt_both=ab,dual_sensitive=bool(lk['eligible'] and aa is not None and bb is not None)))
       pair_disposition[lk['pair_id']].setdefault('own_read_ticks',[]).append(t)
    # Secondary, not the preregistered operand-use criterion: actual code-word use
    # of an exact joint birth version. Check word decoding separately, not merely raw equality.
    for q in qs:
     child=tuple(q['identity']);j=child[0]
     for f0 in range(q['window'],q['window']+5):
      src=(*child,f0);bv=births.get(src);vv=versions.get(src)
      if not bv or not vv or vv['tick']!=bv['version']['tick']:continue
      assert q['raw'][f0-q['window']]==vv['value']
      for lk in bv['links']:
       if not lk['eligible']:continue
       words=[]
       for alternative in (lk['alt_a'],lk['alt_b'],lk['alt_both']):
        edited=dict(pre[j],trits=list(pre[j]['trits']));edited['trits'][f0*5:f0*5+5]=v.enc(alternative,5)
        words.append(v.sig(c,edited,j)[q['window']//5])
       own_word_uses.append(dict(tick=t,source=src,target=dst,actual=actual,source_version=vv,accepted=q,pair_id=lk['pair_id'],alt_words=words,both_single_decode_changes=all(w!=q['word'] for w in words[:2])))
    for (ad,s,x,aa),(bd,u,y,bb) in itertools.combinations(candidates,2):
     if {tuple(x['writers'][0]),tuple(y['writers'][0])}!=SCOPE:continue
     eligible=aa is not None and bb is not None
     ab=None
     if eligible:
      alts=[o.calc(q,[[k,x['before'] if k==ad else y['before'] if k==bd else val] for k,val in q['reads']]) for q in qs]
      if len(set(alts))==1:ab=alts[0]
      else:eligible=False
     ix=len(pairs);lk=dict(pair_id=ix,tick=t,target=dst,actual=actual,prior=w['before'],source_a=s,source_b=u,version_a=x,version_b=y,alt_a=aa,alt_b=bb,alt_both=ab,eligible=eligible,accepted=qs)
     pairs.append(lk);nl[dst].append(lk);pair_disposition[ix]=dict(target=dst,tick=t,eligible=eligible)
   for d,w in nv.items():
    invalidate(d,t,'WRITE');versions[d]=w;links[d]=nl[d];old_links[d]=nol[d]
   for ev in life(z):
    life_events.append(ev)
    if ev['kind']!='SEAL' or tuple(ev['handle']) not in children:continue
    for f,x in enumerate(ev['material']):
     d=(*ev['handle'],f);vv=versions.get(d);assert vv and vv['value']==x
     births[d]=dict(version=vv,links=links.get(d,[]),birth_tick=t)
     for p0 in links.get(d,[]):pair_disposition[p0['pair_id']]['birth_tick']=t
     if old_links.get(d):old_final.append(dict(tick=t,target=d,links=old_links[d]))
  assert n==seg['count'] and h.hexdigest()==seg['logical_sha256']
 assert last==end and last_sha==r['terminal_sha256']
 final=[dict(target=d,tick=b['birth_tick'],version=b['version'],links=b['links']) for d,b in births.items() if b['links']]
 # Independently apply exactly the prior baseline algorithm to the same released segment.
 ref=baseline(F,release,end,roots,SCOPE,release,children) if children else dict(counts=dict(fresh_pending_pairs=0,fresh_final_fields=0,fresh_own_consumers=0))
 eligible=[p for p in pairs if p['eligible']]
 final_eligible=[q for q in final if any(p['eligible'] for p in q['links'])]
 own_eligible=[q for q in own_reads if q['dual_sensitive']]
 assert len(eligible)==ref['counts']['fresh_pending_pairs'] and len(final_eligible)==ref['counts']['fresh_final_fields'] and len(own_eligible)==ref['counts']['fresh_own_consumers']
 retained=[]
 for d,w in versions.items():
  bb=post[d[0]]
  if bb['status'] and bb['epoch']==d[1]:
   assert v.fs(c,bb)[d[2]]==w['value']
   if len(w['writers'])==1 and 'accepted' in w:retained.append(w)
 counts=dict(fresh_distinct_source_pending_pairs_any=len(pairs),fresh_pending_pairs=len(eligible),fresh_final_fields_any=len(final),fresh_final_fields=len(final_eligible),fresh_retained_eligible_pair_own_effective_read_records=sum(pair_disposition[x['pair_id']]['eligible'] for x in own_reads),fresh_own_consumers=len(own_eligible),secondary_actual_joint_birth_word_use_records=len(own_word_uses),secondary_both_single_decode_changed=sum(x['both_single_decode_changes'] for x in own_word_uses),old_exact_version_reads_after_release=len(old_reads),old_exact_version_pending_reads=len(old_pending),old_direct_final_fields=len(old_final))
 result=dict(status='FRESH_DUAL_WRITER_BIRTH_OWN_USE_LIMITED_POSITIVE' if own_eligible else 'FRESH_DUAL_WRITER_BIRTH_OWN_USE_BOUNDED_NEGATIVE',additional_native_calls=0,verified_ticks=a['verified_ticks'],release=release,children=sorted(children),counts=counts,reference_baseline_algorithm=ref['counts'],baseline_from_previous=seed['baseline'],all_fresh_pairs=pairs,dispositions=pair_disposition,final_birth_joint_fields=final,own_birth_joint_reads=own_reads,secondary_own_birth_word_uses=own_word_uses,old_exact_reads=old_reads,old_pending_reads=old_pending,old_final_fields=old_final,production_counts=prod,terminal_exact_versions=retained,terminal_sha256=last_sha,
 boundary='Exact actual version provenance and effective read/write records; local conditional calculation fixes actual operation words and other operands, and checks both separately. Two exclusive writer identities do not prove independent mechanisms or actual alternate trajectories, do not infer absence outside the bounded window. Firstfill source with no prior value excluded from sensitivity. No same-value accepted proposal becomes a new version.')
 (F/'joint_source_trace.json').write_text(json.dumps(result,indent=2,sort_keys=True)+'\n')
 print(result['status'],counts,'terminal sources',C.Counter(str(tuple(w['writers'][0])) for w in retained),flush=True)
if __name__=='__main__':main()
