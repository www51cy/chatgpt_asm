"""Fixed original opening under unchanged §132 policy; no staged installation."""
import sys,json,gzip
from pathlib import Path
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P.parent/'organization_resource_arc'))
import run132 as f
from engineering.candidates.u1_organization_resource_arc import OrganizationResourceArcPool
r=f.r;H=r.H;enc=r.enc;END=f.END;OUT=P/'run133';OLD=f.f.OLD
restore=f.f.f.g.restore

def prepare():
    j=json.loads((P/'protocol133.json').read_text());assert (j['start'],j['end'],j['max_steps'])==(0,END,26246)
    for path,h in j['source_sha256'].items():assert H(r.ROOT/path)==h,path
    for d in (OLD,f.OUT):
        for line in (d/'SHA256SUMS').read_text().splitlines():
            h,n=line.split(maxsplit=1);assert H(d/n)==h,n
    _,_,fresh=r.prepare()
    def make():return fresh(OrganizationResourceArcPool)
    p=make();p.profile_record();assert p._next_tick==0 and not p.waiting_organizations and not p.organization_events
    cp=r.capture_checkpoint(p,run_id='133-opening');old=r.read_checkpoint(OLD/'start.json');a,b=old['payload'],cp['payload'];aa,bb=dict(a['pool_state']['items']),dict(b['pool_state']['items']);assert all(a[k]==b[k] for k in a if k not in ('pool_class','pool_mro','profile_record','pool_state','run_id'));assert set(bb)-set(aa)=={'waiting_organizations','organization_events'} and all(bb[k]==v for k,v in aa.items())
    q=restore(cp,make);m,_=r.capture_node_tables(q,run_id='133-opening',tick=0);ids,mat=r.memory_rows_to_matrix(m);assert [list(x) for x in mat]==[n[3] for n in r.ns(q)] and r.capture_checkpoint(q,run_id='133-opening')==cp
    return cp,make

def run():
    cp,make=prepare();p=restore(cp,make);OUT.mkdir(exist_ok=False);r.write_checkpoint(OUT/'start.json',cp);off={k:len(v) for k,v in r.logs(p).items()};done=0;seen=0;offset=len(p.events);status='BUDGET_COMPLETE'
    with (OUT/'attempts.jsonl').open('x') as a,gzip.open(OUT/'states.jsonl.gz','wt') as z:
        for t in range(END+1):
            if not any(n.live for n in p.nodes.values()):status='NO_LIVE';break
            a.write(enc(['attempt',t])+'\n');a.flush();p.step(t);done+=1;a.write(enc(['done',t])+'\n');a.flush();z.write(enc([t,r.ns(p)])+'\n')
            if len(p.organization_events)>seen:r.write_checkpoint(OUT/f'organization{t}.json',r.capture_checkpoint(p,run_id=f'133-org-{t}'));seen=len(p.organization_events)
            if any(e[0]=='BIRTH' for e in p.events[offset:]):r.write_checkpoint(OUT/f'birth{t}.json',r.capture_checkpoint(p,run_id=f'133-birth{t}'))
            offset=len(p.events)
    end=r.capture_checkpoint(p,run_id='133-end');r.write_checkpoint(OUT/'end.json',end);assert r.capture_checkpoint(restore(end,make),run_id='133-end')==end
    ev={k:v[off[k]:] for k,v in r.logs(p).items()}
    with gzip.open(OUT/'events.json.gz','wt') as z:z.write(enc(ev))
    res=dict(done=done,status=status,organization=ev['organization_events'],births=[x[:5] for x in ev['events'] if x[0]=='BIRTH'],terminal=[[n[0],n[5],sum(v is not None for v in n[3])] for n in r.ns(p)]);(OUT/'summary.json').write_text(enc(res)+'\n');(OUT/'SHA256SUMS').write_text(''.join(H(x)+'  '+x.name+'\n' for x in sorted(OUT.iterdir()) if x.is_file()));print(enc(res))

if __name__=='__main__':
    if '--preflight' in sys.argv:prepare();print('PASS original opening identity and restore/matrix')
    else:run()
