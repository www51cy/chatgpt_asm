#!/usr/bin/env python3
"""Zero-transition post-run functional/contribution analysis of UH-2 continuous result."""
if not __debug__: raise RuntimeError('assertions required')
import hashlib,json,pathlib
ROOT=pathlib.Path(__file__).resolve().parents[2]
RES=ROOT/'artifacts/U1_R_UNIFIED/unified_history_v2/continuous_validation_8_result.json'
OUT=pathlib.Path(__file__).resolve().parent/'post_run_functional_analysis.json'
r=json.loads(RES.read_text())
ev={}
for sid,rec in r['events'].items():
    for arm in ('candidate','legacy'):
        for i,e in enumerate(rec[arm],1):
            ev[(sid,arm,i)]=e
# Independent basic checks
assert len(ev)==8 and all(e['status']=='COMMIT' for e in ev.values())
assert len({e['after'] for e in ev.values()})==8
# Main candidate step2 contribution breakdown
e=ev[('S_endogenous_cond_chain','candidate',2)]
raw=[]
for x in e['raw_write_realization']:
    for w in x['writes']:
        raw.append({'actor':int(x['actor']),'address':int(x['address']),'field':[int(w['field'][0]),int(w['field'][1])],
                    'raw':int(w['raw']),'committed':int(w['committed']),'realized':bool(w['realized'])})
field12=[x for x in raw if x['field']==[0,12]]
assert {x['actor']:x['raw'] for x in field12}=={0:1,1:2}
assert [x['realized'] for x in field12 if x['actor']==0]==[False]
assert [x['realized'] for x in field12 if x['actor']==1]==[True]
assert e['composed_conflicts_committed'][0]['result']==2
# C same-value write check: field11 in pre_rel already 2
pre=e['pre_rel']; c_cell2_before=int(pre[0][9+2]) if False else int(pre[0][11]) # field 11 = M+2
assert c_cell2_before==2
field11=[x for x in raw if x['field']==[0,11]]
assert len(field11)==1 and field11[0]['raw']==2 and field11[0]['realized'] is True and c_cell2_before==2
# Deterministic single-writer counterfactuals on target field12 implied by raw proposals and committed result
# (analysis only; does not execute the machine or assert activation independence)
field12_values={x['raw'] for x in field12}
single_a=1; single_b=2; composite=e['committed_writes']
target_commit=[x for x in composite if x['field']==[0,12]][0]['value']
assert target_commit==2
out={
 'schema':'u1r-uh2-continuous-post-run-functional-analysis-v1',
 'zero_machine_transitions':True,
 'source_result_sha256':hashlib.sha256(RES.read_bytes()).hexdigest(),
 'events_checked':8,
 'all_commit':True,
 'distinct_after':8,
 'main_candidate_step2':{
   'accepted_rel_count':len(e['accepted']),
   'raw_write_realization':raw,
   'target_field':[0,12],
   'target_before':int(pre[0][12]),
   'target_after':int(e['image']['world']['base']['rows'][0][12]) if 'world' in e.get('image',{}) else None,
   'target_committed':target_commit,
   'composed_conflict':e['composed_conflicts_committed'],
   'composition_table_lookup':e['material_table_lookups'],
   'raw_proposals_to_target':field12,
   'counterfactual_writer_values_implied':{'A_only':single_a,'B_only':single_b,'observed_composite':target_commit},
   'same_value_write_C':{'field':[0,11],'pre_value':c_cell2_before,'raw':field11[0]['raw'],'committed':field11[0]['committed'],'realized':field11[0]['realized']},
   'findings':[
     'A raw write 1 to target field [0,12] is not realized (committed 2); A does not contribute the final value.',
     'B raw write 2 equals the observed composite committed value 2; removing A would leave B-only result 2, so A is not shown functionally necessary for target value in this transition.',
     'The table conflict composition did not produce a value absent from every single contributor: 2 is B raw value; the observed new causal role is table-window history delta activating the conflict relations.',
     'C writes value 2 to field [0,11] equal to its pre-transition value 2 (same-value write); participation is not new material production.',
     'Three accepted relations are not three productive contributions; raw realization and functional necessity must be separated (AUD-401).',
     'Target field [0,12] new value 2 is not consumed by any later executed transition in this 2-step experiment; downstream productive reuse remains unverified.'
   ]},
 'boundaries':['Post-run read-only event analysis; no machine transition executed or authorized.',
   'Counterfactual writer values are algebraic from raw proposals and event outcome, not executed machine counterfactuals.',
   'No wide-character input; preconstructed organization; not common Phi, natural mechanism formation, recursive accumulation, 9b or 10.']}
OUT.write_text(json.dumps(out,sort_keys=True,indent=2,ensure_ascii=False)+'\n')
print(json.dumps({'status':'ANALYZED','result_sha256':out['source_result_sha256'],'target_committed':target_commit,'A_realized':False,'B_needed_for_value2':True,'C_same_value':True},sort_keys=True))
