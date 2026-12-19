"""One fixed candidate continuation from the real §111 factual endpoint."""
import collections,gzip,hashlib,json,sys
from pathlib import Path
P=Path(__file__).resolve().parent;ROOT=P.parents[2];OLD=P.parent/'mature_coverage';D=OLD/'original';START=P.parent/'production_organization/run111/control/end.json'
for x in (ROOT,ROOT/'bases/U1/G14J/source',ROOT/'engineering/interfaces'):sys.path.insert(0,str(x))
from engineering.candidates.u1_allocation_refusal import AllocationRefusalPool
from engineering.candidates.u1_mature_coverage import MatureCoveragePool
from asm_core._bootstrap.node import Node
from checkpoint import read_checkpoint,restore_checkpoint,capture_checkpoint,write_checkpoint
from state_matrix import capture_node_tables,memory_rows_to_matrix
J=json.loads((P/'protocol112.json').read_text());S=json.loads((OLD/'protocol105.json').read_text());cut=J['cut'];end=J['end'];out=P/'run112'
H=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
enc=lambda x:json.dumps(x,sort_keys=True,separators=(',',':'),ensure_ascii=False)
def ns(p):return [[getattr(n,k) for k in Node.__slots__] for _,n in sorted(p.nodes.items())]
def logs(p):return {k:v for k,v in vars(p).items() if isinstance(v,list)}
def prepare():
    for f,h in J['source_sha256'].items():assert H(ROOT/f)==h,f
    mf=ROOT/'bases/U1/G14J_mirror.sha256';assert H(mf)==S['frozen_manifest_sha256']
    for l in mf.read_text().splitlines():
        h,f=l.split(maxsplit=1);assert H(ROOT/'bases/U1/G14J'/f.strip())==h,f
    for l in (D/'SHA256SUMS').read_text().splitlines():
        h,f=l.split(maxsplit=1);assert H(D/f)==h,f
    assert H(START)==J['start_sha256']
    spec=S['inputs']['original'];tape=(ROOT/spec['path']).read_text();assert hashlib.sha256(tape.encode()).hexdigest()==spec['sha256']
    def fresh(cls):return cls(S['shared']['seed'],capacity=3,ttl=40000,budget=len(tape),input_law='widened',reference=False,input_tape=tape)
    cp=read_checkpoint(START);p=restore_checkpoint(fresh(MatureCoveragePool),cp);rid=cp['payload']['run_id'];assert capture_checkpoint(p,run_id=rid)==cp and p._next_tick==cut+1
    with gzip.open(D/'states.jsonl.gz','rt') as f:row=next(n for t,n in map(json.loads,f) if t==cut)
    assert ns(p)==row
    p.__class__=AllocationRefusalPool;p.refusal_events=[]
    new=capture_checkpoint(p,run_id=rid);a,b=cp['payload'],new['payload']
    assert {k:v for k,v in a.items() if k not in ('pool_class','pool_mro','profile_record','pool_state')}=={k:v for k,v in b.items() if k not in ('pool_class','pool_mro','profile_record','pool_state')}
    old,newstate=dict(a['pool_state']['items']),dict(b['pool_state']['items']);assert set(newstate)-set(old)=={'refusal_events'} and all(newstate[k]==v for k,v in old.items())
    q=restore_checkpoint(fresh(AllocationRefusalPool),new);assert capture_checkpoint(q,run_id=rid)==new
    mem,_=capture_node_tables(q,run_id='112-start',tick=cut);ids,mat=memory_rows_to_matrix(mem);assert [list(x) for x in mat]==[n[3] for n in row] and capture_checkpoint(q,run_id=rid)==new
    return q,new

def main():
    p,start=prepare()
    if '--preflight' in sys.argv:
        print(enc(dict(status='PASS',steps=0,next_tick=p._next_tick,initial_nodes=len(p.nodes),mro=[x.__name__ for x in type(p).mro()])));return
    out.mkdir(exist_ok=False);write_checkpoint(out/'start.json',start);off={k:len(v) for k,v in logs(p).items()};issued=done=0;status='BUDGET_COMPLETE'
    with (out/'attempts.jsonl').open('x') as ledger,gzip.open(out/'states.jsonl.gz','wt') as z:
        for t in range(cut+1,end+1):
            if not any(n.live for n in p.nodes.values()):status='NO_LIVE';break
            issued+=1;assert issued<=J['max_steps'];ledger.write(enc(['attempt',t,issued])+'\n');ledger.flush();p.step(t);done+=1;ledger.write(enc(['done',t,done])+'\n');ledger.flush();z.write(enc([t,ns(p)])+'\n')
        ledger.write(enc(['end',issued,done,status])+'\n')
    cp=capture_checkpoint(p,run_id='112-end');write_checkpoint(out/'end.json',cp)
    mem,_=capture_node_tables(p,run_id='112-end',tick=cut+done);ids,mat=memory_rows_to_matrix(mem);assert capture_checkpoint(p,run_id='112-end')==cp
    ev={k:v[off[k]:] for k,v in logs(p).items()};
    with gzip.open(out/'events.json.gz','wt') as z:z.write(enc(ev))
    result=dict(issued=issued,done=done,status=status,births=[x[:5] for x in ev['events'] if x[0]=='BIRTH'],refusals=len(ev['refusal_events']),checks=sum(x['actual_read'] and x['writer']!=x['recipient'] for x in ev['copy_checks']),terminal=[[u,sum(x is not None for x in m)] for u,m in zip(ids,mat)])
    (out/'summary.json').write_text(enc(result)+'\n');(out/'SHA256SUMS').write_text(''.join(H(f)+'  '+f.name+'\n' for f in sorted(out.iterdir()) if f.is_file()));print(enc(result))
if __name__=='__main__':main()
