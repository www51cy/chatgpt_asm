#!/usr/bin/env python3
"""Q-GAP13-6 fixed-archive CSV statistical view builder.

Purpose: turn frozen G1/formation event archives into flat CSV tables for
statistical pattern discovery (relation-kind frequency, acceptance, read/write
key reuse across later events). Fixed archives only; zero new machine/natural
runs; CSV are derived analysis views, not authority or runtime physics.
"""
if not __debug__:
    raise RuntimeError("acceptance requires enabled assertions; do not use -O")
import collections
import csv
import gzip
import hashlib
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "bases/U1-R/tests"))
import verify_structural_trial as vst  # noqa: E402

G1 = ROOT / "artifacts/U1_R_G1/world.jsonl.gz"
FORMATION = ROOT / "artifacts/U1_R_UNIFIED/formation_integration_world.jsonl.gz"
EXPECTED = {
    "G1": "4b938e583df5334783964badc241ccb0b234dada79842f7012c4936964fab04c",
    "formation": "8c4f34afa8188087a519b03521f256d0229e9aa2889fbd1e4c39eb4d4656e2db",
}


def relation_key(d):
    return json.dumps({k: d[k] for k in ("actor", "address", "kind", "reads", "word", "writes")},
                      sort_keys=True, separators=(",", ":"))


def key_str(items):
    return ";".join(f"{tuple(k)[0]}:{tuple(k)[1]}" for k in items)


def build():
    g1, _, _ = vst.archive("G1")
    formation, _, _ = vst.formation_groups()
    event_rows = []
    relation_rows = []
    windows_meta = []
    for law, groups, trial in (("G1", g1, False), ("formation", formation, True)):
        for key, rs in groups.items():
            window = "|".join(map(str, key))
            windows_meta.append({"law": law, "window": window, "tick_first": rs[0]["tick"],
                                 "tick_last": rs[-1]["tick"], "events": len(rs)})
            # Track accepted write keys per tick for later same-window read-key revisit
            accepted_by_tick = []
            for idx, e in enumerate(rs):
                tick = e["tick"]
                ev = {"law": law, "window": window, "tick": tick, "profile": e["profile"],
                      "status": e["status"], "active_count": len(e["active"]),
                      "occupied_count": len(e["occupied"]), "offered": len(e["offered"]),
                      "activated": len(e["activated"]), "accepted": len(e["accepted"]),
                      "conflict": len(e["conflict"]), "firstfill": len(e["firstfill"]),
                      "relation_changes": len(e["relation_changes"]),
                      "allocation": len(e["allocation"]), "seal": len(e["seal"]),
                      "released": len(e["released"]), **{"cost": e.get("cost"),
                      "base_cost": e.get("base_cost"), "compare_cost": e.get("compare_cost")}}
                event_rows.append(ev)
                roles = {}
                for role in ("offered", "activated", "accepted"):
                    for d in e[role]:
                        rk = relation_key(d)
                        if rk not in roles:
                            roles[rk] = {"law": law, "window": window, "tick": tick, "profile": e["profile"],
                                         "actor": d["actor"], "address": d["address"], "kind": d["kind"],
                                         "word": "".join(map(str, d["word"])),
                                         "read_count": len(d["reads"]), "write_count": len(d["writes"]),
                                         "read_keys": key_str([k for k, _ in d["reads"]]),
                                         "write_keys": key_str([k for k, _ in d["writes"]]),
                                         "offered": 0, "activated": 0, "accepted": 0}
                        roles[rk][role] = 1
                for d in roles.values():
                    relation_rows.append(d)
                accepted_by_tick.append((tick, {tuple(k) for r in e["accepted"] for k, _ in r["writes"]}))
            # same-window later offered read-key revisits of accepted write keys
            for i, (tick, wkeys) in enumerate(accepted_by_tick):
                if not wkeys:
                    continue
                first = None; count = 0
                for j in range(i + 1, len(rs)):
                    next_keys = {tuple(k) for r in rs[j]["offered"] for k, _ in r["reads"]}
                    if wkeys & next_keys:
                        count += 1
                        if first is None:
                            first = (rs[j]["tick"], len(wkeys & next_keys))
                if count:
                    event_rows[-len(rs)+i]["later_offered_read_revisit_links"] = count
                    event_rows[-len(rs)+i]["first_later_read_revisit_tick"] = first[0]
                    event_rows[-len(rs)+i]["first_later_read_revisit_gap"] = first[0] - tick
                    event_rows[-len(rs)+i]["first_later_read_revisit_overlap"] = first[1]
                else:
                    event_rows[-len(rs)+i]["later_offered_read_revisit_links"] = 0
                    event_rows[-len(rs)+i]["first_later_read_revisit_tick"] = ""
                    event_rows[-len(rs)+i]["first_later_read_revisit_gap"] = ""
                    event_rows[-len(rs)+i]["first_later_read_revisit_overlap"] = ""
    return event_rows, relation_rows, windows_meta


def main(outdir):
    for name, path in (("G1", G1), ("formation", FORMATION)):
        if hashlib.sha256(path.read_bytes()).hexdigest() != EXPECTED[name]:
            raise SystemExit(name + " hash mismatch")
    events, rels, windows = build()
    out = pathlib.Path(outdir)
    out.mkdir(parents=True, exist_ok=True)
    # fill missing revisit fields for events not looped? all event rows built within window loop; ensure
    for r in events:
        for k in ("later_offered_read_revisit_links", "first_later_read_revisit_tick",
                  "first_later_read_revisit_gap", "first_later_read_revisit_overlap"):
            r.setdefault(k, "")
    ecols = ["law", "window", "tick", "profile", "status", "active_count", "occupied_count",
             "offered", "activated", "accepted", "conflict", "firstfill", "relation_changes",
             "allocation", "seal", "released", "cost", "base_cost", "compare_cost",
             "later_offered_read_revisit_links", "first_later_read_revisit_tick",
             "first_later_read_revisit_gap", "first_later_read_revisit_overlap"]
    rcols = ["law", "window", "tick", "profile", "actor", "address", "kind", "word",
             "read_count", "write_count", "read_keys", "write_keys", "offered", "activated", "accepted"]
    with (out / "event_features.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=ecols); w.writeheader(); w.writerows(events)
    with (out / "relation_features.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=rcols); w.writeheader(); w.writerows(rels)
    # summary statistics
    kind_counts = collections.Counter()
    kind_accepted = collections.Counter()
    kind_offered = collections.Counter()
    kind_activated = collections.Counter()
    kind_by_law = collections.defaultdict(collections.Counter)
    prof = collections.Counter()
    by_law = collections.Counter()
    for r in rels:
        kind_counts[r["kind"]] += 1
        kind_offered[r["kind"]] += r["offered"]
        kind_activated[r["kind"]] += r["activated"]
        kind_accepted[r["kind"]] += r["accepted"]
        prof[r["profile"]] += 1
        by_law[r["law"]] += 1
        kb = kind_by_law[(r["law"], r["kind"])]
        kb["rows"] += 1; kb["offered"] += r["offered"]; kb["activated"] += r["activated"]; kb["accepted"] += r["accepted"]
    # event-level summaries
    total_events = len(events)
    accepted_events = sum(1 for e in events if e["accepted"] > 0)
    firstfill_events = sum(1 for e in events if e["firstfill"] > 0)
    relation_change_events = sum(1 for e in events if e["relation_changes"] > 0)
    later_revisit_events = sum(1 for e in events if e["later_offered_read_revisit_links"] not in ("", 0))
    summary = {
        "schema": "gap13-statistical-discovery-v1",
        "inputs": EXPECTED,
        "windows": len(windows),
        "events": total_events,
        "relation_rows": len(rels),
        "events_by_law": dict(collections.Counter(e["law"] for e in events)),
        "events_by_law_profile": {f"{law}:{profile}": sum(1 for e in events if e["law"] == law and e["profile"] == profile)
                                  for law in ("G1", "formation") for profile in ("compat", "unified")},
        "profiles": dict(prof),
        "relation_kinds": {
            "rows": dict(kind_counts),
            "offered_membership": dict(kind_offered),
            "activated_membership": dict(kind_activated),
            "accepted_membership": dict(kind_accepted),
            "by_law": {f"{law}:{kind}": dict(v) for (law, kind), v in sorted(kind_by_law.items())},
        },
        "event_summary": {
            "accepted_gt0": accepted_events,
            "firstfill_gt0": firstfill_events,
            "relation_changes_gt0": relation_change_events,
            "later_offered_read_revisit_links_gt0": later_revisit_events,
            "total_later_offered_read_revisit_links": sum(
                e["later_offered_read_revisit_links"] for e in events
                if isinstance(e["later_offered_read_revisit_links"], int)),
            "accepted_gt0_by_law": {law: sum(1 for e in events if e["law"] == law and e["accepted"] > 0) for law in ("G1", "formation")},
            "firstfill_gt0_by_law": {law: sum(1 for e in events if e["law"] == law and e["firstfill"] > 0) for law in ("G1", "formation")},
            "revisit_gt0_by_law": {law: sum(1 for e in events if e["law"] == law and e["later_offered_read_revisit_links"] not in ("", 0)) for law in ("G1", "formation")},
            "revisit_links_by_law": {law: sum(e["later_offered_read_revisit_links"] for e in events if e["law"] == law and isinstance(e["later_offered_read_revisit_links"], int)) for law in ("G1", "formation")},
            "accepted_count_histogram": dict(sorted(collections.Counter(e["accepted"] for e in events).items())),
        },
        "boundary": ("Derived CSV analysis views from fixed archives only; no runtime physics, no causal attribution, no new machine/natural run. "
                     "relation rows are per event/role union; revisit links are read-key overlap with later offered relations in same window, not value lineage or functional consumption."),
    }
    (out / "summary.json").write_text(json.dumps(summary, sort_keys=True, indent=2) + "\n")
    print(json.dumps(summary, sort_keys=True, indent=2))


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("usage: build_csv_views.py OUTDIR")
    main(sys.argv[1])
