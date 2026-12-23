#!/usr/bin/env python3
"""Q-GAP13-2a fixed-archive finite future-functional partition (A, corrected prereg)."""
import collections
import gzip
import hashlib
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "bases/U1-R/src"))
from u1r import World, transition as tr, state as st  # noqa: E402
from u1r.observe import observe_history  # noqa: E402

G1 = ROOT / "artifacts/U1_R_G1/world.jsonl.gz"
FORMATION = ROOT / "artifacts/U1_R_UNIFIED/formation_integration_world.jsonl.gz"
EXPECTED = {
    "G1": "4b938e583df5334783964badc241ccb0b234dada79842f7012c4936964fab04c",
    "formation": "8c4f34afa8188087a519b03521f256d0229e9aa2889fbd1e4c39eb4d4656e2db",
}
PROBES = (65, 66, 67, 19990, 19993, 20320, 22909, 30028, 65281, 65292, 1114112, 128512)


def load_g1():
    rows = [json.loads(x) for x in gzip.decompress(G1.read_bytes()).splitlines()]
    groups = collections.defaultdict(list)
    for r in rows:
        groups[(r["segment"], r["profile"], r["source_boundary"])].append(r)
    return groups


def load_formation():
    rows = [json.loads(x) for x in gzip.decompress(FORMATION.read_bytes()).splitlines()]
    groups = collections.defaultdict(list)
    for r in rows:
        groups[(r["label"], *r["key"])].append(r["event"])
    return groups


def root(rs):
    a = rs[0]
    w = World.from_base(st.World(a["profile"], tuple(map(tuple, a["history"])),
                                  a["tick"], tuple(r["token"] for r in rs)))
    if w.digest() != a["before"]:
        raise AssertionError("root digest")
    return w


def state_key(law, w):
    b = w.base
    return (law, b.profile, b.rows, w.history, b.tick, b.credit)


def rows_key(law, w):
    return (law, w.base.profile, w.base.rows)


def material_cells_key(law, w):
    return (law, w.base.profile, tuple(tuple(r[st.M:st.BORN]) for r in w.base.rows))


def state_id(law, w):
    return hashlib.sha256(st.enc({
        "law": law,
        "profile": w.base.profile,
        "rows": w.base.rows,
        "history": w.history,
        "tick": w.base.tick,
        "credit": w.base.credit,
    })).hexdigest()


def run_step(w, trial):
    after, *trace = tr.evolve_history(w, formation_trial=trial)
    event = observe_history(w, after, trace)
    return after, event


def observation_bytes(w, law, token):
    b = w.base
    probe = World(st.World(b.profile, b.rows, b.tick, (token,), 0, b.credit), w.history)
    after, event = run_step(probe, law != "G1")
    obs = {k: v for k, v in event.items() if k != "before"}
    return st.enc(obs)


def step_native(w, law, token):
    b = w.base
    probe = World(st.World(b.profile, b.rows, b.tick, (token,), 0, b.credit), w.history)
    after, event = run_step(probe, law != "G1")
    obs = {k: v for k, v in event.items() if k != "before"}
    return after, event, hashlib.sha256(st.enc(obs)).hexdigest()


def collect_states():
    out = {}
    occurrences = 0
    replay_ok = 0
    windows = 0
    for law, groups, trial in [("G1", load_g1(), False), ("formation", load_formation(), True)]:
        for key, rs in groups.items():
            windows += 1
            w = root(rs)
            out.setdefault(state_key(law, w), (law, w))
            occurrences += 1
            for ref in rs:
                after, event = run_step(w, trial)
                if after.digest() != ref["after"]:
                    raise AssertionError(("replay after mismatch", law, key, ref["tick"]))
                replay_ok += 1
                w = after
                out.setdefault(state_key(law, w), (law, w))
                occurrences += 1
    return out, occurrences, replay_ok, windows


def negative_controls(rep):
    law, w = rep
    b = w.base
    # invalid material value
    bad = [list(r) for r in b.rows]
    bad[0][st.M] = 9
    try:
        st.World(b.profile, tuple(map(tuple, bad)), b.tick, (65,), 0, b.credit)
    except ValueError:
        pass
    else:
        raise AssertionError("invalid material accepted")
    for tok in (-1, 0xD800):
        try:
            st.World(b.profile, b.rows, b.tick, (tok,), 0, b.credit)
        except ValueError:
            pass
        else:
            raise AssertionError(("invalid token accepted", tok))
    if not st.valid_token(0x110000):
        raise AssertionError("ABSENT not valid")
    return {"invalid_material_rejected": True, "invalid_tokens_rejected": True, "absent_valid": True}


def main(out_path):
    for name, path in (("G1", G1), ("formation", FORMATION)):
        if hashlib.sha256(path.read_bytes()).hexdigest() != EXPECTED[name]:
            raise SystemExit(f"{name} input hash mismatch")
    if len(PROBES) != 12 or len(set(PROBES)) != 12 or not all(st.valid_token(x) for x in PROBES):
        raise AssertionError("probe set invalid")
    states, occurrences, replay_ok, windows = collect_states()
    sig_to_states = collections.defaultdict(list)
    state_info = {}
    for key, (law, w) in states.items():
        active = any(r[st.S] in (2, 3) for r in w.base.rows)
        digests = []
        production = False
        for tok in PROBES:
            _, event, digest = step_native(w, law, tok)
            digests.append(digest)
            if event["firstfill"] or event["relation_changes"]:
                production = True
        category = "INACTIVE" if not active else ("ACTIVE_PRODUCTION" if production else "ACTIVE_NO_PRODUCTION")
        sig = (law, tuple(digests))
        sig_to_states[sig].append((key, category, rows_key(law, w), material_cells_key(law, w), state_id(law, w)))
        state_info[key] = {"law": law, "category": category, "active": active, "production": production}
    classes = []
    for sig, members in sig_to_states.items():
        cat_counts = collections.Counter(c for _, c, _, _, _ in members)
        row_sigs = {m for _, _, m, _, _ in members}
        mat_sigs = {m for _, _, _, m, _ in members}
        item = {
            "law": sig[0],
            "size": len(members),
            "distinct_rows_signatures": len(row_sigs),
            "distinct_material_cells_signatures": len(mat_sigs),
            "categories": dict(sorted(cat_counts.items())),
            "non_singleton": len(members) > 1,
            "rows_signature_different": len(row_sigs) > 1,
            "material_cells_different": len(mat_sigs) > 1,
        }
        if len(members) > 1:
            member_records = []
            raw_ok = True
            first_key = members[0][0]
            _, first_w = states[first_key]
            for k, c, _, _, sid in members:
                _, w = states[k]
                member_records.append({
                    "state_id": sid,
                    "category": c,
                    "credit": w.base.credit,
                    "tick": w.base.tick,
                })
                for tok in PROBES:
                    raw_ok = raw_ok and (observation_bytes(w, sig[0], tok) == observation_bytes(first_w, sig[0], tok))
            # compare state fields across members
            keys = [k for k, *_ in members]
            fields = {
                "profile": len({states[k][1].base.profile for k in keys}) > 1,
                "rows": len({states[k][1].base.rows for k in keys}) > 1,
                "history": len({states[k][1].history for k in keys}) > 1,
                "tick": len({states[k][1].base.tick for k in keys}) > 1,
                "credit": len({states[k][1].base.credit for k in keys}) > 1,
            }
            item["members"] = member_records
            item["differing_state_key_fields"] = sorted(k for k, v in fields.items() if v)
            item["observation_raw_bytes_equal"] = raw_ok
        classes.append(item)
    summary_by_law = {}
    for law in ("G1", "formation"):
        state_cats = collections.Counter(v["category"] for v in state_info.values() if v["law"] == law)
        law_classes = [c for c in classes if c["law"] == law]
        summary_by_law[law] = {
            "states": sum(state_cats.values()),
            "state_categories": dict(sorted(state_cats.items())),
            "classes": len(law_classes),
            "non_singleton_classes": sum(c["non_singleton"] for c in law_classes),
            "rows_signature_different_classes": sum(c["rows_signature_different"] for c in law_classes),
            "material_cells_different_classes": sum(c["material_cells_different"] for c in law_classes),
            "classes_with_active_production": sum(1 for c in law_classes if c["categories"].get("ACTIVE_PRODUCTION", 0) > 0),
            "class_size_histogram": dict(sorted(collections.Counter(c["size"] for c in law_classes).items())),
        }
    # representative negative controls (one per law)
    reps = {}
    for law in ("G1", "formation"):
        for k, v in states.items():
            if v[0] == law:
                reps[law] = v
                break
    neg = {law: negative_controls(reps[law]) for law in reps}
    result = {
        "schema": "gap13-partition-q2a-v2",
        "inputs": EXPECTED,
        "probes": list(PROBES),
        "state_occurrences": occurrences,
        "windows": windows,
        "replay_exact": replay_ok,
        "unique_states": len(states),
        "unique_states_by_law": dict(collections.Counter(v[0] for v in states.values())),
        "classes": len(classes),
        "summary_by_law": summary_by_law,
        "class_details": classes,
        "negative_controls": neg,
        "boundary": "Fixed 12-probe one-step COMPLETE-STATE observation partition on fixed archive endpoints, separate G1/formation laws; this includes state identity and is NOT a functional-equivalence or future-closure result."
    }
    pathlib.Path(out_path).write_text(json.dumps(result, sort_keys=True, indent=2) + "\n")
    print(json.dumps({k: v for k, v in result.items() if k != "class_details"}, sort_keys=True, indent=2))


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("usage: verify_partition.py OUT_JSON")
    main(sys.argv[1])
