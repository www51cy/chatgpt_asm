"""Five artificial single-slot cases; zero whole-machine steps."""
import json,sys
from pathlib import Path
P=Path(__file__).resolve().parent;ROOT=P.parents[2]
for x in (ROOT,ROOT/'bases/U1/G14J/source',ROOT/'engineering/interfaces'):sys.path.insert(0,str(x))
from engineering.candidates.u1_allocation_refusal import AllocationRefusalPool
from engineering.candidates.u1_mature_coverage import MatureCoveragePool
from asm_core._bootstrap.node import Node
from checkpoint import capture_checkpoint,restore_checkpoint

def arm(cls,case):
    p=cls('0'*48,capacity=3,budget=2,input_law='widened',input_tape='甲'*2);n=p.nodes[0]
    if case!='free':
        p.nodes[1]=Node(1,0,1,[None]*92,0,live=False);p.nodes[2]=Node(2,-1,0,[0]*92,0);p.nextid=3
        if case=='pending':n.child=1
    p._instr_loop(0,[0]);p.profile_record();cp=capture_checkpoint(p,run_id='112-fixture');q=restore_checkpoint(cls('0'*48,capacity=3,budget=2,input_law='widened',input_tape='甲'*2),cp);assert capture_checkpoint(q,run_id='112-fixture')==cp
    return dict(pc=n.pc,denials=p.denials,nodes=len(p.nodes),events=p.events,refusal=getattr(p,'refusal_events',[]))
a=arm(MatureCoveragePool,'full');b=arm(AllocationRefusalPool,'full');c=arm(AllocationRefusalPool,'free');d=arm(AllocationRefusalPool,'pending');e=arm(MatureCoveragePool,'pending')
assert (a['pc'],b['pc'],c['pc'],d['pc'],e['pc'])==(0,1,1,1,1)
assert a['denials']==b['denials']==1 and c['denials']==d['denials']==e['denials']==0
assert len(b['refusal'])==1 and not c['refusal'] and not d['refusal'] and d==e
print(json.dumps(dict(control=a,candidate=b,free=c,pending=d,pending_control=e,isa_slots=5,whole_steps=0),sort_keys=True,separators=(',',':')))
