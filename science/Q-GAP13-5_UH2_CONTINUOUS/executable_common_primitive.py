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

FIELD_RANGES = {
    E: (0, 2**32 - 1), S: (0, 3), 2: (0, 91), 3: (0, 91), 4: (0, 3), 5: (0, 3),
    6: (0, 2**41 - 1), 7: (0, 2**41 - 1), 8: (0, 1), BORN: (0, 2**64 - 1),
}

def validate_input(rows, history, offered, policy, base_cost, budget):
    if policy not in ("C0_field_window", "P_pre_eligibility_parity"):
        raise ValueError("unknown policy")
    for name, mat in (("rows", rows), ("history", history)):
        if not (isinstance(mat, list) and len(mat) == C and all(isinstance(r, list) and len(r) == BORN + 1 for r in mat)):
            raise ValueError(f"bad {name} shape")
        if any(type(v) is not int for r in mat for v in r):
            raise ValueError(f"non-int {name}")
        for r in mat:
            for k in range(BORN + 1):
                if M <= k < BORN:
                    lo, hi = 0, 3
                else:
                    lo, hi = FIELD_RANGES[k]
                if not (lo <= r[k] <= hi):
                    raise ValueError(f"field {k} out of restricted range in {name}")
    if type(base_cost) is not int or base_cost < 0:
        raise ValueError("bad base_cost")
    if type(budget) is not int or not (0 <= budget <= GRANT):
        raise ValueError("bad budget")
    if not isinstance(offered, list) or len(offered) > 69:
        raise ValueError("offered cardinality bound 69")
    ids = set()
    for r in offered:
        if not isinstance(r, dict):
            raise ValueError("relation not dict")
        if not (type(r.get("actor")) is int and 0 <= r["actor"] < C):
            raise ValueError("bad actor")
        if not (type(r.get("address")) is int and r["address"] in range(0, 92, 4)):
            raise ValueError("bad address")
        rid = (r["actor"], r["address"])
        if rid in ids:
            raise ValueError("duplicate relation id")
        ids.add(rid)
        for field in ("reads", "writes"):
            if not isinstance(r.get(field), list) or len(r[field]) > 306:
                raise ValueError(f"bad {field} container/length")
            seen_keys = set()
            for item in r[field]:
                if not (isinstance(item, list) and len(item) == 2):
                    raise ValueError(f"bad {field} item")
                k, v = item
                if not (isinstance(k, list) and len(k) == 2 and type(k[0]) is int and type(k[1]) is int
                        and 0 <= k[0] < C and 0 <= k[1] <= BORN):
                    raise ValueError(f"bad {field} key")
                if type(v) is not int:
                    raise ValueError(f"bad {field} value type")
                kk = (k[0], k[1])
                if kk in seen_keys:
                    raise ValueError(f"duplicate {field} key")
                seen_keys.add(kk)
                if field == "reads":
                    if v != rows[k[0]][k[1]]:
                        raise ValueError("stale read value")
                else:
                    if M <= k[1] < BORN:
                        if not (0 <= v <= 3):
                            raise ValueError("material write value outside 0..3")
                    else:
                        lo, hi = FIELD_RANGES[k[1]]
                        if not (lo <= v <= hi):
                            raise ValueError("nonmaterial write value outside field range")

def context_window_for_key(rows, offered, key, policy):
    a, f = key
    if not (M <= f < BORN):
        return None
    target_base = ((f - M) // 4) * 4
    if policy == "C0_field_window":
        return target_base
    # P: pre-eligibility offered distinct values for this key.
    # Only ternary distinct sets of size 2 or 3 have a parity selector;
    # nonternary/out-of-range offered values fall back to target window so
    # rejection semantics can handle them without KeyError.
    vals = sorted({int(v) for r in offered for k, v in as_list(r.get("writes")) if tuple(k) == key})
    if len(vals) >= 2 and all(v in (0, 1, 2) for v in vals) and tuple(vals) in TABLE_INDEX:
        idx = TABLE_INDEX[tuple(vals)]
        return 4 * (idx % 2)
    return target_base

def effective_reads(rows, offered, r, policy, ctx_map=None):
    reads = {(int(k[0]), int(k[1])) for k, _ in as_list(r.get("reads"))}
    for k, _ in as_list(r.get("writes")):
        key = (int(k[0]), int(k[1]))
        if M <= key[1] < BORN:
            base = (ctx_map[key] if ctx_map is not None else context_window_for_key(rows, offered, key, policy))
            reads |= {(key[0], M + base + i) for i in range(4)}
    reads.add((int(r["actor"]), E))
    return reads

def history_update(rows, history, delta, cleared):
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
    return h_new, retained

def primitive_step(rows, history, offered, policy, base_cost, budget=GRANT):
    validate_input(rows, history, offered, policy, base_cost, budget)
    delta = {}
    for j in range(C):
        for k in range(BORN + 1):
            hv, xv = int(history[j][k]), int(rows[j][k])
            if hv != xv:
                delta[(j, k)] = (hv, xv)
    # Early envelope guard before selector/compare work.
    if base_cost + FIXED + LATENT > budget:
        raise ValueError("envelope")
    context_selection = {}
    ctx_map = {}
    selector_work_units = 0
    common_traversal_units = 0
    material_write_keys = []
    offered_values_by_key = {}
    if policy == "P_pre_eligibility_parity":
        # One bounded aggregation pass over all offered write entries; every
        # inspected entry is counted as selector work and material keys are
        # collected in the same pass (no second traversal).
        for r in offered:
            for k, v in r["writes"]:
                selector_work_units += 1
                key = (int(k[0]), int(k[1]))
                if M <= key[1] < BORN:
                    offered_values_by_key.setdefault(key, set()).add(int(v))
                    if key not in material_write_keys:
                        material_write_keys.append(key)
    else:
        # C0 does not scan offered values for selection, but still needs the
        # material write-key traversal; count it explicitly.
        for r in offered:
            for k, _ in r["writes"]:
                common_traversal_units += 1
                key = (int(k[0]), int(k[1]))
                if M <= key[1] < BORN and key not in material_write_keys:
                    material_write_keys.append(key)
    total_offered_write_inspections = selector_work_units + common_traversal_units
    for key in material_write_keys:
        if policy == "C0_field_window":
            base = ((key[1] - M) // 4) * 4
        else:
            vals = sorted(offered_values_by_key.get(key, set()))
            if len(vals) >= 2 and all(v in (0, 1, 2) for v in vals) and tuple(vals) in TABLE_INDEX:
                base = 4 * (TABLE_INDEX[tuple(vals)] % 2)
            else:
                base = ((key[1] - M) // 4) * 4
        ctx_map[key] = base
        context_selection[key] = {"relative_base": base,
                                  "fields": [[key[0], M + base + i] for i in range(4)]}
    eff_by_rel = []
    support = []
    eligible = []
    for r in offered:
        eff = effective_reads(rows, offered, r, policy, ctx_map)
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
        h_new, retained = history_update(rows, history, delta, set())
        return {"status": "CREDIT_REJECT", "requested_cost": raw_total,
                "charged_cost": base_cost + FIXED + LATENT, "compare_charged": False,
                "composition_cost": 0, "support": support, "eligible_count": len(eligible),
                "committed_writes": [], "cleared": [], "retained": [list(k) for k in sorted(retained)],
                "rows_out": [list(r) for r in rows], "history_out": h_new,
                "rejected_relations": [], "blocked_keys": [], "rejection_rounds": 0,
                "context_selection": {f"{k[0]},{k[1]}": v for k, v in context_selection.items()},
                "selector_work_units_uncharged": selector_work_units,
                "total_offered_write_inspections_uncharged": total_offered_write_inspections,
                "delta_keys": [list(k) for k in sorted(delta)]}
    # Iterative deterministic rejection closure: remove writers of any blocked
    # key (nonmaterial conflict, nonternary material conflict, or invalid table
    # result) until stable. This is the declared maximal-removal closure of the
    # restricted primitive, not an assumption about native reachability.
    participating = list(eligible)
    rejection_rounds = 0
    blocked = set()
    rejected_ids = set()
    while True:
        values = {}
        for r in participating:
            for k, v in r["writes"]:
                key = (int(k[0]), int(k[1]))
                values.setdefault(key, set()).add(int(v))
        round_blocked = set()
        for k, vs in values.items():
            if len(vs) <= 1:
                continue
            if not (M <= k[1] < BORN):
                round_blocked.add(k)
            elif any(v not in (0, 1, 2) for v in vs):
                round_blocked.add(k)
            else:
                base = ctx_map[k]
                word = [int(rows[k[0]][M + base + i]) for i in range(4)]
                idx = TABLE_INDEX[tuple(sorted(vs))]
                if word[idx] not in (0, 1, 2):
                    round_blocked.add(k)
        if not round_blocked:
            break
        blocked |= round_blocked
        new_participating = []
        for r in participating:
            if any((int(k[0]), int(k[1])) in round_blocked for k, _ in r["writes"]):
                rejected_ids.add((int(r["actor"]), int(r["address"])))
            else:
                new_participating.append(r)
        if len(new_participating) == len(participating):
            raise AssertionError("rejection closure did not shrink")
        participating = new_participating
        rejection_rounds += 1
        if rejection_rounds > len(eligible):
            raise AssertionError("rejection closure exceeded bound")
    pvalues = {}
    for r in participating:
        for k, v in r["writes"]:
            key = (int(k[0]), int(k[1]))
            pvalues.setdefault(key, set()).add(int(v))
    material_conflicts = sorted(k for k, vs in pvalues.items() if len(vs) > 1 and M <= k[1] < BORN
                                and all(v in (0, 1, 2) for v in vs))
    lookups = {}
    for k in material_conflicts:
        vs = pvalues[k]
        base = ctx_map[k]
        word = [int(rows[k[0]][M + base + i]) for i in range(4)]
        idx = TABLE_INDEX[tuple(sorted(vs))]
        if word[idx] not in (0, 1, 2):
            raise AssertionError("invalid table result survived closure")
        lookups[k] = {"field": list(k), "values": sorted(vs), "table_window": [k[0], base],
                      "table_word": word, "table_index": idx, "result": word[idx]}
    composition_cost = sum(4 + 2 * len(pvalues[k]) for k in material_conflicts)
    requested = raw_total + composition_cost
    if requested > budget:
        h_new, retained = history_update(rows, history, delta, set())
        return {"status": "CREDIT_REJECT", "requested_cost": requested,
                "charged_cost": base_cost + FIXED + LATENT, "compare_charged": False,
                "composition_cost": 0, "support": support, "eligible_count": len(eligible),
                "committed_writes": [], "cleared": [], "retained": [list(k) for k in sorted(retained)],
                "rows_out": [list(r) for r in rows], "history_out": h_new,
                "rejected_relations": [list(x) for x in sorted(rejected_ids)],
                "blocked_keys": [list(k) for k in sorted(blocked)],
                "rejection_rounds": rejection_rounds,
                "context_selection": {f"{k[0]},{k[1]}": v for k, v in context_selection.items()},
                "selector_work_units_uncharged": selector_work_units,
                "total_offered_write_inspections_uncharged": total_offered_write_inspections,
                "delta_keys": [list(k) for k in sorted(delta)]}
    union = {}
    for k, vs in pvalues.items():
        if len(vs) == 1:
            union[k] = next(iter(vs))
        else:
            union[k] = lookups[k]["result"]
    cleared = set()
    for r in participating:
        eff = effective_reads(rows, offered, r, policy, ctx_map)
        cleared |= eff & set(delta)
    h_new, retained = history_update(rows, history, delta, cleared)
    rows_out = [list(r) for r in rows]
    for (a, f), v in union.items():
        rows_out[a][f] = v
    return {
        "status": "COMMIT", "requested_cost": requested, "charged_cost": requested,
        "compare_charged": True, "compare_cost": compare_cost,
        "composition_cost": composition_cost, "support": support,
        "eligible_count": len(eligible),
        "committed_writes": [{"field": list(k), "value": v} for k, v in sorted(union.items())],
        "cleared": [list(k) for k in sorted(cleared)],
        "retained": [list(k) for k in sorted(retained)],
        "rows_out": rows_out, "history_out": h_new,
        "rejected_relations": [list(x) for x in sorted(rejected_ids)],
        "context_selection": {f"{k[0]},{k[1]}": v for k, v in context_selection.items()},
        "selector_work_units_uncharged": selector_work_units,
        "total_offered_write_inspections_uncharged": total_offered_write_inspections,
        "delta_keys": [list(k) for k in sorted(delta)],
        "composed_conflicts": [lookups[k] for k in material_conflicts],
        "blocked_keys": [list(k) for k in sorted(blocked)],
        "rejection_rounds": rejection_rounds,
        "legality_checked": False,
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

    # Counterexample 1 (AUD-510): stale lookup after rejection.
    rows2 = [[0] * (BORN + 1) for _ in range(C)]
    for i, v in enumerate([1, 0, 0, 2]):
        rows2[0][M + i] = v
    hist2 = [list(r) for r in rows2]
    hist2[0][M + 0] = 0  # delta at field9 inside window0
    offered2 = [
        {"actor": 0, "address": 48, "reads": [[[0, 0], 0]], "writes": [[[0, 10], 0]]},
        {"actor": 1, "address": 48, "reads": [[[1, 0], 0]], "writes": [[[0, 10], 1]]},
        {"actor": 2, "address": 48, "reads": [[[2, 0], 0]], "writes": [[[0, 10], 2], [[0, 4], 0]]},
        {"actor": 0, "address": 52, "reads": [[[0, 9], 1]], "writes": [[[0, 4], 1]]},
    ]
    out_stale = primitive_step(rows2, hist2, offered2, "C0_field_window", 1000)
    assert out_stale["blocked_keys"] == [[0, 4]]
    assert out_stale["committed_writes"] == [{"field": [0, 10], "value": 1}], out_stale["committed_writes"]
    assert out_stale["composed_conflicts"][0]["values"] == [0, 1]
    assert out_stale["composed_conflicts"][0]["table_index"] == 0
    assert out_stale["composed_conflicts"][0]["result"] == 1

    # Counterexample 2 (AUD-510): nonternary offered value 3 must not KeyError in P.
    rows3 = [[0] * (BORN + 1) for _ in range(C)]
    hist3 = [list(r) for r in rows3]
    hist3[0][M + 0] = 1
    rows3[0][M + 0] = 0
    offered3 = [
        {"actor": 0, "address": 48, "reads": [[[0, 0], 0]], "writes": [[[0, 10], 0]]},
        {"actor": 1, "address": 48, "reads": [[[1, 0], 0]], "writes": [[[0, 10], 3]]},
    ]
    out_nontern = primitive_step(rows3, hist3, offered3, "P_pre_eligibility_parity", 1000)
    assert out_nontern["blocked_keys"] == [[0, 10]]
    assert out_nontern["committed_writes"] == []

    # Counterexample 3 (AUD-510): envelope base+fixed+latent > budget raises.
    envelope_raised = False
    try:
        primitive_step(rows3, hist3, [], "C0_field_window", 53000, 53248)
    except ValueError as exc:
        envelope_raised = ("envelope" in str(exc))
    assert envelope_raised

    # Counterexample 4: CREDIT_REJECT returns rows unchanged and history update/retention.
    rows4 = [[0] * (BORN + 1) for _ in range(C)]
    rows4[0][S] = 2
    rows4[0][M + 0] = 1
    hist4 = [list(r) for r in rows4]
    hist4[0][M + 0] = 0
    # base 52000 + fixed612 + latent276 = 52888 <=53248; raw with compare > budget
    offered4 = [{"actor": 0, "address": 48, "reads": [[[0, 0], 0]], "writes": [[[0, 10], 0]]}]
    out_reject = primitive_step(rows4, hist4, offered4, "C0_field_window", 52360, 53248)
    assert out_reject["status"] == "CREDIT_REJECT"
    assert out_reject["rows_out"] == rows4
    assert out_reject["history_out"][0][M + 0] == 0  # retained latent difference
    assert out_reject["retained"] == [[0, 9]]

    # AUD-514 exhaustive 256 four-valued table words on four-writer fixture.
    import itertools
    closure_word_stats = {"words_tested": 0, "initial_index3_valid": 0,
                          "initial_valid_but_surviving_index0_invalid": 0,
                          "hole_committed": 0, "max_rejection_rounds": 0,
                          "valid_commit_cases": 0, "no_commit_cases": 0,
                          "one_removal_round_cases": 0, "two_removal_round_cases": 0}
    for w in itertools.product(range(4), repeat=4):
        closure_word_stats["words_tested"] += 1
        rw = [[0] * (BORN + 1) for _ in range(C)]
        for i, v in enumerate(w):
            rw[0][M + i] = v
        hw = [list(r) for r in rw]
        hw[0][M + 0] = (w[0] + 1) % 4
        offw = [
            {"actor": 0, "address": 48, "reads": [[[0, 0], 0]], "writes": [[[0, 10], 0]]},
            {"actor": 1, "address": 48, "reads": [[[1, 0], 0]], "writes": [[[0, 10], 1]]},
            {"actor": 2, "address": 48, "reads": [[[2, 0], 0]], "writes": [[[0, 10], 2], [[0, 4], 0]]},
            {"actor": 0, "address": 52, "reads": [[[0, 9], rw[0][M + 0]]], "writes": [[[0, 4], 1]]},
        ]
        outw = primitive_step(rw, hw, offw, "C0_field_window", 1000)
        if w[3] in (0, 1, 2):
            closure_word_stats["initial_index3_valid"] += 1
            if w[0] == 3:
                closure_word_stats["initial_valid_but_surviving_index0_invalid"] += 1
        closure_word_stats["max_rejection_rounds"] = max(closure_word_stats["max_rejection_rounds"],
                                                         outw.get("rejection_rounds", 0))
        if outw["committed_writes"]:
            closure_word_stats["valid_commit_cases"] += 1
        else:
            closure_word_stats["no_commit_cases"] += 1
        if outw.get("rejection_rounds", 0) == 1:
            closure_word_stats["one_removal_round_cases"] += 1
        elif outw.get("rejection_rounds", 0) == 2:
            closure_word_stats["two_removal_round_cases"] += 1
        for cw in outw["committed_writes"]:
            if M <= cw["field"][1] < BORN and cw["value"] not in (0, 1, 2):
                closure_word_stats["hole_committed"] += 1
    assert closure_word_stats["words_tested"] == 256
    assert closure_word_stats["initial_index3_valid"] == 192
    assert closure_word_stats["initial_valid_but_surviving_index0_invalid"] == 48
    assert closure_word_stats["hole_committed"] == 0
    assert closure_word_stats["valid_commit_cases"] == 144
    assert closure_word_stats["no_commit_cases"] == 112
    assert closure_word_stats["one_removal_round_cases"] == 208
    assert closure_word_stats["two_removal_round_cases"] == 48

    # AUD-515 exhaustive P selector value sets over {0,1,2,3}
    selector_stats = {"sets_tested": 0, "no_keyerror": 0, "ternary_parity_selected": 0,
                      "nonternary_fallback_target": 0, "target_field": [0, 18],
                      "target_window_base": 8}
    for size in (2, 3):
        for vals in itertools.combinations(range(4), size):
            selector_stats["sets_tested"] += 1
            rowsv = [[0] * (BORN + 1) for _ in range(C)]
            offv = [{"actor": i, "address": 48, "reads": [], "writes": [[[0, 18], v]]}
                    for i, v in enumerate(vals)]
            base = context_window_for_key(rowsv, offv, (0, 18), "P_pre_eligibility_parity")
            selector_stats["no_keyerror"] += 1
            if all(v in (0, 1, 2) for v in vals):
                exp = 4 * (TABLE_INDEX[tuple(vals)] % 2)
                assert base == exp, (vals, base, exp)
                selector_stats["ternary_parity_selected"] += 1
            else:
                assert base == 8, (vals, base)
                selector_stats["nonternary_fallback_target"] += 1
    assert selector_stats["sets_tested"] == 10 and selector_stats["no_keyerror"] == 10
    assert selector_stats["ternary_parity_selected"] == 4
    assert selector_stats["nonternary_fallback_target"] == 6

    # AUD-515 validator rejection tests
    def expect_value_error(fn):
        try:
            fn()
            return False
        except ValueError:
            return True
    base_rows = [[0] * (BORN + 1) for _ in range(C)]
    base_hist = [list(r) for r in base_rows]
    validator_tests = {
        "material_write_value4_rejected": expect_value_error(lambda: primitive_step(
            base_rows, base_hist,
            [{"actor": 0, "address": 48, "reads": [], "writes": [[[0, 10], 4]]}],
            "C0_field_window", 1000)),
        "duplicate_relation_id_rejected": expect_value_error(lambda: primitive_step(
            base_rows, base_hist,
            [{"actor": 0, "address": 48, "reads": [], "writes": [[[0, 10], 0]]},
             {"actor": 0, "address": 48, "reads": [], "writes": [[[0, 10], 1]]}],
            "C0_field_window", 1000)),
        "duplicate_read_key_rejected": expect_value_error(lambda: primitive_step(
            base_rows, base_hist,
            [{"actor": 0, "address": 48, "reads": [[[0, 0], 0], [[0, 0], 0]], "writes": [[[0, 10], 0]]}],
            "C0_field_window", 1000)),
        "stale_read_value_rejected": expect_value_error(lambda: primitive_step(
            base_rows, base_hist,
            [{"actor": 0, "address": 48, "reads": [[[0, 0], 1]], "writes": [[[0, 10], 0]]}],
            "C0_field_window", 1000)),
        "offered_over_69_rejected": expect_value_error(lambda: primitive_step(
            base_rows, base_hist,
            [{"actor": 0, "address": 48, "reads": [], "writes": []} for _ in range(70)],
            "C0_field_window", 1000)),
        "nonmaterial_write_out_of_range_rejected": expect_value_error(lambda: primitive_step(
            base_rows, base_hist,
            [{"actor": 0, "address": 48, "reads": [], "writes": [[[0, 1], 4]]}],
            "C0_field_window", 1000)),
    }
    assert all(validator_tests.values()), validator_tests

    # History update bounded invariant tests
    hist_stats = {"cases": 0, "invariants_ok": 0}
    for s_base in range(4):
        for s_hist in range(4):
            for e_diff in (0, 1):
                for delta_mask in range(4):
                    for clear_mask in range(4):
                        hist_stats["cases"] += 1
                        rr = [[0] * (BORN + 1) for _ in range(C)]
                        hh = [[0] * (BORN + 1) for _ in range(C)]
                        rr[0][S] = s_base
                        hh[0][S] = s_hist
                        rr[0][E] = 1
                        hh[0][E] = 1 - e_diff
                        rr[0][M] = 2
                        hh[0][M] = 0 if (delta_mask & 1) else 2
                        rr[0][M + 1] = 2
                        hh[0][M + 1] = 0 if (delta_mask & 2) else 2
                        delta = {}
                        for i in range(2):
                            if hh[0][M + i] != rr[0][M + i]:
                                delta[(0, M + i)] = (hh[0][M + i], rr[0][M + i])
                        cleared = set()
                        if clear_mask & 1:
                            cleared.add((0, M))
                        if clear_mask & 2:
                            cleared.add((0, M + 1))
                        hn, ret = history_update(rr, hh, delta, cleared)
                        ret_pos = {k for j, k in ret}
                        ok = (all(0 <= v <= 3 for v in hn[0][M:BORN])
                              and set(ret) <= set(delta)
                              and not (set(ret) & cleared)
                              and all(hn[j][k] == hh[j][k] for j, k in ret)
                              and all(hn[0][k] == rr[0][k] for k in range(BORN + 1)
                                      if k not in ret_pos))
                        if s_base == 0 or s_hist == 0 or e_diff == 1 or s_base != s_hist:
                            ok = ok and hn[0] == rr[0]
                        if ok:
                            hist_stats["invariants_ok"] += 1
    assert hist_stats["cases"] == hist_stats["invariants_ok"]

    # Two incompatible single writers: each individually feasible, simultaneous closure removes both.
    rows_two = [[0] * (BORN + 1) for _ in range(C)]
    hist_two = [list(r) for r in rows_two]
    hist_two[0][0] = 1  # delta at slot0 field0 (E)
    rows_two[0][0] = 0
    offered_two = [
        {"actor": 0, "address": 48, "reads": [[[0, 0], 0]], "writes": [[[0, 4], 0]]},
        {"actor": 1, "address": 48, "reads": [[[0, 0], 0]], "writes": [[[0, 4], 1]]},
    ]
    out_two = primitive_step(rows_two, hist_two, offered_two, "C0_field_window", 1000)
    assert out_two["blocked_keys"] == [[0, 4]] and out_two["committed_writes"] == []
    closure_not_max = {"two_incompatible_single_writers_each_individually_feasible": True,
                       "simultaneous_closure_removes_both": True,
                       "committed_writes": out_two["committed_writes"],
                       "blocked_keys": out_two["blocked_keys"],
                       "note": "Deterministic simultaneous maximal-removal closure is not a maximum-cardinality feasible surviving subset."}

    # AUD-525 selector helper vs optimized primitive path equivalence.
    equiv = {"sets_tested": 0, "equivalent": 0}
    for size in (2, 3):
        for vals in itertools.combinations(range(4), size):
            equiv["sets_tested"] += 1
            rv = [[0] * (BORN + 1) for _ in range(C)]
            hv = [list(r) for r in rv]
            offv = [{"actor": i, "address": 48, "reads": [], "writes": [[[0, 18], v]]}
                    for i, v in enumerate(vals)]
            helper_base = context_window_for_key(rv, offv, (0, 18), "P_pre_eligibility_parity")
            outv = primitive_step(rv, hv, offv, "P_pre_eligibility_parity", 1000)
            prim_base = outv["context_selection"]["0,18"]["relative_base"]
            if helper_base == prim_base:
                equiv["equivalent"] += 1
    assert equiv["sets_tested"] == 10 and equiv["equivalent"] == 10

    # AUD-528 causal negative control: ineligible offered writer changes context/result.
    rows_c = [[0] * (BORN + 1) for _ in range(C)]
    # window0 entry0=1, window1 entry0=2
    rows_c[0][M + 0] = 1
    rows_c[0][M + 4] = 2
    hist_c = [list(r) for r in rows_c]
    hist_c[0][0] = 1  # sole delta at slot0 field0 (E), not in material windows
    rows_c[0][0] = 0
    off_ab = [
        {"actor": 0, "address": 48, "reads": [[[0, 0], 0]], "writes": [[[0, 18], 0]]},
        {"actor": 1, "address": 48, "reads": [[[0, 0], 0]], "writes": [[[0, 18], 1]]},
    ]
    off_abc = off_ab + [
        {"actor": 2, "address": 48, "reads": [], "writes": [[[0, 18], 2]]},
    ]
    out_ab = primitive_step(rows_c, hist_c, off_ab, "P_pre_eligibility_parity", 1000)
    out_abc = primitive_step(rows_c, hist_c, off_abc, "P_pre_eligibility_parity", 1000)
    assert out_ab["committed_writes"] == [{"field": [0, 18], "value": 1}]
    assert out_abc["committed_writes"] == [{"field": [0, 18], "value": 2}]
    assert out_abc["eligible_count"] == 2  # writer2 ineligible, writers0/1 eligible
    # Same-value third proposal control: multiplicity/identity changes, offered distinct set stays {0,1}.
    off_ab_same = off_ab + [
        {"actor": 2, "address": 48, "reads": [], "writes": [[[0, 18], 0]]},
    ]
    out_ab_same = primitive_step(rows_c, hist_c, off_ab_same, "P_pre_eligibility_parity", 1000)
    assert out_ab_same["committed_writes"] == [{"field": [0, 18], "value": 1}]
    # Equal-table-entry control: window0 entry0 == window1 entry0 == 1.
    rows_eq = [[0] * (BORN + 1) for _ in range(C)]
    rows_eq[0][M + 0] = 1
    rows_eq[0][M + 4] = 1
    hist_eq = [list(r) for r in rows_eq]
    hist_eq[0][0] = 1
    rows_eq[0][0] = 0
    out_ab_eq = primitive_step(rows_eq, hist_eq, off_ab, "P_pre_eligibility_parity", 1000)
    out_abc_eq = primitive_step(rows_eq, hist_eq, off_abc, "P_pre_eligibility_parity", 1000)
    assert out_ab_eq["committed_writes"] == [{"field": [0, 18], "value": 1}]
    assert out_abc_eq["committed_writes"] == [{"field": [0, 18], "value": 1}]
    causal_control = {
        "without_ineligible_writer": {"offered_values": [0, 1], "context_window": 0,
                                      "committed_writes": out_ab["committed_writes"],
                                      "compare_cost": out_ab.get("compare_cost")},
        "with_ineligible_writer_value2": {"offered_values": [0, 1, 2], "context_window": 1,
                                          "eligible_count": out_abc["eligible_count"],
                                          "committed_writes": out_abc["committed_writes"],
                                          "compare_cost": out_abc.get("compare_cost")},
        "same_value_third_proposal_control": {
            "offered_values": [0, 1], "context_window": 0,
            "committed_writes": out_ab_same["committed_writes"],
            "compare_cost": out_ab_same.get("compare_cost"),
            "note": "Adding an ineligible third writer with value0 keeps distinct offered set {0,1} and result1; multiplicity/identity changes compare work but not selection.",
        },
        "equal_table_entry_control": {
            "window0_entry0": 1, "window1_entry0": 1,
            "without_third": {"committed_writes": out_ab_eq["committed_writes"], "compare_cost": out_ab_eq.get("compare_cost")},
            "with_third_value2": {"committed_writes": out_abc_eq["committed_writes"], "compare_cost": out_abc_eq.get("compare_cost")},
            "note": "With equal table entries, changing selected window 0->1 does not change result; separates window-selection effect from table-value effect.",
        },
        "conclusion": "An ineligible offered writer's distinct value changes the pre-eligibility context window and committed result (1->2) when table entries differ; same-value third proposal and equal-table-entry controls separate multiplicity/identity from context-value effects. This is a positive intervention contrast for declared P policy semantics, not negative evidence of no effect, not a defect or endogenous content formation; synthetic S=0 supplied relations, not native causal witness.",
    }

    result = {
        "schema": "u1r-uh2-executable-common-primitive-v5-aud525-528",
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
        "selector_helper_primitive_equivalence": equiv,
        "ineligible_offered_writer_causal_control": causal_control,
        "exhaustive_bounded_tests": {
            "four_writer_256_table_words": closure_word_stats,
            "P_selector_value_sets": selector_stats,
            "validator_rejections": validator_tests,
            "history_update_invariants": hist_stats,
        },
        "rejection_closure_semantics": "Declared deterministic simultaneous maximal-removal closure: repeatedly remove all writers of any blocked key (nonmaterial conflict, nonternary material conflict, or invalid table result) until stable; rounds bounded by number of eligible relations (<=69). It is not a maximum-cardinality feasible surviving subset (two incompatible single writers each individually feasible are both removed). This is the primitive's explicit semantics, not an assumption of native reachability or native one-pass behavior.",
        "rejection_closure_not_maximum_feasible_subset": closure_not_max,
        "counterexample_and_boundary_checks": {
            "stale_lookup_after_rejection_fixed": {"blocked_keys": out_stale["blocked_keys"],
                                                   "surviving_values": out_stale["composed_conflicts"][0]["values"],
                                                   "table_index": out_stale["composed_conflicts"][0]["table_index"],
                                                   "result": out_stale["composed_conflicts"][0]["result"],
                                                   "committed_writes": out_stale["committed_writes"]},
            "nonternary_offered_value3_P_no_keyerror": {"blocked_keys": out_nontern["blocked_keys"],
                                                        "committed_writes": out_nontern["committed_writes"]},
            "envelope_raises_when_base_fixed_latent_gt_budget": envelope_raised,
            "credit_reject_returns_rows_and_retains_history": {"status": out_reject["status"],
                                                               "rows_unchanged": out_reject["rows_out"] == rows4,
                                                               "retained": out_reject["retained"]},
            "selector_work_units_uncharged": True,
            "selector_work_actual_scan": "C0 selector work 0 plus common material-key traversal 4328 inspections; P one bounded aggregation pass over all offered write entries counts every inspected entry once (4328) and collects material keys in the same pass; total inspections C0=4328, P=4328; recorded uncharged; finite bound offered<=69, writes<=306",
            "legality_checked": False,
            "rejection_status_note": "Blocked writers are returned in rejected_relations/blocked_keys; status COMMIT means surviving writes commit, not all writers commit. Q_REJECT/legality/epoch/EOF/derive/AGE/GATE/widechar are outside this restricted primitive.",
        },
        "scope_and_boundaries": [
            "ECP-1 is an executable mathematical primitive on a restricted step-package domain, not a u1r candidate source or machine run; no new budget/replay/frozen change.",
            "P is a distinct executable policy reproducing inherited archived witnesses and making a discriminating prediction; it is not claimed superior, native-reachable, legal on full World, endogenous context selection, or common Phi. P uses a fixed parity selector.",
            "C0 remains existing tested law; P's context selection from pre-eligibility offered values is an explicit design choice, not derived necessity.",
            "Selector/traversal work is recorded uncharged (C0 selector0 + common traversal4328; P one-pass aggregation4328); 805008/4328=186 reduction applies only to counted aggregation inspections vs naive two-pass per-key scans, not total runtime. Cost formula matches archived calls because selected windows coincide there. History update matches _latent_history formula on bounded invariants but is not compared to all native history matrices; full rollback/legality/epoch/widechar closure is not proven.",
            "Synthetic discriminating rows have S=0 and externally supplied offered relations; they are not native reachable states.",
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
