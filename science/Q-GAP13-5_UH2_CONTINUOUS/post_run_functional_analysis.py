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
# Raw proposal values on target field are read directly from the event.  This is
# NOT a machine intervention/counterfactual: removing a writer can change
# activation, conflict structure, resources, history and future processing.
field12_values={x['raw'] for x in field12}
single_a=1; single_b=2; composite=e['committed_writes']
target_commit=[x for x in composite if x['field']==[0,12]][0]['value']
assert target_commit==2
out={
 'schema':'u1r-uh2-continuous-post-run-functional-analysis-v2',
 'correction_basis':'AUD-403–406; corrected derived claims while preserving raw event facts',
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
   'conditional_single_proposal_values_not_executed':{'A_proposal':single_a,'B_proposal':single_b,'observed_composite':target_commit},
   'same_value_write_C':{'field':[0,11],'pre_value':c_cell2_before,'raw':field11[0]['raw'],'committed':field11[0]['committed'],'realized':field11[0]['realized']},
   'observed_facts':[
     'A raw write 1 to target field [0,12] is not realized (committed 2).',
     'B raw write 2 to target field [0,12] is realized; observed composite committed value is 2, equal to B raw 2.',
     'Observed composite value 2 is not a scalar value absent from all single raw contributors.',
     'C raw write 2 to field [0,11] equals its pre-transition value 2 (same-value write).',
     'Three accepted relations are not three productive contributions; raw realization and functional contribution are distinct evaluation layers.',
     'Target field [0,12] new value 2 has no subsequent executed transition/consumption in this 2-step experiment.'
   ],
   'functional_status_OPEN':{
     'A_functional_contribution':'OPEN/未证；raw1未实现不等于整机功能无贡献，移除A未实际执行',
     'B_functional_necessity':'OPEN/未证；固定proposal值比较不等于移除B的整机反事实',
     'C_functional_effect':'OPEN/未证；同值写不证明对激活/资源/历史无影响',
     'downstream_reuse_of_target_value':'本两拍轨迹未见后续消费记录；更大加工范围未测'
   }},
 'evaluation_layers':[
   '1 raw realization (数值实现)',
   '2 state contribution (状态贡献/未来有效状态差异)',
   '3 functional contribution (后继真实加工变化)',
   '4 organizational contribution (有效加工能力形成/保持/复用/重组)',
   '5 recursive accumulation (既有有效组织继续参与新组织形成)'
 ],
 'criteria_corrections':[
   'Novel scalar value is neither necessary nor sufficient for productive organization.',
   'Strict necessity is one sufficient causal test under a specified intervention, not universal definition; enabling, preserving, redundant/context-dependent contributions may matter.',
   'Do not install these evaluation criteria as machine objectives/primitives.'
 ],
 'boundaries':['Post-run read-only event analysis; no machine transition or writer-removal intervention executed.',
   'No wide-character input; preconstructed organization; not common Phi, natural mechanism formation, recursive accumulation, 9b or 10.']}
OUT.write_text(json.dumps(out,sort_keys=True,indent=2,ensure_ascii=False)+'\n')
print(json.dumps({'status':'ANALYZED_FACTS_ONLY_FUNCTIONAL_NECESSITY_OPEN','result_sha256':out['source_result_sha256'],'target_committed':target_commit,'A_raw_realized':False,'functional_status':'OPEN'},sort_keys=True))
