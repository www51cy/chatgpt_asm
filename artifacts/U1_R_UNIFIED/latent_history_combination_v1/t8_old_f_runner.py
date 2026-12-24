#!/usr/bin/env python3
"""T8 fixed old-F executor for CLR-1 exact validation prereg v3.

Execution is gated by independent D admission and explicit user authorization.
No transition is executed on import or without those artifacts.
Fixed budget: 920 archive-state replay + 1040*12*2 probe calls = 25880.
Any exception stops immediately and writes partial failure evidence (AUD-176).
G1 and formation comparisons are reported separately (AUD-174); formation_trial
contains its own permit/128-reserve law, so it is not sole CLR-1 attribution.
"""
if not __debug__:
    raise RuntimeError("acceptance requires enabled assertions; do not use -O")
import collections
import gzip
import hashlib
import json
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parents[3]
SRC = ROOT / "bases/U1-R/src/u1r"
EXPECTED_PREREG_SHA256 = "6e1d08504ad8d375604e8fcbf706bb197b028a99fe48712eec38de204994cb73"
CANDIDATE_SHA = "6b4306a8b3297bad335e204a4c8f136bee9ee592dd06345f3fd7b542bfcfec18"
G1_PATH = ROOT / "artifacts/U1_R_G1/world.jsonl.gz"
FORMATION_PATH = ROOT / "artifacts/U1_R_UNIFIED/formation_integration_world.jsonl.gz"
ARCHIVE_SHA = {
    "G1": "4b938e583df5334783964badc241ccb0b234dada79842f7012c4936964fab04c",
    "formation": "8c4f34afa8188087a519b03521f256d0229e9aa2889fbd1e4c39eb4d4656e2db",
}
FIXED_ROM = {
    "artifacts/D09_I08_ORIGIN144/unified/candidate/D04_MICROPROGRAM_CONTRACT.json":
        "10c07c4bf98bc32165f97db5b9d0e94d84ef0ee5fcda4a402f4812da34a12d4d",
    "design/D04_SHA48_MICROPROGRAM.json":
        "bb536f149291990824f22defcac6333af5b151636073141d8ef1e3155037b27f",
}
PROBES = (65, 66, 67, 19990, 19993, 20320, 22909, 30028, 65281, 65292, 1114112, 128512)
FROZEN = {
    "__init__.py": "c359377aab7371acfc99ce37dd5cdca28d90ddfbf7d38600a543c7679633b686",
    "state.py": "aa20dec2b941997ad3fd67b4aa14b88fe9a32c3e08f2a459c3900dd8a221e1c9",
    "physics.py": "2814b5ae1523ec64feb053beef6c67d6b6bf9040f8ecdeda04dab9e5d999c1ca",
    "relations.py": "431f3f6e51f93496fbaab65633b286a5345ba695ee580feb408c70097df24eeb",
    "resources.py": "64ea91b41d8c6b044f673a1301c47c1e373817f52363d9bd6e211f550929ce59",
    "transition.py": "fde052e5802c4b6ae91d1b385fe8557b4ab693182412fafac5348d9cd0f28a05",
    "observe.py": "ff3adbdb87454ca6c39cc388e3f7b37060b46d4fd0b736d73531a17118d377f4",
}


def verify_identity():
    prereg_path = pathlib.Path(__file__).parent / "exact_validation_prereg.json"
    if hashlib.sha256(prereg_path.read_bytes()).hexdigest() != EXPECTED_PREREG_SHA256:
        raise SystemExit("REFUSED: exact validation prereg SHA mismatch")
    for name, expected in FROZEN.items():
        if hashlib.sha256((SRC / name).read_bytes()).hexdigest() != expected:
            raise SystemExit(("REFUSED: frozen source mismatch", name))
    if hashlib.sha256((SRC / "combination_v1.py").read_bytes()).hexdigest() != CANDIDATE_SHA:
        raise SystemExit("REFUSED: candidate source SHA mismatch")
    if hashlib.sha256(G1_PATH.read_bytes()).hexdigest() != ARCHIVE_SHA["G1"]:
        raise SystemExit("REFUSED: G1 archive hash mismatch")
    if hashlib.sha256(FORMATION_PATH.read_bytes()).hexdigest() != ARCHIVE_SHA["formation"]:
        raise SystemExit("REFUSED: formation archive hash mismatch")
    for rel, expected in FIXED_ROM.items():
        if hashlib.sha256((ROOT / rel).read_bytes()).hexdigest() != expected:
            raise SystemExit(("REFUSED: fixed ROM mismatch", rel))


def load_groups():
    g1_rows = [json.loads(x) for x in gzip.decompress(G1_PATH.read_bytes()).splitlines()]
    g1 = collections.defaultdict(list)
    for r in g1_rows:
        g1[(r["segment"], r["profile"], r["source_boundary"])].append(r)
    f_rows = [json.loads(x) for x in gzip.decompress(FORMATION_PATH.read_bytes()).splitlines()]
    formation = collections.defaultdict(list)
    for r in f_rows:
        formation[(r["label"], *r["key"])].append(r["event"])
    return g1, formation


def rel_tuple(r):
    return (r["actor"], r["address"], tuple(r["word"]), r["kind"],
            tuple(tuple(x) for x in r["reads"]),
            tuple(tuple(x) for x in r["writes"]))


def k_old(e):
    ctrl = [[list(k), x, y] for k, x, y in e["relation_changes"]
            if k[1] <= 8 or k[1] == 101]
    return {"accepted": [rel_tuple(r) for r in e["accepted"]],
            "control_relation_changes": ctrl}


def y_old(e):
    mat = [[list(k), x, y] for k, x, y in e["relation_changes"]
           if 9 <= k[1] <= 100]
    return {"firstfill": e["firstfill"], "allocation": e["allocation"],
            "seal": e["seal"], "released": e["released"],
            "material_relation_changes": mat}


def activity_proxy_present(e, before_rows, after_rows):
    """Coarse activity indicator only; NOT functional identity or preservation."""
    return bool(e["accepted"] or e["firstfill"] or e["allocation"] or
                e["seal"] or e["released"] or before_rows != after_rows)


def old_domain_state_digest(law, hw):
    payload = {"law": law, "profile": hw.base.profile, "rows": hw.base.rows,
               "history": hw.history, "tick": hw.base.tick,
               "credit": hw.base.credit}
    return hashlib.sha256(json.dumps(
        payload, separators=(",", ":"), sort_keys=True).encode()).hexdigest()


def fresh_counters():
    return {
        "pairs": 0, "strict_event_or_row_diff_total": 0,
        "strict_diff_legacy_activity_present": 0,
        "strict_diff_candidate_activity_present": 0,
        "strict_diff_both_activity_present": 0,
        "strict_diff_neither_activity_present": 0,
        "history_only_diff_count": 0,
        "rows_different_count": 0, "accepted_different_count": 0,
        "legacy_activity_proxy_present": 0,
        "candidate_activity_proxy_present": 0,
        "legacy_credit_reject": 0, "candidate_credit_reject": 0,
    }


def main():
    if len(sys.argv) != 7:
        raise SystemExit("REFUSED: usage OUT --execute-after-d-admission --d-admission-file D --user-authorization-file U")
    out_path = pathlib.Path(sys.argv[1])
    if (sys.argv[2] != "--execute-after-d-admission" or
            sys.argv[3] != "--d-admission-file" or
            sys.argv[5] != "--user-authorization-file"):
        raise SystemExit("REFUSED: exact gated CLI required")
    d_path, u_path = pathlib.Path(sys.argv[4]), pathlib.Path(sys.argv[6])
    verify_identity()
    if not d_path.is_file() or not u_path.is_file():
        raise SystemExit("REFUSED: D admission and user authorization files required")
    d = json.loads(d_path.read_text())
    u = json.loads(u_path.read_text())
    prereg_sha = hashlib.sha256(
        (pathlib.Path(__file__).parent / "exact_validation_prereg.json").read_bytes()
    ).hexdigest()
    executor_sha = hashlib.sha256(pathlib.Path(__file__).read_bytes()).hexdigest()
    if (d.get("schema") != "u1r-clr1-t8-d-admission-v1" or
            d.get("candidate_id") != "U1-R-CLR-1" or
            d.get("decision") != "ADMIT_T8_OLD_F_25880" or
            d.get("prereg_sha256") != prereg_sha or
            d.get("executor_sha256") != executor_sha or
            not re.fullmatch(r"[0-9a-f]{40}", str(d.get("d_audit_commit", ""))) or
            "T8" not in str(d.get("scope", "")) or
            "25880" not in str(d.get("scope", ""))):
        raise SystemExit("REFUSED: D admission does not bind T8 prereg/executor/budget")
    if (u.get("schema") != "u1r-clr1-t8-user-authorization-v1" or
            u.get("authorized") is not True or
            u.get("budget_calls") != 25880 or
            u.get("prereg_sha256") != prereg_sha or
            "T8" not in str(u.get("scope", "")) or
            "25880" not in str(u.get("scope", ""))):
        raise SystemExit("REFUSED: explicit T8/25880 user authorization missing")

    sys.path.insert(0, str(ROOT / "bases/U1-R/src"))
    import u1r
    from u1r import state as st, transition as tr
    from u1r.observe import observe_history
    from u1r import combination_v1 as clr

    progress = {
        "replay_calls": 0, "candidate_calls": 0, "legacy_calls": 0,
        "replay_calls_attempted": 0, "candidate_calls_attempted": 0,
        "legacy_calls_attempted": 0,
        "states": 0, "probe_pairs_completed": 0,
        "strict_diff_examples_saved": 0,
        "strict_diff_examples": [],
        "law_summaries": {"G1": fresh_counters(), "formation": fresh_counters()},
        "cost_delta_histogram": collections.Counter(),
    }
    out_doc = {
        "schema": "u1r-clr1-t8-old-f-result-v4",
        "state": "FAILED",
        "executed": False,
        "candidate_source_sha256": CANDIDATE_SHA,
        "prereg_sha256": prereg_sha,
        "executor_sha256": executor_sha,
        "boundary": ("Fixed old-domain probe comparison only; not natural/future "
                     "equivalence; formation_trial includes permit/128-reserve, so "
                     "formation vs CLR-1 differences are reported separately and "
                     "not attributed solely to CLR-1."),
    }

    try:
        g1, formation = load_groups()
        states = {}
        replay_calls = 0

        def add_state(law, w):
            key = (law, w.base.profile, w.base.rows, w.history,
                   w.base.tick, w.base.credit)
            states.setdefault(key, (law, w))

        for law, groups, trial in (("G1", g1, False), ("formation", formation, True)):
            for key, rs in groups.items():
                a = rs[0]
                base = st.World(a["profile"], tuple(map(tuple, a["history"])),
                                a["tick"], tuple(r["token"] for r in rs), 0, 0)
                w = st.HistoryWorld.from_base(base)
                add_state(law, w)
                for ref in rs:
                    progress["replay_calls_attempted"] += 1
                    after, *_ = tr.evolve_history(w, formation_trial=trial)
                    replay_calls += 1
                    progress["replay_calls"] = replay_calls
                    if after.digest() != ref["after"]:
                        raise AssertionError(("archive replay mismatch", law, key))
                    w = after
                    add_state(law, w)
        progress["states"] = len(states)
        if len(states) != 1040 or replay_calls != 920:
            raise AssertionError(("fixed state/budget mismatch", len(states), replay_calls))

        candidate_calls = legacy_calls = 0
        for key, (law, hw) in sorted(states.items(), key=lambda kv: repr(kv[0])):
            counters = progress["law_summaries"][law]
            for tok in PROBES:
                counters["pairs"] += 1
                probe_base = st.World(hw.base.profile, hw.base.rows, hw.base.tick,
                                      (tok,), 0, hw.base.credit)
                legacy_hw = st.HistoryWorld(probe_base, hw.history)
                cand_hw = clr.CLR1World(st.HistoryWorld(probe_base, hw.history))
                progress["legacy_calls_attempted"] += 1
                if law == "formation":
                    la, *lt = tr.evolve_history(legacy_hw, formation_trial=True)
                    le = observe_history(legacy_hw, la, lt)
                else:
                    la, le = u1r.step(legacy_hw)
                legacy_calls += 1
                progress["legacy_calls"] = legacy_calls
                progress["candidate_calls_attempted"] += 1
                ca, ce = clr.step_latent(cand_hw)
                candidate_calls += 1
                progress["candidate_calls"] = candidate_calls
                progress["probe_pairs_completed"] += 1
                k_eq = k_old(le) == k_old(ce)
                y_eq = y_old(le) == y_old(ce)
                status_eq = le["status"] == ce["status"]
                rows_eq = la.base.rows == ca.base.rows
                hist_eq = la.history == ca.history
                cost_delta = int(ce["charged_cost"]) - int(le["cost"])
                progress["cost_delta_histogram"][cost_delta] += 1
                lp = activity_proxy_present(le, probe_base.rows, la.base.rows)
                cp = activity_proxy_present(ce, probe_base.rows, ca.base.rows)
                if lp:
                    counters["legacy_activity_proxy_present"] += 1
                if cp:
                    counters["candidate_activity_proxy_present"] += 1
                if le["status"] == "CREDIT_REJECT":
                    counters["legacy_credit_reject"] += 1
                if ce["status"] == "CREDIT_REJECT":
                    counters["candidate_credit_reject"] += 1
                if not rows_eq:
                    counters["rows_different_count"] += 1
                if k_old(le)["accepted"] != k_old(ce)["accepted"]:
                    counters["accepted_different_count"] += 1
                if not (k_eq and y_eq and status_eq and rows_eq):
                    counters["strict_event_or_row_diff_total"] += 1
                    if lp and cp:
                        counters["strict_diff_both_activity_present"] += 1
                    elif lp:
                        counters["strict_diff_legacy_activity_present"] += 1
                    elif cp:
                        counters["strict_diff_candidate_activity_present"] += 1
                    else:
                        counters["strict_diff_neither_activity_present"] += 1
                    if progress["strict_diff_examples_saved"] < 20:
                        progress["strict_diff_examples_saved"] += 1
                        progress["strict_diff_examples"].append({
                            "law": law, "token": tok,
                            "old_domain_state_digest": old_domain_state_digest(law, hw),
                            "K_equal": k_eq, "Y_equal": y_eq,
                            "status_equal": status_eq, "rows_equal": rows_eq,
                            "history_equal": hist_eq,
                            "legacy_activity_proxy": lp,
                            "candidate_activity_proxy": cp,
                            "legacy_status": le["status"],
                            "candidate_status": ce["status"],
                            "cost_delta": cost_delta,
                            "legacy_old_ports": {"K": k_old(le), "Y": y_old(le)},
                            "candidate_old_ports": {"K": k_old(ce), "Y": y_old(ce)},
                            "legacy_event": le, "candidate_event": ce,
                        })
                elif not hist_eq:
                    counters["history_only_diff_count"] += 1
        total_calls = replay_calls + candidate_calls + legacy_calls
        if total_calls != 25880:
            raise AssertionError(("budget mismatch", total_calls, 25880))
        combined = fresh_counters()
        for c in progress["law_summaries"].values():
            for kk in combined:
                combined[kk] += c[kk]
        out_doc.update({
            "state": ("STRICT_DIFFERENCES_FOUND_IN_FIXED_DOMAIN"
                      if combined["strict_event_or_row_diff_total"]
                      else "NO_STRICT_DIFF_IN_FIXED_DOMAIN"),
            "activity_proxy_boundary": ("activity_proxy is coarse activity presence, not functional identity/preservation; formation comparator includes permit/128 reserve; no old-F functional preservation verdict follows solely from this status"),
            "old_domain_state_digest_boundary": ("old_domain_state_digest is canonical projection of law/profile/rows/history/tick/credit, not a full machine checkpoint digest"),
            "old_f_functional_preservation_verdict": "NOT_DETERMINED_BY_THIS_FIXED_SCREENING",
            "executed": True,
            "states": progress["states"],
            "probes": len(PROBES),
            "replay_calls": replay_calls,
            "candidate_calls": candidate_calls,
            "legacy_calls": legacy_calls,
            "total_calls": total_calls,
            "combined_counts": combined,
            "law_summaries": progress["law_summaries"],
            "strict_diff_examples_saved": progress["strict_diff_examples_saved"],
            "strict_diff_examples": progress["strict_diff_examples"],
            "cost_delta_histogram": {str(k): v for k, v in progress["cost_delta_histogram"].items()},
            "replay_calls_attempted": progress["replay_calls_attempted"],
            "candidate_calls_attempted": progress["candidate_calls_attempted"],
            "legacy_calls_attempted": progress["legacy_calls_attempted"],
        })
    except Exception as exc:
        out_doc.update({
            "state": "FAILED",
            "executed": False,
            "error": str(exc),
            "error_type": type(exc).__name__,
            "replay_calls": progress["replay_calls"],
            "candidate_calls": progress["candidate_calls"],
            "legacy_calls": progress["legacy_calls"],
            "replay_calls_attempted": progress["replay_calls_attempted"],
            "candidate_calls_attempted": progress["candidate_calls_attempted"],
            "legacy_calls_attempted": progress["legacy_calls_attempted"],
            "probe_pairs_completed": progress["probe_pairs_completed"],
            "states_collected": progress["states"],
            "law_summaries": progress["law_summaries"],
            "strict_diff_examples_saved": progress["strict_diff_examples_saved"],
            "strict_diff_examples": progress["strict_diff_examples"],
        })
        out_path.write_text(json.dumps(out_doc, sort_keys=True, indent=2) + "\n")
        raise SystemExit(2)

    out_path.write_text(json.dumps(out_doc, sort_keys=True, indent=2) + "\n")
    print(json.dumps({k: out_doc[k] for k in (
        "state", "executed", "total_calls", "combined_counts",
        "law_summaries")}, sort_keys=True, indent=2))


if __name__ == "__main__":
    main()
