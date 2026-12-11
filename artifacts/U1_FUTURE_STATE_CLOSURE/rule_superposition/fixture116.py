"""Actual READ/WRITE slots and one artificial dynamics update per arm."""
import gzip,json,sys
from pathlib import Path
P=Path(__file__).resolve().parent;ROOT=P.parents[2]
for x in (ROOT,ROOT/'bases/U1/G14J/source',ROOT/'engineering/interfaces'):sys.path.insert(0,str(x))
from engineering.candidates.u1_joint_rule_response import JointRuleResponsePool
from engineering.candidates.u1_allocation_refusal import AllocationRefusalPool
from asm_core._bootstrap.node import Node
from asm_core.state import unpack,flat,candidate_step
from checkpoint import capture_checkpoint,restore_checkpoint
from state_matrix import capture_node_tables,memory_rows_to_matrix
D=P.parent/'inherited_execution/run112';S=json.loads((P.parent/'mature_coverage/protocol105.json').read_text());tape=(ROOT/S['inputs']['original']['path']).read_text();ch=tape[5289]
rows=next(n for t,n in map(json.loads,gzip.open(D/'states.jsonl.gz','rt')) if t==5288);src=next(n for n in rows if n[0]==2);dst=next(n for n in rows if n[0]==3)
def arm(cls,remove=False):
    def fresh():return cls('0'*48,budget=3,input_law='widened',input_tape=ch*3)
    p=fresh();n=p.nodes[0];n.mem[:48]=src[3][:48];n.ptr=82;n.mem[82]=src[3][82];n.child=1;n.mem[48:56]=[0,1,0,0,0,2,0,0]
    c=Node(1,0,1,list(dst[3]),0);p.nodes[1]=c;p.nextid=2
    for t in range(2):p._instr_loop(t,[0])
    p.profile_record();cp=capture_checkpoint(p,run_id='116-fixture');q=restore_checkpoint(fresh(),cp);assert capture_checkpoint(q,run_id='116-fixture')==cp
    m,_=capture_node_tables(q,run_id='116-fixture',tick=1);ids,mat=memory_rows_to_matrix(m);assert list(mat[ids.index(1)])==q.nodes[1].mem and capture_checkpoint(q,run_id='116-fixture')==cp
    if remove:q.joint_token.clear()
    q._update_states(2);return dict(content=q.nodes[1].mem[:48],checks=q.copy_checks,events=getattr(q,'joint_events',[]),remaining=getattr(q,'joint_token',{}))
a=arm(AllocationRefusalPool);b=arm(JointRuleResponsePool);c=arm(JointRuleResponsePool,True)
assert a['checks']==b['checks']==c['checks'] and a['content']==c['content'] and [i for i in range(48) if a['content'][i]!=b['content'][i]]==[20,43] and a['content'][45:]==b['content'][45:]
assert [x['kind'] for x in b['events']]==['capture','compose'] and not b['remaining']
print(json.dumps(dict(isa_slots=6,artificial_dynamics_updates=3,whole_steps=0,control=a,candidate=b,removal=c),sort_keys=True,separators=(',',':')))
