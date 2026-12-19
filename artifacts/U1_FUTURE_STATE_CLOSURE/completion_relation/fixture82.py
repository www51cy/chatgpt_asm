"""Artificial lifecycle fixture: 3 x 8 ISA slots, zero whole-machine ticks."""
import json,sys
from pathlib import Path
P=Path(__file__).resolve().parent; ROOT=P.parents[2]
for x in (ROOT,ROOT/'bases/U1/G14J/source'):sys.path.insert(0,str(x))
from engineering.candidates.u1_resource_composition import ResourceCompositionPool
from engineering.candidates.u1_completion_relation import CompletionRelationPool

def arm(cls,remove=False):
    p=cls('0'*48,budget=8,input_law='widened',input_tape='甲'*8)
    n=p.nodes[0];n.ptr=49
    for i,(op,arg) in enumerate([(0,0),(1,0),(2,0),(3,3),(1,0),(2,0),(4,0)]):
        n.mem[48+4*i:52+4*i]=[op//3,op%3,arg//3,arg%3]
    for t in range(4):p._instr_loop(t,[0])
    c=p.nodes[1];key=p.active_key(n);assert key==(0,1) and p.leases[key]==set(range(60,64))
    # Synthetic near-complete material, only the last hole is filled by actual WRITE.
    c.mem[:]=n.mem; c.mem[50]=None; c.mem[48:52]=[0,1,None,0]
    assert c.mem.count(None)==1 and c.mem[49]==1
    p._instr_loop(4,[0]); before=sorted(p.leases[key]); assert n.ptr==50 and n.reg==0
    if remove:p.leases[key].clear()
    p._instr_loop(5,[0]);assert not c.live and c.mem.count(None)==0 and p.active_key(n) is None
    completed_ptr=c.ptr
    p._instr_loop(6,[0]);assert c.live
    p._instr_loop(7,[1]);assert c.pc==1
    return dict(completed_ptr=completed_ptr,child_reg=c.reg,child_mem=c.mem,events=p.events,checks=p.copy_checks,prior_lease=before,activations=getattr(p,'completion_relation_events',[]),trace=p.trace)
a=arm(ResourceCompositionPool);b=arm(CompletionRelationPool);c=arm(CompletionRelationPool,True)
assert a['completed_ptr']==c['completed_ptr']==0 and b['completed_ptr']==60
assert a['child_reg']==c['child_reg']==0 and b['child_reg']==1
assert a['child_mem']==b['child_mem']==c['child_mem'] and a['events']==b['events']==c['events']
assert len(b['activations'])==1 and not c['activations']
print(json.dumps(dict(isa_slots=24,machine_steps=0,control=a,candidate=b,removal=c),sort_keys=True,separators=(',',':')))
