"""Fixed 2x2 counterfactual from the actual post-grant state; not a new natural law."""
import sys,json,gzip
from pathlib import Path
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P.parent/'organization_opening'))
import run133 as f
from engineering.candidates.u1_organization_factorial import FactorialOrganizationPool
r=f.r;H=r.H;enc=r.enc;CUT=20613;END=f.END;OUT=P/'run134';ARMS=('00','01','10','11')

def prepare():
    j=json.loads((P/'protocol134.json').read_text());assert (j['cut'],j['end'],j['arms'])==(CUT,END,list(ARMS))
    for path,h in j['source_sha256'].items():assert H(r.ROOT/path)==h,path
    _,oldmake=f.prepare();old=r.read_checkpoint(f.OUT/'organization20613.json');p=f.restore(old,oldmake)
    assert p._next_tick==CUT+1 and set(p.waiting_organizations)=={4}
    _,_,fresh=r.prepare()
    def make():return fresh(FactorialOrganizationPool)
    p.__class__=FactorialOrganizationPool;result=[]
    for arm in ARMS:
        p.factorial={'retain':arm[0]=='1','route':arm[1]=='1'};cp=r.capture_checkpoint(p,run_id='134-'+arm)
        a,b=old['payload'],cp['payload'];aa,bb=dict(a['pool_state']['items']),dict(b['pool_state']['items'])
        assert all(a[k]==b[k] for k in a if k not in ('pool_class','pool_mro','profile_record','pool_state','run_id')) and set(bb)-set(aa)=={'factorial'} and all(bb[k]==v for k,v in aa.items())
        q=f.restore(cp,make);m,_=r.capture_node_tables(q,run_id=cp['payload']['run_id'],tick=CUT);ids,mat=r.memory_rows_to_matrix(m)
        assert [list(x) for x in mat]==[n[3] for n in r.ns(q)] and r.capture_checkpoint(q,run_id=cp['payload']['run_id'])==cp
        result.append(cp)
    return result,make

def run():
    cps,make=prepare();OUT.mkdir(exist_ok=False)
    for arm,cp in zip(ARMS,cps):
        p=f.restore(cp,make);d=OUT/arm;d.mkdir();r.write_checkpoint(d/'start.json',cp);off={k:len(v) for k,v in r.logs(p).items()};done=0;offset=len(p.events);seen=len(p.organization_events)
        with (d/'attempts.jsonl').open('x') as a,gzip.open(d/'states.jsonl.gz','wt') as z:
            for t in range(CUT+1,END+1):
                if not any(n.live for n in p.nodes.values()):break
                a.write(enc(['attempt',t])+'\n');a.flush();p.step(t);done+=1;a.write(enc(['done',t])+'\n');a.flush();z.write(enc([t,r.ns(p)])+'\n')
                if len(p.organization_events)>seen:r.write_checkpoint(d/f'organization{t}.json',r.capture_checkpoint(p,run_id=f'134-{arm}-{t}'));seen=len(p.organization_events)
                if any(e[0]=='BIRTH' for e in p.events[offset:]):r.write_checkpoint(d/f'birth{t}.json',r.capture_checkpoint(p,run_id=f'134-{arm}-birth{t}'))
                offset=len(p.events)
        end=r.capture_checkpoint(p,run_id=f'134-{arm}-end');r.write_checkpoint(d/'end.json',end);assert r.capture_checkpoint(f.restore(end,make),run_id=end['payload']['run_id'])==end
        ev={k:v[off[k]:] for k,v in r.logs(p).items()}
        with gzip.open(d/'events.json.gz','wt') as z:z.write(enc(ev))
        res=dict(done=done,organization=ev['organization_events'],births=[x[:5] for x in ev['events'] if x[0]=='BIRTH'],terminal=[[n[0],n[5],sum(v is not None for v in n[3])] for n in r.ns(p)]);(d/'summary.json').write_text(enc(res)+'\n');(d/'SHA256SUMS').write_text(''.join(H(x)+'  '+x.name+'\n' for x in sorted(d.iterdir()) if x.is_file()));print(arm,enc(res),flush=True)
if __name__=='__main__':
    if '--preflight' in sys.argv:prepare();print('PASS four exact migrations and matrices')
    else:run()
