"""One fixed effective-source compilation trial against sealed §157."""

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
sys.path.insert(0, str(P.parent / "completion_writer_continuity"))
import run157 as prior

from checkpoint import capture_checkpoint, restore_checkpoint, verify_checkpoint
from incremental_checkpoint import _diff, apply_delta, canonical_json
from engineering.candidates.u1_effective_source_inheritance import EffectiveSourceInheritancePool

CUT, END = 22565, 26244
SOURCE = prior.OUT / "candidate"
OUT = P / "run158"


def load(path):
    with gzip.open(path, "rt", encoding="utf-8") as f:
        return json.load(f)


exact_snapshot = previous.exact_snapshot


def prepare():
    spec = json.loads((P / "protocol158.json").read_text())
    assert (spec["cut"], spec["end"], spec["max_steps"]) == (CUT, END, END - CUT)
    for name, expected in spec["source_sha256"].items():
        assert preceding.h(preceding.P.parents[2] / name) == expected, name
    original = load(SOURCE / "start.json.gz")
    inherited, _, _, _ = prior.prepare()
    restore_checkpoint(inherited, original)
    assert capture_checkpoint(inherited, run_id=original["payload"]["run_id"]) == original

    machine = copy.deepcopy(inherited)
    machine.__class__ = EffectiveSourceInheritancePool
    start = exact_snapshot(machine, "158-start")
    old, new = verify_checkpoint(original), verify_checkpoint(start)
    old_fields, new_fields = (dict(cp["pool_state"]["items"]) for cp in (old, new))
    assert new_fields == old_fields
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
    assert machine._pending.__func__ is inherited._pending.__func__
    assert machine._instr_loop.__func__ is inherited._instr_loop.__func__
    assert machine._next_tick == CUT + 1

    events = load(SOURCE / "events.json.gz")
    fixture = copy.deepcopy(machine)
    fixture.trace.extend(events["trace"])
    births = [e for e in events["events"] if e[0]=="BIRTH"]
    expected = [None, None, (25582,90,49,51), (26151,6,83,77)]
    assert len(births)==len(expected)
    results = []
    for birth, selected in zip(births, expected):
        producer,child = birth[2:4]
        for check in events["copy_checks"]:
            if (check["writer"],check["recipient"]) == (producer,child) and check["tick"] <= birth[1]:
                fixture._update_relation_builder(check)
        offset = len(fixture.delivery_events)
        fixture._grant_birth_relation(birth[1], producer, child)
        grant = fixture.delivery_events[offset:]
        if selected is None:
            assert not grant
        else:
            item, = grant
            assert tuple(item[k] for k in ("relation_tick","source","destination","stride")) == selected
        results.append(dict(pair=[producer,child], receipts=grant))
    return machine, start, rows, dict(fixtures=results,start_sha256=start["sha256"])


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
    end = exact_snapshot(machine, "158-end")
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
