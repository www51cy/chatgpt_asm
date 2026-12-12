"""§160 v2 zero-step verifier and machine-outcome classifier."""

from collections import Counter
import csv
import gzip
import json
from pathlib import Path
import sys

from checkpoint import restore_checkpoint
from run160 import CUT, END, OUT, SOURCE, exact_snapshot, load, prepare, preceding


def states(path):
    with gzip.open(path, "rt", encoding="utf-8") as stream:
        return dict(map(json.loads, stream))


def verify(csv_path):
    arm = OUT / "candidate"
    for line in (OUT / "SHA256SUMS").read_text().splitlines():
        digest, name = line.split()
        if name in {"attempts.jsonl", "start.json", "end.json"}:
            raw = gzip.decompress((arm / (name + ".gz")).read_bytes())
            actual = preceding.sha256_bytes(raw)
        else:
            actual = preceding.h((OUT if name in {"preflight.json", "start-delta.json"} else arm) / name)
        assert actual == digest, name

    data = states(arm / "states.jsonl.gz")
    assert list(data) == list(range(CUT + 1, END + 1))
    with gzip.open(arm / "attempts.jsonl.gz", "rt", encoding="utf-8") as attempts:
        for tick in data:
            assert json.loads(next(attempts)) == ["attempt", tick]
            assert json.loads(next(attempts)) == ["done", tick]
        assert not attempts.read()

    end = load(arm / "end.json.gz")
    machine, _, _, _ = prepare()
    restore_checkpoint(machine, end)
    assert exact_snapshot(machine, "160-end") == end
    assert preceding.ns(machine) == list(data[END].values())

    events = load(arm / "events.json.gz")
    slots = [row for name in ("trace", "flow_events") for row in events[name]]
    max_slots = max(Counter(row["tick"] for row in slots).values(), default=0)
    assert max_slots <= 3 and max(map(len, data.values())) <= 3

    control = states(SOURCE / "states.jsonl.gz")
    common_ticks = [tick for tick in control if tick in data]
    first_node_difference = next((tick for tick in common_ticks if data[tick] != control[tick]), None)

    succession = [x for x in events.get("capability_succession_events", [])
                  if x.get("kind") == "resource_handoff"]
    receipts = [x for x in events.get("capability_succession_events", [])
                if x.get("kind") == "writer_receipt"]
    expressions = [x for x in events.get("capability_succession_events", [])
                   if x.get("kind") == "writer_expression"]

    handoff = succession[0] if succession else None
    producer = handoff["producer"] if handoff else None
    child = handoff["child"] if handoff else None
    retired = handoff["retired_ancestor"] if handoff else None
    if handoff:
        assert handoff["replayed_alloc"] is False
        assert handoff["occupancy_before"] == 3 and handoff["occupancy_after"] == 2
        assert retired not in handoff["new_ids"] and producer in handoff["new_ids"] and child in handoff["new_ids"]
        assert any(x["uid"] == child and x["producer"] == producer for x in receipts)
        assert any(x["uid"] == child and x["tick"] < handoff["tick"] for x in expressions)

    allocations = []
    grandchild = None
    if handoff:
        allocations = [e for e in events["events"]
                       if e[0] == "ALLOC" and e[2] == child and e[1] > handoff["tick"]]
        if allocations:
            grandchild = allocations[0][3]

    consumption = []
    material = []
    births = []
    grants = []
    writer_regrants = []
    if grandchild is not None:
        consumption = [e for e in events.get("delivery_events", [])
                       if e.get("kind") == "advance" and e.get("pair") == [child, grandchild]]
        material = [e for e in events.get("provenance", [])
                    if e.get("writer") == child and e.get("recipient") == grandchild
                    and e.get("selfwrite") == 0]
        births = [e for e in events["events"]
                  if e[0] == "BIRTH" and e[2:4] == [child, grandchild]]
        grants = [e for e in events.get("delivery_events", [])
                  if e.get("kind") == "grant" and e.get("uid") == grandchild
                  and e.get("producer") == child]
        writer_regrants = [e for e in receipts
                           if e.get("uid") == grandchild and e.get("producer") == child]

    unique_addresses = sorted({e["address"] for e in consumption})
    full_tick = None
    if grandchild is not None:
        for tick, nodes in data.items():
            node = next((n for n in nodes if n[0] == grandchild), None)
            if node is not None and all(v is not None for v in node[3]):
                full_tick = tick
                break

    if not handoff:
        verdict = "NO_RESOURCE_HANDOFF"
    elif not allocations:
        verdict = "RESOURCE_HANDOFF_NO_NATIVE_ALLOCATION"
    elif not consumption:
        verdict = "NATIVE_ALLOCATION_NO_RELATION_CONSUMPTION"
    elif not births:
        verdict = "RELATION_CONSUMPTION_NO_NATIVE_BIRTH"
    elif not grants:
        verdict = "NATIVE_BIRTH_NO_RELATION_REGRANT"
    elif not writer_regrants:
        verdict = "RELATION_REGRANT_NO_WRITER_REGRANT"
    else:
        verdict = "RECURSIVE_PRODUCTION_AND_CAPABILITY_REFORMATION_POSITIVE"

    rows = []
    for key in ("trace", "flow_events"):
        for e in events[key]:
            if handoff and e["tick"] >= handoff["tick"] and (e["uid"] == child or e["uid"] == grandchild):
                rows.append((e["tick"], key, e["uid"], e["pc"], e["op"], e["arg"], e["ptr"], e.get("child", "")))
    rows.sort()
    with csv_path.open("w", newline="") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(("tick", "ledger", "uid", "pc", "op", "arg", "pointer", "child"))
        writer.writerows(rows)

    return dict(
        steps=len(data),
        max_tick_slots=max_slots,
        first_node_difference=first_node_difference,
        resource_handoff=handoff,
        writer_receipts=receipts,
        writer_expressions=expressions,
        native_allocations_after_handoff=allocations,
        grandchild=grandchild,
        relation_consumption_count=len(consumption),
        relation_consumption_unique_addresses=len(unique_addresses),
        relation_consumption_addresses=unique_addresses,
        material_writes=len(material),
        grandchild_first_full=full_tick,
        native_births=births,
        relation_regrants=grants,
        writer_regrants=writer_regrants,
        verdict=verdict,
        boundary=(
            "One engineered fixed v2 candidate on the sealed §159 history. "
            "The direct producer is preserved and only the older faulted ancestor "
            "may retire after dynamic capability handoff. A positive proves bounded "
            "succession in this history, not opening-state generality or autonomous "
            "invention of the meta-law."
        ),
    )


if __name__ == "__main__":
    assert __debug__
    print(json.dumps(verify(Path(sys.argv[1])), sort_keys=True))
