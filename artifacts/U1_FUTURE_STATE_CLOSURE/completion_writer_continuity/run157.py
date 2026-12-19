"""One authorized completion-path continuation against the sealed §156 control."""

import copy
import gzip
import json
from pathlib import Path
import sys

P = Path(__file__).resolve().parent
sys.path.insert(0, str(P.parent / "recursive_delivery_work"))
import run155 as preceding
sys.path.insert(0, str(P.parent / "delivery_cursor_scope"))
import run156 as previous

from asm_core._bootstrap.node import Node
from checkpoint import capture_checkpoint, restore_checkpoint, verify_checkpoint
from incremental_checkpoint import _diff, apply_delta, canonical_json
from engineering.candidates.u1_completion_writer_continuity import (
    CompletionWriterContinuityPool, valid_writer_routes,
)

CUT, END = 22565, 26244
SOURCE = previous.OUT / "candidate"
OUT = P / "run157_recovery"


def load(path):
    with gzip.open(path, "rt", encoding="utf-8") as f:
        return json.load(f)


exact_snapshot = previous.exact_snapshot


def prepare():
    spec = json.loads((P / "protocol157.json").read_text())
    assert (spec["cut"], spec["end"], spec["max_steps"]) == (CUT, END, END - CUT)
    for name, expected in spec["source_sha256"].items():
        assert preceding.h(preceding.P.parents[2] / name) == expected, name
    original = load(SOURCE / "start.json.gz")
    inherited, _, _, _ = previous.prepare()
    restore_checkpoint(inherited, original)
    assert capture_checkpoint(inherited, run_id=original["payload"]["run_id"]) == original

    events = load(SOURCE / "events.json.gz")
    with gzip.open(SOURCE / "states.jsonl.gz", "rt") as f:
        trace_states = dict(map(json.loads, f))
    machine = copy.deepcopy(inherited)
    machine.__class__ = CompletionWriterContinuityPool
    machine.witnessed_child_writers = {}
    machine.witnessed_child_seals = {}
    machine.completion_continuity_events = []
    start = exact_snapshot(machine, "157-start")
    old, new = verify_checkpoint(original), verify_checkpoint(start)
    old_fields, new_fields = (dict(cp["pool_state"]["items"]) for cp in (old, new))
    assert set(new_fields) - set(old_fields) == {"witnessed_child_writers", "witnessed_child_seals", "completion_continuity_events"}
    assert all(new_fields[k] == v for k, v in old_fields.items())
    assert all(new[k] == v for k, v in old.items()
               if k not in ("pool_state", "run_id", "pool_class", "pool_mro", "profile_record"))
    rebuilt = copy.deepcopy(old)
    rows = []
    for op, path, before_value, after_value in _diff(old, new):
        row = dict(op=op, path=path, before_json="" if op == "add" else canonical_json(before_value),
                   after_json="" if op == "remove" else canonical_json(after_value))
        rebuilt = apply_delta(rebuilt, row)
        rows.append(row)
    assert rebuilt == new
    first = next(iter(machine.nodes.values()))
    assert machine._pending.__func__ is inherited._pending.__func__
    assert machine._pending(first) is None
    assert machine._next_tick == CUT + 1

    fixture = copy.deepcopy(machine)
    fixtures = []
    for tick, expected in ((25827, False), (25941, True)):
        gate, = [x for x in events["generic_writes"] if x["uid"] == 9 and x["tick"] == tick]
        fixture.nodes.update({n[0]: Node(*copy.deepcopy(n)) for n in trace_states[tick-1] if n[0] in (9,10)})
        parent = fixture.nodes[9]
        assert "".join(map(str,parent.mem[48:])) == gate["program_before"]
        routes = set()
        for e in events["delivery_events"]:
            if e["kind"] != "advance" or e["tick"] >= tick or e["pair"] != [9,10]:
                continue
            write, = [x for x in events["trace"] if x["tick"] == e["tick"] and x["uid"] == 9
                      and x["child"] == 10 and x["op"] == 2 and x["arg"] == 0 and x["ptr"] == e["address"]]
            routes.add((e["source"]["pc"],write["pc"]))
        seals = {x["pc"] for x in events["trace"] if x["uid"] == 9 and x["child"] == 10
                 and x["op"] == 4 and x["tick"] < tick}
        fixture.witnessed_child_writers[(9,10)] = routes
        fixture.witnessed_child_seals[(9,10)] = seals
        args = (None, tick, 9, None, gate["address"], gate["old"], gate["new"], gate["state_sha256"], True)
        assert fixture._veto_gate(*args) is expected
        after = [int(x) for x in ("0"*48+gate["program_after"])]
        before = valid_writer_routes(parent.mem,routes)
        assert bool(valid_writer_routes(after,routes)) != expected
        fixtures.append(dict(tick=tick, address=gate["address"], refused=expected, active_routes=before,
                             remaining_if_committed=valid_writer_routes(after,routes), seals=sorted(seals)))
    assert len(fixture.completion_continuity_events) == 1
    return machine, start, rows, dict(cases=fixtures,start_sha256=start["sha256"])


def dump(file, obj):
    file.write_text(preceding.enc(obj)+"\n",encoding="utf-8")


def run():
    assert not OUT.exists()
    machine, start, delta, preflight = prepare()
    arm = OUT / "candidate"
    arm.mkdir(parents=True, exist_ok=False)
    dump(OUT/"start-delta.json", delta)
    dump(OUT/"preflight.json", preflight)
    start_bytes = preceding.canonical(start)
    preceding.gz_write(arm/"start.json.gz", start_bytes)
    offsets = {key: len(value) for key, value in preceding.list_ledgers(machine).items()}
    spool = arm/"attempts.jsonl.partial"
    with spool.open("x", encoding="utf-8", buffering=1) as attempts, \
            gzip.open(arm/"states.jsonl.gz", "wt", encoding="utf-8") as snapshots:
        for tick in range(CUT + 1, END + 1):
            attempts.write(preceding.enc(["attempt",tick])+"\n")
            machine.step(tick)
            attempts.write(preceding.enc(["done",tick])+"\n")
            snapshots.write(preceding.enc([tick,preceding.ns(machine)])+"\n")
    preceding.gz_write(arm/"attempts.jsonl.gz", spool.read_bytes())
    spool.unlink()
    events = {key: value[offsets[key]:] for key,value in preceding.list_ledgers(machine).items()}
    preceding.gz_write(arm/"events.json.gz", preceding.canonical(events))
    end = exact_snapshot(machine, "157-end")
    end_bytes = preceding.canonical(end)
    preceding.gz_write(arm/"end.json.gz", end_bytes)
    checksums = {
        "attempts.jsonl":preceding.sha256_bytes(gzip.decompress((arm/"attempts.jsonl.gz").read_bytes())),
        "start.json":preceding.sha256_bytes(start_bytes),
        "end.json":preceding.sha256_bytes(end_bytes),
        "events.json.gz":preceding.h(arm/"events.json.gz"),
        "states.jsonl.gz":preceding.h(arm/"states.jsonl.gz"),
        "preflight.json":preceding.h(OUT/"preflight.json"),
        "start-delta.json":preceding.h(OUT/"start-delta.json"),
    }
    (OUT/"SHA256SUMS").write_text("".join(f"{h}  {name}\n" for name,h in sorted(checksums.items())))
    print(preceding.enc([e[:5] for e in events["events"] if e[0] in ("ALLOC", "BIRTH")]))


if __name__ == "__main__":
    assert __debug__
    if sys.argv[1:] == ["--preflight"]:
        print(preceding.enc(prepare()[-1]))
    else:
        assert not sys.argv[1:]
        run()
