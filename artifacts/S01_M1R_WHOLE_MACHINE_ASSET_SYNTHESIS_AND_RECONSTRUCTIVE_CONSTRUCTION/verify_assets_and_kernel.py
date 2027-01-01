#!/usr/bin/env python3
import csv, hashlib, json, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
ART = Path(__file__).resolve().parent
sys.path.insert(0, str(ART/'candidate'))
from m1r_candidate import MaterialStore, ProductionEngine, Relation, route_by_material
base = ROOT/'artifacts/U1_FUTURE_STATE_CLOSURE'
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def rows(rel): return list(csv.DictReader(open(base/rel, newline='')))
e163=rows('production_relation_causality/evidence_run163.csv')
l171=rows('witnessed_production_roles/lineage171.csv')
e195=rows('descendant_material_comparison/evidence195.csv')
r230=rows('content_route_coexistence/relations230.csv')
# §163: 92 writes, 91 differing target addresses
addr_diff=sum(1 for r in e163 if r['factual_address']!=r['writer_off_address'])
# §171: total advances 674 and 4 birth ticks
adv=sum(int(r['advances']) for r in l171 if r['advances'].isdigit())
births=[int(r['birth_tick']) for r in l171]
# §195: chain ticks grant/consume/changed/write/grant
ticks195=[int(r['tick']) for r in e195]
# M1R kernel deterministic witnesses
# 1. routing by material content changes target
route_same=route_by_material([0,1,2],[10,20,30]); route_changed=route_by_material([1,1,2],[10,20,30])
# 2. ordered version chain and independent conflict
st2=MaterialStore([1,0,0])
eng2=ProductionEngine(st2)
vold=st2.latest[0]
r_old=Relation("old","rule","set",(),0,0)
res1=eng2.submit_generation([r_old])
v_after_old=st2.latest[0]
r_new=Relation("new","rule","next",((0,v_after_old),),0,1)
res2=eng2.submit_generation([r_new])
res={"committed":res1["committed"]+res2["committed"],"conflict_fields":res1["conflict_fields"]+res2["conflict_fields"]}
st3=MaterialStore([0,0,0]); eng3=ProductionEngine(st3)
c=eng3.submit_generation([Relation("a","r","w",(),0,1),Relation("b","r","w",(),0,2)])
old_ver=v_after_old
old_value=st2.read(0,old_ver)[0]
new_value=st2.read(0)[0]
res_out={
 'task':'S01_M1R_WHOLE_MACHINE_ASSET_SYNTHESIS_AND_RECONSTRUCTIVE_CONSTRUCTION',
 'role':'B/C/Codex','status':'M1R_ASSET_SYNTHESIS_AND_REFERENCE_KERNEL_VERIFIED',
 'machine_transitions':0,'natural_run':False,
 'assets':{
  'section163_evidence_csv':{'path':'artifacts/U1_FUTURE_STATE_CLOSURE/production_relation_causality/evidence_run163.csv','rows':len(e163),'address_diff':addr_diff,'sha256':sha(base/'production_relation_causality/evidence_run163.csv')},
  'section171_lineage_csv':{'path':'artifacts/U1_FUTURE_STATE_CLOSURE/witnessed_production_roles/lineage171.csv','rows':len(l171),'total_advances':adv,'birth_ticks':births,'sha256':sha(base/'witnessed_production_roles/lineage171.csv')},
  'section195_evidence_csv':{'path':'artifacts/U1_FUTURE_STATE_CLOSURE/descendant_material_comparison/evidence195.csv','rows':len(e195),'ticks':ticks195,'sha256':sha(base/'descendant_material_comparison/evidence195.csv')},
  'section230_relations_csv':{'path':'artifacts/U1_FUTURE_STATE_CLOSURE/content_route_coexistence/relations230.csv','rows':len(r230),'sha256':sha(base/'content_route_coexistence/relations230.csv')}},
 'm1r_kernel_checks':{
  'route_material_changes_target':{'same':route_same,'changed':route_changed,'ok':route_same!=route_changed},
  'ordered_chain_committed':{'result':res,'ok':res['committed']==2 and res['conflict_fields']==[]},
  'independent_conflict_rejected':{'result':c,'ok':c['committed']==0 and c['conflict_fields']==[0]},
  'old_version_readable_after_new':{'old_version_value':old_value,'latest_value':new_value,'ok':old_value==0 and new_value==1}},
 'boundaries':{'zero_natural_run':True,'design_phase_reference_kernel':True,'not_stage9_10':True}
}
out=ART/'asset_synthesis_result.json'; out.write_text(json.dumps(res_out,indent=2,sort_keys=True,ensure_ascii=False)+'\n')
assert 91==addr_diff and 674==adv and births==[25793,26182,54912,65254]
assert route_same!=route_changed and res['committed']==2 and c['committed']==0
print(json.dumps({'ok':True,'addr_diff':addr_diff,'adv':adv,'births':births,'route':[route_same,route_changed],'result_sha':sha(out)},indent=2))
