"""One fixed comparison of an allocator's actual handoff to its descendant."""

import copy
import gzip
import json
from pathlib import Path
import sys

P = Path(__file__).resolve().parent
sys.path.insert(0, str(P.parent / "organization_factorial"))
import run134 as prior

from engineering.candidates.u1_recombined_allocation_carry import RecombinedAllocationCarryPool
from incremental_checkpoint import _diff, apply_delta, canonical_json
from state_matrix import capture_node_tables, memory_rows_to_matrix

r = prior.r
CUT, END = 22565, 26245
SOURCE = prior.OUT / "11"
OUT = P / "run137"


def prepare():
    spec = json.loads((P / "protocol137.json").read_text())
    assert (spec["cut"], spec["end"], spec["max_steps"]) == (CUT, END, 7360)
    for name, sha in spec["source_sha256"].items():
        assert r.H(r.ROOT / name) == sha, name
    for name, sha in spec["direct_input_sha256"].items():
        assert r.H(SOURCE / name) == sha, name
    with gzip.open(SOURCE / "states.jsonl.gz", "rt") as stream:
        factual = dict(map(json.loads, stream))
    with gzip.open(SOURCE / "events.json.gz", "rt") as stream:
        events = json.load(stream)
    _, _, fresh = r.prepare()
    original = r.read_checkpoint(SOURCE / "birth22565.json")
    factory = lambda: fresh(prior.FactorialOrganizationPool)
    pool = prior.f.restore(original, factory)
    assert r.ns(pool) == factual[CUT] and pool._next_tick == CUT + 1
    assert pool.factorial == {"retain": True, "route": True}
    assert r.capture_checkpoint(pool, run_id=original["payload"]["run_id"]) == original
    initial = prior.f.restore(r.read_checkpoint(SOURCE / "start.json"), factory)
    old_logs = r.logs(initial)
    offsets = {key: len(rows)-len(old_logs[key]) for key, rows in r.logs(pool).items()}

    # Evaluate eligibility on the archived allocation row and historical receipts.
    # This is a read-only predicate fixture, not a restored machine at tick 22674.
    from asm_core._bootstrap.node import Node
    fixture = fresh(RecombinedAllocationCarryPool)
    fixture.events = pool.events + [e for e in events["events"] if CUT < e[1] <= 22674]
    for key in ("trace", "copy_checks", "generic_writes"):
        setattr(fixture, key, list(getattr(pool, key)) + [
            e for e in events[key] if CUT < e["tick"] <= 22674
        ])
    node = next(row for row in factual[22674] if row[0] == 6)
    result = fixture._allocation_origin(Node(*node), 3, 22674)
    assert result is not None
    assert (result["read_pc"], result["write_pc"], result["mutation_tick"], result["missing"]) == (
        7, 5, 22671, [60, 61],
    )

    candidate = copy.deepcopy(pool)
    candidate.__class__ = RecombinedAllocationCarryPool
    candidate.allocator_carries = {}
    candidate.allocator_carry_events = []
    run_id = "137-common-cut"
    control = r.capture_checkpoint(pool, run_id=run_id)
    treatment = r.capture_checkpoint(candidate, run_id=run_id)
    a, b = control["payload"], treatment["payload"]
    aa, bb = dict(a["pool_state"]["items"]), dict(b["pool_state"]["items"])
    assert set(bb) - set(aa) == {"allocator_carries", "allocator_carry_events"}
    assert all(bb[key] == value for key, value in aa.items())
    assert all(a[key] == b[key] for key in a if key not in (
        "pool_class", "pool_mro", "profile_record", "pool_state",
    ))
    rebuilt = copy.deepcopy(a)
    encoded = []
    for op, path, before, after in _diff(a, b):
        row = dict(op=op, path=path, before_json="" if op == "add" else canonical_json(before),
                   after_json="" if op == "remove" else canonical_json(after))
        rebuilt = apply_delta(rebuilt, row)
        encoded.append(row)
    assert rebuilt == b
    arms = []
    for name, cp, make in (
        ("control", control, factory),
        ("carry", treatment, lambda: fresh(RecombinedAllocationCarryPool)),
    ):
        machine = prior.f.restore(cp, make)
        mem, _ = capture_node_tables(machine, run_id=run_id, tick=CUT)
        _, matrix = memory_rows_to_matrix(mem)
        assert [list(cells) for cells in matrix] == [n[3] for n in r.ns(machine)] == [n[3] for n in factual[CUT]]
        assert r.capture_checkpoint(machine, run_id=run_id) == cp
        arms.append((name, cp, machine))
    return factual, events, offsets, encoded, result, arms


def main():
    factual, events, offsets, delta, witness, arms = prepare()
    OUT.mkdir(exist_ok=False)
    (OUT / "start-delta.json").write_text(json.dumps(delta, indent=2) + "\n")
    (OUT / "eligibility.json").write_text(json.dumps(witness, indent=2) + "\n")
    for arm, cp, machine in arms:
        folder = OUT / arm
        folder.mkdir()
        r.write_checkpoint(folder / "start.json", cp)
        start = {key: len(rows) for key, rows in r.logs(machine).items()}
        with (folder / "attempts.jsonl").open("x", buffering=1) as ledger, \
                gzip.open(folder / "states.jsonl.gz", "wt") as states:
            for tick in range(CUT + 1, END + 1):
                print(r.enc(["attempt", tick]), file=ledger)
                machine.step(tick)
                print(r.enc(["done", tick]), file=ledger)
                rows = r.ns(machine)
                if arm == "control":
                    assert rows == factual[tick], tick
                print(r.enc([tick, rows]), file=states)
        logs = {key: rows[start[key]:] for key, rows in r.logs(machine).items()}
        if arm == "control":
            for key, offset in offsets.items():
                reference = events[key]
                assert json.loads(r.enc(logs[key])) == reference[offset:], key
        r.write_checkpoint(folder / "end.json", r.capture_checkpoint(machine, run_id=f"137-{arm}-end"))
        with gzip.open(folder / "events.json.gz", "wt") as stream:
            stream.write(r.enc(logs))
        print(arm, r.enc([b[:5] for b in logs["events"] if b[0] in ("ALLOC", "BIRTH")]), flush=True)
    (OUT / "SHA256SUMS").write_text("".join(
        f"{r.H(file)}  {file.relative_to(OUT)}\n"
        for file in sorted(OUT.rglob("*")) if file.is_file()
    ))


if __name__ == "__main__":
    assert sys.flags.optimize == 0
    if sys.argv[1:] == ["--preflight"]:
        _, _, _, _, witness, _ = prepare()
        print(r.enc(witness))
    else:
        assert not sys.argv[1:]
        main()
