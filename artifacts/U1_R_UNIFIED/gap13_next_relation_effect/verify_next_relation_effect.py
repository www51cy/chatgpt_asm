#!/usr/bin/env python3
"""Q-GAP13-4 fixed-archive control: does relation composition at t change
next-step relation formation/activation at t+1 under the same archived input?

For each window event t (not last), replay actual history; construct a
counterfactual post-t state with the same profile/tick/tape/cursor/credit and
history=pre_rel (same as actual) but base rows=pre_rel (removing all writes
accepted at t), then apply the same archived next token and native law.
Compare next native event relation sets and production fields. Fixed archive
only; no natural/new machine run; bounded single-step control.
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
from u1r import transition as tr, state as st  # noqa: E402
from u1r.observe import observe_history  # noqa: E402
import verify_structural_trial as vst  # noqa: E402
G1 = ROOT / "artifacts/U1_R_G1/world.jsonl.gz"
FORMATION = ROOT / "artifacts/U1_R_UNIFIED/formation_integration_world.jsonl.gz"
EXPECTED = {"G1": "4b938e583df5334783964badc241ccb0b234dada79842f7012c4936964fab04c",
            "formation": "8c4f34afa8188087a519b03521f256d0229e9aa2889fbd1e4c39eb4d4656e2db"}


def load_g1():
    rows = [json.loads(x) for x in gzip.decompress(G1.read_bytes()).splitlines()]
    d = collections.defaultdict(list)
    for r in rows:
        d[(r["segment"], r["profile"], r["source_boundary"])].append(r)
    return d


def relation_set(items):
    return frozenset(json.dumps({k: x[k] for k in ("actor", "address", "kind", "reads", "word", "writes")},
                                sort_keys=True, separators=(",", ":")) for x in items)


def check_replay_event(ev, ref):
    for f in ("status", "firstfill", "relation_changes", "allocation", "seal", "released"):
        if st.enc(ev[f]) != st.enc(ref[f]):
            raise AssertionError(("archive event mismatch", ref["tick"], f))
    for f in ("offered", "activated", "accepted"):
        if relation_set(ev[f]) != relation_set(ref[f]):
            raise AssertionError(("archive relation mismatch", ref["tick"], f))


def scan(label, groups, trial):
    stats = collections.Counter()
    stats["control_error"] = 0
    changed = []
    firstfill_witnesses = []
    control_errors = []
    for window_key, rs in groups.items():
        stats["windows"] += 1
        w = vst.root(rs)
        events = []
        states = []
        for ref in rs:
            after, *tail = tr.evolve_history(w, formation_trial=trial)
            if after.digest() != ref["after"]:
                raise AssertionError(("replay after mismatch", label, window_key, ref["tick"]))
            ev = observe_history(w, after, tail)
            check_replay_event(ev, ref)
            events.append(ev)
            states.append((w, after))
            w = after
        for idx in range(len(rs) - 1):
            stats["adjacent_pairs"] += 1
            w0, after = states[idx]
            actual = events[idx + 1]
            X = tuple(tuple(r) for r in events[idx]["pre_rel"])
            b = after.base
            try:
                cf_base = st.World(b.profile, X, b.tick, b.tape, b.cursor, b.credit)
                cfw = st.HistoryWorld(cf_base, X)
                after_cf, *tail_cf = tr.evolve_history(cfw, formation_trial=trial)
                cf = observe_history(cfw, after_cf, tail_cf)
            except Exception as exc:  # record control failure explicitly
                stats["control_error"] += 1
                control_errors.append({"window_key": list(window_key), "tick": events[idx + 1]["tick"],
                                       "error": type(exc).__name__ + ": " + str(exc)})
                continue
            diffs = {}
            for field in ("offered", "activated", "accepted"):
                sa, sc = relation_set(actual[field]), relation_set(cf[field])
                if sa != sc:
                    stats[field + "_changed"] += 1
                    diffs[field] = {"actual": len(sa), "control": len(sc),
                                    "only_actual": len(sa - sc), "only_control": len(sc - sa)}
            for field in ("status", "firstfill", "relation_changes", "allocation", "seal", "released"):
                if st.enc(actual[field]) != st.enc(cf[field]):
                    stats[field + "_changed"] += 1
                    diffs[field] = {"actual": actual[field], "control": cf[field]}
            if diffs:
                record = {"window_key": list(window_key), "tick": actual["tick"],
                          "actual_before": actual["before"], "control_before": cfw.digest(),
                          "control_fields": sorted(diffs), "diffs": diffs}
                changed.append(record)
                if "firstfill" in diffs:
                    prev = events[idx]
                    firstfill_witnesses.append({
                        "label": label,
                        "window_key": list(window_key),
                        "previous_tick": prev["tick"],
                        "next_tick": actual["tick"],
                        "actual_before": actual["before"],
                        "control_before": cfw.digest(),
                        "previous_accepted": prev["accepted"],
                        "previous_relation_changes": prev["relation_changes"],
                        "next_actual_firstfill": actual["firstfill"],
                        "next_control_firstfill": cf["firstfill"],
                        "control_fields": sorted(diffs),
                        "diffs": diffs,
                    })
    return dict(stats), changed, firstfill_witnesses, control_errors


def main(out):
    g1_sha = hashlib.sha256(G1.read_bytes()).hexdigest()
    f_sha = hashlib.sha256(FORMATION.read_bytes()).hexdigest()
    if g1_sha != EXPECTED["G1"] or f_sha != EXPECTED["formation"]:
        raise SystemExit("input SHA mismatch")
    g1, _, _ = vst.archive("G1")
    formation, _, _ = vst.formation_groups()
    g_stats, g_changed, g_ff, g_err = scan("G1", g1, False)
    f_stats, f_changed, f_ff, f_err = scan("formation", formation, True)
    total = collections.Counter()
    total.update(g_stats); total.update(f_stats)
    if total.get("control_error", 0) != 0:
        raise SystemExit(f"control_error nonzero: {g_err + f_err}")
    result = {
        "schema": "gap13-next-relation-effect-v2",
        "inputs": {"G1_gzip_sha256": g1_sha, "formation_gzip_sha256": f_sha},
        "G1": g_stats,
        "formation": f_stats,
        "total": dict(total),
        "outcome": "PRIOR_COMPOSITION_RESULT_CHANGES_NEXT_RELATION_SETS" if total.get("offered_changed", 0) or total.get("activated_changed", 0) else "NO_NEXT_RELATION_SET_CHANGE",
        "changed_events": g_changed + f_changed,
        "firstfill_witnesses": g_ff + f_ff,
        "control_errors": g_err + f_err,
        "control_error": total.get("control_error", 0),
        "boundary": ("Fixed G1/formation archives only; same archived token and native law; counterfactual strips accepted relation writes at t while preserving history=X and other post-t fields. "
                     "Shows prior result is a condition for next relation derivation/activation; not persistent organization, not C1, not natural/new-machine evidence."),
    }
    pathlib.Path(out).write_text(json.dumps(result, sort_keys=True, indent=2) + "\n")
    print(json.dumps({k: v for k, v in result.items() if k != "changed_events"}, sort_keys=True, indent=2))


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("usage: verify_next_relation_effect.py OUT_JSON")
    main(sys.argv[1])
