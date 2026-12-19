"""Verify matched continuation and reconstruct actual content transfers."""

import csv
import gzip
import hashlib
import json
from pathlib import Path
import sys


def events(path):
    return json.loads(gzip.decompress(path.read_bytes()))


def verify(directory, baseline, csv_path):
    for row in (directory / "SHA256SUMS").read_text().splitlines():
        expected, name = row.split()
        with (directory / name).open("rb") as stream:
            assert hashlib.file_digest(stream, "sha256").hexdigest() == expected, name
    count = 0
    with (directory / "attempts.jsonl").open() as stream:
        for arm in ("control", "full"):
            for tick in range(33812, 43340):
                count += 1
                for event in ("attempt", "done"):
                    assert json.loads(next(stream)) == [event, arm, tick, count]
        assert count == 19056 and not stream.read()
    assert (directory / "start.json").read_bytes() == (baseline / "start.json").read_bytes()
    control = events(directory / "control-events.json.gz")
    assert control == events(baseline / "coverage-events.json.gz")
    assert gzip.decompress((directory / "control-states.jsonl.gz").read_bytes()) == gzip.decompress(
        (baseline / "coverage-states.jsonl.gz").read_bytes()
    )

    output = []
    for arm in ("control", "full"):
        log = events(directory / f"{arm}-events.json.gz")
        with gzip.open(directory / f"{arm}-states.jsonl.gz", "rt") as stream:
            states = {tick: {node[0]: node for node in rows}
                      for tick, rows in map(json.loads, stream)}
        source = None
        content = set()
        records = []
        for record in log["trace"]:
            if record["uid"] != 2:
                continue
            tick, pointer = record["tick"], record["ptr"]
            if record["op"] == 1:
                source = tick, pointer, states[tick][2][8]
            elif record["op"] == 6:
                source = None
            elif (record["op"] == 2 and record["arg"] % 2 == 0 and record["child"] == 4
                  and pointer < 48 and source is not None and source[1:] == (pointer, record["reg"])
                  and 4 in states[tick] and states[tick][4][3][pointer] == record["reg"]):
                assert source[0] < tick
                content.add(pointer)
                records.append((tick, pointer))
        program = {check["ptr"] for check in log["copy_checks"]
                   if check["actual_read"] and check["writer"] == 2 and check["recipient"] == 4
                   and check["ptr"] >= 48}
        births = [event[:5] for event in log["events"]
                  if event[0] == "BIRTH" and event[2:4] == [2, 4]]
        fills = [(tick, sum(cell is not None for cell in row[4][3]))
                 for tick, row in states.items() if 4 in row]
        output.append(dict(arm=arm, verified_program=len(program), verified_content=len(content),
                           content_dispatches=len(records), peak_filled=max(fill for _, fill in fills),
                           first_full=next((tick for tick, fill in fills if fill == 92), None),
                           births=births))
    with csv_path.open("w", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=tuple(output[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(output)
    return dict(attempt_pairs=count, control_matching_ledgers=len(control), arms=output)


if __name__ == "__main__":
    print(json.dumps(verify(*(Path(arg) for arg in sys.argv[1:])), sort_keys=True))
