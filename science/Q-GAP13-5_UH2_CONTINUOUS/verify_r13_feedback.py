"""D R13 follow-up within fixed successor fixtures, value intervention; no native."""
import pathlib,sys,json
W=pathlib.Path('.').resolve();A=W/'audit_r13';sys.path.insert(0,str(A/'replay_repo/science/Q-GAP13-5_UH2_CONTINUOUS'))
import c_uh2_r13_material_output_prototype as P
C=P.C;R=P.R;st=C.st;C.install_guard();arc=W/'audit_r9/verified_archive'
out=[]
for f,b,off in [(36592,'F',3),(37016,'C',1),(37016,'C',3)]:
 e=C.load_event(f,arc);s=C.state_from_event_post(e) if b=='F' else C.candidate_post_state_from_event(e)[0]
 for i in range(off):s,inf=R.model_step_arm(s,'SWC')
 key=(1,9);orig=s['rows'][1][9];values=[]
 for v in (0,1,2):
  rows=[list(x) for x in s['rows']];rows[1][9]=v;ss=dict(s,rows=tuple(map(tuple,rows)));assert C.is_legal_state(ss)
  n,ii=R.model_step_arm(ss,'SWC');ats=set(ii['token_relations']);reads=[]
  for r in ii['accepted_obj']:
   if r in ats and key in dict(r.reads) and key not in dict(r.writes):
    reads.append({'id':[r.actor,r.address,r.kind],'value':dict(r.reads)[key],'writes':r.writes})
  values.append({'intervention_X':v,'fixed_H':s['history'][1][9],'R0_pre':ii['X'][1][st.R0],'R0_post':n['rows'][1][st.R0],'material_post':n['rows'][1][9],'accepted_nonself_reads':reads,'row_changes':C.diff(ii['X'],ii['rows_out'])})
 out.append({'fixture':f,'branch':b,'offset':off,'original_value':orig,'cases':values})
assert not C.NATIVE_GUARD
(A/'d_r13_feedback_result.json').write_text(json.dumps(out,sort_keys=True,indent=2)+'\n')
print(json.dumps(out,indent=2))
