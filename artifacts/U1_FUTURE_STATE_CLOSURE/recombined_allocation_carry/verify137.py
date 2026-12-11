"""Reconcile actual allocator transfer and descendant use in the fixed comparison."""

import csv
import gzip
import hashlib
import json
from pathlib import Path
import sys

from incremental_checkpoint import apply_delta


def events(path):
    return json.loads(gzip.decompress(path.read_bytes()))


def states(path):
    with gzip.open(path, "rt") as stream:
        return {tick: {node[0]: node for node in rows}
                for tick, rows in map(json.loads, stream)}


def verify(directory, baseline, csv_path):
    for line in (directory / "SHA256SUMS").read_text().splitlines():
        sha, name = line.split()
        with (directory / name).open("rb") as stream:
            assert hashlib.file_digest(stream, "sha256").hexdigest() == sha, name
    start, treated = (json.loads((directory / arm / "start.json").read_text())["payload"]
                      for arm in ("control", "carry"))
    for row in json.loads((directory / "start-delta.json").read_text()):
        start = apply_delta(start, row)
    assert start == treated
    reference = states(baseline / "states.jsonl.gz")
    ledger = events(baseline / "events.json.gz")
    start = json.loads((baseline / "birth22565.json").read_text())["payload"]
    first = json.loads((baseline / "start.json").read_text())["payload"]
    source_start, source_first = (dict(c["pool_state"]["items"]) for c in (start, first))

    out = []
    difference = None
    for arm in ("control", "carry"):
        path = directory / arm
        checkpoint = json.loads((path / "end.json").read_text())["payload"]
        capacity = dict(checkpoint["pool_state"]["items"])["capacity"]
        s = states(path / "states.jsonl.gz")
        log = events(path / "events.json.gz")
        assert list(s) == list(range(22566, 26246))
        with (path / "attempts.jsonl").open() as stream:
            for tick in s:
                assert json.loads(next(stream)) == ["attempt", tick]
                assert json.loads(next(stream)) == ["done", tick]
            assert not stream.read()
        if arm == "control":
            assert all(ns == reference[tick] for tick, ns in s.items())
            for key, rows in log.items():
                offset = len(source_start[key]["items"]) - len(source_first[key]["items"])
                assert rows == ledger[key][offset:], key
        else:
            difference = next((tick for tick, ns in s.items() if ns != reference[tick]), None)

        cohort = [e[:5] for e in log["events"] if e[0] == "BIRTH"]
        new = next((e for e in cohort if e[2:4] == [6, 7]), None)
        program = s[new[1]][7][3][60:62] if new else []
        verified = [x for x in log["copy_checks"] if x["writer"] == 6 and
                    x["recipient"] == 7 and x["actual_read"] and (new is None or x["tick"] <= new[1])]
        final = {x["ptr"]: x for x in verified}
        handoffs = [{"cell": i, "tick": final[i]["tick"], "value": final[i]["source"]["value"]}
                    for i in (60, 61) if i in final]
        if new:
            assert all(q["value"] == s[new[1]][7][3][q["cell"]] for q in handoffs)
        trace = {(x["tick"], x["uid"]): x for x in log["trace"]}
        attempts = [x for x in log["trace"] if x["uid"] == 7 and x["op"] == 0]
        denials = {x["tick"]: x["occupancy"] for x in log["resource_events"]
                   if x["uid"] == 7 and not x["events"] and x["occupancy"] >= capacity}
        first_open = next((t for t, ns in s.items() if new and t >= new[1]
                           and len(ns) < capacity), None)
        first_loss = next((x for x in log["generic_writes"]
                           if program == [0, 0] and x["uid"] == 7 and x["address"] in (60, 61)
                           and x["old"] == 0 and x["new"] != 0), None)
        if first_loss:
            cell, tick = first_loss["address"], first_loss["tick"]
            assert s[tick - 1][7][3][cell] == 0 and s[tick][7][3][cell] == first_loss["new"]
        if new and first_open:
            assert len(s[first_open - 1]) >= capacity
        allocations = [e[:4] + [trace[e[1], 7]["pc"]] for e in log["events"]
                       if e[0] == "ALLOC" and e[2] == 7]
        validations = [e for e in log["copy_checks"] if e["writer"] == 7 and
                       e["recipient"] != 7 and e["actual_read"]]
        guards = log.get("allocator_carry_events", [])
        out.append(dict(arm=arm, births=cohort, uid7_birth_opcode=program,
                        allocator_opcode_sources=handoffs, verified_addresses=len(final),
                        capacity=capacity, uid7_allocator_attempts=[
                            {"tick": x["tick"], "pc": x["pc"], "full_occupancy": denials.get(x["tick"])}
                            for x in attempts],
                        uid7_first_allocator_loss=first_loss["tick"] if first_loss else None,
                        first_post_birth_open_state=first_open,
                        uid7_opcode_at_first_open=s[first_open][7][3][60:62]
                        if first_open and 7 in s[first_open] else None,
                        uid7_actual_allocations=allocations, uid7_actual_validations=len(validations),
                        uid7_births=[e for e in cohort if e[2] == 7], guarded_events=guards,
                        terminal=[[row[0], row[5], sum(x is not None for x in row[3])]
                                  for row in s[26245].values()]))
    with csv_path.open("w", newline="") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(("arm", "uid7_birth_opcode", "verified_addresses", "uid7_alloc_attempts",
                         "first_post_birth_open_state", "uid7_opcode_at_first_open",
                         "descendant_allocations", "descendant_validations", "descendant_births"))
        for row in out:
            writer.writerow((row["arm"], row["uid7_birth_opcode"], row["verified_addresses"],
                             len(row["uid7_allocator_attempts"]), row["first_post_birth_open_state"],
                             row["uid7_opcode_at_first_open"],
                             len(row["uid7_actual_allocations"]), row["uid7_actual_validations"],
                             len(row["uid7_births"])))
    return dict(attempt_pairs=7360, first_node_difference=difference, arms=out)


if __name__ == "__main__":
    print(json.dumps(verify(*(Path(arg).resolve() for arg in sys.argv[1:])), sort_keys=True))
