"""Withdraw one rule carry in a fixed successful production lineage."""

import copy
import gzip
import hashlib
import json
from pathlib import Path
import sys

from asm_core._bootstrap.node import Node
from checkpoint import capture_checkpoint, write_checkpoint
from engineering.candidates.u1_verified_rule_carry import VerifiedRuleCarryPool
from incremental_checkpoint import _diff, apply_delta, canonical_json


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def main(root, baseline, output, approval):
    spec = json.loads(approval.read_text())
    assert digest(Path(__file__)) == spec["runner_sha256"]
    assert spec["attempt_cap"] == 4434
    for name, expected in spec["sources"].items():
        assert digest(root / name) == expected, name
    for row in (root / "bases/U1/G14J_mirror.sha256").read_text().splitlines():
        expected, name = row.split(maxsplit=1)
        assert digest(root / "bases/U1/G14J" / name.strip()) == expected, name
    tape_path = root / spec["tape"]
    assert digest(tape_path) == spec["tape_sha256"]
    tape = tape_path.read_text()
    assert len(tape) == 68488
    with gzip.open(baseline / "states.jsonl.gz", "rb") as stream:
        assert hashlib.file_digest(stream, "sha256").hexdigest() == spec["baseline_state_sha256"]
    reference = {}
    with gzip.open(baseline / "states.jsonl.gz", "rt") as stream:
        for line in stream:
            tick, rows = json.loads(line)
            if tick > 3339:
                break
            reference[tick] = rows
    assert len(reference) == 3340
    pool = VerifiedRuleCarryPool(
        "021200211200222202210201111101000121220222101102",
        capacity=3, ttl=40000, budget=len(tape), input_law="widened", input_tape=tape,
    )
    pool.profile_record()
    output.mkdir(exist_ok=False)
    issued = done = 0

    def rows(instance):
        return [[getattr(node, key) for key in Node.__slots__]
                for _, node in sorted(instance.nodes.items())]

    with (output / "attempts.jsonl").open("x", buffering=1) as attempts:
        def step(target, tick, arm):
            nonlocal issued, done
            assert issued < spec["attempt_cap"]
            issued += 1
            print(json.dumps(["attempt", arm, tick, issued]), file=attempts)
            target.step(tick)
            done += 1
            print(json.dumps(["done", arm, tick, issued]), file=attempts)
            return rows(target)

        for tick in range(2246):
            assert step(pool, tick, "prefix") == reference[tick], tick
        assert (1924, (0, 1), (1924, 90), 45, 2, 1) in pool.rule_carries
        assert pool.nodes[1].live and pool.nodes[1].mem[45] == 1
        assert any(e[:5] == ("BIRTH", 2245, 0, 1, 1) for e in map(tuple, pool.events))
        run_id = "rule-carry-cut-2245"
        checkpoint = capture_checkpoint(pool, run_id=run_id)
        write_checkpoint(output / "start.json", checkpoint)
        result = {"arms": {}, "intervention": {"tick": 2245, "uid": 1, "cell": 45, "before": 1, "after": 2}}
        for arm in ("control", "withdraw"):
            machine = copy.deepcopy(pool)
            if arm == "withdraw":
                machine.nodes[1].mem[45] = 2
                modified = capture_checkpoint(machine, run_id=run_id)
                delta, = list(_diff(checkpoint["payload"], modified["payload"]))
                op, path, before, after = delta
                assert (op, before, after) == ("replace", 1, 2) and path.endswith("/45")
                row = dict(op=op, path=path, before_json=canonical_json(before), after_json=canonical_json(after))
                assert apply_delta(copy.deepcopy(checkpoint["payload"]), row) == modified["payload"]
                (output / "start-delta.json").write_text(json.dumps(row) + "\n")
                write_checkpoint(output / "withdraw-start.json", modified)
            else:
                assert capture_checkpoint(machine, run_id=run_id) == checkpoint
            offsets = {key: len(value) for key, value in vars(machine).items() if isinstance(value, list)}
            difference_ticks = []
            with gzip.open(output / f"{arm}-states.jsonl.gz", "wt") as states:
                for tick in range(2246, 3340):
                    actual = step(machine, tick, arm)
                    if actual != reference[tick]:
                        difference_ticks.append(tick)
                    print(json.dumps([tick, actual], separators=(",", ":")), file=states)
            if arm == "control":
                assert not difference_ticks
            logs = {key: value[offsets[key]:] for key, value in vars(machine).items() if key in offsets}
            with gzip.open(output / f"{arm}-events.json.gz", "wt") as stream:
                json.dump(logs, stream, separators=(",", ":"))
            write_checkpoint(output / f"{arm}-end.json", capture_checkpoint(machine, run_id=f"rule-carry-{arm}"))
            result["arms"][arm] = {
                "births": [event[:5] for event in logs["events"] if event[0] == "BIRTH"],
                "changed_ticks": len(difference_ticks),
                "first_changed": next(iter(difference_ticks), None),
                "last_changed": difference_ticks[-1] if difference_ticks else None,
                "next_consumption": sum(e["kind"] == "consume" for e in logs["address_events"]),
            }
        assert issued == done == 4434
    result.update(issued=issued, done=done)
    (output / "result.json").write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
    (output / "SHA256SUMS").write_text("".join(
        f"{digest(path)}  {path.name}\n" for path in sorted(output.iterdir()) if path.is_file()
    ))
    print(json.dumps(result, sort_keys=True))


if __name__ == "__main__":
    assert sys.flags.optimize == 0
    main(*(Path(arg).resolve() for arg in sys.argv[1:]))
