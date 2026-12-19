"""Artificial six-ISA-slot engineering witness, not natural machine ticks."""
import json,sys
from pathlib import Path
P=Path(__file__).resolve().parent; ROOT=P.parents[2]
for x in (ROOT,ROOT/'bases/U1/G14J/source'):sys.path.insert(0,str(x))
from engineering.candidates.u1_resource_composition import ResourceCompositionPool
from engineering.candidates.u1_lease_address import LeaseAddressPool
from asm_core._bootstrap.node import Node

def arm(cls,ablate=False):
    p=cls('0'*48,budget=6,input_law='widened',input_tape='甲'*6)
    n=p.nodes[0]; n.ptr=49
    words=[(0,0),(1,0),(2,0),(3,3),(1,8),(2,0)]
    for i,(op,arg) in enumerate(words):n.mem[48+4*i:52+4*i]=[op//3,op%3,arg//3,arg%3]
    # Real ALLOC, READ, WRITE, NEXT through inherited ISA; no fabricated lease.
    for t in range(4):p._instr_loop(t,[0])
    key=p.active_key(n); assert key==(0,1)
    assert p.leases[key]==set(range(60,64)) and p.nodes[1].mem[49]==0
    before=dict(ptr=n.ptr,lease=sorted(p.leases[key]),validated=sorted(p.validated),checks=p.copy_checks.copy())
    if ablate:p.leases[key].clear()
    for t in range(4,6):p._instr_loop(t,[0])
    return dict(before=before,ptr=n.ptr,reg=n.reg,child=p.nodes[1].mem,lease=sorted(p.leases[key]),checks=p.copy_checks,provenance=p.provenance,trace=p.trace,activation=getattr(p,'lease_address_events',[]),active_key=p.active_key(n))

a=arm(ResourceCompositionPool); b=arm(LeaseAddressPool); c=arm(LeaseAddressPool,True)
assert a['ptr']==c['ptr']==50 and a['reg']==c['reg']==0
assert b['ptr']==62 and b['reg']==1 and b['child'][62]==1 and b['child'][50] is None
assert a['child']==c['child'] and a['child'][50]==0 and a['child'][62] is None
assert all(x['checks'][-1]['actual_read'] and x['active_key']==(0,1) for x in (a,b,c))
assert len(b['activation'])==1 and not c['activation']
print(json.dumps(dict(isa_slots=18,machine_steps=0,control=a,candidate=b,lease_removal=c),sort_keys=True,separators=(',',':')))
