#!/usr/bin/env python3
"""Zero-transition native legal derive preview for ECP-1 C0 vs P discrimination.

Constructs a legal frozen U1-R World/HistoryWorld, calls only transition.prepare
(no step/advance/evolve), and evaluates ECP-1 primitive_step on the native
offered relations. No machine transition is executed.
"""
import hashlib
import importlib.util
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
OUT = HERE / "native_legal_preview_witness.json"
ECP = HERE / "executable_common_primitive.py"

def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for c in iter(lambda: f.read(1 << 20), b""):
            h.update(c)
    return h.hexdigest()

def loadmod(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m

def main():
    sys.path.insert(0, str(ROOT / "bases/U1-R/src"))
    from u1r import state as st, transition as tr, relations as relmod
    ecp = loadmod("ecp_mod", ECP)
    M, BORN, C = st.M, st.BORN, st.C
    rows = [list(st.free(0)) for _ in range(C)]
    # slot0 parent actor0 (op2 arg0 -> child slot1 field18 value R0=0)
    r0 = rows[0]
    r0[st.E] = 1; r0[st.S] = 2; r0[st.P0] = 9; r0[st.R0] = 0; r0[st.BORN] = 0
    r0[st.CHILD] = st.handle(1, 1)
    for k in range(M, BORN):
        r0[k] = 0
    for i, v in enumerate([2, 2, 0, 0]):
        r0[M + i] = v
    for i, v in enumerate([0, 2, 0, 0]):
        r0[M + 48 + i] = v
    # slot1 child actor1 (op2 arg1 -> own slot1 field18 value R0=1)
    r1 = rows[1]
    r1[st.E] = 1; r1[st.S] = 2; r1[st.P0] = 9; r1[st.R0] = 1; r1[st.BORN] = 0
    r1[st.PARENT] = st.handle(0, 1)
    for k in range(M, BORN):
        r1[k] = 0
    for i, v in enumerate([2, 2, 0, 0]):
        r1[M + i] = v
    for i, v in enumerate([0, 2, 0, 1]):
        r1[M + 48 + i] = v
    # delta at slot1 field9 (window0), not in target window2 (fields17..20)
    rows[1][M + 0] = 2
    history = [list(r) for r in rows]
    history[1][M + 0] = 0
    rows_t = tuple(tuple(r) for r in rows)
    hist_t = tuple(tuple(r) for r in history)
    assert st.legal(rows_t, 0) and st.legal(hist_t, 0)
    base = st.World("unified", rows_t, 0, (st.ABSENT,), 0, 0)
    hw = st.HistoryWorld(base, hist_t)
    X, token, active, occ, after_input, releases, gates, rels, base_cost = tr.prepare(base, False)
    assert active == (0, 1)
    # Direct derive recomputation over the same prepared snapshot (zero transition).
    direct_rels = []
    for j in active:
        for k in range(0, 92, 4):
            rr = relmod.derive(X, j, k, 0, occ, active)
            if rr is not None:
                direct_rels.append(rr)
    direct_match = (tuple(direct_rels) == tuple(rels))
    assert direct_match
    offered_native = []
    offered_with_word_kind = []
    for r in rels:
        rec = {
            "actor": int(r.actor), "address": int(r.address),
            "reads": [[list(map(int, k[0])), int(k[1])] for k in r.reads],
            "writes": [[list(map(int, k[0])), int(k[1])] for k in r.writes],
        }
        offered_native.append(rec)
        offered_with_word_kind.append({
            "actor": int(r.actor), "address": int(r.address), "kind": r.kind,
            "word": [int(v) for v in r.word],
            "reads": rec["reads"], "writes": rec["writes"],
        })
    target_rels = [r for r in offered_native if any(w[0] == [1, 18] for w in r["writes"])]
    assert len(target_rels) == 2
    X_list = [list(r) for r in X]
    out_c0 = ecp.primitive_step(X_list, history, offered_native, "C0_field_window", int(base_cost))
    out_p = ecp.primitive_step(X_list, history, offered_native, "P_pre_eligibility_parity", int(base_cost))
    assert out_c0["eligible_count"] == 0 and out_c0["committed_writes"] == []
    assert out_p["eligible_count"] == 2
    assert out_p["committed_writes"] == [{"field": [1, 18], "value": 2}]
    assert out_p["cleared"] == [[1, 9]]
    total_write_entries = 0
    material_write_entries = 0
    material_write_keys = set()
    for r in offered_native:
        for k, v in r["writes"]:
            total_write_entries += 1
            if M <= k[1] < BORN:
                material_write_entries += 1
                material_write_keys.add((k[0], k[1]))
    assert out_c0["selector_work_units_uncharged"] == 0
    assert out_p["selector_work_units_uncharged"] == total_write_entries
    assert out_c0["total_offered_write_inspections_uncharged"] == total_write_entries
    assert out_p["total_offered_write_inspections_uncharged"] == total_write_entries
    assert out_p["rejection_rounds"] == 0 and out_c0["rejection_rounds"] == 0
    result = {
        "schema": "u1r-uh2-native-legal-preview-witness-v1",
        "zero_machine_transitions": True,
        "prepare_only": True,
        "sources": {"ecp_script": {"path": str(ECP.relative_to(ROOT)), "sha256": sha(ECP)},
                    "state.py": sha(ROOT / "bases/U1-R/src/u1r/state.py"),
                    "transition.py": sha(ROOT / "bases/U1-R/src/u1r/transition.py")},
        "constructed_legal_state": {
            "rows_legal": True, "history_legal": True,
            "active_slots": list(active), "base_cost": int(base_cost),
            "slot0_child_handle": int(st.handle(1, 1)), "slot1_parent_handle": int(st.handle(0, 1)),
            "target_field": [1, 18], "target_window_index": 2,
            "delta_field": [1, 9], "delta_window_index": 0,
            "native_offered_count": len(offered_native),
            "native_target_relations": target_rels,
            "direct_derive_matches_prepare": direct_match,
            "direct_derive_relation_count": len(direct_rels),
            "phase_ledger": {
                "profile": "unified", "tick": 0, "token": int(token),
                "tape": [int(st.ABSENT)], "cursor": 0, "credit": 0,
                "active": list(active), "occupied": list(occ),
                "releases": [list(x) for x in releases],
                "gates": [list(x) for x in gates],
                "base_cost": int(base_cost),
                "initial_rows": [list(r) for r in rows],
                "initial_rows_sha256": hashlib.sha256(json.dumps([list(r) for r in rows], separators=(",", ":")).encode()).hexdigest(),
                "pre_rel_rows": [list(r) for r in X],
                "history_rows": history,
                "after_input_rows": [list(r) for r in after_input],
                "offered_full": offered_native,
                "offered_with_word_kind": offered_with_word_kind,
                "primitive_successor_C0": {"rows_out": out_c0.get("rows_out"), "history_out": out_c0.get("history_out")},
                "primitive_successor_P": {"rows_out": out_p.get("rows_out"), "history_out": out_p.get("history_out")},
                "native_step_successor": None,
                "pre_rel_sha256": hashlib.sha256(json.dumps([list(r) for r in X], separators=(",", ":")).encode()).hexdigest(),
                "history_sha256": hashlib.sha256(json.dumps(history, separators=(",", ":")).encode()).hexdigest(),
                "offered_sha256": hashlib.sha256(json.dumps(offered_native, separators=(",", ":"), sort_keys=True).encode()).hexdigest(),
            },
            "selector_and_rejection_accounting": {
                "total_offered_write_entries": total_write_entries,
                "material_write_entries_total": material_write_entries,
                "distinct_material_write_keys": len(material_write_keys),
                "selector_work_units_C0": out_c0["selector_work_units_uncharged"],
                "selector_work_units_P_one_pass": out_p["selector_work_units_uncharged"],
                "total_offered_write_inspections_C0": out_c0["total_offered_write_inspections_uncharged"],
                "total_offered_write_inspections_P": out_p["total_offered_write_inspections_uncharged"],
                "naive_per_key_scan_inspections_one_pass": total_write_entries * len(material_write_keys),
                "naive_per_key_scan_inspections_two_passes": 2 * total_write_entries * len(material_write_keys),
                "aggregation_inspection_reduction_factor_vs_naive_two_pass": (2 * total_write_entries * len(material_write_keys)) / total_write_entries,
                "selector_work_charged": False,
                "rejection_rounds_C0": out_c0["rejection_rounds"],
                "rejection_rounds_P": out_p["rejection_rounds"],
                "compare_cost_C0": out_c0.get("compare_cost"),
                "compare_cost_P": out_p.get("compare_cost"),
                "composition_cost_C0": out_c0.get("composition_cost"),
                "composition_cost_P": out_p.get("composition_cost"),
                "note": "C0 selector0 plus common traversal4328; P one-pass aggregation4328 including material-key collection; total inspections both4328; uncharged; 805008/4328=186 reduction applies only to counted aggregation inspections vs naive two-pass per-key scans, not total runtime; not converted to credit units; full resource closure not shown.",
            },
            "note": "Legal frozen World/HistoryWorld constructed for preview; state.legal and HistoryWorld validated; transition.prepare called once; direct relations.derive recomputation matches; no step/advance/evolve.",
        },
        "predictions": {
            "C0": {"eligible_count": out_c0["eligible_count"], "committed_writes": out_c0["committed_writes"],
                   "cleared": out_c0["cleared"], "context_selection": out_c0["context_selection"]},
            "P": {"eligible_count": out_p["eligible_count"], "committed_writes": out_p["committed_writes"],
                  "cleared": out_p["cleared"], "context_selection": out_p["context_selection"],
                  "composed_conflicts": out_p["composed_conflicts"]},
        },
        "discrimination": "Native legal derive preview offers two relations writing [1,18] values0/1; C0 reads target window2 (no delta) -> no eligible/commit; P selects window0 from pre-eligibility offered values{0,1} index0 parity0, includes delta [1,9] -> both eligible, conflict lookup window0 entry0=2 -> commits [1,18]=2 and clears [1,9].",
        "boundaries": [
            "Zero machine transitions; prepare-only preview on a constructed legal state, not an actual step or natural history; full prepare ledger archived including initial rows, offered word/kind, primitive successors; direct derive recomputation uses same implementation, not independent native refinement; no native step successor.",
            "Constructed state is legal under state.legal/HistoryWorld but not shown reachable from archived seeds; P is fixed parity selector, not endogenous content formation.",
            "No new budget/replay/frozen change; native execution of P would require new prereg + independent D admission + user authorization.",
        ],
    }
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=1, sort_keys=True)
        f.write("\n")
    print(json.dumps({"out": str(OUT), "sha256": sha(OUT),
                      "active": list(active), "base_cost": int(base_cost),
                      "target_rels": len(target_rels),
                      "C0": result["predictions"]["C0"],
                      "P": result["predictions"]["P"]}, ensure_ascii=False, indent=1))

if __name__ == "__main__":
    main()
