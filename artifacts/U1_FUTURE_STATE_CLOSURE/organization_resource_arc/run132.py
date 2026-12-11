"""Fixed candidate suffix from §130 birth20555; no timed switches."""
import sys,json,gzip
from pathlib import Path
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P.parent/'resource_function_conflict'))
import run131 as f
from engineering.candidates.u1_organization_resource_arc import OrganizationResourceArcPool
r=f.r;CUT=f.CUT;END=f.END;H=r.H;enc=r.enc;OUT=P/'run132'

def prepare():
    j=json.loads((P/'protocol132.json').read_text());assert (j['cut'],j['end'])==(CUT,END)
    for path,h in j['source_sha256'].items():assert H(r.ROOT/path)==h,path
    old,_,_=f.prepare();_,_,fresh=r.prepare();p=f.f.g.restore(old,lambda:fresh(f.InheritedSealContinuityPool));p.__class__=OrganizationResourceArcPool;p.waiting_organizations={};p.organization_events=[]
    cp=r.capture_checkpoint(p,run_id='132-start');a,b=old['payload'],cp['payload'];aa,bb=dict(a['pool_state']['items']),dict(b['pool_state']['items']);assert all(a[k]==b[k] for k in a if k not in ('pool_class','pool_mro','profile_record','pool_state','run_id'));assert set(bb)-set(aa)=={'waiting_organizations','organization_events'} and all(bb[k]==v for k,v in aa.items())
    def make():return fresh(OrganizationResourceArcPool)
    q=f.f.g.restore(cp,make);m,_=r.capture_node_tables(q,run_id='132-start',tick=CUT);ids,mat=r.memory_rows_to_matrix(m);assert [list(x) for x in mat]==[n[3] for n in r.ns(q)] and r.capture_checkpoint(q,run_id='132-start')==cp
    return cp,make

def run():
    cp,make=prepare();p=f.f.g.restore(cp,make);OUT.mkdir(exist_ok=False);r.write_checkpoint(OUT/'start.json',cp);off={k:len(v) for k,v in r.logs(p).items()};done=0;seen=set();offset=len(p.events)
    with (OUT/'attempts.jsonl').open('x') as a,gzip.open(OUT/'states.jsonl.gz','wt') as z:
        for t in range(CUT+1,END+1):
            if not any(n.live for n in p.nodes.values()):break
            a.write(enc(['attempt',t])+'\n');a.flush();p.step(t);done+=1;a.write(enc(['done',t])+'\n');a.flush();z.write(enc([t,r.ns(p)])+'\n')
            kinds={e['kind'] for e in p.organization_events}
            for k in sorted(kinds-seen):r.write_checkpoint(OUT/f'{k}{t}.json',r.capture_checkpoint(p,run_id=f'132-{k}-{t}'))
            seen=kinds
            if any(e[0]=='BIRTH' for e in p.events[offset:]):r.write_checkpoint(OUT/f'birth{t}.json',r.capture_checkpoint(p,run_id=f'132-birth{t}'))
            offset=len(p.events)
    end=r.capture_checkpoint(p,run_id='132-end');r.write_checkpoint(OUT/'end.json',end);assert r.capture_checkpoint(f.f.g.restore(end,make),run_id='132-end')==end
    ev={k:v[off[k]:] for k,v in r.logs(p).items()};
    with gzip.open(OUT/'events.json.gz','wt') as z:z.write(enc(ev))
    res=dict(done=done,organization=ev['organization_events'],events=[x[:5] for x in ev['events'] if x[0] in ('ALLOC','BIRTH','RECLAIM')],terminal=[[n[0],n[5],sum(v is not None for v in n[3])] for n in r.ns(p)]);(OUT/'summary.json').write_text(enc(res)+'\n');(OUT/'SHA256SUMS').write_text(''.join(H(x)+'  '+x.name+'\n' for x in sorted(OUT.iterdir()) if x.is_file()));print(enc(res))

if __name__=='__main__':
    if '--preflight' in sys.argv:prepare();print('PASS exact restore/matrix')
    else:run()
