"""Verify the fixed cursor pulse and compare actual production coverage."""

import csv
import gzip
import hashlib
import json
from pathlib import Path
import sys


def load_events(path):
    return json.loads(gzip.decompress(path.read_bytes()))


def verify(directory, baseline, csv_path):
    for entry in (directory / "SHA256SUMS").read_text().splitlines():
        expected, name = entry.split()
        with (directory / name).open("rb") as stream:
            assert hashlib.file_digest(stream, "sha256").hexdigest() == expected, name
    n = 0
    with (directory / "attempts.jsonl").open() as stream:
        for arm, window in (("prefix", range(33812)), ("control", range(33812, 43340)),
                            ("pulse", range(33812, 43340))):
            for tick in window:
                n += 1
                for event in ("attempt", "done"):
                    assert json.loads(next(stream)) == [event, arm, tick, n]
        assert n == 52868 and not stream.read()

    reference = load_events(baseline / "events.json.gz")
    checkpoint = json.loads((directory / "start.json").read_text())["payload"]
    offsets = dict(checkpoint["pool_state"]["items"])
    control = load_events(directory / "control-events.json.gz")
    for key, value in control.items():
        i = len(offsets[key]["items"])
        assert value == reference[key][i:i + len(value)], key
    factual = []
    for arm in ("control", "pulse"):
        with gzip.open(directory / f"{arm}-states.jsonl.gz", "rt") as stream:
            tick, rows = json.loads(next(stream))
            assert tick == 33812
            factual.append(rows)
    changed = factual[0]
    expected = [row.copy() for row in changed]
    parent = next(row for row in expected if row[0] == 2)
    assert parent[7] == 53
    parent[7] = 54
    assert expected == factual[1]

    rows = []
    for arm in ("control", "pulse"):
        events = load_events(directory / f"{arm}-events.json.gz")
        checked = [e for e in events["copy_checks"]
                   if e["actual_read"] and (e["writer"], e["recipient"]) == (2, 4)]
        births = [e[1] for e in events["events"] if e[0] == "BIRTH" and e[2:4] == [2, 4]]
        row = dict(
            arm=arm,
            checked_transfers=len(checked),
            checked_addresses=sorted({e["ptr"] for e in checked}),
            first_new_verified_tick=next((e["tick"] for e in checked if e["ptr"] != 53), None),
            rule_carries=sum(e[1] == [2, 4] for e in events["rule_carries"]),
            births=births,
        )
        rows.append(row)
    with csv_path.open("w", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=tuple(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    return {"attempt_pairs": n, "control_matching_ledgers": len(control),
            "first_state_change": [33812, 2, "ptr", 53, 54], "arms": rows}


if __name__ == "__main__":
    print(json.dumps(verify(*(Path(arg) for arg in sys.argv[1:])), sort_keys=True))
