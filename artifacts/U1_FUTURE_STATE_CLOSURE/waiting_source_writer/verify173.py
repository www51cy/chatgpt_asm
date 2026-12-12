"""Reconcile §173 source receipts, productive use and any later generation."""
import csv
import json
from collections import Counter
from pathlib import Path
import sys
from run173 import OUT, load, ns, prepare, assert_restore, frames, validate_files
from verify_run163 import summarize
from verify168 import production
from verify165 import material_at_birth
from engineering.candidates.u1_effective_source_inheritance import effective_source_address


def verify(dest):
    spec, control, old, projection, start, opening, fresh = prepare()
    assert start == load(OUT / "start.json.gz") and validate_files(OUT) == 7
    end = assert_restore(load(OUT / "end.json.gz"), fresh)
    states = frames(OUT, 0, end._next_tick - 1)
    assert ns(end) == states[max(states)]
    assert len(states) == spec["max_steps"] or not any(n.live for n in end.nodes.values())
    events = load(OUT / "events.json.gz")
    offsets = {k: len(v) for k, v in vars(opening).items() if isinstance(v, list)}
    assert set(events) == set(offsets)
    for k, offset in offsets.items():
        assert json.loads(json.dumps(getattr(end, k)[offset:])) == events[k], k
    peak = max(Counter(r["tick"] for k in ("trace", "flow_events") for r in events[k]).values())
    assert peak <= end.capacity and max(map(len, states.values())) <= end.capacity
    blocks = events["waiting_writer_events"]
    first = blocks[0]["tick"] if blocks else len(states)
    assert all(states[t] == control[t] for t in range(first))
    for block in blocks:
        receipt = block["receipt"]
        uid, source = block["uid"], receipt["source"]
        assert effective_source_address(dict(writer=uid, source=source), end.trace) is not None
        assert any((r["uid"], r["tick"], r["pc"], r["op"], r["arg"], r["reg"], r["child"]) ==
                   (uid, receipt["tick"], receipt["writer"], 2, 0, source["value"], -1) for r in events["trace"])
    births = [r for r in events["events"] if r[0] == "BIRTH"]
    old_births = [r for r in old["events"] if r[0] == "BIRTH"]
    handoffs = events["native_handoff_events"]
    transactions = []
    with dest.with_suffix(".csv").open("w", newline="") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(("parent","child","tick","source_tick","source_address","value","destination","stride"))
        for alloc in (r for r in handoffs if r["kind"] == "allocation"):
            pair = (alloc["uid"], alloc["child"])
            assert ["ALLOC", alloc["tick"], *pair] in events["events"]
            uses = [r for r in events["delivery_events"] if r["kind"] == "advance" and tuple(r["pair"]) == pair]
            for r in uses:
                s = r["source"]
                a = effective_source_address(dict(writer=pair[0],source=s), end.trace)
                assert a is not None
                writer.writerow((*pair,r["tick"],s["tick"],a,s["value"],r["address"],r["stride"]))
            transactions.append(dict(pair=pair, production=production(events, states, pair),
                                     lineage=summarize(events,pair,alloc["tick"]),
                                     material=[material_at_birth(b,states,end) for b in births if tuple(b[2:4])==pair]))
    retained_writes = []
    for r in old["native_handoff_events"]:
        if r["kind"] != "eligible":
            continue
        def writes(e):
            return [x for x in e["trace"] if x["uid"]==r["parent"] and x["child"]==r["uid"]
                    and x["tick"]>r["tick"] and (x["op"],x["arg"])==(2,0)]
        a, b = writes(old), writes(events)
        retained_writes.append(dict(prior=len(a), current=len(b), exact=a==b))
    result=dict(steps=len(states),peak_slots=peak,first_effect=first if blocks else None, blocks=blocks,
                original_births_preserved=all(r in births for r in old_births), births=[r[:5] for r in births],
                prior_writes=retained_writes, handoffs=handoffs, transactions=transactions)
    dest.write_text(json.dumps(result,sort_keys=True,indent=2)+"\n")

if __name__ == "__main__":
    assert __debug__
    verify(Path(sys.argv[1]))
