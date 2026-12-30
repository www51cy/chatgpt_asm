"""D independent audit of 02ca4887; zero native; preceding D caches authenticated against original manifest/CLOSE."""
import ast, collections, itertools, importlib.util
prefix=(__import__('pathlib').Path('audit_recomp/verify_conflict_increment.py').read_text().split('sys.setprofile(guard)\ntry:')[0]).replace('(A,D,M,P,F)','(A,D,M,P,F,W/"audit_r8v")')
exec(prefix)
V8=W/'audit_r8v'
from u1r import physics,resources
from u1r.combination_v1 import LATENT_RETENTION_COST
from u1r.transition import FIXED_HISTORY_COST
spec=importlib.util.spec_from_file_location('mcl',W/'audit_mcl/c_uh2_minimal_composition_law_v1.py');mcl=importlib.util.module_from_spec(spec);spec.loader.exec_module(mcl)
for k in ('st','rel','uh','_prepare_composition','_compose_ub1','_latent_history'):setattr(mcl,k,globals()[k])
script=V8/'c_uh2_mcl1_r8_validation.py';assert sha(script.read_bytes())=='a65e24b7aa1f172947aa402a5d19159d630d0fe4751f51f2d0e88ed10cff3e62'
tree=ast.parse(script.read_text());main=next(x for x in tree.body if isinstance(x,ast.FunctionDef) and x.name=='main')
names={'state_valid','state_from_event_post','candidate_post_state','metrics_of','model_step','optimized_compose'}
exec(compile(ast.Module(body=[x for x in main.body if isinstance(x,ast.FunctionDef) and x.name in names],type_ignores=[]),str(script),'exec'))
eff=uh._effective_reads
Dchoices={x['step']:x for x in json.load(open(W/'audit_mcl/independent_mcl1_result.json'))['choices']}
claimed=json.load(open(V8/'c_uh2_mcl1_r8_validation_result.json'))
def legal_boundary(s):
 try:st.HistoryWorld(st.World(s['profile'],s['rows'],s['tick'],s['tape'],s['cursor'],s['credit']),s['history']);return True
 except ValueError:return False
def rels_at(X,H,t,active=None,occ=None):
 active=tuple(j for j,r in enumerate(X) if r[st.S] in (2,3)) if active is None else active
 occ=tuple(j for j,r in enumerate(X) if r[st.S]) if occ is None else occ
 d={(j,k) for j,k,_,_ in diff(H,X)}
 rs=tuple(r for j in active for k in range(0,92,4) if (r:=rel.derive(X,j,k,t,occ,active)) is not None)
 return tuple(r for r in rs if r.writes and eff(r)&d)
counts=collections.Counter(); keycounts=collections.Counter()
def tracked_eff(r):
 s=uh._effective_reads(r);keycounts['calls']+=1;keycounts['returned_key_cardinalities']+=len(s);return s
sys.setprofile(guard)
try:
 for t,d in Dchoices.items():
  e=event(t);X=tuple(map(tuple,e['pre_rel']));H=tuple(map(tuple,e['history_before']));el=rels_at(X,H,t-1)
  a=mcl.compose_candidate(X,H,el,t-1,mcl.RULE_PRIMARY)
  eff=tracked_eff
  b=optimized_compose(X,H,el,t-1)
  eff=uh._effective_reads
  assert a['chosen_values']==b['chosen_values']==d['choice'] and a['rows']==b['rows'] and a['history_cleared']==b['history_cleared'] and a['accepted_ids']==tuple(sorted((r.actor,r.address) for r in b['accepted'])) and a['composition_cost']==b['composition_cost'] and a['status']==b['status']=='COMMIT'
  counts.update(b['work']);counts['verified']+=1
 print('optimization',dict(counts),dict(keycounts),flush=True)
 # independently run actual C interface on invalid boundary inputs
 p=state_from_event_post(event(1));negative=[]
 def change_row(s,j,k,v):
  h=[list(r) for r in s['history']];h[j][k]=v;return dict(s,history=tuple(map(tuple,h)))
 for name,s,g in [('illegal_history_material',change_row(p,0,st.M,99),None),('illegal_history_epoch',change_row(p,0,st.E,0),None),('surrogate_token',dict(p,tape=p['tape'][:p['cursor']]+(0xD800,)+p['tape'][p['cursor']+1:]),None),('negative_token',dict(p,tape=p['tape'][:p['cursor']]+(-1,)+p['tape'][p['cursor']+1:]),None),('oversized_grant',p,st.GRANT*2)]:
  n={'case':name,'frozen_boundary_valid':legal_boundary(s),'interface_accepts':state_valid(s)}
  try:
   o,i=model_step(s,'mcl1',grant=g);n.update(status=i['status'],output_boundary_valid=legal_boundary(o),out_credit=o['credit'])
  except Exception as ex:n['error']=type(ex).__name__+': '+str(ex)
  negative.append(n)
 print('negatives',negative,flush=True)
 p=state_from_event_post(event(692));n,i=model_step(p,'mcl1');raw=i['raw_total'];req=i['requested_cost'];base=i['base_cost']+FIXED_HISTORY_COST+LATENT_RETENTION_COST
 budget=[]
 for g in (raw-1,req-1,raw,req):
  q,j=model_step(p,'mcl1',grant=g);assert q['tick']==p['tick']+1 and q['cursor']==p['cursor']+1 and q['tape']==p['tape']
  if g<req:
   d={(a,b):(v,w) for a,b,v,w in diff(p['history'],j['X'])};hh,_=_latent_history(p['history'],j['X'],d,frozenset())
   assert j['status']=='CREDIT_REJECT' and q['rows']==j['X'] and q['history']==hh and not j['cleared'] and q['credit']==g-base and not j['compare_charged']
  else:assert q==dict(n,credit=0) and j['status']=='COMMIT'
  budget.append({'grant':g,'status':j['status'],'charge':j['charged_cost'],'credit':q['credit']})
 print('budget',budget,flush=True)
finally:sys.setprofile(None)
# selection must fail closed rather than catch all exceptions
selected=[t for t in Dchoices if event(t+1)['accepted']]
assert selected==[692,905,1089,1294,2548,5448,6392,6599,11499,15225,24402,28309,36089,36592,37016]
print('selection',selected,flush=True)
aggreg={k:collections.Counter() for k in ('frozen','mcl1')}; out=[]; verified=0
sys.setprofile(guard)
try:
 for t in selected:
  e=event(t);f=state_from_event_post(e);c,_,_=candidate_post_state(e)
  start=f;cs=c;items=[];targets={'frozen':set(),'mcl1':set()}
  for j in range(1,4):
   ff=f;cc=c;f,fi=model_step(f,'frozen');c,ci=model_step(c,'mcl1')
   arch=state_from_event_post(event(t+j));assert f==arch
   # direct optimized at each successor, not just 191 original cases
   co,oi=model_step(cc,'mcl1_optimized');assert co==c and oi['cleared']==ci['cleared'] and oi['metrics']==ci['metrics']
   assert legal_boundary(f) and legal_boundary(c)
   verified+=1
   for k,o,ii in [('frozen',f,fi),('mcl1',c,ci)]:
    aggreg[k].update(ii['metrics']);d=diff(ii['X'],o['rows'])
    fills=[(slot,k1) for slot,k1,v,w in d if st.M<=k1<st.BORN and v==3 and w in (0,1,2)]
    child=[(slot,k1) for slot,k1 in fills if slot==1]
    aggreg[k]['child_fill_occurrences']+=len(child)
    targets[k].update(child)
   items.append({'step':t+j,'frozen':fi['metrics'],'mcl1':ci['metrics'],'frozen_X':fi['X'],'candidate_X':ci['X'],'frozen_rows':f['rows'],'candidate_rows':c['rows'],'frozen_H':f['history'],'candidate_H':c['history'],'frozen_clear':fi['cleared'],'candidate_clear':ci['cleared'],'frozen_cost':fi['charged_cost'],'candidate_cost':ci['charged_cost']})
  lost=[(k,v,c['rows'][1][k]) for k,v in enumerate(f['rows'][1]) if st.M<=k<st.BORN and v in (0,1,2) and c['rows'][1][k]!=v]
  holes=[x for x in lost if x[2]==3]
  new=[k for k in range(st.M,st.BORN) if f['rows'][1][k]==3 and c['rows'][1][k] in (0,1,2)]
  out.append({'fixture':t,'frozen_child_fill_targets':sorted(targets['frozen']),'candidate_child_fill_targets':sorted(targets['mcl1']),'endpoint_frozen_child_value_disagreements':lost,'endpoint_frozen_filled_candidate_hole':holes,'endpoint_new_child_fills':new,'steps':items})
finally:sys.setprofile(None)
print('aggregate', {k:dict(v) for k,v in aggreg.items()},flush=True)
print('endpoint',[(p['fixture'],p['frozen_child_fill_targets'],p['candidate_child_fill_targets'],p['endpoint_frozen_filled_candidate_hole'],p['endpoint_frozen_child_value_disagreements'],p['endpoint_new_child_fills']) for p in out],flush=True)
assert not native
res={'audited_commit':'02ca4887a53cb71bb0f8aa36adf2a87b5c199a34','native':len(native),'selection':selected,'selection_denominator':len(Dchoices),'frozen_archive_matches':verified,'optimized_successor_matches':verified,'work':dict(counts),'actual_eff_calls':dict(keycounts),'negative':negative,'budget':budget,'aggregate':{k:dict(v) for k,v in aggreg.items()},'pairs':out}
(V8/'independent_r8_validation_result.json').write_bytes(canon(res))
