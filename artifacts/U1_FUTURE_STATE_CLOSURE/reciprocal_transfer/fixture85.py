"""Three synthetic arms, 24 ordinary ISA slots; no whole-machine ticks."""
import json,sys
from pathlib import Path
P=Path(__file__).resolve().parent;ROOT=P.parents[2]
for x in (ROOT,ROOT/'bases/U1/G14J/source'):sys.path.insert(0,str(x))
from engineering.candidates.u1_resource_composition import ResourceCompositionPool
from engineering.candidates.u1_reciprocal_transfer import ReciprocalTransferPool

def arm(cls,remove=False):
    p=cls('0'*48,budget=8,input_law='widened',input_tape='甲'*8)
    n=p.nodes[0];n.ptr=89;n.mem[89]=1;n.mem[0]=2
    for i,(op,arg) in enumerate([(0,0),(1,0),(2,0),(6,0),(2,1),(1,0),(2,0),(1,0)]):
        n.mem[48+4*i:52+4*i]=[op//3,op%3,arg//3,arg%3]
    for t in range(6):p._instr_loop(t,[0])
    c=p.nodes[1];assert p.active_key(n)==(0,1) and (n.mem[89],c.mem[89],n.reg)==(2,1,2)
    if remove:p.validated.remove((0,1))
    for t in range(6,8):p._instr_loop(t,[0])
    return dict(parent=n.mem[89],child=c.mem[89],reg=n.reg,checks=p.copy_checks,exchange=getattr(p,'exchange_events',[]))
a=arm(ResourceCompositionPool);b=arm(ReciprocalTransferPool);c=arm(ReciprocalTransferPool,True)
assert [(x['parent'],x['child'],x['reg']) for x in (a,b,c)]==[(2,2,2),(1,2,1),(2,2,2)]
assert a['checks']==b['checks']==c['checks'] and len(b['exchange'])==1 and not c['exchange']
print(json.dumps(dict(isa_slots=24,control=a,candidate=b,removal=c),sort_keys=True,separators=(',',':')))
