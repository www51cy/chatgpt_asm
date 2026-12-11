"""One fixed continuation: existing native pair_only protection, not new ISA."""
import gzip,json,sys
from pathlib import Path
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P.parent/'content_relation_bootstrap'))
import run123 as f
r=f.r;CUT=13427;END=26245;OUT=P/'run124';enc=r.enc;H=r.H

def prepare():
    J=json.loads((P/'protocol124.json').read_text());assert (J['cut'],J['end'])==(CUT,END)
    for path,h in J['source_sha256'].items():assert H(r.ROOT/path)==h,path
    _,_,factory=f.prepare()
    for line in (f.OUT/'SHA256SUMS').read_text().splitlines():
        h,name=line.split(maxsplit=1);assert H(f.OUT/name)==h,name
    old=r.read_checkpoint(f.OUT/'first.json');p=r.restore_exact(factory,old)
    assert p._next_tick==CUT+1 and not p.pair_only and p.pair_checked==0 and not any(p.active_key(n) for n in p.nodes.values())
    assert p.content_bootstrap_events[-1]['tick']==CUT and p.protection
    p.pair_only=True;p.pair_checked=len(p.copy_checks)
    new=r.capture_checkpoint(p,run_id=old['payload']['run_id']);a,b=old['payload'],new['payload'];aa,bb=dict(a['pool_state']['items']),dict(b['pool_state']['items'])
    assert set(aa)==set(bb) and {k for k in aa if aa[k]!=bb[k]}=={'pair_only','pair_checked'}
    assert {k for k in a if a[k]!=b[k]}=={'pool_state','profile_record'}
    def make():
        q=factory();q.pair_only=True;return q
    q=r.restore_exact(make,new);m,_=r.capture_node_tables(q,run_id=new['payload']['run_id'],tick=CUT);ids,mat=r.memory_rows_to_matrix(m)
    assert r.capture_checkpoint(q,run_id=new['payload']['run_id'])==new and [list(x) for x in mat]==[n[3] for n in r.ns(q)]
    return q,new,make

def run():
    p,start,make=prepare();OUT.mkdir(exist_ok=False);r.write_checkpoint(OUT/'start.json',start)
    off={k:len(v) for k,v in r.logs(p).items()};done=0;status='BUDGET_COMPLETE'
    with (OUT/'attempts.jsonl').open('x') as ledger,gzip.open(OUT/'states.jsonl.gz','wt') as z:
        for t in range(CUT+1,END+1):
            if not any(n.live for n in p.nodes.values()):status='NO_LIVE';break
            ledger.write(enc(['attempt',t,done+1])+'\n');ledger.flush();p.step(t);done+=1;ledger.write(enc(['done',t,done])+'\n');ledger.flush();z.write(enc([t,r.ns(p)])+'\n')
            if t==13430:r.write_checkpoint(OUT/'validation.json',r.capture_checkpoint(p,run_id='124-validation'))
        ledger.write(enc(['end',done,done,status])+'\n')
    cp=r.capture_checkpoint(p,run_id='124-end');r.write_checkpoint(OUT/'end.json',cp);assert r.capture_checkpoint(r.restore_exact(make,cp),run_id='124-end')==cp
    ev={k:v[off[k]:] for k,v in r.logs(p).items()}
    with gzip.open(OUT/'events.json.gz','wt') as z:z.write(enc(ev))
    res=dict(done=done,status=status,births=[x[:5] for x in ev['events'] if x[0]=='BIRTH'],checks=len(ev['copy_checks']),blocks=len(ev['blocks']))
    (OUT/'summary.json').write_text(enc(res)+'\n');(OUT/'SHA256SUMS').write_text(''.join(H(x)+'  '+x.name+'\n' for x in sorted(OUT.iterdir()) if x.is_file()));print(enc(res))

if __name__=='__main__':
    if '--preflight' in sys.argv:prepare();print('PASS zero-step preflight')
    else:run()
