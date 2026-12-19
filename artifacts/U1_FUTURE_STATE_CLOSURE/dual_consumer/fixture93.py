"""Artificial seven-slot arms: distinct material outputs and next native consumer."""
import json,sys
from pathlib import Path
P=Path(__file__).resolve().parent;ROOT=P.parents[2]
for x in (ROOT,ROOT/'bases/U1/G14J/source'):sys.path.insert(0,str(x))
from engineering.candidates.u1_address_composition import AddressCompositionPool
from engineering.candidates.u1_dual_consumer import DualConsumerPool

def arm(cls,remove=False):
    pool=cls('0'*48,budget=7,input_law='widened',input_tape='甲'*7);n=pool.nodes[0];n.ptr=89;n.mem[0]=2;n.mem[89]=1;n.mem[90]=2
    for i,(op,arg) in enumerate([(0,0),(1,0),(2,0),(3,0),(1,0),(2,0),(3,1)]):n.mem[48+4*i:52+4*i]=[op//3,op%3,arg//3,arg%3]
    for t in range(3):pool._instr_loop(t,[0])
    c=pool.nodes[1];assert pool.address_token=={(0,1):(2,89)}
    c.mem[90]=1;c.mem[41]=c.mem[42]=2
    if remove:pool.address_token.clear()
    for t in range(3,7):pool._instr_loop(t,[0])
    return dict(cells=[c.mem[41],c.mem[42]],ptr=n.ptr,checks=pool.copy_checks,composition=pool.composition_events,address=pool.address_events,dual=getattr(pool,'dual_events',[]))
a=arm(AddressCompositionPool);b=arm(DualConsumerPool);c=arm(DualConsumerPool,True)
assert [x['cells'] for x in (a,b,c)]==[[2,0],[0,0],[2,0]]
assert a['checks']==b['checks']==c['checks'] and a['composition']==b['composition']==c['composition']
assert [x['ptr'] for x in (a,b,c)]==[0,0,0]
assert len(b['dual'])==1 and not c['dual']
print(json.dumps(dict(isa_slots=21,control=a,candidate=b,removal=c),sort_keys=True,separators=(',',':')))
