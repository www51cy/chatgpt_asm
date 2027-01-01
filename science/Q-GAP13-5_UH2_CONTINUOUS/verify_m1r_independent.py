"""D: four archived CSVs, derived historical constraints, bounded reference API probes.
No U1/UH-2/native or natural machine transitions. No frozen-file modifications.
"""
import csv, hashlib, json, sys
from collections import Counter
from pathlib import Path
root=Path(__file__).resolve().parents[2]
a=next((root/'artifacts').glob('S01_M1R_*'))
sys.path.insert(0,str(a/'candidate'))
from m1r_candidate import MaterialStore, ProductionEngine, Relation, route_by_material
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def load(p):return json.loads(p.read_text())
def rows(p):
    with p.open(newline='') as f:return list(csv.DictReader(f))
base=root/'artifacts/U1_FUTURE_STATE_CLOSURE'
claims=load(a/'asset_synthesis_result.json')
assert sha(a/'asset_synthesis_result.json')==hashlib.sha256((json.dumps(claims,indent=2,sort_keys=True,ensure_ascii=False)+'\n').encode()).hexdigest()
data={}
for name,claim in claims['assets'].items():
    p=root/claim['path']
    assert sha(p)==claim['sha256']
    data[name]=rows(p)
    assert len(data[name])==claim['rows']
e163,l171,e195,r230=(data[k] for k in ('section163_evidence_csv','section171_lineage_csv','section195_evidence_csv','section230_relations_csv'))
offsets=Counter((int(r['factual_address'])-int(r['writer_off_address']))%92 for r in e163)
assert len(e163)==92 and offsets[0]==1 and sum(offsets.values())-offsets[0]==91
chain=[]
for i,r in enumerate(l171):
    stride=(int(r['new_destination'])-int(r['new_source']))%92
    assert stride==int(r['new_stride'])
    if i:assert int(r['used_stride'])==chain[-1]['new_stride'] and r['parent']==l171[i-1]['child']
    chain.append(dict(parent=int(r['parent']),child=int(r['child']),new_stride=stride,advances=int(r['advances']),birth_tick=int(r['birth_tick'])))
assert sum(r['advances'] for r in chain)==674
assert [r['birth_tick'] for r in chain]==claims['assets']['section171_lineage_csv']['birth_ticks']
j171=load(base/'witnessed_production_roles/lineage171.json')[0]
assert j171['allocation_attempts']==j171['allocation_refusals']==61 and j171['successor_delivery_uses']==0
consume=next(r for r in e195 if r['kind']=='consume')
assert (int(consume['native'])-int(consume['material']))%3==int(consume['result'])==1
j195=load(base/'descendant_material_comparison/evidence195.json')
p,q=[j195[k]['program'] for k in ('candidate_successor','control_successor')]
addresses=[48+i for i,(x,y) in enumerate(zip(p,q,strict=True)) if x!=y]
assert len(addresses)==16 and addresses==j195['differing_birth_addresses']
assert len(j195['births'])==14 and j195['candidate_successor']['alloc']==j195['candidate_successor']['advances']==[]
assert len(j195['control_successor']['alloc'])==1 and len(j195['control_successor']['advances'])==2
assert sum(int(r['branches']) for r in r230)==2133
assert sum(int(r['native_landing_difference']) for r in r230)==1768
assert sum(int(r['delivery_advances']) for r in r230)==130
report={'reviewed':'c79b6fd3165a6da6b07da69c2a1632dbdc5a81f8','native_transitions':0,
        'source_hashes':{str(p.relative_to(root)):sha(p) for p in (a/'candidate/m1r_candidate.py',a/'verify_assets_and_kernel.py',a/'asset_synthesis_result.json',base/'witnessed_production_roles/lineage171.json',base/'descendant_material_comparison/evidence195.json')},
        'csvs':claims['assets'],'historical_constraints':{'163_offset_histogram':dict(sorted(offsets.items())),'171_rederived_strides':chain,'171_no_later_allocation':61,'195_program_differences':addresses,'195_control_successor_advances':2,'195_candidate_successor_advances':0,'230_branches':2133,'230_different_landings':1768,'230_advances_in_these_rows':130},
        'reference_probes':{}}
results=report['reference_probes']
def mk(): 
    s=MaterialStore([0,0,0]);return s,ProductionEngine(s)
def r(rid,cell,value,reads=(),word=(0,0,0,0),rule='same'):
    return Relation(rid,word,rule,tuple(reads),cell,value)
# identical material, word, reads and rule names can commit externally chosen unequal outputs
s,e=mk();v=s.latest[0];p0=r('x',1,0,((0,v),));z0=e.submit_generation([p0])
s,e=mk();p1=r('x',1,2,((0,s.latest[0]),));z1=e.submit_generation([p1])
assert p0.reads==p1.reads and p0.word==p1.word and z0==z1=={'committed':1,'conflict_fields':[]}
assert s.read(1)[0]==2
results['identical_rule_and_material_arbitrary_outputs']={'writes':[p0.write_value,p1.write_value],'both_committed':True}
# malformed word and nonexistent source: metadata trusted, not consumed
s,e=mk();z=e.submit_generation([r('ghost',0,1,((9,999),),word='not_material')])
assert z['committed']==1 and s.versions[(0,s.latest[0])].sources==((9,999),)
results['missing_source_and_nonmaterial_word_accepted']=z
# producer-consumer dependency reversed: predict two version IDs using store API; cycle and future read both accepted
s,e=mk();v=s.next_ver
z=e.submit_generation([r('a',0,1,((1,v+1),)),r('b',1,2,((0,v),))])
assert z['committed']==2 and s.versions[(0,v)].sources==((1,v+1),) and s.versions[(1,v+1)].sources==((0,v),)
results['cyclic_future_source_accepted']=z
# same-generation chain claimed possible but unconditional same-cell value conflict pre-rejects it
s,e=mk();v=s.next_ver
z=e.submit_generation([r('a',0,1),r('b',0,2,((0,v),))])
assert z['committed']==0 and z['conflict_fields']==[0] and s.next_ver==v
results['ordered_same_cell_chain_rejected']=z
# valid different-field producer/consumer listed backwards commits in caller order, leaves unresolved source
s,e=mk();v=s.next_ver
# producer is supposed to publish (0,v) then consumer publishes (1,v+1)
z=e.submit_generation([r('consumer',1,2,((0,v),)),r('producer',0,1)])
assert z['committed']==2 and s.versions[(1,v)].sources==((0,v),) and (0,v) not in s.versions
results['reverse_dependency_unresolved_after_commit']=z
# incomplete commit after late invalid write: no atomic rollback and committed list not updated
s,e=mk();v=s.next_ver
try:e.submit_generation([r('valid',0,1),r('invalid',1,3)])
except ValueError:pass
else:raise AssertionError('invalid write unexpectedly returned')
assert s.read(0)[0]==1 and s.next_ver==v+1 and not e.committed
results['invalid_batch_leaves_partial_write']={'value_after':s.read(0)[0],'version_count_delta':s.next_ver-v,'committed_log_count':len(e.committed)}
# versions cost count grows with every write and no enforced capacity
s,e=mk();before=s.retention_cost()
for i in range(100):s.write(0,i%3,'test')
assert s.retention_cost()==before+100 and s.cells==3
results['retention_has_no_budget_rejection']={'initial':before,'after_100_writes':s.retention_cost()}
# supplied routing witness independent of kernel store, upper trits have no effect in 3-choice example
targets=[10,20,30]
assert route_by_material([0,1,2],targets)==10 and route_by_material([1,1,2],targets)==20
assert len({route_by_material([0,b,c],targets) for b in range(3) for c in range(3)})==1
results['route_example_is_external_index_function']={'reported':[10,20],'upper_two_trits_variations':9,'distinct_targets_for_fixed_low_trit':1}
print(json.dumps(report,indent=2,sort_keys=True))
