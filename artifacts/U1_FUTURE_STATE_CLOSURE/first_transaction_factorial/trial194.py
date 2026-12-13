"""Section 194. Two missing cells of the preregistered first-transaction comparison."""
import csv
import gzip
import json
from pathlib import Path
import sys

TASK = Path(__file__).resolve().parent
for sibling in ("old_delivery_causal", "natural_branch_causal"):
    sys.path.insert(0, str(TASK.parent / sibling))
import trial193 as base
from trial192 import DeliveryWithdrawalPool


class BothWithdrawn(DeliveryWithdrawalPool, base.BranchOverride):
    pass


def prepare(arm):
    original, _, control, _ = base.prepare()
    cls = {"10": DeliveryWithdrawalPool, "00": BothWithdrawn}[arm]
    original.__class__ = cls
    snap = base.capture_checkpoint(original, run_id="194-" + arm + "-start")
    pool = base.exact(snap, base._decode(snap["payload"]["pool_state"]), cls)
    assert pool._scope.__func__ is DeliveryWithdrawalPool._scope
    assert (base.BranchOverride in cls.mro()) == (arm == "00")
    return pool, snap, control


def run(arm):
    pool, snap, control = prepare(arm)
    out = TASK / arm
    out.mkdir()
    base.gz(out / "start.json.gz", base._canonical_bytes(snap))
    first = None
    peak = 0
    with gzip.open(out / "states.jsonl.gz", "wt") as states, gzip.open(out / "attempts.jsonl.gz", "wt") as log:
        for i, (a, b) in enumerate(((57344,65536), (65536,68488))):
            assert pool._next_tick == a
            with gzip.open(base.RAW / f"seg{i:02d}/states.jsonl.gz", "rt") as ref:
                for t in range(a,b):
                    old_tick, old = json.loads(next(ref))
                    assert old_tick == t
                    count = len(pool.trace) + len(pool.flow_events)
                    log.write(base.enc(["attempt", t]) + "\n")
                    pool.step(t)
                    log.write(base.enc(["done", t]) + "\n")
                    rows = base.row(pool)
                    states.write(base.enc([t, rows]) + "\n")
                    peak = max(peak, len(pool.trace) + len(pool.flow_events) - count)
                    assert max(peak,len(rows)) <= pool.capacity
                    if rows != old and first is None:
                        first = t
                        assert pool.withdrawal_hits
                assert not ref.read()
    end = base.capture_checkpoint(pool, run_id="194-" + arm + "-end")
    base.gz(out / "end.json.gz", base._canonical_bytes(end))
    base.exact(end, base._decode(end["payload"]["pool_state"]), type(pool))
    events = {k:v for k,v in vars(pool).items() if isinstance(v,list)}
    base.gz(out / "events.json.gz", base._canonical_bytes(events))
    base.write(out / "status.json", dict(steps=pool._next_tick-57344, first=first, peak=peak,
               mro=[c.__module__+"."+c.__qualname__ for c in type(pool).mro()]))
    (out / "SHA256SUMS").write_text("".join(f"{base.H(p.read_bytes())}  {p.name}\n" for p in sorted(out.iterdir())))


if __name__ == "__main__":
    assert __debug__
    for name in ("10","00"):
        run(name)
