"""One fixed §138 matched continuation with selective source-cursor deferral."""

import copy
import gzip
import json
from pathlib import Path
import sys

P = Path(__file__).resolve().parent
sys.path.insert(0, str(P.parent / "allocation_arc_continuity"))
import run138 as previous

from asm_core._bootstrap.node import Node
from engineering.candidates.u1_allocation_arc_continuity import AllocationArcContinuityPool
from engineering.candidates.u1_source_cursor_deferral import SourceCursorDeferralPool, source_opcode_conflict
from incremental_checkpoint import _diff, apply_delta, canonical_json

r = previous.r
restore = previous.previous.prior.f.restore
CUT, END = 22565, 26245
SOURCE = previous.OUT / "arc"
OUT = P / "run140"


def prepare():
    spec = json.loads((P / "protocol140.json").read_text())
    assert (spec["cut"], spec["end"], spec["max_steps"]) == (CUT, END, 2 * (END - CUT))
    for name, sha in spec["inputs_sha256"].items():
        assert r.H(r.ROOT / name) == sha, name
    with gzip.open(SOURCE / "states.jsonl.gz", "rt") as stream:
        states = dict(map(json.loads, stream))
    with gzip.open(SOURCE / "events.json.gz", "rt") as stream:
        events = json.load(stream)
    _, _, fresh = r.prepare()
    original = r.read_checkpoint(SOURCE / "start.json")
    original_end = r.read_checkpoint(SOURCE / "end.json")
    control = restore(original, lambda: fresh(AllocationArcContinuityPool))

    fixtures = []
    for tick, expected in ((25421, True), (25531, False)):
        nodes = {node[0]: Node(*node) for node in states[tick]}
        event, = [e for e in events["coverage_events"]
                  if e["tick"] == tick and e["kind"] == "advance" and e["pair"] == [8, 9]]
        check, = [e for e in events["copy_checks"]
                  if e["tick"] == tick and e["writer"] == 8 and e["recipient"] == 9]
        assert check["actual_read"] and event["address"] == check["ptr"]
        assert source_opcode_conflict(nodes[8], nodes[9], check["source"], event["address"],
                                      event["target"]) is expected
        fixtures.append(dict(advance=event, source=check["source"], defer=expected))

    treatment = copy.deepcopy(control)
    treatment.__class__ = SourceCursorDeferralPool
    treatment.source_cursor_deferrals = []
    alternate = r.capture_checkpoint(treatment, run_id=original["payload"]["run_id"])
    control_fields = dict(original["payload"]["pool_state"]["items"])
    new_fields = dict(alternate["payload"]["pool_state"]["items"])
    assert set(new_fields) - set(control_fields) == {"source_cursor_deferrals"}
    assert all(new_fields[k] == v for k, v in control_fields.items())
    rebuilt = copy.deepcopy(original["payload"])
    delta = []
    for op, path, old, new in _diff(original["payload"], alternate["payload"]):
        row = dict(op=op, path=path, before_json="" if op == "add" else canonical_json(old),
                   after_json="" if op == "remove" else canonical_json(new))
        rebuilt = apply_delta(rebuilt, row)
        delta.append(row)
    assert rebuilt == alternate["payload"]

    arms = []
    matrices = []
    for arm, checkpoint, cls in (
        ("control", original, AllocationArcContinuityPool),
        ("deferral", alternate, SourceCursorDeferralPool),
    ):
        make = lambda cls=cls: fresh(cls)
        machine = restore(checkpoint, make)
        assert machine._next_tick == CUT + 1
        matrices.append(previous.audit_matrix(machine, checkpoint, CUT))
        arms.append((arm, machine, checkpoint, make))
    assert matrices[0] == matrices[1]
    return states, events, original_end, arms, delta, fixtures


def run(states, reference, original_end, arms, delta, fixtures):
    OUT.mkdir(exist_ok=False)
    previous.dump(OUT / "start-delta.json", delta)
    previous.dump(OUT / "eligibility.json", fixtures)
    for arm, pool, start, make in arms:
        folder = OUT / arm
        folder.mkdir()
        r.write_checkpoint(folder / "start.json", start)
        offsets = {key: len(rows) for key, rows in r.logs(pool).items()}
        with (folder / "attempts.jsonl").open("x", buffering=1) as ledger, \
                gzip.open(folder / "states.jsonl.gz", "wt") as snapshots:
            for tick in range(CUT + 1, END + 1):
                print(r.enc(["attempt", tick]), file=ledger)
                pool.step(tick)
                print(r.enc(["done", tick]), file=ledger)
                rows = r.ns(pool)
                if arm == "control":
                    assert rows == states[tick], tick
                print(r.enc([tick, rows]), file=snapshots)
        events = {key: rows[offsets[key]:] for key, rows in r.logs(pool).items()}
        with gzip.open(folder / "events.json.gz", "wt") as stream:
            stream.write(r.enc(events))
        run_id = original_end["payload"]["run_id"] if arm == "control" else "140-deferral-end"
        end = r.capture_checkpoint(pool, run_id=run_id)
        r.write_checkpoint(folder / "end.json", end)
        previous.audit_matrix(restore(end, make), end, END)
        if arm == "control":
            assert end == original_end and json.loads(r.enc(events)) == reference
        print(arm, r.enc([e[:5] for e in events["events"] if e[0] in ("ALLOC", "BIRTH")]), flush=True)
    (OUT / "SHA256SUMS").write_text("".join(
        f"{r.H(file)}  {file.relative_to(OUT)}\n" for file in sorted(OUT.rglob("*")) if file.is_file()
    ))


if __name__ == "__main__":
    assert __debug__
    inputs = prepare()
    if sys.argv[1:] == ["--preflight"]:
        print(r.enc(inputs[-1]))
    else:
        assert not sys.argv[1:]
        run(*inputs)
