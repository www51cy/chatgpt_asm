#!/usr/bin/env python3
"""Zero-transition history-normalization analytical counterfactual for retained readers."""
if not __debug__: raise RuntimeError('assertions required')
import hashlib,importlib.util,json,pathlib,sys
ROOT=pathlib.Path(__file__).resolve().parents[2]
HERE=ROOT/'artifacts/U1_R_UNIFIED/unified_history_v2'
RES=ROOT/'artifacts/U1_R_UNIFIED/unified_history_v2/widechar_validation_6_result.json'
OUT=pathlib.Path(__file__).resolve().parent/'widechar_history_normalization_counterfactual.json'
def loadmod(n,p):
 s=importlib.util.spec_from_file_location(n,p); m=importlib.util.module_from_spec(s); s.loader.exec_module(m); return m
basec=loadmod('uh2c_cf',HERE/'construct_candidate.py')
sys.path.insert(0,str(ROOT/'bases/U1-R/src'))
from u1r import state as st, transition as tr, unified_basis_v1 as ub, combination_v1 as clr, unified_history_v2 as uh
r=json.loads(RES.read_text()); report={'schema':'u1r-uh2-widechar-history-normalization-counterfactual-v1','zero_machine_transitions':True,
 'source_result_sha256':hashlib.sha256(RES.read_bytes()).hexdigest(),'seeds':{}}
for sid in ('S_wide_ascii_A','S_wide_unicode_ming'):
 e=r['events'][sid]['candidate'][0]; img=e['image']['world']
 base_img=img['base']; rows=[list(map(int,row)) for row in base_img['rows']]
 hist_orig=[list(map(int,row)) for row in img['history']]
 retained=[tuple(int(v) for v in k) for k in e.get('latent_retained',[])]
 hist_norm=[list(row) for row in hist_orig]
 for (a,b) in retained:
  # normalize retained history entries to current exact endpoint value
  hist_norm[a][b]=rows[a][b]
 base=st.World._from_image(base_img)
 hw_orig=st.HistoryWorld(base,tuple(tuple(row) for row in hist_orig))
 hw_norm=st.HistoryWorld(base,tuple(tuple(row) for row in hist_norm))
 X,_,_,_,_,_,_,rels_orig,_=tr.prepare(base,False)
 # base same, prepare X same; compute delta maps directly
 def dmap(h):
  return {(j,k):(int(h[j][k]),int(X[j][k])) for j in range(st.C) for k in range(102) if h[j][k]!=X[j][k]}
 d_o=dmap(hw_orig.history); d_n=dmap(hw_norm.history)
 def act_for(d):
  out={}
  for rel in rels_orig:
   reads=uh._effective_reads(rel); keys=reads.intersection(d)
   out[f'{int(rel.actor)},{int(rel.address)}']={'kind':rel.kind,'keys':[[int(k[0]),int(k[1])] for k in sorted(keys)],
     'decision':bool(rel.writes and keys),'writes':[[int(k[0]),int(k[1]),int(v)] for k,v in rel.writes],
     'read_retained':[[int(k[0]),int(k[1])] for k in sorted(reads & set(retained))]}
  return out
 ao=act_for(d_o); an=act_for(d_n)
 # Pure candidate preview of next step for original and normalized histories
 tape=[int(x) for x in base_img['tape']]; tick=int(base_img['tick']); cursor=int(base_img['cursor']); credit=int(base_img['credit'])
 po=basec.preview(st,tr,ub,clr,'unified',rows,hist_orig,tick,tape,cursor,credit,'candidate')
 pn=basec.preview(st,tr,ub,clr,'unified',rows,hist_norm,tick,tape,cursor,credit,'candidate')
 def summ(p):
  return {'status':p['status'],'offered':[(int(x['actor']),int(x['address']),x['kind']) for x in p['offered']],
          'committed_count':p['committed_count'],'relation_changes':p['relation_changes'],
          'composed_committed':p['composed_committed'],'charged_cost':p['charged_cost'],'credit_after':p['credit_after'],
          'latent_cleared':p['latent_cleared'],'latent_retained':p['latent_retained']}
 so,sn=summ(po),summ(pn)
 report['seeds'][sid]={'retained_coords':[[a,b] for a,b in retained],
  'normalized_entries_count':len(retained),
  'delta_orig_keys':[[j,k] for j,k in sorted(d_o)],
  'delta_norm_keys':[[j,k] for j,k in sorted(d_n)],
  'delta_removed_by_normalization':[[j,k] for j,k in sorted(set(d_o)-set(d_n))],
  'delta_remaining_after_normalization':[[j,k] for j,k in sorted(d_n)],
  'activation_orig':ao,'activation_norm':an,
  'activation_decisions_identical':{k:ao[k]['decision'] for k in ao}=={k:an[k]['decision'] for k in an},
  'eligible_count_orig':sum(1 for v in ao.values() if v['decision']),
  'eligible_count_norm':sum(1 for v in an.values() if v['decision']),
  'static_next_prediction_orig':so,'static_next_prediction_norm':sn,
  'static_next_prediction_equal':so==sn,
  'observed_differences':[k for k in so if so[k]!=sn[k]]}
report['finding']=('For S_wide_unicode_ming the two retained coordinates read by actor0/addr12 WRITE are not necessary for that relation\'s activation under this same prepared snapshot: '
 'normalizing all retained history entries to current values removes those trigger keys but four trigger keys remain so activation/eligibility and full static next prediction are unchanged. '
 'For S_wide_ascii_A no retained coordinate was read by any offered relation. No discriminating future-effective witness is present in this local counterfactual.')
report['boundaries']=['Pure zero-transition same-snapshot analytical counterfactual; prepare/composition preview only, no step/successor/credit execution.',
 'History normalization is not a full machine intervention; no claim about other states/tapes/future sequences or general unreachability.',
 'No new candidate/budget; no downstream function/common Phi/natural formation/9b/10 proof.']
OUT.write_text(json.dumps(report,sort_keys=True,indent=2,ensure_ascii=False)+'\n')
print(json.dumps({sid:{'ret':len(v['retained_coords']),'eligible_o/n':(v['eligible_count_orig'],v['eligible_count_norm']),'decisions_same':v['activation_decisions_identical'],'static_equal':v['static_next_prediction_equal'],'diffs':v['observed_differences']} for sid,v in report['seeds'].items()},sort_keys=True))
