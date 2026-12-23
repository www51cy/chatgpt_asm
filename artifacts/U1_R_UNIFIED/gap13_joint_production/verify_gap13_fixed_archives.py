#!/usr/bin/env python3
"""Q-GAP13-1 fixed-archive check after AUD-01..04 causal-condition amendment.

Scans only the frozen G1 and formation archives. It reconstructs each window
from its archived root, verifies the full actual replay digest, and composes
subsets of the archived activated relation set with the existing frozen
compose semantics. No new natural run and no public physics change.
"""
import collections
import gzip
import hashlib
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "bases/U1-R/src"))
from u1r import World, transition as tr, state as st  # noqa: E402
from u1r.relations import Rel, _compose_derived  # noqa: E402

G1 = ROOT / "artifacts/U1_R_G1/world.jsonl.gz"
FORMATION = ROOT / "artifacts/U1_R_UNIFIED/formation_integration_world.jsonl.gz"

EXPECTED_G1_GZIP_SHA256 = "4b938e583df5334783964badc241ccb0b234dada79842f7012c4936964fab04c"
EXPECTED_FORMATION_GZIP_SHA256 = "8c4f34afa8188087a519b03521f256d0229e9aa2889fbd1e4c39eb4d4656e2db"
EXPECTED_TOTAL = {"windows": 120, "events": 920, "events_with_activated": 239,
                  "events_without_activated": 681, "empty_baseline_nonempty_events": 0,
                  "pair_checks": 11257, "pair_only_events": 0, "pair_only_effects": 0,
                  "pair_only_actual_effects": 0, "full_removal_necessary_effects": 0,
                  "verified_witnesses": 0}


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
    assert w.digest() == a["before"]
    return w


def rel_from_dict(d):
    return Rel(d["actor"], d["address"], tuple(d["word"]), d["kind"],
               tuple((tuple(k), v) for k, v in d["reads"]),
               tuple((tuple(k), v) for k, v in d["writes"]))


def delta_dict(X, rows):
    return {(j, k): rows[j][k] for j in range(len(X)) for k in range(102)
            if rows[j][k] != X[j][k]}


def effects(delta):
    return {(j, k, v) for (j, k), v in delta.items()}


def scan(label, groups, trial, stats):
    for k in ("windows", "events", "events_with_activated", "events_without_activated",
              "empty_baseline_nonempty_events", "pair_checks",
              "pair_only_effects", "pair_only_actual_effects",
              "full_removal_necessary_effects", "verified_witnesses"):
        stats.setdefault(k, 0)
    pair_only_event_ids = set()
    for key, rs in groups.items():
        stats["windows"] += 1
        w = root(rs)
        for ref in rs:
            stats["events"] += 1
            assert w.digest() == ref["before"], (label, key, ref["tick"])
            X = tuple(tuple(row) for row in ref["pre_rel"])
            O = tuple(rel_from_dict(d) for d in ref.get("activated", []))
            if trial:
                rows_phys, token, active, occ, after_input, releases, gates = tr.physical(w.base)
                assert rows_phys == X
                permit = lambda r: tr._formation_permit(w, X, after_input, gates, r)
            else:
                permit = None

            def comp(S):
                rows, accepted, conflict, status = _compose_derived(
                    X, tuple(S), ref["tick"], permit=permit)
                return delta_dict(X, rows), status, accepted, conflict

            actual = {(item[0][0], item[0][1], item[2]) for item in ref.get("relation_changes", [])}
            d_full, _, _, _ = comp(O)
            if effects(d_full) != actual:
                raise AssertionError((label, key, ref["tick"], "actual delta mismatch"))
            if not O:
                stats["events_without_activated"] += 1
            else:
                stats["events_with_activated"] += 1
                d_empty, _, _, _ = comp(())
                empty_eff = effects(d_empty)
                if empty_eff:
                    stats["empty_baseline_nonempty_events"] += 1
                singles = [effects(comp((O[i],))[0]) for i in range(len(O))]
                removals = [effects(comp(O[:i] + O[i + 1:])[0]) for i in range(len(O))]
                for i in range(len(O)):
                    for j in range(i + 1, len(O)):
                        stats["pair_checks"] += 1
                        dp, _, _, _ = comp((O[i], O[j]))
                        pair_only = effects(dp) - singles[i] - singles[j] - empty_eff
                        if pair_only:
                            pair_only_event_ids.add((key, ref["tick"]))
                            stats["pair_only_effects"] += len(pair_only)
                        for e in pair_only:
                            if e not in actual:
                                continue
                            stats["pair_only_actual_effects"] += 1
                            if e not in removals[i] and e not in removals[j]:
                                stats["full_removal_necessary_effects"] += 1
                                # AUD-03: no verified witness until later functional consumption
                                # is simulated under a separately preregistered check.
            after, *_ = tr.evolve_history(w, formation_trial=trial)
            assert after.digest() == ref["after"], (label, key, ref["tick"], "replay mismatch")
            w = after
    stats["pair_only_events"] = len(pair_only_event_ids)


def main(out_path):
    g1_sha = hashlib.sha256(G1.read_bytes()).hexdigest()
    formation_sha = hashlib.sha256(FORMATION.read_bytes()).hexdigest()
    if g1_sha != EXPECTED_G1_GZIP_SHA256 or formation_sha != EXPECTED_FORMATION_GZIP_SHA256:
        raise SystemExit("frozen archive SHA256 pin mismatch")
    stats = {}
    for label, groups, trial in [("G1", load_g1(), False), ("formation", load_formation(), True)]:
        s = collections.Counter()
        scan(label, groups, trial, s)
        stats[label] = dict(s)
    total = collections.Counter()
    for s in stats.values():
        total.update(s)
    if dict(total) != EXPECTED_TOTAL:
        raise SystemExit(f"unexpected fixed-archive totals: {dict(total)} != {EXPECTED_TOTAL}")
    pair_only = total["pair_only_effects"]
    necessary = total["full_removal_necessary_effects"]
    if pair_only == 0:
        outcome = "NO_PAIR_ONLY_CELL_EFFECT"
    elif necessary == 0:
        outcome = "PAIR_ONLY_EFFECTS_WITHOUT_FULL_REMOVAL_NECESSITY"
    else:
        outcome = "CANDIDATES_REQUIRE_LATER_CONSUMPTION_CHECK"
    result = {
        "schema": "gap13-fixed-archive-q1-v1",
        "preregistration": "artifacts/U1_R_UNIFIED/HANDOFF.md#q-gap13-1",
        "inputs": {
            "G1_gzip_sha256": g1_sha,
            "formation_gzip_sha256": formation_sha,
            "expected_pins_matched": True,
        },
        "conditions": [
            "AUD-01 empty relation baseline: e not in Delta(empty)",
            "AUD-02 full-event necessity: e absent after removing r1 and after removing r2 from full activated set",
            "AUD-03 later functional consumption: evaluated only for qualifying pair-only candidates; none reached",
            "AUD-04 scope: single-event joint effects only; no inheritance or recursion claim",
        ],
        "stats": stats,
        "total": dict(total),
        "outcome": outcome,
        "boundary": ("Fixed G1 and formation archives only; activated relation subsets, existing frozen compose semantics, "
                     "cell-level changed-field effects. No new machine/natural run, no proof about other effect definitions "
                     "or changed composition laws, and no 9b/10 claim."),
    }
    pathlib.Path(out_path).write_text(json.dumps(result, sort_keys=True, indent=2) + "\n")
    print(json.dumps(result, sort_keys=True, indent=2))


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("usage: verify_gap13_fixed_archives.py OUT_JSON")
    main(sys.argv[1])
