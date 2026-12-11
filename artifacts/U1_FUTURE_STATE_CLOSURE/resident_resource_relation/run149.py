"""One fixed resident-resource relation continuation; archived §138 reference."""
import copy, gzip, json, sys
from pathlib import Path
P = Path(__file__).resolve().parent
sys.path.insert(0, str(P.parent / 'allocation_arc_continuity'))
import run138 as old
from engineering.candidates.u1_allocation_arc_continuity import AllocationArcContinuityPool
from engineering.candidates.u1_resident_resource_relation import ResidentRelationPool
from incremental_checkpoint import _diff, apply_delta, canonical_json
r = old.r
CUT, END = 22565, 26245
SOURCE = P.parent / 'allocation_arc_continuity/run138/arc'
OUT = P / 'run149'


def prepare():
    _, _, fresh = r.prepare()
    restore = old.previous.prior.f.restore
    cp = r.read_checkpoint(SOURCE / 'start.json')
    control = restore(cp, lambda: fresh(AllocationArcContinuityPool))
    assert control._next_tick == CUT + 1
    old.audit_matrix(control, cp, CUT)
    candidate = copy.deepcopy(control)
    candidate.__class__ = ResidentRelationPool
    candidate.reuse_links = {}
    candidate.reuse_events = []
    alt = r.capture_checkpoint(candidate, run_id=cp['payload']['run_id'])
    a, b = map(lambda q: dict(q['payload']['pool_state']['items']), (cp, alt))
    assert set(b)-set(a) == {'reuse_links','reuse_events'} and all(b[k] == v for k,v in a.items())
    rebuilt = copy.deepcopy(cp['payload']); delta = []
    for op, path, before, after in _diff(cp['payload'], alt['payload']):
        row = dict(op=op, path=path, before_json='' if op=='add' else canonical_json(before),
                   after_json='' if op=='remove' else canonical_json(after))
        rebuilt = apply_delta(rebuilt, row); delta.append(row)
    assert rebuilt == alt['payload']
    candidate = restore(alt, lambda: fresh(ResidentRelationPool))
    assert old.audit_matrix(candidate, alt, CUT) == old.audit_matrix(control, cp, CUT)
    return candidate, alt, delta, lambda: fresh(ResidentRelationPool), restore


def main():
    pool,alt,delta,factory,restore=prepare()
    if sys.argv[1:]==['--preflight']:
        print('exact matched checkpoint and matrix PASS');return
    assert not sys.argv[1:]
    OUT.mkdir(exist_ok=False);old.dump(OUT/'start-delta.json',delta)
    cp=r.capture_checkpoint(pool,run_id='149-start');r.write_checkpoint(OUT/'start.json',cp)
    old.audit_matrix(restore(cp,factory),cp,CUT)
    offsets={k:len(v) for k,v in r.logs(pool).items()}
    with (OUT/'attempts.jsonl').open('x',buffering=1) as ledger,gzip.open(OUT/'states.jsonl.gz','wt') as states:
        for tick in range(CUT+1,END+1):
            print(r.enc(['attempt',tick]),file=ledger);pool.step(tick);print(r.enc(['done',tick]),file=ledger);print(r.enc([tick,r.ns(pool)]),file=states)
    events={k:v[offsets[k]:] for k,v in r.logs(pool).items()}
    with gzip.open(OUT/'events.json.gz','wt') as stream:stream.write(r.enc(events))
    cp=r.capture_checkpoint(pool,run_id='149-end');r.write_checkpoint(OUT/'end.json',cp);old.audit_matrix(restore(cp,factory),cp,END)
    (OUT/'SHA256SUMS').write_text(''.join(f'{r.H(p)}  {p.name}\n' for p in sorted(OUT.iterdir()) if p.is_file()))
    print('steps',END-CUT,'reuse events',len(events['reuse_events']),flush=True)
if __name__=='__main__':main()
