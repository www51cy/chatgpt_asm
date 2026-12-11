"""Read-only actual history -> algebraic admission and feedback CSV."""
import csv,gzip,json,sys,hashlib
from pathlib import Path
P=Path(__file__).resolve().parent; ROOT=P.parents[2]
for x in (ROOT,ROOT/'bases/U1/G14J/source'):sys.path.insert(0,str(x))
from engineering.candidates.u1_rule_superposition import response
from engineering.candidates.u1_verified_coverage_cursor import next_empty
from asm_core.state import unpack,flat,candidate_step
A=P.parent/'allocation_arc_continuity/run138/arc'; B=P.parent/'offer_consumption_contract/run143'
def load(p):
    with gzip.open(p/'states.jsonl.gz','rt') as f:s=dict(map(json.loads,f))
    with gzip.open(p/'events.json.gz','rt') as f:e=json.load(f)
    return s,e
def node(s,t,u):return next(n for n in s[t] if n[0]==u)
def main():
    a,e=load(A); b,f=load(B)
    tape=dict(json.loads((A/'start.json').read_text())['payload']['pool_state']['items'])['_input_tape']
    rows=[]
    for t,(u,c),receipt,cell,old,new in e['rule_carries']:
        n,ch=node(a,t,u),node(a,t,c); i=cell-45
        assert n[3][cell]==ch[3][cell]==new and old!=new
        assert any(x['tick']==t and x['writer']==u and x['recipient']==c and x['ptr']==receipt[1] and x['actual_read'] for x in e['copy_checks'])
        z=unpack(n[3][:48]);out,o,k,terms=response(z,tape[t+1],i,old);base=flat(candidate_step(z,tape[t+1])); eligible=o is not None and k is not None and o!=k and terms[o]!=0 and terms[k]!=0
        diff=[j for j in range(48) if out[j]!=base[j]]
        if eligible:assert diff==[14*i+6,42+i]
        rows.append(dict(tick=t,parent=u,child=c,rule=i,displaced=old,donor=new,native_route=o,return_route=k,terms=list(terms),eligible=eligible,delta=[(out[j]-base[j])%3 for j in diff],coordinates=diff))
    assert len(rows)==16 and sum(r['eligible'] for r in rows)==1
    with (P/'rule_admission144.csv').open('w',newline='') as h:
        w=csv.DictWriter(h,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
    feedback=[]
    for label,s,ev in [('arc',a,e),('refusal',b,f)]:
        n,c=node(s,25461,8),node(s,25461,9);r=n[3][45];target=next_empty(c[3],0,r);assert target==n[7]
        assert any(x['tick']==25461 and x['kind']=='advance' and x['address']==0 and x['target']==target for x in ev['coverage_events'])
        feedback.append(dict(arm=label,rule=r,target=target,program_empty=[i for i in range(48,92) if c[3][i] is None],next_ptr=node(s,25463,8)[7],read_value=node(s,25464,8)[8],changed_selfwrites=[x for x in ev['selfwrites_all'] if x['writer']==8 and x['tick']==25469]))
    assert [r['target'] for r in feedback]==[50,91]
    result=dict(rule_carries=len(rows),eligible=[r for r in rows if r['eligible']],feedback=feedback,first_parent_content_diff=next(t for t in range(24230,26246) if node(a,t,8)[3][:48]!=node(b,t,8)[3][:48]))
    print(json.dumps(result,sort_keys=True,indent=2))
if __name__=='__main__':main()
