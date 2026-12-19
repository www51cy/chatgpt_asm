"""Three artificial two-slot arms; no whole-machine ticks."""
import json,sys
from pathlib import Path
P=Path(__file__).resolve().parent;ROOT=P.parents[2]
for x in (ROOT,ROOT/'bases/U1/G14J/source',ROOT/'engineering/interfaces'):sys.path.insert(0,str(x))
from engineering.candidates.u1_live_rule_carry import LiveRuleCarryPool
from engineering.candidates.u1_allocation_refusal import AllocationRefusalPool
from asm_core._bootstrap.node import Node
from checkpoint import capture_checkpoint,restore_checkpoint

def arm(cls,match=True):
    def fresh():return cls('0'*48,capacity=3,budget=2,input_law='widened',input_tape='甲'*2)
    p=fresh();n=p.nodes[0];n.ptr=74;n.mem[47]=1;n.mem[74]=2;n.child=1
    n.mem[48:56]=[0,1,0,0,0,2,0,0]
    c=Node(1,0 if match else -1,1,[0]*92,0);c.mem[47]=2;p.nodes[1]=c;p.nextid=2
    for t in range(2):p._instr_loop(t,[0])
    p.profile_record();cp=capture_checkpoint(p,run_id='115-fixture');q=restore_checkpoint(fresh(),cp);assert capture_checkpoint(q,run_id='115-fixture')==cp
    return dict(rule=c.mem[47],program=c.mem[74],checks=p.copy_checks,carries=getattr(p,'live_rule_carries',[]))
a=arm(AllocationRefusalPool);b=arm(LiveRuleCarryPool);c=arm(LiveRuleCarryPool,False)
assert [a['rule'],b['rule'],c['rule']]==[2,1,2] and a['checks']==b['checks'] and a['program']==b['program']==2 and len(b['carries'])==1 and not c['carries']
print(json.dumps(dict(control=a,candidate=b,nonreciprocal=c,isa_slots=6,whole_steps=0),sort_keys=True,separators=(',',':')))
