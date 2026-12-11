"""One fixed continuation from the sealed §112 candidate start."""
import gzip,hashlib,json,sys
from pathlib import Path
P=Path(__file__).resolve().parent;ROOT=P.parents[2];D=P.parent/'inherited_execution/run112';O=P/'run116'
for x in (ROOT,ROOT/'bases/U1/G14J/source',ROOT/'engineering/interfaces'):sys.path.insert(0,str(x))
from engineering.candidates.u1_joint_rule_response import JointRuleResponsePool
from engineering.candidates.u1_allocation_refusal import AllocationRefusalPool
from asm_core._bootstrap.node import Node
from checkpoint import read_checkpoint,restore_checkpoint,capture_checkpoint,write_checkpoint
from state_matrix import capture_node_tables,memory_rows_to_matrix
J=json.loads((P/'protocol116.json').read_text());S=json.loads((P.parent/'mature_coverage/protocol105.json').read_text());cut=J['cut'];end=J['end']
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
    assert H(D/'start.json')==J['start_sha256']
    spec=S['inputs']['original'];tape=(ROOT/spec['path']).read_text();assert hashlib.sha256(tape.encode()).hexdigest()==spec['sha256']
    def fresh(cls):return cls(S['shared']['seed'],capacity=3,ttl=40000,budget=len(tape),input_law='widened',reference=False,input_tape=tape)
    cp=read_checkpoint(D/'start.json');p=restore_checkpoint(fresh(AllocationRefusalPool),cp);rid=cp['payload']['run_id'];assert capture_checkpoint(p,run_id=rid)==cp and p._next_tick==cut+1
    p.__class__=JointRuleResponsePool;p.joint_events=[];p.joint_token={};new=capture_checkpoint(p,run_id=rid);a,b=cp['payload'],new['payload']
    assert {k:v for k,v in a.items() if k not in ('pool_class','pool_mro','profile_record','pool_state')}=={k:v for k,v in b.items() if k not in ('pool_class','pool_mro','profile_record','pool_state')}
    old,newstate=dict(a['pool_state']['items']),dict(b['pool_state']['items']);assert set(newstate)-set(old)=={'joint_events','joint_token'} and all(newstate[k]==v for k,v in old.items())
    q=restore_checkpoint(fresh(JointRuleResponsePool),new);assert capture_checkpoint(q,run_id=rid)==new
    m,_=capture_node_tables(q,run_id=rid,tick=cut);ids,mat=memory_rows_to_matrix(m);assert [list(x) for x in mat]==[n[3] for n in ns(q)] and capture_checkpoint(q,run_id=rid)==new
    return q,new,fresh

def main():
    p,start,_=prepare()
    if '--preflight' in sys.argv:
        print(enc(dict(status='PASS',steps=0,next_tick=p._next_tick)));return
    O.mkdir(exist_ok=False);write_checkpoint(O/'start.json',start);off={k:len(v) for k,v in logs(p).items()};issued=done=0;status='BUDGET_COMPLETE'
    with (O/'attempts.jsonl').open('x') as ledger,gzip.open(O/'states.jsonl.gz','wt') as z:
        for t in range(cut+1,end+1):
            if not any(n.live for n in p.nodes.values()):status='NO_LIVE';break
            issued+=1;assert issued<=J['max_steps'];ledger.write(enc(['attempt',t,issued])+'\n');ledger.flush();p.step(t);done+=1;ledger.write(enc(['done',t,done])+'\n');ledger.flush();z.write(enc([t,ns(p)])+'\n')
        ledger.write(enc(['end',issued,done,status])+'\n')
    cp=capture_checkpoint(p,run_id='116-end');write_checkpoint(O/'end.json',cp)
    m,_=capture_node_tables(p,run_id='116-end',tick=cut+done);ids,mat=memory_rows_to_matrix(m);assert capture_checkpoint(p,run_id='116-end')==cp
    ev={k:v[off[k]:] for k,v in logs(p).items()}
    with gzip.open(O/'events.json.gz','wt') as z:z.write(enc(ev))
    result=dict(issued=issued,done=done,status=status,births=[x[:5] for x in ev['events'] if x[0]=='BIRTH'],captures=sum(x['kind']=='capture' for x in ev['joint_events']),compositions=sum(x['kind']=='compose' for x in ev['joint_events']),pending_carries=len(ev['rule_carries']),checks=sum(x['actual_read'] and x['writer']!=x['recipient'] for x in ev['copy_checks']),terminal=[[u,sum(x is not None for x in m)] for u,m in zip(ids,mat)])
    (O/'summary.json').write_text(enc(result)+'\n');(O/'SHA256SUMS').write_text(''.join(H(f)+'  '+f.name+'\n' for f in sorted(O.iterdir()) if f.is_file()));print(enc(result))
if __name__=='__main__':main()
