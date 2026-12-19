"""Single historical gate proposal withdrawal, not a new natural protection law."""
import sys,json,gzip,csv
from pathlib import Path
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P.parent/'inherited_seal_continuity'))
import run130 as f
from engineering.candidates.u1_inherited_seal_continuity import InheritedSealContinuityPool
from state_matrix import write_table,read_memory_csv,MEMORY_FIELDS
r=f.r;CUT=20555;END=26245;TARGET=20739;OUT=P/'run131';OLD=f.OUT/'opening';H=r.H;enc=r.enc
DIGEST='391cd92a4b6e04d3fc37336e9d6739695947127113c8da3763b6ab1055bc31ab'

class GateCounterfactual(InheritedSealContinuityPool):
    def __init__(self,*a,**kw):
        super().__init__(*a,**kw);self.withdraw={"enabled":False};self.withdrawals=[]
    def _veto_gate(self,ordinal,tick,uid,pc,address,old,new,state_sha256,would_commit):
        if self.withdraw["enabled"] and (tick,uid,pc,address,old,new,state_sha256,would_commit)==(TARGET,4,7,69,2,0,DIGEST,True):
            assert not self.withdrawals
            self.withdrawals.append(dict(ordinal=ordinal,tick=tick,uid=uid,pc=pc,address=address,old=old,new=new,digest=state_sha256));return True
        return super()._veto_gate(ordinal,tick,uid,pc,address,old,new,state_sha256,would_commit)


def prepare():
    j=json.loads((P/'protocol131.json').read_text())
    assert (j['cut'],j['end'],j['target'])==(CUT,END,TARGET)
    for path,h in j['source_sha256'].items():assert H(r.ROOT/path)==h,path
    for l in (OLD/'SHA256SUMS').read_text().splitlines():
        h,n=l.split(maxsplit=1);assert H(OLD/n)==h,n
    _,_,fresh=r.prepare()
    old=r.read_checkpoint(OLD/'birth20555.json')
    q=f.g.restore(old,lambda:fresh(InheritedSealContinuityPool));assert q._next_tick==CUT+1
    assert q.nodes[4].mem[68:70]==[0,2] and q.nodes[4].child==-1 and len(q.nodes)==3
    def make():return fresh(GateCounterfactual)
    q.__class__=GateCounterfactual;q.withdraw={"enabled":False};q.withdrawals=[]
    a=r.capture_checkpoint(q,run_id='131-fact');q.withdraw={"enabled":True};b=r.capture_checkpoint(q,run_id='131-veto')
    for cp in (a,b):
        u,v=old['payload'],cp['payload'];assert all(u[k]==v[k] for k in u if k not in ('pool_class','pool_mro','profile_record','pool_state','run_id'))
        x,y=dict(u['pool_state']['items']),dict(v['pool_state']['items']);assert set(y)-set(x)=={'withdraw','withdrawals'} and all(y[k]==val for k,val in x.items())
        z=f.g.restore(cp,make);m,_=r.capture_node_tables(z,run_id=cp['payload']['run_id'],tick=CUT);ids,mat=r.memory_rows_to_matrix(m);assert [list(k) for k in mat]==[n[3] for n in r.ns(z)] and r.capture_checkpoint(z,run_id=cp['payload']['run_id'])==cp
    return old,(a,b),make


def run():
    old,cps,make=prepare();OUT.mkdir(exist_ok=False)
    for name,cp in zip(('fact','veto'),cps):
        p=f.g.restore(cp,make);d=OUT/name;d.mkdir();r.write_checkpoint(d/'start.json',cp);off={k:len(v) for k,v in r.logs(p).items()}
        with (d/'attempts.jsonl').open('x') as a,gzip.open(d/'states.jsonl.gz','wt') as z:
            for t in range(CUT+1,END+1):
                a.write(enc(['attempt',t])+'\n');a.flush();p.step(t);a.write(enc(['done',t])+'\n');a.flush();z.write(enc([t,r.ns(p)])+'\n')
                if t in (TARGET-1,TARGET):r.write_checkpoint(d/f'cut{t}.json',r.capture_checkpoint(p,run_id=f'131-{name}-{t}'))
        end=r.capture_checkpoint(p,run_id=f'131-{name}-end');r.write_checkpoint(d/'end.json',end);assert r.capture_checkpoint(f.g.restore(end,make),run_id=end['payload']['run_id'])==end
        ev={k:v[off[k]:] for k,v in r.logs(p).items()}
        with gzip.open(d/'events.json.gz','wt') as z:z.write(enc(ev))
        (d/'SHA256SUMS').write_text(''.join(H(x)+'  '+x.name+'\n' for x in sorted(d.iterdir()) if x.is_file()));print(name,enc(dict(withdrawals=p.withdrawals,events=[x[:5] for x in ev['events'] if x[0] in ('ALLOC','BIRTH','RECLAIM')],terminal=[[n[0],n[5],sum(v is not None for v in n[3])] for n in r.ns(p)])),flush=True)

if __name__=='__main__':
    import run131
    if '--preflight' in sys.argv:run131.prepare();print('PASS exact restore/matrix')
    else:run131.run()
