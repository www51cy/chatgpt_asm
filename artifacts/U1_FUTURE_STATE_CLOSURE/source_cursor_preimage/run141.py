"""One fixed comparison of a native NEXT preimage after an actual repeated offer."""

import copy
import gzip
import json
from pathlib import Path
import sys

P = Path(__file__).resolve().parent
sys.path.insert(0, str(P.parent / "allocation_arc_continuity"))
import run138 as previous
sys.path.insert(0, str(P.parent / "source_cursor_deferral"))
import run140 as preceding

from asm_core._bootstrap.node import Node
from engineering.candidates.u1_source_cursor_deferral import SourceCursorDeferralPool
from engineering.candidates.u1_source_cursor_preimage import SourceCursorPreimagePool, next_read_preimage
from incremental_checkpoint import _diff, apply_delta, canonical_json

r = previous.r
restore = previous.previous.prior.f.restore
CUT, END = 22565, 26245
SOURCE = preceding.OUT / "deferral"
OUT = P / "run141"


def prepare():
    spec = json.loads((P / "protocol141.json").read_text())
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
    control = restore(original, lambda: fresh(SourceCursorDeferralPool))

    fixtures = []
    probe = fresh(SourceCursorPreimagePool)
    for tick, expected in ((25423, None), (25603, 76)):
        nodes = {node[0]: Node(*node) for node in states[tick - 1]}
        for name in ("source_cursor_deferrals", "copy_checks", "coverage_events"):
            setattr(probe, name, [event for event in events[name] if event["tick"] < tick])
        target = probe._handoff_offer(tick, nodes[8], nodes[9])
        before = None if target is None else next_read_preimage(nodes[8], nodes[9], target)
        assert before == expected
        if before is not None:
            native, = [e for e in events["flow_events"] if e["tick"] == tick and e["uid"] == 8]
            assert native["ptr"] == target and native["next_ptr"] == (target + 1) % 92
            assert (before + 1) % 92 == target and nodes[9].mem[target] is None
        fixtures.append(dict(tick=tick, repeated_offer=target, preimage=before))

    treatment = copy.deepcopy(control)
    treatment.__class__ = SourceCursorPreimagePool
    treatment.source_cursor_preimages = []
    alternate = r.capture_checkpoint(treatment, run_id=original["payload"]["run_id"])
    control_fields = dict(original["payload"]["pool_state"]["items"])
    new_fields = dict(alternate["payload"]["pool_state"]["items"])
    assert set(new_fields) - set(control_fields) == {"source_cursor_preimages"}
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
        ("control", original, SourceCursorDeferralPool),
        ("preimage", alternate, SourceCursorPreimagePool),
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
        run_id = original_end["payload"]["run_id"] if arm == "control" else "141-preimage-end"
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
