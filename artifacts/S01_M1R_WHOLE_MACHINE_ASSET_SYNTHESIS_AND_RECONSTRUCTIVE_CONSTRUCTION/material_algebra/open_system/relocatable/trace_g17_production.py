"""Phase-accurate exact versions, successor feedback and bounded conditional propagation. No candidate advance."""
import collections as C,gzip,hashlib,json
from pathlib import Path
import verify_natural_once as v
import organization_trace as o
from verify_causal_comparison import effective,life
H=Path(__file__).resolve().parent;A=H/'g16_double_exit_12'
G16=(0,8);A15=(1,8);B15=(2,9);OLD={A15,B15};A17=(1,9);B17=(2,10)
def load(p):return json.loads(p.read_text())
def sha(b):return hashlib.sha256(b).hexdigest()
def main():
 r=load(A/'result.json');s=load(A/'start.json');c=s['payload']['config'];seed=load(H/'g14_parent_exit_11/next_g16_double_contributor_turnover_seed.json')
 assert r['committed']==7838 and r['terminal_sha256']==v.sha_file(A/'end.json')
 versions={};own_birth={};direct={};feedback={};roots={};labels={};last={};cohorts=C.Counter();birth_roots=[];birth_fields=[];direct_pending=[];direct_birth=[];direct_own=[];feed_pending=[];feed_birth=[];feed_own=[];old_read=[];old_birth_reads=[];old_dispositions=[];times={};life_events=[];stats=C.defaultdict(C.Counter);timeline=[];last_tick=seed['start'];last_sha=seed['checkpoint_sha256']
 def actors(w):return {tuple(q['identity']) for q in w['accepted']}
 def writer(w):
  a=actors(w);return next(iter(a)) if len(a)==1 else None
 def addroot(prefix,d,w,t):
  if w['before'] is None or w['before']==w['value']:return
  k=len(roots);co=prefix+':'+str(writer(w));roots[k]=dict(cohort=co,source=d,version=w,actual=w['value'],alternative=w['before'],root_tick=t);labels.setdefault(d,{})[k]=w['before'];last[k]=t;cohorts[co]+=1
 def snapshot(t,kind):timeline.append(dict(tick=t,kind=kind,roots_alive=len({k for x in labels.values() for k in x}),pairs=dict(C.Counter(roots[k]['cohort'] for x in labels.values() for k in x))))
 def clear(d):
  versions.pop(d,None);direct.pop(d,None);feedback.pop(d,None);labels.pop(d,None)
 for w in seed['exact_sole_producer_versions_alive_at_cut']:
  d=tuple(w['target']);versions[d]=w;addroot('cut',d,w,last_tick)
 snapshot(last_tick,'start')
 for seg in r['segments']:
  p=A/seg['file'];assert v.sha_file(p)==seg['gzip_sha256'];h=hashlib.sha256();n=0
  for line in gzip.open(p,'rb'):
   h.update(line);n+=1;z=json.loads(line);t=z['tick']+1;assert t==last_tick+1 and z['before_sha']==last_sha;last_tick=t;last_sha=z['after_sha'];e=z['event'];pre=e['pre_rel'];post=z['after']['bodies']
   for j,f,x,y in e['input_changes']+e['gate_changes']:
    if x!=y:clear(o.key(j,pre[j],f//5))
   for j,ep in e['releases']:
    hh=(j,ep);times[hh]=t
    for d in list(set(versions)|set(labels)|set(direct)|set(feedback)):
     if d[:2]==hh:clear(d)
   if e['releases']:
    snapshot(t,'before_release_root_injection')
    for d,w in versions.items():
     if writer(w) is not None and d[:2] not in times:
      addroot('release_'+str(t),d,w,t)
    snapshot(t,'release')
   eff=effective(c,z);newvers={};newdirect={};newfeedback={};newlabels={}
   for dst,w in eff.items():
    qs=w['accepted'];ac=actors(w);a=writer(w);actual=w['value'];rec=dict(tick=t,**w);newvers[dst]=rec;newdirect[dst]=[];newfeedback[dst]=[];newlabels[dst]={}
    rd={ad for q in qs for ad,_ in q['reads']}
    for ad in rd:
     src=o.key(ad//40,pre[ad//40],ad%40);vv=versions.get(src)
     if not vv:continue
     qs0=[q for q in qs if any(x==ad for x,_ in q['reads'])];assert all(x!=ad or y==vv['value'] for q in qs0 for x,y in q['reads'])
     sw=writer(vv)
     if sw in OLD and sw in times and t>=times[sw]:
      old_read.append(dict(tick=t,source=src,source_version=vv,target=dst,actual=actual,accepted=qs,source_writer=sw))
     if pre[dst[0]]['status']==1 and a==G16 and sw is not None and sw!=G16:
      assert tuple(pre[dst[0]]['parent'])==G16
      alt=o.common_alt(qs,ad,vv['before'],actual) if vv['before'] is not None else None
      link=dict(tick=t,source=src,source_version=vv,source_writer=sw,target=dst,actual=actual,alternative=alt,accepted=qs)
      direct_pending.append(link);newdirect[dst].append(link)
      for f in feedback.get(src,[]):
       link2=dict(link=link,feedback=f,propagated_alternative=o.common_alt(qs,ad,f['alternative'],actual) if f['alternative'] is not None else None)
       feed_pending.append(link2);newfeedback[dst].append(link2)
     # Exact first offspring's own birth version is actually used by that organism.
     bv=own_birth.get(src)
     if bv and vv['tick']==bv['version']['tick'] and src[:2] in {tuple(q['identity']) for q in qs0}:
      alt=o.common_alt(qs,ad,vv['before'],actual) if vv['before'] is not None and a==src[:2] else None
      if bv['direct']:
       ownrec=dict(tick=t,source=src,source_version=vv,target=dst,actual=actual,links=bv['direct'],accepted=qs,
        propagated_alternatives=[o.common_alt(qs,ad,b['alternative'],actual) if b['alternative'] is not None else None for b in bv['direct']])
       direct_own.append(ownrec)
      if src[:2]==A17 and a==A17:
       fr=dict(tick=t,source=src,birth_version=vv,target=dst,actual=actual,alternative=alt,accepted=qs)
       newfeedback[dst].append(fr)
      if bv['feedback']:
       feed_own.append(dict(tick=t,source=src,target=dst,actual=actual,source_version=vv,accepted=qs,feedback=bv['feedback'],
        propagated_alternatives=[o.common_alt(qs,ad,x['propagated_alternative'],actual) if x['propagated_alternative'] is not None else None for x in bv['feedback']]))
    # Conservative local propagation of matched prior-value roots, not a whole-trajectory alternative.
    rootaddrs=C.defaultdict(dict)
    for ad in rd:
     for root,alt in labels.get(o.key(ad//40,pre[ad//40],ad%40),{}).items():rootaddrs[root][ad]=alt
    for root,rd0 in rootaddrs.items():
     if any(root in labels.get(o.key(q['actor'],pre[q['actor']],f),{}) for q in qs for f in range(q['window'],q['window']+5)):continue
     vals=[]
     for q in qs:
      assert o.calc(q,q['reads'])==actual
      vals.append(o.calc(q,[[ad,rd0.get(ad,val)] for ad,val in q['reads']]))
     if len(set(vals))!=1 or vals[0]==actual:continue
     newlabels[dst][root]=vals[0];stats[roots[root]['cohort']]['target_root_pairs']+=1
     if pre[dst[0]]['status']==1:stats[roots[root]['cohort']]['pending_target_root_pairs']+=1
     for ad in rd0:
      src=o.key(ad//40,pre[ad//40],ad%40);bv=own_birth.get(src)
      if bv and versions[src]['tick']==bv['version']['tick'] and src[:2] in {tuple(q['identity']) for q in qs if any(ad0==ad for ad0,_ in q['reads'])}:
       stats[roots[root]['cohort']]['exact_birth_version_own_source_target_root_pairs']+=1
    if len(ac)==1:stats['production:'+str(a)]['effective_targets']+=1
   for d,rec in newvers.items():versions[d]=rec;direct[d]=newdirect[d];feedback[d]=newfeedback[d];labels[d]=newlabels[d]
   for root in {root for labs in labels.values() for root in labs}:last[root]=t
   for ev in life(z):
    life_events.append(ev)
    if ev['kind']!='SEAL':continue
    hh=tuple(ev['handle'])
    for f,x in enumerate(ev['material']):
     d=(*hh,f);vv=versions[d];assert vv['value']==x
     dr=direct.get(d,[]);fb=[i for i in feedback.get(d,[]) if 'link' in i]
     own_birth[d]=dict(version=vv,direct=dr,feedback=fb)
     birth_fields.append(dict(tick=t,target=d,version=vv))
     for root,alt in labels.get(d,{}).items():birth_roots.append(dict(tick=t,target=d,root=root,actual=x,alternative=alt))
     if dr:direct_birth.append(dict(tick=t,target=d,version=vv,links=dr))
     if fb:feed_birth.append(dict(tick=t,target=d,version=vv,links=fb))
    snapshot(t,'birth_'+str(hh))
  assert n==seg['count'] and h.hexdigest()==seg['logical_sha256'] and last_sha==seg['end_checkpoint_sha256']
 snapshot(last_tick,'end')
 assert last_tick==r['last_tick'] and last_sha==r['terminal_sha256']
 current=[]
 for d,w in versions.items():
  b=post[d[0]]
  if b['status'] in (1,2,3) and b['epoch']==d[1]:
   assert v.fs(c,b)[d[2]]==w['value']
   if writer(w) is not None:current.append(w)
 out=dict(status='EXACT_G16_DOUBLE_EXIT_OFFSPRING_PRODUCTION_AND_FEEDBACK',native_calls=0,life=life_events,
  direct_pending_reads=direct_pending,direct_final_birth_fields=direct_birth,direct_own_birth_consumers=direct_own,
  first_offspring_exact_birth_feedback_to_second_pending=feed_pending,first_offspring_exact_birth_feedback_final_fields=feed_birth,second_own_feedback_birth_consumers=feed_own,
  old_exact_version_reads_after_writer_release=old_read,root_counts=cohorts,roots=roots,last_alive=last,conditional_birth_pairs=birth_roots,conditional_counts=stats,
  timeline=timeline,birth_fields=birth_fields,terminal_exact_versions=current,terminal_sha256=last_sha,
  boundary='Actual version links match effective writes and frozen ledger reader addresses and values; alternatives hold actual words and other reads fixed. Input/gate changes conservatively invalidate versions; opaque untracked history is not absence. Conditional roots at cut and releases may overlap; counts do not certify independent mechanisms or whole-trajectory causal necessity. Direct first-offspring feedback requires the offspring itself read an exact own birth version; no need to presume a new independent mechanism.')
 (A/'g17_production_bridge.json').write_text(json.dumps(out,indent=2,sort_keys=True)+'\n')
 print('life',[(ev['kind'],ev['tick'],ev['handle']) for ev in life_events])
 print('direct',len(direct_pending),len(direct_birth),len(direct_own),'feedback',len(feed_pending),len(feed_birth),len(feed_own),'old_read',len(old_read),'end versions',C.Counter(str(writer(w)) for w in current))
 print('cohorts',cohorts,'timeline',timeline)
if __name__=='__main__':main()
