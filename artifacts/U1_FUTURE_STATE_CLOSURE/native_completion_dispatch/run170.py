"""Replay one matched completion arm from the exact §169 READ checkpoint."""

import csv
import gzip
import json
from pathlib import Path
import sys

from asm_core._bootstrap.isa import decode_instruction
from asm_core._bootstrap.node import Node
from checkpoint import capture_checkpoint
from engineering.candidates.u1_native_completion_dispatch import NativeCompletionDispatchPool
from engineering.candidates.u1_read_delivery_scope import ReadDeliveryScopePool

TASK = Path(__file__).resolve().parent
ROOT = TASK.parents[2]
PREVIOUS = TASK.parent / "read_delivery_scope"
OUT = TASK / "run170"
sys.path.insert(0, str(PREVIOUS))

from run169 import assert_restore, checkpoint_delta, dump, enc, gz, H, load, ns
from run168 import prepare as prepare_reference
from verify_run163 import frames, validate_files


def obligations_projection(control, previous_events, pair):
    witness, = [row for row in previous_events["writer_handoff_events"]
                if row["pair"] == pair and row["kind"] == "witness"]
    first = None
    available = {}
    for tick, rows in control.items():
        nodes = {row[0]: Node(*row) for row in rows}
        parent, child = (nodes.get(uid) for uid in pair)
        if parent is None or child is None or child.live:
            continue
        missing = [cell for cell, value in enumerate(child.mem) if value is None]
        base = witness["base"]
        if not missing or any(not base <= cell < base + len(witness["word"]) for cell in missing):
            continue
        if decode_instruction(parent.mem, witness["writer_pc"])[0] != 2:
            continue
        demand = {cell: witness["word"][cell - base] for cell in missing}
        if first is None:
            first = dict(tick=tick, obligations=list(demand.items()), writer=witness)
        for pc in range(11):
            op, arg = decode_instruction(parent.mem, pc)
            if op in (1, 6):
                address = arg if op == 6 and arg < 8 else parent.ptr
                if 0 <= address < len(parent.mem) and parent.mem[address] in demand.values():
                    value = parent.mem[address]
                    available.setdefault(str(value), dict(tick=tick, pc=pc, op=op, address=address))
        if len(available) == len(set(demand.values())):
            break
    assert first and set(available) == {str(value) for _, value in first["obligations"]}
    return dict(first=first, available=available)


def prepare():
    spec = json.loads((TASK / "protocol170.json").read_text())
    for name, digest in spec["inputs"].items():
        assert H((ROOT / name).read_bytes()) == digest, name
    raw = PREVIOUS / "run169"
    assert validate_files(raw) == 12
    _, _, reference, _, _ = prepare_reference()

    def control_factory():
        pool = reference()
        pool.__class__ = ReadDeliveryScopePool
        pool.read_scope_pair = []
        return pool

    def fresh():
        pool = control_factory()
        pool.__class__ = NativeCompletionDispatchPool
        pool.completion_dispatch_events = []
        return pool

    initial = load(raw / "start.json.gz")
    pool = assert_restore(initial, control_factory)
    assert pool._next_tick == spec["cut"] + 1 and len(pool.input_tape) == spec["end"] + 1
    pair = spec["pair"]
    assert pool.read_scope_pair == pair
    assert ["ALLOC", spec["cut"], *pair] == list(pool.events[-1])
    assert len(pool.nodes) == pool.capacity == 3
    control = frames(raw, spec["cut"] + 1, spec["end"])
    old_events = load(raw / "events.json.gz")
    end = assert_restore(load(raw / "end.json.gz"), control_factory)
    assert ns(end) == control[spec["end"]]
    with (PREVIOUS / "evidence169.csv").open(newline="") as stream:
        rows = list(csv.DictReader(stream))
    expected = [e for e in old_events["delivery_events"] if e["kind"] == "advance" and e["pair"] == pair]
    assert len(rows) == len(expected)
    assert [[int(v) for v in row.values()] for row in rows] == [
        [e["tick"], e["source"]["tick"], e["source"]["op"], e["source"]["value"], e["address"]]
        for e in expected
    ]
    projection = obligations_projection(control, old_events, pair)
    projection.update(control_receipts=len(rows), control_trits=sorted({int(r["actual_value"]) for r in rows}),
                      inherited_stride=pool.delivery_stride[pair[0]], reference=initial["sha256"])

    pool.__class__ = NativeCompletionDispatchPool
    pool.completion_dispatch_events = []
    start = capture_checkpoint(pool, run_id="170-start")
    checkpoint_delta(initial, start, ("run_id", "pool_class", "pool_mro", "profile_record"),
                     (), ("completion_dispatch_events",))
    pool = assert_restore(start, fresh)
    projection["start"] = start["sha256"]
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
    with journal.open("x", encoding="utf-8", buffering=1) as trace, \
            gzip.open(OUT / "states.jsonl.gz", "wt", encoding="utf-8") as states:
        for tick in range(spec["cut"] + 1, spec["end"] + 1):
            if not any(node.live for node in pool.nodes.values()):
                break
            slots_before = len(pool.trace) + len(pool.flow_events)
            trace.write(enc(["attempt", tick]) + "\n")
            pool.step(tick)
            trace.write(enc(["done", tick]) + "\n")
            row = ns(pool)
            states.write(enc([tick, row]) + "\n")
            if not pool.completion_dispatch_events:
                assert row == control[tick], tick
            done += 1
            peak = max(peak, len(pool.trace) + len(pool.flow_events) - slots_before)
            assert peak <= pool.capacity and len(row) <= pool.capacity

    terminal = capture_checkpoint(pool, run_id="170-end")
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
