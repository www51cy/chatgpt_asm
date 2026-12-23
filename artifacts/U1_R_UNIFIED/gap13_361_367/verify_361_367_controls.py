#!/usr/bin/env python3
"""Q-GAP13-4a: fixed-archive continuous counterfactual controls on the
formation 361..367 candidate window.

Starting from the archived window root, run the frozen native formation law
for the fixed archived token sequence. In each non-actual arm, after each
native transition strip only the specified state-effect writes before
continuing the next fixed token; compare first-fill/relations along the
resulting arm. This is a fixed-archive counterfactual intervention on stored
state effects, not a natural/new-machine run.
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

TARGET_TICKS = (361, 362, 363, 364, 365, 366, 367)
EXPECTED_FORMATION_SHA256 = "8c4f34afa8188087a519b03521f256d0229e9aa2889fbd1e4c39eb4d4656e2db"
WINDOWS = {
    "compat": ("holdout", "store/writer/segments/000000005985-000000006256.jsonl.gz", "compat", 6137),
    "unified": ("holdout", "store/writer/segments/000000005985-000000006256.jsonl.gz", "unified", 6137),
}
# Field classes for this fixed window: P0=2 pointer; R0=4 supply register;
# M..M+91=9..100 material cells. Exclude only declared class writes.
MAT_FIELDS = frozenset(range(st.M, st.M + 92))


def relation_set(items):
    return frozenset(json.dumps({k: x[k] for k in ("actor", "address", "kind", "reads", "word", "writes")},
                                sort_keys=True, separators=(",", ":")) for x in items)


def load_window(profile):
    groups, _, _ = vst.formation_groups()
    key = WINDOWS[profile]
    if key not in groups:
        raise KeyError(key)
    rs = groups[key]
    if tuple(r["tick"] for r in rs) != TARGET_TICKS:
        raise AssertionError(("tick sequence", profile))
    return key, rs


def strip_after(w, arm):
    after, *tail = tr.evolve_history(w, formation_trial=True)
    trace = tail[0]
    X = trace.pre_rel
    if arm == "actual":
        return after, observe_history(w, after, tail)
    if arm == "strip_all":
        rows = X
    else:
        excluded = set()
        if arm == "strip_pointer":
            excluded.add(st.P0)
        elif arm == "strip_supply":
            excluded.add(st.R0)
        elif arm == "strip_material":
            excluded.update(MAT_FIELDS)
        elif arm == "strip_combo":
            excluded.add(st.P0); excluded.add(st.R0); excluded.update(MAT_FIELDS)
        else:
            raise ValueError(arm)
        writes = {}
        for rel in trace.accepted:
            for key, value in rel.writes:
                if key[1] not in excluded:
                    writes[key] = value
        rows = st.patch(X, writes)
    base = st.World(after.base.profile, rows, after.base.tick, after.base.tape,
                    after.base.cursor, after.base.credit)
    custom = u1r.World(base, X)
    ev = observe_history(w, custom, tail)
    return custom, ev


def run_arm(root, rs, arm):
    w = root
    rows = []
    for ref in rs:
        after, ev = strip_after(w, arm)
        if arm == "actual":
            if after.digest() != ref["after"] or ev["before"] != ref["before"] or ev["after"] != ref["after"]:
                raise AssertionError(("actual state digest mismatch", ref["tick"]))
            for field in ("status", "firstfill", "relation_changes", "allocation", "seal", "released"):
                if st.enc(ev[field]) != st.enc(ref[field]):
                    raise AssertionError(("actual event mismatch", ref["tick"], field))
            for field in ("offered", "activated", "accepted"):
                if relation_set(ev[field]) != relation_set(ref[field]):
                    raise AssertionError(("actual relation mismatch", ref["tick"], field))
        rows.append({
            "tick": ev["tick"],
            "before": ev["before"],
            "after": ev["after"],
            "firstfill": ev["firstfill"],
            "accepted": len(ev["accepted"]),
            "status": ev["status"],
            "relation_changes": len(ev["relation_changes"]),
            "firstfill_diff_from_actual": None,  # filled in main
        })
        w = after
    return rows


def main(out, profile="compat"):
    key, rs = load_window(profile)
    root = vst.root(rs)
    input_path = ROOT / "artifacts/U1_R_UNIFIED/formation_integration_world.jsonl.gz"
    input_sha = hashlib.sha256(input_path.read_bytes()).hexdigest()
    if input_sha != EXPECTED_FORMATION_SHA256:
        raise SystemExit("formation archive SHA256 mismatch")
    arms = ("actual", "strip_pointer", "strip_supply", "strip_material", "strip_combo", "strip_all")
    data = {arm: run_arm(root, rs, arm) for arm in arms}
    # Verify actual replay matches archived fields and record differences.
    for i, ref in enumerate(rs):
        row = data["actual"][i]
        if st.enc(row["firstfill"]) != st.enc(ref["firstfill"]) or row["status"] != ref["status"]:
            raise AssertionError(("actual arm mismatch", ref["tick"]))
    actual_ff = {x["tick"]: x["firstfill"] for x in data["actual"]}
    for arm in arms:
        for row in data[arm]:
            row["firstfill_diff_from_actual"] = row["firstfill"] != actual_ff[row["tick"]]
    result = {
        "schema": "gap13-361-367-controls-v1",
        "input_gzip_sha256": input_sha,
        "window_root_digest": root.digest(),
        "window_key": list(key),
        "ticks": list(TARGET_TICKS),
        "input_event_file": "artifacts/U1_R_UNIFIED/formation_integration_world.jsonl.gz",
        "arms": data,
        "summary": {
            "actual_firstfill": {str(t): next(x["firstfill"] for x in data["actual"] if x["tick"] == t) for t in TARGET_TICKS},
            "arms_with_any_firstfill": {arm: any(x["firstfill"] for x in data[arm]) for arm in arms},
            "arms_with_same_nonempty_count_as_actual": {
                arm: sum(bool(x["firstfill"]) for x in data[arm]) == sum(bool(x["firstfill"]) for x in data["actual"])
                for arm in arms
            },
            "combo_equals_all_observed_summary": data["strip_combo"] == data["strip_all"],
            "combo_equals_all_scope": "observed 7-tick summary rows only; not full state or function equivalence",
        },
        "record_scope": "mixed_counterfactual_observation: accepted/status from native pre-strip transition; firstfill/relation_changes from custom stripped rows; no full Q/status re-evaluation",
        "boundary": ("Fixed formation holdout window only; archived token sequence and frozen formation law; interventions strip declared state-effect writes after each native transition. "
                     "Material-strip no-firstfill is definitional negative control; combo/all equality is observed-summary equality only. "
                     "Shows local component effects in this window, not new mechanism/combination novelty, old capability preservation, recursion or natural evidence."),
    }
    pathlib.Path(out).write_text(json.dumps(result, sort_keys=True, indent=2) + "\n")
    print(json.dumps({"window_key": list(key), "summary": result["summary"]}, sort_keys=True, indent=2))


if __name__ == "__main__":
    if len(sys.argv) not in (2, 3):
        raise SystemExit("usage: verify_361_367_controls.py OUT_JSON [compat|unified]")
    main(sys.argv[1], sys.argv[2] if len(sys.argv) == 3 else "compat")
