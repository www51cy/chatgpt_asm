#!/usr/bin/env python3
"""Q-GAP13-4b: fixed-archive decomposition of next-relation changes into
availability/structure vs read/write value-only changes.

For each adjacent event pair t -> t+1 in frozen G1/formation windows, compare
the actual t+1 event with the fixed control that removes t's relation-composition
writes (same history=X/profile/tick/tape/cursor/credit), using the same archived
token and law. No new natural/machine run; fixed-archive counterfactual only.
"""
if not __debug__:
    raise RuntimeError("acceptance requires enabled assertions; do not use -O")
import collections
import gzip
import hashlib
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "bases/U1-R/src"))
sys.path.insert(0, str(ROOT / "bases/U1-R/tests"))
import u1r  # noqa: E402
from u1r import state as st, transition as tr  # noqa: E402
from u1r.observe import observe_history  # noqa: E402
import verify_structural_trial as vst  # noqa: E402

G1 = ROOT / "artifacts/U1_R_G1/world.jsonl.gz"
FORMATION = ROOT / "artifacts/U1_R_UNIFIED/formation_integration_world.jsonl.gz"
EXPECTED = {
    "G1": "4b938e583df5334783964badc241ccb0b234dada79842f7012c4936964fab04c",
    "formation": "8c4f34afa8188087a519b03521f256d0229e9aa2889fbd1e4c39eb4d4656e2db",
}


def load_g1():
    rows = [json.loads(x) for x in gzip.decompress(G1.read_bytes()).splitlines()]
    d = collections.defaultdict(list)
    for r in rows:
        d[(r["segment"], r["profile"], r["source_boundary"])].append(r)
    return d


def full_rel(d):
    return json.dumps({k: d[k] for k in ("actor", "address", "kind", "reads", "word", "writes")},
                      sort_keys=True, separators=(",", ":"))


def struct_rel(d):
    return (d["actor"], d["address"], d["kind"], tuple(d["word"]),
            tuple(k for k, _ in d["reads"]), tuple(k for k, _ in d["writes"]))


def slotword_rel(d):
    return (d["actor"], d["address"], d["kind"], tuple(d["word"]))


def compare_field(actual, control):
    fa, fc = {full_rel(x) for x in actual}, {full_rel(x) for x in control}
    sa, sc = {struct_rel(x) for x in actual}, {struct_rel(x) for x in control}
    wa, wc = {slotword_rel(x) for x in actual}, {slotword_rel(x) for x in control}
    return {
        "full_changed": fa != fc,
        "struct_changed": sa != sc,
        "slotword_changed": wa != wc,
        "value_only_changed": (fa != fc) and (sa == sc),
        "only_actual_full": len(fa - fc),
        "only_control_full": len(fc - fa),
        "only_actual_struct": len(sa - sc),
        "only_control_struct": len(sc - sa),
    }


def scan(label, groups, trial):
    stats = collections.Counter()
    examples = []
    structural_examples = []
    for key, rs in groups.items():
        w = vst.root(rs)
        events = []
        states = []
        for ref in rs:
            after, *tail = tr.evolve_history(w, formation_trial=trial)
            if after.digest() != ref["after"]:
                raise AssertionError(("replay mismatch", label, ref["tick"]))
            ev = observe_history(w, after, tail)
            events.append(ev); states.append(after); w = after
        for idx in range(len(rs) - 1):
            actual = events[idx + 1]
            X = tuple(tuple(r) for r in events[idx]["pre_rel"])
            b = states[idx].base
            cf_base = st.World(b.profile, X, b.tick, b.tape, b.cursor, b.credit)
            cfw = st.HistoryWorld(cf_base, X)
            try:
                after_cf, *tail_cf = tr.evolve_history(cfw, formation_trial=trial)
                cf = observe_history(cfw, after_cf, tail_cf)
            except Exception as exc:
                stats["control_error"] += 1
                continue
            stats["adjacent_pairs"] += 1
            for field in ("offered", "activated", "accepted"):
                c = compare_field(actual[field], cf[field])
                if c["full_changed"]:
                    stats[field + "_full_changed"] += 1
                    if c["struct_changed"]:
                        stats[field + "_struct_changed"] += 1
                    if c["value_only_changed"]:
                        stats[field + "_value_only_changed"] += 1
                    if c["slotword_changed"]:
                        stats[field + "_slotword_changed"] += 1
                    rec = {"label": label, "window_key": list(key), "tick": actual["tick"],
                           "field": field, **c}
                    if len(examples) < 8:
                        examples.append(rec)
                    if c["struct_changed"] and len(structural_examples) < 12:
                        structural_examples.append(rec)
    return dict(stats), examples, structural_examples


def main(out):
    for name, path in (("G1", G1), ("formation", FORMATION)):
        if hashlib.sha256(path.read_bytes()).hexdigest() != EXPECTED[name]:
            raise SystemExit(name + " input hash mismatch")
    g1, _, _ = vst.archive("G1")
    f, _, _ = vst.formation_groups()
    sg, eg, seg = scan("G1", g1, False)
    sf, ef, sef = scan("formation", f, True)
    total = collections.Counter()
    total.update(sg); total.update(sf)
    if total.get("control_error", 0):
        raise SystemExit("control error")
    result = {
        "schema": "gap13-relation-layers-v1",
        "inputs": EXPECTED,
        "G1": sg,
        "formation": sf,
        "total": dict(total),
        "examples": eg + ef,
        "structural_examples": seg + sef,
        "outcome": "LAYERS_MEASURED",
        "boundary": "Fixed archives only; exact vs structural/slotword vs value-only relation changes between actual and all-writes-stripped next-event control; no Functional/F/S equivalence or new mechanism claim; A exploratory pending independent D.",
    }
    pathlib.Path(out).write_text(json.dumps(result, sort_keys=True, indent=2) + "\n")
    print(json.dumps(result, sort_keys=True, indent=2))


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("usage: verify_relation_change_layers.py OUT_JSON")
    main(sys.argv[1])
