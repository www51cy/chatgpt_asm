"""D R14 factor scope countercheck in existing 60 historical pre_rel fixtures."""
import pathlib,sys,json
W=pathlib.Path('.').resolve();A=W/'audit_r14';sys.path.insert(0,str(A/'replay_repo/science/Q-GAP13-5_UH2_CONTINUOUS'))
import c_uh2_r14_ablation_feedback_closure as P
R=P.R;C=P.C;st=C.st;arc=W/'audit_r9/verified_archive'
d=json.loads((W/'audit_r9/d_r9_increment_result.json').read_bytes());C.install_guard()
out=[]
for step,field,expected,_ in d['historical_firstfill_local']:
 e=C.load_event(step,arc);X=tuple(map(tuple,e['pre_rel']));H=tuple(map(tuple,e['history_before']));t=e['tick'];active=tuple(j for j,r in enumerate(X) if r[st.S] in (2,3));occ=tuple(j for j,r in enumerate(X) if r[st.S]);base=[];gets={}
 for j in active:
  for k in range(0,92,4):
   a={};rr=C.rel.derive(X,j,k,t,occ,active,audit=a)
   if rr is not None:base.append(rr);gets[rr]={tuple(key) for key,_ in a['consumed']}
 cost=C.resources.work_cost(active,occ,e['token'],range(0,92,4))
 for arm in ('aligned_both','sliding_odd'):
  res=P.compose_r14(X,H,t,base,gets,cost,arm);toks=set(res['token_relations'])
  wr=[r for r in res['accepted_obj'] if r in toks and r.kind=='CWR_WRITE']
  if not wr:continue
  off=P.compose_r14(X,H,t,base,gets,cost,arm,disable_material_writes=True)
  assert res['rows_out'][1][field]==expected
  out.append({'fixture':step,'arm':arm,'firstfill_target':[1,field,expected],'accepted_writes':[{'id':[r.actor,r.address],'word':r.word,'offset':r.address-st.M,'arg':3*r.word[2]+r.word[3],'writes':r.writes,'outputs':[[k,X[k[0]][k[1]],res['rows_out'][k[0]][k[1]]] for k,v in r.writes]} for r in wr],'row_diff_vs_write_disabled':C.diff(off['rows_out'],res['rows_out']),'H_diff_vs_write_disabled':C.diff(off['history_out'],res['history_out'])})
assert len(out)==2 and {x['arm'] for x in out}=={'aligned_both','sliding_odd'} and not C.NATIVE_GUARD
(A/'d_r14_factor_scope_result.json').write_text(json.dumps(out,sort_keys=True,indent=2)+'\n');print(json.dumps(out,indent=2))
