"""Verify §104 sealed outputs and locate the first natural divergence."""

import csv
import gzip
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "verified_rule_carry"))
from verify97 import verify


def compare(candidate, baseline, output):
    result = verify(candidate)
    base = verify(baseline)
    with gzip.open(candidate / "states.jsonl.gz", "rt") as first, \
            gzip.open(baseline / "states.jsonl.gz", "rt") as second:
        for factual, original in zip(first, second):
            if factual != original:
                tick, actual_rows = json.loads(factual)
                expected_tick, baseline_rows = json.loads(original)
                assert tick == expected_tick
                break
        else:
            raise AssertionError("no divergent row on sealed common window")
    expected = [row.copy() for row in baseline_rows]
    next(row for row in expected if row[0] == 0)[7] = 89
    assert tick == 357 and expected == actual_rows
    log = json.loads(gzip.decompress((candidate / "events.json.gz").read_bytes()))
    slot, = [row for row in log["trace"] if row["tick"] == tick and row["uid"] == 0]
    assert slot["op"] == 2 and slot["ptr"] == 0 and slot["child"] == 1
    child = next(row for row in actual_rows if row[0] == 1)
    assert child[3][0] == slot["reg"] and all(x is None for x in child[3][48:])
    common = min(result["done"], base["done"])
    base_births = sum(row[1] < common for row in base["births"])
    with output.open("w", newline="") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(("arm", "actual_steps", "births_common_window", "births_full",
                         "parent_pointer_at_357", "child_program_cells_at_357"))
        writer.writerow(("baseline", base["done"], base_births, len(base["births"]), 0, 0))
        writer.writerow(("candidate", result["done"], len(result["births"]),
                         len(result["births"]), 89, 0))
    return dict(candidate=result, baseline_common_births=base_births,
                baseline_full_births=len(base["births"]), common_ticks=common,
                first_difference=[357, 0, "ptr", 0, 89], first_write=slot)


if __name__ == "__main__":
    print(json.dumps(compare(*(Path(arg) for arg in sys.argv[1:])), sort_keys=True))
