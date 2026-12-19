"""Fixed paired retention test of §129. Two arms, no timed interventions."""
import sys,json
from pathlib import Path
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P.parent/'history_selected_protection'))
import run129 as g
from engineering.candidates.u1_inherited_seal_continuity import InheritedSealContinuityPool
r=g.r;CUT=g.CUT;END=g.END;OUT=P/'run130';H=r.H

def prepare():
    J=json.loads((P/'protocol130.json').read_text());assert (J['cut'],J['end'],J['max_steps'])==(CUT,END,49140)
    for path,h in J['source_sha256'].items():assert H(r.ROOT/path)==h,path
    matched,opening,oldmake=g.prepare()
    for name,cp in [('matched',matched),('opening',opening)]:
        d=g.OUT/name;assert cp==r.read_checkpoint(d/'start.json')
        for l in (d/'SHA256SUMS').read_text().splitlines():
            h,n=l.split(maxsplit=1);assert H(d/n)==h,n
    _,_,fresh=r.prepare()
    def make():return fresh(InheritedSealContinuityPool)
    result=[]
    for cp,cut in [(matched,CUT),(opening,-1)]:
        p=g.restore(cp,oldmake);p.__class__=InheritedSealContinuityPool;p.inherited_seals={};p.inherited_seal_events=[]
        new=r.capture_checkpoint(p,run_id=cp['payload']['run_id']);a,b=cp['payload'],new['payload'];aa,bb=dict(a['pool_state']['items']),dict(b['pool_state']['items'])
        assert all(a[k]==b[k] for k in a if k not in ('pool_class','pool_mro','profile_record','pool_state'))
        assert set(bb)-set(aa)=={'inherited_seals','inherited_seal_events'} and all(bb[k]==v for k,v in aa.items())
        q=g.restore(new,make);m,_=r.capture_node_tables(q,run_id=new['payload']['run_id'],tick=max(0,cut));ids,mat=r.memory_rows_to_matrix(m);assert r.capture_checkpoint(q,run_id=new['payload']['run_id'])==new and [list(x) for x in mat]==[n[3] for n in r.ns(q)];result.append(new)
    return result,make

def main():
    cps,make=prepare()
    if '--preflight' in sys.argv:print('PASS zero-step preflight');return
    OUT.mkdir(exist_ok=False);g.OUT=OUT
    results=[g.arm(name,cut,cp,make) for name,cut,cp in zip(('matched','opening'),(CUT,-1),cps)]
    assert sum(x['done'] for x in results)<=49140
    (OUT/'summary.json').write_text(r.enc(results)+'\n')
if __name__=='__main__':main()
