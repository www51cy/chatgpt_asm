"""Matched content-band dispatch comparison from the sealed §102 checkpoint."""

import copy
import gzip
import hashlib
import json
from pathlib import Path
import sys

from asm_core._bootstrap.node import Node
from checkpoint import capture_checkpoint, read_checkpoint, restore_checkpoint, write_checkpoint
from engineering.candidates.u1_verified_rule_carry import VerifiedRuleCarryPool
from engineering.candidates.u1_verified_coverage_cursor import VerifiedCoverageCursorPool
from engineering.candidates.u1_full_coverage_cursor import FullCoverageCursorPool


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def main(root, baseline, output, approval):
    spec = json.loads(approval.read_text())
    assert digest(Path(__file__)) == spec["runner_sha256"]
    assert spec["attempt_cap"] == 19056
    for name, expected in spec["sources"].items():
        assert digest(root / name) == expected, name
    for row in (root / "bases/U1/G14J_mirror.sha256").read_text().splitlines():
        expected, name = row.split(maxsplit=1)
        assert digest(root / "bases/U1/G14J" / name.strip()) == expected, name
    tape_path = root / spec["tape"]
    assert digest(tape_path) == spec["tape_sha256"]
    tape = tape_path.read_text()
    assert len(tape) == 68488
    with gzip.open(baseline / "coverage-states.jsonl.gz", "rb") as stream:
        assert hashlib.file_digest(stream, "sha256").hexdigest() == spec["baseline_state_sha256"]
    reference = {}
    with gzip.open(baseline / "coverage-states.jsonl.gz", "rt") as stream:
        for line in stream:
            tick, rows = json.loads(line)
            if tick > 43339:
                break
            reference[tick] = rows
    assert len(reference) == 9528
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

        assert digest(baseline / "start.json") == spec["start_sha256"]
        checkpoint = read_checkpoint(baseline / "start.json")
        restore_checkpoint(pool, checkpoint)
        run_id = checkpoint["payload"]["run_id"]
        assert capture_checkpoint(pool, run_id=run_id) == checkpoint
        write_checkpoint(output / "start.json", checkpoint)
        result = {"arms": {}, "intervention": {"tick": 33812, "class": FullCoverageCursorPool.__qualname__}}
        for arm in ("control", "full"):
            machine = copy.deepcopy(pool)
            assert capture_checkpoint(machine, run_id=run_id) == checkpoint
            machine.__class__ = VerifiedCoverageCursorPool if arm == "control" else FullCoverageCursorPool
            offsets = {key: len(value) for key, value in vars(machine).items() if isinstance(value, list)}
            if arm == "coverage":
                machine.__class__ = VerifiedCoverageCursorPool
            difference_ticks = []
            with gzip.open(output / f"{arm}-states.jsonl.gz", "wt") as states:
                for tick in range(33812, 43340):
                    actual = step(machine, tick, arm)
                    if actual != reference[tick]:
                        difference_ticks.append(tick)
                    print(json.dumps([tick, actual], separators=(",", ":")), file=states)
            if arm == "control":
                assert not difference_ticks
            logs = {key: value[offsets[key]:] for key, value in vars(machine).items() if key in offsets}
            with gzip.open(output / f"{arm}-events.json.gz", "wt") as stream:
                json.dump(logs, stream, separators=(",", ":"))
            write_checkpoint(output / f"{arm}-end.json", capture_checkpoint(machine, run_id=f"verified-coverage-cursor-{arm}"))
            result["arms"][arm] = {
                "births": [event[:5] for event in logs["events"] if event[0] == "BIRTH"],
                "changed_ticks": len(difference_ticks),
                "first_changed": next(iter(difference_ticks), None),
                "last_changed": difference_ticks[-1] if difference_ticks else None,
                "next_consumption": sum(e["kind"] == "consume" for e in logs["address_events"]),
            }
        assert issued == done == 19056
    result.update(issued=issued, done=done)
    (output / "result.json").write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
    (output / "SHA256SUMS").write_text("".join(
        f"{digest(path)}  {path.name}\n" for path in sorted(output.iterdir()) if path.is_file()
    ))
    print(json.dumps(result, sort_keys=True))


if __name__ == "__main__":
    assert sys.flags.optimize == 0
    main(*(Path(arg).resolve() for arg in sys.argv[1:]))
