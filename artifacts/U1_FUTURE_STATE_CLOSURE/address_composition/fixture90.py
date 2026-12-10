"""Artificial native transfer then NEXT/READ/WRITE; three six-slot arms."""
import json,sys
from pathlib import Path
P=Path(__file__).resolve().parent;ROOT=P.parents[2]
for x in (ROOT,ROOT/'bases/U1/G14J/source'):sys.path.insert(0,str(x))
from engineering.candidates.u1_material_composition import MaterialCompositionPool
from engineering.candidates.u1_address_composition import AddressCompositionPool

def arm(cls,remove=False):
    p=cls('0'*48,budget=6,input_law='widened',input_tape='甲'*6)
    n=p.nodes[0];n.ptr=89;n.mem[0]=2;n.mem[2]=0;n.mem[89]=1;n.mem[91]=1
    for i,(op,arg) in enumerate([(0,0),(1,0),(2,0),(3,1),(1,0),(2,0)]):
        n.mem[48+4*i:52+4*i]=[op//3,op%3,arg//3,arg%3]
    for t in range(3):p._instr_loop(t,[0])
    assert p.active_key(n)==(0,1) and p.nodes[1].mem[89]==1
    if remove:p.address_token.clear()
    for t in range(3,6):p._instr_loop(t,[0])
    return dict(ptr=n.ptr,reg=n.reg,child=p.nodes[1].mem,checks=p.copy_checks,events=getattr(p,'address_events',[]))
a=arm(MaterialCompositionPool);b=arm(AddressCompositionPool);c=arm(AddressCompositionPool,True)
assert [x['ptr'] for x in (a,b,c)]==[2,91,2]
assert [x['reg'] for x in (a,b,c)]==[0,1,0]
assert b['child'][91]==1 and a['child']==c['child'] and a['child'][2]==0
assert len(b['checks'])==2 and len(a['checks'])==len(c['checks'])==1
print(json.dumps(dict(isa_slots=18,control=a,candidate=b,removal=c),sort_keys=True,separators=(',',':')))
