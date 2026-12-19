"""Four synthetic arms; actual ALLOC, READ, WRITE form pair; one BRANCH."""
import json,sys
from pathlib import Path
P=Path(__file__).resolve().parent; ROOT=P.parents[2]
for x in (ROOT,ROOT/'bases/U1/G14J/source'):sys.path.insert(0,str(x))
from engineering.candidates.u1_resource_composition import ResourceCompositionPool
from engineering.candidates.u1_relation_branch import RelationBranchPool

def arm(cls,remove=False,alter=False):
    p=cls('0'*48,budget=4,input_law='widened',input_tape='甲'*4)
    n=p.nodes[0];n.ptr=53
    for i,(op,arg) in enumerate([(0,0),(1,0),(2,0),(7,2)]):
        n.mem[48+4*i:52+4*i]=[op//3,op%3,arg//3,arg%3]
    for t in range(3):p._instr_loop(t,[0])
    c=p.nodes[1];assert p.active_key(n)==(0,1) and n.reg==c.mem[53]==1
    assert p.copy_checks[-1]['actual_read']; source=p.reg_source[0].copy()
    if remove:p.validated.remove((0,1))
    if alter:c.mem[53]=2
    p._instr_loop(3,[0]);assert n.reg==1 and p.reg_source[0]==source
    return dict(pc=n.pc,reg=n.reg,child_value=c.mem[53],checks=p.copy_checks,branches=p.branches,activation=getattr(p,'relation_branch_events',[]),active=p.active_key(n))
a=arm(ResourceCompositionPool);b=arm(RelationBranchPool);c=arm(RelationBranchPool,True);d=arm(RelationBranchPool,alter=True)
assert [x['pc'] for x in (a,b,c,d)]==[4,6,4,4]
assert a['checks']==b['checks']==c['checks']==d['checks']
assert len(b['activation'])==len(d['activation'])==1 and not c['activation']
print(json.dumps(dict(isa_slots=16,machine_steps=0,control=a,candidate=b,relation_removal=c,material_change=d),sort_keys=True,separators=(',',':')))
