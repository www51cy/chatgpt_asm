"""D R15 ordered causal lineage propagation and full row/history scope of firstfill regression.
Existing fixed R15 steps only; no native transition, no added horizon.
"""
import pathlib,sys,json,collections,itertools
W=pathlib.Path('.').resolve();A=W/'audit_r15';sys.path.insert(0,str(A/'replay_repo/science/Q-GAP13-5_UH2_CONTINUOUS'))
import c_uh2_r15_rule_version_execution as P
R=P.R;C=P.C;st=C.st;arc=W/'audit_r9/verified_archive';C.install_guard()
d=json.loads((W/'audit_r9/d_r9_increment_result.json').read_bytes());D=json.loads((A/'d_r15_version_causality_result.json').read_bytes())
def ident(r,X):return [r.actor,X[r.actor][st.E],r.address-st.M,list(r.word)]
def run_drop(s,arm,v):
 old=P.build_tokens_r15
 def build(X,H,a):
  toks,dt=old(X,H,a);return tuple(r for r in toks if ident(r,X)!=v),dt
 P.build_tokens_r15=build
 try:return P.model_step_r15(s,arm)
 finally:P.build_tokens_r15=old
def ver(rows):
 return [[u,rows[u][st.E],b,list(rows[u][st.M+b:st.M+b+4])] for u in range(st.C) if rows[u][st.S]==1 for b in range(89) if 3 not in rows[u][st.M+b:st.M+b+4]]
def accepted(i,v):return any(ident(r,i['X'])==v for r in i['accepted_token_obj'])
# Deterministic first two links per arm, no outcome selection beyond previously measured local causal evidence.
cases=[]
for arm in ('RWEL_ALL','RWEL_OWN'):
 cs=[z for z in D['causal_version_links'] if z['arm']==arm and z['child_removal_material_effect']][:2]
 for z in cs:
  fx=z['fixture'];b=z['branch'];off=z['step']-fx;e=C.load_event(fx,arc);s=C.state_from_event_post(e) if b=='F' else C.candidate_post_state_from_event(e)[0]
  for j in range(1,off-1):s,_,_=P.model_step_r15(s,arm)
  parent=z['prior_causal_parents'][0];child=z['accepted_version']
  n,i,_=P.model_step_r15(s,arm);nd,di,_=run_drop(s,arm,parent)
  assert accepted(i,parent) and child in ver(n['rows']) and child not in ver(nd['rows'])
  p,pi,_=P.model_step_r15(n,arm);pd,pdi,_=P.model_step_r15(nd,arm)
  assert accepted(pi,child) and not accepted(pdi,child)
  p2,pi2,_=run_drop(n,arm,child)
  cases.append({'fixture':fx,'branch':b,'arm':arm,'parent_step':z['step']-1,'child_step':z['step'],'parent':parent,'child':child,'parent_removal_child_absent':True,'parent_removal_next_child_not_accepted':True,'next_rows_diff':C.diff(pd['rows'],p['rows']),'next_history_diff':C.diff(pd['history'],p['history']),'child_single_removal_rows_diff':C.diff(p2['rows'],p['rows']),'next_target_effect':[[k,dict(r.writes)[tuple(k)]] for r in pi['accepted_token_obj'] if ident(r,pi['X'])==child for k,v in r.writes]})
# Existing 60 single-target regression: compare complete rows and latent history to frozen at same pre_rel.
counts={a:collections.Counter() for a in P.ARMS if a!='frozen'};reg=[]
for step,field,expected,_ in d['historical_firstfill_local']:
 e=C.load_event(step,arc);X=tuple(map(tuple,e['pre_rel']));H=tuple(map(tuple,e['history_before']));t=e['tick'];active=tuple(j for j,r in enumerate(X) if r[st.S] in (2,3));occ=tuple(j for j,r in enumerate(X) if r[st.S]);base=[];gets={}
 for j in active:
  for k in range(0,92,4):
   a={};r=C.rel.derive(X,j,k,t,occ,active,audit=a)
   if r is not None:base.append(r);gets[r]={tuple(key) for key,_ in a['consumed']}
 cost=C.resources.work_cost(active,occ,e['token'],range(0,92,4));base=tuple(sorted(base,key=lambda r:(r.actor,r.address)))
 f=P.compose_r15(X,H,t,base,gets,cost,'frozen');assert f['rows_out'][1][field]==expected
 for a in counts:
  i=P.compose_r15(X,H,t,base,gets,cost,a);assert i['rows_out'][1][field]==expected
  rd=C.diff(f['rows_out'],i['rows_out']);hd=C.diff(f['history_out'],i['history_out']);mat=[z for z in rd if st.M<=z[1]<st.BORN]
  counts[a].update(target_pass=1,rows_differ=bool(rd),history_differ=bool(hd),other_material_keys=len(mat),other_material_steps=bool(mat))
  if rd or hd:reg.append({'step':step,'target':[1,field,expected],'arm':a,'row_diff':rd,'history_diff':hd})
# Exhaustive static word->target equivalence per location, distinct from dynamic activation/word-read support.
own=collections.Counter(sum(v*3**i for i,v in enumerate(w))%4 for w in itertools.product(range(3),repeat=4))
assert not C.NATIVE_GUARD
out={'lineage_interventions':cases,'regression_scope':{a:dict(c) for a,c in counts.items()},'regression_differences':reg,'OWN_operation_target_equivalence_class_sizes':dict(own),'ALL_max_distinct_target_addresses_per_offset':81,'native_calls':C.NATIVE_GUARD}
(A/'d_r15_lineage_and_regression_result.json').write_text(json.dumps(out,sort_keys=True,indent=2)+'\n')
print(json.dumps({'lineage':cases,'regression':out['regression_scope'],'own':dict(own)},indent=2))
