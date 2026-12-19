import copy,json,sys,hashlib
from pathlib import Path
from prior import DriftProbe
from run import tape
from asm_core._bootstrap.isa import decode_code
CUT=20359; END=65000

def projection(p):
 return [(u,tuple(tuple(v) if k=='mem' else v for k in n.__slots__ for v in [getattr(n,k)])) for u,n in p.nodes.items()]
def run(out):
 p=DriftProbe(tape('T3'))
 for t in range(CUT):p.step(t)
 arms={k:copy.deepcopy(p) for k in ('control','validated_remove','lease_cell_remove','sham')}
 key=(0,1);assert key in p.validated and 74 in p.leases[key]
 arms['validated_remove'].validated.remove(key);arms['lease_cell_remove'].leases[key].remove(74);arms['sham'].leases[key].remove(74);arms['sham'].leases[key].add(74)
 result={k:{'births':[],'pc6':[],'validations':[],'first_relation_divergence':None,'first_node_divergence':None} for k in arms}
 for t in range(CUT,END):
  for k,q in arms.items():
   r=result[k]; old=set(q.validated); ec=len(q.events); tc=len(q.trace); fc=len(q.flow_events); ac=dict(q.active_steps)
   q.step(t)
   for e in q.events[ec:]:
    if e[0]=='BIRTH':r['births'].append({'event':e,'word':q.nodes[e[3]].mem[72:76]})
   for e in q.trace[tc:]+q.flow_events[fc:]:
    if e['uid'] in (1,2,3) and e['pc']==6:
     code=q.uid_before[(t,e['uid'])][24:28];r['pc6'].append({'tick':t,'uid':e['uid'],'raw':list(code),'decoded':list(decode_code(code)),'op':e['op'],'arg':e['arg'],'active_increment':q.active_steps[e['uid']]-ac.get(e['uid'],0)})
   if set(q.validated)!=old:r['validations'].append([t,sorted(set(q.validated)-old)])
  c=arms['control']
  for k,q in arms.items():
   r=result[k]
   if projection(c)!=projection(q) and r['first_node_divergence'] is None:r['first_node_divergence']=t
   if (c.validated!=q.validated or c.leases!=q.leases) and r['first_relation_divergence'] is None:r['first_relation_divergence']=t
 for k,q in arms.items():
  r=result[k];r['checks']=q.copy_checks;r['writes']=q.copy_writes;r['events']=q.events;r['removed']=q.removed;r['gate_changes_pc6']=[e for e in q.generic_writes if e['uid'] in (1,2,3) and 72<=e['address']<=75 and e['changed']];r['terminal_validated']=sorted(q.validated);r['terminal_leases']=[(a,sorted(b)) for a,b in sorted(q.leases.items())]
 assert result['sham']['first_node_divergence'] is None
 out.write_text(json.dumps(result,separators=(',',':')))
 for k,r in result.items():
  print(k,'births',[(e['event'][:5],e['word']) for e in r['births']],'pc6',len(r['pc6']),'first',r['pc6'][:3],'validations',r['validations'],'writes',len(r['writes']))
 for k in ('validated_remove','lease_cell_remove','sham'):
  for f in ('checks','writes','events','removed','validations','terminal_validated','terminal_leases'):
   print(k,f,result[k][f]==result['control'][f])
if __name__=='__main__':run(Path(sys.argv[1]))
