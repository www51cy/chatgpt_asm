"""Independent D R10 audit; fixed R9 authenticated archive, zero native calls.
Run from prior D workspace root, with audit_r10/replay_repo source and audit_r9/verified_archive."""
import collections as co, json, pathlib,sys
W=pathlib.Path('.').resolve();A=W/'audit_r10';arc=W/'audit_r9/verified_archive'
sys.path.insert(0,str(A/'replay_repo/science/Q-GAP13-5_UH2_CONTINUOUS'))
import c_uh2_mcl1_r9_core as C
assert C.sha(pathlib.Path(C.__file__).read_bytes())=='5a3d5124d8aec030f51e4e53f751b0809e22e0b51ee820a51228245073ab9e29'
p=W/'audit_r9/c_uh2_mcl1_r9_functional_causal_result.json';assert C.sha(p.read_bytes())=='189e607a84f3ba487e0f0b59ffaff737d3ca277ab176905ce620aecadb26c553'
q=json.loads(p.read_bytes());st=C.st;rel=C.rel
# Reauthenticate sparse archive against the same D trusted manifest/CLOSE chain and object hashes.
src=(W/'audit_recomp/verify_conflict_increment.py').read_text().split('sys.setprofile(guard)\ntry:')[0].replace('(A,D,M,P,F)','(A,D,M,P,F,W/"audit_r8v",W/"audit_r9")')
ns={'__name__':'__audit_archive__'};exec(src,ns)
ts=sorted({t+k for t in q['fixture_steps'] for k in range(7)})
for t in ts:
 assert C.canon(C.load_event(t,arc))==C.canon(ns['event'](t))
print('authenticated',len(ts),flush=True)
C.install_guard(); targets={(x['fixture_step'],tuple(x['key'])):x for x in q['targets']}
counts=co.Counter();branchcounts=co.Counter();out=[];cases=[];rows_by_target=co.defaultdict(lambda:co.defaultdict(list))
for fixture in q['fixture_steps']:
 e=C.load_event(fixture,arc);f=C.state_from_event_post(e);c,*_=C.candidate_post_state_from_event(e)
 for branch,cur,rule in [('F',f,'frozen'),('C',c,'mcl1_optimized')]:
  tgt={k:v for (t,k),v in targets.items() if t==fixture};hist=[]
  initial=cur; origin=fixture if e['pre_rel'][0][st.R0]!=cur['rows'][0][st.R0] else None
  for off in range(1,7):
   t=fixture+off;nxt,info=C.model_step(cur,rule);assert info['status']=='COMMIT'
   if branch=='F':assert nxt==C.state_from_event_post(C.load_event(t,arc));counts['frozen_archive_matches']+=1
   X=info['X'];Y=info['rows_out'];active=tuple(j for j,r in enumerate(cur['rows']) if r[st.S] in (2,3));occ=tuple(j for j,r in enumerate(cur['rows']) if r[st.S])
   # Physical phases can alter registers before any relation; track target effective source to the visible boundary.
   if X[0][st.R0]!=cur['rows'][0][st.R0]:origin=t
   counts['branch_steps']+=1;branchcounts[(branch,'post_s'+str(nxt['rows'][1][st.S]))]+=1
   counts['child_active_pre']+=cur['rows'][1][st.S] in (2,3);counts['child_active_prerel']+=X[1][st.S] in (2,3);counts['child_active_post']+=nxt['rows'][1][st.S] in (2,3)
   if cur['rows'][1][st.S]==1 and nxt['rows'][1][st.S]==2:counts['child_births']+=1
   counts['actor1_offered']+=sum(r.actor==1 for r in info['offered_obj'])
   attempted=[];offered=[];seal=[];accept=set(info['accepted_obj'])
   for j in active:
    for a in range(0,92,4):
     aud={};r=rel.derive(X,j,a,cur['tick'],occ,active,audit=aud)
     gets=dict(aud['consumed']);counts['derive_attempts']+=1
     if r is not None:
      offered.append(r);assert set(gets)==info['gets'][r]
     reason=aud['reason'];counts['derive_'+reason]+=1
     if reason=='seal-guard':
      v=[k for k in gets if k[0]==1 and st.M<=k[1]<st.BORN]
      first_hole=next((k for k in v if gets[k]==3),None)
      seal.append({'actor':j,'address':a,'read_child_material_keys':len(v),'first_hole':first_hole})
     for k in tgt:
      if k not in gets:continue
      selfwrite=r is not None and any(kk==k for kk,v in r.writes)
      kind=r.kind if r is not None else reason
      entry={'step':t,'branch':branch,'relation':[j,a],'kind':kind,'offered':r is not None,'accepted':r in accept if r is not None else False,'self_write':selfwrite,'actual_value':gets[k],'prior_effective_target_write':any(z['step']<t and z['changed'] for z in rows_by_target[(fixture,k)][branch+'writes'])}
      rows_by_target[(fixture,k)][branch+'gets'].append(entry)
      if r is None:counts['failed_guard_target_GET']+=1
      elif selfwrite:counts['offered_selfwrite_target_GET']+=1
      else:counts['offered_nonself_target_GET']+=1
      if r is not None and r in accept and selfwrite:
       value=dict(r.writes)[k];assert j==0 and r.kind=='WRITE' and gets[(j,st.R0)]==value
       rows_by_target[(fixture,k)][branch+'writes'].append({'step':t,'relation':[j,a],'R0':value,'R0_effective_origin_in_fixture':origin,'pre':X[k[0]][k[1]],'post':Y[k[0]][k[1]],'changed':X[k[0]][k[1]]!=Y[k[0]][k[1]],'realized':Y[k[0]][k[1]]==value,'other_written_keys':[kk for kk,v in r.writes if kk!=k]})
       counts['target_actual_R0_writes']+=1
   assert set(offered)==set(info['offered_obj'])
   counts['seal_guard_failures']+=len(seal)
   hist.append({'step':t,'child_status':[cur['rows'][1][st.S],X[1][st.S],nxt['rows'][1][st.S]],'holes_before':cur['rows'][1][st.M:st.BORN].count(3),'holes_pre_rel':X[1][st.M:st.BORN].count(3),'holes_after':nxt['rows'][1][st.M:st.BORN].count(3),'seal_failed':seal,'R0_pre':X[0][st.R0],'R0_post':Y[0][st.R0]})
   if Y[0][st.R0]!=X[0][st.R0]:origin=t
   if off in (3,6):
    for k in tgt:
     field=k[1];w0=st.M+((field-st.M)//4)*4;w=nxt['rows'][1][w0:w0+4]
     rows_by_target[(fixture,k)][branch+'windows'].append({'step':t,'value':nxt['rows'][1][field],'word_start':w0,'word':w,'complete_word':3 not in w,'child_status':nxt['rows'][1][st.S]})
   cur=nxt
  cases.append({'fixture':fixture,'branch':branch,'initial_holes':initial['rows'][1][st.M:st.BORN].count(3),'end_holes':cur['rows'][1][st.M:st.BORN].count(3),'timeline':hist})
# Distinguish target-level, branch-specific, effective state change, and true R0 origin.
for (fixture,k),v in sorted(rows_by_target.items()):
 target=targets[(fixture,k)]
 rec={'fixture':fixture,'key':k,'kind':target['kind'],'branches':{}}
 for b in ('F','C'):
  ws=v[b+'writes'];gs=v[b+'gets'];off=[g for g in gs if g['offered']];failed=[g for g in gs if not g['offered']]
  changes=sorted({x['step'] for x in ws if x['changed']})
  rec['branches'][b]={'writers':ws,'effective_target_change_steps':changes,'offered_GET':off,'failed_attempt_GET':failed,'windows':v[b+'windows']}
  assert len(ws)==len(target['writers'][b]) and len(off)==len(target['consumers'][b])
  branchcounts[(b,'target_write_occurrences')]+=len(ws);branchcounts[(b,'targets_effective_change')]+=bool(changes);branchcounts[(b,'effective_target_change_events')]+=len(changes)
  branchcounts[(b,'target_GET_offered')]+=len(off);branchcounts[(b,'target_GET_failed')]+=len(failed)
  branchcounts[(b,'target_GET_failed_after_change')]+=sum(g['prior_effective_target_write'] for g in failed)
  branchcounts[(b,'writes_origin_before_fixture')]+=sum(x['R0_effective_origin_in_fixture'] is None for x in ws)
  branchcounts[(b,'nonself_offered_GET')]+=sum(not g['self_write'] for g in off)
 out.append(rec)
assert counts['branch_steps']==108 and counts['frozen_archive_matches']==54 and counts['target_actual_R0_writes']==40 and not any(counts[x] for x in ('child_active_pre','child_active_prerel','child_active_post','actor1_offered','child_births'))
assert not C.NATIVE_GUARD
r={'audited_commit':'4f1a9c9252b5916206051b3a06b6022c066c7aa8','native_calls':C.NATIVE_GUARD,'authenticated_events':len(ts),'totals':dict(counts),'branch_totals':{b+':'+k:v for (b,k),v in sorted(branchcounts.items())},'pairs':cases,'targets':out}
(A/'d_r10_mechanism_result.json').write_bytes(C.canon(r))
print(json.dumps({'totals':r['totals'],'branch_totals':r['branch_totals'],'holes':[(p['fixture'],p['branch'],p['initial_holes'],p['end_holes'],sum(len(e['seal_failed']) for e in p['timeline'])) for p in cases], 'failed_target_get':[(x['fixture'],x['key'],[(b,len(x['branches'][b]['failed_attempt_GET']),sum(z['prior_effective_target_write'] for z in x['branches'][b]['failed_attempt_GET'])) for b in ('F','C')]) for x in out]},ensure_ascii=False),flush=True)
