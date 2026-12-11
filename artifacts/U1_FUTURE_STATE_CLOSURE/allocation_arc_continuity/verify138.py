"""Reconcile the archived arm states, actual events and source receipts without a step."""

import csv
from collections import Counter
import gzip
import hashlib
import json
from pathlib import Path
import sys

from incremental_checkpoint import apply_delta

P = Path(__file__).resolve().parent
OUT = P / "run138"


def compressed_json(path):
    with gzip.open(path, "rt") as stream:
        return json.load(stream)


def snapshots(path):
    with gzip.open(path, "rt") as stream:
        return dict(map(json.loads, stream))


def check_arm(name):
    folder = OUT / name
    states = snapshots(folder / "states.jsonl.gz")
    events = compressed_json(folder / "events.json.gz")
    assert list(states) == list(range(22566, 26246))
    with (folder / "attempts.jsonl").open() as ledger:
        for tick in states:
            assert json.loads(next(ledger)) == ["attempt", tick]
            assert json.loads(next(ledger)) == ["done", tick]
        assert not ledger.read()
    return states, events, json.loads((folder / "start.json").read_text())["payload"]


def summarize(states, log):
    by_tick = {(event["tick"], event["uid"]): event for event in log["trace"]}
    allocations = [{"tick": x[1], "uid": x[2], "child": x[3],
                    "pc": by_tick[x[1], x[2]]["pc"]}
                   for x in log["events"] if x[0] == "ALLOC"]
    births = [{"tick": x[1], "uid": x[2], "child": x[3]} for x in log["events"] if x[0] == "BIRTH"]
    for birth in births:
        source_rows = [e for e in log["copy_checks"] if e["writer"] == birth["uid"]
                       and e["recipient"] == birth["child"] and e["tick"] <= birth["tick"]]
        final = {event["ptr"]: event for event in source_rows if event["ptr"] >= 48}
        mem = next(row[3] for row in states[birth["tick"]] if row[0] == birth["child"])
        birth["verified_program_cells"] = sum(
            event["actual_read"] and event["source"]["ptr"] == address
            and event["source"]["value"] == mem[address] for address, event in final.items()
        )
        by_ports = Counter((e["source"]["pc"], e["pc"], e["actual_read"])
                           for e in source_rows if e["ptr"] >= 48)
        birth["program_checks_by_ports"] = [[*key, count] for key, count in sorted(by_ports.items())]
        birth["seal_pc"] = by_tick[birth["tick"], birth["uid"]]["pc"]
    checks = [e for e in log["copy_checks"]
              if e["writer"] == 7 and e["recipient"] != 7 and e["actual_read"]
              and e["ptr"] == e["source"]["ptr"]]
    return dict(allocations=allocations, births=births, uid8_next_pc6_opcode_writes=[
        {key: event[key] for key in ("tick", "address", "old", "new", "state_sha256")}
        for event in log["generic_writes"]
        if event["uid"] == 8 and event["address"] in (72, 73) and event["changed"]
        and any(a["uid"] == 8 and a["pc"] == 6 and event["tick"] <= a["tick"] for a in allocations)
    ], uid8_waiting=[e for e in log["organization_events"] if e["uid"] == 8], uid7_waiting=[
        e for e in log["organization_events"] if e["uid"] == 7
    ], uid7_verified_count=len(checks), uid7_program_cells=sorted({e["ptr"] for e in checks if e["ptr"] >= 48}),
                uid7_first_verified=checks[0] if checks else None,
                arc_vetoes=log.get("arc_continuity_events", []),
                terminal=[[n[0], n[5], sum(x is not None for x in n[3])] for n in states[26245]])


def verify():
    for line in (OUT / "SHA256SUMS").read_text().splitlines():
        sha, name = line.split()
        with (OUT / name).open("rb") as stream:
            assert hashlib.file_digest(stream, "sha256").hexdigest() == sha, name
    factual, f_log, start = check_arm("control")
    observed, o_log, alternate = check_arm("arc")
    for row in json.loads((OUT / "start-delta.json").read_text()):
        start = apply_delta(start, row)
    assert start == alternate
    reference = P.parent / "recombined_allocation_carry/run137/carry"
    assert factual == snapshots(reference / "states.jsonl.gz")
    assert f_log == compressed_json(reference / "events.json.gz")
    assert (OUT / "control/end.json").read_bytes() == (reference / "end.json").read_bytes()
    first_diff = next((t for t in factual if factual[t] != observed[t]), None)
    if first_diff is not None:
        first_block = o_log["arc_continuity_events"][0]
        assert first_block["tick"] == first_diff
        a = {n[0]: n[3] for n in factual[first_diff]}
        b = {n[0]: n[3] for n in observed[first_diff]}
        assert a.keys() == b.keys()
        changed = [(uid, i, x, y) for uid in a for i, (x, y) in enumerate(zip(a[uid], b[uid])) if x != y]
        assert (first_block["uid"], first_block["address"], first_block["new"], first_block["old"]) in changed
    else:
        changed = []
    summaries = dict(control=summarize(factual, f_log), arc=summarize(observed, o_log))
    with Path(sys.argv[1]).open("w", newline="") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(("arm", "uid7_wait_grants", "uid7_routes", "uid7_allocations", "uid7_verifications",
                         "uid7_distinct_program_cells", "uid7_births"))
        for arm, info in summaries.items():
            writer.writerow((arm, sum(e["kind"] == "grant" for e in info["uid7_waiting"]),
                             sum(e["kind"] == "route" for e in info["uid7_waiting"]),
                             sum(e["uid"] == 7 for e in info["allocations"]), info["uid7_verified_count"],
                             len(info["uid7_program_cells"]), sum(e["uid"] == 7 for e in info["births"])))
    print(json.dumps(dict(completed_steps=2 * len(factual), first_diff=first_diff,
                          first_diff_cells=changed, arms=summaries), sort_keys=True))


if __name__ == "__main__":
    verify()
