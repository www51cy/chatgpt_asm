"""Verify every formal endpoint and replay the experiment from the archived cut."""

import argparse
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
import csv
import json
from pathlib import Path

from uid41_function import Observation, START, STOP, arms, capture_checkpoint, dump, initialize
from uid41_function import replay_from_manifest

PHASES = ("pre_state", "post_state", "post_ttl", "post_gate", "post_isa", "post_tick")


def verify(payload):
    arm, directory, expected = payload
    name, edits, ports = arm
    arm_path = directory / name
    assert json.loads((arm_path / "result.json").read_text()) == expected
    with (arm_path / "phases.csv").open(encoding="utf-8-sig", newline="") as stream:
        pairs = ((t, p) for t in range(START, STOP) for p in PHASES)
        for row, (tick, phase) in zip(csv.DictReader(stream), pairs, strict=True):
            assert (int(row["tick"]), row["phase"]) == (tick, phase)
            assert all(len(node[3]) == 92 for node in json.loads(row["nodes"]))
    counts = Counter()
    with (arm_path / "ledger.csv").open(encoding="utf-8-sig", newline="") as stream:
        previous = START
        for row in csv.DictReader(stream):
            tick, ledger, ordinal = int(row["tick"]), row["ledger"], int(row["ordinal"])
            assert previous <= tick < STOP and ordinal == counts[ledger]
            counts[ledger] += 1
            previous = tick
    assert sum(counts.values()) == expected["ledger_rows"]

    replay = replay_from_manifest(arm_path / "checkpoints")
    assert replay["sha256"] == expected["terminal_sha256"]
    assert replay["payload"]["next_tick"] == STOP
    pool = initialize(edits)
    observation = Observation(pool, ports)
    for tick in range(START, STOP):
        with observation.hooks():
            pool.step(tick)
    assert capture_checkpoint(pool, run_id=name) == replay
    actual = dict(reads=observation.reads, births=observation.births, missing_reads=observation.missing,
                  first_uses={str(k): v for k, v in observation.first_uses.items()})
    assert all(expected[key] == value for key, value in actual.items())
    print(f"PASS {name} fresh 11432-tick replay and checkpoint delta replay", flush=True)
    return {"arm": name, "ticks": STOP - START, "terminal_sha256": replay["sha256"],
            "ledger_rows": dict(counts), "births": observation.births}


def main():
    assert __debug__
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("evidence", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--workers", type=int, default=3)
    args = parser.parse_args()
    results = json.loads((args.evidence / "results.json").read_text())
    by_name = {row["arm"]: row for row in results["arms"]}
    assert len(by_name) == len(list(arms()))
    tasks = ((arm, args.evidence, by_name[arm[0]]) for arm in arms())
    with ProcessPoolExecutor(max_workers=args.workers) as executor:
        checked = list(executor.map(verify, tasks))
    dump(args.output, dict(anchor=results["anchor"], bounds=results["bounds"], arms=checked))


if __name__ == "__main__":
    main()
