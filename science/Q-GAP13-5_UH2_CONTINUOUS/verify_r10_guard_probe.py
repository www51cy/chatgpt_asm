"""D pure fixed pre_rel SEAL guard counterfactual; no machine native transition."""
import pathlib,sys,json
W=pathlib.Path('.').resolve();A=W/'audit_r10';sys.path.insert(0,str(A/'replay_repo/science/Q-GAP13-5_UH2_CONTINUOUS'))
import c_uh2_mcl1_r9_core as C
C.install_guard();e=C.load_event(5448,W/'audit_r9/verified_archive')
s,*_=C.candidate_post_state_from_event(e);s,_=C.model_step(s,'mcl1_optimized');n,i=C.model_step(s,'mcl1_optimized')
X=i['X'];st=C.st;assert X[1][11]==0
active=tuple(j for j,r in enumerate(s['rows']) if r[st.S] in (2,3));occ=tuple(j for j,r in enumerate(s['rows']) if r[st.S])
res=[]
for value in (0,1,2,3):
 y=[list(r) for r in X];y[1][11]=value;y=tuple(map(tuple,y));assert st.legal(y,s['tick'])
 a={};r=C.rel.derive(y,0,24,s['tick'],occ,active,audit=a);keys=[(k,v) for k,v in a['consumed'] if k[0]==1 and st.M<=k[1]<st.BORN]
 res.append({'f11':value,'first_hole':next((k for k,v in keys if v==3),None),'read_child_material_keys':len(keys),'reason':a['reason'],'offered':r is not None,'consumed':keys})
assert all(x['reason']=='seal-guard' and not x['offered'] for x in res);assert res[0]['first_hole']==(1,15) and res[-1]['first_hole']==(1,11) and not C.NATIVE_GUARD
(A/'d_r10_guard_probe_result.json').write_bytes(C.canon({'fixture':5448,'step':5450,'relation':[0,24],'cases':res,'native_calls':C.NATIVE_GUARD}))
print(res)
