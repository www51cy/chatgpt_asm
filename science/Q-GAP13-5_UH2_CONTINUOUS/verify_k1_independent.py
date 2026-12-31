#!/usr/bin/env python3
"""D K1: source-bound pure algebra; no machine transition, replay or candidate."""
import ast, collections, gzip, hashlib, itertools, json, pathlib, subprocess, sys, types
ROOT=pathlib.Path(__file__).resolve().parents[2]
K=ROOT/'artifacts/K1_CONTRIBUTION_PRESERVING_RECOMBINATION'
SRC=ROOT/'artifacts/M8_MINIMAL_UNIT_WHOLE_COMPOSITION/m8_candidate.py'
V=list(itertools.product(range(3),repeat=3))
def add(*vs):return tuple(sum(t)%3 for t in zip(*vs))
def neg(v):return tuple(-x%3 for x in v)
def main():
 raw=SRC.read_bytes()
 assert hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()=='65b4558367ee412b437b9eff155e55bcaafaf2e1'
 tree=ast.parse(raw)
 ev=next(n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=='eval_rule')
 ns={};exec(compile(ast.Module(body=[ev],type_ignores=[]),str(SRC),'exec'),ns)
 rule=ns['eval_rule']
 targets={}
 for n in ast.walk(tree):
  if isinstance(n,ast.Assign) and isinstance(n.targets[0],ast.Name) and 580<=n.lineno<=592:
   if n.targets[0].id in ('ysum','pb','coeff_sum','new_p'):targets[n.targets[0].id]=n
 code=compile(ast.Module(body=[targets[k] for k in ('ysum','pb','coeff_sum','new_p')],type_ignores=[]),str(SRC),'exec')
 def form(a,b,R,x,y):
  e={'eff':[{'base':0,'output_map':x},{'base':12,'output_map':y}],'units':[{'base':0,'p':(1,)+a},{'base':12,'p':(1,)+b}],'R':R,'TOKEN_READY':1}
  exec(code,e);return e['new_p'][1:],e['ysum']
 rows=[]; slices=0; pairs=0; decode=0
 for R in V:
  out={a:rule((1,)+a,R) for a in V}
  d=out[(0,0,0)]
  rank={1:0,3:1,9:2,27:3}[len(set(out.values()))]
  c=((R[0]+1)%3,(2*R[1]+2)%3,(R[2]+1)%3)
  fibers=collections.defaultdict(list); rev=collections.defaultdict(set); rawjoint=set()
  m0=collections.defaultdict(set);m1=collections.defaultdict(set)
  pa=set();pb=set()
  for a,b in itertools.product(V,repeat=2):
   x,y=out[a],out[b];P,Z=form(a,b,R,x,y);pairs+=1
   assert Z==add(x,y,y)
   s=add(P,neg(Z),neg(c))
   # x+y = A_R*s+2*d, with eval_rule(s)=A_R*s+d.
   xy=add(out[s],d)
   yh=add(Z,neg(xy));xh=add(xy,neg(yh))
   assert (xh,yh)==(x,y);decode+=1
   key=(P,Z);fibers[key].append((a,b));rev[key].add((x,y));rawjoint.add((P,x,y))
   m0[b].add(key);m1[a].add(key)
   if b==(0,0,0):pa.add(P)
   if a==(0,0,0):pb.add(P)
  assert all(len(s)==27 for s in (*m0.values(),*m1.values()));slices+=len(m0)+len(m1)
  assert len(fibers)==len(rawjoint)==3**(3+rank)
  assert {len(v) for v in fibers.values()}=={3**(3-rank)}
  assert all(len(v)==1 for v in rev.values())
  r0={1:0,3:1,9:2,27:3}[len(pa)];r1={1:0,3:1,9:2,27:3}[len(pb)]
  rows.append({'R':R,'rank_A':rank,'rank_A_plus_I':r0,'rank_2A_plus_I':r1,'P_Z_states':len(fibers),'coefficient_pair_fiber':3**(3-rank),'all_fixed_other_slices_injective':True})
 # Call actual pure M8 runtime and recognition helpers on immutable archive rows, not step.
 sys.path.insert(0,str(SRC.parent));import m8_candidate as m
 from types import SimpleNamespace as N
 ctr=collections.Counter();scoped=0;scope_units=0;units=0
 for r in map(json.loads,gzip.decompress((ROOT/'artifacts/U1_R_G1/world.jsonl.gz').read_bytes()).splitlines()):
  a=r['image']['base'];after=N(base=N(rows=a['rows'],tick=a['tick']))
  before=N(base=N(tape=(r['token'],),cursor=0),history=r['history'])
  R,_=m.runtime_operand(before,after);ctr[R]+=1
  row=a['rows'][1];scope=row[m.st.S] in (1,2)
  u=m.recognize_units(row[m.st.M:m.st.BORN]);scoped+=scope;scope_units+=bool(scope and u);units+=bool(u)
 archived=json.loads((K/'k1_result.json').read_text())
 out=subprocess.check_output([sys.executable,'-I',str(K/'k1_contribution_checker.py')]);repro=json.loads(out)
 for x in (archived,repro):
  for v in (x['evidence_gate']['archive'],x['archive_reachability']['archive_gate']):v.pop('path')
 assert archived==repro
 assert dict((str(list(k)),v) for k,v in ctr.items())==archived['archive_reachability']['R_counts']
 test=subprocess.check_output([sys.executable,'-I',str(K/'test_k1_contribution.py')],text=True).strip();assert test=='K1_TESTS_PASS'
 assert pairs==decode==19683 and slices==1458
 assert sum(ctr.values())==320 and scoped==58 and scope_units==0
 h=lambda key:dict(sorted(collections.Counter(r[key] for r in rows).items()))
 assert h('rank_A_plus_I')==h('rank_2A_plus_I')=={0:1,1:2,2:6,3:18}
 print(json.dumps({'audited_head':'e8929186af8cc617d98019b1dc167de0fdac097e','native_step_calls':0,'fixed_archive_replay_steps':0,'k1_reproduced_equal_except_two_host_paths':True,'k1_tests':test,'pins':29,'source_blob':'65b4558367ee412b437b9eff155e55bcaafaf2e1','pair_cases':pairs,'source_product_pair_reconstructed':decode,'fixed_other_injective_slices':slices,'fixed_other_slice_size':27,'rank_A_plus_I_counts':h('rank_A_plus_I'),'rank_2A_plus_I_counts':h('rank_2A_plus_I'),'joint_states_counts':h('P_Z_states'),'minimum_worst_case_side_states':27,'side_observable':'existing M8 ysum=Z=x+2y, temporary/event, NOT installed retained material','conditional_scope':'fixed known R and ordered exactly two sources; no real downstream reader or cost established','archive_runtime':{'records':sum(ctr.values()),'R_counts':{str(list(k)):v for k,v in sorted(ctr.items())},'scope_count':scoped,'scope_recognized_units':scope_units,'recognized_units_states':units},'per_R':rows},indent=2,sort_keys=True))
if __name__=='__main__':main()
