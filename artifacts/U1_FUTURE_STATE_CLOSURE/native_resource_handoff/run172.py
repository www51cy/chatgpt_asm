"""Verify one fixed native resource-handoff candidate from the original opening."""

import csv
import gzip
import json
from pathlib import Path
import sys

from asm_core._bootstrap.constants import K
from asm_core._bootstrap.isa import decode_instruction
from checkpoint import capture_checkpoint
from engineering.candidates.u1_native_resource_handoff import NativeResourceHandoffPool

TASK = Path(__file__).resolve().parent
ROOT = TASK.parents[2]
PREVIOUS = TASK.parent / "witnessed_production_roles"
OUT = TASK / "run172"
sys.path.insert(0, str(PREVIOUS))

from run171 import assert_restore, checkpoint_delta, dump, enc, gz, H, load, ns
from run171 import prepare as prepare_reference
from verify_run163 import frames, validate_files


def resource_opportunities(control, events):
    with (PREVIOUS / "lineage171.csv").open(newline="") as stream:
        rows = list(csv.DictReader(stream))
    last = rows[-1]
    parent, child, born = (int(last[key]) for key in ("parent", "child", "birth_tick"))
    refusals = [r for r in events["refusal_events"] if r["uid"] == child and r["tick"] > born]
    assert refusals and all(r["occupancy"] == 3 for r in refusals)
    halt_possible, allocation_possible, overlaps = [], [], []
    for tick in range(born, max(control) + 1):
        residents = {row[0]: row for row in control[tick]}
        p, c = residents[parent], residents[child]
        assert c[1] == parent and p[9] == child and len(residents) == 3
        halt = any(decode_instruction(p[3], pc)[0] == 5 for pc in range(K))
        alloc = any(decode_instruction(c[3], pc)[0] == 0 for pc in range(K))
        if halt:
            halt_possible.append(tick)
        if alloc:
            allocation_possible.append(tick)
        if halt and alloc:
            overlaps.append(tick)
    assert not overlaps and min(halt_possible) > max(allocation_possible)
    writes = [r for r in events["trace"] if (r["uid"], r["child"], r["op"], r["arg"]) ==
              (parent, child, 2, 0) and r["tick"] > born]
    assert all(r["tick"] < min(halt_possible) for r in writes)
    return dict(pair=[parent, child], birth=born, first_refusal=refusals[0],
                refusals=len(refusals), last_allocator=max(allocation_possible),
                first_halt=min(halt_possible), overlap=len(overlaps),
                post_birth_contributions=len(writes), last_post_birth_write=writes[-1])


def prepare():
    spec = json.loads((TASK / "protocol172.json").read_text())
    for name, digest in spec["inputs"].items():
        assert H((ROOT / name).read_bytes()) == digest, name
    raw = PREVIOUS / "run171"
    assert validate_files(raw) == 7
    control = frames(raw, 0, spec["end"])
    old_events = load(raw / "events.json.gz")
    _, _, _, _, base_start, _, base_factory = prepare_reference()
    assert load(raw / "start.json.gz") == base_start
    projection = resource_opportunities(control, old_events)

    def fresh():
        pool = base_factory()
        pool.__class__ = NativeResourceHandoffPool
        pool.native_handoff_claims = {}
        pool.native_handoff_events = []
        return pool

    pool = assert_restore(base_start, base_factory)
    assert pool._next_tick == 0 and pool.capacity == 3 and pool.ttl == 40000
    assert pool.budget == len(pool.input_tape) == spec["max_steps"]
    pool.__class__ = NativeResourceHandoffPool
    pool.native_handoff_claims = {}
    pool.native_handoff_events = []
    start = capture_checkpoint(pool, run_id="172-opening")
    checkpoint_delta(base_start, start, ("run_id", "pool_class", "pool_mro", "profile_record"), (),
                     ("native_handoff_claims", "native_handoff_events"))
    pool = assert_restore(start, fresh)
    projection.update(reference=base_start["sha256"], start=start["sha256"])
    return spec, control, old_events, projection, start, pool, fresh


def run():
    assert not OUT.exists()
    spec, control, _, projection, start, pool, fresh = prepare()
    OUT.mkdir()
    dump(OUT / "preflight.json", projection)
    gz(OUT / "start.json.gz", enc(start).encode())
    offsets = {key: len(rows) for key, rows in vars(pool).items() if isinstance(rows, list)}
    done = 0
    peak = 0
    modified = False
    journal = OUT / "attempts.jsonl"
    with (
        journal.open("x", encoding="utf-8", buffering=1) as trace,
        gzip.open(OUT / "states.jsonl.gz", "wt", encoding="utf-8") as states,
    ):
        for tick in range(spec["end"] + 1):
            if not any(node.live for node in pool.nodes.values()):
                break
            slots_before = len(pool.trace) + len(pool.flow_events)
            handoff_before = len(pool.native_handoff_events)
            trace.write(enc(["attempt", tick]) + "\n")
            pool.step(tick)
            trace.write(enc(["done", tick]) + "\n")
            row = ns(pool)
            states.write(enc([tick, row]) + "\n")
            modified |= any(r["kind"] in ("retain", "redirect")
                            for r in pool.native_handoff_events[handoff_before:])
            if not modified:
                assert row == control[tick], tick
            done += 1
            peak = max(peak, len(pool.trace) + len(pool.flow_events) - slots_before)
            assert peak <= pool.capacity and len(row) <= pool.capacity

    terminal = capture_checkpoint(pool, run_id="172-terminal")
    gz(OUT / "end.json.gz", enc(terminal).encode())
    assert_restore(terminal, fresh)
    events = {key: rows[offsets[key]:] for key, rows in vars(pool).items() if isinstance(rows, list)}
    gz(OUT / "events.json.gz", enc(events).encode())
    gz(OUT / "attempts.jsonl.gz", journal.read_bytes())
    journal.unlink()
    status = dict(done=done, last=pool._next_tick - 1, peak_slots=peak,
                  lifecycle=[x[:5] for x in events["events"] if x[0] in ("ALLOC", "BIRTH", "RECLAIM")])
    dump(OUT / "status.json", status)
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
        print(enc(prepare()[3]))
    else:
        assert not sys.argv[1:]
        run()
