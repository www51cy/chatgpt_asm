"""Reconcile §136 attempt pairs, gate-phase effect and actual subsequent production."""

import csv
import gzip
import hashlib
import json
from pathlib import Path
import sys


def events(path):
    return json.loads(gzip.decompress(path.read_bytes()))


def states(path):
    with gzip.open(path, "rt") as stream:
        return {tick: {node[0]: node for node in rows} for tick, rows in map(json.loads, stream)}


def verify(directory, baseline, csv_path):
    for line in (directory / "SHA256SUMS").read_text().splitlines():
        sha, name = line.split()
        with (directory / name).open("rb") as stream:
            assert hashlib.file_digest(stream, "sha256").hexdigest() == sha
    original = states(baseline / "states.jsonl.gz")
    start = json.loads((baseline / "birth22565.json").read_text())["payload"]
    first = json.loads((baseline / "start.json").read_text())["payload"]
    initial_events = events(baseline / "events.json.gz")
    arms = []
    summary = []
    rows_before, rows_at = {}, {}
    for arm in ("fact", "withdraw"):
        path = directory / arm
        s = states(path / "states.jsonl.gz")
        log = events(path / "events.json.gz")
        with (path / "attempts.jsonl").open() as stream:
            for tick in range(22566, 23056):
                assert json.loads(next(stream)) == ["attempt", tick]
                assert json.loads(next(stream)) == ["done", tick]
            assert not stream.read()
        assert list(s) == list(range(22566, 23056))
        assert all(s[t] == original[t] for t in range(22566, 22671))
        if arm == "fact":
            assert all(row == original[tick] for tick, row in s.items())
            offset = dict(start["pool_state"]["items"])
            base = dict(first["pool_state"]["items"])
            for name, old in initial_events.items():
                i = len(offset[name]["items"]) - len(base[name]["items"])
                assert log[name] == old[i:i + len(log[name])], name
        receipt = [971, 22671, 6, 11, 61, 1, 0,
                   "7406a165a87c60e005556415afd9799556a0b4d2a4a3fefdef23d83879b544d5"]
        assert log["role_withdrawals"] == ([receipt] if arm == "withdraw" else [])
        assert s[22671][6][3][61] == (1 if arm == "withdraw" else 0)
        rows_before[arm] = s[22670][6]
        rows_at[arm] = s[22671][6]
        traces = {(x["tick"], x["uid"]): x for x in log["trace"]}
        births = [e[:5] for e in log["events"] if e[0] == "BIRTH" and e[2] == 6]
        allocations = [e[:4] + [traces[e[1], 6]["pc"]] for e in log["events"]
                       if e[0] == "ALLOC" and e[2] == 6]
        verified = [x for x in log["copy_checks"] if x["writer"] == 6
                    and x["writer"] != x["recipient"] and x["actual_read"]]
        pairs = sorted({(x["source"]["pc"], x["pc"]) for x in verified})
        row = dict(arm=arm, actual_allocations=len(allocations), verified_transfers=len(verified),
                   verified_addresses=len({e["ptr"] for e in verified}), births=len(births),
                   source_consumer_sites=pairs, vetoes=len(log["role_withdrawals"]))
        summary.append(row)
        arms.append(dict(**row, allocation_events=allocations, birth_events=births,
                         pending_child=s[23055][6][9]))
    assert rows_before["fact"] == rows_before["withdraw"]
    with csv_path.open("w", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=tuple(summary[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(summary)
    return dict(attempt_pairs=980, gate_phase_pc=11, gate_ordinal=971,
                first_difference=22671, actual_gate_vetoes=1, arms=arms)


if __name__ == "__main__":
    print(json.dumps(verify(*(Path(arg).resolve() for arg in sys.argv[1:])), sort_keys=True))
