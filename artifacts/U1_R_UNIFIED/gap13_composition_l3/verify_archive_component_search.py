#!/usr/bin/env python3
"""Q-GAP13-3a fixed-archive concrete component search.

Only frozen G1 and formation archives; components are the actual archived
activated-relation sets belonging to the two actor slots in an event.
Combination r is the frozen atomic _compose_derived (with same permit for
formation). Effects use K (changed fields with values) and Y (firstfill,
allocation, seal, released); D is composition status. No new machine/natural
run. This is a bounded search, not a proof of non-existence of all possible
organization definitions.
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
from u1r import transition as tr, state as st  # noqa: E402
from u1r.relations import Rel, _compose_derived  # noqa: E402
import verify_structural_trial as vst  # noqa: E402

G1 = ROOT / "artifacts/U1_R_G1/world.jsonl.gz"
FORMATION = ROOT / "artifacts/U1_R_UNIFIED/formation_integration_world.jsonl.gz"
EXPECTED = {
    "G1": "4b938e583df5334783964badc241ccb0b234dada79842f7012c4936964fab04c",
    "formation": "8c4f34afa8188087a519b03521f256d0229e9aa2889fbd1e4c39eb4d4656e2db",
}


def rel_from_dict(d):
    return Rel(d["actor"], d["address"], tuple(d["word"]), d["kind"],
               tuple((tuple(k), v) for k, v in d["reads"]),
               tuple((tuple(k), v) for k, v in d["writes"]))


def outcome(X, rows, status):
    K = set()
    for j in range(st.C):
        for k in range(102):
            if rows[j][k] != X[j][k]:
                K.add((j, k, rows[j][k]))
    Y = set()
    for j in range(st.C):
        if X[j][st.S] == 1 and rows[j][st.E] == X[j][st.E] and rows[j][st.S] != 0:
            for k in range(92):
                if X[j][st.M + k] == st.HOLE and rows[j][st.M + k] != st.HOLE:
                    Y.add(("firstfill", j, k, rows[j][st.M + k]))
        if X[j][st.S] == 0 and rows[j][st.S] != 0:
            Y.add(("allocation", j))
        if X[j][st.S] == 1 and rows[j][st.S] == 2 and rows[j][st.E] == X[j][st.E]:
            Y.add(("seal", j))
        if X[j][st.S] != 0 and rows[j][st.S] == 0:
            Y.add(("released", j))
    return K, Y, status


def scan(label, groups, trial, stats, loss_witnesses):
    for _k in ("windows", "events", "multi_actor_events", "pair_checked",
               "pair_status_differs_both", "pair_joint_only_k", "pair_joint_only_y",
               "pair_joint_only_any", "pair_preserves_both_singles", "pair_loses_some_single",
               "pair_joint_only_candidates"):
        stats.setdefault(_k, 0)
    for key, rs in groups.items():
        stats["windows"] += 1
        w = vst.root(rs)
        for ref in rs:
            stats["events"] += 1
            assert w.digest() == ref["before"]
            X = tuple(tuple(r) for r in ref["pre_rel"])
            O = tuple(rel_from_dict(d) for d in ref.get("activated", []))
            actors = sorted({r.actor for r in O})
            if trial:
                rows_phys, token, active, occ, after_input, releases, gates = tr.physical(w.base)
                assert rows_phys == X
                permit = lambda r: tr._formation_permit(w, X, after_input, gates, r)
            else:
                permit = None

            def comp(S):
                rows, accepted, conflict, status = _compose_derived(
                    X, tuple(S), ref["tick"], permit=permit)
                K, Y, D = outcome(X, rows, status)
                return (K, Y, D), rows, accepted, conflict

            if len(actors) >= 2:
                stats["multi_actor_events"] += 1
                if len(actors) != 2:
                    raise AssertionError((label, ref["tick"], actors))
                a, b = actors
                OA = tuple(r for r in O if r.actor == a)
                OB = tuple(r for r in O if r.actor == b)
                outA, rowsA, accA, confA = comp(OA)
                outB, rowsB, accB, confB = comp(OB)
                outAB, rowsAB, accAB, confAB = comp(O)
                # Full archived event must match the native two-actor composition.
                actual_changes = {(item[0][0], item[0][1], item[2])
                                  for item in ref.get("relation_changes", [])}
                actual_y = set()
                for x in ref.get("firstfill", []):
                    actual_y.add(("firstfill", x[0], x[1], x[2]))
                for j in ref.get("allocation", []):
                    actual_y.add(("allocation", j))
                for j in ref.get("seal", []):
                    actual_y.add(("seal", j))
                for j in ref.get("released", []):
                    actual_y.add(("released", j))
                if outAB[0] != actual_changes or outAB[1] != actual_y or outAB[2] != ref["status"]:
                    raise AssertionError((label, ref["tick"], "actual outcome mismatch"))
                stats["pair_checked"] += 1
                if outAB[2] != outA[2] and outAB[2] != outB[2]:
                    stats["pair_status_differs_both"] += 1
                onlyK = outAB[0] - outA[0] - outB[0]
                onlyY = outAB[1] - outA[1] - outB[1]
                stats["pair_joint_only_k"] += len(onlyK)
                stats["pair_joint_only_y"] += len(onlyY)
                if onlyK or onlyY:
                    stats["pair_joint_only_any"] += 1
                    stats["pair_joint_only_candidates"] += 1
                effectsA = outA[0] | outA[1]
                effectsB = outB[0] | outB[1]
                effectsAB = outAB[0] | outAB[1]
                if effectsA <= effectsAB and effectsB <= effectsAB:
                    stats["pair_preserves_both_singles"] += 1
                else:
                    stats["pair_loses_some_single"] += 1
                    missing = (effectsA | effectsB) - effectsAB
                    loss_witnesses.append({
                        "label": label,
                        "window_key": list(key),
                        "tick": ref["tick"],
                        "actors": [a, b],
                        "status_single": [outA[2], outB[2]],
                        "status_pair": outAB[2],
                        "missing_effects": sorted([list(x) for x in missing], key=lambda x: json.dumps(x, sort_keys=True)),
                        "single_A_effects": sorted([list(x) for x in effectsA], key=lambda x: json.dumps(x, sort_keys=True)),
                        "single_B_effects": sorted([list(x) for x in effectsB], key=lambda x: json.dumps(x, sort_keys=True)),
                        "pair_effects": sorted([list(x) for x in effectsAB], key=lambda x: json.dumps(x, sort_keys=True)),
                        "conflict_pair": [list(x) for x in confAB],
                        "accepted_pair": [[r.actor, r.address, r.kind] for r in accAB],
                    })
            if trial:
                after, *trace = tr.evolve_history(w, formation_trial=True)
            else:
                after, *trace = tr.evolve_history(w, formation_trial=False)
            assert after.digest() == ref["after"]
            w = after


def main(out):
    g1_sha = hashlib.sha256(G1.read_bytes()).hexdigest()
    f_sha = hashlib.sha256(FORMATION.read_bytes()).hexdigest()
    assert g1_sha == EXPECTED["G1"] and f_sha == EXPECTED["formation"]
    g, _, _ = vst.archive("G1")
    f, _, _ = vst.formation_groups()
    s_g = collections.Counter()
    s_f = collections.Counter()
    loss_witnesses = []
    scan("G1", g, False, s_g, loss_witnesses)
    scan("formation", f, True, s_f, loss_witnesses)
    s_g = dict(s_g); s_f = dict(s_f)
    total = collections.Counter()
    total.update(s_g); total.update(s_f)
    result = {
        "schema": "gap13-composition-search-q3a-v1",
        "inputs": {"G1_gzip_sha256": g1_sha, "formation_gzip_sha256": f_sha},
        "G1": s_g,
        "formation": s_f,
        "total": dict(total),
        "outcome": "NO_JOINT_ONLY_K_Y_ELEMENT_ELEMENTWISE_ONLY" if total["pair_joint_only_any"] == 0 else "ELEMENTWISE_CANDIDATES_FOUND",
        "functional_c1_tested": False,
        "loss_witnesses": loss_witnesses,
        "boundary": ("Fixed G1/formation archives only; per-actor activated relation sets as components; "
                     "native _compose_derived as r; K=changed fields, Y=firstfill/allocation/seal/released, D=status. "
                     "No persistent component identity exists in archive schema; no new machine/natural run; "
                     "elementwise K/Y absence does not test C1 overall functional novelty; negative does not rule out other definitions or future versioned candidates."),
    }
    pathlib.Path(out).write_text(json.dumps(result, sort_keys=True, indent=2) + "\n")
    print(json.dumps(result, sort_keys=True, indent=2))


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("usage: verify_archive_component_search.py OUT_JSON")
    main(sys.argv[1])
