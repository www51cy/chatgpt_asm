"""Independent D R12/R13 fixed-fixture audit; no native transitions.
Run with prior audit_r9/verified_archive and exact R12/R13 + frozen core.
"""
import pathlib,sys,json,collections,hashlib
W=pathlib.Path('.').resolve();A=W/'audit_r13';sys.path.insert(0,str(A/'replay_repo/science/Q-GAP13-5_UH2_CONTINUOUS'))
import c_uh2_r13_material_output_prototype as P
R=P.R;C=P.C;st=C.st
assert C.sha(pathlib.Path(P.__file__).read_bytes())=='a95b09f46b9b69c1c2772fd6ac57cb89cabe07d57ee9e6d027fb2868dd5cb1fa'
assert C.sha(pathlib.Path(R.__file__).read_bytes())==P.R12_SCRIPT_SHA
arc=W/'audit_r9/verified_archive'
# Prior trusted production manifest/CLOSE and event authentication.
src=(W/'audit_recomp/verify_conflict_increment.py').read_text().split('sys.setprofile(guard)\ntry:')[0].replace('(A,D,M,P,F)','(A,D,M,P,F,W/"audit_r8v",W/"audit_r9")')
ns={'__name__':'__audit_archive__'};exec(src,ns)
d=json.loads((W/'audit_r9/d_r9_increment_result.json').read_bytes())
ts=sorted(set(P.FIXTURES)|{int(x[0]) for x in d['historical_firstfill_local']}|{f+k for f in P.FIXTURES for k in range(1,7)})
for t in ts:assert C.canon(C.load_event(t,arc))==C.canon(ns['event'](t))
C.install_guard()
def diff(a,b):return C.diff(a,b)
def words(rows):
 return {(u,b):tuple(r[st.M+b:st.M+b+4]) for u,r in enumerate(rows) if r[st.S]==1 for b in range(89) if 3 not in r[st.M+b:st.M+b+4]}
def sig(i):
 return {'accepted':[[r.actor,r.address,r.kind,[[list(k),v] for k,v in r.writes]] for r in i['accepted_obj']], 'material_changes':[z for z in diff(i['X'],i['rows_out']) if st.M<=z[1]<st.BORN], 'status':i['status']}
def select(s,arm,mode):
 old=R.build_tokens
 def build(X,H,a):
  toks,det=old(X,H,a)
  return tuple(r for r in toks if (r.kind=='CWR_WRITE')==(mode=='material_only')),det
 R.build_tokens=build
 try:return R.model_step_arm(s,arm)
 finally:R.build_tokens=old
def rels(rs):return [{'id':[r.actor,r.address,r.kind],'reads':r.reads,'writes':r.writes} for r in rs]
# independently trace all material-writing or changed sliding words; compare baseline full-state output
counts={a:collections.Counter() for a in P.ARMS};mat_events=[];changes=[];frozen_matches=0
for f in P.FIXTURES:
 e=C.load_event(f,arc);s0=C.state_from_event_post(e);s1,*_=C.candidate_post_state_from_event(e)
 for branch,s in [('F',s0),('C',s1)]:
  states={a:s for a in P.ARMS}
  for step in range(1,4):
   for a in P.ARMS:
    prev=states[a]; nxt,i=R.model_step_arm(prev,a);states[a]=nxt
    if branch=='F' and a=='frozen':
     assert nxt==C.state_from_event_post(C.load_event(f+step,arc));frozen_matches+=1
    wb=words(i['X']);wa=words(i['rows_out']);new=set(wa)-set(wb);lost=set(wb)-set(wa);changed={k for k in set(wb)&set(wa) if wb[k]!=wa[k]}
    counts[a].update({'steps':1,'sliding_new_complete':len(new),'sliding_lost_complete':len(lost),'sliding_changed_complete':len(changed)})
    toks=set(i['token_relations']);writes=[r for r in i['accepted_obj'] if r in toks and r.kind=='CWR_WRITE']
    if not writes:continue
    ks={k for r in writes for k,v in r.writes};changedmat=[z for z in diff(i['X'],i['rows_out']) if tuple(z[:2]) in ks]
    counts[a]['accepted_mat_writes']+=len(writes);counts[a]['actual_mat_change_keys']+=len(changedmat)
    if changedmat:
     no,n=select(prev,a,'control_only')
     matdiff=[z for z in diff(no['rows'],nxt['rows']) if st.M<=z[1]<st.BORN]
     counts[a]['material_only_necessary_keys']+=len(matdiff)
     # Does a changed material version become a rule/supply read on the next SAME candidate step?
     further,ii=R.model_step_arm(nxt,a)
     nextt=set(ii['token_relations']);cons=[]
     for r in ii['accepted_obj']:
      if r not in nextt:continue
      for j,k,old,newval in changedmat:
       key=(j,k)
       if dict(r.reads).get(key)==newval and key not in dict(r.writes):
        cons.append({'relation':[r.actor,r.address,r.kind],'key':key,'v':newval,'writes':r.writes,'word_read':r.actor==j and r.address<=k<r.address+4})
     counts[a]['next_nonself_accepted_read_occurrences']+=len(cons)
     mat_events.append({'fixture':f,'branch':branch,'step':f+step,'arm':a,'material_changes':changedmat,'control_only_vs_full_material_diff':matdiff,'writers':rels(writes),'sliding_new':sorted(new),'sliding_changed':[[k,wb[k],wa[k]] for k in sorted(changed)],'next_accepted_nonself_reads':cons})
# Exact headline evidence: all-token vs independent write-only, control-only, and crossed X/H states.
e=C.load_event(24402,arc);s,*_=C.candidate_post_state_from_event(e)
cases={}
for a in ('SWC','MUSC2'):
 on,io=R.model_step_arm(s,a);off,if_=R.model_step_arm(s,a,disable_tokens=True);wm,im=select(s,a,'material_only');wc,ic=select(s,a,'control_only')
 arms={'full':(on,io),'none':(off,if_),'material_only':(wm,im),'control_only':(wc,ic)}
 arms['full_rows_off_history']=(dict(on,history=off['history']),None)
 arms['off_rows_full_history']=(dict(off,history=on['history']),None)
 arms['off_rows_full_history_and_off_credit']=(dict(off,history=on['history']),None)
 o={}
 for label,(x,i) in arms.items():
  assert C.is_legal_state(x)
  nn,ni=R.model_step_arm(x,'frozen')
  o[label]={'rowdiff_vs_none':diff(off['rows'],x['rows']),'historydiff_vs_none':diff(off['history'],x['history']),'credit':x['credit'],'accepted_tokens':rels([r for r in i['accepted_obj'] if r in set(i['token_relations'])]) if i else None,'clear_diff_vs_none':[list(k) for k in sorted(set(i['cleared'])-set(if_['cleared']))] if i else None,'successor':sig(ni)}
 cases[a]=o
assert not C.NATIVE_GUARD
out={'head':'ccc75f6b0093baabbe18d05a42e92a4ac1eff5b6','authenticated_production_events':len(ts),'frozen_archive_matches':frozen_matches,'counts':{a:dict(v) for a,v in counts.items()},'material_change_events':mat_events,'headline_24402':cases,'native_calls':C.NATIVE_GUARD}
(A/'d_r13_causal_result.json').write_text(json.dumps(out,sort_keys=True,indent=2)+'\n')
print(json.dumps({'counts':out['counts'],'headline':{a:{l:{'rowdiff':x['rowdiff_vs_none'],'hdiff':x['historydiff_vs_none'],'accepted':len(x['successor']['accepted']),'mat':x['successor']['material_changes']} for l,x in o.items()} for a,o in cases.items()}},indent=2))
