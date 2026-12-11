"""One fixed birth-boundary composition candidate; archived §138 control reused."""
import copy, gzip, json, sys
from pathlib import Path
P = Path(__file__).resolve().parent
sys.path.insert(0, str(P.parent / 'allocation_arc_continuity'))
import run138 as old
from engineering.candidates.u1_allocation_arc_continuity import AllocationArcContinuityPool
from engineering.candidates.u1_birth_boundary_composition import BirthBoundaryPool
from incremental_checkpoint import _diff, apply_delta, canonical_json
r = old.r
CUT, END = 22565, 26245
SOURCE = P.parent / 'allocation_arc_continuity/run138/arc'
OUT = P / 'run145'


def prepare():
    _, _, fresh = r.prepare()
    restore = old.previous.prior.f.restore
    cp = r.read_checkpoint(SOURCE / 'start.json')
    control = restore(cp, lambda: fresh(AllocationArcContinuityPool))
    assert control._next_tick == CUT + 1
    old.audit_matrix(control, cp, CUT)
    candidate = copy.deepcopy(control)
    candidate.__class__ = BirthBoundaryPool
    candidate.pending_history = {}
    candidate.delivered_history = {}
    candidate.boundary_events = []
    alt = r.capture_checkpoint(candidate, run_id=cp['payload']['run_id'])
    a, b = map(lambda q: dict(q['payload']['pool_state']['items']), (cp, alt))
    assert set(b)-set(a) == {'pending_history','delivered_history','boundary_events'} and all(b[k] == v for k,v in a.items())
    rebuilt = copy.deepcopy(cp['payload']); delta = []
    for op, path, before, after in _diff(cp['payload'], alt['payload']):
        row = dict(op=op, path=path, before_json='' if op=='add' else canonical_json(before),
                   after_json='' if op=='remove' else canonical_json(after))
        rebuilt = apply_delta(rebuilt, row); delta.append(row)
    assert rebuilt == alt['payload']
    candidate = restore(alt, lambda: fresh(BirthBoundaryPool))
    assert old.audit_matrix(candidate, alt, CUT) == old.audit_matrix(control, cp, CUT)
    return candidate, alt, delta, lambda: fresh(BirthBoundaryPool), restore


def main():
    candidate, alt, delta, make, restore = prepare()
    if sys.argv[1:] == ['--preflight']:
        print('exact matched checkpoint and matrix PASS'); return
    assert not sys.argv[1:]
    OUT.mkdir(exist_ok=False)
    old.dump(OUT/'start-delta.json', delta); r.write_checkpoint(OUT/'start.json',alt)
    offsets = {k:len(v) for k,v in r.logs(candidate).items()}
    with (OUT/'attempts.jsonl').open('x',buffering=1) as ledger, gzip.open(OUT/'states.jsonl.gz','wt') as states:
        for tick in range(CUT+1,END+1):
            print(r.enc(['attempt',tick]),file=ledger)
            candidate.step(tick)
            print(r.enc(['done',tick]),file=ledger)
            print(r.enc([tick,r.ns(candidate)]),file=states)
    events={k:v[offsets[k]:] for k,v in r.logs(candidate).items()}
    with gzip.open(OUT/'events.json.gz','wt') as stream: stream.write(r.enc(events))
    end=r.capture_checkpoint(candidate,run_id='145-birth-boundary-end')
    r.write_checkpoint(OUT/'end.json',end); old.audit_matrix(restore(end,make),end,END)
    (OUT/'SHA256SUMS').write_text(''.join(f'{r.H(p)}  {p.name}\n' for p in sorted(OUT.iterdir()) if p.is_file()))
    print(r.enc([e[:5] for e in events['events'] if e[0] in ('ALLOC','BIRTH')]))
    print('boundary events',len(events['boundary_events']))

if __name__=='__main__': main()
