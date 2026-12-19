"""three artificial seven-slot arms; actual validated repeat transfer."""
import json,sys
from pathlib import Path
P=Path(__file__).resolve().parent;ROOT=P.parents[2]
for x in (ROOT,ROOT/'bases/U1/G14J/source'):sys.path.insert(0,str(x))
from engineering.candidates.u1_resource_composition import ResourceCompositionPool
from engineering.candidates.u1_material_composition import MaterialCompositionPool

def arm(cls, remove=False):
    p=cls('0'*48,budget=10,input_law='widened',input_tape='甲'*10)
    n=p.nodes[0];n.ptr=89;n.mem[89]=1;n.mem[0]=2;n.mem[41]=2
    for i,(op,arg) in enumerate([(0,0),(1,0),(2,0),(6,0),(2,1),(1,0),(2,0)]):
        n.mem[48+4*i:52+4*i]=[op//3,op%3,arg//3,arg%3]
    for t in range(6):p._instr_loop(t,[0])
    c=p.nodes[1];assert p.active_key(n)==(0,1) and (n.mem[89],c.mem[89],n.reg)==(2,1,2)
    # Fixture explicitly pre-fills content cell; not a natural production claim.
    c.mem[41]=2
    if remove:p.validated.remove((0,1))
    p._instr_loop(6,[0])
    return dict(parent=n.mem,child=c.mem,reg=n.reg,checks=p.copy_checks,events=getattr(p,'composition_events',[]))
a=arm(ResourceCompositionPool);b=arm(MaterialCompositionPool);c=arm(MaterialCompositionPool,True)
assert [x['child'][41] for x in (a,b,c)]==[2,0,2]
assert a['parent']==b['parent']==c['parent'] and a['child'][48:]==b['child'][48:]==c['child'][48:]
assert a['checks']==b['checks']==c['checks'] and len(b['events'])==1 and not c['events']
print(json.dumps(dict(isa_slots=21,control=a,candidate=b,removal=c),sort_keys=True,separators=(',',':')))
