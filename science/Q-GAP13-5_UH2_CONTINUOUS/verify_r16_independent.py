"""D R16 independently rederive regression and separate state vs law effects.
Usage from existing D audit workspace. No native transitions; fixed one-step
counterfactuals only, plus R15 existing 4-step fixtures for 19 ALL links.
"""
import sys,pathlib,json,collections,gzip,hashlib
W=pathlib.Path('.').resolve(); A=W/'audit_r16'
sys.path.insert(0,str(A/'replay_repo/science/Q-GAP13-5_UH2_CONTINUOUS'))
import c_uh2_r15_rule_version_execution as P
C=P.C; R=P.R; st=C.st; arc=W/'audit_r9/verified_archive'
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
v=W/'audit_r15/d_r15_version_causality_result.json.gz'; l=W/'audit_r15/d_r15_lineage_and_regression_result.json.gz'
assert digest(v)=='4980f2c1f0d6da9496f4cbe729a9acfd537e0cf009bf35528e995c4096318a45'
assert digest(l)=='2c6b2aafb24eb7d298bad0f8c94a2361d11377df4b903ec5153f613e99ba200e'
V=json.loads(gzip.decompress(v.read_bytes())); L=json.loads(gzip.decompress(l.read_bytes()))
src=(W/'audit_recomp/verify_conflict_increment.py').read_text().split('sys.setprofile(guard)\ntry:')[0].replace('(A,D,M,P,F)','(A,D,M,P,F,W/"audit_r8v",W/"audit_r9")')
ns={'__name__':'__audit_archive__'};exec(src,ns)
ts=sorted({z['step'] for z in L['regression_differences']}); events={}
for t in ts:
 e=C.load_event(t,arc);assert C.canon(e)==C.canon(ns['event'](t));events[t]=e
C.install_guard()
def diff(x,y):return C.diff(x,y)
def base_sig(i):return set(i['accepted_obj'])-set(i['token_relations'])
def base_writes(i):return {(k,v,i['rows_out'][k[0]][k[1]]) for r in base_sig(i) for k,v in r.writes}
def mat_diff(a,b):return [z for z in diff(a,b) if st.M<=z[1]<st.BORN]
def post(e,i):
 s=C.state_from_event_post(e);return dict(s,rows=i['rows_out'],history=i['history_out'],credit=st.GRANT-i['charged_cost'])
def compare(a,b,ia,ib):
 return dict(rows=diff(a['rows'],b['rows']),history=diff(a['history'],b['history']),base_relations_changed=base_sig(ia)!=base_sig(ib),base_write_outputs_changed=base_writes(ia)!=base_writes(ib),base_relation_count=[len(base_sig(ia)),len(base_sig(ib))])
def gethits(i,keys):
 return {kind:{k for r in rels for k in i['gets'][r] if k in keys} for kind,rels in [('token',i['accepted_token_obj']),('base',base_sig(i))]}
stats=collections.defaultdict(collections.Counter); records=[]
for z in L['regression_differences']:
 arm=z['arm']; e=events[z['step']]; X=tuple(map(tuple,e['pre_rel']));H=tuple(map(tuple,e['history_before']));t=e['tick']
 active=tuple(j for j,r in enumerate(X) if r[st.S] in (2,3));occ=tuple(j for j,r in enumerate(X) if r[st.S]); br=[];gets={}
 for j in active:
  for k in range(0,92,4):
   a={};r=C.rel.derive(X,j,k,t,occ,active,audit=a)
   if r is not None:br.append(r);gets[r]={tuple(k) for k,v in a['consumed']}
 cost=C.resources.work_cost(active,occ,e['token'],range(0,92,4))
 f=P.compose_r15(X,H,t,br,gets,cost,'frozen'); c=P.compose_r15(X,H,t,br,gets,cost,arm)
 F=C.state_from_event_post(e); Q=post(e,c); assert post(e,f)==F
 assert diff(F['rows'],Q['rows'])==z['row_diff'] and diff(F['history'],Q['history'])==z['history_diff']
 ks={(j,k) for j,k,*_ in mat_diff(F['rows'],Q['rows'])}; assert tuple(z['target'][:2]) not in ks
 # 2x2 state/law factorial. Old-law on both states isolates effect on existing machinery.
 ff,fi,_=P.model_step_r15(F,'frozen');cf,ci,_=P.model_step_r15(Q,'frozen')
 fc,fci,_=P.model_step_r15(F,arm); cc,cci,_=P.model_step_r15(Q,arm)
 old=compare(ff,cf,fi,ci); new=compare(fc,cc,fci,cci); law=compare(ff,fc,fi,fci); mixed=compare(ff,cc,fi,cci)
 actual_diff_keys={(j,k) for j,k,*_ in diff(fci['X'],cci['X'])} & ks
 hits=gethits(cci,ks); diffhits=gethits(cci,actual_diff_keys)
 same=gethits(c,ks)
 target=tuple(z['target'][:2]);j,k=target
 co=stats[arm];co.update(snapshots=1,keys=len(ks),same_key_coverage=len(same['token']),next_key_coverage=len(hits['token']),next_value_different_keys=len(actual_diff_keys),next_different_value_token_keys=len(diffhits['token']),next_different_value_base_keys=len(diffhits['base']),never_read_keys=len(ks-(same['token']|same['base']|hits['token']|hits['base'])),old_law_rows_changed=bool(old['rows']),old_law_history_changed=bool(old['history']),old_law_base_rel_changed=old['base_relations_changed'],old_law_base_write_changed=old['base_write_outputs_changed'],same_candidate_law_rows_changed=bool(new['rows']),same_candidate_law_base_rel_changed=new['base_relations_changed'],law_only_rows_changed=bool(law['rows']),mixed_rows_changed=bool(mixed['rows']),old_law_target_changed=ff['rows'][j][k]!=cf['rows'][j][k],candidate_target_changed=ff['rows'][j][k]!=cc['rows'][j][k])
 records.append({'arm':arm,'step':z['step'],'target':z['target'],'keys':sorted(ks),'same_token_keys':sorted(same['token']),'next_token_keys':sorted(hits['token']),'next_different_value_token_keys':sorted(diffhits['token']),'next_different_value_base_keys':sorted(diffhits['base']),'old_law':old,'same_candidate_law':new,'law_only':law,'mixed':mixed,'target_outputs':[ff['rows'][j][k],cf['rows'][j][k],fc['rows'][j][k],cc['rows'][j][k]]})
print('factorial',json.dumps(stats),flush=True)
# All 19 ALL links, every listed causal parent. Compare matched removal / restore
# (restore means rerun exact original parent relation, not replace all its effects).
def ident(r,X): return [r.actor,X[r.actor][st.E],r.address-st.M,list(r.word)]
def ver(rows):return [[u,rows[u][st.E],b,list(rows[u][st.M+b:st.M+b+4])] for u in range(st.C) if rows[u][st.S]==1 for b in range(89) if 3 not in rows[u][st.M+b:st.M+b+4]]
def drop(s,arm,v):
 old=P.build_tokens_r15
 def build(X,H,a):
  tokens,dt=old(X,H,a);return tuple(r for r in tokens if ident(r,X)!=v),dt
 P.build_tokens_r15=build
 try:return P.model_step_r15(s,arm)
 finally:P.build_tokens_r15=old
links=[];lc=collections.Counter()
for z in V['causal_version_links']:
 if z['arm']!='RWEL_ALL':continue
 fx=z['fixture']; e=C.load_event(fx,arc); s=C.state_from_event_post(e) if z['branch']=='F' else C.candidate_post_state_from_event(e)[0]
 for j in range(1,z['step']-fx-1):s,_,_=P.model_step_r15(s,'RWEL_ALL')
 n,i,_=P.model_step_r15(s,'RWEL_ALL');p,pi,_=P.model_step_r15(n,'RWEL_ALL')
 child=z['accepted_version']; childrel=next(r for r in pi['accepted_token_obj'] if ident(r,pi['X'])==child)
 target=next(iter(dict(childrel.writes)))
 for parent in z['prior_causal_parents']:
  assert any(ident(r,i['X'])==parent for r in i['accepted_token_obj'])
  nd,di,_=drop(s,'RWEL_ALL',parent);pd,pdi,_=P.model_step_r15(nd,'RWEL_ALL')
  absent=child not in ver(nd['rows']); notaccepted=not any(ident(r,pdi['X'])==child for r in pdi['accepted_token_obj'])
  td=pd['rows'][target[0]][target[1]]!=p['rows'][target[0]][target[1]]
  lc.update(parent_pairs=1,child_absent=absent,child_not_accepted=notaccepted,next_material_changed=bool(mat_diff(pd['rows'],p['rows'])),child_target_changed=td,child_locally_causal=bool(z['child_removal_material_effect']),locally_causal_and_target_propagates=td and bool(z['child_removal_material_effect']))
  links.append(dict(fixture=fx,branch=z['branch'],step=z['step'],parent=parent,child=child,child_absent=absent,child_not_accepted=notaccepted,target=list(target),target_output=[pd['rows'][target[0]][target[1]],p['rows'][target[0]][target[1]]],material_diff=mat_diff(pd['rows'],p['rows'])))
assert not C.NATIVE_GUARD
out=dict(authenticated_events=ts,regression_factorial={a:dict(c) for a,c in stats.items()},records=records,ALL_link_summary=dict(lc),ALL_link_records=links,native_calls=C.NATIVE_GUARD)
(A/'d_r16_independent_result.json').write_text(json.dumps(out,sort_keys=True,indent=2)+'\n')
print('links',json.dumps(lc),flush=True)
