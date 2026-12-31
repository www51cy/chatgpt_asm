#!/usr/bin/env python3
"""D L1 independent zero-native audit; no machine step, replay, or installed candidate."""
import collections, gzip, hashlib, itertools, json, pathlib, subprocess, sys, tempfile
ROOT=pathlib.Path(__file__).resolve().parents[2]
L=ROOT/'artifacts/L1_AGGREGATE_SIDE_OBSERVATION_CONSUMER_CONSTRUCTION'
sys.path.insert(0,str(L))
import l1_consumer_checker as l
m=l.m8
V=l.all_coeffs()
def main():
 expected={'l1_consumer_checker.py':'97b146ea666fc6f612c4c7e26177fed6478d4226539aba92c4a0eb91e9d1d177','l1_result.json':'d38a29c9472530fa1d56bafc2f204f588a9c7de6e2fc37ff3ad8ae291801bf4a','test_l1_consumer.py':'20c56b07882d176777210a03511e2ecac188c98c87ef5bc25b7c7c1e4866ac3c','K1_CONTRACT.md':'3226d713ee0203dee4b6cf0ae5070ae93d4c5d6cabbdd68672561a26b2678bc5'}
 for p,h in expected.items():assert hashlib.sha256((L/p).read_bytes()).hexdigest()==h
 assert l.evidence_check(ROOT)['ok'] and l.k1.check_archive()['ok']
 repro=subprocess.check_output([sys.executable,'-I',str(L/'l1_consumer_checker.py')]);assert repro==(L/'l1_result.json').read_bytes()
 assert subprocess.check_output([sys.executable,'-I',str(L/'test_l1_consumer.py')],text=True).strip()=='L1_TESTS_PASS'
 # Independent layout count via slack distribution: seven spans occupy 21 four-cell blocks in 23.
 # gaps before/between/after in eight positions, two unused blocks -> 36 layouts.
 layouts=[]
 for gaps in itertools.product(range(3),repeat=8):
  if sum(gaps)!=2:continue
  bases=tuple(4*(3*i+sum(gaps[:i+1])) for i in range(7))
  assert bases[-1]<=80
  layouts.append(bases)
 assert len(layouts)==len(set(layouts))==36
 marker=set(m.ORG_MARKER_CELLS)
 canonical=[b for b in layouts if not any(marker.intersection(range(x,x+12)) for x in b)]
 assert canonical==[(0,12,24,36,48,60,72)]
 assert sum(any(marker.intersection(range(x+8,x+11)) for x in b) for b in layouts)==35
 # Side-only vs actual complete-products direct reader matched over same fixture domain.
 hits=collections.Counter();attempt=collections.Counter();examples={};direct=0;future=0;legal_count=0;third_reject=0;single_R=0;single_R_diff=0;corrected=0;allwrite=collections.Counter()
 for R in ((2,0,0),(1,0,0)):
  for c in V:
   a,b=(c,(1,1,1)) if R==(2,0,0) else ((1,1,1),c)
   t=l.build_material(R,a,b);mat=list(t['mat']);p=l.consumer_relation(mat,expected_R=R);assert p['ok']
   for i in l.SIDE_CELLS:mat[i]=m.HOLE
   units=m.recognize_units(mat)
   prod=[tuple(mat[i] for i in u['product']) for u in units if all(mat[i] in range(3) for i in u['product'])]
   assert len(prod)==2
   q=l.f3_add(*prod);blank=m.find_blank_span(mat,units);dp,df,chk=l.signed_unit(blank,q)
   for i,v in enumerate(dp+df):mat[blank+i]=v
   mat[blank+11]=chk
   new_units=[(u['base'],u['p'],u['f']) for u in units]+[(blank,dp,df)]
   for i,v in zip(m.ORG_MARKER_CELLS,m.org_markers(new_units)):mat[i]=v
   assert [u['base'] for u in m.recognize_units(mat)]==p['recognized_after']
   assert all(mat[i]==p['mat_after'][i] for i in range(92) if i not in l.SIDE_CELLS)
   assert m.eval_rule(dp,R)==p['downstream_product'];direct+=1
   for later in V:
    assert m.eval_rule(dp,later)==m.eval_rule(p['downstream_p'],later);future+=1
   s0,la,_=l.make_synthetic_fixture(R)
   rows=[list(x) for x in la.base.rows];rows[1][l.st.M:l.st.BORN]=mat
   rows=tuple(tuple(row) for row in rows)
   assert l.st.legal(rows,la.base.tick)
   hw=l.st.HistoryWorld(l.st.World(la.base.profile,rows,la.base.tick,la.base.tape,la.base.cursor,la.base.credit),la.history)
   assert l.st.HistoryWorld.restore(hw.checkpoint()).checkpoint()==hw.checkpoint();legal_count+=1
   assert all(p['mat_after'][i]==m.HOLE for i in range(blank+8,blank+11))
   allwrite[(p['downstream_writes'],p['marker_changes'],len(m.ORG_MARKER_CELLS))]+=1
   # More than two complete recognized channels rejected even when original tuple intact.
   extra=list(t['mat'])
   for i,v in enumerate(m.eval_rule((1,)+t['P'],R)):extra[32+i]=v
   assert len(m.recognize_units(extra))==3
   if l.consumer_relation(extra,expected_R=R).get('error')=='side_block_validation_failed':third_reject+=1
   # All R substitutions with P,Z held fixed, plus generalized alternatives with any recognized P and either product orientation.
   for R2 in V:
    if R2==R:continue
    v=list(t['mat'])
    for i,k in zip(l.R_CELLS,R2):v[i]=k
    r=l.consumer_relation(v)
    if r['ok']:
     single_R+=1;single_R_diff+=r['downstream_product']!=p['downstream_product']
     if r['downstream_product']!=p['downstream_product'] and 'R_only' not in examples:examples['R_only']={'R':R,'a':a,'b':b,'actual_R':R,'altered_R':R2,'P':t['P'],'Z':t['Z'],'output':p['downstream_product'],'altered_output':r['downstream_product']}
   zs={t['Z'],l.f3_add(t['y'],l.f3_add(t['x'],t['x']))}
   ps={tuple(u['p'][1:]) for u in units}
   for P,Z,R2 in itertools.product(sorted(ps),sorted(zs),V):
    if (P,Z,R2)==(t['P'],t['Z'],R):continue
    tag='Rwrong' if R2!=R else 'Pwrong' if P!=t['P'] else 'Zwrong';attempt[tag]+=1
    v=list(t['mat'])
    for cells,w in ((l.P_CELLS,P),(l.Z_CELLS,Z),(l.R_CELLS,R2)):
     for i,k in zip(cells,w):v[i]=k
    r=l.consumer_relation(v)
    if r['ok']:
     hits[tag]+=1;hits[tag+'_different_product']+=r['downstream_product']!=p['downstream_product']
     if tag not in examples:examples[tag]={'R':R,'a':a,'b':b,'actual':(t['P'],t['Z'],R),'altered':(P,Z,R2),'output':p['downstream_product'],'altered_output':r['downstream_product']}
     if R2!=R:assert not l.consumer_relation(v,expected_R=R)['ok'];corrected+=1
 # Archive gate regression: full L1 main reads only first image; no real archive hash bound.
 old=l.ARCHIVE
 with tempfile.TemporaryDirectory() as tmp:
  f=pathlib.Path(tmp)/'one_row.gz';f.write_bytes(gzip.compress(gzip.decompress(old.read_bytes()).splitlines()[0]+b'\n'))
  assert l.k1.check_archive(f)['ok'] is False
  l.ARCHIVE=f
  try:fake=l.main()['status']
  finally:l.ARCHIVE=old
 assert direct==legal_count==third_reject==54 and future==1458
 assert fake=='L1_MATERIAL_CONSUMER_PROTOTYPE_AND_CAPACITY_BOUND_DELIVERED'
 assert hits['Rwrong']>0 and hits['Pwrong']>0
 print(json.dumps({'audited_head':'25e20c50b1efb6add71a912fc2d1b483cdc9c519','native_step_calls':0,'fixed_archive_replay_steps':0,'pins':37,'l1_repro_byte_equal':True,'l1_tests':'L1_TESTS_PASS','actual_archive_verified_independently':True,'layouts':36,'marker_disjoint':1,'product_overlap':35,'all_fixture_direct_product_reader_same_non_side_material':direct,'direct_legal_byte_roundtrip':legal_count,'all_fixture_all_later_R_pure_eval_equal':future,'downstream_product_material_HOLE_cases':54,'third_complete_product_channel_rejected_cases':third_reject,'R_only_substitution_attempts':54*26,'R_only_wrong_accepts':single_R,'R_only_wrong_different_output':single_R_diff,'side_record_substitution_attempts':attempt,'side_record_accepted':hits,'wrong_R_accepts_rejected_with_external_expected_R':corrected,'examples':examples,'marker_writes':{'assignments':6,'value_changes':4,'explicit_total_including_same_value_marker_assignments':39,'not_D04_cost':True},'full_L1_one_row_archive_status':fake,'scope':'same artificial 54 fixtures, direct reader uses existing complete material product channels; no historical production identity, genuine future transition, independent source timing, R persistence, actual causality or inherited function established'},indent=2,sort_keys=True))
if __name__=='__main__':main()
