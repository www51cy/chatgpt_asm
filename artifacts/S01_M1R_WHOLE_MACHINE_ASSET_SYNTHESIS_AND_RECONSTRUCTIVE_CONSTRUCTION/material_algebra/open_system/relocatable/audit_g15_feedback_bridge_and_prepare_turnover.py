"""Audit actual matched serial production, then prepare exact natural producer-exit opportunity. No advance."""
import collections as C,gzip,json,hashlib,sys
from pathlib import Path
import verify_natural_once as v
import relative_kernel as k
import prepare_origin as p
from verify_causal_comparison import effective
H=Path(__file__).resolve().parent;F=H/'g14_successor_turnover_09';A=H/'g15_feedback_causal_10'
def load(p):return json.loads(p.read_text())
def sha(b):return hashlib.sha256(b).hexdigest()
def read(folder,start,end):
 r=load(folder/'result.json');out=[];last=None
 for seg in r['segments']:
  if seg['first_tick']+seg['count']<start or seg['first_tick']>=end:continue
  fp=folder/seg['file'];assert v.sha_file(fp)==seg['gzip_sha256'];h=hashlib.sha256();n=0
  for l in gzip.open(fp,'rb'):
   h.update(l);n+=1;z=json.loads(l)
   if start<=z['tick']<end:
    if last:assert z['before_sha']==last
    assert z['tick']==start+len(out);out.append(z);last=z['after_sha']
  assert n==seg['count'] and h.hexdigest()==seg['logical_sha256']
 assert len(out)==end-start
 return out
def keyq(q):return {k:v for k,v in q.items() if k not in ('reads','value')}
def main(src):
 cmp=load(A/'comparison.json');assert cmp['status']=='FULL_G15_INHERITED_FEEDBACK_CAUSAL_RECONSTRUCTED' and cmp['verified_factual']==cmp['verified_alternative']==851
 seed=load(F/'next_g15_feedback_causal_seed.json');c=seed['factual_checkpoint']['payload']['config'];START=250679;END=251530
 f=read(F,START,END);a=read(A,START,END)
 assert f[0]['before_sha']==seed['factual_checkpoint_sha256'] and a[0]['before_sha']==seed['alternative_checkpoint_sha256']
 first=[]
 for j,(b,d) in enumerate(zip(f[0]['after']['bodies'],a[0]['after']['bodies'])):
  assert {k:v for k,v in b.items() if k!='trits'}=={k:v for k,v in d.items() if k!='trits'}
  for i,(x,y) in enumerate(zip(v.fs(c,b),v.fs(c,d))):
   if x!=y:first.append(dict(handle=[j,b['epoch']],field=i,factual=x,alternative=y))
 assert first==[dict(handle=[0,7],field=13,factual=50,alternative=35),dict(handle=[1,8],field=31,factual=194,alternative=106)]
 # Other changed offer was accepted but same-valued; not a first-step state effect.
 assert v.fs(c,f[0]['event']['pre_rel'][0])[3]==v.fs(c,f[0]['after']['bodies'][0])[3]==v.fs(c,a[0]['after']['bodies'][0])[3]==3
 def match(t,d,values,source_addr):
  w=[effective(c,r[t-START-1])[d] for r in (f,a)];assert [x['value'] for x in w]==values
  assert len(w[0]['accepted'])==len(w[1]['accepted'])==1
  u,z=w[0]['accepted'][0],w[1]['accepted'][0];assert keyq(u)==keyq(z)
  assert [(i,x,y) for (i,x),(j,y) in zip(u['reads'],z['reads']) if x!=y]==[(source_addr,194,106) if t==250680 else (source_addr,50,35)]
  return dict(tick=t,target=d,factual=w[0],alternative=w[1])
 chain=[match(250680,(0,7,13),[50,35],71),match(250707,(0,7,14),[130,115],13),match(250718,(2,9,7),[3,33],13)]
 def version_disposition(rows,start,d):
  j,ep,g=d;addr=j*40+g;origin=effective(c,rows[start-START-1])[d];value=origin['value'];readers=[]
  for z in rows[start-START:]:
   t=z['tick']+1;e=z['event'];pre=e['pre_rel']
   phase=[q for q in e['input_changes']+e['gate_changes'] if q[0]==j and q[1]//5==g and q[2]!=q[3]]
   if phase or [j,ep] in e['releases']:return dict(value=value,readers=readers,overwrite=dict(tick=t,phase='INPUT_GATE_OR_RELEASE',changes=phase))
   assert pre[j]['epoch']==ep and v.fs(c,pre[j])[g]==value
   eff=effective(c,z)
   for target,w in eff.items():
    qs=[q for q in w['accepted'] if any(x==addr for x,_ in q['reads'])]
    if qs:
     assert all(val==value for q in qs for x,val in q['reads'] if x==addr)
     readers.append(dict(tick=t,target=target,value=w['value'],proposals=qs))
   if d in eff:return dict(value=value,readers=readers,overwrite=dict(tick=t,phase='WRITE',record=eff[d]))
  return dict(value=value,readers=readers,overwrite=None)
 evidence=dict(status='ACTUAL_TWO_STEP_G15_FEEDBACK_TO_PENDING_SIBLING',first_after_state_differences=first,removed_other_word_same_value=True,matched_writes=chain,
 parent_product_disposition={name:version_disposition(rows,250680,(0,7,13)) for name,rows in [('factual',f),('alternative',a)]},
 pending_product_disposition={name:version_disposition(rows,250718,(2,9,7)) for name,rows in [('factual',f),('alternative',a)]},
 conditional_exact_prediction_matches=sum(x['matched'] for x in cmp['conditional_prediction_vs_actual_birth']),conditional_exact_predictions=6,native_calls=0,
 boundary='Actual same accepted raw words, other reads and target at the demonstrated events; no claim that these are unique mediation of all future state differences. Pending feedback product is covered in both arms before birth. Local arithmetic and trajectory-specific causal effects are separate.')
 (A/'matched_feedback_bridge.json').write_text(json.dumps(evidence,indent=2,sort_keys=True)+'\n')
 # Natural-only successor opportunity. Recover actually resident G15a/b/G14-produced versions from natural suffix.
 r=load(F/'result.json');audit=load(F/'audit_result.json');assert audit['verified_ticks']==r['committed']==6930
 raw=(F/'end.json').read_bytes();cfg,s=k.restore(raw.decode());assert k.checkpoint(cfg,s).encode()==raw and s.tick==s.cursor==254060 and sha(raw)==r['terminal_sha256']
 assert sha(raw)=='4385006ed364303c128535b6f9cbba5a594203ec0f538b1bb8ef44e1cc9f5359'
 rows=read(F,250624,254060);assert rows[-1]['after_sha']==sha(raw)
 producers={(0,7),(1,8),(2,9)};products={};counts=C.Counter()
 for z in rows:
  e=z['event'];pre=e['pre_rel'];t=z['tick']+1
  for j,g,x,y in e['input_changes']+e['gate_changes']:
   if x!=y:products.pop((j,pre[j]['epoch'],g//5),None)
  for j,ep in e['releases']:
   for d in list(products):
    if d[:2]==(j,ep):products.pop(d)
  for d,w in effective(c,z).items():
   products.pop(d,None);actors={tuple(q['identity']) for q in w['accepted']}
   for actor in actors&producers:counts[str(actor)]+=1
   if len(actors)==1 and actors<=producers:products[d]=dict(tick=t,**w)
 retained=C.Counter()
 for d,w in products.items():
  b=rows[-1]['after']['bodies'][d[0]];assert b['epoch']==d[1] and v.fs(c,b)[d[2]]==w['value']
  retained[str(tuple(w['accepted'][0]['identity']))]+=1
 release=[dict(handle=[j,b.epoch],if_resident_release_tick=b.born+cfg.ttl+1,status=b.status) for j,b in enumerate(s.bodies)]
 assert [q['if_resident_release_tick'] for q in release]==[283556,290624,291394]
 cap=283556+4096;budget=cap-s.tick
 c2,_,tape,_=p.prepare(src);assert c2==cfg
 offset=s.cursor-3*68488;second=cap-4*68488
 assert offset==48596 and second==13700 and budget==33592
 seg=tape[offset:]+tape[:second];assert len(seg)==budget
 out=dict(status='ZERO_TRANSITION_G14_PARENT_EXIT_G15_NATURAL_PREPARED_NOT_AUTHORIZED',start=s.tick,end_cap=cap,budget=budget,
  checkpoint_path='../g14_successor_turnover_09/end.json',checkpoint_sha256=sha(raw),candidate_sha256=p.CANDIDATE,original_tape_sha256=p.TAPE,
  input_parts=[dict(cycle=4,start=offset,end=68488),dict(cycle=5,start=0,end=second)],tape_slice_utf8_sha256=sha(''.join(map(chr,seg)).encode()),
  expected_releases=release,post_g14_release_opportunity=4096,native_calls=0,authorized=False,arms='natural only; leave all counterfactual arms unchanged',
  exact_sole_producer_versions_alive_at_cut=list(products.values()),sole_producer_version_counts=retained,actual_effective_target_counts_after_first_g15_birth=counts,
  scientific_test='The original G14 is the sole direct final writer of both G15 births and the parent in verified feedback. Its resource expiry opens a slot while both G15 are still within TTL. Test whether the two later natural survivors produce and jointly contribute to a G16 birth after G14 leaves, whether their products or role relationships are consumed in actual later production, and which old capacity survives or is replaced. Resume original natural trajectory only; use exact version origins, not numerical identity, and track birth/postbirth consumption separately. If no birth or productive transfer, record bounded negative.')
 (A/'next_g14_parent_exit_seed.json').write_text(json.dumps(out,indent=2,sort_keys=True)+'\n')
 print('matched chain',[(x['tick'],x['target'],x['factual']['value'],x['alternative']['value']) for x in chain])
 print('feedback versions',[(name,q['overwrite']['tick'],len(q['readers'])) for name,q in evidence['parent_product_disposition'].items()])
 print('pending versions',[(name,q['overwrite']['tick'],len(q['readers'])) for name,q in evidence['pending_product_disposition'].items()])
 print('next',s.tick,cap,budget,release,'producer retained',retained,'input hash',out['tape_slice_utf8_sha256'])
if __name__=='__main__':main(sys.argv[1])
