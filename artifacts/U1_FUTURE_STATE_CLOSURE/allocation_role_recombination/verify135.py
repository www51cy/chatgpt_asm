"""Reconcile the sealed role experiment with program sources and actual execution."""

import csv
import gzip
import hashlib
import json
from pathlib import Path
import sys


def load(path):
    with gzip.open(path, "rt") as stream:
        return json.load(stream)


def states(path):
    with gzip.open(path, "rt") as stream:
        return {tick: {row[0]: row for row in rows} for tick, rows in map(json.loads, stream)}


def verify(directory, original, destination):
    for line in (directory / "SHA256SUMS").read_text().splitlines():
        expected, name = line.split()
        assert hashlib.sha256((directory / name).read_bytes()).hexdigest() == expected
    prior = original / "run134/11"
    projected = states(prior / "states.jsonl.gz")
    with (original / "final_sources134.csv").open() as stream:
        origins = {int(row["address"]): row for row in csv.DictReader(stream)
                   if row["parent"] == "5" and row["child"] == "6"}
    assert tuple(int(origins[i]["value"]) for i in (60, 61)) == (0, 1)
    assert all(projected[tick][6][3][60:62] == [0, 1] for tick in range(22565, 22671))
    result = []
    with destination.open("w", newline="") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(("arm", "tick", "uid", "pc", "op", "observation"))
        for arm in ("fact", "withdraw"):
            d = directory / arm
            rows = states(d / "states.jsonl.gz")
            with (d / "attempts.jsonl").open() as ledger:
                for tick in range(22566, 23056):
                    assert json.loads(next(ledger)) == ["attempt", tick]
                    assert json.loads(next(ledger)) == ["done", tick]
                assert not ledger.read()
            if arm == "fact":
                assert all(row == projected[tick] for tick, row in rows.items())
            else:
                assert all(rows[tick] == projected[tick] for tick in range(22566, 22671))
                expected = projected[22671][6][3].copy()
                expected[61] = 1
                assert rows[22671][6][3] == expected
            events = load(d / "events.json.gz")
            trace = {(x["tick"], x["uid"]): x for x in events["trace"]}
            for tick in (22569, 22674):
                row = trace[tick, 6]
                writer.writerow((arm, tick, 6, row["pc"], row["op"], "role dispatch"))
            allocations = [x[:5] for x in events["events"] if x[0] == "ALLOC" and x[2] == 6]
            births = [x[:5] for x in events["events"] if x[0] == "BIRTH" and x[2] == 6]
            checks = [x for x in events["copy_checks"] if x["writer"] == 6 and
                      x["recipient"] != 6 and x["actual_read"]]
            combos = sorted({(x["source"]["pc"], x["pc"]) for x in checks})
            for x in checks:
                writer.writerow((arm, x["tick"], 6, x["pc"], 2, "verified child write"))
            result.append(dict(arm=arm, alloc=allocations, birth=births, verified=len(checks),
                               coverage=sum(x["kind"] == "activate" and x["pair"][0] == 6
                                            for x in events["coverage_events"]),
                               source_consumer_sites=combos, missed_or_refused_alloc=sum(
                                   x["uid"] == 6 for x in events["refusal_events"])))
    return dict(attempt_pairs=980, source_words=[origins[i] for i in (60, 61)], arms=result)


if __name__ == "__main__":
    print(json.dumps(verify(*(Path(arg).resolve() for arg in sys.argv[1:])), sort_keys=True))
