"""One fixed §137 carry / waiting-arc continuity comparison."""

import copy
import gzip
import json
from pathlib import Path
import sys

P = Path(__file__).resolve().parent
sys.path.insert(0, str(P.parent / "recombined_allocation_carry"))
import run137 as previous

from asm_core._bootstrap.node import Node
from engineering.candidates.u1_allocation_arc_continuity import AllocationArcContinuityPool
from engineering.candidates.u1_organization_factorial import allocation_arc
from engineering.candidates.u1_recombined_allocation_carry import RecombinedAllocationCarryPool
from incremental_checkpoint import _diff, apply_delta, canonical_json
from state_matrix import capture_node_tables, memory_rows_to_matrix

r = previous.r
CUT, END = 22565, 26245
SOURCE = previous.OUT / "carry"
OUT = P / "run138"


def dump(path, value):
    path.write_text(r.enc(value) + "\n")


def audit_matrix(pool, checkpoint, tick):
    tables, _ = capture_node_tables(pool, run_id=checkpoint["payload"]["run_id"], tick=tick)
    uids, cells = memory_rows_to_matrix(tables)
    assert list(uids) == sorted(pool.nodes)
    assert [list(row) for row in cells] == [n[3] for n in r.ns(pool)]
    assert r.capture_checkpoint(pool, run_id=checkpoint["payload"]["run_id"]) == checkpoint
    return dict(zip(uids, map(list, cells)))


def prepare():
    spec = json.loads((P / "protocol138.json").read_text())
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
    control = previous.prior.f.restore(original, lambda: fresh(RecombinedAllocationCarryPool))

    grant, release = [event for event in events["organization_events"] if event["uid"] == 7]
    assert (grant["kind"], grant["tick"], release["kind"], release["tick"]) == (
        "grant", 23064, "release", 23066,
    )
    fixture = fresh(AllocationArcContinuityPool)
    for name in ("events", "refusal_events", "allocator_carry_events"):
        setattr(fixture, name, [event for event in events[name]
                               if (event[1] if name == "events" else event["tick"]) < release["tick"]])
    before = next(node for node in states[23065] if node[0] == 7)
    after = next(node for node in states[23066] if node[0] == 7)
    fixture.nodes[7] = Node(*copy.deepcopy(before))
    fixture.waiting_organizations[7] = grant
    gate = next(event for event in events["generic_writes"]
                if event["uid"] == 7 and event["tick"] == 23066 and event["address"] == 81)
    roles = tuple(grant["roles"])
    assert ([i for i in range(48, 92) if before[3][i] != after[3][i]], gate["old"], gate["new"]) == (
        [81], 2, 1,
    )
    assert allocation_arc(before[3], *roles) == (3,) and not allocation_arc(after[3], *roles)
    args = (None, gate["tick"], 7, None, gate["address"], gate["old"], gate["new"],
            gate["state_sha256"], True)
    mem = fixture.nodes[7].mem.copy()
    assert fixture._veto_gate(*args) and fixture.nodes[7].mem == mem
    old_lease = fixture.waiting_organizations.pop(7)
    assert old_lease == grant and not fixture._veto_gate(*args)
    assert len(fixture.arc_continuity_events) == 1

    treatment = copy.deepcopy(control)
    treatment.__class__ = AllocationArcContinuityPool
    treatment.arc_continuity_events = []
    alternate = r.capture_checkpoint(treatment, run_id=original["payload"]["run_id"])
    control_fields = dict(original["payload"]["pool_state"]["items"])
    new_fields = dict(alternate["payload"]["pool_state"]["items"])
    assert {k for k in new_fields if k not in control_fields} == {"arc_continuity_events"}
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
    for name, checkpoint, cls in (
        ("control", original, RecombinedAllocationCarryPool), ("arc", alternate, AllocationArcContinuityPool),
    ):
        make = lambda cls=cls: fresh(cls)
        machine = previous.prior.f.restore(checkpoint, make)
        assert machine._next_tick == CUT + 1
        matrices.append(audit_matrix(machine, checkpoint, CUT))
        arms.append((name, machine, checkpoint, make))
    assert matrices[0] == matrices[1]
    fixture_result = dict(tick=gate["tick"], uid=7, address=81, q_before=[3], q_after=[],
                          digest=gate["state_sha256"], grant=grant, release=release)
    return states, events, original_end, arms, delta, fixture_result


def run(states, reference, original_end, arms, delta, fixture):
    OUT.mkdir(exist_ok=False)
    dump(OUT / "start-delta.json", delta)
    dump(OUT / "eligibility.json", fixture)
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
        run_id = original_end["payload"]["run_id"] if arm == "control" else "138-arc-end"
        end = r.capture_checkpoint(pool, run_id=run_id)
        r.write_checkpoint(folder / "end.json", end)
        audit_matrix(previous.prior.f.restore(end, make), end, END)
        if arm == "control":
            assert end == original_end and json.loads(r.enc(events)) == reference
        print(arm, r.enc([event[:5] for event in events["events"] if event[0] in ("ALLOC", "BIRTH")]),
              flush=True)
    (OUT / "SHA256SUMS").write_text("".join(
        f"{r.H(file)}  {file.relative_to(OUT)}\n" for file in sorted(OUT.rglob("*")) if file.is_file()
    ))


if __name__ == "__main__":
    assert sys.flags.optimize == 0
    inputs = prepare()
    if sys.argv[1:] == ["--preflight"]:
        print(r.enc(inputs[-1]))
    else:
        assert not sys.argv[1:]
        run(*inputs)
