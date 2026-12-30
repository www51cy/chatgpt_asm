"""D R14 independent fixed snapshot/model audit.
Run in prior D workspace root with authenticated archive and pinned R14 source.
No native transition. Interventions only within R14 fixtures.
"""
import pathlib,sys,json,collections,hashlib
W=pathlib.Path('.').resolve();A=W/'audit_r14';sys.path.insert(0,str(A/'replay_repo/science/Q-GAP13-5_UH2_CONTINUOUS'))
import c_uh2_r14_ablation_feedback_closure as P
R=P.R;C=P.C;st=C.st;arc=W/'audit_r9/verified_archive'
assert C.sha(pathlib.Path(P.__file__).read_bytes())=='15937f0de4cdb6bd0adf2f0451f6512c810652b24850d66f3760bc14f747e98f'
# Reuse prior D external-anchor chain and compare exact archived event bytes/content.
src=(W/'audit_recomp/verify_conflict_increment.py').read_text().split('sys.setprofile(guard)\ntry:')[0].replace('(A,D,M,P,F)','(A,D,M,P,F,W/"audit_r8v",W/"audit_r9")')
ns={'__name__':'__audit_archive__'};exec(src,ns)
d=json.loads((W/'audit_r9/d_r9_increment_result.json').read_bytes())
ts=sorted(set(P.FIXTURES)|{int(x[0]) for x in d['historical_firstfill_local']}|{f+k for f in P.FIXTURES for k in range(1,5)})
for t in ts:assert C.canon(C.load_event(t,arc))==C.canon(ns['event'](t))
C.install_guard()
def ident(r):return [r.actor,r.address,r.kind]
def getsource(r,X):
 # Payload source distinguished from rule-word/old-target reads.
 if r.kind not in ('CWR_LOAD','CWR_READ'):return None
 op=3*r.word[0]+r.word[1];arg=3*r.word[2]+r.word[3]
 p=X[r.actor][st.P0] if op==1 or arg==8 else arg
 return (r.actor,st.M+p)
def rec(r,X):
 k=getsource(r,X)
 return {'id':ident(r),'word':r.word,'actual_supply_key':k,'supply_value':dict(r.reads).get(k) if k else None,'writes':r.writes}
def run_filtered(s,arm,exclude):
 old=P.build_tokens_r14
 def build(X,H,a):
  toks,det=old(X,H,a);return tuple(r for r in toks if not exclude(r,X)),det
 P.build_tokens_r14=build
 try:return P.model_step_r14(s,arm)
 finally:P.build_tokens_r14=old
def sig(s):
 return {'f9':s['rows'][1][9],'R0':s['rows'][1][st.R0],'Hf9':s['history'][1][9],'P0':s['rows'][1][st.P0],'status':s['rows'][1][st.S]}
def keytrace(i,s,k):
 writers=[r for r in i['accepted_obj'] if k in dict(r.writes)]
 tok=set(i['token_relations'])
 return {'pre':i['X'][k[0]][k[1]],'post':s['rows'][k[0]][k[1]],'proposals':[dict(rec(r,i['X']),token=r in tok,proposal=dict(r.writes)[k],proposal_realized=dict(r.writes)[k]==s['rows'][k[0]][k[1]]) for r in writers]}
# Reconstruct all 72 SWC fixed steps and independently classify material writer proposals and actual source path.
counts=collections.Counter();materials=[];fb=[];timeline=[];starts={};states={};previous={}
for f in P.FIXTURES:
 e=C.load_event(f,arc);fstate=C.state_from_event_post(e);cstate=C.candidate_post_state_from_event(e)[0]
 for b,s in [('F',fstate),('C',cstate)]:
  starts[f,b]=s;prev_changed={}
  for off in range(1,5):
   states[f,b,off]=s;n,i=P.model_step_r14(s,'sliding_both')
   tok=set(i['token_relations']);acc=[r for r in i['accepted_obj'] if r in tok];writes=[r for r in acc if r.kind=='CWR_WRITE'];keys={k for r in writes for k,v in r.writes};changed={tuple(z[:2]):z[2:] for z in C.diff(i['X'],n['rows']) if tuple(z[:2]) in keys}
   counts.update(steps=1,accepted_material_writes=len(writes),odd_accepted_material_writes=sum((3*r.word[2]+r.word[3])%2 for r in writes),material_changed_key_steps=len(changed))
   for k in sorted(keys):
    z=keytrace(i,n,k)
    counts['actual_output_key_steps']+=1
    if z['pre']!=z['post']:
     counts['changed_key_step_with_realized_token_proposal']+=any(w['token'] and w['proposal_realized'] for w in z['proposals'])
     counts['changed_key_step_with_no_realized_token_proposal']+=not any(w['token'] and w['proposal_realized'] for w in z['proposals'])
    materials.append({'fixture':f,'branch':b,'step':f+off,'key':k,**z})
   hit=[]
   for r in i['accepted_obj']:
    k=getsource(r,i['X'])
    if k in prev_changed:
     assert dict(r.reads)[k]==prev_changed[k][1]
     hit.append(rec(r,i['X']))
   if hit:
    counts['feedback_events']+=1;counts['actual_payload_read_occurrences']+=len(hit)
    # Distinguish all accepted R0 producers, and their material sources.
    r0writers=[rec(r,i['X']) for r in i['accepted_obj'] if (1,st.R0) in dict(r.writes)]
    fb.append({'fixture':f,'branch':b,'step':f+off,'hits':hit,'all_R0_writers':r0writers,'R0_before':i['X'][1][st.R0],'R0_after':n['rows'][1][st.R0]})
   if f==37016 and b=='C':
    # Rule at offset 0 flips READ ↔ SEAL, but does it actually derive/accept?
    word=tuple(i['X'][1][9:13]);tokens0=[r for r in i['token_relations'] if (r.actor,r.address)==(1,9)]
    timeline.append({'step':f+off,'pre':sig(s),'post':sig(n),'word_f9':word,'op':3*word[0]+word[1],'word0_offered':[rec(r,i['X']) for r in tokens0],'word0_accepted':[rec(r,i['X']) for r in tokens0 if r in i['accepted_obj']],'f9_writers':keytrace(i,n,(1,9)),'R0_writers':keytrace(i,n,(1,st.R0))})
   prev_changed=changed;s=n
assert counts['accepted_material_writes']==34 and counts['material_changed_key_steps']==6 and counts['actual_payload_read_occurrences']==12
# Trace exact feedback-group necessity and propagation at the three known events.
checks=[]
for f,b,off in [(36592,'F',4),(37016,'C',2),(37016,'C',4)]:
 s=states[f,b,off];n,i=P.model_step_r14(s,'sliding_both');k=(1,9)
 source=lambda r,X:getsource(r,X)==k
 hit=[r for r in i['accepted_obj'] if source(r,i['X'])]
 assert len(hit)==4
 variants={}
 # Remove each consumed-value relation individually, the whole source group, all R0 token producers.
 filters={f'one_{r.address}':(lambda rr,X,r=r:rr==r) for r in hit}
 filters.update({'source_group':source,'all_R0_tokens':lambda r,X:(1,st.R0) in dict(r.writes)})
 for label,flt in filters.items():
  z,iz=run_filtered(s,'sliding_both',flt)
  row={'post':sig(z),'rows_diff':C.diff(n['rows'],z['rows']),'history_diff':C.diff(n['history'],z['history']),'new_R0_writers':keytrace(iz,z,(1,st.R0))}
  # Only propagate within existing t+4: 37018 intervention to 37019 and 37020.
  if off==2:
   zn=z;nn=n;succ=[]
   for q in (3,4):
    zn,zi=P.model_step_r14(zn,'sliding_both');nn,ni=P.model_step_r14(nn,'sliding_both')
    succ.append({'step':f+q,'full':sig(nn),'intervention':sig(zn),'full_f9_writers':keytrace(ni,nn,k),'intervention_f9_writers':keytrace(zi,zn,k),'rows_diff':C.diff(nn['rows'],zn['rows']),'history_diff':C.diff(nn['history'],zn['history'])})
   row['successors']=succ
  variants[label]=row
 checks.append({'fixture':f,'branch':b,'step':f+off,'pre':sig(s),'full':sig(n),'source_readers':[rec(r,i['X']) for r in hit],'full_R0_writers':keytrace(i,n,(1,st.R0)),'variants':variants})
assert not C.NATIVE_GUARD
out={'audited':'5ea1db7e330d42125dbcbd1a942d4b9191c8e208','authenticated_events':len(ts),'counts':dict(counts),'materials':materials,'feedback':fb,'timeline_37016':timeline,'group_removal':checks,'native_calls':C.NATIVE_GUARD}
(A/'d_r14_feedback_necessity_result.json').write_text(json.dumps(out,sort_keys=True,indent=2)+'\n')
print(json.dumps({'counts':dict(counts),'auth':len(ts),'group_removal':[{k:v for k,v in z.items() if k in ('fixture','step','pre','full')} | {'variants':{l: {'post':v['post'],'rows_diff':v['rows_diff'],'successors':[{q:s[q] for q in ('step','full','intervention','rows_diff')} for s in v.get('successors',[])]} for l,v in z['variants'].items()}} for z in checks],'word0':[(z['step'],z['op'],len(z['word0_offered']),len(z['word0_accepted'])) for z in timeline]},indent=2))
