#!/usr/bin/env python3
"""D N1 fixed-evidence independent audit, no native steps or replay."""
import collections, gzip, hashlib, itertools, json, pathlib, subprocess, sys, tempfile
ROOT=pathlib.Path(__file__).resolve().parents[2]
N=ROOT/'artifacts/N1_HISTORICAL_CONTRIBUTION_RETENTION_UNDER_SOURCE_LOSS'
sys.path.insert(0,str(N))
import n1_retention_checker as n
m=n.m8;st=n.st;V=n.all_coeffs()
def material_hw(mat,la):
 rows=[list(r) for r in la.base.rows];rows[1][st.M:st.BORN]=mat;rows=tuple(tuple(r) for r in rows)
 return st.HistoryWorld(st.World(la.base.profile,rows,la.base.tick,la.base.tape,la.base.cursor,la.base.credit),la.history)
def main():
 pins={'n1_retention_checker.py':'feb4f0788337d02b4e8e936fe1e158be852bb756e0bb78be81d1a8251f0b090b','n1_result.json':'add87962212fa23b569c6b42b410ac4f2b2ff070a3f331c6ecade610a5689eaf','test_n1_retention.py':'981849441ad385afa01bf5600fd07a258517147ce48d6e045f2231637825438a','N1_CONTRACT.md':'fadb62472b52fb055076d4b62c38b85654bb32711730f23b966954330157b7f2'}
 for p,h in pins.items():assert hashlib.sha256((N/p).read_bytes()).hexdigest()==h
 assert n.evidence_check(ROOT)['ok'] and n.k1.check_archive(n.ARCHIVE)['ok']
 a=json.loads((N/'n1_result.json').read_text());b=json.loads(subprocess.check_output([sys.executable,'-I',str(N/'n1_retention_checker.py')]))
 for z in (a,b):z['evidence_gate']['actual_archive_gate'].pop('path')
 assert a==b
 assert subprocess.check_output([sys.executable,'-I',str(N/'test_n1_retention.py')],text=True).strip()=='N1_TESTS_PASS'
 # Actual main malformed/missing archive behavior, no real file modified.
 old=n.ARCHIVE
 with tempfile.TemporaryDirectory() as td:
  p=pathlib.Path(td)/'one.gz';p.write_bytes(gzip.compress(gzip.decompress(old.read_bytes()).splitlines()[0]+b'\n'))
  n.ARCHIVE=p
  try:short=n.main()['status']
  finally:n.ARCHIVE=old
  n.ARCHIVE=pathlib.Path(td)/'missing.gz'
  try:
   try:missing=n.main()['status']
   except Exception as e:missing=type(e).__name__
  finally:n.ARCHIVE=old
 assert short=='N1_ANALYSIS_FAIL'
 # Exhaustive original 54 domain and all possible later R. No native steps.
 counts=collections.Counter();downsets=collections.defaultdict(set);mismatches=[];rsets={};examples={}
 for R,Rd in (((2,0,0),(0,0,1)),((1,0,0),(0,1,0))):
  for c in V:
   a,b=(c,(1,1,1)) if R==(2,0,0) else ((1,1,1),c)
   mat,x,y=n.build_source_material(R,a,b);pre,la,_=n.make_synthetic_pair(R,mat);f=n.formation_stage(pre,la);assert f['ok']
   q=tuple(f['q']);P=tuple((x[i]+2*y[i]+a[i]+b[i]+((R[0]+1,2*R[1]+2,R[2]+1)[i]))%3 for i in range(3))
   counts['old_M8_formed_P_changed']+=q!=P
   # Passive ready=0 inventories are accepted by N1 although M8 current producer skips them.
   stale=list(mat);stale[0]=stale[12]=0
   ps,ls,_=n.make_synthetic_pair(R,stale)
   assert all(not u['token_ready'] for u in m.recognize_units(stale))
   s=n.formation_stage(ps,ls);assert s['ok'] and tuple(s['q'])==q
   counts['passive_two_source_not_ready_accepted']+=1
   rel=n.apply_source_loss(f['mat'],24,'release')['mat']
   hr=material_hw(rel,la)
   assert st.HistoryWorld.restore(hr.checkpoint()).checkpoint()==hr.checkpoint()
   assert tuple(hr.history[1][st.M:st.M+24])==tuple(mat[:24])
   counts['release_complete_history_still_contains_both_source_spans']+=1
   p1,l1,_=n.make_synthetic_pair(Rd,rel)
   counts['downstream_pre_not_equal_release_checkpoint']+=p1.checkpoint()!=hr.checkpoint()
   counts['downstream_legacy_tick_not_later_than_release']+=l1.base.tick<=hr.base.tick
   assert p1.base.cursor==hr.base.cursor
   for mode in ('hole','replace'):
    lm=n.apply_source_loss(f['mat'],24,mode)['mat']
    # Known forming context, no privilege claim: retained coefficients suffice to reconstruct previous products.
    us=m.recognize_units(lm);cs=[u for u in us if u['base'] in (0,12)]
    vals=[m.eval_rule(u['p'],R) for u in cs]
    assert tuple((vals[0][j]+2*vals[1][j])%3 for j in range(3))==q
    counts[mode+'_coeff_recompute_given_formation_R']+=1
    pp,ll,_=n.make_synthetic_pair(Rd,lm)
    dd=n.downstream_production(pp,ll,24)
    assert dd['ok'];counts[mode+'_downstream_writes_all_units']+=dd['downstream_writes']==18
   for alt in V:
    p2,l2,_=n.make_synthetic_pair(alt,rel);d=n.downstream_production(p2,l2,24);assert d['ok'] and tuple(d['product'])==m.eval_rule((1,)+q,alt)
    assert st.HistoryWorld.restore(material_hw(d['mat'],l2).checkpoint()).checkpoint()==material_hw(d['mat'],l2).checkpoint()
    downsets[(R,alt)].add(tuple(d['product']))
    counts['all_later_R_material_feedback_success']+=1
   # Test all wrong actual R on original domain (not just two samples).
   for alt in V:
    if alt==R:continue
    p2,l2,_=n.make_synthetic_pair(alt,mat)
    counts['original_wrong_R_trials']+=1;counts['original_wrong_R_accepted']+=n.formation_stage(p2,l2)['ok']
 # Conditional rank distribution and actual source-loss checkpoint collision on more general two-source domain.
 hist=collections.Counter(len(s) for (R,alt),s in downsets.items() if R==(2,0,0))
 assert hist=={1:1,3:2,9:6,27:18}
 for R in ((2,0,0),(1,0,0)):
  byq=collections.defaultdict(set);bykey=collections.defaultdict(set)
  for a,b in itertools.product(V,repeat=2):
   x=m.eval_rule((1,)+a,R);y=m.eval_rule((1,)+b,R)
   q=tuple((x[j]+2*y[j])%3 for j in range(3));P=tuple((q[i]+a[i]+b[i]+((R[0]+1,2*R[1]+2,R[2]+1)[i]))%3 for i in range(3))
   byq[q].add(P);bykey[q].add((a,b))
  assert set(map(len,byq.values()))=={27} and set(map(len,bykey.values()))=={27}
  # Two different actual old formation P values collide in N1 successor q in complete synthetic downstream checkpoint.
  q=next(iter(bykey));pairs=sorted(bykey[q])[:2];states=[]
  for a,b in pairs:
   mat,x,y=n.build_source_material(R,a,b);p,l,_=n.make_synthetic_pair(R,mat);f=n.formation_stage(p,l)
   rel=n.apply_source_loss(f['mat'],24,'release')['mat'];p2,l2,_=n.make_synthetic_pair((0,0,1),rel)
   d=n.downstream_production(p2,l2,24)
   states.append(material_hw(d['mat'],l2).checkpoint())
  assert states[0]==states[1];examples[str(R)]={'q':q,'different_source_coeff_pairs':pairs,'same_complete_synthetic_downstream_checkpoint':True,'distinct_old_P_per_q':27}
 # Rule/output equality as a function of R does not uniquely identify production context on the full source domain.
 ext=collections.Counter();witness=None
 for a,b in itertools.product(V,repeat=2):
  groups=collections.defaultdict(list)
  for R in V:groups[(m.eval_rule((1,)+a,R),m.eval_rule((1,)+b,R))].append(R)
  for xy,rs in groups.items():
   for orig in rs:
    if orig not in ((2,0,0),(1,0,0)):continue
    for alt in rs:
     if alt==orig:continue
     ext['ambiguous_R_cases']+=1
     if witness is None:
      mat,*_=n.build_source_material(orig,a,b);p,l,_=n.make_synthetic_pair(alt,mat);assert n.formation_stage(p,l)['ok']
      witness={'a':a,'b':b,'origin_R':orig,'alternative_R':alt,'same_products':xy}
 assert witness is not None
 assert counts['old_M8_formed_P_changed']==52 and counts['passive_two_source_not_ready_accepted']==54
 print(json.dumps({'audited_head':'4c4b7d7f5336bcc9bab83be22f02d7eaf5734f12','native_step_calls':0,'fixed_archive_replay_steps':0,'pins':47,'n1_tests':'N1_TESTS_PASS','repro_equal_except_one_host_path':True,'full_main_one_record_archive':short,'full_main_missing_archive':missing,'counts':counts,'later_R_distinct_product_distribution_per_formation_arm':hist,'R_ambiguous_full_domain':ext,'R_ambiguous_witness':witness,'same_complete_synthetic_checkpoint_collision_examples':examples,'scope':'synthetic static stage writes only; no accepted old production, no actual source release transition, no history continuity, no installed candidate'},indent=2,sort_keys=True))
if __name__=='__main__':main()
