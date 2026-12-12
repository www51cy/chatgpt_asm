"""One fixed witnessed-role candidate from the original opening."""

import csv
import gzip
import json
from collections import Counter
from pathlib import Path
import sys

from asm_core._bootstrap.node import Node
from checkpoint import capture_checkpoint
from engineering.candidates.u1_witnessed_production_roles import (
    WitnessedProductionRolesPool, production_contract, production_destination,
)

TASK = Path(__file__).resolve().parent
ROOT = TASK.parents[2]
BASE = TASK.parent / "pending_slot_step"
READ = TASK.parent / "read_delivery_scope"
COMPLETION = TASK.parent / "native_completion_dispatch"
OUT = TASK / "run171"
sys.path.insert(0, str(READ))

from run169 import assert_restore, checkpoint_delta, dump, enc, gz, H, load, ns
from run168 import prepare as prepare_reference
from verify_run163 import frames, validate_files


def fixture(control, old_events, case):
    pair, cut, first, limit = (case[k] for k in ("pair", "cut", "first_write", "end"))
    read_raw = READ / "run169"
    read_trace = load(read_raw / "events.json.gz")["trace"]
    read_states = frames(read_raw, cut + 1, limit)
    completion = json.loads((COMPLETION / "evidence170.json").read_text())
    with (READ / "evidence169.csv").open(newline="") as stream:
        rows = list(csv.DictReader(stream))
    receipt = rows[0]
    with (COMPLETION / "evidence170.csv").open(newline="") as stream:
        finished_rows = list(csv.DictReader(stream))
    counts = Counter(int(row["value"]) for row in finished_rows)
    assert dict(counts) == {int(key): v for key, v in completion["trit_counts"].items()}
    assert len(rows) == completion["control"]["advances"]

    parent, child = (Node(*next(r for r in read_states[first - 1] if r[0] == uid)) for uid in pair)
    write, = [r for r in read_trace if r["tick"] == first and r["uid"] == pair[0] and r["op"] == 2]
    reader, = [r for r in read_trace if r["tick"] == int(receipt["source_tick"]) and r["uid"] == pair[0]
               and r["op"] == int(receipt["source_op"])]
    source = dict(tick=reader["tick"], op=reader["op"], pc=reader["pc"], ptr=reader["ptr"],
                  value=int(receipt["actual_value"]))
    parent.pc = write["pc"]
    trace = [r for r in old_events["trace"] if r["tick"] == cut] + [
        r for r in read_trace if r["tick"] < first
    ]
    events = [tuple(row) for row in old_events["events"] if row[1] == cut]
    contract = production_contract(parent, child, source, trace, events, first)
    assert contract and ns_from_pair(control[cut], child.uid)[3] == [None] * 92
    demand = Counter(value for _, value in contract["cells"])
    cursor = int(receipt["address"])
    for row in finished_rows:
        value = int(row["value"])
        address = production_destination(child.mem, cursor, case["stride"], value, contract["cells"])
        child.mem[address] = value
        cursor = (address + case["stride"]) % len(child.mem)
    remaining = [i for i, value in enumerate(child.mem) if value is None]
    assert set(remaining) <= {address for address, _ in contract["cells"]}
    assert len(remaining) == sum((demand - counts).values())
    return dict(contract=contract, demand=dict(demand), old_supply=dict(counts),
                projected_remaining=remaining)


def ns_from_pair(rows, uid):
    return next(row for row in rows if row[0] == uid)


def prepare():
    spec = json.loads((TASK / "protocol171.json").read_text())
    for name, digest in spec["inputs"].items():
        assert H((ROOT / name).read_bytes()) == digest, name
    raw = BASE / "run168"
    assert validate_files(raw) == 7
    control = frames(raw, 0, spec["end"])
    old_events = load(raw / "events.json.gz")
    _, base_start, base_factory, _, _ = prepare_reference()
    assert load(raw / "start.json.gz") == base_start
    projection = fixture(control, old_events, spec["archived_fixture"])

    def fresh():
        pool = base_factory()
        pool.__class__ = WitnessedProductionRolesPool
        pool.production_contracts = {}
        pool.production_role_events = []
        return pool

    pool = assert_restore(base_start, base_factory)
    assert pool._next_tick == 0 and pool.capacity == 3 and pool.ttl == 40000
    assert len(pool.input_tape) == pool.budget == spec["max_steps"]
    pool.__class__ = WitnessedProductionRolesPool
    pool.production_contracts = {}
    pool.production_role_events = []
    start = capture_checkpoint(pool, run_id="171-opening")
    checkpoint_delta(base_start, start, ("run_id", "pool_class", "pool_mro", "profile_record"), (),
                     ("production_contracts", "production_role_events"))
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
    journal = OUT / "attempts.jsonl"
    with (
        journal.open("x", encoding="utf-8", buffering=1) as trace,
        gzip.open(OUT / "states.jsonl.gz", "wt", encoding="utf-8") as states,
    ):
        for tick in range(spec["end"] + 1):
            if not any(node.live for node in pool.nodes.values()):
                break
            slots_before = len(pool.trace) + len(pool.flow_events)
            trace.write(enc(["attempt", tick]) + "\n")
            pool.step(tick)
            trace.write(enc(["done", tick]) + "\n")
            row = ns(pool)
            states.write(enc([tick, row]) + "\n")
            if not pool.production_role_events:
                assert row == control[tick], tick
            done += 1
            peak = max(peak, len(pool.trace) + len(pool.flow_events) - slots_before)
            assert peak <= pool.capacity and len(row) <= pool.capacity

    terminal = capture_checkpoint(pool, run_id="171-terminal")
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
