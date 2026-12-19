"""One fixed original-opening trial of charged pending-slot reuse."""

import gzip
import json
from pathlib import Path
import sys

from checkpoint import capture_checkpoint
from engineering.candidates.u1_pending_slot_reuse import PendingSlotReusePool

TASK = Path(__file__).resolve().parent
ROOT = TASK.parents[2]
PREVIOUS = TASK.parent / "full_tape_turnover"
OUT = TASK / "run166"
sys.path.insert(0, str(PREVIOUS))

from run165 import assert_restore, enc, gz, H, load, ns
from run165 import prepare as prepare_reference
from run163 import checkpoint_delta
from verify_run163 import frames


def prepare():
    spec = json.loads((TASK / "protocol166.json").read_text())
    for name, digest in spec["inputs"].items():
        assert H((ROOT / name).read_bytes()) == digest, name
    original, _, _, _ = prepare_reference()
    run = PREVIOUS / "run165"
    expected_states = dict(original["states"])
    reference = json.loads((run / "status.json").read_text())
    expected_states.update(frames(run, max(expected_states) + 1, reference["last"]))
    assert len(expected_states) == spec["max_steps"] and max(expected_states) == spec["end"]
    suffix = load(run / "events.json.gz")
    evidence = json.loads((PREVIOUS / "evidence165.json").read_text())
    first = next(x for x in evidence["transactions"] if x["pair"][0] == evidence["old_grant"]["uid"])
    trigger = first["first_advance"]
    holder = evidence["old_grant"]["uid"]
    eligibility = [x for x in original["events"]["delivery_events"]
                   if x["kind"] == "advance" and x["pair"][1] == holder]
    assert len(eligibility) == 92
    assert trigger in suffix["delivery_events"]
    with (PREVIOUS / "evidence165.csv").open() as stream:
        assert [str(trigger["tick"]), "ADVANCE", str(holder), str(first["pair"][1]), str(trigger["stride"])] in [
            line.strip().split(",") for line in stream
        ]
    at_trigger = expected_states[trigger["tick"]]
    pending, = [node for node in at_trigger if node[0] == first["pair"][1]]
    assert pending[1] == holder and not pending[5]
    assert sum(node[5] for node in at_trigger) + 1 <= 3

    pool = assert_restore(original["start"], original["fresh"])
    pool.__class__ = PendingSlotReusePool
    pool.recursive_slot_eligible = set()
    pool.pending_slot_owners = {}
    pool.pending_slot_events = []
    start = capture_checkpoint(pool, run_id="166-opening")
    checkpoint_delta(original["start"], start, ("run_id", "pool_class", "pool_mro", "profile_record"),
                     (), ("recursive_slot_eligible", "pending_slot_owners", "pending_slot_events"))
    fresh = lambda: original["fresh"](PendingSlotReusePool)
    assert_restore(start, fresh)
    assert not pool.work_credit
    projection = dict(expected_first_charge=trigger["tick"], pair=trigger["pair"],
                      first_address=trigger["address"], prior_true_source_slots=len(eligibility),
                      pending_nodes=sum(not node[5] for node in at_trigger), start=start["sha256"])
    return pool, start, fresh, expected_states, projection


def run():
    assert not OUT.exists()
    pool, start, fresh, expected, projection = prepare()
    OUT.mkdir()
    (OUT / "preflight.json").write_text(enc(projection) + "\n")
    gz(OUT / "start.json.gz", enc(start).encode())
    offsets = {key: len(rows) for key, rows in vars(pool).items() if isinstance(rows, list)}
    completed = 0
    peak = 0
    spool = OUT / "attempts.jsonl"
    with spool.open("x", encoding="utf-8", buffering=1) as journal, \
            gzip.open(OUT / "states.jsonl.gz", "wt", encoding="utf-8") as states:
        for tick in range(max(expected) + 1):
            if not any(node.live for node in pool.nodes.values()):
                break
            before = len(pool.trace) + len(pool.flow_events)
            journal.write(enc(["attempt", tick]) + "\n")
            pool.step(tick)
            completed += 1
            journal.write(enc(["done", tick]) + "\n")
            row = ns(pool)
            states.write(enc([tick, row]) + "\n")
            peak = max(peak, len(pool.trace) + len(pool.flow_events) - before)
            assert peak <= pool.capacity and len(row) <= pool.capacity
            if not pool.pending_slot_events:
                assert row == expected[tick], tick
    events = {key: rows[offsets[key]:] for key, rows in vars(pool).items() if isinstance(rows, list)}
    gz(OUT / "events.json.gz", enc(events).encode())
    terminal = capture_checkpoint(pool, run_id="166-end")
    gz(OUT / "end.json.gz", enc(terminal).encode())
    assert_restore(terminal, fresh)
    gz(OUT / "attempts.jsonl.gz", spool.read_bytes())
    spool.unlink()
    status = dict(done=completed, last=pool._next_tick - 1, peak=peak,
                  lifecycle=[x[:5] for x in events["events"] if x[0] in ("ALLOC", "BIRTH", "RECLAIM")],
                  charges=events["pending_slot_events"])
    (OUT / "status.json").write_text(enc(status) + "\n")
    names = ("preflight.json", "start.json", "end.json", "attempts.jsonl",
             "states.jsonl.gz", "events.json.gz", "status.json")
    lines = []
    for name in names:
        path = OUT / name
        data = path.read_bytes() if path.exists() else gzip.decompress(path.with_name(name + ".gz").read_bytes())
        lines.append(f"{H(data)}  {name}\n")
    (OUT / "SHA256SUMS").write_text("".join(lines))
    print(enc(status), flush=True)


if __name__ == "__main__":
    assert __debug__
    if sys.argv[1:] == ["--preflight"]:
        print(enc(prepare()[-1]))
    else:
        assert not sys.argv[1:]
        run()
