"""One fixed candidate from actual integrated §126 start; no staged switches."""
import gzip,json,sys
from pathlib import Path
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P.parent/'integrated_reentry'))
import run126 as f
from engineering.candidates.u1_transaction_control_lease import TransactionControlLeasePool
r=f.r;CUT=f.CUT;END=f.END;OUT=P/'run127';enc=r.enc;H=r.H

def prepare():
    J=json.loads((P/'protocol127.json').read_text());assert (J['cut'],J['end'])==(CUT,END)
    for path,h in J['source_sha256'].items():assert H(r.ROOT/path)==h,path
    _,old,factory=f.prepare();assert old==r.read_checkpoint(f.OUT/'start.json')
    for line in (f.OUT/'SHA256SUMS').read_text().splitlines():
        h,name=line.split(maxsplit=1);assert H(f.OUT/name)==h,name
    p=r.restore_exact(factory,old);p.__class__=TransactionControlLeasePool;p.control_lease_events=[]
    new=r.capture_checkpoint(p,run_id=old['payload']['run_id']);a,b=old['payload'],new['payload'];aa,bb=dict(a['pool_state']['items']),dict(b['pool_state']['items'])
    assert all(a[k]==b[k] for k in a if k not in ('pool_class','pool_mro','profile_record','pool_state'))
    assert set(bb)-set(aa)=={'control_lease_events'} and all(bb[k]==v for k,v in aa.items())
    _,_,fresh=r.prepare()
    def make():
        q=fresh(TransactionControlLeasePool);q.pair_only=True;return q
    q=r.restore_exact(make,new);m,_=r.capture_node_tables(q,run_id=new['payload']['run_id'],tick=CUT);ids,mat=r.memory_rows_to_matrix(m)
    assert r.capture_checkpoint(q,run_id=new['payload']['run_id'])==new and [list(x) for x in mat]==[n[3] for n in r.ns(q)]
    return q,new,make

def run():
    p,start,make=prepare();OUT.mkdir(exist_ok=False);r.write_checkpoint(OUT/'start.json',start)
    off={k:len(v) for k,v in r.logs(p).items()};done=0;status='BUDGET_COMPLETE';offset=len(p.events);first=False
    with (OUT/'attempts.jsonl').open('x') as ledger,gzip.open(OUT/'states.jsonl.gz','wt') as z:
        for t in range(CUT+1,END+1):
            if not any(n.live for n in p.nodes.values()):status='NO_LIVE';break
            ledger.write(enc(['attempt',t,done+1])+'\n');ledger.flush();p.step(t);done+=1;ledger.write(enc(['done',t,done])+'\n');ledger.flush();z.write(enc([t,r.ns(p)])+'\n')
            if not first and p.control_lease_events:
                r.write_checkpoint(OUT/'first.json',r.capture_checkpoint(p,run_id='127-first'));first=True
            if any(e[0]=='BIRTH' for e in p.events[offset:]):r.write_checkpoint(OUT/f'birth{t}.json',r.capture_checkpoint(p,run_id=f'127-birth{t}'))
            offset=len(p.events)
        ledger.write(enc(['end',done,done,status])+'\n')
    cp=r.capture_checkpoint(p,run_id='127-end');r.write_checkpoint(OUT/'end.json',cp);assert r.capture_checkpoint(r.restore_exact(make,cp),run_id='127-end')==cp
    ev={k:v[off[k]:] for k,v in r.logs(p).items()}
    with gzip.open(OUT/'events.json.gz','wt') as z:z.write(enc(ev))
    res=dict(done=done,status=status,births=[x[:5] for x in ev['events'] if x[0]=='BIRTH'],guards=ev['control_lease_events'],bootstrap=len(ev['content_bootstrap_events']),reentry=len(ev['active_reentry_events']))
    (OUT/'summary.json').write_text(enc(res)+'\n');(OUT/'SHA256SUMS').write_text(''.join(H(x)+'  '+x.name+'\n' for x in sorted(OUT.iterdir()) if x.is_file()));print(enc(res))
if __name__=='__main__':
    if '--preflight' in sys.argv:prepare();print('PASS zero-step preflight')
    else:run()
