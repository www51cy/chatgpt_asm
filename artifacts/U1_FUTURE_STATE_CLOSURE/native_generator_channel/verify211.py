"""Bind §211 construction exclusion to §210's actual causal material and checkpoint.
Conditional local write algebra on two archived first soft slots, not a step or counterfactual run.
"""
import csv,gzip,json,sys
from pathlib import Path
from construct211 import A,F,H,options,word,op,lasso,states
from checkpoint import capture_checkpoint,_canonical_bytes
from engineering.candidates.u1_generated_supplier_coexistence import GeneratedSupplierCoexistencePool as C
sys.path.insert(0,str(F/'generator_supplier_coexistence'))
from run206 import exact,load
T=Path(__file__).resolve().parent; P=F/'productive_relation_reception'

def read(p):
    with p.open(newline='',encoding='utf-8-sig') as f:return list(csv.DictReader(f))
def main(output):
    result=json.loads((T/'derived/feasibility211.json').read_text()); assert result['confirmed_ticks']==68488 and result['opportunities']==0
    products=read(P/'products210.csv'); causal=next(r for r in products if r['address']=='61'); assert causal['birth_word']=='0002' and causal['restored_word']=='0102'
    prod=read(P/'production210.csv'); assert [(r['event'],r['tick'],r['parent'],r['child']) for r in prod if r['arm']=='keep']==[('ALLOC','20011','3','4'),('BIRTH','20555','3','4')]
    matrix=read(P/'matrix210.csv'); m=[int(r['value']) for r in sorted((r for r in matrix if r['arm']=='keep' and r['phase']=='start' and r['uid']=='3'),key=lambda r:int(r['address']))]; assert len(m)==92 and m[61]==0
    cp=load(P/'run210/keep/start.json.gz'); p=exact(cp,C); assert p._next_tick==20008 and p.nodes[3].mem==m; assert _canonical_bytes(capture_checkpoint(p,run_id=cp['payload']['run_id']))==_canonical_bytes(cp)
    opts=read(T/'derived/single_edit211.csv'); assert len(opts)==8
    assert set((int(x['address']),int(x['new']),int(x['pc'])) for x in opts if x['uid']=='3')==set(options(m))
    for a,v,pc in options(m):
        n=m.copy();n[a]=v;assert n[60:64]==m[60:64] and op(n,3)==(0,2)
    e=load(A/'events.json.gz'); want={20009:3,23057:7}; prev={}
    for tick,rs in states(A):
        if tick in want:prev[want[tick]]=rs[want[tick]]
        if tick>=max(want):break
    out=[]
    for x in opts:
        uid=int(x['uid']);a=int(x['address']);v=int(x['new']);pc=int(x['pc']);r=prev[uid];t=next(k+1 for k,u in want.items() if u==uid);assert r[6]==pc and op(r[3],pc)==(2,0)
        q=[z for z in e['trace'] if z['tick']==t and z['uid']==uid];assert len(q)==1;q=q[0];assert (q['pc'],q['ptr'],q['reg'],q['child'],q['op'],q['arg'])==(pc,r[7],r[8],-1,2,0)
        assert any(z['tick']==t and z['uid']==uid and z['pc']==pc for z in e['soft_events'])
        # Reject any observed same-tick program mutation at the chosen soft slot.
        assert not any(z['tick']==t and z['uid']==uid and z['address']>=48 and z['changed'] for z in e['generic_writes'])
        assert not any(z['tick']==t and z['recipient']==uid and z['changed'] for z in e['provenance'])
        n=r[3].copy();n[a]=v;assert op(n,pc)==(2,1);before=op(n,pc);ptr=q['ptr'];old=n[ptr];n[ptr]=q['reg'];after=op(n,pc)
        # Environment may change content, so only conditional program-band algebra.
        out.append(dict(uid=uid,tick=t,edit_address=a,edit_value=v,actual_ptr=ptr,actual_reg=q['reg'],target_band='program' if ptr>=48 else 'content',conditional_program_value_change=int(ptr>=48 and old!=q['reg']),conditional_writer_before=str(before),conditional_writer_after=str(after),conditional_new_writer_semantics=int(before!=after),note='fixed observed ptr/reg, not a counterfactual trajectory'))
    with Path(output).open('w',newline='',encoding='utf-8') as f:
        w=csv.DictWriter(f,fieldnames=list(out[0]));w.writeheader();w.writerows(out)
    print('§210 checkpoint exact and matrix non-interference; causal ALLOC unchanged for all four UID3 edits; conditional first-slot algebra 8/8; zero machine steps.')
if __name__=='__main__':main(sys.argv[1])
