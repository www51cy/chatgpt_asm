#!/usr/bin/env python3
"""Bounded finite-state closure model with content-derived relations, delta
derived from base/history, actual cost/commit/history successor, input/resource
conditions, and paired model intervention. Zero actual machine transitions:
no u1r step/advance/evolve; pure model functions tested on archived evidence."""
import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = Path(__file__).resolve().parent / "bounded_finite_closure.json"
FIXED_PREREG = "artifacts/U1_R_UNIFIED/unified_history_v2/candidate_prereg.json"
CONT_PREREG = "artifacts/U1_R_UNIFIED/unified_history_v2/continuous_prereg.json"
WIDE_PREREG = "artifacts/U1_R_UNIFIED/unified_history_v2/widechar_prereg.json"
RESULTS = {
    "fixed": "artifacts/U1_R_UNIFIED/unified_history_v2/validation_8_result.json",
    "continuous": "artifacts/U1_R_UNIFIED/unified_history_v2/continuous_validation_8_result.json",
    "widechar": "artifacts/U1_R_UNIFIED/unified_history_v2/widechar_validation_6_result.json",
}
M, BORN, C, GRANT = 9, 101, 3, 53248
E, S = 0, 1
FIXED_HISTORY_COST = 2 * C * 102
LATENT_COST = C * (BORN - M)
TABLE_INDEX = {(0, 1): 0, (0, 2): 1, (1, 2): 2, (0, 1, 2): 3}

def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for c in iter(lambda: f.read(1 << 20), b""):
            h.update(c)
    return h.hexdigest()

def as_list(x):
    return [] if x is None else (x if isinstance(x, list) else [x])

def main():
    sys.path.insert(0, str(ROOT / "bases/U1-R/src"))
    from u1r import state as st, relations as relmod, physics, resources, combination_v1 as clr

    def closure_step(state):
        rows = [list(r) for r in state["rows"]]
        history = [list(r) for r in state["history"]]
        tick, tape, cursor, credit = state["tick"], list(state["tape"]), state["cursor"], state["credit"]
        profile = state["profile"]
        if cursor == len(tape):
            raise EOFError("EOForc")
        token = tape[cursor]
        active = tuple(j for j in range(C) if rows[j][S] in (2, 3))
        occ = tuple(j for j in range(C) if rows[j][S])
        for j in active:
            rows = physics.input_one(rows, j, token, active)
        after_input = [list(r) for r in rows]
        releases = []
        for j in occ:
            rows, kill = physics.age_one(rows, j, tick, occ)
            releases.extend(kill)
        gates = []
        for j in active:
            rows, e = physics.gate_one(rows, j, active)
            if e is not None:
                gates.append(tuple(e))
        X = tuple(tuple(r) for r in rows)
        # relations derived from content via frozen derive (pure)
        windows = range(48 if profile == "compat" else 0, 92, 4)
        rels = []
        for j in active:
            for k in windows:
                r = relmod.derive(X, j, k, tick, occ, active)
                if r is not None:
                    rels.append(r)
        rels = tuple(rels)
        def eff(r):
            reads = {k for k, _ in r.reads}
            for k, _ in r.writes:
                if M <= k[1] < BORN:
                    bo = ((k[1] - M) // 4) * 4
                    reads |= {(k[0], M + bo + i) for i in range(4)}
            reads.add((r.actor, E))
            return reads
        base_cost = resources.work_cost(active, occ, token, windows)
        resources.arithmetic_usage(active, token, releases)
        compare_cost = sum(1 + len(eff(r)) for r in rels)
        delta = {}
        for j in range(C):
            for k in range(BORN + 1):
                hv, xv = int(history[j][k]), int(X[j][k])
                if hv != xv:
                    delta[(j, k)] = (hv, xv)
        raw = base_cost + FIXED_HISTORY_COST + compare_cost + LATENT_COST
        if base_cost + FIXED_HISTORY_COST + LATENT_COST > GRANT:
            raise ValueError("envelope")
        support = []
        eligible = []
        status = None
        requested = raw
        charged = base_cost + FIXED_HISTORY_COST + LATENT_COST
        compare_charged = False
        comp_charged = 0
        rows_out = X
        ledger_cleared = set()
        participating = []
        material_conflicts = []
        lookups = []
        union = {}
        if raw > GRANT:
            status = "CREDIT_REJECT"
        else:
            for r in rels:
                keys = eff(r) & set(delta)
                dec = bool(r.writes and keys)
                support.append((r.actor, r.address,
                                tuple((key, *delta[key]) for key in sorted(keys)), dec))
                if dec:
                    eligible.append(r)
            # iterative deterministic rejection closure over eligible relations
            part = list(eligible)
            blocked = set()
            rounds = 0
            while True:
                vals = {}
                for r in part:
                    for k, v in r.writes:
                        vals.setdefault(k, set()).add(int(v))
                rblocked = set()
                for k, vs in vals.items():
                    if len(vs) <= 1:
                        continue
                    if not (M <= k[1] < BORN):
                        rblocked.add(k)
                    elif any(v not in (0, 1, 2) for v in vs):
                        rblocked.add(k)
                    else:
                        bo = ((k[1] - M) // 4) * 4
                        word = [int(X[k[0]][M + bo + i]) for i in range(4)]
                        idx = TABLE_INDEX[tuple(sorted(vs))]
                        if word[idx] not in (0, 1, 2):
                            rblocked.add(k)
                if not rblocked:
                    break
                blocked |= rblocked
                nxt = [r for r in part if not any(k in rblocked for k, _ in r.writes)]
                if len(nxt) == len(part):
                    raise AssertionError("closure no shrink")
                part = nxt
                rounds += 1
                if rounds > len(eligible):
                    raise AssertionError("closure rounds bound")
            pvalues = {}
            for r in part:
                for k, v in r.writes:
                    pvalues.setdefault(k, set()).add(int(v))
            material_conflicts = sorted(k for k, vs in pvalues.items()
                                        if len(vs) > 1 and M <= k[1] < BORN
                                        and all(v in (0, 1, 2) for v in vs))
            for k in material_conflicts:
                vs = pvalues[k]
                bo = ((k[1] - M) // 4) * 4
                word = [int(X[k[0]][M + bo + i]) for i in range(4)]
                idx = TABLE_INDEX[tuple(sorted(vs))]
                lookups.append({"field": list(k), "values": sorted(vs),
                                "table_window": [k[0], bo], "table_word": word,
                                "table_index": idx, "result": word[idx]})
            composition_cost = sum(4 + 2 * len(pvalues[k]) for k in material_conflicts)
            requested = raw + composition_cost
            if requested > GRANT:
                status = "CREDIT_REJECT"
                charged = base_cost + FIXED_HISTORY_COST + LATENT_COST
                compare_charged = False
                comp_charged = 0
                rows_out = X
                participating = part
            else:
                charged = requested
                compare_charged = True
                comp_charged = composition_cost
                for k, vs in pvalues.items():
                    union[k] = next(iter(vs)) if len(vs) == 1 else next(
                        x["result"] for x in lookups if tuple(x["field"]) == k)
                rows_out = st.patch(X, union)
                if not st.legal(rows_out, tick):
                    status = "Q_REJECT"
                    rows_out = X
                    union = {}
                    participating = part
                else:
                    status = "COMMIT"
                    participating = part
                    for r in participating:
                        ledger_cleared |= eff(r) & set(delta)
        h_new, retained = clr._latent_history(
            tuple(tuple(r) for r in history), X, delta, frozenset(ledger_cleared))
        next_state = {
            "rows": tuple(tuple(r) for r in rows_out),
            "history": tuple(tuple(r) for r in h_new),
            "tick": tick + 1,
            "tape": tuple(tape),
            "cursor": cursor + 1,
            "credit": GRANT - charged,
            "profile": profile,
        }
        event = {
            "status": status, "active": active, "releases": releases, "gates": gates,
            "base_cost": int(base_cost), "compare_cost": int(compare_cost),
            "composition_cost": int(comp_charged), "requested_cost": int(requested),
            "charged_cost": int(charged), "compare_charged": compare_charged,
            "support": [[int(a), int(b), [[list(k), int(h), int(x)] for k, h, x in keys], bool(d)]
                        for a, b, keys, d in support],
            "cleared": [list(k) for k in sorted(ledger_cleared)],
            "retained": [list(k) for k in sorted(retained)],
            "composed_conflicts": lookups,
            "committed_writes": [{"field": list(k), "value": int(v)} for k, v in sorted(union.items())],
            "rows_out": [list(r) for r in rows_out],
            "history_out": [list(r) for r in h_new],
            "delta_keys": [list(k) for k in sorted(delta)],
            "rejection_rounds": rounds if raw <= GRANT else 0,
            "blocked_keys": [list(k) for k in sorted(blocked)] if raw <= GRANT else [],
        }
        return next_state, event

    # Test closure model against existing native archived results for fixed/continuous/widechar seeds.
    test_sets = [
        ("fixed", FIXED_PREREG, RESULTS["fixed"], ["S_uh2_latent_retain", "S_uh2_rule_chain", "S_uh2_table_history_trigger"]),
        ("continuous", CONT_PREREG, RESULTS["continuous"], ["S_endogenous_cond_chain", "S_endogenous_no_table_write"]),
        ("widechar", WIDE_PREREG, RESULTS["widechar"], ["S_wide_absent_control", "S_wide_ascii_A", "S_wide_unicode_ming"]),
    ]
    test_results = []
    all_match = True
    for group, pre_path, res_path, seed_ids in test_sets:
        pr = json.loads((ROOT / pre_path).read_text(encoding="utf-8"))
        res = json.loads((ROOT / res_path).read_text(encoding="utf-8"))
        for sid in seed_ids:
            seed = pr["seeds"][sid]
            state = {
                "rows": tuple(tuple(int(x) for x in r) for r in seed["rows"]),
                "history": tuple(tuple(int(x) for x in r) for r in seed["history_rows"]),
                "tick": int(seed["tick"]), "tape": tuple(int(x) for x in seed["tape"]),
                "cursor": int(seed["cursor"]), "credit": int(seed["credit"]), "profile": seed["profile"],
            }
            archived_calls = as_list(res["events"][sid]["candidate"])
            per_step = []
            for idx, arch in enumerate(archived_calls):
                state, ev = closure_step(state)
                checks = {
                    "status": ev["status"] == arch.get("status"),
                    "committed_writes": ev["committed_writes"] == [
                        {"field": [int(w["field"][0]), int(w["field"][1])], "value": int(w["value"])}
                        for w in as_list(arch.get("committed_writes"))],
                    "cleared": ev["cleared"] == [[int(k[0]), int(k[1])] for k in as_list(arch.get("latent_cleared"))],
                    "retained": ev["retained"] == [[int(k[0]), int(k[1])] for k in as_list(arch.get("latent_retained"))],
                    "charged_cost": ev["charged_cost"] == int(arch.get("charged_cost")),
                    "rows_out": ev["rows_out"] == [list(r) for r in arch["image"]["world"]["base"]["rows"]],
                    "history_out": ev["history_out"] == [list(r) for r in arch["history_after"]],
                    "activation": ev["support"] == [
                        [int(a[0]), int(a[1]),
                         [[list(k[0]), int(k[1]), int(k[2])] for k in as_list(a[2])], bool(a[3])]
                        for a in as_list(arch.get("activation"))],
                }
                ok = all(checks.values())
                all_match = all_match and ok
                per_step.append({"step": idx, "ok": ok, "checks": checks})
            test_results.append({"group": group, "seed": sid, "steps": per_step})
    assert all_match, test_results

    # Explicit paired intervention with specified observable on archived fixed endpoint:
    # baseline history_after vs intervention history=base (delta removed), run closure model.
    fixed_res = json.loads((ROOT / RESULTS["fixed"]).read_text(encoding="utf-8"))
    c1 = as_list(fixed_res["events"]["S_uh2_rule_chain"]["candidate"])[-1]
    base_state = {
        "rows": tuple(tuple(int(x) for x in r) for r in c1["image"]["world"]["base"]["rows"]),
        "history": tuple(tuple(int(x) for x in r) for r in c1["history_after"]),
        "tick": int(c1["image"]["world"]["base"]["tick"]),
        "tape": tuple(int(x) for x in c1["image"]["world"]["base"]["tape"]),
        "cursor": int(c1["image"]["world"]["base"]["cursor"]),
        "credit": int(c1["image"]["world"]["base"]["credit"]),
        "profile": c1["image"]["world"]["base"]["profile"],
    }
    inter_state = dict(base_state)
    inter_state["history"] = base_state["rows"]
    _, ev_base = closure_step(base_state)
    _, ev_inter = closure_step(inter_state)
    observable = {
        "specified_observable": "eligible_count, activation decisions/keys, committed_writes, cleared, compare_cost, composition_cost, charged_cost",
        "baseline_with_delta_0_15": {"eligible_count": sum(1 for x in ev_base["support"] if x[3]),
                                     "support": ev_base["support"],
                                     "committed_writes": ev_base["committed_writes"],
                                     "cleared": ev_base["cleared"],
                                     "compare_cost": ev_base["compare_cost"],
                                     "composition_cost": ev_base["composition_cost"],
                                     "charged_cost": ev_base["charged_cost"]},
        "intervention_history_equals_base": {"eligible_count": sum(1 for x in ev_inter["support"] if x[3]),
                                             "support": ev_inter["support"],
                                             "committed_writes": ev_inter["committed_writes"],
                                             "cleared": ev_inter["cleared"],
                                             "compare_cost": ev_inter["compare_cost"],
                                             "composition_cost": ev_inter["composition_cost"],
                                             "charged_cost": ev_inter["charged_cost"]},
        "difference": "Baseline delta (0,15) activates actor0 addr0 and clears (0,15); intervention history=base removes delta and yields no activation/commit/clear while word availability remains.",
    }
    assert observable["baseline_with_delta_0_15"]["eligible_count"] == 1
    assert observable["intervention_history_equals_base"]["eligible_count"] == 0
    assert observable["intervention_history_equals_base"]["committed_writes"] == []

    result = {
        "schema": "u1r-uh2-bounded-finite-closure-v1",
        "zero_machine_transitions": True,
        "sources": {k: {"path": v, "sha256": sha(ROOT / v)} for k, v in {
            "fixed_prereg": FIXED_PREREG, "continuous_prereg": CONT_PREREG,
            "widechar_prereg": WIDE_PREREG, **RESULTS}.items()},
        "bounded_domain": {
            "profile": "unified", "tape_length": 3, "max_tick_tested": 2,
            "field_ranges": "state.legal validated rows/history; finite fixed tape/tick bound",
            "closure": "delta derived from base/history; relations derived from content via frozen relations.derive; input/AGE/GATE pure physics phases; cost via resources; iterative rejection closure; commit/legal check; history via _latent_history; successor tick/cursor/credit.",
            "not_full_world": "No unbounded tape/length claim; tick bound tested; no new admission.",
        },
        "archived_evidence_tests": test_results,
        "all_archived_tests_match": all_match,
        "paired_intervention": observable,
        "conclusions": [
            "Bounded finite closure reproduces all archived UH2 candidate calls for fixed/continuous/widechar seeds (status, activation support keys/decisions, committed writes, cleared/retained, costs, successor rows/history).",
            "Delta derived from base/history and relations derived from content; resource/input phases included; no hardcoded witness outputs.",
            "Paired intervention with specified observable shows delta (0,15) is necessary for fixed endpoint activation/commit/clear in this bounded state while rule availability remains; distinguishes conditional availability from reachable activation.",
            "Same-call contribution and later reuse remain distinct; productive contribution/necessity not inferred from value change or single intervention alone; no new machine admission or grid change.",
        ],
        "boundaries": [
            "Mathematical zero-transition closure model; no u1r step_uh2/advance/evolve called; tests use existing archived seeds/events as inputs and comparison.",
            "Bounded tape/tick/state subset; not full World closure, not new candidate source or natural run.",
            "GAP13/U10/common Phi OPEN; 9b/10 not passed.",
        ],
    }
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=1, sort_keys=True)
        f.write("\n")
    print(json.dumps({"out": str(OUT), "sha256": sha(OUT),
                      "all_match": all_match,
                      "tests": [(t["group"], t["seed"], [s["ok"] for s in t["steps"]]) for t in test_results],
                      "paired": observable}, ensure_ascii=False, indent=1))

if __name__ == "__main__":
    main()
