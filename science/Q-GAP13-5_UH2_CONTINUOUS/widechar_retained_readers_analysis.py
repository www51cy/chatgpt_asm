#!/usr/bin/env python3
"""Zero-transition static analysis: retained history coordinates and next offered readers."""
if not __debug__: raise RuntimeError('assertions required')
import hashlib,json,pathlib,sys
ROOT=pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'bases/U1-R/src'))
from u1r import state as st, transition as tr, unified_basis_v1 as ub, unified_history_v2 as uh
RES=ROOT/'artifacts/U1_R_UNIFIED/unified_history_v2/widechar_validation_6_result.json'
OUT=pathlib.Path(__file__).resolve().parent/'widechar_retained_readers_analysis.json'
r=json.loads(RES.read_text())
def delta_map(h,x):
 return {(j,k):(int(h[j][k]),int(x[j][k])) for j in range(st.C) for k in range(102) if h[j][k]!=x[j][k]}
report={'schema':'u1r-uh2-widechar-retained-readers-static-v1','zero_machine_transitions':True,
 'source_result_sha256':hashlib.sha256(RES.read_bytes()).hexdigest(),
 'method':'Reconstruct final candidate base/history from actual event image; call frozen prepare (pure input/derive snapshot) only; no step/successor/credit execution.',
 'seeds':{}}
for sid in ('S_wide_absent_control','S_wide_ascii_A','S_wide_unicode_ming'):
 rec=r['events'][sid]; e=rec['candidate'][0]; img=e['image']['world']
 base=st.World._from_image(img['base']); hist=tuple(tuple(int(v) for v in row) for row in img['history'])
 hw=st.HistoryWorld(base,hist); cw=uh.UH2World(hw)
 X,token,active,occ,after_input,releases,gates,rels,base_cost=tr.prepare(base,False)
 offered=sorted(rels,key=lambda x:(x.actor,x.address))
 dmap=delta_map(hist,X)
 retained={tuple(k) for k in e.get('latent_retained',[])}
 offered_info=[]; retained_readers=[]
 for rel in offered:
  nat={k for k,_ in rel.reads}
  eff=uh._effective_reads(rel)
  trigger=sorted(eff.intersection(dmap))
  info={'actor':int(rel.actor),'address':int(rel.address),'kind':rel.kind,
        'native_reads':[[int(k[0]),int(k[1])] for k in sorted(nat)],
        'effective_reads':[[int(k[0]),int(k[1])] for k in sorted(eff)],
        'trigger_delta_keys':[[int(k[0]),int(k[1])] for k in trigger],
        'reads_retained':[[int(k[0]),int(k[1])] for k in sorted(eff & retained)],
        'writes':[[int(k[0]),int(k[1]),int(v)] for k,v in rel.writes],
        'decision_from_delta':bool(rel.writes and trigger)}
  offered_info.append(info)
  if info['reads_retained'] and info['decision_from_delta']:
   retained_readers.append(info)
 report['seeds'][sid]={
  'candidate_world_retained_count':len(retained),
  'retained_history_coords':[[int(a),int(b)] for a,b in sorted(retained)],
  'history_vs_prepared_next_delta_keys':[[int(k[0]),int(k[1]),int(h),int(x)] for k,(h,x) in sorted(dmap.items())],
  'next_offered_relation_count':len(offered_info),
  'next_offered_relations':offered_info,
  'native_effective_readers_triggered_by_any_delta_after_retention':retained_readers,
  'retained_coords_not_read_by_any_offered_relation':[
    [int(k[0]),int(k[1])] for k in sorted(retained) if not any(k in {tuple(x) for x in o['effective_reads']} for o in offered_info)],
  'note':'Static snapshot after actual step; not an executed second step. Offered/decision are frozen prepare/effective-read evaluation only; no successor state or credit charged.'
 }
report['boundaries']=[
 'Zero-transition read-only static analysis after actual 6-call result; no second step executed, no new budget consumed.',
 'Retained coords/future offered readers are conditional on fixed prepared snapshot/tapes; ABSENT vs non-ABSENT not single-variable; no downstream function/necessity/common Phi/natural proof.',
 'Legacy arm history does not retain deltas; comparison in actual result is bounded input compatibility + candidate history retention.']
OUT.write_text(json.dumps(report,sort_keys=True,indent=2,ensure_ascii=False)+'\n')
print(json.dumps({sid:{'offered':v['next_offered_relation_count'],'triggered_retained_readers':[(x['actor'],x['address'],x['kind'],len(x['reads_retained']),len(x['writes'])) for x in v['native_effective_readers_triggered_by_any_delta_after_retention']],'ret_not_read':v['retained_coords_not_read_by_any_offered_relation'],'delta_keys':len(v['history_vs_prepared_next_delta_keys'])} for sid,v in report['seeds'].items()},sort_keys=True))
