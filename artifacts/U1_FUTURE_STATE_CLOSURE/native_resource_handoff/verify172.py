"""Verify release, allocation, actual consumption and production separately."""

import csv
import json
from collections import Counter, defaultdict
from pathlib import Path
import sys

from engineering.candidates.u1_effective_source_inheritance import effective_source_address
from run172 import OUT, assert_restore, load, ns, prepare
from verify_run163 import frames, summarize, validate_files
from verify168 import production
from verify165 import material_at_birth


def verify(destination):
    spec, control, old, projection, start, opening, fresh = prepare()
    assert start == load(OUT / "start.json.gz")
    assert projection == json.loads((OUT / "preflight.json").read_text())
    checks = validate_files(OUT)
    final = assert_restore(load(OUT / "end.json.gz"), fresh)
    status = json.loads((OUT / "status.json").read_text())
    states = frames(OUT, 0, status["last"])
    assert len(states) == status["done"] <= spec["max_steps"]
    assert final._next_tick == status["last"] + 1 and ns(final) == states[status["last"]]
    if status["last"] < spec["end"]:
        assert not any(node.live for node in final.nodes.values())
    events = load(OUT / "events.json.gz")
    offsets = {key: len(rows) for key, rows in vars(opening).items() if isinstance(rows, list)}
    assert set(events) == set(offsets)
    for key, offset in offsets.items():
        assert json.loads(json.dumps(getattr(final, key)[offset:])) == events[key], key
    counts = Counter(r["tick"] for key in ("trace", "flow_events") for r in events[key])
    assert max(counts.values()) == status["peak_slots"] <= final.capacity
    assert max(map(len, states.values())) <= final.capacity

    handoff = events["native_handoff_events"]
    active = [r for r in handoff if r["kind"] in ("retain", "redirect")]
    first = active[0]["tick"] if active else len(states)
    assert all(states[t] == control[t] for t in range(first))
    by_slot = defaultdict(list)
    for row in events["trace"]:
        by_slot[row["uid"], row["tick"]].append(row)
    requests = [r for r in handoff if r["kind"] == "request"]
    for request in requests:
        assert {k: v for k, v in request.items() if k != "kind"} in events["refusal_events"]
        assert any((r["op"], r["pc"]) == (0, request["pc"])
                   for r in by_slot[request["uid"], request["tick"]])
    born = [r for r in events["events"] if r[0] == "BIRTH"]
    releases = []
    for release in (r for r in handoff if r["kind"] == "release"):
        parent, tick, child = (release[k] for k in ("parent", "tick", "uid"))
        assert ["RECLAIM", tick, parent] in events["events"]
        assert any((r["op"], r["child"]) == (5, child) for r in by_slot[parent, tick])
        assert parent not in {row[0] for row in states[tick]}
        if release["contribution"]:
            previous = release["contribution"]
            assert previous in by_slot[parent, previous["tick"]]
            assert (previous["child"], previous["op"], previous["arg"]) == (child, 2, 0)
        releases.append(dict(**release, end_occupancy=len(states[tick]),
                             native_halt=next(r for r in by_slot[parent, tick] if r["op"] == 5)))
    downstream = []
    with destination.with_suffix(".csv").open("w", newline="") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(("parent", "child", "tick", "source_tick", "source_op", "source_address",
                         "value", "destination", "stride"))
        for alloc in (r for r in handoff if r["kind"] == "allocation"):
            uid, child, tick = (alloc[k] for k in ("uid", "child", "tick"))
            assert ["ALLOC", tick, uid, child] in events["events"]
            assert any(row["op"] == 0 for row in by_slot[uid, tick])
            pair = uid, child
            for write in (r for r in events["delivery_events"]
                          if r["kind"] == "advance" and tuple(r["pair"]) == pair):
                source = write["source"]
                address = effective_source_address(dict(writer=uid, source=source), final.trace)
                assert address is not None
                assert any((r["op"], r["arg"], r["child"], r["ptr"], r["reg"]) ==
                           (2, 0, child, write["address"], source["value"])
                           for r in by_slot[uid, write["tick"]])
                writer.writerow((uid, child, write["tick"], source["tick"], source["op"], address,
                                 source["value"], write["address"], write["stride"]))
            births = [b for b in born if tuple(b[2:4]) == pair]
            downstream.append(dict(alloc=alloc, native=summarize(events, pair, tick),
                                   production=production(events, states, pair),
                                   birth_material=[material_at_birth(b, states, final) for b in births]))
    contributions = []
    for claim in (r for r in handoff if r["kind"] == "eligible"):
        birth = claim["tick"]
        pair = claim["parent"], claim["uid"]

        def direct(ledger):
            return [r for r in ledger["trace"] if (r["uid"], r["child"], r["op"], r["arg"]) ==
                    (*pair, 2, 0) and r["tick"] > birth]

        had = direct(old)
        have = direct(events)
        contributions.append(dict(pair=pair, control=len(had), candidate=len(have), exact=had == have))
    output = dict(steps=len(states), raw_checks=checks, peak_slots=max(counts.values()),
                  first_intervention=first if active else None, identical_prefix=first,
                  first_state_difference=next((t for t in states if states[t] != control[t]), None),
                  baseline_births_preserved=all(r in born for r in old["events"] if r[0] == "BIRTH"),
                  births=[r[:5] for r in born], baseline=projection, requests=requests,
                  interventions=active, releases=releases, downstream=downstream,
                  previous_contributions=contributions)
    destination.write_text(json.dumps(output, sort_keys=True, indent=2) + "\n")


if __name__ == "__main__":
    assert __debug__
    verify(Path(sys.argv[1]))
