#!/usr/bin/env python3
"""Executable common primitive ECP-1 (pure mathematical step-package model).

Explicit restricted input domain: rows/history (3x102 integer maps), offered
relations (actor,address,reads,writes), policy, base_cost, budget. No u1r
import/step/prepare/derive; no machine transition. Implements context formation,
effective-read dependency, activation, composition, clear/history update and
finite cost for two policies:
  C0: target aligned four-cell window (existing law);
  P : pre-eligibility offered-value parity window (distinct executable policy).
"""
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = Path(__file__).resolve().parent / "executable_common_primitive.json"
ARCHIVES = {
    "uh2_fixed8": "artifacts/U1_R_UNIFIED/unified_history_v2/validation_8_result.json",
    "uh2_continuous8": "artifacts/U1_R_UNIFIED/unified_history_v2/continuous_validation_8_result.json",
    "uh2_widechar6": "artifacts/U1_R_UNIFIED/unified_history_v2/widechar_validation_6_result.json",
    "ub1_16": "artifacts/U1_R_UNIFIED/unified_basis_v1/validation_16_result.json",
}
M, BORN, C, GRANT, E, S = 9, 101, 3, 53248, 0, 1
FIXED = 2 * C * 102
LATENT = C * (BORN - M)
TABLE_INDEX = {(0, 1): 0, (0, 2): 1, (1, 2): 2, (0, 1, 2): 3}

def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for c in iter(lambda: f.read(1 << 20), b""):
            h.update(c)
    return h.hexdigest()

def as_list(x):
    return [] if x is None else (x if isinstance(x, list) else [x])

def validate_input(rows, history, offered, policy, base_cost):
    if policy not in ("C0_field_window", "P_pre_eligibility_parity"):
        raise ValueError("unknown policy")
    for name, mat in (("rows", rows), ("history", history)):
        if not (isinstance(mat, list) and len(mat) == C and all(isinstance(r, list) and len(r) == BORN + 1 for r in mat)):
            raise ValueError(f"bad {name} shape")
        if any(type(v) is not int for r in mat for v in r):
            raise ValueError(f"non-int {name}")
        if any(not (0 <= r[k] <= 3) for r in mat for k in range(M, BORN)):
            raise ValueError(f"bad material value in {name}")
    if type(base_cost) is not int or base_cost < 0:
        raise ValueError("bad base_cost")
    for r in offered:
        if not (type(r.get("actor")) is int and 0 <= r["actor"] < C):
            raise ValueError("bad actor")
        if not (type(r.get("address")) is int and r["address"] in range(0, 92, 4)):
            raise ValueError("bad address")
        for k, v in as_list(r.get("reads")):
            if not (isinstance(k, list) and len(k) == 2 and 0 <= k[0] < C and 0 <= k[1] <= BORN):
                raise ValueError("bad read key")
        for k, v in as_list(r.get("writes")):
            if not (isinstance(k, list) and len(k) == 2 and 0 <= k[0] < C and 0 <= k[1] <= BORN):
                raise ValueError("bad write key")

def context_window_for_key(rows, offered, key, policy):
    a, f = key
    if not (M <= f < BORN):
        return None
    target_base = ((f - M) // 4) * 4
    if policy == "C0_field_window":
        return target_base
    # P: pre-eligibility offered distinct values for this key
    vals = sorted({int(v) for r in offered for k, v in as_list(r.get("writes")) if tuple(k) == key})
    if len(vals) >= 2:
        idx = TABLE_INDEX[tuple(vals)]
        return 4 * (idx % 2)
    return target_base

def effective_reads(rows, offered, r, policy):
    reads = {(int(k[0]), int(k[1])) for k, _ in as_list(r.get("reads"))}
    for k, _ in as_list(r.get("writes")):
        key = (int(k[0]), int(k[1]))
        if M <= key[1] < BORN:
            base = context_window_for_key(rows, offered, key, policy)
            reads |= {(key[0], M + base + i) for i in range(4)}
    reads.add((int(r["actor"]), E))
    return reads

def primitive_step(rows, history, offered, policy, base_cost, budget=GRANT):
    validate_input(rows, history, offered, policy, base_cost)
    delta = {}
    for j in range(C):
        for k in range(BORN + 1):
            hv, xv = int(history[j][k]), int(rows[j][k])
            if hv != xv:
                delta[(j, k)] = (hv, xv)
    context_selection = {}
    for r in offered:
        for k, _ in as_list(r.get("writes")):
            key = (int(k[0]), int(k[1]))
            if M <= key[1] < BORN and key not in context_selection:
                base = context_window_for_key(rows, offered, key, policy)
                context_selection[key] = {"relative_base": base,
                                          "fields": [[key[0], M + base + i] for i in range(4)]}
    eff_by_rel = []
    support = []
    eligible = []
    for r in offered:
        eff = effective_reads(rows, offered, r, policy)
        eff_by_rel.append(eff)
        keys = eff & set(delta)
        dec = bool(as_list(r.get("writes")) and keys)
        support.append({"actor": int(r["actor"]), "address": int(r["address"]),
                        "keys": [list(k) for k in sorted(keys)], "decision": dec})
        if dec:
            eligible.append(r)
    compare_cost = sum(1 + len(e) for e in eff_by_rel)
    raw_total = base_cost + FIXED + compare_cost + LATENT
    if raw_total > budget:
        return {"status": "CREDIT_REJECT", "requested_cost": raw_total,
                "charged_cost": base_cost + FIXED + LATENT, "compare_charged": False,
                "composition_cost": 0, "support": support, "eligible_count": len(eligible),
                "committed_writes": [], "cleared": [], "retained": [],
                "context_selection": {f"{k[0]},{k[1]}": v for k, v in context_selection.items()},
                "delta_keys": [list(k) for k in sorted(delta)]}
    # collect eligible values
    values = {}
    for r in eligible:
        for k, v in as_list(r.get("writes")):
            key = (int(k[0]), int(k[1]))
            values.setdefault(key, set()).add(int(v))
    nonmat = sorted(k for k, vs in values.items() if len(vs) > 1 and not (M <= k[1] < BORN))
    nontern = sorted(k for k, vs in values.items() if len(vs) > 1 and M <= k[1] < BORN
                     and any(v not in (0, 1, 2) for v in vs))
    invalid = []
    lookups = {}
    for k, vs in sorted(values.items()):
        if len(vs) <= 1 or not (M <= k[1] < BORN) or any(v not in (0, 1, 2) for v in vs):
            continue
        base = context_window_for_key(rows, offered, k, policy)
        word = [int(rows[k[0]][M + base + i]) for i in range(4)]
        idx = TABLE_INDEX[tuple(sorted(vs))]
        result = word[idx]
        lookups[k] = {"field": list(k), "values": sorted(vs), "table_window": [k[0], base],
                      "table_word": word, "table_index": idx, "result": result}
        if result not in (0, 1, 2):
            invalid.append(k)
    blocked = set(nonmat) | set(nontern) | set(invalid)
    rejected_ids = {(int(r["actor"]), int(r["address"])) for r in eligible
                    if any(tuple(int(x) for x in k) in blocked for k, _ in as_list(r.get("writes")))}
    participating = [r for r in eligible if (int(r["actor"]), int(r["address"])) not in rejected_ids]
    pvalues = {}
    for r in participating:
        for k, v in as_list(r.get("writes")):
            key = (int(k[0]), int(k[1]))
            pvalues.setdefault(key, set()).add(int(v))
    material_conflicts = sorted(k for k, vs in pvalues.items() if len(vs) > 1 and M <= k[1] < BORN
                                and all(v in (0, 1, 2) for v in vs))
    composition_cost = sum(4 + 2 * len(pvalues[k]) for k in material_conflicts)
    requested = raw_total + composition_cost
    if requested > budget:
        return {"status": "CREDIT_REJECT", "requested_cost": requested,
                "charged_cost": base_cost + FIXED + LATENT, "compare_charged": False,
                "composition_cost": 0, "support": support, "eligible_count": len(eligible),
                "committed_writes": [], "cleared": [], "retained": [],
                "context_selection": {f"{k[0]},{k[1]}": v for k, v in context_selection.items()},
                "delta_keys": [list(k) for k in sorted(delta)]}
    union = {}
    for k, vs in pvalues.items():
        if len(vs) == 1:
            union[k] = next(iter(vs))
        else:
            union[k] = lookups[k]["result"]
    cleared = set()
    for r in participating:
        eff = effective_reads(rows, offered, r, policy)
        cleared |= eff & set(delta)
    # history update (material retention; simplified legal slot check)
    h_new = []
    retained = []
    for j in range(C):
        x = rows[j]
        h = history[j]
        if x[S] == 0 or h[S] == 0 or h[E] != x[E] or h[S] != x[S]:
            h_new.append(list(x))
            continue
        row = list(x)
        for k in range(M, BORN):
            key = (j, k)
            if key in delta and key not in cleared and h[k] != x[k]:
                row[k] = h[k]
                retained.append(key)
        h_new.append(row)
    return {
        "status": "COMMIT", "requested_cost": requested, "charged_cost": requested,
        "compare_charged": True, "compare_cost": compare_cost,
        "composition_cost": composition_cost, "support": support,
        "eligible_count": len(eligible),
        "committed_writes": [{"field": list(k), "value": v} for k, v in sorted(union.items())],
        "cleared": [list(k) for k in sorted(cleared)],
        "retained": [list(k) for k in sorted(retained)],
        "context_selection": {f"{k[0]},{k[1]}": v for k, v in context_selection.items()},
        "delta_keys": [list(k) for k in sorted(delta)],
        "composed_conflicts": [lookups[k] for k in material_conflicts],
        "blocked_keys": [list(k) for k in sorted(blocked)],
    }

def main():
    archived_checks = {"C0": {"calls": 0, "activation_match": 0, "clear_match": 0,
                              "committed_writes_match": 0, "cost_match": 0},
                       "P": {"calls": 0, "activation_match": 0, "clear_match": 0,
                             "committed_writes_match": 0, "cost_match": 0}}
    table_checks = {"C0": 0, "P": 0}
    for name, rel in ARCHIVES.items():
        d = json.loads((ROOT / rel).read_text(encoding="utf-8"))
        for ev_name, ev in d["events"].items():
            for c in as_list(ev.get("candidate")):
                X = c["pre_rel"]
                # table conflicts across UB1/UH2 for lookup policies
                for cc in as_list(c.get("composed_conflicts_committed")):
                    if "table_word" not in cc:
                        continue
                    a, f = [int(x) for x in cc["field"]]
                    vals = tuple(sorted(int(v) for v in cc["values"]))
                    idx = TABLE_INDEX[vals]
                    for pol in ("C0", "P"):
                        policy = "C0_field_window" if pol == "C0" else "P_pre_eligibility_parity"
                        # offered values for key; use committed participating as offered set for this check
                        offered_vals = sorted({int(w[1]) for r in as_list(c.get("committed_participating"))
                                               for w in as_list(r.get("writes"))
                                               if (int(w[0][0]), int(w[0][1])) == (a, f)})
                        if policy == "C0_field_window" or len(offered_vals) < 2:
                            base = ((f - M) // 4) * 4
                        else:
                            base = 4 * (TABLE_INDEX[tuple(offered_vals)] % 2)
                        word = [int(v) for v in X[a][M + base:M + base + 4]]
                        if word[idx] == int(cc["result"]):
                            table_checks[pol] += 1
                if not name.startswith("uh2_"):
                    continue
                offered = [{"actor": int(r["actor"]), "address": int(r["address"]),
                            "reads": [[list(map(int, k[0])), int(k[1])] for k in as_list(r["reads"])],
                            "writes": [[list(map(int, k[0])), int(k[1])] for k in as_list(r["writes"])]}
                           for r in c["offered"]]
                for pol, policy in (("C0", "C0_field_window"), ("P", "P_pre_eligibility_parity")):
                    out = primitive_step(X, c["history_before"], offered, policy, int(c["base_cost"]))
                    archived_checks[pol]["calls"] += 1
                    arch_act = {(int(a[0]), int(a[1])): (bool(a[3]), {(int(k[0][0]), int(k[0][1])) for k in a[2]})
                                for a in c["activation"]}
                    got_act = {(s["actor"], s["address"]): (s["decision"], {tuple(k) for k in s["keys"]})
                               for s in out["support"]}
                    if got_act == arch_act:
                        archived_checks[pol]["activation_match"] += 1
                    arch_clear = {(int(k[0]), int(k[1])) for k in c["latent_cleared"]}
                    if {tuple(k) for k in out["cleared"]} == arch_clear:
                        archived_checks[pol]["clear_match"] += 1
                    arch_writes = {(int(w["field"][0]), int(w["field"][1])): int(w["value"])
                                   for w in c["committed_writes"] if M <= int(w["field"][1]) < BORN}
                    got_writes = {tuple(w["field"]): int(w["value"]) for w in out["committed_writes"]
                                  if M <= w["field"][1] < BORN}
                    if got_writes == arch_writes:
                        archived_checks[pol]["committed_writes_match"] += 1
                    rec = c["cost_components"]
                    if (out["compare_cost"] == rec["compare_cost"]
                            and out["composition_cost"] == rec["composition_cost"]
                            and out["charged_cost"] == int(c["charged_cost"])):
                        archived_checks[pol]["cost_match"] += 1
    assert table_checks == {"C0": 7, "P": 7}, table_checks
    for pol in ("C0", "P"):
        assert archived_checks[pol]["calls"] == 11
        assert archived_checks[pol]["activation_match"] == 11
        assert archived_checks[pol]["clear_match"] == 11
        assert archived_checks[pol]["committed_writes_match"] == 11
        assert archived_checks[pol]["cost_match"] == 11

    # Synthetic discriminating input (pure primitive execution, not machine run)
    rows = [[0] * (BORN + 1) for _ in range(C)]
    # window0 fields9..12 = [2,1,0,0]; window2 fields17..20 = [1,0,0,0]
    for i, v in enumerate([2, 1, 0, 0]):
        rows[0][M + i] = v
    for i, v in enumerate([1, 0, 0, 0]):
        rows[0][M + 8 + i] = v
    history = [list(r) for r in rows]
    history[0][M + 0] = 0  # delta at field9 (window0), not in target window2
    offered = [
        {"actor": 0, "address": 48, "reads": [[[0, 0], 0]], "writes": [[[0, 18], 0]]},
        {"actor": 1, "address": 48, "reads": [[[1, 0], 0]], "writes": [[[0, 18], 1]]},
    ]
    pred_c0 = primitive_step(rows, history, offered, "C0_field_window", 1000)
    pred_p = primitive_step(rows, history, offered, "P_pre_eligibility_parity", 1000)
    assert pred_c0["eligible_count"] == 0 and pred_c0["committed_writes"] == []
    assert pred_p["eligible_count"] == 2 and pred_p["committed_writes"] == [{"field": [0, 18], "value": 2}]
    assert pred_p["cleared"] == [[0, 9]]

    result = {
        "schema": "u1r-uh2-executable-common-primitive-v1",
        "zero_machine_transitions": True,
        "sources": {k: {"path": v, "sha256": sha(ROOT / v)} for k, v in ARCHIVES.items()},
        "input_domain": {
            "restricted_step_package": "rows/history 3x102 integer maps with material values 0..3; offered relations actor0..2, address in range(0,92,4), reads/writes valid field keys; policy; base_cost; budget",
            "not_full_world": "No tape/input/AGE/GATE/derive/legal cross-slot handle validation; not a u1r runtime candidate; full state.legal/epoch/EOF/rejection paths outside this restricted primitive domain.",
        },
        "policies": {
            "C0_field_window": "context window = target aligned four-cell window (existing law)",
            "P_pre_eligibility_parity": "for each material write key, if distinct offered values >=2 select aligned window index TABLE_INDEX[V_offered]%2; else target aligned window. Selection depends only on pre-eligibility offered contributions, so no eligibility circularity; lookup entry index uses eligible distinct value set.",
        },
        "primitive_semantics": {
            "context_formation": "per material write key from offered contributions and policy",
            "dependency": "Eff(r)=native reads union actor E union selected context windows of its material write targets; same Eff feeds activation, compare cost and committed clear",
            "composition": "distinct keys patch; same key single value; material conflict lookup selected context word at eligible value-set index; nonmaterial/nonternary/invalid result rejects writers of blocked key",
            "history": "cleared=Eff committed cap delta; material retained keys kept; simplified slot legality check",
            "resource": "raw=base+612+compare+276; if raw>budget CREDIT_REJECT charged=base+612+276; else composition=sum(4+2|V|); if raw+comp>budget CREDIT_REJECT charged=base+612+276; else COMMIT charged=raw+comp",
        },
        "inherited_witness_verification": {
            "archived_table_conflicts": table_checks,
            "archived_uh2_calls": archived_checks,
            "note": "Both C0 and P reproduce all 7 archived table results and all 11 archived UH2 calls (activation decisions+keys, cleared sets, committed material writes, compare/composition/charged costs). P is distinct from C0 in general.",
        },
        "discriminating_prediction": {
            "input": {"rows_window0_fields9_12": [2, 1, 0, 0],
                      "rows_window2_fields17_20": [1, 0, 0, 0],
                      "history_delta": [[0, 9]],
                      "offered_writes": [{"actor": 0, "field": [0, 18], "value": 0},
                                         {"actor": 1, "field": [0, 18], "value": 1}],
                      "target_field": [0, 18], "target_window_index": 2},
            "C0_prediction": {"eligible_count": pred_c0["eligible_count"],
                              "committed_writes": pred_c0["committed_writes"],
                              "cleared": pred_c0["cleared"],
                              "context_selection": pred_c0["context_selection"]},
            "P_prediction": {"eligible_count": pred_p["eligible_count"],
                             "committed_writes": pred_p["committed_writes"],
                             "cleared": pred_p["cleared"],
                             "context_selection": pred_p["context_selection"],
                             "composed_conflicts": pred_p["composed_conflicts"]},
            "discrimination": "C0 reads target window2 (no delta) -> no eligible/commit; P selects window0 from pre-eligibility offered values{0,1} index0 parity0, includes field9 delta in effective reads -> both eligible, conflict lookup window0 entry0=2 -> commits [0,18]=2 and clears [0,9].",
            "status": "Pure primitive prediction on synthetic restricted input; not executed on native machine, no reachability/legality claim; requires prereg+D+user authorization to test natively.",
        },
        "scope_and_boundaries": [
            "ECP-1 is an executable mathematical primitive on a restricted step-package domain, not a u1r candidate source or machine run; no new budget/replay/frozen change.",
            "P is a distinct executable policy reproducing inherited archived witnesses and making a discriminating prediction; it is not claimed superior, native-reachable, legal on full World, or common Phi.",
            "C0 remains existing tested law; P's context selection from pre-eligibility offered values is an explicit design choice, not derived necessity.",
        ],
    }
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=1, sort_keys=True)
        f.write("\n")
    print(json.dumps({"out": str(OUT), "sha256": sha(OUT),
                      "table_checks": table_checks,
                      "archived_checks": archived_checks,
                      "C0_pred": {"eligible": pred_c0["eligible_count"], "writes": pred_c0["committed_writes"], "cleared": pred_c0["cleared"]},
                      "P_pred": {"eligible": pred_p["eligible_count"], "writes": pred_p["committed_writes"], "cleared": pred_p["cleared"], "conflicts": pred_p["composed_conflicts"]}}, ensure_ascii=False, indent=1))

if __name__ == "__main__":
    main()
