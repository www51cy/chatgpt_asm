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

def main(hook=None):
    sys.path.insert(0, str(ROOT / "bases/U1-R/src"))
    from u1r import state as st, relations as relmod, physics, resources, combination_v1 as clr

    TICK_BOUND = 3
    TAPE_LENGTH = 3

    def r_attr(r, name):
        return getattr(r, name) if hasattr(r, name) else r[name]

    def writes_of(r):
        return [(tuple(k), int(v)) for k, v in r_attr(r, "writes")]

    def prepare_native(X, eligible):
        """Native _prepare_composition semantics: one-pass initial rejection,
        returns lookups/composition cost without raising on secondary HOLE."""
        def values_of(rels):
            vals = {}
            for r in rels:
                for k, v in writes_of(r):
                    vals.setdefault(k, set()).add(v)
            return vals
        values = values_of(eligible)
        blocked = set()
        for k, vs in values.items():
            if len(vs) <= 1:
                continue
            if not (M <= k[1] < BORN):
                blocked.add(k)
            elif any(v not in (0, 1, 2) for v in vs):
                blocked.add(k)
            else:
                bo = ((k[1] - M) // 4) * 4
                word = [int(X[k[0]][M + bo + i]) for i in range(4)]
                idx = TABLE_INDEX[tuple(sorted(vs))]
                if word[idx] not in (0, 1, 2):
                    blocked.add(k)
        participating = [r for r in eligible if not any(k in blocked for k, _ in writes_of(r))]
        pvalues = values_of(participating)
        material_conflicts = sorted(k for k, vs in pvalues.items()
                                    if len(vs) > 1 and M <= k[1] < BORN
                                    and all(v in (0, 1, 2) for v in vs))
        lookups = []
        for k in material_conflicts:
            vs = pvalues[k]
            bo = ((k[1] - M) // 4) * 4
            word = [int(X[k[0]][M + bo + i]) for i in range(4)]
            idx = TABLE_INDEX[tuple(sorted(vs))]
            lookups.append({"field": list(k), "values": sorted(vs),
                            "table_window": [k[0], bo], "table_word": word,
                            "table_index": idx, "result": word[idx]})
        comp_cost = sum(4 + 2 * len(pvalues[k]) for k in material_conflicts)
        return {"participating": participating, "pvalues": pvalues, "lookups": lookups,
                "composition_cost": comp_cost, "blocked_keys": sorted(blocked),
                "rounds": 0}

    def commit_native(prepared):
        """Native _compose_ub1 semantics: raises ValueError on secondary
        non-ternary material table result; returns union."""
        pvalues = prepared["pvalues"]
        lookups = prepared["lookups"]
        for entry in lookups:
            if entry["result"] not in (0, 1, 2):
                raise ValueError("non-ternary material table result")
        union = {}
        for k, vs in pvalues.items():
            union[k] = next(iter(vs)) if len(vs) == 1 else next(
                x["result"] for x in lookups if tuple(x["field"]) == k)
        return union

    def native_budget_outcome(X, eligible, raw, budget):
        if raw > budget:
            return {"status": "CREDIT_REJECT", "branch": "raw_reject",
                    "requested": raw, "charged": None}
        prepared = prepare_native(X, eligible)
        requested = raw + prepared["composition_cost"]
        if requested > budget:
            return {"status": "CREDIT_REJECT", "branch": "composition_reject",
                    "requested": requested, "charged": None}
        union = commit_native(prepared)
        return {"status": "COMMIT", "requested": requested, "union": union}

    def finalize_commit(X, union, tick):
        rows_out = st.patch(X, union)
        if not st.legal(rows_out, tick):
            return "Q_REJECT", X, {}
        return "COMMIT", rows_out, union

    def compose_model(X, eligible, rejection_semantics):
        """Compose eligible relations. native_one_pass calls prepare_native then
        commit_native (may raise ValueError on secondary non-ternary result);
        iterative_closure is a separate declared variant."""
        if rejection_semantics not in ("native_one_pass", "iterative_closure"):
            raise ValueError("unknown rejection semantics")
        def values_of(rels):
            vals = {}
            for r in rels:
                for k, v in writes_of(r):
                    vals.setdefault(k, set()).add(v)
            return vals
        if rejection_semantics == "native_one_pass":
            prepared = prepare_native(X, eligible)
            union = commit_native(prepared)
            return {"union": union, "lookups": prepared["lookups"],
                    "composition_cost": prepared["composition_cost"],
                    "participating": prepared["participating"],
                    "blocked_keys": prepared["blocked_keys"], "rounds": 0,
                    "pvalues": prepared["pvalues"]}
        # iterative_closure variant
        part = list(eligible)
        blocked = set()
        rounds = 0
        while True:
            vals = values_of(part)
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
            nxt = [r for r in part if not any(k in rblocked for k, _ in writes_of(r))]
            if len(nxt) == len(part):
                raise AssertionError("closure no shrink")
            part = nxt
            rounds += 1
            if rounds > len(eligible):
                raise AssertionError("closure rounds bound")
        pvalues = values_of(part)
        material_conflicts = sorted(k for k, vs in pvalues.items()
                                    if len(vs) > 1 and M <= k[1] < BORN
                                    and all(v in (0, 1, 2) for v in vs))
        lookups = []
        for k in material_conflicts:
            vs = pvalues[k]
            bo = ((k[1] - M) // 4) * 4
            word = [int(X[k[0]][M + bo + i]) for i in range(4)]
            idx = TABLE_INDEX[tuple(sorted(vs))]
            lookups.append({"field": list(k), "values": sorted(vs),
                            "table_window": [k[0], bo], "table_word": word,
                            "table_index": idx, "result": word[idx]})
        union = {}
        for k, vs in pvalues.items():
            union[k] = next(iter(vs)) if len(vs) == 1 else next(
                x["result"] for x in lookups if tuple(x["field"]) == k)
        comp_cost = sum(4 + 2 * len(pvalues[k]) for k in material_conflicts)
        return {"union": union, "lookups": lookups, "composition_cost": comp_cost,
                "participating": part, "blocked_keys": sorted(blocked),
                "rounds": rounds, "pvalues": pvalues}

    def validate_state(state):
        if state["profile"] != "unified":
            raise ValueError("profile must be unified")
        if len(state["tape"]) != TAPE_LENGTH:
            raise ValueError("fixed tape length")
        if not (0 <= state["tick"] <= TICK_BOUND):
            raise ValueError("tick domain bound")
        base = st.World(state["profile"], tuple(tuple(int(x) for x in r) for r in state["rows"]),
                        int(state["tick"]), tuple(int(x) for x in state["tape"]),
                        int(state["cursor"]), int(state["credit"]))
        hw = st.HistoryWorld(base, tuple(tuple(int(x) for x in r) for r in state["history"]))
        return base, hw

    def closure_step(state, rejection_semantics="native_one_pass"):
        base, hw = validate_state(state)
        # Use canonical validated objects, not original coerced inputs.
        rows = [list(r) for r in base.rows]
        history = [list(r) for r in hw.history]
        tick, tape, cursor, credit = base.tick, list(base.tape), base.cursor, base.credit
        profile = base.profile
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
        blocked = set()
        rounds = 0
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
            if rejection_semantics == "native_one_pass":
                prepared = prepare_native(X, eligible)
                participating = prepared["participating"]
                lookups = prepared["lookups"]
                material_conflicts = [tuple(x["field"]) for x in lookups]
                blocked = set(prepared["blocked_keys"])
                rounds = 0
                composition_cost = prepared["composition_cost"]
                requested = raw + composition_cost
                if requested > GRANT:
                    status = "CREDIT_REJECT"
                    charged = base_cost + FIXED_HISTORY_COST + LATENT_COST
                    compare_charged = False
                    comp_charged = 0
                    rows_out = X
                else:
                    # Native _evolve_uh2 calls _compose_ub1 only after credit check.
                    union = commit_native(prepared)
                    charged = requested
                    compare_charged = True
                    comp_charged = composition_cost
                    status, rows_out, union = finalize_commit(X, union, tick)
                    if status == "Q_REJECT":
                        participating = prepared["participating"]
                    else:
                        participating = prepared["participating"]
                        for r in participating:
                            ledger_cleared |= eff(r) & set(delta)
            else:
                comp = compose_model(X, eligible, rejection_semantics)
                participating = comp["participating"]
                lookups = comp["lookups"]
                material_conflicts = [tuple(x["field"]) for x in lookups]
                blocked = set(comp["blocked_keys"])
                rounds = comp["rounds"]
                composition_cost = comp["composition_cost"]
                requested = raw + composition_cost
                if requested > GRANT:
                    status = "CREDIT_REJECT"
                    charged = base_cost + FIXED_HISTORY_COST + LATENT_COST
                    compare_charged = False
                    comp_charged = 0
                    rows_out = X
                else:
                    charged = requested
                    compare_charged = True
                    comp_charged = composition_cost
                    union = comp["union"]
                    status, rows_out, union = finalize_commit(X, union, tick)
                    if status == "COMMIT":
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
            "rejection_rounds": rounds,
            "blocked_keys": [list(k) for k in sorted(blocked)],
            "rejection_semantics": rejection_semantics,
            "tick_out": tick + 1, "cursor_out": cursor + 1,
            "credit_out": GRANT - charged,
        }
        return next_state, event

    def phase_relation_view(state):
        """Read-only phase-applied view (rows/relations) using the same pure
        physics/derive helpers as closure_step; does not change closure output."""
        base, hw = validate_state(state)
        rows = [list(r) for r in base.rows]
        tick, tape, cursor = base.tick, list(base.tape), base.cursor
        profile = base.profile
        if cursor == len(tape):
            raise EOFError("EOForc")
        token = tape[cursor]
        active = tuple(j for j in range(C) if rows[j][S] in (2, 3))
        occ = tuple(j for j in range(C) if rows[j][S])
        for j in active:
            rows = physics.input_one(rows, j, token, active)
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
        windows = range(48 if profile == "compat" else 0, 92, 4)
        rels = []
        for j in active:
            for k in windows:
                r = relmod.derive(X, j, k, tick, occ, active)
                if r is not None:
                    rels.append(r)
        return {
            "pre_rel_rows": [list(r) for r in X],
            "active": list(active), "occupied": list(occ),
            "token": int(token), "gates": gates, "releases": releases,
            "relations": [{"actor": int(r.actor), "address": int(r.address),
                           "word": [int(x) for x in r.word], "kind": r.kind,
                           "reads": [[list(k), int(v)] for k, v in r.reads],
                           "writes": [[list(k), int(v)] for k, v in r.writes]}
                          for r in rels],
        }

    if hook is not None:
        return hook({"closure_step": closure_step, "validate_state": validate_state,
                     "phase_relation_view": phase_relation_view,
                     "TICK_BOUND": TICK_BOUND, "TAPE_LENGTH": TAPE_LENGTH})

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
                    "tick_out": ev["tick_out"] == int(arch["image"]["world"]["base"]["tick"]),
                    "cursor_out": ev["cursor_out"] == int(arch["image"]["world"]["base"]["cursor"]),
                    "credit_out": ev["credit_out"] == int(arch["image"]["world"]["base"]["credit"]),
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

    # AUD-582 semantic divergence fixture: target material table [3,0,0,2], A/B/C write0/1/2,
    # C and D conflict on nonmaterial key. Native one-pass raises; iterative closure commits empty.
    Xfix = [[0] * (BORN + 1) for _ in range(C)]
    for i, v in enumerate([3, 0, 0, 2]):
        Xfix[0][M + i] = v
    Xfix = tuple(tuple(r) for r in Xfix)
    fixture_rels = [
        {"actor": 0, "address": 48, "kind": "WRITE", "writes": [((0, 10), 0)]},
        {"actor": 1, "address": 48, "kind": "WRITE", "writes": [((0, 10), 1)]},
        {"actor": 2, "address": 48, "kind": "WRITE", "writes": [((0, 10), 2), ((0, 4), 0)]},
        {"actor": 0, "address": 52, "kind": "WRITE", "writes": [((0, 4), 1)]},
    ]
    native_raised = False
    native_message = None
    try:
        compose_model(Xfix, fixture_rels, "native_one_pass")
    except ValueError as exc:
        native_raised = True
        native_message = str(exc)
    iterative_result = compose_model(Xfix, fixture_rels, "iterative_closure")
    assert native_raised and native_message == "non-ternary material table result"
    assert iterative_result["union"] == {} and iterative_result["rounds"] >= 1
    divergence_fixture = {
        "description": "Four-writer abstract package (not native reachability claim): target material table [3,0,0,2]; A/B/C write target values0/1/2; C and D conflict on nonmaterial key [0,4].",
        "native_one_pass_raises": native_raised, "native_one_pass_message": native_message,
        "iterative_closure_union": {str(list(k)): v for k, v in iterative_result["union"].items()},
        "iterative_closure_rounds": iterative_result["rounds"],
        "iterative_closure_blocked_keys": [list(k) for k in iterative_result["blocked_keys"]],
        "interpretation": "Native _prepare_composition rejects blocked writers once then _compose_ub1 raises on secondary non-ternary result; iterative closure rejects A/B in second round and returns empty union COMMIT. Model default is native_one_pass; iterative_closure is a separate declared variant, not silent repair of frozen law. Fixture reachability in native domain not asserted.",
    }

    # AUD-588 credit ordering branches and Q_REJECT branch tests.
    branch_tests = {
        "raw_reject_before_prepare": native_budget_outcome(Xfix, fixture_rels, 54000, 53248),
        "composition_reject_before_commit_secondary_hoLE": native_budget_outcome(Xfix, fixture_rels, 53244, 53248),
        "secondary_invalid_under_budget_raises": None,
    }
    try:
        native_budget_outcome(Xfix, fixture_rels, 53236, 53248)
        branch_tests["secondary_invalid_under_budget_raises"] = False
    except ValueError as exc:
        branch_tests["secondary_invalid_under_budget_raises"] = (str(exc) == "non-ternary material table result")
    assert branch_tests["raw_reject_before_prepare"]["branch"] == "raw_reject"
    assert branch_tests["composition_reject_before_commit_secondary_hoLE"]["branch"] == "composition_reject"
    assert branch_tests["composition_reject_before_commit_secondary_hoLE"]["requested"] == 53252
    assert branch_tests["secondary_invalid_under_budget_raises"] is True
    # Q_REJECT branch unit test on a legal archived X with an illegal control patch.
    fixed_pre = json.loads((ROOT / FIXED_PREREG).read_text(encoding="utf-8"))
    legal_X = tuple(tuple(int(x) for x in r) for r in fixed_pre["seeds"]["S_uh2_rule_chain"]["rows"])
    q_status, q_rows, q_union = finalize_commit(legal_X, {(0, 1): 0}, 0)
    assert q_status == "Q_REJECT" and q_rows == legal_X and q_union == {}
    branch_tests["q_reject_branch"] = {"status": q_status, "rows_unchanged": q_rows == legal_X}

    # AUD-589 conditional theorem enumeration over 256 four-valued table words.
    import itertools
    word_counts = {"total": 0, "triple_valid": 0, "subset_closed_valid": 0,
                   "triple_valid_some_pair_invalid": 0, "triple_valid_pair0_invalid": 0}
    for w in itertools.product(range(4), repeat=4):
        word_counts["total"] += 1
        triple_valid = w[3] in (0, 1, 2)
        pairs_valid = all(x in (0, 1, 2) for x in w[:3])
        if triple_valid:
            word_counts["triple_valid"] += 1
            if pairs_valid:
                word_counts["subset_closed_valid"] += 1
            else:
                word_counts["triple_valid_some_pair_invalid"] += 1
            if w[0] not in (0, 1, 2):
                word_counts["triple_valid_pair0_invalid"] += 1
    assert word_counts == {"total": 256, "triple_valid": 192, "subset_closed_valid": 81,
                           "triple_valid_some_pair_invalid": 111, "triple_valid_pair0_invalid": 48}
    table_domain_theorem = {
        "counts": word_counts,
        "statement": "Under fixed context, a subset-closed valid table domain (all four entries ternary) guarantees one-pass secondary validity for arbitrary writer removal. For an initial triple-valid table, all three pair entries must be valid to guarantee arbitrary removal: 81 of 192 triple-valid words satisfy this sufficient condition.",
        "conditional_not_native_necessity": "This is a conditional sufficient condition on table content, not native reachability/necessity; 111 triple-valid words have some invalid pair entry; actual archived table words are all ternary.",
    }

    # AUD-594 regression: iterative variant must clear sole delta on COMMIT like native.
    _, ev_iter_endpoint = closure_step(base_state, rejection_semantics="iterative_closure")
    assert ev_iter_endpoint["cleared"] == ev_base["cleared"] == [[0, 15]]
    assert ev_iter_endpoint["history_out"] == ev_base["history_out"]
    iterative_clear_regression = {
        "native_cleared": ev_base["cleared"], "iterative_cleared": ev_iter_endpoint["cleared"],
        "native_history_equals_iterative_history": ev_iter_endpoint["history_out"] == ev_base["history_out"],
        "note": "Iterative branch now updates ledger_cleared after COMMIT like native branch; fixed endpoint sole delta (0,15) cleared in both.",
    }

    # AUD-623/624/625: four odd-arg archived snapshot variants, full bounded closure and next-stage.
    fixed_res = json.loads((ROOT / RESULTS["fixed"]).read_text(encoding="utf-8"))
    arch_c1 = as_list(fixed_res["events"]["S_uh2_rule_chain"]["candidate"])[1]
    X_arch = tuple(tuple(int(x) for x in r) for r in arch_c1["pre_rel"])
    hist_arch = arch_c1["history_before"]
    pre_state = {
        "rows": X_arch,
        "history": tuple(tuple(int(x) for x in r) for r in hist_arch),
        "tick": int(arch_c1["image"]["world"]["base"]["tick"]) - 1,
        "tape": tuple(int(x) for x in arch_c1["image"]["world"]["base"]["tape"]),
        "cursor": int(arch_c1["image"]["world"]["base"]["cursor"]) - 1,
        "credit": GRANT,
        "profile": arch_c1["image"]["world"]["base"]["profile"],
    }
    ns_base, ev_base_arch = closure_step(pre_state)
    assert ev_base_arch["status"] == "COMMIT" and ev_base_arch["charged_cost"] == int(arch_c1["charged_cost"])
    assert ev_base_arch["rows_out"] == [list(r) for r in arch_c1["image"]["world"]["base"]["rows"]]
    assert ev_base_arch["history_out"] == [list(r) for r in arch_c1["history_after"]]
    odd_variants = []
    for w2, w3 in [(0, 1), (1, 0), (1, 2), (2, 1)]:
        word = [0, 2, w2, w3]
        rows_var = [list(r) for r in X_arch]
        rows_var[0][M:M + 4] = word
        st_var = {
            "rows": tuple(tuple(r) for r in rows_var),
            "history": pre_state["history"],
            "tick": pre_state["tick"], "tape": pre_state["tape"],
            "cursor": pre_state["cursor"], "credit": pre_state["credit"],
            "profile": pre_state["profile"],
        }
        ns_var, ev_var = closure_step(st_var, rejection_semantics="native_one_pass")
        next_word = [int(v) for v in ns_var["rows"][0][M:M + 4]]
        next_arg = 3 * next_word[2] + next_word[3]
        next_active = tuple(j for j in range(C) if ns_var["rows"][j][S] in (2, 3))
        next_occ = tuple(j for j in range(C) if ns_var["rows"][j][S])
        next_rel0 = relmod.derive(ns_var["rows"], 0, 0, ns_var["tick"], next_occ, next_active)
        # Full next-stage model step via existing bounded closure (zero native transitions).
        ns2_var, ev2_var = closure_step(ns_var, rejection_semantics="native_one_pass")
        next_stage_actor0_offered = any(int(r[0]) == 0 and int(r[1]) == 0
                                        for r in ev2_var["support"])
        second_active_actors = [int(x[0]) for x in ev2_var["support"] if x[3]]
        second_same_value = sum(
            1 for w in ev2_var["committed_writes"]
            if int(ns_var["rows"][w["field"][0]][w["field"][1]]) == int(w["value"]))
        second_changed = sum(
            1 for w in ev2_var["committed_writes"]
            if int(ns_var["rows"][w["field"][0]][w["field"][1]]) != int(w["value"]))
        next2_delta = {}
        for j in range(C):
            for k in range(BORN + 1):
                hv, xv = int(ns2_var["history"][j][k]), int(ns2_var["rows"][j][k])
                if hv != xv:
                    next2_delta[(j, k)] = (hv, xv)
        # Conditional next-stage exhaustion: derive on second-stage rows with remaining delta,
        # without executing another closure step (cursor at tape end -> EOF if physical input attempted).
        remaining2 = {}
        for j in range(C):
            for k in range(BORN + 1):
                hv, xv = int(ns2_var["history"][j][k]), int(ns2_var["rows"][j][k])
                if hv != xv:
                    remaining2[(j, k)] = (hv, xv)
        next_active2 = tuple(j for j in range(C) if ns2_var["rows"][j][S] in (2, 3))
        next_occ2 = tuple(j for j in range(C) if ns2_var["rows"][j][S])
        next_windows2 = range(48 if ns2_var["profile"] == "compat" else 0, 92, 4)
        next_offered2 = []
        for j in next_active2:
            for k in next_windows2:
                r = relmod.derive(ns2_var["rows"], j, k, ns2_var["tick"], next_occ2, next_active2)
                if r is not None:
                    next_offered2.append(r)
        next_eligible2 = 0
        for r in next_offered2:
            effn = {k for k, _ in r.reads}
            for k, _ in r.writes:
                if M <= k[1] < BORN:
                    bo = ((k[1] - M) // 4) * 4
                    effn |= {(k[0], M + bo + i) for i in range(4)}
            effn.add((r.actor, E))
            if r.writes and (effn & set(remaining2)):
                next_eligible2 += 1
        odd_variants.append({
            "initial_odd_arg": 3 * w2 + w3,
            "initial_word": word,
            "delta_keys": ev_var["delta_keys"],
            "status": ev_var["status"],
            "eligible_count": sum(1 for x in ev_var["support"] if x[3]),
            "compare_cost": ev_var["compare_cost"],
            "composition_cost": ev_var["composition_cost"],
            "charged_cost": ev_var["charged_cost"],
            "cleared": ev_var["cleared"],
            "history_out_field9_12": [int(v) for v in ns_var["history"][0][M:M + 4]],
            "committed_writes": ev_var["committed_writes"],
            "next_word": next_word,
            "next_arg": next_arg,
            "next_parity_class": "self" if next_arg % 2 == 1 else "child",
            "next_derive_offered": next_rel0 is not None,
            "next_stage_actor0_addr0_offered": next_stage_actor0_offered,
            "next_stage_event": {
                "status": ev2_var["status"], "token": int(ns_var["tape"][ns_var["cursor"]]),
                "active": list(ev2_var["active"]), "releases": [list(x) for x in ev2_var["releases"]],
                "gates": [list(x) for x in ev2_var["gates"]],
                "delta_keys": ev2_var["delta_keys"],
                "eligible_count": sum(1 for x in ev2_var["support"] if x[3]),
                "eligible_actors": second_active_actors,
                "committed_writes": ev2_var["committed_writes"],
                "same_value_committed_writes": second_same_value,
                "changed_committed_writes": second_changed,
                "cleared": ev2_var["cleared"], "retained": ev2_var["retained"],
                "compare_cost": ev2_var["compare_cost"], "composition_cost": ev2_var["composition_cost"],
                "charged_cost": ev2_var["charged_cost"],
                "rows_out_all_306_equal_pre": [list(r) for r in ns2_var["rows"]] == [list(r) for r in ns_var["rows"]],
                "rows_out": [list(r) for r in ns2_var["rows"]],
                "history_out": [list(r) for r in ns2_var["history"]],
                "next_delta_keys_after_second": [list(k) for k in sorted(next2_delta)],
            },
            "second_patch_all_306_fields_unchanged": [list(r) for r in ns2_var["rows"]] == [list(r) for r in ns_var["rows"]],
            "next_delta_after_second": [list(k) for k in sorted(next2_delta)],
            "third_stage_conditional_exhaustion": {
                "cursor_after_second": int(ns2_var["cursor"]),
                "tape_length": len(ns2_var["tape"]),
                "physical_next_input_boundary": "EOF if a further call consumes tape token (cursor==len(tape)); no third call executed",
                "remaining_delta_keys_after_second": [list(k) for k in sorted(remaining2)],
                "derived_offered_count_on_unchanged_rows": len(next_offered2),
                "eligible_count_under_remaining_delta_and_archive_reads": next_eligible2,
                "new_material_change_claimed": False,
                "note": "Conditional on unchanged pre_rel/relations and no physical changes; derives offered relations on second-stage rows without a third machine step; positive availability/re-execution does not establish sustained productive reuse; no global absorption/functional loss theorem.",
            },
            "word_distance_from_archived_original": sum(1 for a, b in zip(X_arch[0][M:M + 4], next_word) if a != b),
            "word_changes_relative_to_variant_initial": sum(1 for a, b in zip(word, next_word) if a != b),
            "changed_committed_writes_count": sum(
                1 for w in ev_var["committed_writes"]
                if int(rows_var[w["field"][0]][w["field"][1]]) != int(w["value"])),
        })
    assert [x["initial_odd_arg"] for x in odd_variants] == [1, 3, 5, 7]
    assert [x["next_arg"] for x in odd_variants] == [1, 4, 4, 7]
    assert [x["next_derive_offered"] for x in odd_variants] == [True, False, False, True]
    assert [x["delta_keys"] for x in odd_variants] == [
        [[0, 9], [0, 12]], [[0, 9], [0, 11]],
        [[0, 9], [0, 11], [0, 12]], [[0, 9], [0, 11], [0, 12]]]
    assert [x["changed_committed_writes_count"] for x in odd_variants] == [1, 2, 2, 1]
    # Conditional preservation theorem: overwrite last trit with 1 preserves self iff middle trit even.
    preservation_theorem = []
    for w2, w3 in [(0, 1), (1, 0), (1, 2), (2, 1)]:
        arg0 = 3 * w2 + w3
        arg1 = 3 * w2 + 1
        preservation_theorem.append({
            "initial_odd_arg": arg0, "middle_trit": w2, "last_trit_initial": w3,
            "overwrite_last_to_1_arg": arg1,
            "preserves_self_class": (arg1 % 2 == 1),
            "formula_middle_even": (w2 % 2 == 0),
            "matches": (arg1 % 2 == 1) == (w2 % 2 == 0),
        })
    assert all(x["matches"] for x in preservation_theorem)
    assert sum(1 for x in preservation_theorem if x["preserves_self_class"]) == 2

    result = {
        "schema": "u1r-uh2-bounded-finite-closure-v5-aud621-625",
        "zero_machine_transitions": True,
        "sources": {k: {"path": v, "sha256": sha(ROOT / v)} for k, v in {
            "fixed_prereg": FIXED_PREREG, "continuous_prereg": CONT_PREREG,
            "widechar_prereg": WIDE_PREREG, **RESULTS}.items()},
        "bounded_domain": {
            "profile": "unified", "fixed_tape_length": 3, "tick_bound_checked": 3,
            "field_ranges": "Initial state validated by state.legal via World/HistoryWorld; history epoch checked; tape tokens valid.",
            "closure": "delta derived from base/history; relations derived from content via frozen relations.derive; input/AGE/GATE pure physics phases; cost via resources; default native_one_pass composition semantics; commit/legal check; history via _latent_history; successor tick/cursor/credit.",
            "native_rejection_semantics": "native_one_pass splits prepare/commit: _prepare_composition one-pass blocked rejection and cost; credit requested check precedes _compose_ub1; _compose_ub1 raises ValueError only on secondary non-ternary result under budget. iterative_closure separate variant.",
            "credit_ordering": "raw>budget raises CREDIT_REJECT before prepare; raw<=budget computes prepare cost; raw+comp>budget raises CREDIT_REJECT before commit; only then commit_native may raise secondary invalid.",
            "domain_closure_note": "Finite tested subset (fixed tape length3, tick<=3) is not invariant under successor at the tick bound or EOF; intervention at tick2 returns tick3 within bound; no general closed-domain claim.",
            "not_full_world": "No unbounded tape/length claim; no new admission.",
        },
        "archived_evidence_tests": test_results,
        "all_archived_tests_match": all_match,
        "successor_evaluation_count": sum(len(t["steps"]) for t in test_results) + 2,
        "archive_replay_distinction": "13 mathematical model successor evaluations (11 archived regression +2 paired intervention) use existing archives as tests; no u1r entry/step call or new natural run.",
        "rejection_semantic_divergence_fixture": divergence_fixture,
        "credit_ordering_and_branch_tests": branch_tests,
        "table_domain_conditional_theorem": table_domain_theorem,
        "iterative_clear_regression": iterative_clear_regression,
        "paired_intervention": observable,
        "odd_arg_archived_variant_full_closure": {
            "archived_snapshot": "uh2_fixed8 S_uh2_rule_chain call1 pre_rel/history_before",
            "baseline_matches_archive": True,
            "variants": odd_variants,
            "conditional_preservation_theorem": preservation_theorem,
            "statement": "Overwriting last trit with 1 preserves self WRITE class iff middle parameter trit is even (0 or2). For arbitrary overwrites parity cannot remain invariant; fixed overwrite preservation depends on surviving trit. This is organization-dependent preservation, not a new physical guard/target.",
            "changes_counts_changed_committed_writes": [x["changed_committed_writes_count"] for x in odd_variants],
            "word_distance_from_original_archived_counts": [x["word_distance_from_archived_original"] for x in odd_variants],
            "word_changes_relative_to_variant_initial_counts": [x["word_changes_relative_to_variant_initial"] for x in odd_variants],
            "positive_arg7_vs_negative_arg3": "Arg7 preserves self class and next actor0 addr0 offered; arg3 loses self class (next arg4 child unavailable, no actor0 addr0 offer) under conditional patch; arg1 also preserves, arg5 loses. No probability/reachability claim; availability not activation; cleared history and physical phases matter.",
        },
        "native_table_domain_obstruction": {
            "conditional_on": "legal pre_rel snapshot and native derive",
            "proof_summary": "S2/3 material is entirely ternary by state.legal; S1 material can only be targeted by a unique owner WRITE with same-snapshot P0/R0 (no distinct material values); S0 material only all-allocated free material HOLE (no distinct values); HALT material writes are actor S2. Other opcodes do not write material. Therefore every native distinct-value material conflict is on S2/3 whose table is ternary; arbitrary eligible subsets preserve this property.",
            "consequence": "Secondary HOLE table exception cannot occur in native legal snapshots; one-pass and iterative blocked-writer sets coincide for this reason (nonmaterial/nonternary contribution conflicts cannot be newly created by removal; table valid). This does not establish full variant equivalence; prior HOLE fixture is impossible in native domain, not just unobserved; abstract 81/192 count is not native frequency/design requirement.",
            "caveat": "Full pre_rel legal preservation under physical INPUT/GATE/AGE is not claimed as a global theorem here; theorem is conditional on legal pre_rel; prior fixture reachability not asserted.",
        },
        "conclusions": [
            "Bounded finite closure reproduces all archived UH2 candidate calls for fixed/continuous/widechar seeds (status, activation support keys/decisions, committed writes, cleared/retained, costs, successor rows/history).",
            "Delta derived from base/history and relations derived from content; resource/input phases included; no hardcoded witness outputs.",
            "Paired intervention with specified observable shows delta (0,15) is necessary for fixed endpoint activation/commit/clear in this bounded state while rule availability remains; both sides same material output; effect is on activation/commit/clear, not new productive material or reachable activation. History intervention is not proof of naturally reachable history.",
            "Credit ordering branches tested: raw reject, composition/requested reject (53244+8=53252>53248 returns CREDIT_REJECT without raising), secondary invalid under budget raises; Q_REJECT branch unit-tested. Conditional theorem: subset-closed all-ternary table domain (81/192 triple-valid words) guarantees one-pass secondary validity; not native reachability/necessity.",
            "Semantic divergence fixture: native_one_pass raises ValueError on secondary non-ternary table result while iterative_closure returns empty union COMMIT; default model uses native_one_pass; fixture not claimed native reachable. Native legal theorem shows such secondary HOLE cannot occur in native legal pre_rel: all native distinct-value material conflicts are on S2/3 ternary material; one-pass/iterative blocked sets coincide conditionally for this reason, not full variant equivalence. Iterative clear regression fixed (both clear sole delta (0,15)). Same-call contribution and later reuse remain distinct; no new machine admission or grid change.",
        ],
        "boundaries": [
            "Mathematical zero-transition closure model; no u1r step_uh2/advance/evolve called; tests use existing archived seeds/events as inputs and comparison.",
            "Bounded tape/tick/state subset; not full World closure, not new candidate source or natural run.",
            "Uses shared native pure functions (physics/relations/resources/state/combination_v1), not independent physics derivation; GAP13/U10/common Phi OPEN; 9b/10 not passed.",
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
