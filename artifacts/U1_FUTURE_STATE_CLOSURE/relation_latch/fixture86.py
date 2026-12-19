"""Three artificial arms, 27 ordinary ISA slots; no whole-machine ticks."""
import json,sys
from pathlib import Path
P=Path(__file__).resolve().parent;ROOT=P.parents[2]
for x in (ROOT,ROOT/'bases/U1/G14J/source'):sys.path.insert(0,str(x))
from engineering.candidates.u1_resource_composition import ResourceCompositionPool
from engineering.candidates.u1_relation_latch import RelationLatchPool

def arm(cls,remove=False):
    p=cls('0'*48,budget=9,input_law='widened',input_tape='甲'*9)
    n=p.nodes[0];n.ptr=89;n.mem[89]=1;n.mem[0]=2
    for i,(op,arg) in enumerate([(0,0),(1,0),(2,0),(6,0),(2,1),(1,0),(2,0),(6,0),(1,0)]):
        n.mem[48+4*i:52+4*i]=[op//3,op%3,arg//3,arg%3]
    for t in range(7):p._instr_loop(t,[0])
    c=p.nodes[1];assert (n.mem[89],c.mem[89],n.reg)==(2,2,2)
    if remove:p.relation_latch.clear()
    p._instr_loop(7,[0]);load=n.reg;source=p.reg_source[0].copy()
    p._instr_loop(8,[0]);assert n.reg==2 and n.mem[89]==2
    return dict(load=load,read=n.reg,source=source,parent=n.mem,child=c.mem,checks=p.copy_checks,events=getattr(p,'latch_events',[]),remaining=len(getattr(p,'relation_latch',{})))
a=arm(ResourceCompositionPool);b=arm(RelationLatchPool);c=arm(RelationLatchPool,True)
assert [x['load'] for x in (a,b,c)]==[2,1,2]
assert a['parent']==b['parent']==c['parent'] and a['child']==b['child']==c['child']
assert a['checks']==b['checks']==c['checks'] and all(x['source']['op']==6 and x['remaining']==0 for x in (a,b,c))
print(json.dumps(dict(isa_slots=27,control=a,candidate=b,removal=c),sort_keys=True,separators=(',',':')))
