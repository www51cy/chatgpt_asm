"""One fixed completion-path continuation after §155's shared-pointer collision."""

import copy
import gzip
import json
from pathlib import Path
import sys

P = Path(__file__).resolve().parent
sys.path.insert(0, str(P.parent / "recursive_delivery_work"))
import run155 as preceding

from asm_core._bootstrap.isa import decode_instruction
from asm_core._bootstrap.node import Node
from checkpoint import capture_checkpoint, restore_checkpoint, verify_checkpoint
from incremental_checkpoint import _diff, apply_delta, canonical_json
from state_matrix import capture_node_tables, memory_rows_to_matrix
from engineering.candidates.u1_delivery_cursor_scope import DeliveryCursorScopePool

CUT, END = 22565, 26245
SOURCE = preceding.OUT / "candidate"
OUT = P / "run156"


def load(path):
    with gzip.open(path, "rt", encoding="utf-8") as f:
        return json.load(f)


def exact_snapshot(machine, run_id):
    result = capture_checkpoint(machine, run_id=run_id)
    clone = copy.copy(machine)
    restore_checkpoint(clone, json.loads(preceding.enc(result)))
    assert capture_checkpoint(clone, run_id=run_id) == result
    table, _ = capture_node_tables(machine, run_id=run_id, tick=machine._next_tick - 1)
    uids, mat = memory_rows_to_matrix(table)
    assert list(uids) == sorted(clone.nodes)
    assert [list(row) for row in mat] == [n[3] for n in preceding.ns(clone)]
    assert capture_checkpoint(machine, run_id=run_id) == result
    return result


def prepare():
    spec = json.loads((P / "protocol156.json").read_text())
    assert (spec["cut"], spec["end"], spec["max_steps"]) == (CUT, END, END - CUT)
    for name, expected in spec["source_sha256"].items():
        assert preceding.h(preceding.P.parents[2] / name) == expected, name
    original = load(SOURCE / "start.json.gz")
    inherited, _, _ = preceding.reconstruct_candidate()
    restore_checkpoint(inherited, original)
    assert capture_checkpoint(inherited, run_id=original["payload"]["run_id"]) == original

    events = load(SOURCE / "events.json.gz")
    with gzip.open(SOURCE / "states.jsonl.gz", "rt") as f:
        trace_states = dict(map(json.loads, f))
    selfwrite, = [x for x in events["selfwrites_all"] if x["writer"] == 9 and x["tick"] == 25836]
    collision, = [x for x in events["delivery_events"] if x["kind"] == "advance"
                  and x["tick"] == 25833 and x["target"] == selfwrite["ptr"]]
    halt, = [x for x in events["trace"] if x["uid"] == 9 and x["tick"] == 25837 and x["op"] == 5]
    before = next(n for n in trace_states[25835] if n[0] == 9)
    after = next(n for n in trace_states[25836] if n[0] == 9)
    assert decode_instruction(before[3], halt["pc"])[0] == 2
    assert decode_instruction(after[3], halt["pc"])[0] == 5
    assert (selfwrite["ptr"], selfwrite["old"], selfwrite["new"]) == (60, 0, 1)

    machine = copy.deepcopy(inherited)
    machine.__class__ = DeliveryCursorScopePool
    machine.delivery_cursor = {}
    machine.cursor_scope_events = []
    start = exact_snapshot(machine, "156-start")
    old, new = verify_checkpoint(original), verify_checkpoint(start)
    old_fields, new_fields = (dict(cp["pool_state"]["items"]) for cp in (old, new))
    assert set(new_fields) - set(old_fields) == {"delivery_cursor", "cursor_scope_events"}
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

    fixture = copy.deepcopy(machine)
    fixture.delivery_stride[9] = collision["stride"]
    fixture.nodes.update({n[0]: Node(*n) for n in trace_states[25832] if n[0] in (9,10)})
    writer = fixture.nodes[9]
    assert fixture._scope(writer, collision["source"]) == (9,10)
    writer.pc = selfwrite["pc"]
    assert fixture._scope(writer, collision["source"]) is None
    assert fixture._scope(writer, None) is None
    residue = collision["address"]
    cycle = {(residue + i * collision["stride"]) % 92 for i in range(92)}
    assert len(cycle) == 92
    return machine, start, rows, dict(prior_advance=collision, selfwrite=selfwrite, halt=halt,
                                      residue_cycle=len(cycle), start_sha256=start["sha256"])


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
    end = exact_snapshot(machine, "156-end")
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
