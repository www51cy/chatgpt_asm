"""Two artificial arms, actual repeated WRITEs, READ redirect and native NEXT priority."""
import json,sys
from pathlib import Path
P=Path(__file__).resolve().parent;ROOT=P.parents[2]
for x in (ROOT,ROOT/'bases/U1/G14J/source',ROOT/'engineering/interfaces'):sys.path.insert(0,str(x))
from engineering.candidates.u1_mature_coverage import MatureCoveragePool
from engineering.candidates.u1_read_boundary_coverage import ReadBoundaryCoveragePool
from checkpoint import capture_checkpoint,restore_checkpoint
from state_matrix import capture_node_tables,memory_rows_to_matrix

def fresh(cls):return cls('0'*48,budget=20,input_law='widened',input_tape='甲'*20)
def arm(cls):
    p=fresh(cls);n=p.nodes[0];n.ptr=89;n.mem[89]=1;n.mem[90]=2;n.mem[0]=2
    for i,(op,arg) in enumerate([(0,0),(1,0),(2,0),(2,0),(2,0),(1,0),(2,0),(3,1),(1,0)]):n.mem[48+4*i:52+4*i]=[op//3,op%3,arg//3,arg%3]
    for t in range(5):p._instr_loop(t,[0])
    ptr=n.ptr;c=p.nodes[1];checks=[(x['ptr'],x['actual_read']) for x in p.copy_checks]
    p.profile_record();cp=capture_checkpoint(p,run_id='fixture');q=restore_checkpoint(fresh(cls),cp);assert capture_checkpoint(q,run_id='fixture')==cp
    mem,_=capture_node_tables(p,run_id='fixture',tick=0);ids,rows=memory_rows_to_matrix(mem);assert list(rows[ids.index(1)])==c.mem and capture_checkpoint(p,run_id='fixture')==cp
    for t in range(5,9):p._instr_loop(t,[0])
    return dict(first_ptr=ptr,first_checks=checks,checks=[(x['ptr'],x['actual_read']) for x in p.copy_checks],last_ptr=n.ptr,last_reg=n.reg,coverage=p.coverage_events,address=p.address_events)
a=arm(MatureCoveragePool);b=arm(ReadBoundaryCoveragePool)
assert a['first_ptr']==90 and a['first_checks']==[(89,True),(89,True),(90,False)]
assert b['first_ptr']==89 and b['first_checks']==[(89,True),(89,True),(89,True)]
assert b['checks'][-1]==(90,True) and b['last_ptr']==0
assert any(e['kind']=='read_advance' and e['target']==90 for e in b['coverage']) and any(e['kind']=='next_priority' for e in b['coverage'])
print(json.dumps(dict(control=a,candidate=b,isa_slots=18,machine_steps=0),sort_keys=True,separators=(',',':')))
