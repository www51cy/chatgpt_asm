"""Fixed topological exchange; conditional matched suffix ablation at first actual release."""
import copy, gzip, json, sys
from pathlib import Path
P = Path(__file__).resolve().parent
sys.path.insert(0, str(P.parent / 'allocation_arc_continuity'))
import run138 as old
from engineering.candidates.u1_allocation_arc_continuity import AllocationArcContinuityPool
from engineering.candidates.u1_topological_resource_exchange import TopologicalExchangePool
from incremental_checkpoint import _diff, apply_delta, canonical_json
r = old.r
CUT, END = 22565, 26245
SOURCE = P.parent / 'allocation_arc_continuity/run138/arc'
OUT = P / 'run148'


def prepare():
    _, _, fresh = r.prepare()
    restore = old.previous.prior.f.restore
    cp = r.read_checkpoint(SOURCE / 'start.json')
    control = restore(cp, lambda: fresh(AllocationArcContinuityPool))
    assert control._next_tick == CUT + 1
    old.audit_matrix(control, cp, CUT)
    candidate = copy.deepcopy(control)
    candidate.__class__ = TopologicalExchangePool
    candidate.exchange_events = []
    candidate.contribution_events = []
    candidate.exchange_config = {'ablate':False}
    alt = r.capture_checkpoint(candidate, run_id=cp['payload']['run_id'])
    a, b = map(lambda q: dict(q['payload']['pool_state']['items']), (cp, alt))
    assert set(b)-set(a) == {'exchange_events','contribution_events','exchange_config'} and all(b[k] == v for k,v in a.items())
    rebuilt = copy.deepcopy(cp['payload']); delta = []
    for op, path, before, after in _diff(cp['payload'], alt['payload']):
        row = dict(op=op, path=path, before_json='' if op=='add' else canonical_json(before),
                   after_json='' if op=='remove' else canonical_json(after))
        rebuilt = apply_delta(rebuilt, row); delta.append(row)
    assert rebuilt == alt['payload']
    candidate = restore(alt, lambda: fresh(TopologicalExchangePool))
    assert old.audit_matrix(candidate, alt, CUT) == old.audit_matrix(control, cp, CUT)
    return candidate, alt, delta, lambda: fresh(TopologicalExchangePool), restore


def arm(pool, folder, start, end, factory, restore, split=False):
    folder.mkdir(exist_ok=False)
    cp=r.capture_checkpoint(pool,run_id=folder.name+'-start');r.write_checkpoint(folder/'start.json',cp)
    old.audit_matrix(restore(cp,factory),cp,start-1)
    offsets={k:len(v) for k,v in r.logs(pool).items()}; fork=None
    with (folder/'attempts.jsonl').open('x',buffering=1) as ledger,gzip.open(folder/'states.jsonl.gz','wt') as states:
        for tick in range(start,end+1):
            print(r.enc(['attempt',tick]),file=ledger);pool.step(tick);print(r.enc(['done',tick]),file=ledger);print(r.enc([tick,r.ns(pool)]),file=states)
            if split and fork is None and pool.exchange_events:
                fork=r.capture_checkpoint(pool,run_id='148-exchange-split');r.write_checkpoint(OUT/'split.json',fork);old.audit_matrix(restore(fork,factory),fork,tick)
    events={k:v[offsets[k]:] for k,v in r.logs(pool).items()}
    with gzip.open(folder/'events.json.gz','wt') as stream:stream.write(r.enc(events))
    cp=r.capture_checkpoint(pool,run_id=folder.name+'-end');r.write_checkpoint(folder/'end.json',cp);old.audit_matrix(restore(cp,factory),cp,end)
    print(folder.name,'steps',end-start+1,'exchange',events['exchange_events'],'contribution',events['contribution_events'],flush=True)
    return fork

def main():
    pool,alt,delta,factory,restore=prepare()
    if sys.argv[1:]==['--preflight']:
        print('exact matched checkpoint and matrix PASS');return
    assert not sys.argv[1:]
    OUT.mkdir(exist_ok=False);old.dump(OUT/'start-delta.json',delta)
    fork=arm(pool,OUT/'exchange',CUT+1,END,factory,restore,split=True)
    if fork is not None:
        other=restore(fork,factory);start=other._next_tick
        if start<=END:
            other.exchange_config['ablate']=True
            alt2=r.capture_checkpoint(other,run_id='148-ablation-split')
            aa,bb=map(lambda x:dict(x['payload']['pool_state']['items']),(fork,alt2))
            assert aa['exchange_config']!=bb['exchange_config'] and all(aa[k]==bb[k] for k in aa if k!='exchange_config')
            rebuilt=copy.deepcopy(fork['payload']);d=[]
            for op,path,before,after in _diff(fork['payload'],alt2['payload']):
                row=dict(op=op,path=path,before_json='' if op=='add' else canonical_json(before),after_json='' if op=='remove' else canonical_json(after));rebuilt=apply_delta(rebuilt,row);d.append(row)
            assert rebuilt==alt2['payload'];old.dump(OUT/'ablation-delta.json',d)
            arm(other,OUT/'ablation',start,END,factory,restore)
    (OUT/'SHA256SUMS').write_text(''.join(f'{r.H(p)}  {p.relative_to(OUT)}\n' for p in sorted(OUT.rglob('*')) if p.is_file()))
if __name__=='__main__':main()
