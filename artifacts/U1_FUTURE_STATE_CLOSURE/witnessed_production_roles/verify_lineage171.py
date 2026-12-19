"""Verify consecutive relation use and the next resource boundary from raw data."""

import csv
import json
from pathlib import Path
import sys

from run171 import OUT, load
from verify_run163 import frames, summarize


def verify(destination):
    events = load(OUT / "events.json.gz")
    status = json.loads((OUT / "status.json").read_text())
    states = frames(OUT, 0, status["last"])
    births = {r[3]: r for r in events["events"] if r[0] == "BIRTH"}
    grants = {r["uid"]: r for r in events["delivery_events"] if r["kind"] == "grant"}
    evidence = []
    with destination.with_suffix(".csv").open("w", newline="") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(("parent", "child", "alloc_tick", "first_use", "advances", "used_stride",
                         "birth_tick", "new_stride", "new_source", "new_destination"))
        for contract in (r for r in events["production_role_events"] if r["kind"] == "contract"):
            child = contract["pair"][1]
            if child not in births:
                continue
            chain = []
            cursor = child
            while cursor in births and cursor in grants:
                birth = births[cursor]
                pair = birth[2:4]
                alloc, = [r for r in events["events"] if r[0] == "ALLOC" and r[2:4] == pair]
                advances = [e for e in events["delivery_events"] if e["kind"] == "advance"
                            and e["pair"] == pair and alloc[1] <= e["tick"] <= birth[1]]
                stride = grants[pair[0]]["stride"] if advances else None
                assert all(e["stride"] == stride and grants[pair[0]]["tick"] < e["tick"] for e in advances)
                summary = summarize(events, tuple(pair), alloc[1])
                grant, = summary["successor_grant"]
                assert grant == grants[cursor]
                chain.append([*pair, alloc[1], advances[0]["tick"] if advances else None,
                              len(advances), stride, birth[1], grant["stride"],
                              grant["source"], grant["destination"]])
                cursor = pair[0]
            writer.writerows(reversed(chain))

            born = births[child][1]
            refusals = [r for r in events["refusal_events"] if r["uid"] == child and r["tick"] > born]
            by_time = {r["tick"]: r for r in refusals}
            slots = [r for r in events["trace"] if r["uid"] == child and r["tick"] > born]
            resident_ids = {tuple(r[0] for r in rows) for t, rows in states.items() if t >= born}
            observed_roles = {role: [r["tick"] for r in slots
                                     if r["op"] == op and r["pc"] == contract["roles"][role][1]]
                              for role, op in (("allocate", 0), ("read", 1), ("write", 2), ("seal", 4))}
            for attempt in (r for r in slots if r["op"] == 0 and r["tick"] in by_time):
                refusal = by_time[attempt["tick"]]
                assert refusal["pc"] == attempt["pc"] and len(states[attempt["tick"]]) == refusal["occupancy"]
            alloc = [r for r in events["events"] if r[0] == "ALLOC" and r[2] == child]
            evidence.append(dict(
                child=child, birth=born, natural_relation_chain=list(reversed(chain)),
                occupancy_sets=sorted(resident_ids), allocation_refusals=len(refusals),
                allocation_attempts=sum(r["op"] == 0 for r in slots), allocations=alloc,
                first_attempt=min((r["tick"] for r in slots if r["op"] == 0), default=None),
                role_expression_counts={key: len(rows) for key, rows in observed_roles.items()},
                first_role_expressions={key: min(rows, default=None) for key, rows in observed_roles.items()},
                successor_delivery_uses=sum(r["kind"] == "advance" and r["pair"][0] == child
                                            for r in events["delivery_events"]),
            ))
    destination.write_text(json.dumps(evidence, sort_keys=True, indent=2) + "\n")


if __name__ == "__main__":
    assert __debug__
    verify(Path(sys.argv[1]))
