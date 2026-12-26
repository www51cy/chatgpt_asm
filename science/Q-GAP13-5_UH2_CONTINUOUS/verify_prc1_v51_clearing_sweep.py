import sys,pathlib,runpy,json,itertools,collections,contextlib,io
root=pathlib.Path.cwd(); p=root/'science/Q-GAP13-5_UH2_CONTINUOUS/existing_product_enabling_analysis.py'
captured={}; forbidden=[]
def guard(frame,event,arg):
 n=frame.f_code.co_name; file=frame.f_code.co_filename
 if event=='call' and '/u1r/' in file and (n in {'step','prepare','physical','advance_state'} or n.startswith(('step_','advance_','evolve','_evolve'))):
  forbidden.append(n); raise RuntimeError(n)
 if event=='return' and n=='main' and file==str(p):
  captured['model']=frame.f_locals['relation_stage_model']
sys.setprofile(guard)
try:
 with contextlib.redirect_stdout(io.StringIO()):runpy.run_path(str(p),run_name='__main__')
 m=captured['model']
 from u1r import state as st,relations as rel,resources
 from u1r import unified_basis_v1 as ub,unified_history_v2 as uh
 from u1r.combination_v1 import _latent_history
 d=json.loads((p.parent/'existing_product_enabling_analysis.json').read_bytes())
 a=json.loads((root/d['sources']['fixed8']['path']).read_bytes())['events']['S_uh2_rule_chain']['candidate'][0]
 tick,token=a['tick'],a['token']
 counts=collections.Counter(); mismatches=[]
 for v,w,mask in itertools.product(range(9),range(9),(1,2,3)):
  x=[list(r) for r in a['pre_rel']]; x[0][9:17]=[2,0,v//3,v%3,2,0,w//3,w%3]
  h=[list(r) for r in x]
  if mask&1:h[0][9]=1
  if mask&2:h[0][13]=1
  X,H=tuple(map(tuple,x)),tuple(map(tuple,h))
  if not(st.legal(X,tick) and st.legal(H,tick)):
   counts['invalid_inputs']+=1; continue
  active=tuple(j for j in range(st.C) if X[j][st.S] in (2,3)); occ=tuple(j for j in range(st.C) if X[j][st.S])
  offers=[r for j in active for k in range(0,92,4) if (r:=rel.derive(X,j,k,tick,occ,active)) is not None]
  delta=ub._delta_dict(H,X)
  es=[r for r in offers if r.writes and uh._effective_reads(r)&delta.keys()]
  _,nonmat,nontern,invalid,rejected,part,pv,conf,look,comp=ub._prepare_composition(X,es)
  base=resources.work_cost(active,occ,token,range(0,92,4)); raw=base+uh.FIXED_HISTORY_COST+uh.LATENT_RETENTION_COST+sum(1+len(uh._effective_reads(r)) for r in offers)
  req=raw+comp
  if req>st.GRANT: counts['credit_outside_sweep']+=1;continue
  Y,_,comm,*rest=ub._compose_ub1(X,part,pv,conf,look,tick)
  status=rest[-1]; clear={k for r in comm for k in uh._effective_reads(r) if k in delta} if status=='COMMIT' else set()
  H1,ret=_latent_history(H,X,delta,clear)
  oldclear={k for r in es for k in uh._effective_reads(r) if k in delta} if status=='COMMIT' else set()
  counts['cases']+=1;counts[status]+=1
  if nonmat or nontern or invalid:counts['blocked']+=1
  if oldclear!=clear:counts['old_clearing_set_differs']+=1
  if _latent_history(H,X,delta,oldclear)[0]!=H1:counts['old_history_differs']+=1
  r=m(X,H,tick,token,'unified','D_v51_audit')
  actual=(r['status'],r['requested_cost'],r['_rows_out'],r['_history_after'],r['cleared'],r['committed_participating_count'])
  expected=(status,req,Y,H1,[list(k) for k in sorted(clear)],len(comm))
  if actual!=expected:mismatches.append([v,w,mask,status,r['status']])
  else:counts['matches']+=1
finally:sys.setprofile(None)
print(json.dumps(dict(counts=counts,mismatches=mismatches,forbidden_machine_entry_calls=len(forbidden)),indent=2))
