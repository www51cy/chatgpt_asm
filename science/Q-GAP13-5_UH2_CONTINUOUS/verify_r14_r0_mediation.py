"""D R14 fixed 37018->37020 R0 mediation and two-source substitutions. Zero native."""
import pathlib,sys,json
W=pathlib.Path('.').resolve();A=W/'audit_r14';sys.path.insert(0,str(A/'replay_repo/science/Q-GAP13-5_UH2_CONTINUOUS'))
import c_uh2_r14_ablation_feedback_closure as P
C=P.C;st=C.st;C.install_guard();arc=W/'audit_r9/verified_archive'
e=C.load_event(37016,arc);s=C.candidate_post_state_from_event(e)[0];s,_=P.model_step_r14(s,'sliding_both')
on,io=P.model_step_r14(s,'sliding_both')
orig=P.build_tokens_r14
def build(X,H,a):
 toks,det=orig(X,H,a);return tuple(r for r in toks if (1,st.R0) not in dict(r.writes)),det
P.build_tokens_r14=build
try:off,ifo=P.model_step_r14(s,'sliding_both')
finally:P.build_tokens_r14=orig
def mod(s,k,v):
 x=[list(r) for r in s['rows']];x[k[0]][k[1]]=v;ss=dict(s,rows=tuple(map(tuple,x)));assert C.is_legal_state(ss);return ss
def summary(s):
 return {'f9':s['rows'][1][9],'f10':s['rows'][1][10],'R0':s['rows'][1][st.R0],'Hf9':s['history'][1][9]}
def consume(s):
 n,i=P.model_step_r14(s,'sliding_both')
 return n,{'state':summary(n),'f9_proposals':[{'id':[r.actor,r.address,r.kind],'value':dict(r.writes)[(1,9)],'word':r.word} for r in i['accepted_obj'] if (1,9) in dict(r.writes)],'R0_proposals':[{'id':[r.actor,r.address,r.kind],'value':dict(r.writes)[(1,st.R0)]} for r in i['accepted_obj'] if (1,st.R0) in dict(r.writes)]}
out={}
for label,v in [('full',on),('all_R0_tokens_removed',off),('full_R0_set_0',mod(on,(1,st.R0),0)),('removed_R0_restored_1',mod(off,(1,st.R0),1))]:
 z=v;seq=[]
 for _ in (3,4):z,i=consume(z);seq.append(i)
 out[label]={'start':summary(v),'steps':seq}
# At 37018 fixed H, independently vary f9 and f10; no data after original horizon.
cases=[]
for a in (0,1,2):
 for b in (0,1,2):
  v=mod(mod(s,(1,9),a),(1,10),b);z,i=consume(v);cases.append({'f9_X':a,'f10_X':b,**i})
assert not C.NATIVE_GUARD
r={'mediation':out,'two_value_interventions':cases,'native_calls':C.NATIVE_GUARD}
(A/'d_r14_r0_mediation_result.json').write_text(json.dumps(r,sort_keys=True,indent=2)+'\n')
print(json.dumps({'mediation':{k:{'start':v['start'],'steps':[x['state'] for x in v['steps']]} for k,v in out.items()},'two_values':[[v['f9_X'],v['f10_X'],v['state']['R0'],v['state']['f9'],len(v['R0_proposals'])] for v in cases]},indent=2))
