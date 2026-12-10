"""Artificial ISA slots, not a natural machine run; matrix and full-state checks."""
import json,sys
from pathlib import Path
P=Path(__file__).resolve().parent; ROOT=P.parents[2]
for x in (ROOT,ROOT/'bases/U1/G14J/source',ROOT/'engineering/interfaces'):sys.path.insert(0,str(x))
from engineering.candidates.u1_verified_rule_carry import VerifiedRuleCarryPool
from engineering.candidates.u1_mature_coverage import MatureCoveragePool
from checkpoint import capture_checkpoint,restore_checkpoint
from state_matrix import capture_node_tables,memory_rows_to_matrix

def fresh(cls):return cls('0'*48,budget=300,input_law='widened',input_tape='甲'*300)
def arm(cls):
    p=fresh(cls);n=p.nodes[0];n.ptr=0
    for i,(op,arg) in enumerate([(0,0),(1,0),(2,0),(4,0)]):n.mem[48+4*i:52+4*i]=[op//3,op%3,arg//3,arg%3]
    t=0
    def slot():
        nonlocal t
        p._instr_loop(t,[0]);t+=1
    def transfer():
        n.pc=1;slot();slot()
    def matrix(tag):
        p.profile_record();cp=capture_checkpoint(p,run_id=tag);rows,_=capture_node_tables(p,run_id=tag,tick=0);ids,mat=memory_rows_to_matrix(rows)
        assert capture_checkpoint(p,run_id=tag)==cp and list(mat[ids.index(1)])==p.nodes[1].mem
        return [i for i,v in enumerate(mat[ids.index(1)]) if v is None]
    for _ in range(3):slot()
    c=p.nodes[1];assert n.ptr==0 and sum(v is not None for v in c.mem)==1
    opening=matrix('opening');n.ptr=53;transfer();assert n.ptr==53
    first=matrix('first-program');transfer();repeat=n.ptr
    if cls is MatureCoveragePool:
        assert p.coverage_active=={(0,1)} and repeat in first
        p.profile_record();cp=capture_checkpoint(p,run_id='active');q=restore_checkpoint(fresh(cls),cp);assert capture_checkpoint(q,run_id='active')==cp
        previous=set(matrix('repeat'))
        while previous:
            assert n.ptr in previous;transfer();current=set(matrix('progress'));assert current==previous-{p.trace[-1]['ptr']};previous=current
        n.pc=3;slot();assert c.live and not p.coverage_active and p.events[-1][0]=='BIRTH'
    return dict(slots=t,opening_missing=len(opening),first_program_missing=len(first),repeat_ptr=repeat,final_missing=len(matrix('end')),births=[x[:5] for x in p.events if x[0]=='BIRTH'],events=getattr(p,'coverage_events',[]))
a=arm(VerifiedRuleCarryPool);b=arm(MatureCoveragePool)
assert a['slots']==7 and b['slots']==188 and a['repeat_ptr']==53 and b['final_missing']==0 and len(b['births'])==1
print(json.dumps(dict(control=a,candidate=b,isa_slots=a['slots']+b['slots'],machine_steps=0),sort_keys=True,separators=(',',':')))
