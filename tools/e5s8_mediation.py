import copy,json,sys
from pathlib import Path
from prior import DriftProbe
from run import tape
from e5s8 import projection
p=DriftProbe(tape('T3'))
for t in range(20359):p.step(t)
q=copy.deepcopy(p);q.validated.remove((0,1))
for t in range(20359,38388):p.step(t);q.step(t)
assert p.nodes[3].live and q.nodes[3].live
pre={str(u):[i for i,(a,b) in enumerate(zip(p.nodes[u].mem,q.nodes[u].mem)) if a!=b] for u in p.nodes.keys()&q.nodes.keys()}
assert pre['3']==[74,75]
a=copy.deepcopy(p);b=copy.deepcopy(q);a.nodes[3].mem[74:76]=q.nodes[3].mem[74:76];b.nodes[3].mem[74:76]=p.nodes[3].mem[74:76]
arms={'control':p,'CF1':q,'forward':a,'rescue':b};out={k:{'first_validation':None,'first_writes':[],'first_diff_from_control':None} for k in arms}
for t in range(38388,65000):
 for k,x in arms.items():
  w=len(x.copy_writes);x.step(t);r=out[k]
  if (3,4) in x.validated and r['first_validation'] is None:r['first_validation']=t
  r['first_writes'].extend(e for e in x.copy_writes[w:] if e['writer']==3 and len(r['first_writes'])<10)
 for k,x in arms.items():
  if projection(x)!=projection(p) and out[k]['first_diff_from_control'] is None:out[k]['first_diff_from_control']=t
for k,x in arms.items():out[k]['births']=[e[:5] for e in x.events if e[0]=='BIRTH'];out[k]['validated']=sorted(x.validated);out[k]['uid3_writes']=sum(e['writer']==3 for e in x.copy_writes)
print('birth-state differences',pre);print({k:{f:v for f,v in r.items() if f!='first_writes'} for k,r in out.items()});Path(sys.argv[1]).write_text(json.dumps({'birth_state_differences':pre,'arms':out},indent=2))
