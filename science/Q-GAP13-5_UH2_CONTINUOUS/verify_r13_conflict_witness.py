"""D isolated fixed 24402 conflict witness; authenticated R9 cache, no native."""
import pathlib,sys,json
W=pathlib.Path('.').resolve();A=W/'audit_r13';sys.path.insert(0,str(A/'replay_repo/science/Q-GAP13-5_UH2_CONTINUOUS'))
import c_uh2_r13_material_output_prototype as P
R=P.R;C=P.C;st=C.st;C.install_guard()
e=C.load_event(24402,W/'audit_r9/verified_archive');s,*_=C.candidate_post_state_from_event(e)
out={}
for arm in ('SWC','MUSC2'):
 on,i=R.model_step_arm(s,arm);off,j=R.model_step_arm(s,arm,disable_tokens=True)
 en,ii=R.model_step_arm(on,'frozen');dis,jj=R.model_step_arm(off,'frozen')
 key=(1,9)
 prop=[]
 for r in i['accepted_obj']:
  if key in dict(r.writes):prop.append({'id':[r.actor,r.address,r.kind],'word':r.word,'value':dict(r.writes)[key],'R0':dict(r.reads).get((r.actor,st.R0))})
 assert {p['value'] for p in prop}=={0,1} and i['X'][1][9]==on['rows'][1][9]==2 and off['rows'][1][9]==1
 # Confirm next endpoint comparison and true GET source for additional two parent relations.
 out[arm]={'pre_word':i['X'][1][9:13],'proposals':prop,'ternary_table_lookup_index':0,'table_value':i['X'][1][9],'post_on':on['rows'][1][9],'post_off':off['rows'][1][9],'next_post_on':en['rows'][1][9],'next_post_off':dis['rows'][1][9],'next_endpoint_rows_diff':C.diff(dis['rows'],en['rows']),'next_endpoint_history_diff':C.diff(dis['history'],en['history']),'next_extra_disabled_parent_reads':[{'id':[r.actor,r.address],'actual_gets':sorted(jj['gets'][r]),'writes':r.writes} for r in jj['accepted_obj'] if (r.actor,r.address) in ((0,60),(0,80))]}
assert not C.NATIVE_GUARD
(A/'d_r13_conflict_witness.json').write_text(json.dumps(out,indent=2,sort_keys=True)+'\n')
print(json.dumps(out,indent=2))
