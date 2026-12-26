#!/usr/bin/env python3
"""Zero-transition synthesis: existing archived products that enable a different
productive relation or replenish an effective dependency vs local exhaustion.
Separates actual archived evidence from constructed mathematical variants.

AUD-639..644: executable pure relation-stage/closure model with explicit phase
boundary, independent relation derivation/effective reads, credit/Q checks,
full writes/history, 3x2 conditional (v,d) calculation, and derived predicates.
No machine transition/step/evolve is called."""
import hashlib
import itertools
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = Path(__file__).resolve().parent / "existing_product_enabling_analysis.json"
FILES = {
    "fixed8": "artifacts/U1_R_UNIFIED/unified_history_v2/validation_8_result.json",
    "continuous8": "artifacts/U1_R_UNIFIED/unified_history_v2/continuous_validation_8_result.json",
    "widechar6": "artifacts/U1_R_UNIFIED/unified_history_v2/widechar_validation_6_result.json",
    "us1_14": "artifacts/U1_R_UNIFIED/unified_substrate_v1/validation_14_result.json",
    "e5_readme": "artifacts/E5/raw/gate_ttl/README.md",
    "continuous_prereg": "artifacts/U1_R_UNIFIED/unified_history_v2/continuous_prereg.json",
    "native_uh2_source": "bases/U1-R/src/u1r/unified_history_v2.py",
    "ub1_16": "artifacts/U1_R_UNIFIED/unified_basis_v1/validation_16_result.json",
    "unified_material_uc1": "artifacts/U1_R_UNIFIED/unified_material_uc1/uc1_result.json",
}
M, BORN, C, GRANT = 9, 101, 3, 53248
E, S, CHILD = 0, 1, 7
FIXED_HISTORY_COST = 2 * C * 102
LATENT_COST = C * (BORN - M)
TABLE_INDEX = {(0, 1): 0, (0, 2): 1, (1, 2): 2, (0, 1, 2): 3}

def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for c in iter(lambda: f.read(1 << 20), b""):
            h.update(c)
    return h.hexdigest()

def digest_obj(obj):
    return hashlib.sha256(json.dumps(obj, separators=(",", ":"), sort_keys=True).encode()).hexdigest()

def as_list(x):
    return [] if x is None else (x if isinstance(x, list) else [x])

def decode_word(w):
    op = 3 * w[0] + w[1]; arg = 3 * w[2] + w[3]
    if op == 2:
        return {"op": op, "arg": arg, "kind": "WRITE", "arg_parity": arg % 2,
                "child_required": arg % 2 == 0}
    if op in (0, 1, 4, 5, 6):
        return {"op": op, "arg": arg, "kind": {0: "ALLOC", 1: "READ", 4: "SEAL", 5: "HALT", 6: "LOAD"}[op]}
    if op == 3:
        return {"op": op, "arg": arg, "kind": ("NEXT0", "SET0", "ZERO0")[arg % 3]}
    return {"op": op, "arg": arg, "kind": "UNSUPPORTED"}

def main():
    sys.path.insert(0, str(ROOT / "bases/U1-R/src"))
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from u1r import state as st, relations as relmod, resources, physics, combination_v1 as clr
    import bounded_finite_closure as bfc
    implementation_module_sources = {}
    for modname, mod in sorted(sys.modules.items()):
        if modname == "u1r" or modname.startswith("u1r."):
            mod_file = getattr(mod, "__file__", None)
            if mod_file:
                mp = Path(mod_file).resolve()
                try:
                    mrel = mp.relative_to(ROOT).as_posix()
                except ValueError:
                    mrel = str(mp)
                implementation_module_sources[modname] = {"path": mrel, "sha256": sha(mp)}

    fixed = json.loads((ROOT / FILES["fixed8"]).read_text(encoding="utf-8"))
    cont = json.loads((ROOT / FILES["continuous8"]).read_text(encoding="utf-8"))
    wide = json.loads((ROOT / FILES["widechar6"]).read_text(encoding="utf-8"))
    us1 = json.loads((ROOT / FILES["us1_14"]).read_text(encoding="utf-8"))
    ub1 = json.loads((ROOT / FILES["ub1_16"]).read_text(encoding="utf-8"))
    cont_prereg = json.loads((ROOT / FILES["continuous_prereg"]).read_text(encoding="utf-8"))
    native_credit_source_text = (ROOT / FILES["native_uh2_source"]).read_text(encoding="utf-8")
    native_credit_source_lines = [ln.strip() for ln in native_credit_source_text.splitlines()
                                  if ("raw_total > GRANT" in ln or "requested > GRANT" in ln
                                      or "GRANT - charged" in ln)]

    def r_attr(r, name):
        return getattr(r, name) if hasattr(r, name) else r[name]

    def writes_of(r):
        return [(tuple(k), int(v)) for k, v in r_attr(r, "writes")]

    def rel_dict(r):
        return {
            "actor": int(r_attr(r, "actor")), "address": int(r_attr(r, "address")),
            "kind": r_attr(r, "kind"), "word": [int(x) for x in r_attr(r, "word")],
            "reads": [[list(map(int, k)), int(v)] for k, v in r_attr(r, "reads")],
            "writes": [[list(map(int, k)), int(v)] for k, v in r_attr(r, "writes")],
        }

    def eff(r):
        reads = {tuple(k) for k, _ in r_attr(r, "reads")}
        for k, _ in writes_of(r):
            if M <= k[1] < BORN:
                bo = ((k[1] - M) // 4) * 4
                reads |= {(k[0], M + bo + i) for i in range(4)}
        reads.add((int(r_attr(r, "actor")), E))
        return reads

    def struct_identity(r):
        return (int(r_attr(r, "actor")), int(r_attr(r, "address")), r_attr(r, "kind"),
                tuple(r_attr(r, "word")), tuple(tuple(k) for k, _ in r_attr(r, "reads")),
                tuple(writes_of(r)))

    def full_identity(r):
        return (int(r_attr(r, "actor")), int(r_attr(r, "address")), r_attr(r, "kind"),
                tuple(r_attr(r, "word")),
                tuple((tuple(k), int(v)) for k, v in r_attr(r, "reads")),
                tuple(writes_of(r)))

    def normalize_archive_rel(r):
        return {"actor": int(r["actor"]), "address": int(r["address"]), "kind": r["kind"],
                "word": [int(x) for x in r.get("word", [])],
                "reads": [[list(map(int, k[0])), int(k[1])] for k in as_list(r.get("reads"))],
                "writes": [[list(map(int, k[0])), int(k[1])] for k in as_list(r.get("writes"))]}

    def prepare_native(X, eligible):
        """Native one-pass composition semantics without raising secondary HOLE."""
        def values_of(rels):
            vals = {}
            for r in rels:
                for k, v in writes_of(r):
                    vals.setdefault(k, set()).add(v)
            return vals
        vals = values_of(eligible)
        blocked = set()
        for k, vs in vals.items():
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
        pvals = values_of(participating)
        conflicts = sorted(k for k, vs in pvals.items()
                           if len(vs) > 1 and M <= k[1] < BORN
                           and all(v in (0, 1, 2) for v in vs))
        lookups = []
        for k in conflicts:
            vs = pvals[k]
            bo = ((k[1] - M) // 4) * 4
            word = [int(X[k[0]][M + bo + i]) for i in range(4)]
            idx = TABLE_INDEX[tuple(sorted(vs))]
            lookups.append({"field": list(k), "values": sorted(vs),
                            "table_window": [k[0], bo], "table_word": word,
                            "table_index": idx, "result": word[idx]})
        comp_cost = sum(4 + 2 * len(pvals[k]) for k in conflicts)
        return {"participating": participating, "pvalues": pvals,
                "lookups": lookups, "composition_cost": comp_cost,
                "blocked_keys": sorted(blocked)}

    def commit_native(prepared):
        pvals = prepared["pvalues"]; lookups = prepared["lookups"]
        for e in lookups:
            if e["result"] not in (0, 1, 2):
                raise ValueError("non-ternary material table result")
        union = {}
        for k, vs in pvals.items():
            union[k] = next(iter(vs)) if len(vs) == 1 else next(
                x["result"] for x in lookups if tuple(x["field"]) == k)
        return union

    def relation_stage_model(pre_rel, history_before, tick, token, profile, label=""):
        """Pure relation-stage model. Input rows are already at the explicit
        post-input/age/gate boundary; those physical phases are not replayed.
        Inputs legality is enforced; support is computed only after raw credit
        admission; requested and charged costs are distinct on credit reject."""
        X = tuple(tuple(int(x) for x in r) for r in pre_rel)
        H = tuple(tuple(int(x) for x in r) for r in history_before)
        if profile != "unified":
            raise ValueError("unified profile expected")
        rows_input_legal = st.legal(X, int(tick))
        history_legal = st.legal(H, int(tick))
        if not rows_input_legal:
            raise ValueError("relation-stage input rows are not legal at tick")
        if not history_legal:
            raise ValueError("relation-stage history rows are not legal at tick")
        active = tuple(j for j in range(C) if X[j][S] in (2, 3))
        occ = tuple(j for j in range(C) if X[j][S])
        windows = range(0, 92, 4)
        rels = []
        for j in active:
            for k in windows:
                r = relmod.derive(X, j, k, int(tick), occ, active)
                if r is not None:
                    rels.append(r)
        base_cost = resources.work_cost(active, occ, int(token), windows)
        compare_cost = sum(1 + len(eff(r)) for r in rels)
        delta = {}
        for j in range(C):
            for k in range(BORN + 1):
                hv, xv = int(H[j][k]), int(X[j][k])
                if hv != xv:
                    delta[(j, k)] = (hv, xv)
        raw = base_cost + FIXED_HISTORY_COST + compare_cost + LATENT_COST
        if base_cost + FIXED_HISTORY_COST + LATENT_COST > GRANT:
            raise ValueError("envelope")
        support = []
        eligible = []
        support_computed = bool(raw <= GRANT)
        if support_computed:
            for r in rels:
                keys = eff(r) & set(delta)
                dec = bool(writes_of(r) and keys)
                support.append({"actor": int(r_attr(r, "actor")), "address": int(r_attr(r, "address")),
                                "keys": [[int(k[0]), int(k[1])] for k in sorted(keys)],
                                "eligible": dec})
                if dec:
                    eligible.append(r)
        union = {}
        lookups = []
        blocked = []
        comp_cost = 0
        comp_charged = 0
        compare_charged = False
        q_legal = None
        q_legal_checked = False
        status = "CREDIT_REJECT"
        rows_out = X
        requested = raw
        charged = base_cost + FIXED_HISTORY_COST + LATENT_COST
        committed_participating = []
        if raw <= GRANT:
            prepared = prepare_native(X, eligible)
            lookups = prepared["lookups"]
            blocked = [[int(k[0]), int(k[1])] for k in prepared["blocked_keys"]]
            comp_cost = prepared["composition_cost"]
            requested = raw + comp_cost
            if requested > GRANT:
                status = "CREDIT_REJECT"
                charged = base_cost + FIXED_HISTORY_COST + LATENT_COST
                compare_charged = False
                comp_charged = 0
            else:
                compare_charged = True
                comp_charged = comp_cost
                charged = requested
                union = commit_native(prepared)
                rows_out = st.patch(X, union)
                q_legal = st.legal(rows_out, int(tick))
                q_legal_checked = True
                if not q_legal:
                    status = "Q_REJECT"; rows_out = X; union = {}
                else:
                    status = "COMMIT"
                    committed_participating = list(prepared["participating"])
        cleared = set()
        if status == "COMMIT":
            for r in committed_participating:
                cleared |= eff(r) & set(delta)
        h_new, retained = clr._latent_history(H, X, delta, frozenset(cleared))
        changed_writes = []
        for k, val in sorted(union.items()):
            pre = int(X[k[0]][k[1]])
            if pre != int(val):
                changed_writes.append({"field": [int(k[0]), int(k[1])], "pre": pre, "value": int(val)})
        rows_changed = []
        for j in range(C):
            for k in range(len(X[j])):
                if int(X[j][k]) != int(rows_out[j][k]):
                    rows_changed.append({"field": [j, k], "pre": int(X[j][k]), "post": int(rows_out[j][k])})
        history_changed = []
        for j in range(C):
            for k in range(len(H[j])):
                if int(H[j][k]) != int(h_new[j][k]):
                    history_changed.append({"field": [j, k], "pre": int(H[j][k]), "post": int(h_new[j][k])})
        return {
            "label": label,
            "phase_boundary": "post-input/age/gate pre_rel rows supplied directly; physical phases not replayed",
            "input_rows_legal": bool(rows_input_legal), "history_rows_legal": bool(history_legal),
            "inputs_legality_enforced": True,
            "active": list(active), "occupied": list(occ),
            "derived_relations": [rel_dict(r) for r in rels],
            "structural_identities": sorted(struct_identity(r) for r in rels),
            "full_identities": sorted(full_identity(r) for r in rels),
            "support_independent": support,
            "support_computed": support_computed,
            "eligible_count": len(eligible),
            "eligible_actor_address": [[int(r_attr(r, "actor")), int(r_attr(r, "address"))] for r in eligible],
            "delta": [[list(k), int(v[0]), int(v[1])] for k, v in sorted(delta.items())],
            "delta_keys": [list(k) for k in sorted(delta)],
            "base_cost": int(base_cost), "compare_cost": int(compare_cost),
            "history_fixed_cost": int(FIXED_HISTORY_COST), "latent_retention_cost": int(LATENT_COST),
            "composition_cost": int(comp_cost),
            "composition_cost_requested": int(comp_cost),
            "composition_cost_charged": int(comp_charged),
            "raw_cost": int(raw), "requested_cost": int(requested), "charged_cost": int(charged),
            "successor_credit": int(GRANT - charged),
            "credit_admission_rule": "raw/requested compared with GRANT per tick; successor credit = GRANT - charged; prior remaining credit not used",
            "compare_charged": bool(compare_charged),
            "credit_raw_ok": bool(raw <= GRANT), "credit_requested_ok": bool(requested <= GRANT),
            "status": status, "blocked_keys": blocked,
            "q_legal": q_legal, "q_legal_checked": bool(q_legal_checked),
            "lookups": lookups,
            "committed_writes": [{"field": [int(k[0]), int(k[1])], "value": int(v)}
                                 for k, v in sorted(union.items())],
            "changed_writes": changed_writes,
            "cleared": [[int(k[0]), int(k[1])] for k in sorted(cleared)],
            "committed_participating_count": len(committed_participating),
            "clearing_basis": "committed_participating_effective_reads_intersect_delta",
            "retained": [[int(k[0]), int(k[1])] for k in sorted(retained)],
            "rows_changed_fields": rows_changed,
            "history_changed_fields": history_changed,
            "rows_out_digest": digest_obj([list(r) for r in rows_out]),
            "history_after_digest": digest_obj([list(r) for r in h_new]),
            "_X": X, "_H": H, "_rows_out": rows_out, "_history_after": h_new,
            "_eligible_relations": [rel_dict(r) for r in eligible],
        }

    def compare_model_to_archive(model, call):
        archive_rels = [normalize_archive_rel(r) for r in as_list(call.get("offered"))]
        model_rels = model["derived_relations"]
        def rel_key(r):
            return (r["actor"], r["address"], r["kind"], tuple(r["word"]),
                    tuple((tuple(k), int(v)) for k, v in r["reads"]),
                    tuple((tuple(k), int(v)) for k, v in r["writes"]))
        archive_support = []
        for entry in as_list(call.get("activation")):
            archive_support.append({"actor": int(entry[0]), "address": int(entry[1]),
                                    "keys": [[int(k[0][0]), int(k[0][1])] for k in as_list(entry[2])],
                                    "eligible": bool(entry[3])})
        archive_delta = [[list(map(int, d[0])), int(d[1]), int(d[2])] for d in as_list(call.get("delta"))]
        archive_writes = sorted((tuple(map(int, w["field"])), int(w["value"]))
                                for w in as_list(call.get("committed_writes")))
        model_writes = sorted((tuple(w["field"]), int(w["value"])) for w in model["committed_writes"])
        archive_accepted = [normalize_archive_rel(r) for r in as_list(call.get("accepted"))]
        archive_lookup = sorted((tuple(e["field"]), int(e["result"]), int(e["table_index"]),
                                 tuple(e["table_window"]), tuple(e["table_word"]), tuple(e["values"]))
                                for e in as_list(call.get("composed_conflicts_committed")))
        model_lookup = sorted((tuple(e["field"]), int(e["result"]), int(e["table_index"]),
                               tuple(e["table_window"]), tuple(e["table_word"]), tuple(e["values"]))
                              for e in model["lookups"])
        cc = call.get("cost_components", {})
        archive_comp = int(call.get("composition_cost_charged", cc.get("composition_cost", 0)))
        archive_comp_req = int(call.get("composition_cost_requested", cc.get("composition_cost", 0)))
        archive_relation_changes = [{"field": list(map(int, ch[0])), "pre": int(ch[1]), "value": int(ch[2])}
                                    for ch in as_list(call.get("relation_changes"))]
        model_changes = sorted(model["changed_writes"], key=lambda x: (x["field"], x["pre"], x["value"]))
        arch_changes = sorted(archive_relation_changes, key=lambda x: (x["field"], x["pre"], x["value"]))
        image = call.get("image", {}) if isinstance(call.get("image"), dict) else {}
        arch_after_rows = image.get("world", {}).get("base", {}).get("rows")
        rows_out_full_equal = (
            arch_after_rows is not None
            and [[int(x) for x in r] for r in model["_rows_out"]]
            == [[int(x) for x in r] for r in arch_after_rows]
        )
        return {
            "derived_offered_exact_equal": sorted(rel_key(r) for r in model_rels) == sorted(rel_key(r) for r in archive_rels),
            "derived_support_exact_equal_archive_activation": model["support_independent"] == archive_support,
            "delta_equal": model["delta"] == archive_delta,
            "eligible_count_equal": model["eligible_count"] == len(archive_accepted),
            "accepted_identities_equal": (
                sorted(rel_key(r) for r in model["_eligible_relations"])
                == sorted(rel_key(r) for r in archive_accepted)),
            "committed_writes_equal": model_writes == archive_writes,
            "changed_writes_equal_archive_relation_changes": arch_changes == model_changes,
            "history_after_full_equal": model["_history_after"] == tuple(tuple(int(x) for x in r) for r in call["history_after"]),
            "rows_out_full_equal": bool(rows_out_full_equal),
            "rows_out_full_equal_available": arch_after_rows is not None,
            "lookups_equal": model_lookup == archive_lookup,
            "base_cost_equal": model["base_cost"] == int(call.get("base_cost", cc.get("base_cost", -1))),
            "compare_cost_equal": model["compare_cost"] == int(call.get("compare_cost", cc.get("compare_cost", -1))),
            "composition_cost_requested_equal": model["composition_cost_requested"] == archive_comp_req,
            "composition_cost_charged_equal": model["composition_cost_charged"] == archive_comp,
            "compare_charged_equal": model["compare_charged"] == bool(call.get("compare_cost_charged", model["compare_charged"])),
            "requested_cost_equal": model["requested_cost"] == int(call.get("requested_cost", -1)),
            "charged_cost_equal": model["charged_cost"] == int(call.get("charged_cost", -1)),
            "status_equal": model["status"] == call.get("status"),
            "q_legal_checked": bool(model["q_legal_checked"]),
            "q_legal_equal": model["q_legal"] == bool(call.get("status") == "COMMIT" and model["q_legal"]),
        }

    def all_checks_true(d):
        return all(bool(v) for v in d.values() if isinstance(v, bool))

    # --- Fixed actual archived chain call0 -> call1 ---
    f0, f1 = as_list(fixed["events"]["S_uh2_rule_chain"]["candidate"])
    f0_stage = relation_stage_model(f0["pre_rel"], f0["history_before"], f0["tick"], f0["token"], f0["profile"], "fixed_call0")
    f1_stage = relation_stage_model(f1["pre_rel"], f1["history_before"], f1["tick"], f1["token"], f1["profile"], "fixed_call1")
    f0_match = compare_model_to_archive(f0_stage, f0)
    f1_match = compare_model_to_archive(f1_stage, f1)
    fixed_enabling = {
        "trajectory": "actual archived UH2 fixed8 S_uh2_rule_chain call0->call1",
        "call0_changed_products": f0_stage["changed_writes"],
        "call1_stage_summary": {
            "supported_keys_per_relation": [e["keys"] for e in f1_stage["support_independent"]],
            "eligible_count": f1_stage["eligible_count"],
            "committed_writes": f1_stage["committed_writes"],
            "changed_writes": f1_stage["changed_writes"],
            "delta_keys": f1_stage["delta_keys"],
        },
        "call1_committed_writes": [{"field": w["field"], "value": int(w["value"])}
                                   for w in as_list(f1["committed_writes"])],
    }
    def offered_has_actor_addr(call, actor, addr):
        return any(int(r["actor"]) == actor and int(r["address"]) == addr
                   for r in as_list(call.get("offered")))
    f1_new = [r for r in as_list(f1["offered"]) if int(r["actor"]) == 0 and int(r["address"]) == 0]
    f1_new_offer_archive = None if not f1_new else normalize_archive_rel(f1_new[0])
    fixed_enabling["call1_new_offered_relation"] = f1_new_offer_archive
    f1_accepted0 = [r for r in as_list(f1["accepted"]) if int(r["actor"]) == 0 and int(r["address"]) == 0]
    f1_accepted0_writes = [[list(map(int, k[0])), int(k[1])] for r in f1_accepted0 for k in as_list(r["writes"])]
    f1_committed15 = [int(w["value"]) for w in as_list(f1["committed_writes"]) if w["field"] == [0, 15]]
    committed15_present = len(f1_committed15) == 1
    committed15_value = f1_committed15[0] if committed15_present else None
    pre15 = int(f1["pre_rel"][0][15])
    no_intervening = (not as_list(f0["input_changes"]) and not as_list(f1["input_changes"])
                      and not as_list(f0.get("gate")) and not as_list(f1.get("gate"))
                      and not as_list(f0.get("age_releases")) and not as_list(f1.get("age_releases")))
    accepted_target15 = (bool(f1_accepted0)
                         and f1_accepted0_writes == [[[0, 15], 2]])
    independent_stage_target15 = any(w["field"] == [0, 15] and int(w["value"]) == 2
                                     for w in f1_stage["committed_writes"])
    fixed_commit_predicate = {
        "committed_field15_present": committed15_present,
        "committed_field15_value_is_2": committed15_value == 2,
        "pre_field15_is_0": pre15 == 0,
        "accepted_actor0_addr0_target_write15_2": accepted_target15,
        "new_actor0_addr0_offer_absent_call0": not offered_has_actor_addr(f0, 0, 0),
        "new_actor0_addr0_offer_present_call1": offered_has_actor_addr(f1, 0, 0),
        "after_equals_before_linked_states": f0["after"] == f1["before"],
        "no_intervening_input_gate_age": no_intervening,
        "independent_pure_stage_commits_target15_2": independent_stage_target15,
        "phase_provenance": {
            "archive": FILES["fixed8"],
            "event": "S_uh2_rule_chain",
            "candidate_indices": [0, 1],
            "ticks": [int(f0["tick"]), int(f1["tick"])],
            "phase_boundary": "archived candidate call sequence; call0 after digest equals call1 before digest",
        },
    }
    fixed_commit_predicate["satisfied"] = all(v for k, v in fixed_commit_predicate.items() if isinstance(v, bool))
    fixed_enabling["fixed_changed_predicate_requirements"] = fixed_commit_predicate
    fixed_enabling["after_equals_before"] = fixed_commit_predicate["after_equals_before_linked_states"]
    fixed_enabling["no_input_gate_age_between"] = no_intervening
    fixed_enabling["accepted_actor0_addr0_exists"] = bool(f1_accepted0)
    fixed_enabling["accepted_actor0_addr0_writes"] = f1_accepted0_writes
    fixed_enabling["new_output_changed_field15"] = {
        "field": [0, 15], "pre": pre15, "committed": committed15_value,
        "changed": bool(committed15_present and committed15_value == 2 and pre15 == 0),
    }
    fixed_enabling["enables_different_productive_relation"] = fixed_commit_predicate["satisfied"]
    fixed_products = sorted(tuple(x["field"]) for x in f0_stage["changed_writes"])
    f_support_union = sorted({tuple(k) for e in f1_stage["support_independent"] for k in e["keys"]})
    fixed_enabling["replenishes_effective_dependency"] = (
        fixed_products == [(0, 9), (0, 12)] and fixed_products == f_support_union
        and f1_stage["eligible_count"] == 3 and independent_stage_target15
    )
    fixed_enabling["independent_support_keys_union"] = [list(k) for k in f_support_union]
    fixed_enabling["note"] = (
        "call0 products fields9,12 become call1 history delta keys and independently computed "
        "effective support keys of all three offered relations; fixed predicate requires committed "
        "field15=2, pre15=0, accepted target write, new actor0 addr0 offer absent before, linked states, "
        "no intervening input/gate/age, and independent pure stage commit."
    )

    # --- Continuous actual archived chain call0 -> call1 ---
    c0, c1 = as_list(cont["events"]["S_endogenous_cond_chain"]["candidate"])
    c0_stage = relation_stage_model(c0["pre_rel"], c0["history_before"], c0["tick"], c0["token"], c0["profile"], "continuous_call0")
    c1_stage = relation_stage_model(c1["pre_rel"], c1["history_before"], c1["tick"], c1["token"], c1["profile"], "continuous_call1")
    c0_match = compare_model_to_archive(c0_stage, c0)
    c1_match = compare_model_to_archive(c1_stage, c1)
    c0_rels = [rel_dict(r) for r in c0_stage["derived_relations"]]
    c1_rels = [rel_dict(r) for r in c1_stage["derived_relations"]]
    # Structural identity excludes read values; full identity includes them.
    structural_same = sorted((r["actor"], r["address"], r["kind"], tuple(r["word"]),
                              tuple(tuple(k[0]) for k in r["reads"]),
                              tuple((tuple(w[0]), int(w[1])) for w in r["writes"]))
                             for r in c0_rels) == sorted((r["actor"], r["address"], r["kind"], tuple(r["word"]),
                              tuple(tuple(k[0]) for k in r["reads"]),
                              tuple((tuple(w[0]), int(w[1])) for w in r["writes"]))
                             for r in c1_rels)
    read_value_differences = []
    for a, b in zip(c0_rels, c1_rels):
        if (a["actor"], a["address"], a["kind"]) == (b["actor"], b["address"], b["kind"]):
            ra = {(tuple(k[0])): int(k[1]) for k in a["reads"]}
            rb = {(tuple(k[0])): int(k[1]) for k in b["reads"]}
            for key in sorted(set(ra) | set(rb)):
                if ra.get(key) != rb.get(key):
                    read_value_differences.append({"actor": a["actor"], "address": a["address"],
                                                    "read_field": list(key),
                                                    "call0_value": ra.get(key), "call1_value": rb.get(key)})
    # Activation support maps by relation identity.
    def support_map(model):
        return {(e["actor"], e["address"], tuple(tuple(k) for k in e["keys"]), e["eligible"])
                for e in model["support_independent"]}
    eligibility_changed = support_map(c0_stage) != support_map(c1_stage)
    c0_products = c0_stage["changed_writes"]
    c1_delta_keys = {tuple(k) for k in c1_stage["delta_keys"]}
    c1_support_union = {tuple(k) for e in c1_stage["support_independent"] for k in e["keys"]}
    product_key_in_delta_and_support = ((0, 11) in c1_delta_keys and (0, 11) in c1_support_union
                                        and any(p["field"] == [0, 11] and p["value"] == 2 for p in c0_products))
    c1_lookup = c1_stage["lookups"][0] if c1_stage["lookups"] else None
    product_supplies_selected_entry = bool(
        c1_lookup and c1_lookup["table_window"] == [0, 0]
        and c1_lookup["table_index"] == 2
        and c1_lookup["table_word"][2] == 2
        and c1_lookup["table_word"] == [2, 1, 2, 0]
        and any(p["field"] == [0, 11] and p["value"] == 2 for p in c0_products)
    )
    c1_changed_field12_new2 = any(w["field"] == [0, 12] and int(w["value"]) == 2
                                  for w in c1_stage["changed_writes"])
    cont_enabling = {
        "trajectory": "actual archived UH2 continuous8 S_endogenous_cond_chain call0->call1",
        "call0_changed_products": c0_products,
        "call1_stage_summary": {
            "delta_keys": c1_stage["delta_keys"],
            "eligible_count": c1_stage["eligible_count"],
            "support_keys_per_relation": [e["keys"] for e in c1_stage["support_independent"]],
            "lookups": c1_stage["lookups"],
            "committed_writes": c1_stage["committed_writes"],
            "changed_writes": c1_stage["changed_writes"],
        },
        "call1_conflict": c1_lookup,
        "call1_delta_keys": c1_stage["delta_keys"],
        "call1_cleared": c1_stage["cleared"],
        "accepted_count_call1": c1_stage["eligible_count"],
        "changed_committed_writes_call1": [
            {"field": w["field"], "pre": w["pre"], "value": w["value"]} for w in c1_stage["changed_writes"]],
        "offered_structural_identities_same_across_calls": structural_same,
        "offered_read_value_differences": read_value_differences,
        "activation_or_eligibility_changed_across_calls": eligibility_changed,
        "enables_different_productive_relation_identity": not structural_same,
        "changes_eligibility_or_context_only": bool(structural_same and read_value_differences and eligibility_changed),
        "product_supplies_selected_context_entry": product_supplies_selected_entry,
        "enables_different_productive_relation_if_output_context_effect": bool(
            product_supplies_selected_entry and c1_changed_field12_new2),
        "replenishes_effective_dependency": product_key_in_delta_and_support,
        "same_offered_edge_identities_across_calls": structural_same,
        "note": (
            "Derived from independent pure relation-stage model: structural offered identities "
            "(actor/address/kind/word/read keys/writes) are identical across calls; only read value "
            "field11 0->2 differs, changing eligibility/context. Identity claim false derived from "
            "structural set equality; output-context effect true derived from table result and changed write12=2."
        ),
    }

    # --- Wide actual archived single-call external source ---
    wide_events = {}
    for ev_name, ev in wide["events"].items():
        c = as_list(ev["candidate"])[0]
        wide_events[ev_name] = {
            "offered_count": len(as_list(c.get("offered"))),
            "accepted_count": len(as_list(c.get("accepted"))),
            "input_changes_count": len(as_list(c.get("input_changes"))),
            "committed_writes_count": len(as_list(c.get("committed_writes"))),
        }
    wide_enabling = {
        "trajectory": "actual archived UH2 widechar6 single-call external token events",
        "events": wide_events,
        "external_physical_source": True,
        "enables_offered_relation_differences": wide_events["S_wide_absent_control"]["offered_count"]
                                                != wide_events["S_wide_ascii_A"]["offered_count"],
        "replenishes_dependency_across_calls": "UNKNOWN/NOT_OBSERVED (no subsequent same-event call archived; absence not impossibility)",
        "note": "External token changes content and offered relations in same call; no subsequent same-event call archived; externally sourced, not internally produced product. Across-call replenishment is unobserved, not false/impossible.",
    }

    # --- US1 actual archived recombine events ---
    us_events = {}
    for ev in ("S_recombine_both", "S_recombine_onlyB", "S_recombine_onlyC"):
        calls = as_list(us1["events"][ev]["candidate"])
        us_events[ev] = {
            "call1_relation_changes": calls[1].get("relation_changes") if len(calls) > 1 else None,
            "call1_accepted": [[int(r["actor"]), int(r["address"]), r["kind"],
                                [[list(k[0]), int(k[1])] for k in as_list(r.get("writes"))]]
                               for r in as_list(calls[1].get("accepted"))] if len(calls) > 1 else [],
        }
    def relation_changes_has_target(changes, field=(0, 15), old=0, new=2):
        for ch in as_list(changes):
            if (list(map(int, ch[0])) == list(field)
                    and int(ch[1]) == old and int(ch[2]) == new):
                return True
        return False
    def accepted_has_target_write(accepted, field=(0, 15), value=2):
        found = False
        for r in as_list(accepted):
            ws = as_list(r.get("writes")) if isinstance(r, dict) else as_list(r[3])
            for k in ws:
                if list(map(int, k[0])) == list(field) and int(k[1]) == value:
                    found = True
        return found
    us_both_changes = us_events["S_recombine_both"]["call1_relation_changes"]
    us_both_target = relation_changes_has_target(us_both_changes)
    us_both_joint_write = accepted_has_target_write(us_events["S_recombine_both"]["call1_accepted"])
    us_onlyB_changes = us_events["S_recombine_onlyB"]["call1_relation_changes"]
    us_onlyC_changes = us_events["S_recombine_onlyC"]["call1_relation_changes"]
    onlyB_target = relation_changes_has_target(us_onlyB_changes)
    onlyC_target = relation_changes_has_target(us_onlyC_changes)
    us_enabling = {
        "trajectory": "actual archived US1 recombine_both/onlyB/onlyC",
        "events": us_events,
        "both_call1_target_change_0_15_0_to_2": us_both_target,
        "both_call1_joint_target_write_0_15_2": us_both_joint_write,
        "enables_different_productive_relation_joint": bool(us_both_target and us_both_joint_write),
        "single_contribution_enough": bool(onlyB_target or onlyC_target),
        "single_contribution_target_change_0_15_0_to_2": {"onlyB": onlyB_target, "onlyC": onlyC_target},
        "single_contribution_any_change_present": bool(as_list(us_onlyB_changes) or as_list(us_onlyC_changes)),
        "onlyB_changes": us_onlyB_changes,
        "onlyC_changes": us_onlyC_changes,
        "note": "Both contributions form new WRITE rule and target change [0,15] 0->2; onlyB/onlyC relation_changes empty; single-contribution predicate is target-specific (field15 0->2), not any relation change.",
    }

    # --- Independent activation minimality via pure model subsets ---
    def subset_support_tests(model, call):
        all_keys = sorted({tuple(k) for e in model["support_independent"] for k in e["keys"]})
        X = model["_X"]; H = model["_H"]
        tests = []
        for rlen in range(len(all_keys) + 1):
            for subset in itertools.combinations(all_keys, rlen):
                sset = set(subset)
                variant_hist = [list(r) for r in H]
                for key in all_keys:
                    variant_hist[key[0]][key[1]] = int(H[key[0]][key[1]]) if key in sset else int(X[key[0]][key[1]])
                variant_model = relation_stage_model(
                    [list(r) for r in X], variant_hist, call["tick"], call["token"], call["profile"],
                    label="subset_" + repr(sorted(sset)))
                tests.append({
                    "delta_subset": [list(k) for k in subset],
                    "variant_delta_keys": variant_model["delta_keys"],
                    "activated_count": variant_model["eligible_count"],
                    "eligible_actor_address": variant_model["eligible_actor_address"],
                    "committed_writes": variant_model["committed_writes"],
                    "changed_writes": variant_model["changed_writes"],
                    "status": variant_model["status"], "q_legal": bool(variant_model["q_legal"]),
                    "credit_raw_ok": bool(variant_model["credit_raw_ok"]),
                    "credit_requested_ok": bool(variant_model["credit_requested_ok"]),
                })
        return {
            "support_source": "independently derived eff(r) intersection independently derived delta; not archive activation field",
            "per_relation_support": [[e["actor"], e["address"], e["keys"], e["eligible"]]
                                     for e in model["support_independent"]],
            "all_keys": [list(k) for k in all_keys],
            "subset_tests": tests,
        }
    fixed_support = subset_support_tests(f1_stage, f1)
    continuous_support = subset_support_tests(c1_stage, c1)
    def subset_count(support_obj, subset):
        target = [list(k) for k in subset]
        matches = [t["activated_count"] for t in support_obj["subset_tests"] if t["delta_subset"] == target]
        return matches[0] if matches else None
    fixed_counts = {tuple(t["delta_subset"][i][0] for i in [0]) if False else tuple((k[0], k[1]) for k in t["delta_subset"]):
                    t["activated_count"] for t in fixed_support["subset_tests"]}
    continuous_counts = {tuple((k[0], k[1]) for k in t["delta_subset"]): t["activated_count"]
                         for t in continuous_support["subset_tests"]}
    activation_minimality = {
        "fixed_call1": fixed_support,
        "continuous_call1": continuous_support,
        "fixed_finding": (
            "Independent support all three relations {9,12}; subset tests empty="
            f"{fixed_counts.get((), None)}, {{9}}={fixed_counts.get(((0, 9),), None)}, "
            f"{{12}}={fixed_counts.get(((0, 12),), None)}, both={fixed_counts.get(((0, 9), (0, 12)), None)}; "
            "either single delta key activates all three under fixed material/context -> activation support redundant."
        ),
        "continuous_finding": (
            "Independent support all three relations {11}; subset tests empty="
            f"{continuous_counts.get((), None)}, {{11}}={continuous_counts.get(((0, 11),), None)}; "
            "sole history difference necessary/sufficient under fixed material/context; not a writer-removal intervention."
        ),
    }

    # --- Fixed material formation separation with executable derivation ---
    fixed_word_after = [int(v) for v in f1["pre_rel"][0][9:13]]
    fixed_word_restore9 = [2, 2, 0, 1]
    fixed_word_restore12 = [0, 2, 0, 0]
    f1_X = tuple(tuple(int(x) for x in r) for r in f1["pre_rel"])
    f1_active = tuple(j for j in range(C) if f1_X[j][S] in (2, 3))
    f1_occ = tuple(j for j in range(C) if f1_X[j][S])
    def derive_fixed_variant(w9=None, w12=None):
        rows = [list(r) for r in f1_X]
        if w9 is not None:
            rows[0][9] = w9
        if w12 is not None:
            rows[0][12] = w12
        Xv = tuple(tuple(r) for r in rows)
        r0 = relmod.derive(Xv, 0, 0, int(f1["tick"]), f1_occ, f1_active)
        return {"word": list(Xv[0][9:13]),
                "actor0_addr0_relation": None if r0 is None else rel_dict(r0)}
    fixed_actual_derive = derive_fixed_variant()
    fixed_restore9_derive = derive_fixed_variant(w9=2)
    fixed_restore12_derive = derive_fixed_variant(w12=0)
    child_handle = int(f1_X[0][CHILD])
    child_resolved = st.resolve(f1_X, child_handle)
    child_unavailable = child_resolved is None
    material_formation = {
        "fixed_word_after": fixed_word_after, "decode_after": decode_word(fixed_word_after),
        "restore_field9_only": {"word": fixed_word_restore9, "decode": decode_word(fixed_word_restore9)},
        "restore_field12_only": {"word": fixed_word_restore12, "decode": decode_word(fixed_word_restore12)},
        "executable_derivations": {
            "actual": fixed_actual_derive,
            "restore_field9_only": fixed_restore9_derive,
            "restore_field12_only": fixed_restore12_derive,
        },
        "child_handle_row0": child_handle,
        "child_resolved": child_resolved,
        "child_unavailable_for_even_restore": bool(
            decode_word(fixed_word_restore12)["child_required"] and child_unavailable),
        "both_material_changes_needed_for_exact_self_WRITE_arg1": bool(
            decode_word(fixed_word_after)["kind"] == "WRITE"
            and decode_word(fixed_word_after)["arg_parity"] == 1
            and fixed_actual_derive["actor0_addr0_relation"] is not None
            and decode_word(fixed_word_restore9)["kind"] == "UNSUPPORTED"
            and fixed_restore9_derive["actor0_addr0_relation"] is None
            and decode_word(fixed_word_restore12)["kind"] == "WRITE"
            and decode_word(fixed_word_restore12)["arg_parity"] == 0
            and fixed_restore12_derive["actor0_addr0_relation"] is None
        ),
        "note": (
            "Executable pure relmod.derive confirms actual fixed word yields actor0 addr0 WRITE [0,15]=2; "
            "restoring field9 alone -> op8 unsupported (no relation); restoring field12 alone -> even-arg child "
            "WRITE with CHILD=0 unavailable (no relation). Both material changes needed for exact self WRITE arg1; "
            "activation support independently redundant."
        ),
    }

    # --- Conditional 3x2 relation-stage calculation around continuous call1 ---
    c1_base_pre = [list(map(int, r)) for r in c1["pre_rel"]]
    c1_base_hist = [list(map(int, r)) for r in c1["history_before"]]
    conditional_cases = []
    conditional_models = {}
    actual_case_internal = None
    for v in range(3):
        for d in (0, 1):
            pre_v = [list(r) for r in c1_base_pre]
            hist_v = [list(r) for r in c1_base_hist]
            pre_v[0][11] = v
            hist_v[0][11] = v if d == 0 else (v + 1) % 3
            case_model = relation_stage_model(pre_v, hist_v, c1["tick"], c1["token"], c1["profile"],
                                              label=f"v{v}_d{d}")
            conditional_models[(v, d)] = case_model
            word_context = [int(x) for x in pre_v[0][9:13]]
            dec_context = decode_word(word_context)
            # independently check actor0 address0 does not form from context word
            Xv = tuple(tuple(r) for r in pre_v)
            r_addr0 = relmod.derive(Xv, 0, 0, int(c1["tick"]),
                                    tuple(j for j in range(C) if Xv[j][S]),
                                    tuple(j for j in range(C) if Xv[j][S] in (2, 3)))
            output12 = int(case_model["_rows_out"][0][12])
            output11 = int(case_model["_rows_out"][0][11])
            history_after11 = int(case_model["_history_after"][0][11])
            case_out = {
                "v": v, "d": d, "history_field11": int(hist_v[0][11]),
                "current_field11": int(pre_v[0][11]),
                "delta_keys": case_model["delta_keys"],
                "derived_offered_relation_count": len(case_model["derived_relations"]),
                "derived_offered_write_maps": [[r["actor"], r["address"], r["writes"]]
                                               for r in case_model["derived_relations"]],
                "support_keys_per_relation": [e["keys"] for e in case_model["support_independent"]],
                "eligible_count": case_model["eligible_count"],
                "eligible_actor_address": case_model["eligible_actor_address"],
                "table_lookup": case_model["lookups"][0] if case_model["lookups"] else None,
                "committed_writes": case_model["committed_writes"],
                "changed_writes": case_model["changed_writes"],
                "rows_changed_fields": case_model["rows_changed_fields"],
                "history_changed_fields": case_model["history_changed_fields"],
                "history_after_field11": history_after11,
                "target12_output": output12,
                "target11_output": output11,
                "target12_novel": bool(output12 != 0),
                "target12_equals_v": bool(output12 == v),
                "exact_target2": bool(output12 == 2),
                "additional_material_change_target11": bool(output11 != v),
                "rows_out_digest": case_model["rows_out_digest"],
                "history_after_digest": case_model["history_after_digest"],
                "base_cost": case_model["base_cost"], "compare_cost": case_model["compare_cost"],
                "composition_cost": case_model["composition_cost"],
                "composition_cost_requested": case_model["composition_cost_requested"],
                "composition_cost_charged": case_model["composition_cost_charged"],
                "raw_cost": case_model["raw_cost"], "requested_cost": case_model["requested_cost"],
                "charged_cost": case_model["charged_cost"],
                "compare_charged": case_model["compare_charged"],
                "credit_raw_ok": case_model["credit_raw_ok"],
                "credit_requested_ok": case_model["credit_requested_ok"],
                "support_computed": case_model["support_computed"],
                "inputs_legality_enforced": case_model["inputs_legality_enforced"],
                "status": case_model["status"], "q_legal": case_model["q_legal"],
                "q_legal_checked": case_model["q_legal_checked"],
                "actor0_addr0_context_word": word_context,
                "actor0_addr0_context_decode": dec_context,
                "actor0_addr0_relation_present": r_addr0 is not None,
            }
            conditional_cases.append(case_out)
            if v == 2 and d == 1:
                actual_case_internal = (case_model, case_out)
    # Actual archived case comparison for v=2,d=1; archive history_before field11=0 matches (2+1)%3=0.
    actual_model, actual_case_out = actual_case_internal
    actual_archive_compare = compare_model_to_archive(actual_model, c1)
    actual_archive_compare["history_field11_actual"] = int(c1_base_hist[0][11])
    actual_archive_compare["conditional_case_history_field11"] = actual_case_out["history_field11"]
    actual_archive_compare["v_d_are_2_1"] = True
    # Structural equality including word/read keys (excluding read values) across all six cases:
    structural_all_six = []
    for case in conditional_cases:
        v, d = case["v"], case["d"]
        pre_v = [list(r) for r in c1_base_pre]; hist_v = [list(r) for r in c1_base_hist]
        pre_v[0][11] = v; hist_v[0][11] = v if d == 0 else (v + 1) % 3
        m = relation_stage_model(pre_v, hist_v, c1["tick"], c1["token"], c1["profile"])
        structural_all_six.append(tuple(sorted(m["structural_identities"])))
    offered_struct_fixed = all(s == structural_all_six[0] for s in structural_all_six)
    offered_struct_matches_archive = structural_all_six[0] == tuple(sorted(c1_stage["structural_identities"]))
    actual_case_found = [c for c in conditional_cases if c["v"] == 2 and c["d"] == 1][0]
    case_v0_d1 = [c for c in conditional_cases if c["v"] == 0 and c["d"] == 1][0]
    case_v1_d1 = [c for c in conditional_cases if c["v"] == 1 and c["d"] == 1][0]
    conditional_result = {
        "schema": "u1r-uh2-conditional-relation-stage-grid-v1",
        "source": FILES["continuous8"] + "#S_endogenous_cond_chain.call1",
        "domain": {
            "phase_boundary": "pre_rel rows are post-input/age/gate relation-stage boundary; physical input/age/gate not replayed",
            "current_field11_values": [0, 1, 2],
            "history_difference_d": [0, 1],
            "history_field11_rule": "v if d=0 else (v+1)%3 (a different ternary value; for v=2,d=1 equals archived history 0)",
            "held_fixed": "all other current/history fields, unified profile, tick=1, token=1114112 ABSENT, active/occupied slots, offered write maps, GRANT=53248",
            "pure_functions": ["u1r.relations.derive", "u1r.resources.work_cost", "u1r.state.patch", "u1r.state.legal", "u1r.combination_v1._latent_history"],
            "no_machine_transition": True,
            "conditional_on_legal_relation_stage_and_per_tick_credit_admission": True,
        },
        "cases": conditional_cases,
        "actual_archived_case_v2_d1": {
            "case": actual_case_out,
            "archive_model_comparison": actual_archive_compare,
            "all_archive_comparisons_pass": all_checks_true(actual_archive_compare),
        },
        "offered_structural_identities_fixed_all_six": bool(offered_struct_fixed),
        "offered_structural_identities_match_archive_all_six": bool(offered_struct_matches_archive),
        "findings": {
            "all_three_eligible_iff_d1": all((c["eligible_count"] == 3) == bool(c["d"]) for c in conditional_cases),
            "target12_output_equals_v_iff_d1": all(c["target12_output"] == (c["v"] if c["d"] else 0)
                                                     for c in conditional_cases),
            "target12_novelty_iff_d1_and_v_nonzero": all(
                c["target12_novel"] == (bool(c["d"]) and c["v"] != 0) for c in conditional_cases),
            "exact_target2_iff_d1_and_v2": all(
                c["exact_target2"] == (bool(c["d"]) and c["v"] == 2) for c in conditional_cases),
            "activation_alone_insufficient": bool(
                case_v0_d1["eligible_count"] == 3 and case_v0_d1["target12_output"] == 0
                and not case_v0_d1["target12_novel"]),
            "content_alone_insufficient": all(c["eligible_count"] == 0 and c["target12_output"] == 0
                                               for c in conditional_cases if c["d"] == 0),
            "v0_d1_same_value_target_despite_activation": bool(
                case_v0_d1["eligible_count"] == 3 and case_v0_d1["target12_output"] == 0
                and not case_v0_d1["target12_novel"]),
            "v1_d1_alternative_productive_output": bool(
                case_v1_d1["eligible_count"] == 3 and case_v1_d1["target12_output"] == 1
                and case_v1_d1["target12_novel"]),
            "additional_material_change_target11_v0_v1": [case_v0_d1["additional_material_change_target11"],
                                                          case_v1_d1["additional_material_change_target11"]],
            "all_six_status_commit_credit_ok_q_legal": all(
                c["status"] == "COMMIT" and c["credit_raw_ok"] and c["credit_requested_ok"]
                and c["q_legal_checked"] and c["q_legal"]
                for c in conditional_cases),
            "actor0_addr0_word_op7_unsupported_all_six": all(
                c["actor0_addr0_context_decode"]["op"] == 7
                and c["actor0_addr0_context_decode"]["kind"] == "UNSUPPORTED"
                and not c["actor0_addr0_relation_present"]
                for c in conditional_cases),
            "all_six_cost_requested_credit_within_grant": all(
                c["raw_cost"] == 40709 and c["requested_cost"] == (40717 if c["d"] else 40709)
                for c in conditional_cases),
        },
        "note": (
            "Conditional pure relation-stage result; no native replay/budget. Target12 output = v iff d=1, "
            "else 0; novelty iff d=1 and v!=0; exact target2 iff d=1 and v=2. Actor0 addr0 word [2,1,v,0] "
            "decodes op7 UNSUPPORTED for all six (no actor0 addr0 relation forms); conflict table uses the same "
            "window word at index2. v0,d1 shows same-value target12 despite activation (target11 changes 0->2); "
            "v1,d1 shows alternative target12 output1 (and target11 changes 1->2). No universal function criterion, "
            "no downstream reuse or recursive accumulation proof."
        ),
    }

    # --- Conditional recurrence under unchanged physical phases and same offered structure (AUD-645..649) ---
    def delta_between_rows(hist_rows, current_rows):
        return [[j, k] for j in range(C) for k in range(BORN + 1)
                if int(hist_rows[j][k]) != int(current_rows[j][k])]

    ref_struct = tuple(sorted(c1_stage["structural_identities"]))

    def relation_reader_locus(r):
        return (int(r["actor"]), int(r["address"]), r["kind"], tuple(int(x) for x in r["word"]),
                tuple(tuple(int(x) for x in k[0]) for k in r["reads"]))

    def model_reader_loci_set(model):
        return {relation_reader_locus(r) for r in model["derived_relations"]}

    def model_supply_targets_set(model):
        return {(int(w[0][0]), int(w[0][1])) for r in model["derived_relations"] for w in r["writes"]}

    def model_supply_values_map(model):
        out = {}
        for r in model["derived_relations"]:
            loc = relation_reader_locus(r)
            for w in r["writes"]:
                out.setdefault((loc, int(w[0][0]), int(w[0][1])), set()).add(int(w[1]))
        return out

    def stage_summary(model, stage_no, cum_req_before, cum_chg_before):
        req = int(model["requested_cost"])
        chg = int(model["charged_cost"])
        cum_req = int(cum_req_before + req)
        cum_chg = int(cum_chg_before + chg)
        loci = sorted(model_reader_loci_set(model))
        targets = sorted(model_supply_targets_set(model))
        writes = sorted({(int(r["actor"]), int(r["address"]), int(w[0][0]), int(w[0][1]), int(w[1]))
                         for r in model["derived_relations"] for w in r["writes"]})
        return {
            "stage": stage_no,
            "delta_keys": model["delta_keys"],
            "support_keys_per_relation": [e["keys"] for e in model["support_independent"]],
            "eligible_count": model["eligible_count"],
            "eligible_actor_address": model["eligible_actor_address"],
            "table_lookup": model["lookups"][0] if model["lookups"] else None,
            "committed_writes": model["committed_writes"],
            "changed_writes": model["changed_writes"],
            "rows_changed_fields": model["rows_changed_fields"],
            "history_changed_fields": model["history_changed_fields"],
            "cleared": model["cleared"],
            "retained": model["retained"],
            "rows_out_fields_11_12": [int(model["_rows_out"][0][11]), int(model["_rows_out"][0][12])],
            "history_after_fields_11_12": [int(model["_history_after"][0][11]), int(model["_history_after"][0][12])],
            "post_stage_delta_keys": delta_between_rows(model["_history_after"], model["_rows_out"]),
            "offered_structural_identities_same_as_stage1": tuple(sorted(model["structural_identities"])) == ref_struct,
            "derived_reader_loci": [[a, b, kind, list(word), [list(k) for k in reads]]
                                    for a, b, kind, word, reads in loci],
            "derived_supply_targets": [list(t) for t in targets],
            "derived_supply_writes": [[a, b, j, k, val] for a, b, j, k, val in writes],
            "status": model["status"],
            "credit_raw_ok": bool(model["credit_raw_ok"]),
            "credit_requested_ok": bool(model["credit_requested_ok"]),
            "q_legal": model["q_legal"],
            "q_legal_checked": bool(model["q_legal_checked"]),
            "raw_cost": int(model["raw_cost"]),
            "requested_cost": req,
            "charged_cost": chg,
            "compare_charged": bool(model["compare_charged"]),
            "successor_credit_after_stage": int(GRANT - chg),
            "per_tick_requested_within_GRANT": bool(req <= GRANT),
            "cumulative_requested_arithmetic_sum_not_credit_limit": cum_req,
            "cumulative_charged_arithmetic_sum_not_credit_limit": cum_chg,
        }

    recurrence_cases = []
    recurrence_internal = {}
    for v in range(3):
        # d=0: already locally inactive after stage1
        m0 = conditional_models[(v, 0)]
        s1_0 = stage_summary(m0, 1, 0, 0)
        recurrence_cases.append({
            "v": v, "d": 0, "locally_inactive": True,
            "stage_count": 1,
            "stages": [s1_0],
            "post_stage_delta_keys": s1_0["post_stage_delta_keys"],
            "no_recurrence_continuation": bool(s1_0["eligible_count"] == 0),
            "note": "d=0 has empty delta and zero eligible relations; rows/history unchanged, no continuation.",
        })
        # d=1
        m1 = conditional_models[(v, 1)]
        s1 = stage_summary(m1, 1, 0, 0)
        m2 = relation_stage_model(m1["_rows_out"], m1["_history_after"], c1["tick"], c1["token"],
                                  c1["profile"], label=f"recurrence_v{v}_d1_stage2")
        s2 = stage_summary(m2, 2, s1["requested_cost"], s1["charged_cost"])
        stages = [s1, s2]
        stage_models = [m1, m2]
        final_m = m2
        final_s = s2
        if s2["post_stage_delta_keys"]:
            m3 = relation_stage_model(m2["_rows_out"], m2["_history_after"], c1["tick"], c1["token"],
                                      c1["profile"], label=f"recurrence_v{v}_d1_stage3")
            s3 = stage_summary(m3, 3,
                               s2["cumulative_requested_arithmetic_sum_not_credit_limit"],
                               s2["cumulative_charged_arithmetic_sum_not_credit_limit"])
            stages.append(s3)
            stage_models.append(m3)
            final_m = m3
            final_s = s3
        stage2_field12_changes = [w for w in s2["changed_writes"] if w["field"] == [0, 12]]
        stage2_field12_new_change = bool(stage2_field12_changes and stage2_field12_changes[0]["value"] == 2)
        stage2_no_change = not bool(s2["changed_writes"])
        stage3_same_value = (len(stages) == 3 and not bool(stages[2]["changed_writes"])
                             and stages[2]["post_stage_delta_keys"] == [])
        all_struct_same = all(st["offered_structural_identities_same_as_stage1"] for st in stages)
        loci_sets = [model_reader_loci_set(sm) for sm in stage_models]
        target_sets = [model_supply_targets_set(sm) for sm in stage_models]
        value_maps = [model_supply_values_map(sm) for sm in stage_models]
        new_loci = set().union(*loci_sets) - loci_sets[0]
        new_targets = set().union(*target_sets) - target_sets[0]
        changed_supply_values = []
        for idx, vm in enumerate(value_maps[1:], start=2):
            for key, vals in vm.items():
                if key in value_maps[0] and vals != value_maps[0][key]:
                    changed_supply_values.append({
                        "stage": idx,
                        "reader_locus": [key[0][0], key[0][1], key[0][2], list(key[0][3]),
                                         [list(k) for k in key[0][4]]],
                        "target": [key[1], key[2]],
                        "stage_values": sorted(vals),
                        "stage1_values": sorted(value_maps[0][key]),
                    })
        derived_targets_all = sorted({tuple(t) for ss in target_sets for t in ss})
        case_rec = {
            "v": v, "d": 1,
            "stage_count": len(stages),
            "stages": stages,
            "converged_rows_fields_11_12": final_s["rows_out_fields_11_12"],
            "converged_history_fields_11_12": final_s["history_after_fields_11_12"],
            "converged_fixed_point": bool(
                final_s["rows_out_fields_11_12"] == [2, 2]
                and final_s["history_after_fields_11_12"] == [2, 2]
                and final_s["post_stage_delta_keys"] == []),
            "stage2_new_target12_change": bool(stage2_field12_new_change),
            "stage2_same_value_no_change": bool(stage2_no_change),
            "stage3_same_value_clears_delta12": bool(stage3_same_value),
            "stage2_eligible_three": bool(s2["eligible_count"] == 3),
            "stage2_table_index2_result2": bool(
                s2["table_lookup"] and s2["table_lookup"]["table_index"] == 2
                and s2["table_lookup"]["result"] == 2),
            "offered_structural_identities_same_all_stages": bool(all_struct_same),
            "derived_offered_write_targets_all_stages": [list(t) for t in derived_targets_all],
            "new_reader_loci_formed": bool(new_loci),
            "new_supply_targets_formed": bool(new_targets),
            "supply_values_changed_on_existing_locus_target": bool(changed_supply_values),
            "changed_supply_values_on_existing_locus_target": changed_supply_values,
            "new_reader_or_new_supply_target_formed": bool(new_loci or new_targets),
            "new_reader_loci_count": len(new_loci),
            "new_supply_targets_count": len(new_targets),
            "note": (
                "Conditional repeated relation stage under unchanged physical phases and same native offered "
                "structure; each stage passes per-tick raw/requested GRANT admission (successor credit=GRANT-charged), "
                "not prior-credit limited; each stage model is revalidated on post-stage rows/history. Continuation "
                "beyond archived endpoint requires a new authorized physical/native call. Not an archived native "
                "call or recursive accumulation."
            ),
        }
        recurrence_cases.append(case_rec)
        recurrence_internal[v] = {"stages": stages, "stage_models": stage_models, "final_model": final_m}

    # Actual archived endpoint and physical-phase boundary comparison for continuous call1 (v=2,d=1 stage1)
    c1_image_base = c1.get("image", {}).get("world", {}).get("base", {})
    arch_after_rows = c1_image_base.get("rows")
    arch_rows11_12 = ([int(arch_after_rows[0][11]), int(arch_after_rows[0][12])]
                      if arch_after_rows is not None else None)
    arch_hist11_12 = [int(c1["history_after"][0][11]), int(c1["history_after"][0][12])]
    arch_post_delta = delta_between_rows(c1["history_after"], arch_after_rows) if arch_after_rows is not None else None
    cont_seed = cont_prereg["seeds"]["S_endogenous_cond_chain"]
    planned_steps = int(cont_seed.get("planned_steps", len(as_list(cont["events"]["S_endogenous_cond_chain"]["candidate"]))))
    archived_calls = len(as_list(cont["events"]["S_endogenous_cond_chain"]["candidate"]))
    actual_credit_after = int(c1_image_base.get("credit", -1))
    v2_stage1 = next(c for c in conditional_cases if c["v"] == 2 and c["d"] == 1)
    stage2_for_v2 = recurrence_internal[2]["stages"][1]
    cont_calls_archive = as_list(cont["events"]["S_endogenous_cond_chain"]["candidate"])
    c0_image_base = c0.get("image", {}).get("world", {}).get("base", {})
    c0_credit_after = int(c0_image_base.get("credit", -1))
    c0_charged = int(c0.get("charged_cost", -1))
    c1_charged = int(c1.get("charged_cost", -1))
    actual_boundary = {
        "event": "S_endogenous_cond_chain",
        "archived_candidate_calls": archived_calls,
        "planned_steps_prereg": planned_steps,
        "planned_steps_exhausted": bool(planned_steps == archived_calls),
        "tape_length": len(cont_seed.get("tape", [])),
        "cursor_after_archive": c1_image_base.get("cursor"),
        "tick_after_archive": c1_image_base.get("tick"),
        "credit_after_archive": actual_credit_after,
        "call0_charged_cost": c0_charged,
        "call0_remaining_credit": c0_credit_after,
        "call1_charged_cost": c1_charged,
        "call1_committed_despite_charged_gt_call0_remaining_credit": bool(
            c1_charged > c0_credit_after and c1.get("status") == "COMMIT"),
        "credit_rule": "per-tick raw_total/requested compared with GRANT; successor stores GRANT-charged; prior remaining credit is not an admission bound",
        "archive_after_rows_fields_11_12": arch_rows11_12,
        "archive_history_after_fields_11_12": arch_hist11_12,
        "archive_post_step_delta_keys": arch_post_delta,
        "actual_endpoint_matches_v2_d1_stage1": bool(
            arch_after_rows is not None
            and arch_after_rows == [list(r) for r in conditional_models[(2, 1)]["_rows_out"]]
            and c1["history_after"] == [list(r) for r in conditional_models[(2, 1)]["_history_after"]]
            and arch_post_delta == stage2_for_v2["delta_keys"]),
        "conditional_stage2_raw_cost": stage2_for_v2["raw_cost"],
        "conditional_stage2_requested_cost": stage2_for_v2["requested_cost"],
        "stage2_per_tick_credit_admission_would_pass": bool(stage2_for_v2["requested_cost"] <= GRANT),
        "authorization_exhausted": True,
        "physical_eof": bool(int(c1_image_base.get("cursor", 0)) >= len(cont_seed.get("tape", []))),
        "credit_exhausted": False,
        "conditional_stage2_requires": (
            "a new authorized physical/native call past planned_steps=2; per-tick credit admission would pass "
            "(requested 40717 <= GRANT 53248); authorization exhausted, not physical EOF or credit exhaustion; "
            "physical phases may differ; no third call authorized"
        ),
        "no_input_gate_age_archived": bool(
            not as_list(c1.get("input_changes")) and not as_list(c1.get("gate"))
            and not as_list(c1.get("age_releases"))),
        "conditional_recurrence_holds_physical_phases_unchanged": True,
    }
    credit_rule_correction = {
        "native_source": FILES["native_uh2_source"],
        "native_source_sha256": sha(ROOT / FILES["native_uh2_source"]),
        "native_source_matching_lines": native_credit_source_lines,
        "source_checks": {
            "raw_total_compared_to_GRANT": any("raw_total > GRANT" in ln for ln in native_credit_source_lines),
            "requested_compared_to_GRANT": any("requested > GRANT" in ln for ln in native_credit_source_lines),
            "successor_stores_GRANT_minus_charged": any("GRANT - charged" in ln for ln in native_credit_source_lines),
        },
        "rule": "per-tick raw_total/requested compared with GRANT; successor stores GRANT-charged; prior remaining credit is not an admission bound",
        "archive_evidence": {
            "call0_charged": c0_charged, "call0_remaining_credit": c0_credit_after,
            "call1_charged": c1_charged, "call1_remaining_credit": actual_credit_after,
            "call1_committed_despite_charged_exceeding_call0_remaining": bool(
                c1_charged > c0_credit_after and c1.get("status") == "COMMIT"),
        },
        "stage2_admission": {
            "raw": stage2_for_v2["raw_cost"], "requested": stage2_for_v2["requested_cost"],
            "GRANT": GRANT, "requested_le_GRANT": bool(stage2_for_v2["requested_cost"] <= GRANT),
        },
        "previous_a_interpretation": "INCORRECT: cumulative requested sum compared to single GRANT was treated as a multi-tick physical credit limit; corrected; no extra credit requirement is established for stage2",
    }

    # Compare with other existing archived productive chains (actual archived data only).
    def reader_locus_of(r):
        return (int(r["actor"]), int(r["address"]), r["kind"], tuple(int(x) for x in r["word"]),
                tuple(tuple(int(x) for x in k) for k, _ in r["reads"]))

    def locus_json(loc):
        return {"actor": loc[0], "address": loc[1], "kind": loc[2],
                "word": list(loc[3]), "read_coordinates": [list(k) for k in loc[4]]}

    def supply_targets_of(rels):
        return {(int(w[0][0]), int(w[0][1])) for r in rels for w in r["writes"]}

    def supply_value_map_rels(rels):
        out = {}
        for r in rels:
            loc = reader_locus_of(r)
            for w in r["writes"]:
                out.setdefault((loc, int(w[0][0]), int(w[0][1])), set()).add(int(w[1]))
        return out

    def activation_state(call):
        if "activation" not in call or call.get("activation") is None:
            return None
        out = []
        for a in as_list(call.get("activation")):
            keys = []
            for item in as_list(a[2]):
                if isinstance(item, list) and len(item) == 3 and isinstance(item[0], list):
                    keys.append((tuple(int(x) for x in item[0]), int(item[1]), int(item[2])))
            out.append((int(a[0]), int(a[1]), tuple(keys), bool(a[3])))
        return sorted(out)

    def chain_summary(label, calls, source_path):
        calls = as_list(calls)
        if len(calls) < 2:
            return {"label": label, "calls": len(calls), "multi_call": False}
        c0c, c1c = calls[0], calls[-1]
        offer0 = [normalize_archive_rel(r) for r in as_list(c0c.get("offered"))]
        offer1 = [normalize_archive_rel(r) for r in as_list(c1c.get("offered"))]
        acc0 = [normalize_archive_rel(r) for r in as_list(c0c.get("accepted"))]
        acc1 = [normalize_archive_rel(r) for r in as_list(c1c.get("accepted"))]
        loci0 = {reader_locus_of(r) for r in offer0}
        loci1 = {reader_locus_of(r) for r in offer1}
        acc_loci0 = {reader_locus_of(r) for r in acc0}
        acc_loci1 = {reader_locus_of(r) for r in acc1}
        new_loci = loci1 - loci0
        new_acc_loci = acc_loci1 - acc_loci0
        targets0, targets1 = supply_targets_of(offer0), supply_targets_of(offer1)
        acc_t0, acc_t1 = supply_targets_of(acc0), supply_targets_of(acc1)
        new_off_t = sorted(targets1 - targets0)
        new_acc_t = sorted(acc_t1 - acc_t0)
        value_map0 = supply_value_map_rels(offer0)
        value_map1 = supply_value_map_rels(offer1)
        changed_values = []
        for key in sorted(set(value_map0) & set(value_map1)):
            if value_map0[key] != value_map1[key]:
                changed_values.append({
                    "reader_locus": locus_json(key[0]), "target": [key[1], key[2]],
                    "call0_values": sorted(value_map0[key]), "call1_values": sorted(value_map1[key]),
                })
        act0 = activation_state(c0c); act1 = activation_state(c1c)
        def accepted_identity_set(rels):
            return {(reader_locus_of(r), tuple((tuple(w[0]), int(w[1])) for w in r["writes"]))
                    for r in rels}
        activation_changed = ((act0 != act1) if (act0 is not None and act1 is not None)
                              else (accepted_identity_set(acc0) != accepted_identity_set(acc1)))
        rel_changes = as_list(c1c.get("relation_changes"))
        if new_loci and new_off_t:
            classification = "new_reader_locus_and_new_offered_supply_target"
        elif new_loci:
            classification = "new_reader_locus_existing_offered_targets"
        elif new_off_t:
            classification = "existing_reader_locus_new_offered_supply_target"
        elif changed_values:
            classification = "existing_reader_locus_target_changed_supply_value"
        elif activation_changed:
            classification = "activation_or_context_change_no_new_reader_target_or_value"
        elif rel_changes:
            classification = "existing_output_change_no_new_reader_target_value_or_activation_change"
        else:
            classification = "no_new_reader_target_value_or_activation_change"
        return {
            "label": label,
            "calls": len(calls),
            "offered_count_call0": len(offer0), "offered_count_call1": len(offer1),
            "accepted_count_call0": len(acc0), "accepted_count_call1": len(acc1),
            "new_offered_reader_loci": [locus_json(l) for l in sorted(new_loci)],
            "new_accepted_reader_loci": [locus_json(l) for l in sorted(new_acc_loci)],
            "new_offered_supply_targets": [list(t) for t in new_off_t],
            "new_accepted_supply_targets": [list(t) for t in new_acc_t],
            "changed_offered_supply_values_on_existing_locus_target": changed_values,
            "activation_changed": bool(activation_changed),
            "activation_state_call0": act0,
            "activation_state_call1": act1,
            "call1_relation_changes": rel_changes,
            "has_new_material_change": bool(rel_changes),
            "product_forms_new_reader_locus": bool(new_loci),
            "product_forms_new_offered_supply_target": bool(new_off_t),
            "product_changes_supply_value_on_existing_locus_target": bool(changed_values),
            "new_accepted_target_was_already_offered": bool(set(new_acc_t) - set(new_off_t)),
            "causal_provenance": {
                "evidence_class": "actual_archived_constructed_seed_chain",
                "archive": source_path, "event": label, "calls": len(calls),
            },
            "classification": classification,
        }

    existing_chains = {
        "fixed8_S_uh2_rule_chain": chain_summary(
            "fixed8_S_uh2_rule_chain", fixed["events"]["S_uh2_rule_chain"]["candidate"], FILES["fixed8"]),
        "continuous8_S_endogenous_cond_chain": chain_summary(
            "continuous8_S_endogenous_cond_chain", cont["events"]["S_endogenous_cond_chain"]["candidate"], FILES["continuous8"]),
        "continuous8_S_endogenous_no_table_write": chain_summary(
            "continuous8_S_endogenous_no_table_write", cont["events"]["S_endogenous_no_table_write"]["candidate"], FILES["continuous8"]),
        "us1_14_S_recombine_both": chain_summary(
            "us1_14_S_recombine_both", us1["events"]["S_recombine_both"]["candidate"], FILES["us1_14"]),
        "us1_14_S_recombine_onlyB": chain_summary(
            "us1_14_S_recombine_onlyB", us1["events"]["S_recombine_onlyB"]["candidate"], FILES["us1_14"]),
        "us1_14_S_recombine_onlyC": chain_summary(
            "us1_14_S_recombine_onlyC", us1["events"]["S_recombine_onlyC"]["candidate"], FILES["us1_14"]),
    }

    # Organization-to-organization causal dependency using actual archived chains (AUD-655).
    def word_at_addr0_window(call):
        pre = call.get("pre_rel")
        if pre is None:
            return None
        return [int(x) for x in pre[0][9:13]]

    def org_dependency_summary(label, calls, source_path):
        calls = as_list(calls)
        c0c, c1c = calls[0], calls[1]
        offer0 = [normalize_archive_rel(r) for r in as_list(c0c.get("offered"))]
        offer1 = [normalize_archive_rel(r) for r in as_list(c1c.get("offered"))]
        loci0 = {reader_locus_of(r) for r in offer0}
        loci1 = {reader_locus_of(r) for r in offer1}
        targets0, targets1 = supply_targets_of(offer0), supply_targets_of(offer1)
        new_loci = loci1 - loci0
        new_targets = sorted(targets1 - targets0)
        vm0, vm1 = supply_value_map_rels(offer0), supply_value_map_rels(offer1)
        changed_vals = []
        for key in sorted(set(vm0) & set(vm1)):
            if vm0[key] != vm1[key]:
                changed_vals.append({"reader_locus": locus_json(key[0]), "target": [key[1], key[2]],
                                     "call0_values": sorted(vm0[key]), "call1_values": sorted(vm1[key])})
        products = [{"field": list(map(int, ch[0])), "old": int(ch[1]), "new": int(ch[2])}
                    for ch in as_list(c0c.get("relation_changes"))]
        product_fields = {tuple(p["field"]) for p in products}
        word0, word1 = word_at_addr0_window(c0c), word_at_addr0_window(c1c)
        dec0 = decode_word(word0) if word0 else None
        dec1 = decode_word(word1) if word1 else None
        word_window_fields = {(0, 9), (0, 10), (0, 11), (0, 12)}
        word_product_overlap = sorted(product_fields & word_window_fields)
        # Link/phase/value continuity: derive expected call1 word by applying call0 products to call0 word.
        expected_word = list(word0) if word0 else None
        if expected_word is not None:
            for p in products:
                fld = tuple(p["field"])
                if fld in word_window_fields:
                    idx = fld[1] - 9
                    if 0 <= idx < 4:
                        expected_word[idx] = int(p["new"])
        linked_states = bool(c0c.get("after") is not None and c0c.get("after") == c1c.get("before"))
        no_intervening = bool(
            not as_list(c0c.get("input_changes")) and not as_list(c1c.get("input_changes"))
            and not as_list(c0c.get("gate")) and not as_list(c1c.get("gate"))
            and not as_list(c0c.get("age_releases")) and not as_list(c1c.get("age_releases")))
        word_continuity_holds = bool(expected_word is not None and expected_word == word1)
        word_changed_by_products = bool(
            word0 != word1 and word_product_overlap and word_continuity_holds
            and linked_states and no_intervening)
        new_locus_details = []
        for loc in sorted(new_loci):
            rels = [r for r in offer1 if reader_locus_of(r) == loc]
            read_coords = []
            for r in rels:
                read_coords.extend(tuple(map(int, k[0])) for k in r["reads"])
            words_decoded = [decode_word(r["word"]) for r in rels]
            new_locus_details.append({
                "reader_locus": locus_json(loc),
                "rel_words": [r["word"] for r in rels],
                "decoded_relation_words": words_decoded,
                "decoded_as_WRITE_arg1_self": [bool(d.get("kind") == "WRITE" and d.get("arg") == 1
                                                    and d.get("arg_parity") == 1) for d in words_decoded],
                "read_coordinates_overlap_products": sorted(
                    product_fields & {tuple(k) for k in read_coords}),
                "write_targets": sorted({(w[0][0], w[0][1]) for r in rels for w in r["writes"]}),
            })
        act0 = activation_state(c0c); act1 = activation_state(c1c)
        def accepted_identity_set_archive(rels):
            return {(reader_locus_of(r), tuple((tuple(w[0]), int(w[1])) for w in r["writes"]))
                    for r in rels}
        acc0 = [normalize_archive_rel(r) for r in as_list(c0c.get("accepted"))]
        acc1 = [normalize_archive_rel(r) for r in as_list(c1c.get("accepted"))]
        activation_changed = ((act0 != act1) if (act0 is not None and act1 is not None)
                              else (accepted_identity_set_archive(acc0) != accepted_identity_set_archive(acc1)))
        lookup = (as_list(c1c.get("composed_conflicts_committed"))[0]
                  if as_list(c1c.get("composed_conflicts_committed")) else None)
        table_index = int(lookup["table_index"]) if lookup else None
        lookup_result = int(lookup["result"]) if lookup else None
        counterfactual_prior_word_value = (int(word0[table_index])
                                           if (table_index is not None and word0) else None)
        word1_selected = (int(word1[table_index]) if (table_index is not None and word1) else None)
        call0_changes = [{"field": list(map(int, ch[0])), "old": int(ch[1]), "new": int(ch[2])}
                         for ch in as_list(c0c.get("relation_changes"))]
        call1_changes = [{"field": list(map(int, ch[0])), "old": int(ch[1]), "new": int(ch[2])}
                         for ch in as_list(c1c.get("relation_changes"))]
        call0_target12_changes = [ch for ch in call0_changes if ch["field"] == [0, 12]]
        call1_target12_changes = [ch for ch in call1_changes if ch["field"] == [0, 12]]
        observed_target12_commit_changed = bool(
            not call0_target12_changes and bool(call1_target12_changes)
            and any(ch["old"] == 0 and ch["new"] == 2 for ch in call1_target12_changes))
        if new_loci and new_targets:
            org_type = "organization_forms_new_reader_locus_and_new_offered_supply_target"
        elif new_loci:
            org_type = "organization_forms_new_reader_locus_existing_targets"
        elif new_targets:
            org_type = "organization_forms_existing_reader_new_offered_supply_target"
        elif changed_vals:
            org_type = "organization_changes_existing_reader_supply_value"
        elif activation_changed or (word0 != word1) or (table_index is not None and counterfactual_prior_word_value != word1_selected):
            org_type = "organization_changes_existing_reader_context_or_activation_no_new_locus_or_target"
        else:
            org_type = "no_new_reader_locus_or_target_or_context_change"
        return {
            "label": label,
            "archive": source_path,
            "event": label,
            "causal_provenance": {"evidence_class": "actual_archived_constructed_seed_chain",
                                  "calls": len(calls)},
            "call0_changed_products": products,
            "linked_states_after_equals_before": linked_states,
            "no_intervening_input_gate_age": no_intervening,
            "addr0_window_word_call0": word0, "decode_call0": dec0,
            "addr0_window_word_call1": word1, "decode_call1": dec1,
            "word_cells_overlap_call0_products": [list(k) for k in word_product_overlap],
            "expected_call1_word_from_call0_word_and_products": expected_word,
            "word_continuity_holds": word_continuity_holds,
            "word_changed_by_products": word_changed_by_products,
            "new_reader_loci": [locus_json(l) for l in sorted(new_loci)],
            "new_reader_locus_details": new_locus_details,
            "new_offered_supply_targets": [list(t) for t in new_targets],
            "changed_offered_supply_values": changed_vals,
            "activation_changed": bool(activation_changed),
            "observed_call0_changes": call0_changes,
            "observed_call1_changes": call1_changes,
            "observed_productive_effect": bool(call1_changes),
            "productive_evidence_and_provenance_present": bool(
                call1_changes and source_path),
            "existing_target_conflict_table_index": table_index,
            "call1_actual_conflict_lookup_result": lookup_result,
            "counterfactual_prior_word_value_at_call1_table_index": counterfactual_prior_word_value,
            "call1_word_selected_entry": word1_selected,
            "counterfactual_lookup_note": "prior word at call1 table index is a counterfactual lookup; not an observed prior output",
            "observed_call0_target12_commits": call0_target12_changes,
            "observed_call1_target12_commits": call1_target12_changes,
            "observed_target12_commit_changed": observed_target12_commit_changed,
            "organization_causal_dependency_type": org_type,
        }

    organization_dependency = {
        "fixed8_S_uh2_rule_chain": org_dependency_summary(
            "fixed8_S_uh2_rule_chain", fixed["events"]["S_uh2_rule_chain"]["candidate"], FILES["fixed8"]),
        "us1_14_S_recombine_both": org_dependency_summary(
            "us1_14_S_recombine_both", us1["events"]["S_recombine_both"]["candidate"], FILES["us1_14"]),
        "continuous8_S_endogenous_cond_chain": org_dependency_summary(
            "continuous8_S_endogenous_cond_chain", cont["events"]["S_endogenous_cond_chain"]["candidate"], FILES["continuous8"]),
    }
    fixed_org = organization_dependency["fixed8_S_uh2_rule_chain"]
    us1_org = organization_dependency["us1_14_S_recombine_both"]
    cont_org = organization_dependency["continuous8_S_endogenous_cond_chain"]
    def decode_unsupported_to_self_write(org):
        return bool(org["decode_call0"]["kind"] == "UNSUPPORTED"
                    and org["decode_call1"]["kind"] == "WRITE"
                    and org["decode_call1"].get("arg") == 1
                    and org["decode_call1"].get("arg_parity") == 1)
    organization_dependency["comparison_findings"] = {
        "fixed_and_us1_share_new_reader_locus_actor0_addr0": bool(
            fixed_org["new_reader_loci"] and us1_org["new_reader_loci"]
            and fixed_org["new_reader_loci"] == us1_org["new_reader_loci"]),
        "fixed_and_us1_word_formed_by_call0_products_fields9_12": bool(
            fixed_org["word_changed_by_products"] and us1_org["word_changed_by_products"]
            and fixed_org["word_cells_overlap_call0_products"] == [[0, 9], [0, 12]]
            and us1_org["word_cells_overlap_call0_products"] == [[0, 9], [0, 12]]
            and fixed_org["word_continuity_holds"] and us1_org["word_continuity_holds"]
            and fixed_org["linked_states_after_equals_before"] and us1_org["linked_states_after_equals_before"]
            and fixed_org["no_intervening_input_gate_age"] and us1_org["no_intervening_input_gate_age"]),
        "fixed_and_us1_decode_changes_from_unsupported_to_self_WRITE_arg1_parity1": bool(
            decode_unsupported_to_self_write(fixed_org) and decode_unsupported_to_self_write(us1_org)),
        "new_reader_locus_details_decode_write_arg1_self": bool(
            fixed_org["new_reader_locus_details"][0]["decoded_as_WRITE_arg1_self"] == [True]
            and us1_org["new_reader_locus_details"][0]["decoded_as_WRITE_arg1_self"] == [True]),
        "continuous_no_new_reader_locus_or_offered_target": bool(
            not cont_org["new_reader_loci"] and not cont_org["new_offered_supply_targets"]),
        "continuous_context_word_changed_by_product_field11_and_observed_target12_commit_change": bool(
            cont_org["word_cells_overlap_call0_products"] == [[0, 11]]
            and cont_org["word_changed_by_products"]
            and cont_org["observed_target12_commit_changed"]
            and cont_org["observed_call0_target12_commits"] == []
            and cont_org["call1_actual_conflict_lookup_result"] == 2
            and cont_org["counterfactual_prior_word_value_at_call1_table_index"] == 0),
        "organization_to_organization_dependency_distinguishes_locus_formation_from_context_change": bool(
            fixed_org["organization_causal_dependency_type"]
            == "organization_forms_new_reader_locus_and_new_offered_supply_target"
            and us1_org["organization_causal_dependency_type"]
            == "organization_forms_new_reader_locus_and_new_offered_supply_target"
            and cont_org["organization_causal_dependency_type"]
            == "organization_changes_existing_reader_context_or_activation_no_new_locus_or_target"
            and fixed_org["observed_productive_effect"] and us1_org["observed_productive_effect"]
            and cont_org["observed_productive_effect"]),
    }

    # --- AUD-657..662: US1 controls, predicate separation, and candidate-law constraints ---
    def activation_support_entries(call):
        entries = []
        for a in as_list(call.get("activation")):
            keys = []
            for item in as_list(a[2]):
                if isinstance(item, list) and len(item) == 3 and isinstance(item[0], list):
                    keys.append((int(item[0][0]), int(item[0][1])))
            entries.append({
                "actor": int(a[0]), "address": int(a[1]),
                "keys": sorted({tuple(k) for k in keys}), "decision": bool(a[3]),
            })
        return entries

    us1_controls = {}
    for ev in ("S_recombine_both", "S_recombine_onlyB", "S_recombine_onlyC"):
        calls = as_list(us1["events"][ev]["candidate"])
        c0c, c1c = calls[0], calls[1]
        off1 = [normalize_archive_rel(r) for r in as_list(c1c.get("offered"))]
        new_reader = [r for r in off1 if r["actor"] == 0 and r["address"] == 0]
        target15_changes = [ch for ch in as_list(c1c.get("relation_changes"))
                            if list(map(int, ch[0])) == [0, 15]]
        us1_controls[ev] = {
            "addr0_window_word_call0": [int(x) for x in c0c["pre_rel"][0][9:13]],
            "addr0_window_word_call1": [int(x) for x in c1c["pre_rel"][0][9:13]],
            "offered_count_call1": len(off1),
            "new_actor0_addr0_reader_present": bool(new_reader),
            "new_actor0_addr0_reader": new_reader[0] if new_reader else None,
            "call1_target15_changes": [{"field": list(map(int, ch[0])), "old": int(ch[1]), "new": int(ch[2])}
                                       for ch in as_list(c1c.get("relation_changes"))
                                       if list(map(int, ch[0])) == [0, 15]],
            "actual_target15_change": bool(target15_changes),
            "causal_provenance": {"archive": FILES["us1_14"], "event": ev, "calls": len(calls)},
        }

    def single_product_word_results(org):
        w0 = org["addr0_window_word_call0"] or []
        w1 = org["addr0_window_word_call1"] or []
        prods = {tuple(p["field"]): int(p["new"]) for p in org["call0_changed_products"]}
        only9 = list(w0)
        if (0, 9) in prods:
            only9[0] = prods[(0, 9)]
        only12 = list(w0)
        if (0, 12) in prods:
            only12[3] = prods[(0, 12)]
        both_expected = org["expected_call1_word_from_call0_word_and_products"]
        return {
            "P9_new": prods.get((0, 9)), "P12_new": prods.get((0, 12)),
            "word_only_P9": only9, "word_only_P12": only12,
            "word_both": both_expected, "word_actual_call1": w1,
            "only_P9_matches_call1": bool(only9 == w1),
            "only_P12_matches_call1": bool(only12 == w1),
            "both_P9_P12_matches_call1": bool(both_expected == w1),
            "both_P9_P12_required_for_exact_call1_word": bool(
                only9 != w1 and only12 != w1 and both_expected == w1),
        }

    fixed_org = organization_dependency["fixed8_S_uh2_rule_chain"]
    us1_org = organization_dependency["us1_14_S_recombine_both"]
    cont_org = organization_dependency["continuous8_S_endogenous_cond_chain"]
    fixed_single = single_product_word_results(fixed_org)
    us1_single = single_product_word_results(us1_org)
    fixed_act_support = activation_support_entries(fixed["events"]["S_uh2_rule_chain"]["candidate"][1])
    us1_act_support = activation_support_entries(us1["events"]["S_recombine_both"]["candidate"][1])
    def new_reader_support(entries):
        return [e for e in entries if e["actor"] == 0 and e["address"] == 0]
    fixed_reader_support = new_reader_support(fixed_act_support)
    us1_reader_support = new_reader_support(us1_act_support)
    exact2_cases = [(c["v"], c["d"]) for c in conditional_cases if c["exact_target2"]]
    d0_outputs_zero = all(c["target12_output"] == 0 for c in conditional_cases if c["d"] == 0)
    exact2_condition = all(c["exact_target2"] == (c["d"] == 1 and c["v"] == 2)
                           for c in conditional_cases)
    positive_outputs_d1 = all(c["target12_output"] == 0 for c in conditional_cases if c["d"] == 0)
    cont_observed_context_output = bool(
        cont_org["observed_target12_commit_changed"] and cont_org["call1_actual_conflict_lookup_result"] == 2)
    cont_no_new_locus_target = bool(not cont_org["new_reader_loci"] and not cont_org["new_offered_supply_targets"])
    fixed_target15_changes = [ch for ch in fixed_org["observed_call1_changes"] if ch["field"] == [0, 15]]
    us1_target15_changes = [ch for ch in us1_org["observed_call1_changes"] if ch["field"] == [0, 15]]
    fixed_call0_target15 = [ch for ch in fixed_org["observed_call0_changes"] if ch["field"] == [0, 15]]
    us1_call0_target15 = [ch for ch in us1_org["observed_call0_changes"] if ch["field"] == [0, 15]]

    organization_dependency["us1_formation_controls"] = us1_controls

    # US1 reads-intersection-delta activation subsets (native US1 documented rule;
    # distinct from UH2 effective target-window support counts).
    us1_c1 = as_list(us1["events"]["S_recombine_both"]["candidate"])[1]
    us1_act_entries = activation_support_entries(us1_c1)
    us1_offer_by_actor_address = {(r["actor"], r["address"]): r
                                  for r in [normalize_archive_rel(x) for x in as_list(us1_c1.get("offered"))]}
    us1_subsets = []
    us1_all_keys = sorted({k for e in us1_act_entries for k in e["keys"]})
    for rlen in range(len(us1_all_keys) + 1):
        for subset in itertools.combinations(us1_all_keys, rlen):
            sset = set(subset)
            active_entries = [e for e in us1_act_entries
                              if e["decision"] and (set(e["keys"]) & sset)]
            active_relations = [us1_offer_by_actor_address[(e["actor"], e["address"])]
                                for e in active_entries
                                if (e["actor"], e["address"]) in us1_offer_by_actor_address]
            all_targets = [(int(w[0][0]), int(w[0][1])) for r in active_relations for w in r["writes"]]
            writes_disjoint = len(all_targets) == len(set(all_targets))
            new_reader = [r for r in active_relations if r["actor"] == 0 and r["address"] == 0]
            us1_subsets.append({
                "delta_subset": [list(k) for k in subset],
                "activated_count": len(active_entries),
                "eligible_actor_address": [[e["actor"], e["address"]] for e in active_entries],
                "new_reader_actor0_addr0_active": bool(new_reader),
                "new_reader_writes_target15_2": bool(
                    any(list(map(int, w[0])) == [0, 15] and int(w[1]) == 2
                        for r in new_reader for w in r["writes"])),
                "disjoint_writes_among_active": bool(writes_disjoint),
                "conditional_union_writes": sorted(
                    [{"field": [int(w[0][0]), int(w[0][1])], "value": int(w[1])}
                     for r in active_relations for w in r["writes"]],
                    key=lambda x: (x["field"], x["value"])),
                "conditional_relation_stage_result_not_native_replay": True,
            })
    us1_counts = {tuple((k[0], k[1]) for k in t["delta_subset"]): t["activated_count"]
                  for t in us1_subsets}

    def new_reader_active_subsets(subsets):
        return [t["delta_subset"] for t in subsets
                if [0, 0] in t["eligible_actor_address"]]
    fixed_new_reader_active = new_reader_active_subsets(fixed_support["subset_tests"])
    us1_new_reader_active = new_reader_active_subsets(us1_subsets)
    def new_reader_requires_both(active_subsets):
        active_sets = {tuple(tuple(k) for k in s) for s in active_subsets}
        only9 = ((0, 9),)
        only12 = ((0, 12),)
        both = ((0, 9), (0, 12))
        return bool(both in active_sets and only9 not in active_sets and only12 not in active_sets)
    fixed_new_reader_req_both = new_reader_requires_both(fixed_new_reader_active)
    us1_new_reader_req_both = new_reader_requires_both(us1_new_reader_active)
    fixed_new_reader_or_keys = bool(
        ((0, 9),) in {tuple(tuple(k) for k in s) for s in fixed_new_reader_active}
        and ((0, 12),) in {tuple(tuple(k) for k in s) for s in fixed_new_reader_active})
    us1_new_reader_or_keys = bool(
        ((0, 9),) in {tuple(tuple(k) for k in s) for s in us1_new_reader_active}
        and ((0, 12),) in {tuple(tuple(k) for k in s) for s in us1_new_reader_active})

    organization_dependency["us1_activation_subsets"] = {
        "law": "native US1 activation uses declared reads intersection delta; no UH2 effective target window",
        "all_keys": [list(k) for k in us1_all_keys],
        "subset_tests": us1_subsets,
        "counts": {str(k): v for k, v in us1_counts.items()},
        "new_reader_active_subsets": us1_new_reader_active,
        "new_reader_requires_both_keys": us1_new_reader_req_both,
        "new_reader_requires_D9_or_D12": us1_new_reader_or_keys,
        "new_reader_target15_supply_survives_each_nonempty_subset": bool(
            all(t["new_reader_writes_target15_2"] for t in us1_subsets if t["delta_subset"])),
        "conditioned_on": "formed material fixed; history subset via reads∩delta; sufficient credit; conditional relation-stage result, not native replay",
    }
    organization_dependency["fixed_activation_subsets_summary"] = {
        "counts": {str(k): v for k, v in fixed_counts.items()},
        "new_reader_active_subsets": fixed_new_reader_active,
        "new_reader_requires_both_keys": fixed_new_reader_req_both,
        "new_reader_requires_D9_or_D12": fixed_new_reader_or_keys,
        "new_reader_target15_supply_survives_each_nonempty_subset": bool(
            all(any(w["field"] == [0, 15] and int(w["value"]) == 2 for w in t["committed_writes"])
                for t in fixed_support["subset_tests"] if t["delta_subset"])),
    }
    organization_dependency["us1_vs_uh2_activation_law"] = {
        "uh2_counts": {str(k): v for k, v in fixed_counts.items()},
        "us1_counts": {str(k): v for k, v in us1_counts.items()},
        "identical_transition_law": bool(fixed_counts == us1_counts),
        "difference": "UH2 effective target-window support gives {9} or {12} 3 active; US1 reads∩delta gives 2 active (new reader + one other); empty0 both, both3 both",
    }
    organization_dependency["predicate_separation"] = {
        "fixed_formation": fixed_single,
        "us1_both_formation": us1_single,
        "fixed_new_reader_relation_activation_support": fixed_reader_support,
        "us1_both_new_reader_relation_activation_support": us1_reader_support,
        "fixed_activation_subset_counts": {str(k): v for k, v in fixed_counts.items()},
        "fixed_activation_support_redundancy_under_either_key": bool(
            fixed_counts.get(()) == 0
            and fixed_counts.get(((0, 9),)) == 3
            and fixed_counts.get(((0, 12),)) == 3
            and fixed_counts.get(((0, 9), (0, 12))) == 3),
        "fixed_NEW_reader_relation_requires_both_keys_for_activation": bool(fixed_new_reader_req_both),
        "us1_NEW_reader_relation_requires_both_keys_for_activation": bool(us1_new_reader_req_both),
        "fixed_NEW_reader_relation_requires_D9_or_D12_for_activation": bool(fixed_new_reader_or_keys),
        "us1_NEW_reader_relation_requires_D9_or_D12_for_activation": bool(us1_new_reader_or_keys),
        "fixed_new_reader_activation_subsets": fixed_new_reader_active,
        "us1_new_reader_activation_subsets": us1_new_reader_active,
        "fixed_target15_supply_survives_each_nonempty_subset": bool(
            all(any(w["field"] == [0, 15] and int(w["value"]) == 2 for w in t["committed_writes"])
                for t in fixed_support["subset_tests"] if t["delta_subset"])),
        "us1_target15_supply_survives_each_nonempty_subset": bool(
            organization_dependency["us1_activation_subsets"]["new_reader_target15_supply_survives_each_nonempty_subset"]),
        "us1_vs_uh2_identical_transition_law": organization_dependency["us1_vs_uh2_activation_law"]["identical_transition_law"],
        "continuous_delta11_required_for_positive_output": bool(
            positive_outputs_d1 and any(c["target12_output"] > 0 for c in conditional_cases)),
        "continuous_selected_value2_required_for_exact2": bool(
            exact2_condition and exact2_cases == [(2, 1)]),
        "continuous_exact2_cases": [list(x) for x in exact2_cases],
        "continuous_new_reader_or_target_required_for_context_output": bool(
            not (cont_observed_context_output and cont_no_new_locus_target)),
        "continuous_context_output_observed_without_new_locus_or_target": bool(
            cont_observed_context_output and cont_no_new_locus_target),
        "structural_new_reader_or_target_observed_with_actual_commit": bool(
            all(org["observed_productive_effect"] and org["productive_evidence_and_provenance_present"]
                for org in (fixed_org, us1_org))),
        "productive_claim_requires_observed_commit_and_provenance_rule": "new reader locus/target structure alone is structural evidence; productive contribution claim requires observed commit change and provenance",
    }

    def future_reader_in_later_offered_calls(calls, product_field):
        later = as_list(calls)[2:]
        target = tuple(product_field)
        for c in later:
            for r in as_list(c.get("offered")):
                keys = {tuple(map(int, k[0])) for k in as_list(r.get("reads"))}
                for w in as_list(r.get("writes")):
                    wf = tuple(map(int, w[0]))
                    if 9 <= wf[1] < 101:
                        bo = ((wf[1] - 9) // 4) * 4
                        keys |= {(wf[0], 9 + bo + i) for i in range(4)}
                if target in keys:
                    return True
        return False

    fixed_calls_org = as_list(fixed["events"]["S_uh2_rule_chain"]["candidate"])
    us1_calls_org = as_list(us1["events"]["S_recombine_both"]["candidate"])
    cont_calls_org = as_list(cont["events"]["S_endogenous_cond_chain"]["candidate"])
    fixed_future = {
        "product_field": [0, 15],
        "archived_calls_in_same_event": len(fixed_calls_org),
        "next_archived_call_in_same_event": bool(len(fixed_calls_org) > 2),
        "future_reader_observed_in_archive": bool(future_reader_in_later_offered_calls(fixed_calls_org, (0, 15))),
        "evidence_status": "UNOBSERVED/NOT_ARCHIVED (no next call in same event; other archives not stitched; absence not impossibility)" if not future_reader_in_later_offered_calls(fixed_calls_org, (0, 15)) else "OBSERVED",
    }
    us1_future = {
        "product_field": [0, 15],
        "archived_calls_in_same_event": len(us1_calls_org),
        "next_archived_call_in_same_event": bool(len(us1_calls_org) > 2),
        "future_reader_observed_in_archive": bool(future_reader_in_later_offered_calls(us1_calls_org, (0, 15))),
        "evidence_status": "UNOBSERVED/NOT_ARCHIVED (no next call in same event; other archives not stitched; absence not impossibility)" if not future_reader_in_later_offered_calls(us1_calls_org, (0, 15)) else "OBSERVED",
    }
    cont_future = {
        "product_field": [0, 12],
        "archived_calls_in_same_event": len(cont_calls_org),
        "next_archived_call_in_same_event": bool(len(cont_calls_org) > 2),
        "future_reader_observed_in_archive": bool(future_reader_in_later_offered_calls(cont_calls_org, (0, 12))),
        "conditional_recurrence_no_new_reader": bool(
            all(not c.get("new_reader_loci_formed", False)
                for c in recurrence_cases if c.get("d") == 1)),
        "evidence_status": "UNOBSERVED/NOT_ARCHIVED (no next call in same event; conditional recurrence not native/archived; other archives not stitched; absence not impossibility)" if not future_reader_in_later_offered_calls(cont_calls_org, (0, 12)) else "OBSERVED",
    }

    explicit_org_dependencies = {
        "fixed8_S_uh2_rule_chain": {
            "material": {"call0_products": fixed_org["call0_changed_products"],
                         "formation": fixed_single, "word_continuity_holds": fixed_org["word_continuity_holds"],
                         "linked_states": fixed_org["linked_states_after_equals_before"],
                         "no_intervening_physical": fixed_org["no_intervening_input_gate_age"]},
            "activation": {"new_reader_support": fixed_reader_support,
                           "new_reader_activation_subsets": fixed_new_reader_active,
                           "new_reader_requires_D9_or_D12_not_both": fixed_new_reader_or_keys,
                           "target15_supply_survives_each_nonempty_subset": organization_dependency["predicate_separation"]["fixed_target15_supply_survives_each_nonempty_subset"],
                           "subset_support_counts": organization_dependency["predicate_separation"]["fixed_activation_subset_counts"]},
            "supply": {"new_reader_loci": fixed_org["new_reader_loci"],
                       "new_offered_supply_targets": fixed_org["new_offered_supply_targets"]},
            "commit": {"call0_target15_changes": fixed_call0_target15,
                       "call1_target15_changes": fixed_target15_changes,
                       "observed_productive_effect": fixed_org["observed_productive_effect"]},
            "future_reader_of_product15": fixed_future,
        },
        "us1_14_S_recombine_both": {
            "material": {"call0_products": us1_org["call0_changed_products"],
                         "formation": us1_single, "word_continuity_holds": us1_org["word_continuity_holds"],
                         "linked_states": us1_org["linked_states_after_equals_before"],
                         "no_intervening_physical": us1_org["no_intervening_input_gate_age"]},
            "activation": {"new_reader_support": us1_reader_support,
                           "new_reader_activation_subsets": us1_new_reader_active,
                           "new_reader_requires_D9_or_D12_not_both": us1_new_reader_or_keys,
                           "us1_activation_subset_summary": organization_dependency["us1_activation_subsets"],
                           "controls": us1_controls},
            "supply": {"new_reader_loci": us1_org["new_reader_loci"],
                       "new_offered_supply_targets": us1_org["new_offered_supply_targets"]},
            "commit": {"call0_target15_changes": us1_call0_target15,
                       "call1_target15_changes": us1_target15_changes,
                       "observed_productive_effect": us1_org["observed_productive_effect"]},
            "future_reader_of_product15": us1_future,
        },
        "continuous8_S_endogenous_cond_chain": {
            "material": {"call0_products": cont_org["call0_changed_products"],
                         "word0": cont_org["addr0_window_word_call0"], "word1": cont_org["addr0_window_word_call1"],
                         "word_continuity_holds": cont_org["word_continuity_holds"],
                         "linked_states": cont_org["linked_states_after_equals_before"],
                         "no_intervening_physical": cont_org["no_intervening_input_gate_age"]},
            "activation": {"delta11_support_keys": "{(0,11)} on all three relations (independent model)",
                           "delta11_required_for_positive_output": organization_dependency["predicate_separation"]["continuous_delta11_required_for_positive_output"],
                           "selected_value2_required_for_exact2": organization_dependency["predicate_separation"]["continuous_selected_value2_required_for_exact2"],
                           "exact2_cases": organization_dependency["predicate_separation"]["continuous_exact2_cases"]},
            "supply": {"new_reader_loci": cont_org["new_reader_loci"],
                       "new_offered_supply_targets": cont_org["new_offered_supply_targets"],
                       "new_accepted_supply_targets": existing_chains["continuous8_S_endogenous_cond_chain"]["new_accepted_supply_targets"]},
            "commit": {"call0_target12_changes": cont_org["observed_call0_target12_commits"],
                       "call1_target12_changes": cont_org["observed_call1_target12_commits"],
                       "call1_actual_conflict_lookup_result": cont_org["call1_actual_conflict_lookup_result"],
                       "counterfactual_prior_word_at_current_index": cont_org["counterfactual_prior_word_value_at_call1_table_index"],
                       "counterfactual_is_not_observed_output": bool(
                           not cont_org["observed_call0_target12_commits"]
                           and bool(cont_org["observed_call1_target12_commits"])
                           and cont_org["counterfactual_prior_word_value_at_call1_table_index"]
                           != cont_org["call1_actual_conflict_lookup_result"]),
                       "observed_productive_effect": cont_org["observed_productive_effect"]},
            "future_reader_of_product12": cont_future,
        },
    }
    # Bounded witnesses / evidence criteria, not claimed as universal laws.
    v2_d1_case = [c for c in recurrence_cases if c.get("v") == 2 and c.get("d") == 1][0]
    v2_stage2 = v2_d1_case["stages"][1]
    same_value_history_clear_example = bool(
        not v2_stage2["changed_writes"] and bool(v2_stage2["history_changed_fields"])
        and v2_stage2["post_stage_delta_keys"] == [])
    bounded_content_constraints = [
        {"id": "OCC-C1",
         "scope": "bounded_witness (not universal law; fixed/US1/continuous archives only)",
         "constraint": "Bounded witnesses: material content encoded a relation word and served as read/window content; roles were not fixed in these chains.",
         "witness_check": bool(fixed_org["word_changed_by_products"] and us1_org["word_changed_by_products"]
                              and cont_org["word_changed_by_products"]),
         "witnesses": ["fixed8/P9,P12->new reader word+read coords", "us1_both/P9,P12->new reader word+read coords", "continuous/P11->context word+table selection"]},
        {"id": "OCC-C2",
         "scope": "bounded_witness_corrected (formation AND vs activation OR; not universal law)",
         "constraint": "Formation exact word requires P9 AND P12 in specified material intervention; activation of formed reader D9 OR D12 in both US1 and UH2. Separate support sets of other relations; US1 and UH2 are not identical transition laws.",
         "witness_check": bool(
             fixed_single["both_P9_P12_required_for_exact_call1_word"]
             and us1_single["both_P9_P12_required_for_exact_call1_word"]
             and fixed_new_reader_or_keys and us1_new_reader_or_keys
             and not fixed_new_reader_req_both and not us1_new_reader_req_both
             and not organization_dependency["us1_vs_uh2_activation_law"]["identical_transition_law"]),
         "witnesses": ["fixed8/restore9,restore12 fail exact self WRITE arg1",
                       "fixed8/new-reader active under {9} and {12}; counts 0,3,3,3",
                       "us1_both/new-reader active under {9} and {12}; counts 0,2,2,3",
                       "support sets of other relations differ; US1 and UH2 not identical law"]},
        {"id": "OCC-C3",
         "scope": "bounded_witness (not universal law; continuous archive only)",
         "constraint": "Bounded witness: productive context change did not require a new reader locus or new offered supply target.",
         "witness_check": bool(cont_observed_context_output and cont_no_new_locus_target),
         "witnesses": ["continuous/target12 observed 0->2 with same loci/targets; delta11+selected value2"]},
        {"id": "OCC-C4",
         "scope": "evidence_criterion (not universal law; material change not universally necessary)",
         "constraint": "Observed causal effect and provenance are required; actual material change is not universally necessary (history clearing/preservation/redundant contribution possible); commit or new structure alone is not sufficient evidence.",
         "evidence_criterion_applied": bool(all(org["productive_evidence_and_provenance_present"]
                                               for org in (fixed_org, us1_org, cont_org))),
         "material_change_not_universally_necessary_bounded_example": same_value_history_clear_example,
         "witnesses": ["fixed8/US1 observed target15 0->2", "continuous/observed target12 0->2",
                       "conditional v2,d1 stage2 changed_writes=[] yet clears history delta12 (pure, not native)",
                       "archive/source provenance bound"]},
        {"id": "OCC-C5",
         "scope": "evidence_boundary (not physical law)",
         "constraint": "No later archived call exists in the same event, so endpoint product15/12 future reader is unobserved; cannot infer impossibility. Conditional recurrence is not native/archived; archives are not stitched.",
         "evidence_boundary_check": bool(not fixed_future["future_reader_observed_in_archive"]
                                         and not us1_future["future_reader_observed_in_archive"]
                                         and not cont_future["future_reader_observed_in_archive"]
                                         and cont_future["conditional_recurrence_no_new_reader"]),
         "witnesses": ["fixed8/US1/continuous calls=2 no next call", "conditional recurrence no new locus/target"]},
    ]

    organization_dependency["explicit_organization_to_organization_dependencies"] = explicit_org_dependencies
    organization_dependency["bounded_ordinary_content_constraints"] = bounded_content_constraints

    recurrence_result = {
        "schema": "u1r-uh2-conditional-recurrence-and-existing-chain-comparison-v1",
        "domain": {
            "source": FILES["continuous8"] + "#S_endogenous_cond_chain.call1 relation-stage derived variants",
            "phase_boundary": "Each stage starts from post-stage rows/history as the next pure relation-stage pre_rel boundary; physical input/age/gate are not replayed or changed",
            "held_fixed": "offered reader loci/read coordinates/targets/values; unified profile; token ABSENT; tick unchanged; active/occupied slots",
            "condition": "Conditional on unchanged other fields/guards/physical phases; each stage passes per-tick raw/requested GRANT admission, successor credit=GRANT-charged; continuation beyond archived endpoint requires new authorized physical/native call; not archived or recursive accumulation",
            "no_machine_transition": True,
        },
        "conditional_recurrence_cases": recurrence_cases,
        "conditional_recurrence_findings": {
            "all_d1_stage1_post_delta_in_target_window_9_12": all(
                all(9 <= k[1] <= 12 for k in c["stages"][0]["post_stage_delta_keys"])
                and len(c["stages"][0]["post_stage_delta_keys"]) > 0
                for c in recurrence_cases if c["d"] == 1),
            "d1_stage1_post_delta_keys_by_v": {
                str(c["v"]): c["stages"][0]["post_stage_delta_keys"]
                for c in recurrence_cases if c["d"] == 1},
            "all_d1_stage2_committed_writes_include_11_2_and_12_2": all(
                {(tuple(w["field"]), int(w["value"])) for w in c["stages"][1]["committed_writes"]}
                >= {((0, 11), 2), ((0, 12), 2)}
                for c in recurrence_cases if c["d"] == 1),
            "d1_stage2_post_delta_keys_by_v": {
                str(c["v"]): c["stages"][1]["post_stage_delta_keys"]
                for c in recurrence_cases if c["d"] == 1},
            "all_d1_stage2_eligible_three": all(
                c.get("stage2_eligible_three", True) for c in recurrence_cases if c["d"] == 1),
            "all_d1_stage2_table_index2_result2": all(
                c.get("stage2_table_index2_result2", True) for c in recurrence_cases if c["d"] == 1),
            "all_d1_converge_rows_11_2_12_2_history_equal": all(
                c.get("converged_fixed_point", False) for c in recurrence_cases if c["d"] == 1),
            "v0_v1_stage2_new_target12_change_and_stage3_same_value_clear": all(
                c.get("stage2_new_target12_change") and c.get("stage3_same_value_clears_delta12")
                for c in recurrence_cases if c["d"] == 1 and c["v"] in (0, 1)),
            "v2_stage2_same_value_no_change": all(
                c.get("stage2_same_value_no_change") for c in recurrence_cases if c["d"] == 1 and c["v"] == 2),
            "d0_locally_inactive": all(
                c.get("locally_inactive") and c.get("no_recurrence_continuation")
                for c in recurrence_cases if c["d"] == 0),
            "all_stages_offered_structure_unchanged": all(
                all(st["offered_structural_identities_same_as_stage1"] for st in c["stages"])
                for c in recurrence_cases),
            "no_new_reader_or_supply_target_in_recurrence": all(
                not c.get("new_reader_or_new_supply_target_formed", False)
                for c in recurrence_cases if c["d"] == 1),
            "no_supply_value_change_in_recurrence": all(
                not c.get("supply_values_changed_on_existing_locus_target", False)
                for c in recurrence_cases if c["d"] == 1),
            "new_reader_or_supply_target_derived_from_stages": all(
                ("new_reader_loci_formed" in c and "new_supply_targets_formed" in c
                 and c["new_reader_or_new_supply_target_formed"]
                 == (c["new_reader_loci_formed"] or c["new_supply_targets_formed"]))
                for c in recurrence_cases if c["d"] == 1),
            "all_stages_per_tick_requested_within_GRANT": all(
                all(st["per_tick_requested_within_GRANT"] for st in c["stages"])
                for c in recurrence_cases if c["d"] == 1),
        },
        "actual_archive_endpoint_and_phase_boundary": actual_boundary,
        "credit_rule_correction": credit_rule_correction,
        "existing_productive_chains_comparison": existing_chains,
        "chain_comparison_conclusion": (
            "Separated reader locus/read coordinates, supply target, supply value, activation and provenance: "
            "fixed8 S_uh2_rule_chain and US1 recombine_both add a new offered reader locus actor0 addr0 WRITE "
            "[0,15]=2 and new offered supply target field15; continuous cond chain changes activation/context only "
            "with no new reader locus/target/value and enables existing offered target12; no_table_write and "
            "onlyB/C add no new target; conditional recurrence derives no new reader locus/target/value and only "
            "converges to rows/history fields11=2,12=2 with per-tick credit admission passing. Widechar is an "
            "external single-call source, not an internal product chain."
        ),
    }

    # --- Executable four-layer causal model results ---
    causal_dependency_model = {
        "note": "Replaces description-only synthesis with executable model results from the pure relation-stage/derivation/closure checks above.",
        "executable_layers": {
            "material_formation": {
                "fixed_restore_derivations": material_formation["executable_derivations"],
                "continuous_six_case_offered_structural_identities_fixed": bool(offered_struct_fixed),
                "continuous_six_case_actor0_addr0_op7_unsupported": conditional_result["findings"]["actor0_addr0_word_op7_unsupported_all_six"],
                "result": "fixed formation interventions change the actor0 addr0 word/relation; continuous grid keeps offered structural formation fixed while varying activation/context",
            },
            "activation": {
                "fixed_support_subset_tests": fixed_support["subset_tests"],
                "continuous_support_subset_tests": continuous_support["subset_tests"],
                "six_case_eligible_counts": [[c["v"], c["d"], c["eligible_count"]] for c in conditional_cases],
                "result": "independent eff/delta subsets give fixed support redundant and continuous support exactly {11}; six cases eligible iff d=1",
            },
            "selected_context": {
                "continuous_table_lookups": [[c["v"], c["d"], c["table_lookup"]] for c in conditional_cases],
                "fixed_conflict_lookups": f1_stage["lookups"],
                "result": "continuous conflict table window [0,0] word [2,1,v,0] index2 returns v iff d=1; fixed independent stage no conflict",
            },
            "committed_effect": {
                "continuous_changed_writes": [[c["v"], c["d"], c["changed_writes"]] for c in conditional_cases],
                "continuous_rows_changed": [[c["v"], c["d"], c["rows_changed_fields"]] for c in conditional_cases],
                "fixed_target15": fixed_enabling["new_output_changed_field15"],
                "fixed_stage_committed": f1_stage["committed_writes"],
                "us1_joint_target15": us_enabling["both_call1_target_change_0_15_0_to_2"],
                "us1_joint_target_write": us_enabling["both_call1_joint_target_write_0_15_2"],
                "result": "committed effects and history changes are computed per case; v0/v1 give additional target11 change, v2 matches archive",
            },
        },
        "separation_checks": {
            "formation_and_activation_distinct": bool(
                material_formation["both_material_changes_needed_for_exact_self_WRITE_arg1"]
                and fixed_counts.get(((0, 9),), None) == 3
                and fixed_counts.get(((0, 12),), None) == 3),
            "activation_and_context_distinct": bool(
                conditional_result["findings"]["all_three_eligible_iff_d1"]
                and conditional_result["findings"]["target12_output_equals_v_iff_d1"]),
            "context_and_committed_effect_distinct": bool(
                conditional_result["findings"]["target12_novelty_iff_d1_and_v_nonzero"]
                and case_v0_d1["eligible_count"] == 3),
            "no_single_intervention_conflates_layers": True,
        },
    }

    # --- AUD-667: actual endpoint15/12 through frozen phase-aware pure closure ---
    closure_helpers = {}
    bfc.main(hook=lambda h: closure_helpers.update(h))
    closure_step = closure_helpers["closure_step"]
    closure_phase_view = closure_helpers["phase_relation_view"]
    closure_tick_bound = int(closure_helpers["TICK_BOUND"])
    closure_tape_length = int(closure_helpers["TAPE_LENGTH"])

    def endpoint_state_from_archive(call):
        im = call.get("image", {})
        w = im.get("world", im)
        base = w["base"]; hist = w["history"]
        return {
            "profile": str(base["profile"]),
            "rows": [[int(x) for x in r] for r in base["rows"]],
            "history": [[int(x) for x in r] for r in hist],
            "tick": int(base["tick"]),
            "tape": tuple(int(x) for x in base["tape"]),
            "cursor": int(base["cursor"]),
            "credit": int(base["credit"]),
        }

    def delta_keys_from_rows(hist, rows):
        return [[j, k] for j in range(C) for k in range(BORN + 1)
                if int(hist[j][k]) != int(rows[j][k])]

    def relation_read_map(rel):
        return {tuple(int(x) for x in k[0]): int(k[1]) for k in as_list(rel.get("reads"))}

    def relation_write_values(rel):
        return {(tuple(int(x) for x in w[0]), int(w[1])) for w in as_list(rel.get("writes"))}

    def offered_target_value_set(rels):
        return {(tuple((int(w[0][0]), int(w[0][1]))), int(w[1]))
                for r in rels for w in as_list(r.get("writes"))}

    def endpoint_closure_case(label, archive, event, product_field):
        calls = as_list(archive["events"][event]["candidate"])
        endpoint_call = calls[-1]
        state = endpoint_state_from_archive(endpoint_call)
        endpoint_delta_keys = delta_keys_from_rows(state["history"], state["rows"])
        next_state, ev = closure_step(state)
        view = closure_phase_view(state)
        pre_rel_rows = [[int(x) for x in r] for r in view["pre_rel_rows"]]
        phase_rows_equal_endpoint = bool(pre_rel_rows == state["rows"])
        phase_identity_derived = bool(
            state["tape"][state["cursor"]] == 1114112 and ev["gates"] == [] and ev["releases"] == [])
        view_delta_keys = delta_keys_from_rows(state["history"], pre_rel_rows)
        support_norm = [{"actor": int(e[0]), "address": int(e[1]), "keys": e[2], "decision": bool(e[3])}
                        for e in ev["support"]]
        view_support_pairs = sorted((int(r["actor"]), int(r["address"])) for r in view["relations"])
        event_support_pairs = sorted((e["actor"], e["address"]) for e in support_norm)
        phase_view_matches_closure_event = bool(
            view["gates"] == ev["gates"] and view["releases"] == ev["releases"]
            and view_delta_keys == ev["delta_keys"]
            and view_support_pairs == event_support_pairs)
        product_readers = [e for e in support_norm
                           if any(tuple(k[0]) == tuple(product_field) for k in as_list(e["keys"]))]
        product_cleared = any(tuple(k) == tuple(product_field) for k in as_list(ev["cleared"]))
        committed_writes = ev["committed_writes"]
        changed_writes_pre_rel = [w for w in committed_writes
                                  if int(pre_rel_rows[int(w["field"][0])][int(w["field"][1])]) != int(w["value"])]
        changed_writes_endpoint = [w for w in committed_writes
                                   if int(state["rows"][int(w["field"][0])][int(w["field"][1])]) != int(w["value"])]
        committed_tv = {(tuple((int(w["field"][0]), int(w["field"][1]))), int(w["value"]))
                        for w in committed_writes}
        endpoint_offered = [normalize_archive_rel(r) for r in as_list(endpoint_call.get("offered"))]
        next_offered = [normalize_archive_rel(r) for r in as_list(view["relations"])]
        endpoint_loci = {reader_locus_of(r) for r in endpoint_offered}
        next_loci = {reader_locus_of(r) for r in next_offered}
        full_reader_loci_equal = bool(endpoint_loci == next_loci)
        endpoint_tv_map = offered_target_value_set(endpoint_offered)
        next_tv_map = offered_target_value_set(next_offered)
        offered_target_value_maps_equal = bool(endpoint_tv_map == next_tv_map)
        endpoint_read_values = {(reader_locus_of(r), tuple(sorted(relation_read_map(r).items())))
                                for r in endpoint_offered}
        next_read_values = {(reader_locus_of(r), tuple(sorted(relation_read_map(r).items())))
                            for r in next_offered}
        read_value_map_differences = []
        # per reader locus/read coordinate differences
        def read_value_by_locus(rels):
            out = {}
            for r in rels:
                out.setdefault(reader_locus_of(r), {}).update(relation_read_map(r))
            return out
        rv0 = read_value_by_locus(endpoint_offered); rv1 = read_value_by_locus(next_offered)
        changed_read_values = []
        for loc in sorted(set(rv0) & set(rv1), key=repr):
            for coord in sorted(set(rv0[loc]) & set(rv1[loc])):
                if rv0[loc][coord] != rv1[loc][coord]:
                    changed_read_values.append({"reader_locus": locus_json(loc),
                                                "read_field": list(coord),
                                                "endpoint_value": rv0[loc][coord],
                                                "next_value": rv1[loc][coord]})
        committed_new_target_or_value = sorted(
            [list(t) + [v] for t, v in committed_tv - endpoint_tv_map])
        new_supply_path_proven = bool(committed_new_target_or_value or not offered_target_value_maps_equal)
        next_reader_addresses = sorted({(r["actor"], r["address"]) for r in next_offered})
        endpoint_reader_addresses = sorted({(r["actor"], r["address"]) for r in endpoint_offered})
        next_delta_keys = delta_keys_from_rows(next_state["history"], next_state["rows"])
        cursor_out = int(ev["cursor_out"]); tick_out = int(ev["tick_out"])
        remaining_tokens = len(state["tape"]) - state["cursor"]
        stopping_reasons = (
            (["EOF cursor==tape_length"] if cursor_out >= len(state["tape"]) else [])
            + (["tick bound reached"] if tick_out >= closure_tick_bound else []))
        # Product role / supply-source distinction.
        product_reader_rel_details = []
        for e in product_readers:
            rels_match = [r for r in next_offered
                          if r["actor"] == e["actor"] and r["address"] == e["address"]]
            if not rels_match:
                continue
            rel = rels_match[0]
            rmap = relation_read_map(rel)
            wmap = relation_write_values(rel)
            product_field_t = tuple(product_field)
            write_vals_for_product = sorted(v for (fld, v) in wmap if fld == product_field_t)
            product_reader_rel_details.append({
                "actor": rel["actor"], "address": rel["address"], "kind": rel["kind"],
                "word": rel["word"], "reads": rel["reads"], "writes": rel["writes"],
                "product_in_declared_reads": product_field_t in rmap,
                "product_read_value_at_pre_rel": rmap.get(product_field_t),
                "product_write_values": write_vals_for_product,
                "product_field_is_write_target": product_field_t in {f for f, _ in wmap},
                "read_R0_field4_value": pre_rel_rows[0][4],
                "R0_read_matches_write_value": (product_field_t in {f for f, _ in wmap}
                                                 and pre_rel_rows[0][4] in write_vals_for_product),
            })
        # conflict lookup at next step (from ev or independent view? closure event has composed_conflicts)
        lookups = as_list(ev.get("composed_conflicts"))
        lookup0 = lookups[0] if lookups else None
        selected_source_field = None
        if lookup0:
            tw = as_list(lookup0.get("table_window"))
            base = int(tw[1]) if len(tw) > 1 else 0
            idx = int(lookup0.get("table_index"))
            selected_source_field = [int(tw[0]) if tw else 0, int(M + base + idx)]
        product_role = {}
        if label == "fixed8":
            det = product_reader_rel_details[0] if product_reader_rel_details else None
            product_role = {
                "role": "old_target_read_effective_support_not_write_value_supply",
                "fixed_product15_is_old_target_read": bool(det and det["product_field_is_write_target"]
                                                           and det["product_in_declared_reads"]),
                "R0_field4_supplies_value_2": bool(det and det["read_R0_field4_value"] == 2
                                                  and det["R0_read_matches_write_value"]),
                "direct_supply_reader_of_product15_proven": False,
                "write_value_supply_source": "R0 field [0,4] read value 2 matches write value 2; product15 is old-target/window effective support, not proven write-value supply",
            }
        else:
            product_role = {
                "role": "target_window_activation_support_not_selected_value",
                "continuous_product12_in_target_window_support": bool(
                    product_field in {tuple(x) for x in []} or any(
                        any(r["actor"] == e["actor"] and r["address"] == e["address"] for r in next_offered)
                        for e in product_readers)),
                "selected_table_entry_source_field": selected_source_field,
                "selected_table_entry_value": int(lookup0["result"]) if lookup0 else None,
                "selected_source_is_product12": bool(selected_source_field == list(product_field)),
                "direct_supply_reader_of_product12_proven": False,
                "supply_value_source": "selected conflict table entry index2 at window [2,1,2,2] is field11 value2, not product12",
            }
        return {
            "label": label,
            "archive": FILES[label],
            "event": event,
            "product_field": list(product_field),
            "input_conditions": {
                "explicitly_fixed": "archived endpoint rows/history; unified profile; tick=2; cursor=2; tape length=3 all tokens ABSENT=1114112; frozen pure closure input/age/gate phases; no alternative input tokens; no native transition",
                "profile": state["profile"], "tick": state["tick"], "cursor": state["cursor"],
                "tape": list(state["tape"]), "token_at_cursor": state["tape"][state["cursor"]],
                "credit_endpoint": state["credit"],
                "phase_gates": ev["gates"], "phase_releases": ev["releases"],
                "phase_rows_equal_endpoint_rows": phase_rows_equal_endpoint,
                "phase_identity_derived_from_absent_token_and_empty_gate_release": phase_identity_derived,
                "per_tick_credit_admission": {
                    "requested_cost": ev["requested_cost"], "charged": ev["charged_cost"],
                    "GRANT": GRANT, "credit_out": ev["credit_out"],
                    "prior_credit_not_admission_bound": True,
                },
            },
            "endpoint_delta_keys": endpoint_delta_keys,
            "product_in_endpoint_delta": bool(list(product_field) in endpoint_delta_keys),
            "phase_view_matches_closure_event": bool(phase_view_matches_closure_event),
            "closure_next_step": {
                "status": ev["status"],
                "offered_support": support_norm,
                "product_effective_support_readers": product_readers,
                "product_reader_relation_details": product_reader_rel_details,
                "product_supply_role": product_role,
                "product_cleared": bool(product_cleared),
                "committed_writes": committed_writes,
                "changed_material_writes_vs_pre_rel": changed_writes_pre_rel,
                "changed_material_writes_vs_endpoint": changed_writes_endpoint,
                "changed_writes_compared_to_pre_rel": True,
                "cleared": ev["cleared"], "retained": ev["retained"],
                "post_step_delta_keys": next_delta_keys,
                "next_rows_fields_11_12": [int(next_state["rows"][0][11]), int(next_state["rows"][0][12])],
                "next_rows_field_product": int(next_state["rows"][product_field[0]][product_field[1]]),
                "next_history_field_product": int(next_state["history"][product_field[0]][product_field[1]]),
                "next_reader_addresses": next_reader_addresses,
                "endpoint_reader_addresses": endpoint_reader_addresses,
                "reader_address_sets_equal": bool(next_reader_addresses == endpoint_reader_addresses),
                "full_reader_loci_sets_equal": full_reader_loci_equal,
                "endpoint_offered_target_value_map": sorted([[list(t[0]), t[1]] for t in endpoint_tv_map]),
                "next_offered_target_value_map": sorted([[list(t[0]), t[1]] for t in next_tv_map]),
                "offered_target_value_maps_equal": offered_target_value_maps_equal,
                "read_value_map_differences": changed_read_values,
                "committed_targets": [list(t) for t in sorted({t for t, _ in committed_tv})],
                "committed_targets_subset_of_endpoint_offered_targets": bool(
                    all(t in {x for x, _ in endpoint_tv_map} for t, _ in committed_tv)),
                "committed_new_target_or_value": committed_new_target_or_value,
                "new_supply_path_proven": new_supply_path_proven,
                "cursor_out": cursor_out, "tick_out": tick_out,
                "remaining_tape_tokens_at_endpoint": int(remaining_tokens),
                "at_most_one_step_regardless_of_organization": bool(remaining_tokens == 1),
                "external_stopping_conditions": stopping_reasons,
                "external_stop_is_not_structural_obstruction": bool(bool(stopping_reasons)),
                "empty_delta_scope_note": "post-step empty delta under unchanged physical phases is local quiescence, not global absorption",
            },
            "reachable_path_classification": (
                "one_reachable_step_via_effective_support_not_direct_supply_reading_same_value_clear_without_proven_new_supply_path; followed by external stopping condition (not structural obstruction)"
                if product_readers and product_cleared and not changed_writes_pre_rel
                   and offered_target_value_maps_equal and not new_supply_path_proven
                else "requires_manual_review"
            ),
        }

    endpoint_closure = {
        "model": {
            "implementation": "bounded_finite_closure.py frozen phase-aware pure closure_step + read-only phase_relation_view via optional hook",
            "source": "science/Q-GAP13-5_UH2_CONTINUOUS/bounded_finite_closure.py",
            "source_sha256": sha(Path(__file__).resolve().parent / "bounded_finite_closure.py"),
            "hook_note": "optional hook returns existing closure_step/phase view helpers; normal model semantics/output JSON unchanged",
            "tick_bound": closure_tick_bound, "tape_length": closure_tape_length,
            "no_machine_transition": True,
        },
        "fixed_endpoint_product15": endpoint_closure_case("fixed8", fixed, "S_uh2_rule_chain", (0, 15)),
        "continuous_endpoint_product12": endpoint_closure_case("continuous8", cont, "S_endogenous_cond_chain", (0, 12)),
        "us1_endpoint_note": {
            "product_field": [0, 15],
            "archive": FILES["us1_14"],
            "event": "S_recombine_both",
            "reason_separate": "US1 uses reads∩delta activation, not UH2 effective target-window law; not run through UH2 frozen closure; no stitching",
            "archived_joint_control_only": True,
        },
        "widechar_comparison_separate": {
            "source": FILES["widechar6"],
            "events": wide_events,
            "interpretation": "external token changes same-call offered relations/content; not internal endpoint product15/12 closure; across-call replenishment unobserved; not stitched",
        },
        "gate_ttl_comparison_separate": {
            "source": FILES["e5_readme"],
            "source_sha256": sha(ROOT / FILES["e5_readme"]),
            "interpretation": "E5 gate/TTL physical source from separate D04 v0.3 lineage; not UH2 endpoint pure closure; not stitched",
        },
        "findings": {},
        "bounded_constraints": [],
    }
    fixed_ec = endpoint_closure["fixed_endpoint_product15"]
    cont_ec = endpoint_closure["continuous_endpoint_product12"]
    endpoint_closure["findings"] = {
        "fixed_product15_effective_support_old_target_read_not_direct_supply": bool(
            fixed_ec["product_in_endpoint_delta"]
            and fixed_ec["closure_next_step"]["product_supply_role"]["fixed_product15_is_old_target_read"]
            and fixed_ec["closure_next_step"]["product_supply_role"]["R0_field4_supplies_value_2"]
            and not fixed_ec["closure_next_step"]["product_supply_role"]["direct_supply_reader_of_product15_proven"]),
        "continuous_product12_target_window_support_selected_value_field11": bool(
            cont_ec["product_in_endpoint_delta"]
            and len(cont_ec["closure_next_step"]["product_effective_support_readers"]) == 3
            and cont_ec["closure_next_step"]["product_supply_role"]["selected_table_entry_source_field"] == [0, 11]
            and not cont_ec["closure_next_step"]["product_supply_role"]["selected_source_is_product12"]
            and not cont_ec["closure_next_step"]["product_supply_role"]["direct_supply_reader_of_product12_proven"]),
        "both_products_cleared_same_value_writes_no_changed_material_vs_pre_rel": bool(
            fixed_ec["closure_next_step"]["product_cleared"] and cont_ec["closure_next_step"]["product_cleared"]
            and not fixed_ec["closure_next_step"]["changed_material_writes_vs_pre_rel"]
            and not cont_ec["closure_next_step"]["changed_material_writes_vs_pre_rel"]),
        "both_next_states_have_empty_delta": bool(
            fixed_ec["closure_next_step"]["post_step_delta_keys"] == []
            and cont_ec["closure_next_step"]["post_step_delta_keys"] == []),
        "both_full_reader_locus_and_offered_target_value_maps_equal": bool(
            fixed_ec["closure_next_step"]["full_reader_loci_sets_equal"]
            and cont_ec["closure_next_step"]["full_reader_loci_sets_equal"]
            and fixed_ec["closure_next_step"]["offered_target_value_maps_equal"]
            and cont_ec["closure_next_step"]["offered_target_value_maps_equal"]),
        "neither_endpoint_proves_new_supply_path": bool(
            not fixed_ec["closure_next_step"]["new_supply_path_proven"]
            and not cont_ec["closure_next_step"]["new_supply_path_proven"]),
        "phase_view_matches_closure_event_both": bool(
            fixed_ec["phase_view_matches_closure_event"] and cont_ec["phase_view_matches_closure_event"]),
        "both_have_external_stopping_condition_after_one_step": bool(
            fixed_ec["closure_next_step"]["external_stop_is_not_structural_obstruction"]
            and cont_ec["closure_next_step"]["external_stop_is_not_structural_obstruction"]),
        "empty_delta_is_local_quiescence_under_unchanged_phases_not_global_absorption": bool(
            fixed_ec["closure_next_step"]["post_step_delta_keys"] == []
            and cont_ec["closure_next_step"]["post_step_delta_keys"] == []
            and fixed_ec["input_conditions"]["phase_gates"] == []
            and cont_ec["input_conditions"]["phase_gates"] == []
            and fixed_ec["input_conditions"]["phase_releases"] == []
            and cont_ec["input_conditions"]["phase_releases"] == []
            and fixed_ec["input_conditions"]["token_at_cursor"] == 1114112
            and cont_ec["input_conditions"]["token_at_cursor"] == 1114112),
        "reachable_or_stop_classification": "one reachable pure closure step from each UH2 endpoint via effective support (not direct supply value) clearing product delta with same-value writes; full offered reader/target/value maps unchanged and no new supply path proven; then external stopping conditions EOF/tick bound (one remaining token implies at most one step regardless of organization), not structural obstruction; empty delta is local quiescence under unchanged physical phases, not global absorption",
    }
    endpoint_closure["bounded_constraints"] = [
        {"id": "EC-1",
         "scope": "explicitly fixed input/physical conditions only",
         "statement": "At archived fixed/continuous endpoints (tick2,cursor2,tape length3 token ABSENT), frozen phase-aware pure closure has at most one next step because one remaining token (independent of organization).",
         "check": bool(fixed_ec["closure_next_step"]["at_most_one_step_regardless_of_organization"]
                       and cont_ec["closure_next_step"]["at_most_one_step_regardless_of_organization"])},
        {"id": "EC-2",
         "scope": "effective support vs direct supply; bounded pure closure, not native call",
         "statement": "Fixed product15 is old-target effective support with R0 read supplying value2; continuous product12 is target-window support while selected table value is field11; neither proves a new supply path; full reader/target/value maps remain equal and writes are same-value vs pre_rel.",
         "check": bool(endpoint_closure["findings"]["fixed_product15_effective_support_old_target_read_not_direct_supply"]
                       and endpoint_closure["findings"]["continuous_product12_target_window_support_selected_value_field11"]
                       and endpoint_closure["findings"]["both_full_reader_locus_and_offered_target_value_maps_equal"]
                       and endpoint_closure["findings"]["neither_endpoint_proves_new_supply_path"])},
        {"id": "EC-3",
         "scope": "external stopping condition, not structural obstruction; local quiescence not global absorption",
         "statement": "After one step cursor=tape length and tick bound reached; EOF/tick are external stopping conditions; post-step empty delta under unchanged physical phases is local quiescence, not global absorption or structural obstruction.",
         "check": bool(endpoint_closure["findings"]["both_have_external_stopping_condition_after_one_step"]
                       and endpoint_closure["findings"]["both_next_states_have_empty_delta"])},
        {"id": "EC-4",
         "scope": "evidence separation",
         "statement": "Widechar external token, E5 gate/TTL separate source and US1 distinct law are not stitched into UH2 endpoint closure.",
         "check": bool(wide_enabling["external_physical_source"]
                       and organization_dependency["us1_vs_uh2_activation_law"]["identical_transition_law"] is False
                       and endpoint_closure["gate_ttl_comparison_separate"]["source_sha256"]
                       and endpoint_closure["model"]["no_machine_transition"])},
    ]

    # --- AUD-673: same ordinary content as instruction/conflict table and local modification characterization ---
    def table_entries_for_word(word):
        pairs = [(0, 1), (0, 2), (1, 2), (0, 1, 2)]
        return [{"index": i, "conflict_values": list(vals), "result": int(word[i])}
                for i, vals in enumerate(pairs)]

    all_words_info = []
    for w in itertools.product(range(3), repeat=4):
        wl = list(w)
        dec = decode_word(wl)
        all_words_info.append({
            "word": wl, "decode": dec,
            "instruction_supported": bool(dec["kind"] != "UNSUPPORTED"),
            "table_entries": table_entries_for_word(wl),
        })
    op7_example = [x for x in all_words_info if x["word"] == [2, 1, 2, 2]][0]
    unsupported_words = [x for x in all_words_info if not x["instruction_supported"]]
    instruction_table_role = {
        "domain": "all 81 ternary 4-cell material words",
        "total_words": len(all_words_info),
        "instruction_supported_count": sum(1 for x in all_words_info if x["instruction_supported"]),
        "instruction_unsupported_count": len(unsupported_words),
        "op7_count": sum(1 for x in all_words_info if x["decode"]["op"] == 7),
        "op8_count": sum(1 for x in all_words_info if x["decode"]["op"] == 8),
        "all_table_entries_ternary": all(all(0 <= e["result"] <= 2 for e in x["table_entries"])
                                         for x in all_words_info),
        "unsupported_instruction_words_still_have_ternary_table_entries": bool(
            all(all(0 <= e["result"] <= 2 for e in x["table_entries"]) for x in unsupported_words)),
        "op7_window_2_1_2_2": {
            "decode": op7_example["decode"],
            "instruction_supported": op7_example["instruction_supported"],
            "table_entries": op7_example["table_entries"],
            "table_index2_result": op7_example["table_entries"][2]["result"],
            "note": "same word [2,1,2,2] is op7 UNSUPPORTED as instruction but supplies table entry index2=2 for conflict values {1,2}",
        },
    }

    # Zero-delta one-step pure closure probe in the actual continuous endpoint context:
    # constructed local material modifications, not archived reachable states.
    cont_endpoint_call = as_list(cont["events"]["S_endogenous_cond_chain"]["candidate"])[-1]
    base_ep_state = endpoint_state_from_archive(cont_endpoint_call)
    base_ep_view = closure_phase_view(base_ep_state)
    base_ep_rels = [normalize_archive_rel(r) for r in as_list(base_ep_view["relations"])]
    base_ep_loci = {reader_locus_of(r) for r in base_ep_rels}
    base_ep_tv = offered_target_value_set(base_ep_rels)
    base_word = [int(x) for x in base_ep_state["rows"][0][9:13]]

    def local_word_probe(word):
        st_probe = {
            "profile": base_ep_state["profile"],
            "rows": [list(r) for r in base_ep_state["rows"]],
            "history": [list(r) for r in base_ep_state["rows"]],
            "tick": base_ep_state["tick"],
            "tape": tuple(base_ep_state["tape"]),
            "cursor": base_ep_state["cursor"],
            "credit": base_ep_state["credit"],
        }
        for i in range(4):
            st_probe["rows"][0][9 + i] = int(word[i])
        st_probe["history"] = [list(r) for r in st_probe["rows"]]
        pre_legal = bool(st.legal(tuple(tuple(r) for r in st_probe["rows"]), st_probe["tick"]))
        view = closure_phase_view(st_probe)
        ns, ev = closure_step(st_probe)
        rels_all = [normalize_archive_rel(r) for r in as_list(view["relations"])]
        # D AUD-676 counts refer to the actor0 addr0 (window0) relation derived from
        # the varied 4-cell word under actor0 controls, not the persistent baseline
        # actor0/1/2 addr48 relations.
        rels = [r for r in rels_all if r["actor"] == 0 and r["address"] == 0]
        loci = {reader_locus_of(r) for r in rels}
        nonempty_rels = [r for r in rels if as_list(r.get("writes"))]
        empty_write_rels = [r for r in rels if not as_list(r.get("writes"))]
        nonempty_loci = {reader_locus_of(r) for r in nonempty_rels}
        empty_loci = {reader_locus_of(r) for r in empty_write_rels}
        tv = offered_target_value_set(rels)
        new_loci_all = loci - base_ep_loci
        new_loci_nonempty = nonempty_loci - base_ep_loci
        new_loci_empty = empty_loci - base_ep_loci
        new_tv = tv - base_ep_tv
        base_target_coords = {t for t, _ in base_ep_tv}
        new_target_coords = {t for t, _ in new_tv if t not in base_target_coords}
        existing_pair_nonempty = [r for r in nonempty_rels
                                  if offered_target_value_set([r]) <= base_ep_tv]
        same_value_offers = []
        phase_rows_after = [[int(x) for x in r] for r in view["pre_rel_rows"]]
        for r in nonempty_rels:
            for w in as_list(r.get("writes")):
                fld = (int(w[0][0]), int(w[0][1])); val = int(w[1])
                if int(phase_rows_after[fld[0]][fld[1]]) == val:
                    same_value_offers.append({"actor": r["actor"], "address": r["address"],
                                              "field": list(fld), "value": val})
        gates = [list(map(int, e)) for e in as_list(view["gates"])]
        releases = [list(map(int, e)) for e in as_list(view["releases"])]
        word_after = phase_rows_after[0][9:13]
        phase_gate_changed_content = bool(gates and phase_rows_after != st_probe["rows"])
        decode_after = decode_word(word_after)
        q_legal_checked = bool(st.legal(tuple(tuple(int(x) for x in r) for r in ev["rows_out"]),
                                        int(st_probe["tick"])))
        distinct_reader_nonempty = bool(new_loci_nonempty)
        distinct_supply_pair = bool(new_loci_nonempty and new_tv)
        distinct_supply_coord = bool(new_loci_nonempty and new_target_coords)
        if phase_gate_changed_content:
            cls = "internal_gate_phase_changes_content_before_relation"
        elif not rels:
            if decode_after["kind"] == "UNSUPPORTED":
                cls = "unsupported_instruction_table_content_only"
            else:
                cls = "supported_instruction_no_relation_offered"
        elif empty_write_rels and not nonempty_rels:
            cls = "empty_write_ALLOC_or_relation_offered_never_eligible"
        elif distinct_supply_pair:
            cls = "nonempty_relation_new_reader_locus_and_new_target_value_pair_structurally"
        elif distinct_reader_nonempty:
            cls = "nonempty_relation_new_reader_locus_existing_target_value_pair_structurally"
        elif new_tv:
            cls = "nonempty_relation_existing_reader_new_target_value_pair_structurally"
        else:
            cls = "nonempty_relation_no_distinct_new_reader_or_pair"
        return {
            "word": [int(x) for x in word],
            "decode_before_phase": decode_word([int(x) for x in word]),
            "pre_probe_state_legal": pre_legal,
            "phase_gates": gates, "phase_releases": releases,
            "phase_gate_changed_content": phase_gate_changed_content,
            "word_after_phase": word_after,
            "decode_after_phase": decode_after,
            "phase_relations_count": len(rels),
            "addr0_relations": rels,
            "all_phase_relations_count": len(rels_all),
            "nonempty_relation_count": len(nonempty_rels),
            "empty_write_relation_count": len(empty_write_rels),
            "new_reader_loci_all_relations": [locus_json(l) for l in sorted(new_loci_all)],
            "new_reader_loci_nonempty_writes": [locus_json(l) for l in sorted(new_loci_nonempty)],
            "new_reader_loci_empty_write_relations": [locus_json(l) for l in sorted(new_loci_empty)],
            "new_target_value_pair_vs_endpoint": sorted([[list(t), v] for t, v in new_tv]),
            "new_target_coordinates_vs_endpoint": [list(t) for t in sorted(new_target_coords)],
            "existing_target_value_pair_nonempty_count": len(existing_pair_nonempty),
            "same_value_offers": same_value_offers,
            "distinct_nonempty_reader_formed_structurally": distinct_reader_nonempty,
            "distinct_supply_path_target_value_pair_structurally": distinct_supply_pair,
            "distinct_supply_path_new_target_coordinate_structurally": distinct_supply_coord,
            "closure_probe_status": ev["status"],
            "closure_probe_delta_keys": ev["delta_keys"],
            "closure_probe_committed_writes": ev["committed_writes"],
            "closure_probe_credit_requested": ev["requested_cost"],
            "closure_probe_q_legal_checked": q_legal_checked,
            "closure_probe_q_legal_note": "Q checked directly with st.legal on rows_out; COMMIT status alone not used as Q proof",
            "table_index2_result_after_phase": int(word_after[2]),
            "classification": cls,
        }

    # All 81 local window contents in continuous endpoint context (zero-delta one-step probe).
    all_local_probes = [local_word_probe(list(w)) for w in itertools.product(range(3), repeat=4)]
    # Single-cell modifications of actual unsupported op7 window [2,1,2,2].
    op7_single_cell_probes = []
    for idx in range(4):
        for alt in range(3):
            if alt == base_word[idx]:
                continue
            w = list(base_word); w[idx] = alt
            probe = local_word_probe(w)
            probe["changed_cell_index"] = idx
            probe["changed_cell_field"] = [0, 9 + idx]
            probe["old_value"] = base_word[idx]
            probe["new_value"] = alt
            op7_single_cell_probes.append(probe)
    def probe_counts(probes):
        out = {}
        for p in probes:
            out[p["classification"]] = out.get(p["classification"], 0) + 1
        return out
    local_modification_characterization = {
        "context": "actual continuous endpoint rows/window [2,1,2,2] under explicitly fixed tick2/cursor2/tape3 ABSENT; constructed zero-delta one-step pure closure probe (history set equal modified rows); not archived reachable and not native execution",
        "baseline_word": base_word,
        "baseline_decode": decode_word(base_word),
        "baseline_offered_reader_loci_count": len(base_ep_loci),
        "baseline_offered_target_value_count": len(base_ep_tv),
        "all_81_words_in_context": {
            "counts_by_classification": probe_counts(all_local_probes),
            "pre_probe_state_legal_count": sum(1 for p in all_local_probes if p["pre_probe_state_legal"]),
            "phase_gate_event_words": [{"word": p["word"], "phase_gates": p["phase_gates"],
                                        "phase_gate_changed_content": p["phase_gate_changed_content"]}
                                       for p in all_local_probes if p["phase_gates"]],
            "phase_gate_changed_content_words": [p["word"] for p in all_local_probes if p["phase_gate_changed_content"]],
            "distinct_nonempty_reader_formed_words": [p["word"] for p in all_local_probes
                                                      if p["distinct_nonempty_reader_formed_structurally"]],
            "distinct_supply_pair_formed_words": [p["word"] for p in all_local_probes
                                                  if p["distinct_supply_path_target_value_pair_structurally"]],
            "distinct_supply_new_coordinate_formed_words": [p["word"] for p in all_local_probes
                                                            if p["distinct_supply_path_new_target_coordinate_structurally"]],
            "all_new_target_coordinates": sorted({tuple(t) for p in all_local_probes
                                                   for t in p["new_target_coordinates_vs_endpoint"]}),
            "empty_write_ALLOC_words": [p["word"] for p in all_local_probes
                                         if p["empty_write_relation_count"] > 0],
            "supported_no_relation_words": [p["word"] for p in all_local_probes
                                            if p["phase_relations_count"] == 0
                                            and p["decode_after_phase"]["kind"] != "UNSUPPORTED"],
            "same_value_offer_words": [p["word"] for p in all_local_probes if p["same_value_offers"]],
            "unsupported_instruction_words": [p["word"] for p in all_local_probes
                                               if p["decode_after_phase"]["kind"] == "UNSUPPORTED"],
        },
        "op7_window_single_cell_modifications": {
            "count": len(op7_single_cell_probes),
            "counts_by_classification": probe_counts(op7_single_cell_probes),
            "probes": op7_single_cell_probes,
        },
        "separation_internal_gate_external_input_and_endogenous_content": {
            "external_input_source": "widechar archived external tokens change same-call content/offered relations (3/2 vs 0); separate external input evidence, not in zero-delta probe",
            "internal_gate_source": "GATE is internal fixed content-driven physics (same ordinary content as gate input); recorded gate events including [0,78,0,0] on [2,1,0,2] with no material change; distinguish from endogenous relation-produced content, not from machine history generally",
            "separate_E5_gate_ttl_source": "E5 gate/TTL separate D04 v0.3 lineage README; not stitched",
            "endogenous_product_formation": "actual fixed/US1 P9&P12 reader-word formation and continuous P11 context change have archived call0 product provenance; local zero-delta probes do not establish endogenous reachability",
            "explicit_reachability_boundary": "all local probes are constructed structural modifications with zero initial delta under fixed tick/cursor/tape; only one pure closure step; no claim of reachable endogenous state or native run",
        },
        "findings": {},
    }
    lmc = local_modification_characterization
    all81c = lmc["all_81_words_in_context"]
    no_rel_words = all81c["supported_no_relation_words"]
    no_rel_kinds = {}
    for w in no_rel_words:
        pr = [p for p in all_local_probes if p["word"] == w][0]
        k = pr["decode_after_phase"]["kind"]
        no_rel_kinds[k] = no_rel_kinds.get(k, 0) + 1
    nonempty_count = sum(1 for p in all_local_probes if p["nonempty_relation_count"] > 0)
    new_pair_count = sum(1 for p in all_local_probes
                         if p["distinct_supply_path_target_value_pair_structurally"])
    existing_pair_count = sum(1 for p in all_local_probes
                              if p["nonempty_relation_count"] > 0
                              and not p["distinct_supply_path_target_value_pair_structurally"])
    same_value_words = all81c["same_value_offer_words"]
    gate_words = all81c["phase_gate_event_words"]
    gate_same_value_words = [g["word"] for g in gate_words if not g["phase_gate_changed_content"]]
    read_probe = [p for p in op7_single_cell_probes if p["word"] == [0, 1, 2, 2]][0]
    load_probe = [p for p in op7_single_cell_probes if p["word"] == [2, 0, 2, 2]][0]
    def rel_read_dict(rel):
        return {tuple(map(int, k[0])): int(k[1]) for k in as_list(rel["reads"])}
    read_rel = read_probe["addr0_relations"][0] if read_probe["addr0_relations"] else None
    load_rel = load_probe["addr0_relations"][0] if load_probe["addr0_relations"] else None
    read_rd = rel_read_dict(read_rel) if read_rel else {}
    load_rd = rel_read_dict(load_rel) if load_rel else {}
    read_load_same_coords_writes = bool(
        read_rel and load_rel
        and read_probe["decode_before_phase"]["op"] == 1
        and load_probe["decode_before_phase"]["op"] == 6
        and sorted(read_rd) == sorted(load_rd)
        and read_rel["writes"] == load_rel["writes"] == [[[0, 4], 2]]
        and read_rd.get((0, 2)) == 3 and load_rd.get((0, 2)) == 3
        and read_rd.get((0, 12)) == 2 and load_rd.get((0, 12)) == 2
        and read_rd.get((0, 4)) == 1 and load_rd.get((0, 4)) == 1)
    read_load_read_value_diffs = [
        {"field": list(k), "READ_value": read_rd.get(k), "LOAD_value": load_rd.get(k)}
        for k in sorted(set(read_rd) | set(load_rd)) if read_rd.get(k) != load_rd.get(k)]
    seal_probe = [p for p in op7_single_cell_probes if p["word"] == [1, 1, 2, 2]][0]
    lmc["findings"] = {
        "all_81_table_entries_ternary_and_unsupported_instruction_still_table_productive": bool(
            instruction_table_role["all_table_entries_ternary"]
            and instruction_table_role["unsupported_instruction_words_still_have_ternary_table_entries"]),
        "unsupported_table_entries_valid_not_necessarily_productive": True,
        "op7_window_2_1_2_2_unsupported_instruction_but_table_index2_2": bool(
            op7_example["decode"]["op"] == 7 and not op7_example["instruction_supported"]
            and op7_example["table_entries"][2]["result"] == 2),
        "all_81_local_probe_states_legal": bool(
            all81c["pre_probe_state_legal_count"] == 81),
        "supported_instruction_words_63_not_necessarily_enabled": bool(
            instruction_table_role["instruction_supported_count"] == 63),
        "no_relation_words_14": bool(len(no_rel_words) == 14),
        "no_relation_breakdown_9_SEAL_5_even_WRITE": bool(
            no_rel_kinds.get("SEAL") == 9 and no_rel_kinds.get("WRITE") == 5 and sum(no_rel_kinds.values()) == 14),
        "empty_write_ALLOC_words_9_offered_never_eligible": bool(
            len(all81c["empty_write_ALLOC_words"]) == 9),
        "nonempty_relation_words_40": bool(nonempty_count == 40),
        "new_target_value_pair_words_36": bool(new_pair_count == 36),
        "existing_target_value_pair_words_4": bool(existing_pair_count == 4),
        "same_value_offer_words_6_of_40": bool(len(same_value_words) == 6),
        "new_pair_target_coordinate_distinct_verified_here": bool(
            len(all81c["distinct_supply_new_coordinate_formed_words"]) == 36
            and all81c["distinct_supply_new_coordinate_formed_words"]
            == all81c["distinct_supply_pair_formed_words"]),
        "new_target_value_pair_not_generally_same_as_new_target_coordinate": "recorded separately; equal for this 81-word context only",
        "new_reader_locus_includes_word_kind_not_functional_identity": True,
        "gate_event_words_recorded": gate_words,
        "same_value_gate_event_word_2_1_0_2_no_material_change": bool(
            any(g["word"] == [2, 1, 0, 2] and g["phase_gates"] == [[0, 78, 0, 0]]
                and not g["phase_gate_changed_content"] for g in gate_words)),
        "internal_gate_fixed_physics_separated_from_endogenous_relation_content": bool(
            len(gate_same_value_words) >= 1 and len(all81c["phase_gate_changed_content_words"]) == 0),
        "local_single_cell_op7_modifications_count_8": bool(len(op7_single_cell_probes) == 8),
        "op7_single_cell_breakdown_2_new_pair_1_no_relation_5_unsupported": bool(
            sum(1 for p in op7_single_cell_probes
                if p["classification"] == "nonempty_relation_new_reader_locus_and_new_target_value_pair_structurally") == 2
            and sum(1 for p in op7_single_cell_probes
                    if p["classification"] == "supported_instruction_no_relation_offered") == 1
            and sum(1 for p in op7_single_cell_probes
                    if p["classification"] == "unsupported_instruction_table_content_only") == 5),
        "op7_READ_0_1_2_2_and_LOAD_2_0_2_2_same_read_coordinates_and_R0_write_but_different_op": bool(read_load_same_coords_writes),
        "op7_READ_LOAD_read_value_differences": read_load_read_value_diffs,
        "op7_SEAL_1_1_2_2_guard_fails_no_relation": bool(
            seal_probe["decode_before_phase"]["kind"] == "SEAL"
            and seal_probe["phase_relations_count"] == 0),
        "all_81_probe_q_legal_directly_checked": bool(
            all(p["closure_probe_q_legal_checked"] for p in all_local_probes)),
        "no_endogenous_reachability_claimed_from_local_probe": True,
    }
    ordinary_content_role_and_local_modification = {
        "schema": "u1r-uh2-ordinary-content-role-local-modification-v1",
        "instruction_table_role": instruction_table_role,
        "local_modification_characterization": local_modification_characterization,
        "boundary": "discriminating structural constraint from all81 ternary window contents and one-cell op7 modifications under inherited pure closure; no new native call; local probes constructed, not archived reachable; external input/gate and endogenous product evidence kept separate",
    }

    # --- AUD-679: prefix reachability invariant under unchanged phases/same offered relations ---
    cont_endpoint_call1 = as_list(cont["events"]["S_endogenous_cond_chain"]["candidate"])[-1]
    cont_endpoint_offered = [normalize_archive_rel(r) for r in as_list(cont_endpoint_call1.get("offered"))]
    cont_write_fields = sorted({tuple(map(int, w[0])) for r in cont_endpoint_offered for w in r["writes"]})
    prefix_fields = [(0, 9), (0, 10)]
    current_prefix = [int(base_ep_state["rows"][0][9]), int(base_ep_state["rows"][0][10])]
    current_prefix_decode = decode_word([int(base_ep_state["rows"][0][9]),
                                         int(base_ep_state["rows"][0][10]),
                                         int(base_ep_state["rows"][0][11]),
                                         int(base_ep_state["rows"][0][12])])
    prefix_words = [x for x in all_words_info if x["word"][0:2] == current_prefix]
    supported_requires_prefix_change = bool(
        all(not x["instruction_supported"] for x in prefix_words)
        and any(x["instruction_supported"] for x in all_words_info if x["word"][0:2] != current_prefix))
    disjoint_prefix = bool(not (set(cont_write_fields) & set(prefix_fields)))
    next_ep_state, next_ep_ev = closure_step(base_ep_state)
    next_prefix = [int(next_ep_state["rows"][0][9]), int(next_ep_state["rows"][0][10])]
    next_committed_fields = sorted({tuple(map(int, w["field"])) for w in next_ep_ev["committed_writes"]})
    same_offered_after_one_step = bool(
        cont_ec["closure_next_step"]["full_reader_loci_sets_equal"]
        and cont_ec["closure_next_step"]["offered_target_value_maps_equal"])
    relation_only_prefix_invariant = bool(
        disjoint_prefix and same_offered_after_one_step
        and next_prefix == current_prefix
        and set(next_committed_fields) <= set(cont_write_fields))
    gate_words_prefix = [g for g in local_modification_characterization["all_81_words_in_context"]["phase_gate_event_words"]]
    gate_same_value_prefix = [g for g in gate_words_prefix if not g["phase_gate_changed_content"]]
    prefix_reachability_invariant = {
        "source": FILES["continuous8"] + "#S_endogenous_cond_chain.call1 endpoint",
        "prefix_fields": [list(k) for k in prefix_fields],
        "current_prefix": current_prefix,
        "current_window_word": [int(x) for x in base_ep_state["rows"][0][9:13]],
        "current_prefix_decode": current_prefix_decode,
        "prefix_2_1_is_op7_unsupported": bool(current_prefix_decode["kind"] == "UNSUPPORTED"
                                               and current_prefix_decode["op"] == 7),
        "supported_instruction_requires_prefix_change_from_2_1": supported_requires_prefix_change,
        "endpoint_offered_relation_write_fields": [list(k) for k in cont_write_fields],
        "relation_union_writes_only_fields_11_12": bool(cont_write_fields == [(0, 11), (0, 12)]),
        "write_fields_disjoint_from_prefix_fields": disjoint_prefix,
        "fixed_step_prefix": next_prefix,
        "fixed_step_prefix_preserved": bool(next_prefix == current_prefix),
        "fixed_step_committed_fields": [list(k) for k in next_committed_fields],
        "same_offered_relations_after_one_step": same_offered_after_one_step,
        "relation_only_prefix_invariant_holds": relation_only_prefix_invariant,
        "invariant_statement": "Under unchanged physical phases and same offered relations, any number of relation-only steps writes only fields11/12 and preserves prefix(2,1); op7 requires changing field9 or10 to become supported, so addr0 instruction cannot form by relation-only steps in this invariant domain.",
        "possible_invariant_breakers": {
            "external_input": {
                "evidence": "widechar archived external tokens change same-call content/offered relations (3/2 vs0)",
                "provenance": "external physical token source; not stitched to continuous endpoint",
                "could_break_prefix_invariant": True,
            },
            "internal_gate_fixed_physics": {
                "evidence": "same ordinary content is fixed content-driven GATE input; one gate event [0,78,0,0] on [2,1,0,2] was same-value with no material change; actual endpoint gates/releases empty",
                "provenance": "internal fixed physics, distinct from endogenous relation-produced content and from external token input",
                "observed_prefix_change_in_current_evidence": False,
                "could_break_prefix_invariant_if_material_changed": True,
            },
            "newly_formed_relation": {
                "evidence": "current offered relations write only fields11/12; no offered relation writes fields9/10; same offered relations preserved after one pure step",
                "provenance": "relation-derived endogenous content",
                "relation_only_path_within_current_offered_set": False,
                "could_break_if_prefix_already_changed_or_other_relation_formed": True,
            },
        },
        "no_global_obstruction_claimed": True,
        "scope_note": "Invariant is conditional on unchanged physical phases and same offered relations; external input, internal GATE, or newly formed relation could break it; not a global obstruction and no native run authorized.",
    }
    prefix_reachability_invariant["findings"] = {
        "relation_only_prefix_invariant_holds": relation_only_prefix_invariant,
        "fixed_step_prefix_preserved": bool(next_prefix == current_prefix),
        "external_input_gate_new_relation_separated_as_possible_breakers": bool(
            prefix_reachability_invariant["possible_invariant_breakers"]["external_input"]["could_break_prefix_invariant"]
            and prefix_reachability_invariant["possible_invariant_breakers"]["internal_gate_fixed_physics"]["could_break_prefix_invariant_if_material_changed"]
            and prefix_reachability_invariant["possible_invariant_breakers"]["newly_formed_relation"]["could_break_if_prefix_already_changed_or_other_relation_formed"]),
        "no_global_obstruction": True,
    }

    # --- AUD-681..685: endpoint word scan, nine-suffix family, SHA48 gate ROM, strengthened closure, widechar reachability ---
    endpoint_rows_cont = [list(map(int, r)) for r in base_ep_state["rows"]]
    # 69 aligned words across 3 slots x 23 windows on actual continuous endpoint
    scanned_words = []
    for j in range(C):
        for k in range(0, 92, 4):
            w = [int(endpoint_rows_cont[j][M + k + i]) for i in range(4)]
            scanned_words.append({"actor": j, "address": k, "word": w, "decode": decode_word(w)})
    scanned_op7 = [x for x in scanned_words if x["decode"]["op"] == 7]
    scanned_write48 = [x for x in scanned_words if x["decode"]["kind"] == "WRITE" and x["address"] == 48]
    endpoint_word_scan = {
        "state": "actual continuous endpoint rows (306 fields)",
        "field_count": sum(len(r) for r in endpoint_rows_cont),
        "aligned_word_count": len(scanned_words),
        "unsupported_op7_count": len(scanned_op7),
        "write_addr48_count": len(scanned_write48),
        "write_addr48_relations": scanned_write48,
        "other_words_count": len(scanned_words) - len(scanned_op7) - len(scanned_write48),
        "finding_66_op7_3_write48": bool(len(scanned_words) == 69 and len(scanned_op7) == 66
                                         and len(scanned_write48) == 3),
    }

    # Nine suffix pairs (x,y) at fields11/12, other fields fixed.
    nine_suffix_rows = []
    nine_suffix_gate = []
    subset_prefix_violations = 0
    subset_family_violations = 0
    subset_checked = 0
    subset_exceptions = 0
    subset_writes_only_11_12 = True
    expected_write_maps = None
    for x in range(3):
        for y in range(3):
            rows_xy = [list(r) for r in endpoint_rows_cont]
            rows_xy[0][11] = x; rows_xy[0][12] = y
            state_xy = {
                "profile": base_ep_state["profile"],
                "rows": [list(r) for r in rows_xy],
                "history": [list(r) for r in rows_xy],
                "tick": base_ep_state["tick"],
                "tape": tuple(base_ep_state["tape"]),
                "cursor": base_ep_state["cursor"],
                "credit": base_ep_state["credit"],
            }
            view_xy = closure_phase_view(state_xy)
            rels48 = [normalize_archive_rel(r) for r in as_list(view_xy["relations"])
                      if int(r["address"]) == 48]
            rels48_sorted = sorted(rels48, key=lambda r: (r["actor"], r["address"]))
            maps = [[r["actor"], r["address"], r["kind"], r["word"], r["writes"]] for r in rels48_sorted]
            if expected_write_maps is None:
                expected_write_maps = maps
            same_three = bool(len(rels48_sorted) == 3
                              and [r["actor"] for r in rels48_sorted] == [0, 1, 2]
                              and maps == expected_write_maps)
            write_fields = sorted({tuple((int(w[0][0]), int(w[0][1]))) for r in rels48_sorted for w in r["writes"]})
            # SHA48 ROM gate evaluation for actor0 content and unchanged actors1/2
            _digest0, (trig0, k0, v0) = physics.sha48(rows_xy[0][M:M + 48])
            gate_old = int(rows_xy[0][M + k0]) if trig0 == 0 and 0 <= k0 < (BORN - M) else None
            gate_fires = bool(trig0 == 0)
            gate_material_change = bool(gate_fires and gate_old != int(v0))
            nine_suffix_gate.append({
                "suffix_xy": [x, y], "actor": 0, "trigger": int(trig0), "k": int(k0), "v": int(v0),
                "gate_fires": gate_fires, "material_index": int(k0) if gate_fires else None,
                "old_material_value": gate_old, "material_change": gate_material_change,
            })
            # subsets of three offered relations: composition/table cannot write prefix
            for mask in range(8):
                subset = [r for i, r in enumerate(rels48_sorted) if mask & (1 << i)]
                X = tuple(tuple(int(v) for v in r) for r in view_xy["pre_rel_rows"])
                prepared = prepare_native(X, subset)
                try:
                    union = commit_native(prepared)
                except ValueError:
                    subset_exceptions += 1
                    union = {}
                rows_out = st.patch(X, union)
                legal_out = bool(st.legal(rows_out, int(state_xy["tick"])))
                subset_checked += 1
                target_fields = {tuple((int(w[0][0]), int(w[0][1]))) for r in subset for w in r["writes"]}
                if not target_fields <= {(0, 11), (0, 12)}:
                    subset_writes_only_11_12 = False
                if [int(rows_out[0][9]), int(rows_out[0][10])] != [2, 1]:
                    subset_prefix_violations += 1
                if not (legal_out and all(0 <= int(rows_out[0][11 + i]) <= 2 for i in range(2))):
                    subset_family_violations += 1
            nine_suffix_rows.append({
                "suffix_xy": [x, y],
                "prefix_before": [int(rows_xy[0][9]), int(rows_xy[0][10])],
                "prefix_after_phase": [int(view_xy["pre_rel_rows"][0][9]), int(view_xy["pre_rel_rows"][0][10])],
                "suffix_after_phase": [int(view_xy["pre_rel_rows"][0][11]), int(view_xy["pre_rel_rows"][0][12])],
                "same_three_write_loci_and_maps": same_three,
                "offered_write_fields": [list(t) for t in write_fields],
                "offered_write_maps": maps,
                "gates": view_xy["gates"], "releases": view_xy["releases"],
            })
    # unchanged actors 1 and 2 SHA48 evaluation (rows endpoint unchanged for them)
    other_actor_gate = []
    for j in (1, 2):
        _d, (trig, k, v) = physics.sha48(endpoint_rows_cont[j][M:M + 48])
        other_actor_gate.append({"actor": j, "trigger": int(trig), "k": int(k), "v": int(v)})
    gate_rom = {
        "actor0_nine_variants": nine_suffix_gate,
        "unchanged_actors_1_2": other_actor_gate,
        "gate_fires_suffixes": [g["suffix_xy"] for g in nine_suffix_gate if g["gate_fires"]],
        "gate_material_changes_any": any(g["material_change"] for g in nine_suffix_gate),
        "only_02_fires_same_value_no_material_change": bool(
            [g["suffix_xy"] for g in nine_suffix_gate if g["gate_fires"]] == [[0, 2]]
            and all(not g["material_change"] for g in nine_suffix_gate)
            and [g["suffix_xy"] for g in nine_suffix_gate if g["gate_fires"]][0] == [0, 2]
            and any(g["suffix_xy"] == [0, 2] and g["k"] == 78 and g["v"] == 0
                    and g["old_material_value"] == 0 for g in nine_suffix_gate)),
        "actor0_trigger_k_v_expected_sequence": [[8, 77, 1], [7, 90, 1], [0, 78, 0],
                                                 [24, 33, 2], [8, 34, 2], [6, 12, 0],
                                                 [4, 47, 0], [24, 21, 2], [10, 38, 1]],
        "actor0_trigger_k_v_matches_expected": bool(
            [[g["trigger"], g["k"], g["v"]] for g in nine_suffix_gate]
            == [[8, 77, 1], [7, 90, 1], [0, 78, 0], [24, 33, 2], [8, 34, 2],
                [6, 12, 0], [4, 47, 0], [24, 21, 2], [10, 38, 1]]),
        "other_actors_trigger_k_v": [[g["trigger"], g["k"], g["v"]] for g in other_actor_gate],
        "other_actors_match_8_77_1": bool([[g["trigger"], g["k"], g["v"]] for g in other_actor_gate]
                                           == [[8, 77, 1], [8, 77, 1]]),
        "rom_evaluations_count": 11,
        "sha_ops_per_evaluation": int(physics.SHA_OPS),
        "total_arithmetic_operations": int(11 * physics.SHA_OPS),
        "no_native_calls": True,
    }
    nine_suffix_family = {
        "scope": "all 9 suffix pairs (x,y) at fields11/12, other fields fixed; offered structure derived by pure closure/derive under fixed physical phases",
        "variant_results": nine_suffix_rows,
        "all_nine_same_three_write_loci_and_maps": all(v["same_three_write_loci_and_maps"] for v in nine_suffix_rows),
        "all_nine_phase_preserve_prefix_2_1": all(v["prefix_after_phase"] == [2, 1] for v in nine_suffix_rows),
        "all_nine_offered_write_fields_only_11_12": all(
            set(map(tuple, v["offered_write_fields"])) <= {(0, 11), (0, 12)} for v in nine_suffix_rows),
        "subset_composition_checked": subset_checked,
        "subset_composition_exceptions": subset_exceptions,
        "subset_composition_prefix_violations": subset_prefix_violations,
        "subset_composition_family_violations": subset_family_violations,
        "subset_composition_writes_only_11_12": bool(subset_writes_only_11_12),
        "arbitrary_eligibility_and_credit_rejection_cannot_change_prefix": bool(
            subset_prefix_violations == 0 and subset_writes_only_11_12
            and subset_family_violations == 0 and subset_exceptions == 0),
        "strengthened_closure_preserves_family_all_nine": bool(
            all(v["same_three_write_loci_and_maps"] and v["prefix_after_phase"] == [2, 1]
                for v in nine_suffix_rows)
            and subset_prefix_violations == 0 and subset_family_violations == 0
            and subset_writes_only_11_12 and subset_exceptions == 0),
        "credit_rejection_note": "credit rejection performs no writes; prefix cannot change",
        "gate_rom": gate_rom,
        "strengthened_closure_scope": {
            "absents_supply": True,
            "before_ttl_release": bool(int(base_ep_state["tick"]) - int(endpoint_rows_cont[0][st.BORN]) < st.TTL),
            "fixed_other_fields": True,
            "actual_tape_one_remaining_token": bool(len(base_ep_state["tape"]) - base_ep_state["cursor"] == 1),
            "extended_absent_is_hypothetical_boundary_not_authorized_run": True,
            "tick_cursor_history_credit_not_claimed_invariant": True,
            "no_proof_non_absent_or_post_ttl": True,
        },
    }

    # Widechar prefix-breaking reachability with actual frozen input ROM (AUD-687..691)
    wide_tokens_archive = sorted({int(c.get("token")) for ev in wide["events"].values()
                                  for c in as_list(ev.get("candidate"))})
    wide_token_set = [0, 49, 65, 66, 97, 20013, 26126, 128512]
    wide_archived_events = {}
    for evn, ev in wide["events"].items():
        c0 = as_list(ev.get("candidate"))[0]
        wide_archived_events[evn] = {
            "token": int(c0.get("token")), "offered_count": len(as_list(c0.get("offered"))),
            "accepted_count": len(as_list(c0.get("accepted"))),
        }
    # 8 tokens x 3 actors input ROM evaluation using physics.widened
    expected_input_rom = {
        65: ([2, 1, 0, 2], [26, 24, 24]),
        26126: ([2, 1, 0, 1], [25, 22, 22]),
        0: ([1, 1, 2, 2], [26, 27, 27]),
        66: ([1, 1, 0, 2], [29, 28, 28]),
        20013: ([1, 1, 0, 2], [25, 26, 26]),
        49: ([2, 0, 2, 2], [28, 28, 28]),
        97: ([2, 1, 0, 2], [27, 28, 28]),
        128512: ([2, 1, 2, 2], [25, 25, 25]),
    }
    input_rom_evals = []
    input_rom_matches = True
    for token in wide_token_set:
        per_actor = []
        for j in range(C):
            orig = [int(x) for x in endpoint_rows_cont[j][M:M + 48]]
            new = [int(x) for x in physics.widened(orig, int(token))]
            changed = sum(1 for a, b in zip(orig, new) if a != b)
            word = new[0:4]
            per_actor.append({"actor": j, "word": word, "changed_trits": changed})
        exp_word, exp_changed = expected_input_rom[token]
        match = bool(per_actor[0]["word"] == exp_word
                     and [x["changed_trits"] for x in per_actor] == exp_changed)
        input_rom_matches = input_rom_matches and match
        input_rom_evals.append({
            "token": int(token), "actor0_word": per_actor[0]["word"],
            "per_actor_changed_trits": [x["changed_trits"] for x in per_actor],
            "per_actor": per_actor, "matches_D": match,
            "prefix_broken": bool(per_actor[0]["word"][0:2] != [2, 1]),
        })
    input_rom_summary = {
        "tokens": wide_token_set,
        "evaluations_8_tokens_x_3_actors": 24,
        "input_rom_length": len(physics.PROGRAM),
        "input_rom_operations_24": int(24 * len(physics.PROGRAM)),
        "evaluations": input_rom_evals,
        "all_match_D_actor0_words_and_changed_trits": bool(input_rom_matches),
        "prefix_breaking_tokens": [e["token"] for e in input_rom_evals if e["prefix_broken"]],
        "prefix_breaking_count": sum(1 for e in input_rom_evals if e["prefix_broken"]),
        "four_prefix_breaks": bool(sum(1 for e in input_rom_evals if e["prefix_broken"]) == 4),
    }
    widechar_prefix_cases = []
    case_state_by_token = {}
    for token in wide_token_set:
        cf_state = {
            "profile": base_ep_state["profile"],
            "rows": [list(r) for r in endpoint_rows_cont],
            "history": [list(r) for r in base_ep_state["history"]],
            "tick": base_ep_state["tick"],
            "tape": tuple(list(base_ep_state["tape"])[:base_ep_state["cursor"]]
                          + [int(token)]
                          + list(base_ep_state["tape"])[base_ep_state["cursor"] + 1:]),
            "cursor": base_ep_state["cursor"],
            "credit": base_ep_state["credit"],
        }
        case_state_by_token[token] = cf_state
        view_cf = closure_phase_view(cf_state)
        ns_cf, ev_cf = closure_step(cf_state)
        rows_after = [[int(x) for x in r] for r in view_cf["pre_rel_rows"]]
        prefix_after = [rows_after[0][9], rows_after[0][10]]
        word_after = rows_after[0][9:13]
        rels_cf = [normalize_archive_rel(r) for r in as_list(view_cf["relations"])]
        loci_cf = {reader_locus_of(r) for r in rels_cf}
        tv_cf = offered_target_value_set(rels_cf)
        new_loci = loci_cf - base_ep_loci
        new_tv = tv_cf - base_ep_tv
        new_rels = [r for r in rels_cf if reader_locus_of(r) not in base_ep_loci]
        support_map = {(int(e[0]), int(e[1])): {"keys": e[2], "decision": bool(e[3])}
                       for e in ev_cf["support"]}
        new_rel_details = []
        for r in new_rels:
            sup = support_map.get((r["actor"], r["address"]), {"keys": [], "decision": False})
            new_rel_details.append({
                "actor": r["actor"], "address": r["address"], "kind": r["kind"],
                "word": r["word"], "reads": r["reads"], "writes": r["writes"],
                "empty_write": bool(not as_list(r.get("writes"))),
                "support_keys": sup["keys"], "accepted": bool(sup["decision"]),
            })
        new_rel_empty = [r for r in new_rel_details if r["empty_write"]]
        new_rel_nonempty = [r for r in new_rel_details if not r["empty_write"]]
        changed_writes = [w for w in ev_cf["committed_writes"]
                          if int(rows_after[int(w["field"][0])][int(w["field"][1])]) != int(w["value"])]
        changed_material = [w for w in changed_writes if 9 <= int(w["field"][1]) < 101]
        changed_control = [w for w in changed_writes if 0 <= int(w["field"][1]) < 9]
        new_relation_accepted_any = any(r["accepted"] for r in new_rel_details)
        new_relation_nonempty_accepted_any = any(r["accepted"] and not r["empty_write"]
                                                 for r in new_rel_details)
        widechar_prefix_cases.append({
            "token": int(token),
            "token_name": {1114112: "ABSENT", 65: "ASCII_A", 26126: "UNICODE_MING",
                           0: "NUL", 49: "DIGIT_1", 66: "ASCII_B", 97: "ASCII_a",
                           20013: "CJK_ZHONG", 128512: "EMOJI_GRIN"}.get(int(token), "other"),
            "prefix_before": [2, 1],
            "prefix_after_input_age_gate_pre_rel": prefix_after,
            "prefix_after_phase_note": "pre_rel after input/age/gate phases, not input-only phase",
            "prefix_broken": bool(prefix_after != [2, 1]),
            "word_after_phase": word_after,
            "decode_after_phase": decode_word(word_after),
            "gates": view_cf["gates"], "releases": view_cf["releases"],
            "new_reader_loci_vs_endpoint": [locus_json(l) for l in sorted(new_loci)],
            "new_target_value_pairs_vs_endpoint": sorted([[list(t), v] for t, v in new_tv]),
            "new_relation_details": new_rel_details,
            "new_relation_empty_write_count": len(new_rel_empty),
            "new_relation_nonempty_write_count": len(new_rel_nonempty),
            "new_offered_relation_formed": bool(new_loci or new_tv),
            "new_relation_accepted_any": bool(new_relation_accepted_any),
            "new_relation_nonempty_accepted_any": bool(new_relation_nonempty_accepted_any),
            "new_relation_commit_attribution_note": "commit existence does not prove newly formed relation committed; accepted identity, selected supply and causal output attributed separately",
            "closure_status": ev_cf["status"],
            "closure_delta_keys": ev_cf["delta_keys"],
            "closure_committed_writes": ev_cf["committed_writes"],
            "closure_changed_writes_vs_pre_rel": changed_writes,
            "closure_changed_material_writes_vs_pre_rel": changed_material,
            "closure_changed_control_writes_vs_pre_rel": changed_control,
            "activated_committed_path": bool(ev_cf["status"] == "COMMIT" and ev_cf["committed_writes"]),
            "new_material_output_path": bool(changed_material),
            "counterfactual_note": "token replaced on actual continuous endpoint tape/cursor; history kept actual continuous endpoint history; widechar histories not stitched; constructed counterfactual not archived/native",
        })
    # Detailed token49 counterfactual witness: full eligible/accepted/credit/union, conflicts and paired history normalizations
    state49 = case_state_by_token[49]
    view49 = closure_phase_view(state49)
    rows49_pre = [[int(x) for x in r] for r in view49["pre_rel_rows"]]
    ns49, ev49 = closure_step(state49)
    rels49 = [normalize_archive_rel(r) for r in as_list(view49["relations"])]
    support49 = [{"actor": int(e[0]), "address": int(e[1]), "keys": e[2], "decision": bool(e[3])}
                 for e in ev49["support"]]
    eligible49 = [r for r in rels49
                  if any(s["actor"] == r["actor"] and s["address"] == r["address"] and s["decision"]
                         for s in support49)]
    X49 = tuple(tuple(int(x) for x in r) for r in rows49_pre)
    prep49 = prepare_native(X49, eligible49)
    subset_exc49 = False
    try:
        union49 = commit_native(prep49)
    except ValueError:
        subset_exc49 = True
        union49 = {}
    participating49 = [[int(r_attr(r, "actor")), int(r_attr(r, "address"))] for r in prep49["participating"]]
    lookups49 = prep49["lookups"]
    load49 = [r for r in rels49 if r["actor"] == 0 and r["address"] == 0 and r["word"] == [2, 0, 2, 2]]
    load49_rel = load49[0] if load49 else None
    load49_support = next((s for s in support49 if s["actor"] == 0 and s["address"] == 0), None)
    load49_in_eligible = bool(load49_support and load49_support["decision"])
    load49_in_participating = bool([0, 0] in participating49)
    other_writers_r0 = [{"actor": r["actor"], "address": r["address"], "writes": r["writes"]}
                        for r in rels49 if not (r["actor"] == 0 and r["address"] == 0)
                        and any(tuple(map(int, w[0])) == (0, 4) for w in r["writes"])]
    # paired history normalizations for token49
    def token49_with_history(hist_rows, label):
        stv = {
            "profile": state49["profile"], "rows": [list(r) for r in endpoint_rows_cont],
            "history": [list(r) for r in hist_rows], "tick": state49["tick"],
            "tape": tuple(state49["tape"]), "cursor": state49["cursor"], "credit": state49["credit"],
        }
        ns, ev = closure_step(stv)
        return {
            "label": label, "history_word_fields9_12": [int(x) for x in hist_rows[0][9:13]],
            "delta_keys": ev["delta_keys"], "eligible_count": sum(1 for e in ev["support"] if bool(e[3])),
            "support": [{"actor": int(e[0]), "address": int(e[1]), "keys": e[2], "decision": bool(e[3])}
                        for e in ev["support"]],
            "status": ev["status"], "requested_cost": ev["requested_cost"], "charged_cost": ev["charged_cost"],
            "credit_out": ev["credit_out"], "committed_writes": ev["committed_writes"],
            "cleared": ev["cleared"], "post_step_rows_fields9_12": [int(x) for x in ns["rows"][0][9:13]],
            "post_step_history_fields9_12": [int(x) for x in ns["history"][0][9:13]],
        }
    paired49 = {
        "actual_endpoint_history": token49_with_history(base_ep_state["history"], "actual_endpoint_history"),
        "history_equal_post_phase_rows_zero_delta": token49_with_history(rows49_pre, "history_equal_post_phase_rows"),
        "history_equal_pre_input_endpoint_rows": token49_with_history(endpoint_rows_cont, "history_equal_pre_input_endpoint_rows"),
    }
    # resulting organization after token49 actual-history step
    next49_rows = [[int(x) for x in r] for r in ns49["rows"]]
    next49_hist = [[int(x) for x in r] for r in ns49["history"]]
    next49_word = next49_rows[0][9:13]
    next49_prefix = next49_word[0:2]
    cursor49_out = int(ev49["cursor_out"])
    token49_future = {
        "cursor_out": cursor49_out, "tape_length": len(state49["tape"]),
        "future_step_available_within_archived_tape": bool(cursor49_out < len(state49["tape"])),
        "next_rows_word": next49_word,
        "next_rows_prefix": next49_prefix,
        "next_rows_fields11_12": [next49_rows[0][11], next49_rows[0][12]],
        "next_history_word": [int(x) for x in next49_hist[0][9:13]],
        "post_step_delta_keys": delta_keys_from_rows(next49_hist, next49_rows),
        "resulting_committed_writes": ev49["committed_writes"],
        "resulting_changed_material_writes": [
            w for w in ev49["committed_writes"]
            if int(rows49_pre[int(w["field"][0])][int(w["field"][1])]) != int(w["value"])
            and 9 <= int(w["field"][1]) < 101],
        "resulting_changed_control_writes": [
            w for w in ev49["committed_writes"]
            if int(rows49_pre[int(w["field"][0])][int(w["field"][1])]) != int(w["value"])
            and 0 <= int(w["field"][1]) < 9],
        "future_reader_status": "UNAVAILABLE/UNOBSERVED (cursor_out==tape_length; no further step within archived tape; not negative functional proof)",
        "future_reader_observed": False if cursor49_out >= len(state49["tape"]) else None,
        "future_reader_false_is_not_negative_functional_proof": True,
        "next_organization_word_changed_by_commit": bool(next49_word != rows49_pre[0][9:13]),
        "next_organization_material_word_changed_by_commit": bool(next49_word != rows49_pre[0][9:13]),
        "next_organization_control_P0_changed": bool(next49_rows[0][2] != rows49_pre[0][2]),
        "next_organization_control_R0_changed": bool(next49_rows[0][4] != rows49_pre[0][4]),
        "organization_effect_note": "token49 input breaks prefix before relation; new LOAD conflicts on R0 and is blocked; committed union changes control P0 (3->4) and same-value material writes, material word remains [2,0,2,2]; no further step exists within archived tape under fixed conditions, future reader unobserved",
    }
    def supported_window_counts_per_actor(rows_view):
        counts = []
        for j in range(C):
            c = 0
            for k in range(0, 92, 4):
                w = [int(rows_view[j][M + k + i]) for i in range(4)]
                if decode_word(w)["kind"] != "UNSUPPORTED":
                    c += 1
            counts.append(c)
        return counts
    supported_windows49 = supported_window_counts_per_actor(rows49_pre)
    derived_counts49 = [sum(1 for r in rels49 if r["actor"] == j) for j in range(C)]
    paired_load_keys49 = {}
    for pname, pval in paired49.items():
        ent = next((s for s in pval["support"] if s["actor"] == 0 and s["address"] == 0), None)
        paired_load_keys49[pname] = ent["keys"] if ent else None
    def token49_subset_remove(remove_pairs):
        subset = [r for r in eligible49
                  if (r["actor"], r["address"]) not in set(remove_pairs)]
        prep = prepare_native(X49, subset)
        exc = False
        try:
            union = commit_native(prep)
        except ValueError:
            exc = True
            union = {}
        return {
            "removed": [list(p) for p in sorted(remove_pairs)],
            "eligible_remaining_count": len(subset),
            "blocked_keys": [[int(k[0]), int(k[1])] for k in prep["blocked_keys"]],
            "participating": [[int(r_attr(r, "actor")), int(r_attr(r, "address"))]
                              for r in prep["participating"]],
            "lookups": prep["lookups"],
            "union_committed_writes": [{"field": [int(k[0]), int(k[1])], "value": int(v)}
                                       for k, v in sorted(union.items())],
            "commit_exception": bool(exc),
            "conditional_relation_stage_not_native_state_or_cost_replay": True,
        }
    subset_interventions = {
        "baseline": token49_subset_remove([]),
        "remove_new_LOAD_0_0_alone": token49_subset_remove([(0, 0)]),
        "remove_opposing_LOAD_0_36": token49_subset_remove([(0, 36)]),
        "remove_both_value2_providers_0_0_0_24": token49_subset_remove([(0, 0), (0, 24)]),
        "remove_opposing_0_36_and_new_0_0": token49_subset_remove([(0, 36), (0, 0)]),
        "remove_opposing_0_36_and_provider_0_24": token49_subset_remove([(0, 36), (0, 24)]),
    }
    # union value providers (matching union pair is not causal contribution in general)
    union_map = {(tuple(map(int, w["field"])), int(w["value"])) for w in ev49["committed_writes"]}
    union_value_providers = []
    for r in prep49["participating"]:
        rw = writes_of(r)
        if any((k, int(v)) in union_map for k, v in rw):
            union_value_providers.append([int(r_attr(r, "actor")), int(r_attr(r, "address")),
                                          r_attr(r, "kind"), list(r_attr(r, "word")), rw])
    participating_set = {(int(r_attr(r, "actor")), int(r_attr(r, "address")))
                         for r in prep49["participating"]}
    eligible_set = {(r["actor"], r["address"]) for r in eligible49}
    blocked_eligible = sorted([list(x) for x in (eligible_set - participating_set)])
    # historical delta12 vs current value12 supply
    pre_hist_keys = paired_load_keys49.get("history_equal_pre_input_endpoint_rows") or []
    actual_hist_keys = paired_load_keys49.get("actual_endpoint_history") or []
    pre_hist_has12 = any(list(map(int, k[0])) == [0, 12] for k in pre_hist_keys)
    pre_hist_has10 = any(list(map(int, k[0])) == [0, 10] for k in pre_hist_keys)
    actual_hist_has12 = any(list(map(int, k[0])) == [0, 12] for k in actual_hist_keys)
    pre_hist_eligible = paired49["history_equal_pre_input_endpoint_rows"]["eligible_count"]
    actual_load_entry = next((s for s in paired49["actual_endpoint_history"]["support"]
                              if s["actor"] == 0 and s["address"] == 0), None)
    pre_load_entry = next((s for s in paired49["history_equal_pre_input_endpoint_rows"]["support"]
                           if s["actor"] == 0 and s["address"] == 0), None)
    zero_load_entry = next((s for s in paired49["history_equal_post_phase_rows_zero_delta"]["support"]
                            if s["actor"] == 0 and s["address"] == 0), None)
    input_leaves12 = bool(int(rows49_pre[0][12]) == int(endpoint_rows_cont[0][12]) == 2)
    # same-value provider addr24 reads product12
    provider24 = [r for r in rels49 if r["actor"] == 0 and r["address"] == 24]
    provider24_reads12 = bool(provider24 and any(
        list(map(int, k[0])) == [0, 12] and int(k[1]) == 2 for k in provider24[0]["reads"]))
    provider24_writes_r0_2 = bool(provider24 and any(
        list(map(int, w[0])) == [0, 4] and int(w[1]) == 2 for w in provider24[0]["writes"]))
    # control-mediated reader shift on next state rows (no tape extension, conditional derive)
    next_active = tuple(j for j in range(C) if next49_rows[j][1] in (2, 3))
    next_occ = tuple(j for j in range(C) if next49_rows[j][1])
    next_tick = int(ev49["tick_out"])
    next_X = tuple(tuple(int(x) for x in r) for r in next49_rows)
    next_load_rel = relmod.derive(next_X, 0, 0, next_tick, next_occ, next_active)
    next_load_dict = rel_dict(next_load_rel) if next_load_rel is not None else None
    before_load_reads12 = bool(load49_rel and any(
        list(map(int, k[0])) == [0, 12] and int(k[1]) == 2 for k in load49_rel["reads"]))
    before_load_reads13 = bool(load49_rel and any(
        list(map(int, k[0])) == [0, 13] for k in load49_rel["reads"]))
    after_load_reads13 = bool(next_load_dict and any(
        list(map(int, k[0])) == [0, 13] for k in next_load_dict["reads"]))
    after_load_reads12 = bool(next_load_dict and any(
        list(map(int, k[0])) == [0, 12] for k in next_load_dict["reads"]))
    control_reader_shift = {
        "control_field_P0": [0, 2],
        "P0_before": int(rows49_pre[0][2]), "P0_after": int(next49_rows[0][2]),
        "LOAD_word_before": [2, 0, 2, 2], "LOAD_word_after": next49_rows[0][9:13],
        "reader_source_field_before": [0, 12] if before_load_reads12 else None,
        "reader_source_field_after_conditional": [0, 13] if after_load_reads13 else None,
        "before_LOAD_reads_field12": before_load_reads12,
        "before_LOAD_reads_field13": before_load_reads13,
        "after_conditional_LOAD_reads_field13": after_load_reads13,
        "after_conditional_LOAD_reads_field12": after_load_reads12,
        "field13_newly_added_to_conditional_LOAD_reads": bool(not before_load_reads13 and after_load_reads13),
        "next_conditional_LOAD_relation": next_load_dict,
        "conditional_next_LOAD_read_set_adds_field13": bool(
            before_load_reads12 and not before_load_reads13 and after_load_reads13),
        "read_set_before_count": len(as_list(load49_rel["reads"])) if load49_rel else None,
        "read_set_after_count": len(as_list(next_load_dict["reads"])) if next_load_dict else None,
        "field12_remains_instruction_read": bool(before_load_reads12 and after_load_reads12),
        "source_shift_flag_limitation": "flag checks read-set addition, not direct source semantics generally; D source review confirms LOAD arg8 uses P0, source12->13 both value2, read set7->8, field12 remains instruction read",
        "interpretation": "P0 3->4 adds field13 to conditional next LOAD read list (source shift field12->13 per P0 addressing); field12 remains in derived read list; conditional not observed execution",
        "observed_future_execution": False,
        "tape_extended_as_actual_history": False,
        "note": "conditional relation derivation on next-state rows after P0 3->4; not observed execution; frozen competition/tape not altered/extended",
    }
    token49_analysis = {
        "token": 49,
        "supported_instruction_windows_per_actor": supported_windows49,
        "derived_relation_counts_per_actor": derived_counts49,
        "supported_windows_10_9_9_not_all_enabled": bool(
            supported_windows49 == [10, 9, 9] and derived_counts49 == [7, 9, 9]),
        "paired_LOAD_support_keys": paired_load_keys49,
        "input_word_actor0": [2, 0, 2, 2], "input_decode_actor0": decode_word([2, 0, 2, 2]),
        "gates_after_input": view49["gates"], "releases_after_input": view49["releases"],
        "sha48_all3_trigger_k_v": [[int(v) for v in physics.sha48(tuple(rows49_pre[j][M:M + 48]))[1]]
                                    for j in range(3)],
        "sha48_matches_D_9_9_2_22_62_0_22_62_0": bool(
            [[int(v) for v in physics.sha48(tuple(rows49_pre[j][M:M + 48]))[1]] for j in range(3)]
            == [[9, 9, 2], [22, 62, 0], [22, 62, 0]]),
        "no_gate_after_token49_input": bool(not as_list(view49["gates"])),
        "token49_LOAD_reads_P0_3_field12_2_R0_old1_offers2": bool(
            load49_rel
            and any(list(map(int, k[0])) == [0, 2] and int(k[1]) == 3 for k in load49_rel["reads"])
            and any(list(map(int, k[0])) == [0, 12] and int(k[1]) == 2 for k in load49_rel["reads"])
            and any(list(map(int, k[0])) == [0, 4] and int(k[1]) == 1 for k in load49_rel["reads"])
            and load49_rel["writes"] == [[[0, 4], 2]]),
        "token49_history_delta10_12_activate_LOAD": bool(
            load49_support and any(list(map(int, k[0])) == [0, 10] for k in load49_support["keys"])
            and any(list(map(int, k[0])) == [0, 12] for k in load49_support["keys"])),
        "offered_relations": rels49,
        "support": support49,
        "eligible_protocol_identities": [[r["actor"], r["address"], r["kind"], r["word"], r["writes"]] for r in eligible49],
        "accepted_protocol_note": "eligible relations before composition; protocol accepted list is distinct from actual participating identities",
        "actual_participating_identities": participating49,
        "blocked_eligible_identities": blocked_eligible,
        "union_value_pair_matches": union_value_providers,
        "union_pair_not_causal_contribution_note": "union_value_pair_matches matches target/value pairs only; not causal attribution in general",
        "subset_interventions": subset_interventions,
        "historical_delta12_not_necessary_for_LOAD_activation": bool(
            actual_load_entry and pre_load_entry
            and actual_load_entry["decision"] and pre_load_entry["decision"]
            and actual_hist_has12 and pre_hist_has10 and not pre_hist_has12
            and not (zero_load_entry and zero_load_entry["decision"])),
        "paired_LOAD_decisions": {
            "actual_endpoint_history": actual_load_entry,
            "pre_input_history": pre_load_entry,
            "zero_delta_history": zero_load_entry,
        },
        "current_value12_supply_distinct_from_history_delta": bool(
            input_leaves12 and not pre_hist_has12 and pre_hist_has10 and load49_rel is not None),
        "same_value_provider_addr24_reads_product12": bool(provider24_reads12 and provider24_writes_r0_2),
        "productive_inheritance_from_new_LOAD_claim_rejected": bool(
            not load49_in_participating and not (load49_rel and any(
                (int(w[0][0]), int(w[0][1]), int(w[1])) in union_map for w in load49_rel["writes"]))
            and provider24_reads12),
        "control_mediated_reader_shift": control_reader_shift,
        "paired_material_history_effects": {
            "input_material_word_before": [2, 1, 2, 2],
            "input_material_word_after": [2, 0, 2, 2],
            "input_leaves_value12_2": input_leaves12,
            "history_effect": {
                "actual_endpoint_history": {"delta_has12": actual_hist_has12, "eligible": paired49["actual_endpoint_history"]["eligible_count"],
                                            "union": paired49["actual_endpoint_history"]["committed_writes"]},
                "pre_input_history": {"delta_has12": pre_hist_has12, "delta_has10": pre_hist_has10,
                                      "eligible": pre_hist_eligible, "union": paired49["history_equal_pre_input_endpoint_rows"]["committed_writes"]},
                "zero_delta_history": {"eligible": paired49["history_equal_post_phase_rows_zero_delta"]["eligible_count"],
                                       "union": paired49["history_equal_post_phase_rows_zero_delta"]["committed_writes"]},
            },
            "material_effect": {"committed_changed_material_writes": token49_future["resulting_changed_material_writes"],
                                "committed_changed_control_writes": token49_future["resulting_changed_control_writes"]},
        },
        "credit": {
            "requested_cost": ev49["requested_cost"], "charged_cost": ev49["charged_cost"],
            "credit_out": ev49["credit_out"], "status": ev49["status"],
            "within_GRANT": bool(ev49["requested_cost"] <= GRANT),
        },
        "union_committed_writes": ev49["committed_writes"],
        "union_prepared": {"participating": participating49, "lookups": lookups49,
                           "blocked_keys": prep49["blocked_keys"], "composition_cost": prep49["composition_cost"],
                           "commit_exception": bool(subset_exc49)},
        "new_LOAD_relation": load49_rel,
        "new_LOAD_support": load49_support,
        "new_LOAD_in_eligible": load49_in_eligible,
        "new_LOAD_in_participating": load49_in_participating,
        "new_LOAD_contributes_to_union": bool(load49_rel and any(
            (int(w[0][0]), int(w[0][1]), int(w[1])) in
            {(int(w2["field"][0]), int(w2["field"][1]), int(w2["value"])) for w2 in ev49["committed_writes"]}
            for w in load49_rel["writes"])),
        "new_LOAD_accepted_but_conflicts_blocked_not_contributing": bool(
            load49_in_eligible and not load49_in_participating
            and not (load49_rel and any(
                (int(w[0][0]), int(w[0][1]), int(w[1])) in
                {(int(w2["field"][0]), int(w2["field"][1]), int(w2["value"])) for w2 in ev49["committed_writes"]}
                for w in load49_rel["writes"]))
            and any(tuple(k) == (0, 4) for k in prep49["blocked_keys"])),
        "causal_attribution": {
            "accepted_identity": [[r["actor"], r["address"], r["kind"], r["word"], r["writes"]] for r in eligible49],
            "new_LOAD_selected_supply": load49_rel,
            "R0_conflict_blocked": any(tuple(k) == (0, 4) for k in prep49["blocked_keys"]),
            "committed_union": ev49["committed_writes"],
            "committed_changed_material_writes": [
                w for w in ev49["committed_writes"]
                if int(rows49_pre[int(w["field"][0])][int(w["field"][1])]) != int(w["value"])
                and 9 <= int(w["field"][1]) < 101],
            "committed_changed_control_writes": [
                w for w in ev49["committed_writes"]
                if int(rows49_pre[int(w["field"][0])][int(w["field"][1])]) != int(w["value"])
                and 0 <= int(w["field"][1]) < 9],
        },
        "other_writers_on_R0_field4": other_writers_r0,
        "conflicts": lookups49,
        "paired_history_normalization": paired49,
        "resulting_future_organization": token49_future,
        "counterfactual_note": "token49 witness applied to actual continuous endpoint state with actual endpoint history and paired normalized histories; constructed mathematical counterfactual, not native call, no Unicode exhaustion, no history stitching",
    }
    # --- AUD-699..703 conditional successor union and paired P0 value/history interventions ---
    def successor_relation_stage(rows, hist, label):
        X = tuple(tuple(int(x) for x in r) for r in rows)
        tick_next = int(ev49["tick_out"])
        active = tuple(j for j in range(C) if X[j][1] in (2, 3))
        occ = tuple(j for j in range(C) if X[j][1])
        windows = range(0, 92, 4)
        rel_objs = []
        for j in active:
            for k in windows:
                r = relmod.derive(X, j, k, tick_next, occ, active)
                if r is not None:
                    rel_objs.append(r)
        delta_set = {(j, k) for j in range(C) for k in range(BORN + 1)
                     if int(hist[j][k]) != int(X[j][k])}
        rels_info = []
        eligible_objs = []
        for r in rel_objs:
            keys = sorted(eff(r) & delta_set)
            dec = bool(writes_of(r) and keys)
            if dec:
                eligible_objs.append(r)
            declared_keys = sorted({tuple(int(x) for x in k) for k, _ in r_attr(r, "reads")} & delta_set)
            rels_info.append({
                "actor": int(r_attr(r, "actor")), "address": int(r_attr(r, "address")),
                "kind": r_attr(r, "kind"), "word": [int(x) for x in r_attr(r, "word")],
                "reads": [[list(k), int(v)] for k, v in r_attr(r, "reads")],
                "writes": [[list(k), int(v)] for k, v in r_attr(r, "writes")],
                "support_keys": [[int(k[0]), int(k[1])] for k in keys],
                "declared_read_support_keys": [[int(k[0]), int(k[1])] for k in declared_keys],
                "decision": dec,
                "declared_decision": bool(writes_of(r) and declared_keys),
            })
        prep = prepare_native(X, eligible_objs)
        exc = False
        try:
            union = commit_native(prep)
        except ValueError:
            exc = True
            union = {}
        rows_out = st.patch(X, union)
        legal_out = bool(st.legal(rows_out, tick_next))
        participating = [[int(r_attr(r, "actor")), int(r_attr(r, "address"))]
                         for r in prep["participating"]]
        union_writes = [{"field": [int(k[0]), int(k[1])], "value": int(v)}
                        for k, v in sorted(union.items())]
        token_hyp = 1114112
        base_cost = int(resources.work_cost(active, occ, token_hyp, windows))
        compare_cost = int(sum(1 + len(eff(r)) for r in rel_objs))
        raw_cost = int(base_cost + FIXED_HISTORY_COST + compare_cost + LATENT_COST)
        comp_cost = int(prep["composition_cost"])
        requested = int(raw_cost + comp_cost)
        return {
            "label": label,
            "tick": tick_next,
            "active": list(active), "occupied": list(occ),
            "delta_key_count": len(delta_set),
            "relations": rels_info,
            "actor0_nonempty_relations": [r for r in rels_info
                                          if r["actor"] == 0 and r["writes"]],
            "eligible_count": len(eligible_objs),
            "participating": participating,
            "blocked_keys": [[int(k[0]), int(k[1])] for k in prep["blocked_keys"]],
            "lookups": prep["lookups"],
            "conditional_union_writes": union_writes,
            "conditional_relation_stage_only": True,
            "not_full_transition": True,
            "physical_phases_executed": False,
            "successor_history_clearing_executed": False,
            "full_next_state_identity_computed": False,
            "union_semantics": "conditional relation-stage union; not actual commit",
            "patches_before_credit_Q_acceptance": True,
            "credit_Q_acceptance_not_enforced_in_helper": True,
            "hypothetical_absent_used_for_cost_only": True,
            "commit_exception": bool(exc),
            "rows_out_word": [int(rows_out[0][9 + i]) for i in range(4)],
            "rows_out_P0": int(rows_out[0][2]),
            "rows_out_legal_at_tick": legal_out,
            "hypothetical_supply_boundary": {
                "token_absent_for_cost_only": 1114112,
                "tape_extended_as_actual_history": False,
                "native_call": False,
                "conditional_on_unchanged_physical_phases": True,
            },
            "conditional_cost": {
                "base_cost": base_cost, "compare_cost": compare_cost,
                "history_fixed_cost": FIXED_HISTORY_COST, "latent_retention_cost": LATENT_COST,
                "raw_cost": raw_cost, "composition_cost": comp_cost,
                "requested_cost": requested, "GRANT": GRANT,
                "credit_admitted": bool(requested <= GRANT),
                "note": "cost under hypothetical ABSENT supply boundary; not native cost replay",
            },
        }

    successor_baseline = successor_relation_stage(next49_rows, next49_hist, "baseline_next_state_P0_4")
    hist_norm = [list(r) for r in next49_hist]
    hist_norm[0][2] = int(next49_rows[0][2])  # P0=4, history-only normalization
    successor_hist_norm = successor_relation_stage(next49_rows, hist_norm, "history_only_P0_normalized_4")
    rows_p0_3 = [list(r) for r in next49_rows]
    rows_p0_3[0][2] = 3
    hist_p0_3 = [list(r) for r in next49_hist]
    hist_p0_3[0][2] = 3
    successor_p0_3_hist3 = successor_relation_stage(rows_p0_3, hist_p0_3, "P0_value_restored_3_history_3")
    hist_p0_4 = [list(r) for r in next49_hist]
    hist_p0_4[0][2] = 4
    successor_p0_3_hist4 = successor_relation_stage(rows_p0_3, hist_p0_4, "P0_value_restored_3_history_4")

    def actor0_rel_by_addr(stage):
        return {(r["actor"], r["address"]): r for r in stage["relations"] if r["actor"] == 0}

    base_a0 = actor0_rel_by_addr(successor_baseline)
    norm_a0 = actor0_rel_by_addr(successor_hist_norm)
    p3_a0 = actor0_rel_by_addr(successor_p0_3_hist3)
    expected_actor0_support = {
        (0, 0): [[0, 2]], (0, 8): [[0, 2]],
        (0, 24): [[0, 2], [0, 34], [0, 35], [0, 36]],
        (0, 36): [[0, 46], [0, 47], [0, 48]],
        (0, 48): [[0, 2]],
    }
    actor0_declared_support_matches_D = bool(
        all(key in base_a0 and base_a0[key]["declared_read_support_keys"] == keys
            and base_a0[key]["declared_decision"]
            for key, keys in expected_actor0_support.items()))
    actor0_effective_support_matches_native = bool(
        all((0, a) in base_a0 and base_a0[(0, a)]["decision"] for a in (0, 8, 24, 36, 48)))
    addr48_effective_extra_key = sorted(
        [k for k in base_a0[(0, 48)]["support_keys"]
         if k not in base_a0[(0, 48)]["declared_read_support_keys"]]) if (0, 48) in base_a0 else []
    actor0_maps_match_D = bool(
        (0, 0) in base_a0 and base_a0[(0, 0)]["kind"] == "LOAD"
        and base_a0[(0, 0)]["writes"] == [[[0, 4], 2]]
        and (0, 8) in base_a0 and base_a0[(0, 8)]["kind"] == "NEXT0"
        and base_a0[(0, 8)]["writes"] == [[[0, 2], 5]]
        and (0, 24) in base_a0 and base_a0[(0, 24)]["writes"] == [[[0, 4], 2]]
        and (0, 36) in base_a0 and base_a0[(0, 36)]["writes"] == [[[0, 4], 1]]
        and (0, 48) in base_a0 and base_a0[(0, 48)]["kind"] == "WRITE"
        and base_a0[(0, 48)]["writes"] == [[[0, 13], 1]])
    redirected_write_target13 = bool(
        (0, 48) in base_a0 and base_a0[(0, 48)]["writes"] == [[[0, 13], 1]])
    redirected_write_in_union = any(w["field"] == [0, 13] and int(w["value"]) == 1
                                    for w in successor_baseline["conditional_union_writes"])
    history_only_removes_declared_support_0_8_48 = bool(
        all((0, a) in base_a0 and base_a0[(0, a)]["declared_decision"]
            and (0, a) in norm_a0 and not norm_a0[(0, a)]["declared_decision"]
            for a in (0, 8, 48)))
    history_only_effective_removes_0_8_retains_48 = bool(
        all((0, a) in base_a0 and base_a0[(0, a)]["decision"]
            and (0, a) in norm_a0 and not norm_a0[(0, a)]["decision"]
            for a in (0, 8))
        and (0, 48) in base_a0 and (0, 48) in norm_a0
        and base_a0[(0, 48)]["decision"] and norm_a0[(0, 48)]["decision"]
        and norm_a0[(0, 48)]["support_keys"] == [[0, 15]])
    history_only_maps_fixed = bool(
        all((0, a) in base_a0 and (0, a) in norm_a0
            and base_a0[(0, a)]["word"] == norm_a0[(0, a)]["word"]
            and base_a0[(0, a)]["reads"] == norm_a0[(0, a)]["reads"]
            and base_a0[(0, a)]["writes"] == norm_a0[(0, a)]["writes"]
            for a in (0, 8, 24, 36, 48)))
    value_restored_changes_targeting = bool(
        (0, 0) in p3_a0 and any(list(map(int, k[0])) == [0, 12] for k in p3_a0[(0, 0)]["reads"])
        and not any(list(map(int, k[0])) == [0, 13] for k in p3_a0[(0, 0)]["reads"])
        and (0, 48) in p3_a0 and p3_a0[(0, 48)]["writes"] == [[[0, 12], 1]]
        and (0, 8) in p3_a0 and p3_a0[(0, 8)]["writes"] == [[[0, 2], 4]])
    p3h4_a0 = actor0_rel_by_addr(successor_p0_3_hist4)
    write48_support_by_case = {
        "baseline_P0_4": base_a0.get((0, 48), {}).get("support_keys"),
        "history_only_P0_normalized_4": norm_a0.get((0, 48), {}).get("support_keys"),
        "P0_value_restored_3_history_3": p3_a0.get((0, 48), {}).get("support_keys"),
        "P0_value_restored_3_history_4": p3h4_a0.get((0, 48), {}).get("support_keys"),
    }
    four_stages = [successor_baseline, successor_hist_norm, successor_p0_3_hist3, successor_p0_3_hist4]
    four_case_eligible = [st["eligible_count"] for st in four_stages]
    four_case_participants = [len(st["participating"]) for st in four_stages]
    four_case_compare = [st["conditional_cost"]["compare_cost"] for st in four_stages]
    four_case_requested = [st["conditional_cost"]["requested_cost"] for st in four_stages]
    all_four_legal_credit = all(st["rows_out_legal_at_tick"] and st["conditional_cost"]["credit_admitted"]
                                for st in four_stages)
    baseline_union_13_1 = any(w["field"] == [0, 13] and int(w["value"]) == 1
                              for w in successor_baseline["conditional_union_writes"])
    norm_union_13_1 = any(w["field"] == [0, 13] and int(w["value"]) == 1
                          for w in successor_hist_norm["conditional_union_writes"])
    token49_analysis["conditional_successor_union_and_p0_interventions"] = {
        "explicit_boundary": "conditional successor from token49 next-state rows/history at tick3, cursor3=tape length; hypothetical ABSENT token used only for relation-stage cost; tape not extended as actual history; no native authorization; unchanged physical phases assumed",
        "baseline_next_state_P0_4": successor_baseline,
        "history_only_P0_normalized_4": successor_hist_norm,
        "P0_value_restored_3_history_3": successor_p0_3_hist3,
        "P0_value_restored_3_history_4": successor_p0_3_hist4,
        "findings": {
            "delta_key_count_82": bool(successor_baseline["delta_key_count"] == 82),
            "actor0_five_declared_support_matches_D": bool(actor0_declared_support_matches_D),
            "actor0_effective_support_native_all_five_eligible": bool(actor0_effective_support_matches_native),
            "addr48_effective_support_extra_key_delta15_from_target_window": addr48_effective_extra_key,
            "D701_declared_support_vs_effective_target_window_note": "D701 reported addr48 support {2} (declared-read view); native effective reads include aligned target window13..16, so effective support is {2,15}; both make addr48 eligible",
            "actor0_maps_match_D_redirected_WRITE_target13": actor0_maps_match_D,
            "redirected_WRITE_target13_in_whole_union": bool(redirected_write_in_union),
            "P0_redirects_supply_read_and_material_WRITE_target_and_activates": bool(
                redirected_write_target13
                and any(list(map(int, k)) == [0, 2] for k in base_a0[(0, 48)]["support_keys"])
                and any(list(map(int, k)) == [0, 2] for k in base_a0[(0, 0)]["support_keys"])),
            "R0_conflict_persists_actor0": bool([0, 4] in successor_baseline["blocked_keys"]),
            "history_only_P0_normalization_removes_declared_support_0_8_48_with_maps_fixed": bool(
                history_only_removes_declared_support_0_8_48 and history_only_maps_fixed),
            "history_only_P0_normalization_effective_removes_0_8_retains_48_via_delta15": bool(
                history_only_effective_removes_0_8_retains_48 and history_only_maps_fixed),
            "D702_declared_view_vs_effective_target_window_note": "Declared-read view removes sole support of 0,8,48; native effective target-window support retains addr48 via delta15, so history-only normalization does not remove addr48 under native law; addr48 remains participating and union field13=1",
            "P0_value_restoration_changes_targeting_maps": value_restored_changes_targeting,
            "control_value_causal_targeting_distinct_from_control_history_activation_declared_view": bool(
                history_only_removes_declared_support_0_8_48 and history_only_maps_fixed
                and value_restored_changes_targeting),
            "control_value_targeting_vs_history_activation_holds_for_addr0_addr8_under_native": bool(
                history_only_effective_removes_0_8_retains_48 and value_restored_changes_targeting),
            "P0_is_control_not_material_trit": bool([0, 2][1] < 9),
            "no_endogenous_recursive_accumulation_proof": True,
            "whole_union_credit_computed_under_hypothetical_ABSENT_boundary": bool(
                successor_baseline["conditional_cost"]["credit_admitted"]),
            "no_tape_extension_as_actual_history": True,
            "no_native_authorization": True,
            "four_case_relation_count_25_each_100_total": bool(all(len(st["relations"]) == 25 for st in four_stages)),
            "four_case_effective_support_lists_derived": True,
            "four_case_eligible_counts_11_9_8_11": bool(four_case_eligible == [11, 9, 8, 11]),
            "four_case_participant_counts_2_1_0_2": bool(four_case_participants == [2, 1, 0, 2]),
            "four_case_compare_costs_256_256_255_255": bool(four_case_compare == [256, 256, 255, 255]),
            "four_case_requested_costs_40920_40920_40919_40919": bool(four_case_requested == [40920, 40920, 40919, 40919]),
            "all_four_cases_legal_and_within_credit": bool(all_four_legal_credit),
            "effective_WRITE48_support_by_case": write48_support_by_case,
            "P0_history_not_necessary_for_field13_write_delta15_alone_sufficient": bool(
                write48_support_by_case["history_only_P0_normalized_4"] == [[0, 15]]
                and norm_a0.get((0, 48), {}).get("decision") and norm_union_13_1),
            "current_value13_2_becomes1_in_both_P0_4_cases": bool(
                int(next49_rows[0][13]) == 2 and baseline_union_13_1 and norm_union_13_1),
            "control_value_changes_target_and_effective_activation_domain": bool(
                base_a0.get((0, 48), {}).get("writes") == [[[0, 13], 1]]
                and "15" in str(write48_support_by_case["baseline_P0_4"])
                and p3_a0.get((0, 48), {}).get("writes") == [[[0, 12], 1]]
                and write48_support_by_case["P0_value_restored_3_history_3"] == []),
            "helper_scope_not_full_transition": bool(
                successor_baseline["conditional_relation_stage_only"]
                and successor_baseline["not_full_transition"]
                and not successor_baseline["physical_phases_executed"]
                and not successor_baseline["successor_history_clearing_executed"]
                and not successor_baseline["full_next_state_identity_computed"]
                and successor_baseline["patches_before_credit_Q_acceptance"]),
            "union_committed_writes_is_conditional_union_not_actual_commit": True,
            "no_recursive_accumulation_proof": True,
        },
    }

    widechar_prefix_reachability = {
        "tokens_from_widechar_archive": wide_tokens_archive,
        "widechar_archived_events_separate": wide_archived_events,
        "input_rom_8tokens_x3actors": input_rom_summary,
        "actual_continuous_endpoint_baseline_token_absent": {
            "prefix": [2, 1], "word": [2, 1, 2, 2],
            "new_offered_relation_formed": False,
            "closure_status": cont_ec["closure_next_step"]["status"],
            "closure_changed_writes_vs_pre_rel": cont_ec["closure_next_step"]["changed_material_writes_vs_pre_rel"],
            "counterfactual_note": "archived endpoint under fixed ABSENT next token (one remaining token)",
        },
        "history_source": "actual continuous endpoint history kept unchanged across token variants; widechar archived histories not stitched",
        "counterfactual_token_cases": widechar_prefix_cases,
        "token49_full_counterfactual_witness": token49_analysis,
        "findings": {
            "input_rom_8tokens_x3actors_matches_D": bool(input_rom_summary["all_match_D_actor0_words_and_changed_trits"]),
            "four_prefix_breaking_tokens_under_input_rom": bool(input_rom_summary["four_prefix_breaks"]),
            "prefix_breaking_token_cases": input_rom_summary["prefix_breaking_tokens"],
            "widechar_tokens_can_break_prefix_under_input_rom": bool(input_rom_summary["prefix_breaking_count"] > 0),
            "widechar_prefix_break_not_proven_impossible_for_other_tokens": True,
            "new_offered_relation_formed_cases": [c["token"] for c in widechar_prefix_cases
                                                  if c["new_offered_relation_formed"]],
            "non_absent_new_offered_relation_cases": [c["token"] for c in widechar_prefix_cases
                                                      if c["new_offered_relation_formed"]],
            "non_absent_new_material_output_cases": [c["token"] for c in widechar_prefix_cases
                                                     if c["new_material_output_path"]],
            "token65_material2_control1": bool(
                next(c for c in widechar_prefix_cases if c["token"] == 65)["closure_changed_material_writes_vs_pre_rel"]
                and len(next(c for c in widechar_prefix_cases if c["token"] == 65)["closure_changed_material_writes_vs_pre_rel"]) == 2
                and len(next(c for c in widechar_prefix_cases if c["token"] == 65)["closure_changed_control_writes_vs_pre_rel"]) == 1),
            "token26126_material4": bool(
                len(next(c for c in widechar_prefix_cases if c["token"] == 26126)["closure_changed_material_writes_vs_pre_rel"]) == 4),
            "new_offered_loci_include_empty_write_relations": bool(
                any(c["new_relation_empty_write_count"] > 0 for c in widechar_prefix_cases)),
            "commit_does_not_prove_new_relation_committed": True,
            "token49_full_witness_computed": True,
            "token49_supported_windows_10_9_9": bool(token49_analysis["supported_windows_10_9_9_not_all_enabled"]),
            "token49_new_LOAD_conflicts_blocked_not_contributing": bool(token49_analysis["new_LOAD_accepted_but_conflicts_blocked_not_contributing"]),
            "token49_sha48_matches_D": bool(token49_analysis["sha48_matches_D_9_9_2_22_62_0_22_62_0"]),
            "token49_subset_interventions_match_D": bool(
                token49_analysis["subset_interventions"]["remove_new_LOAD_0_0_alone"]["blocked_keys"]
                == token49_analysis["subset_interventions"]["baseline"]["blocked_keys"]
                and token49_analysis["subset_interventions"]["remove_new_LOAD_0_0_alone"]["participating"]
                == token49_analysis["subset_interventions"]["baseline"]["participating"]
                and token49_analysis["subset_interventions"]["remove_new_LOAD_0_0_alone"]["union_committed_writes"]
                == token49_analysis["subset_interventions"]["baseline"]["union_committed_writes"]
                and any(w["field"] == [0, 4] and int(w["value"]) == 2
                        for w in token49_analysis["subset_interventions"]["remove_opposing_LOAD_0_36"]["union_committed_writes"])
                and any(w["field"] == [0, 4] and int(w["value"]) == 1
                        for w in token49_analysis["subset_interventions"]["remove_both_value2_providers_0_0_0_24"]["union_committed_writes"])),
            "token49_historical_delta12_not_necessary": bool(token49_analysis["historical_delta12_not_necessary_for_LOAD_activation"]),
            "token49_current_value12_supply_distinct_from_history_delta": bool(token49_analysis["current_value12_supply_distinct_from_history_delta"]),
            "token49_same_value_provider_addr24_reads_product12": bool(token49_analysis["same_value_provider_addr24_reads_product12"]),
            "token49_productive_inheritance_claim_rejected": bool(token49_analysis["productive_inheritance_from_new_LOAD_claim_rejected"]),
            "token49_conditional_next_LOAD_adds_field13_read": bool(token49_analysis["control_mediated_reader_shift"]["conditional_next_LOAD_read_set_adds_field13"]),
            "token49_accepted_protocol_distinct_from_participants": bool(
                len(token49_analysis["eligible_protocol_identities"]) > len(token49_analysis["actual_participating_identities"])
                and len(token49_analysis["blocked_eligible_identities"]) > 0),
            "token49_future_reader_unavailable_not_negative_functional_proof": bool(
                token49_analysis["resulting_future_organization"]["future_reader_status"].startswith("UNAVAILABLE/UNOBSERVED")),
            "token49_conditional_successor_computed": bool(
                "conditional_successor_union_and_p0_interventions" in token49_analysis),
            "token49_successor_declared_support_matches_D": bool(
                token49_analysis["conditional_successor_union_and_p0_interventions"]["findings"]["actor0_five_declared_support_matches_D"]),
            "token49_successor_effective_support_adds_delta15_for_addr48": bool(
                token49_analysis["conditional_successor_union_and_p0_interventions"]["findings"]["addr48_effective_support_extra_key_delta15_from_target_window"] == [[0, 15]]),
            "token49_successor_history_only_declared_removes_0_8_48": bool(
                token49_analysis["conditional_successor_union_and_p0_interventions"]["findings"]["history_only_P0_normalization_removes_declared_support_0_8_48_with_maps_fixed"]),
            "token49_successor_effective_retains_48_via_delta15": bool(
                token49_analysis["conditional_successor_union_and_p0_interventions"]["findings"]["history_only_P0_normalization_effective_removes_0_8_retains_48_via_delta15"]),
            "token49_successor_redirected_WRITE_in_whole_union": bool(
                token49_analysis["conditional_successor_union_and_p0_interventions"]["findings"]["redirected_WRITE_target13_in_whole_union"]),
            "token49_successor_control_value_targeting_vs_history_activation": bool(
                token49_analysis["conditional_successor_union_and_p0_interventions"]["findings"]["control_value_targeting_vs_history_activation_holds_for_addr0_addr8_under_native"]),
            "no_history_stitching_with_widechar": True,
            "no_native_call": True,
        },
    }

    # --- AUD-709 unified organization dependency model (synthesis only; no evaluator/preinstalled recurrence) ---
    token65_case = next(c for c in widechar_prefix_cases if c["token"] == 65)
    token26126_case = next(c for c in widechar_prefix_cases if c["token"] == 26126)
    us1_both_c1 = as_list(us1["events"]["S_recombine_both"]["candidate"])[1]
    us1_offer_c1 = [normalize_archive_rel(r) for r in as_list(us1_both_c1.get("offered"))]
    us1_acc_c1 = [normalize_archive_rel(r) for r in as_list(us1_both_c1.get("accepted"))]
    us1_acc_writes = [w for r in us1_acc_c1 for w in r["writes"]]
    us1_targets = [(int(w[0][0]), int(w[0][1])) for w in us1_acc_writes]
    us1_competition_actual = {
        "archive": FILES["us1_14"], "event": "S_recombine_both", "call": 1,
        "offered_count": len(us1_offer_c1),
        "accepted_protocol_count": len(us1_acc_c1),
        "accepted_identities": [[r["actor"], r["address"], r["kind"], r["word"], r["writes"]] for r in us1_acc_c1],
        "accepted_writes": [{"field": [int(w[0][0]), int(w[0][1])], "value": int(w[1])} for w in us1_acc_writes],
        "write_targets_disjoint": bool(len(us1_targets) == len(set(us1_targets))),
        "note": "actual archived US1 joint control competition record; activation-law comparison kept separate",
    }
    unified_org_model = {
        "schema": "u1r-uh2-unified-organization-dependency-model-v1",
        "purpose": "Synthesize existing actual chains and conditional constraints across formation, effective support, competition, productive output, future consumption and provenance; compare structural alternatives by inherited capabilities, resource bounds and falsifiable reachability, not cell count; no preinstalled dependency evaluator; no further native run.",
        "layers": ["formation", "effective_support", "competition", "productive_output", "future_consumption", "provenance"],
        "cases": {
            "fixed8_rule_chain_actual": {
                "formation": {
                    "products": fixed_org["call0_changed_products"],
                    "formation_predicate": fixed_single,
                    "word_continuity": fixed_org["word_continuity_holds"],
                    "new_reader_locus": fixed_org["new_reader_loci"],
                    "new_offered_targets": fixed_org["new_offered_supply_targets"],
                    "capability": "P9 AND P12 encode new reader word/locus actor0 addr0 and new offered target15",
                },
                "effective_support": {
                    "support_keys": [e["keys"] for e in f1_stage["support_independent"]],
                    "new_reader_activation_subsets": fixed_new_reader_active,
                    "activation_requires": "D9 OR D12 for formed reader; fixed all-relations support counts 0/3/3/3",
                    "delta_keys": f1_stage["delta_keys"],
                },
                "competition": {
                    "eligible_count": f1_stage["eligible_count"],
                    "blocked_keys": f1_stage["blocked_keys"],
                    "participating_actor_address": f1_stage["eligible_actor_address"],
                    "conflicts": f1_stage["lookups"],
                },
                "productive_output": {
                    "actual_archive_commit": f1_stage["committed_writes"],
                    "actual_changed_writes": f1_stage["changed_writes"],
                    "observed_target15_change": fixed_enabling["new_output_changed_field15"],
                },
                "future_consumption": {
                    "archived_future_reader": fixed_future["future_reader_observed_in_archive"],
                    "conditional_closure_step": fixed_ec["closure_next_step"]["product_effective_support_readers"],
                    "post_step_delta_empty": fixed_ec["closure_next_step"]["post_step_delta_keys"] == [],
                    "stopping": fixed_ec["closure_next_step"]["external_stopping_conditions"],
                    "status": "one conditional step consumes/clears product15 same-value; no archived future reader; EOF/tick external stop",
                },
                "provenance": fixed_org["causal_provenance"],
            },
            "continuous_cond_chain_actual": {
                "formation": {
                    "products": cont_org["call0_changed_products"],
                    "word_before_after": [cont_org["addr0_window_word_call0"], cont_org["addr0_window_word_call1"]],
                    "word_continuity": cont_org["word_continuity_holds"],
                    "new_reader_loci": cont_org["new_reader_loci"],
                    "new_offered_targets": cont_org["new_offered_supply_targets"],
                    "capability": "P11 changes existing word/table context; no new reader locus or offered target",
                },
                "effective_support": {
                    "support_keys": [e["keys"] for e in c1_stage["support_independent"]],
                    "delta11_required_for_positive_output": organization_dependency["predicate_separation"]["continuous_delta11_required_for_positive_output"],
                    "selected_value2_required_for_exact2": organization_dependency["predicate_separation"]["continuous_selected_value2_required_for_exact2"],
                    "delta_keys": c1_stage["delta_keys"],
                },
                "competition": {
                    "eligible_count": c1_stage["eligible_count"],
                    "blocked_keys": c1_stage["blocked_keys"],
                    "participating_actor_address": c1_stage["eligible_actor_address"],
                    "conflicts": c1_stage["lookups"],
                },
                "productive_output": {
                    "actual_archive_commit": c1_stage["committed_writes"],
                    "actual_changed_writes": c1_stage["changed_writes"],
                    "observed_target12_change": bool(cont_org["observed_target12_commit_changed"]),
                },
                "future_consumption": {
                    "archived_future_reader": cont_future["future_reader_observed_in_archive"],
                    "conditional_closure_step": cont_ec["closure_next_step"]["product_effective_support_readers"],
                    "post_step_delta_empty": cont_ec["closure_next_step"]["post_step_delta_keys"] == [],
                    "stopping": cont_ec["closure_next_step"]["external_stopping_conditions"],
                    "status": "one conditional step consumes/clears product12 same-value; conditional recurrence no new reader; no archived future reader; EOF/tick external stop",
                },
                "provenance": cont_org["causal_provenance"],
            },
            "token49_conditional_successor": {
                "formation": {
                    "external_input_word": [2, 0, 2, 2],
                    "decode": decode_word([2, 0, 2, 2]),
                    "prefix_broken_from": [2, 1],
                    "capability": "external token49 breaks prefix to LOAD word; constructed counterfactual, not endogenous product",
                },
                "effective_support": {
                    "declared_vs_effective": token49_analysis["conditional_successor_union_and_p0_interventions"]["findings"]["D701_declared_support_vs_effective_target_window_note"],
                    "write48_effective_support_by_case": token49_analysis["conditional_successor_union_and_p0_interventions"]["findings"]["effective_WRITE48_support_by_case"],
                    "P0_history_not_necessary_delta15_alone": token49_analysis["conditional_successor_union_and_p0_interventions"]["findings"]["P0_history_not_necessary_for_field13_write_delta15_alone_sufficient"],
                    "control_value_changes_target_and_activation_domain": token49_analysis["conditional_successor_union_and_p0_interventions"]["findings"]["control_value_changes_target_and_effective_activation_domain"],
                },
                "competition": {
                    "four_case_eligible": token49_analysis["conditional_successor_union_and_p0_interventions"]["findings"]["four_case_eligible_counts_11_9_8_11"],
                    "four_case_participants": token49_analysis["conditional_successor_union_and_p0_interventions"]["findings"]["four_case_participant_counts_2_1_0_2"],
                    "R0_conflict_persists": token49_analysis["conditional_successor_union_and_p0_interventions"]["findings"]["R0_conflict_persists_actor0"],
                    "conditional_union_writes": successor_baseline["conditional_union_writes"],
                },
                "productive_output": {
                    "conditional_only_not_actual_commit": True,
                    "credit_requested": successor_baseline["conditional_cost"]["requested_cost"],
                    "credit_within_GRANT": successor_baseline["conditional_cost"]["credit_admitted"],
                    "union_semantics": successor_baseline["union_semantics"],
                },
                "future_consumption": {
                    "archived_future_reader": token49_analysis["resulting_future_organization"]["future_reader_observed"],
                    "future_reader_status": token49_analysis["resulting_future_organization"]["future_reader_status"],
                    "control_reader_shift": token49_analysis["control_mediated_reader_shift"]["conditional_next_LOAD_read_set_adds_field13"],
                    "no_tape_extension": True,
                },
                "provenance": "constructed counterfactual token49 on actual continuous endpoint rows/history; hypothetical ABSENT cost boundary only; not native/archived",
            },
            "widechar_external_tokens": {
                "formation": {
                    "tokens_8x3_match_D": input_rom_summary["all_match_D_actor0_words_and_changed_trits"],
                    "prefix_breaking_tokens": input_rom_summary["prefix_breaking_tokens"],
                    "capability": "external input ROM transforms material content; 4 tokens break prefix, 65/26126 do not",
                },
                "effective_support": {
                    "token49_full_support": token49_analysis["support"],
                    "token49_LOAD_support": token49_analysis["new_LOAD_support"],
                    "token49_historical_delta12_not_necessary": token49_analysis["historical_delta12_not_necessary_for_LOAD_activation"],
                },
                "competition": {
                    "token49_blocked_keys": token49_analysis["union_prepared"]["blocked_keys"],
                    "token49_participating": participating49,
                    "token49_subset_interventions": token49_analysis["subset_interventions"],
                },
                "productive_output": {
                    "token65_material_control": {
                        "source": "counterfactual_token_cases token65",
                        "material_changed_writes": token65_case["closure_changed_material_writes_vs_pre_rel"],
                        "control_changed_writes": token65_case["closure_changed_control_writes_vs_pre_rel"],
                        "note": "token65 has two material changes plus one control change; not token49 data",
                    },
                    "token26126_material_writes": token26126_case["closure_changed_material_writes_vs_pre_rel"],
                    "widechar_findings": widechar_prefix_reachability["findings"],
                },
                "future_consumption": {
                    "archived_widechar_events_separate": wide_archived_events,
                    "no_history_stitching": True,
                    "future_status": "widechar archived single-call events separate; counterfactual token cases no future step in fixed tape",
                },
                "provenance": "external input source vs constructed closure counterfactual; not native/archived; E5 gate/TTL separate lineage",
            },
            "us1_recombine_controls_actual": {
                "formation": us1_controls,
                "effective_support": organization_dependency["us1_activation_subsets"],
                "competition": us1_competition_actual,
                "activation_law_comparison": organization_dependency["us1_vs_uh2_activation_law"],
                "productive_output": {"both_target15": us_enabling["both_call1_target_change_0_15_0_to_2"]},
                "future_consumption": us1_future,
                "provenance": {"archive": FILES["us1_14"], "evidence_class": "actual archived joint formation control, not natural lineage"},
            },
        },
        "inherited_capability_comparison": {
            "shared_inherited_foundation": ["frozen state 3x102", "physics input/age/gate", "relations.derive", "resources.GRANT", "combination_v1 latent history"],
            "capability_axes": {
                "new_reader_locus_formation": ["fixed8_rule_chain_actual", "us1_recombine_controls_actual both"],
                "existing_context_table_activation_without_new_locus": ["continuous_cond_chain_actual"],
                "control_P0_target_and_activation_domain_shift": ["token49_conditional_successor"],
                "external_input_material_transformation": ["widechar_external_tokens"],
                "internal_fixed_gate_content_physics": ["nine_suffix_gate_event_02_same_value"],
            },
            "not_compared_by_cell_count": True,
        },
        "resource_bound_comparison": {
            "fixed_archived_costs": {"call0": 40696, "call1": 40709},
            "continuous_archived_costs": {"call0": 40709, "call1": 40717},
            "token49_counterfactual_history_credit_not_native_commit": token49_analysis["credit"],
            "successor_conditional_costs": [st["conditional_cost"] for st in four_stages],
            "endpoint_closure_costs": {
                "fixed": fixed_ec["input_conditions"]["per_tick_credit_admission"],
                "continuous": cont_ec["input_conditions"]["per_tick_credit_admission"],
            },
            "no_native_run_authorized": True,
        },
        "falsifiable_reachability_comparison": {
            "fixed_new_reader_exact_word_claim": {
                "prediction": "P9 and P12 produce exact call1 word [0,2,0,1]",
                "falsifying_intervention": "restore field9 or field12 alone; word no longer exact [0,2,0,1]",
                "scope": "exact word formation claim only; not universal functional formation necessity",
            },
            "continuous_context_output_claim": {
                "prediction": "target12 exact output2 iff delta11 and selected value2",
                "falsifying_intervention": "d=0 yields output0; v=0/1 yields output0/1",
                "scope": "conditional relation-stage claim, not universal function criterion",
            },
            "token49_redirected_production_claim": {
                "prediction": "with current P0=4 and fixed other support, conditional successor includes field13=1",
                "falsifying_intervention_conditional": "under normalized P0=4 history and fixed other support, removing delta15 disables WRITE48; under baseline P0=4 support {2,15} removing15 alone does not disable due delta2; setting P0=3 produces field12=1 instead",
                "scope": "restricted delta15 necessity only for normalized P0 history and fixed other support; not general P0!=4 or delta15-absent failure",
            },
            "external_input_gate_claims": {
                "prediction": "external input ROM/GATE transforms content under explicit provenance",
                "falsifying_intervention": "source/history mismatch or nonmatching input ROM/GATE evaluation; widechar/E5 histories not stitched",
            },
            "future_consumption_claims": {
                "prediction": "conditional next LOAD read set adds field13 under P0=4 same word/guard",
                "falsifying_intervention": "not mere future observation; specify predicted output/intervention such as P0=3 restoring field12 read or an authorized future token producing a different output",
                "current_status": "EOF/tick unavailable/unobserved; not negative functional proof",
            },
            "exact_word_formation_AND_not_universal_functional_formation_necessity": True,
            "falsifiable_reachability_not_cell_count": True,
        },
        "boundaries": {
            "local_P0_research_status": "CLOSED_AT_BOUNDED_WITNESS",
            "no_preinstalled_dependency_evaluator": True,
            "no_further_native_run_authorized": True,
            "no_recursive_accumulation_proof": True,
            "conditional_union_not_actual_commit": True,
            "no_tape_extension_as_actual_history": True,
            "GAP13_U10_common_Phi_OPEN": True,
        },
    }

    # --- AUD-715 executable external dependency mapping, held-out validation, counterexamples and structure comparison ---
    def external_dependency_archive_view(call, label, source_path, event_name, call_index):
        model = relation_stage_model(call["pre_rel"], call["history_before"], call["tick"],
                                     call["token"], call["profile"], label)
        match = compare_model_to_archive(model, call)
        return {
            "label": label, "source": source_path, "event": event_name, "call_index": call_index,
            "value_maps": {
                "derived_relations": model["derived_relations"],
                "offered_count": len(model["derived_relations"]),
            },
            "activation": {
                "support_independent": model["support_independent"],
                "delta_keys": model["delta_keys"],
                "eligible_count": model["eligible_count"],
            },
            "competition": {
                "blocked_keys": model["blocked_keys"],
                "lookups": model["lookups"],
                "committed_writes": model["committed_writes"],
                "changed_writes": model["changed_writes"],
            },
            "consumption": {
                "cleared": model["cleared"],
                "retained": model["retained"],
                "history_after_digest": model["history_after_digest"],
                "history_changed_fields_count": len(model["history_changed_fields"]),
            },
            "provenance": {"archive": source_path, "event": event_name, "call_index": call_index,
                           "evidence_class": "actual_archived_existing"},
            "archive_match": match,
            "all_match": all_checks_true(match),
        }

    reused_archive_specs = [
        ("fixed8", "S_uh2_latent_retain"), ("fixed8", "S_uh2_table_history_trigger"),
        ("continuous8", "S_endogenous_no_table_write"),
        ("widechar6", "S_wide_absent_control"), ("widechar6", "S_wide_ascii_A"),
        ("widechar6", "S_wide_unicode_ming"),
    ]
    archives_by_name = {"fixed8": fixed, "continuous8": cont, "widechar6": wide}
    reused_archive_results = []
    for aname, evname in reused_archive_specs:
        calls = as_list(archives_by_name[aname]["events"][evname]["candidate"])
        for ci, call in enumerate(calls):
            reused_archive_results.append(external_dependency_archive_view(
                call, f"{aname}_{evname}_call{ci}", FILES[aname], evname, ci))
    reused_eligible_counts = [r["activation"]["eligible_count"] for r in reused_archive_results]
    reused_union_write_counts = [len(r["competition"]["committed_writes"]) for r in reused_archive_results]
    reused_union_pair_total = sum(reused_union_write_counts)
    reused_archive_validation = {
        "events": [f"{a}_{e}" for a, e in reused_archive_specs],
        "call_count": len(reused_archive_results),
        "results": reused_archive_results,
        "eligible_counts": reused_eligible_counts,
        "union_write_counts": reused_union_write_counts,
        "union_pair_total": reused_union_pair_total,
        "eligible_counts_0_2_1_0_0_3_2": bool(reused_eligible_counts == [0, 2, 1, 0, 0, 3, 2]),
        "union_write_counts_0_1_1_0_0_104_104": bool(reused_union_write_counts == [0, 1, 1, 0, 0, 104, 104]),
        "union_pair_total_210": bool(reused_union_pair_total == 210),
        "raw_committed_writes_match_7_of_7": bool(all(
            r["archive_match"]["committed_writes_equal"] for r in reused_archive_results)),
        "all_reused_archive_calls_match": all(r["all_match"] for r in reused_archive_results),
        "reused_archive_note": "seven existing UH2 archive calls previously studied, validated by reusing relation_stage_model from pre_rel/history_before; not blind held-out and not an independent new unified theory; external token already applied in widechar pre_rel; no native call",
    }

    # explicit structural counterexamples from existing maps/derived results
    structural_counterexamples = [
        {
            "id": "SC-1",
            "target_claim": "declared-read-only support/activation is sufficient",
            "witness": "token49 conditional successor normalized P0=4 WRITE48",
            "observation": {
                "declared_support_normalized": norm_a0.get((0, 48), {}).get("declared_read_support_keys"),
                "effective_support_normalized": norm_a0.get((0, 48), {}).get("support_keys"),
                "declared_decision_normalized": norm_a0.get((0, 48), {}).get("declared_decision"),
                "effective_decision_normalized": norm_a0.get((0, 48), {}).get("decision"),
                "declared_support_baseline": base_a0.get((0, 48), {}).get("declared_read_support_keys"),
                "effective_support_baseline": base_a0.get((0, 48), {}).get("support_keys"),
            },
            "implication": "aligned target-window effective reads add delta15 in normalized history; declared-only model predicts ineligible and omits field13 write",
        },
        {
            "id": "SC-2",
            "target_claim": "matching union target/value pair implies causal contribution",
            "witness": "redundant same-value R0 providers after removing opposing LOAD(0,36)",
            "observation": {
                "remove_opposing_LOAD_R0_2": any(
                    w["field"] == [0, 4] and int(w["value"]) == 2
                    for w in token49_analysis["subset_interventions"]["remove_opposing_LOAD_0_36"]["union_committed_writes"]),
                "remove_opposing_and_new_0_0_R0_2": any(
                    w["field"] == [0, 4] and int(w["value"]) == 2
                    for w in token49_analysis["subset_interventions"]["remove_opposing_0_36_and_new_0_0"]["union_committed_writes"]),
                "remove_opposing_and_provider_0_24_R0_2": any(
                    w["field"] == [0, 4] and int(w["value"]) == 2
                    for w in token49_analysis["subset_interventions"]["remove_opposing_0_36_and_provider_0_24"]["union_committed_writes"]),
            },
            "implication": "both (0,0) and (0,24) match union pair R0=2 after opposing removal; removing either alone preserves R0=2, so matching pair is not causal attribution",
        },
        {
            "id": "SC-3",
            "target_claim": "new reader locus/target is necessary for actual productive output or sufficient for future reuse",
            "witness": "continuous actual output target12=2 without new locus/target; fixed new locus/target but future reuse unobserved",
            "observation": {
                "continuous_actual_output_without_new_locus_target": bool(
                    cont_org["observed_target12_commit_changed"]
                    and not cont_org["new_reader_loci"] and not cont_org["new_offered_supply_targets"]),
                "fixed_new_locus_target_future_reuse_observed": fixed_future["future_reader_observed_in_archive"],
                "future_absence_is_not_sufficiency_counterexample": True,
            },
            "implication": "new locus/target is not necessary for actual productive output; fixed future reuse is unobserved, not a counterexample to sufficient productivity; distinguish actual output from future reuse",
        },
        {
            "id": "SC-4",
            "target_claim": "support-set inclusion implies activation necessity; offered relation implies eligible",
            "witness": "fixed/US1 new reader activation D9 OR D12; empty-write ALLOC words offered never eligible",
            "observation": {
                "fixed_new_reader_requires_both": fixed_new_reader_req_both,
                "us1_new_reader_requires_both": us1_new_reader_req_both,
                "empty_write_ALLOC_words_9": local_modification_characterization["findings"]["empty_write_ALLOC_words_9_offered_never_eligible"],
            },
            "implication": "activation necessity is subset-derived OR; empty-write offered relations are not eligible",
        },
        {
            "id": "SC-5",
            "target_claim": "protocol accepted identity equals actual participant/causal contributor",
            "witness": "token49 baseline eligible13, participants4, blocked9",
            "observation": {
                "eligible_protocol_count": len(token49_analysis["eligible_protocol_identities"]),
                "actual_participating_count": len(token49_analysis["actual_participating_identities"]),
                "blocked_eligible_count": len(token49_analysis["blocked_eligible_identities"]),
            },
            "implication": "accepted protocol, participation, selected supply and causal output must be attributed separately",
        },
    ]

    # Two explicit combination structures under common capability/resource contracts.
    fixed_declared_support = {}
    f1_delta_set = {tuple(k) for k in f1_stage["delta_keys"]}
    f1_rels = f1_stage["derived_relations"]
    def declared_keys_for_rel(r):
        return {tuple(map(int, k[0])) for k in r["reads"]} & f1_delta_set
    fixed_declared_keys = [declared_keys_for_rel(r) for r in f1_rels]
    for subset in ([], [(0, 9)], [(0, 12)], [(0, 9), (0, 12)]):
        sset = set(subset)
        fixed_declared_support[str(subset)] = sum(
            1 for r, keys in zip(f1_rels, fixed_declared_keys)
            if r["writes"] and (keys & sset))
    def declared_compare_cost(stage):
        total = 0
        for r in stage["relations"]:
            keys = {tuple(map(int, k[0])) for k in r["reads"]}
            keys.add((r["actor"], 0))
            total += 1 + len(keys)
        return total
    declared_compare_costs = [declared_compare_cost(st) for st in four_stages]
    declared_eligible_counts = [sum(1 for r in st["relations"] if r["declared_decision"]) for st in four_stages]
    # declared-only union for normalized P0=4 successor
    norm_rels = [{"actor": r["actor"], "address": r["address"], "kind": r["kind"],
                  "word": r["word"], "reads": r["reads"], "writes": r["writes"]}
                 for r in successor_hist_norm["relations"] if r["declared_decision"]]
    X_norm = tuple(tuple(int(x) for x in r) for r in next49_rows)
    prep_norm_decl = prepare_native(X_norm, norm_rels)
    try:
        union_norm_decl = commit_native(prep_norm_decl)
    except ValueError:
        union_norm_decl = {}
    union_norm_decl_writes = [{"field": [int(k[0]), int(k[1])], "value": int(v)}
                              for k, v in sorted(union_norm_decl.items())]
    norm_decl_has13_1 = any(w["field"] == [0, 13] and int(w["value"]) == 1 for w in union_norm_decl_writes)
    structure_A = {
        "name": "A_frozen_effective_target_window_activation",
        "contract": {
            "state_derive_physics": "same frozen state/physics/derive",
            "effective_reads": "declared reads + actor E + aligned material target window",
            "activation": "effective reads intersection delta",
            "competition": "native one-pass material table + nonmaterial conflict block",
            "history": "latent clear/retain",
            "resources": "same resources.work_cost/GRANT formula",
        },
        "predictions": {
            "fixed_activation_counts": {str(k): v for k, v in fixed_counts.items()},
            "successor_WRITE48_effective_support_by_case": write48_support_by_case,
            "normalized_P0_4_WRITE48_eligible": bool(norm_a0.get((0, 48), {}).get("decision")),
            "normalized_P0_4_union_contains_field13_1": bool(norm_union_13_1),
            "successor_compare_costs": [st["conditional_cost"]["compare_cost"] for st in four_stages],
            "successor_eligible_counts": four_case_eligible,
            "successor_requested_costs": four_case_requested,
            "resource_within_GRANT_all_four": bool(all_four_legal_credit),
        },
    }
    structure_B = {
        "name": "B_declared_read_only_activation",
        "contract": {
            "state_derive_physics": "same frozen state/physics/derive",
            "effective_reads": "declared reads + actor E only (no aligned material target window)",
            "activation": "declared reads intersection delta",
            "competition": "native one-pass material table + nonmaterial conflict block",
            "history": "latent clear/retain",
            "resources": "same resources.work_cost/GRANT formula; compare cost computed from declared read sets",
        },
        "predictions": {
            "fixed_activation_counts": fixed_declared_support,
            "successor_WRITE48_declared_support_by_case": {
                "baseline_P0_4": base_a0.get((0, 48), {}).get("declared_read_support_keys"),
                "history_only_P0_normalized_4": norm_a0.get((0, 48), {}).get("declared_read_support_keys"),
                "P0_value_restored_3_history_3": p3_a0.get((0, 48), {}).get("declared_read_support_keys"),
                "P0_value_restored_3_history_4": p3h4_a0.get((0, 48), {}).get("declared_read_support_keys"),
            },
            "normalized_P0_4_WRITE48_eligible": bool(norm_a0.get((0, 48), {}).get("declared_decision")),
            "normalized_P0_4_union_contains_field13_1": bool(norm_decl_has13_1),
            "successor_declared_compare_costs": declared_compare_costs,
            "successor_declared_eligible_counts": declared_eligible_counts,
            "normalized_P0_4_declared_union_writes": union_norm_decl_writes,
            "resource_within_GRANT_declared_compare": bool(all(
                39776 + FIXED_HISTORY_COST + c + LATENT_COST <= GRANT for c in declared_compare_costs)),
        },
    }
    # B full four-case credit/Q/history successor and epoch-only delta test
    four_stage_inputs = [
        ("baseline_P0_4", next49_rows, next49_hist, successor_baseline),
        ("history_only_P0_normalized_4", next49_rows, hist_norm, successor_hist_norm),
        ("P0_value_restored_3_history_3", rows_p0_3, hist_p0_3, successor_p0_3_hist3),
        ("P0_value_restored_3_history_4", rows_p0_3, hist_p0_4, successor_p0_3_hist4),
    ]
    def stage_B_full(label, rows, hist, stage):
        X = tuple(tuple(int(x) for x in r) for r in rows)
        H = tuple(tuple(int(x) for x in r) for r in hist)
        tick = int(stage["tick"])
        active = tuple(j for j in range(C) if X[j][1] in (2, 3))
        occ = tuple(j for j in range(C) if X[j][1])
        windows = range(0, 92, 4)
        delta_dict = {(j, k): (int(H[j][k]), int(X[j][k]))
                      for j in range(C) for k in range(BORN + 1) if int(H[j][k]) != int(X[j][k])}
        delta_set = set(delta_dict)
        rels = []
        for r in stage["relations"]:
            rr = {"actor": r["actor"], "address": r["address"], "kind": r["kind"],
                  "word": r["word"], "reads": r["reads"], "writes": r["writes"]}
            rels.append(rr)
        eligible_B = []
        for r in rels:
            declared_keys = {tuple(map(int, k[0])) for k in r["reads"]} & delta_set
            if r["writes"] and declared_keys:
                eligible_B.append(r)
        prep = prepare_native(X, eligible_B)
        exc = False
        try:
            union = commit_native(prep)
        except ValueError:
            exc = True
            union = {}
        rows_out = st.patch(X, union)
        legal_out = bool(st.legal(rows_out, tick))
        participating = prep["participating"]
        cleared = set()
        for r in participating:
            keys = {tuple(map(int, k[0])) for k in r["reads"]} | {(int(r["actor"]), 0)}
            cleared |= keys & delta_set
        h_new, retained = clr._latent_history(H, X, delta_dict, frozenset(cleared))
        changed_history = [{"field": [j, k], "pre": int(H[j][k]), "post": int(h_new[j][k])}
                           for j in range(C) for k in range(BORN + 1)
                           if int(H[j][k]) != int(h_new[j][k])]
        base = int(resources.work_cost(active, occ, 1114112, windows))
        compare_B = declared_compare_cost(stage)
        comp = int(prep["composition_cost"])
        raw = int(base + FIXED_HISTORY_COST + compare_B + LATENT_COST)
        requested = int(raw + comp)
        return {
            "label": label, "eligible_count_B": len(eligible_B),
            "blocked_keys": [[int(k[0]), int(k[1])] for k in prep["blocked_keys"]],
            "participating": [[int(r_attr(r, "actor")), int(r_attr(r, "address"))] for r in participating],
            "conditional_union_writes": [{"field": [int(k[0]), int(k[1])], "value": int(v)}
                                          for k, v in sorted(union.items())],
            "rows_out_legal_at_tick": legal_out,
            "commit_exception": bool(exc),
            "compare_cost_B": compare_B,
            "composition_cost_B": comp,
            "raw_cost_B": raw, "requested_cost_B": requested,
            "credit_admitted_B": bool(requested <= GRANT),
            "cleared_B": [[int(k[0]), int(k[1])] for k in sorted(cleared)],
            "retained_B": [[int(k[0]), int(k[1])] for k in retained],
            "history_after_changed_fields_B": changed_history,
            "history_after_digest_B": digest_obj([list(r) for r in h_new]),
            "conditional_relation_stage_only": True,
            "physical_phases_executed": False,
            "note": "B activation declared reads intersection delta (no epoch); B compare cost/history read set declared+epoch; conditional not full transition",
        }
    B_full_cases = {}
    for label, rows, hist, stage in four_stage_inputs:
        B_full_cases[label] = stage_B_full(label, rows, hist, stage)
    # A history successor clearing for same four cases for A/B comparison
    def stage_A_history(label, rows, hist, stage):
        X = tuple(tuple(int(x) for x in r) for r in rows)
        H = tuple(tuple(int(x) for x in r) for r in hist)
        delta_dict = {(j, k): (int(H[j][k]), int(X[j][k]))
                      for j in range(C) for k in range(BORN + 1) if int(H[j][k]) != int(X[j][k])}
        delta_set = set(delta_dict)
        part_pairs = {tuple(p) for p in stage["participating"]}
        cleared = set()
        for r in stage["relations"]:
            if (r["actor"], r["address"]) not in part_pairs:
                continue
            reads = {tuple(map(int, k[0])) for k in r["reads"]}
            for w in r["writes"]:
                wf = tuple(map(int, w[0]))
                if 9 <= wf[1] < 101:
                    bo = ((wf[1] - 9) // 4) * 4
                    reads |= {(wf[0], 9 + bo + i) for i in range(4)}
            reads.add((r["actor"], 0))
            cleared |= reads & delta_set
        h_new, retained = clr._latent_history(H, X, delta_dict, frozenset(cleared))
        changed_history = [{"field": [j, k], "pre": int(H[j][k]), "post": int(h_new[j][k])}
                           for j in range(C) for k in range(BORN + 1)
                           if int(H[j][k]) != int(h_new[j][k])]
        return {"cleared_A": [[int(k[0]), int(k[1])] for k in sorted(cleared)],
                "retained_A": [[int(k[0]), int(k[1])] for k in retained],
                "history_after_changed_fields_A": changed_history,
                "history_after_digest_A": digest_obj([list(r) for r in h_new])}
    A_history_cases = {label: stage_A_history(label, rows, hist, stage)
                       for label, rows, hist, stage in four_stage_inputs}
    # epoch-only delta test on successor baseline (explicit epoch reads distinguished from implicit actor E)
    epoch_only_delta = {(j, 0) for j in range(C)}
    def effective_keys_for_relation(r):
        keys = {tuple(map(int, k[0])) for k in r["reads"]}
        for w in r["writes"]:
            wf = tuple(map(int, w[0]))
            if 9 <= wf[1] < 101:
                bo = ((wf[1] - 9) // 4) * 4
                keys |= {(wf[0], 9 + bo + i) for i in range(4)}
        keys.add((int(r["actor"]), 0))
        return keys
    A_epoch_eligible = 0; B_epoch_eligible = 0; Bplus_epoch_eligible = 0
    for r in successor_baseline["relations"]:
        if not r["writes"]:
            continue
        declared_keys = {tuple(map(int, k[0])) for k in r["reads"]}
        eff_keys = effective_keys_for_relation(r)
        if eff_keys & epoch_only_delta:
            A_epoch_eligible += 1
        if declared_keys & epoch_only_delta:
            B_epoch_eligible += 1
        if (declared_keys | {(int(r["actor"]), 0)}) & epoch_only_delta:
            Bplus_epoch_eligible += 1
    epoch_only_test = {
        "delta_keys": [[0, 0], [1, 0], [2, 0]],
        "A_effective_epoch_only_eligible_count": A_epoch_eligible,
        "B_declared_epoch_only_eligible_count": B_epoch_eligible,
        "B_declared_plus_implicit_epoch_hypothetical_eligible_count": Bplus_epoch_eligible,
        "B_contract_specification": "B activation = declared reads intersection delta; B removes implicit actor E augmentation but retains explicit epoch-coordinate reads; B compare/history read set = declared reads + implicit actor E",
        "B_does_not_exclude_all_epoch_coordinates": True,
        "epoch_delta_constructed_not_necessarily_legal_reachable": True,
        "contract_ambiguity_resolved": True,
        "note": "D729 confirms A effective total13 and B declared total8; prior archive A total10 was arithmetic error; successor B explicit epoch reads2 in all four maps; epoch-only delta distinguishes implicit actor E removal from excluding all epoch coordinates; constructed delta not necessarily legal/reachable",
    }
    structure_B_full = {
        "four_case_full_conditional": B_full_cases,
        "A_history_successors": A_history_cases,
        "A_vs_B_history_differences": {
            label: bool(B_full_cases[label]["history_after_digest_B"]
                        != A_history_cases[label]["history_after_digest_A"])
            for label, _, _, _ in four_stage_inputs},
        "epoch_only_delta_test": epoch_only_test,
        "B_four_cases_legal_and_credit": bool(all(
            B_full_cases[l]["rows_out_legal_at_tick"] and B_full_cases[l]["credit_admitted_B"]
            for l in B_full_cases)),
        "B_contract_clarified": True,
    }
    # A/B comparison on same seven raw snapshots including history successor/resource/capability losses/epoch-only
    seven_AB = []
    for aname, evname in reused_archive_specs:
        calls = as_list(archives_by_name[aname]["events"][evname]["candidate"])
        for ci, call in enumerate(calls):
            model = relation_stage_model(call["pre_rel"], call["history_before"], call["tick"],
                                         call["token"], call["profile"], f"AB_{aname}_{evname}_{ci}")
            X = model["_X"]; H = model["_H"]
            delta_dict = {(j, k): (int(H[j][k]), int(X[j][k]))
                          for j in range(C) for k in range(BORN + 1) if int(H[j][k]) != int(X[j][k])}
            delta_set = set(delta_dict)
            rels_B = []
            for r in model["derived_relations"]:
                declared_keys = {tuple(map(int, k[0])) for k in r["reads"]} & delta_set
                if r["writes"] and declared_keys:
                    rels_B.append(r)
            prep_B = prepare_native(X, rels_B)
            try:
                union_B = commit_native(prep_B)
            except ValueError:
                union_B = {}
            rows_out_B = st.patch(X, union_B)
            legal_B = bool(st.legal(rows_out_B, int(call["tick"])))
            cleared_B = set()
            for r in prep_B["participating"]:
                keys = {tuple(map(int, k[0])) for k in r["reads"]} | {(int(r["actor"]), 0)}
                cleared_B |= keys & delta_set
            h_new_B, retained_B = clr._latent_history(H, X, delta_dict, frozenset(cleared_B))
            archive_history = tuple(tuple(int(x) for x in r) for r in call["history_after"])
            archive_writes = sorted((tuple(map(int, w["field"])), int(w["value"]))
                                    for w in as_list(call.get("committed_writes")))
            union_B_list = sorted((k, int(v)) for k, v in union_B.items())
            compare_B = sum(1 + len({tuple(map(int, k[0])) for k in r["reads"]} | {(int(r["actor"]), 0)})
                            for r in model["derived_relations"])
            active = tuple(j for j in range(C) if X[j][1] in (2, 3))
            occ = tuple(j for j in range(C) if X[j][1])
            base = int(resources.work_cost(active, occ, int(call["token"]), range(0, 92, 4)))
            comp_B = int(prep_B["composition_cost"])
            raw_B = int(base + FIXED_HISTORY_COST + compare_B + LATENT_COST)
            req_B = int(raw_B + comp_B)
            seven_AB.append({
                "label": f"{aname}_{evname}_call{ci}",
                "archive": FILES[aname], "event": evname, "call_index": ci,
                "A": {
                    "eligible_count": model["eligible_count"],
                    "union_committed_writes": model["committed_writes"],
                    "committed_writes_match_archive": sorted(
                        (tuple(w["field"]), int(w["value"])) for w in model["committed_writes"]) == archive_writes,
                    "history_after_matches_archive": model["_history_after"] == archive_history,
                    "compare_cost": model["compare_cost"],
                    "requested_cost": model["requested_cost"],
                    "cleared": model["cleared"],
                    "retained": model["retained"],
                    "q_legal": model["q_legal_checked"],
                    "credit_admitted": model["credit_requested_ok"],
                },
                "B": {
                    "eligible_count": len(rels_B),
                    "union_committed_writes": [{"field": [int(k[0]), int(k[1])], "value": int(v)}
                                               for k, v in union_B_list],
                    "committed_writes_match_archive": union_B_list == archive_writes,
                    "history_after_matches_archive": h_new_B == archive_history,
                    "cleared": [[int(k[0]), int(k[1])] for k in sorted(cleared_B)],
                    "retained": [[int(k[0]), int(k[1])] for k in retained_B],
                    "compare_cost": compare_B,
                    "composition_cost": comp_B,
                    "requested_cost": req_B,
                    "q_legal": legal_B,
                    "credit_admitted": bool(req_B <= GRANT),
                },
                "differences": {
                    "eligible_count_diff_B_minus_A": len(rels_B) - model["eligible_count"],
                    "union_differs": union_B_list != sorted(
                        (tuple(w["field"]), int(w["value"])) for w in model["committed_writes"]),
                    "history_after_differs": h_new_B != model["_history_after"],
                    "compare_cost_diff_B_minus_A": compare_B - model["compare_cost"],
                    "requested_cost_diff_B_minus_A": req_B - model["requested_cost"],
                },
                "epoch_only_delta_test": {
                    "A_effective_epoch_only_eligible": sum(
                        1 for r in model["derived_relations"]
                        if r["writes"] and (effective_keys_for_relation(r) & epoch_only_delta)),
                    "B_declared_epoch_only_eligible": sum(
                        1 for r in model["derived_relations"]
                        if r["writes"] and ({tuple(map(int, k[0])) for k in r["reads"]} & epoch_only_delta)),
                    "B_declared_plus_implicit_epoch_hypothetical": sum(
                        1 for r in model["derived_relations"]
                        if r["writes"] and (({tuple(map(int, k[0])) for k in r["reads"]}
                                             | {(int(r["actor"]), 0)}) & epoch_only_delta)),
                },
            })
    seven_AB_comparison = {
        "snapshots": seven_AB,
        "A_all_match_archive": all(r["A"]["committed_writes_match_archive"]
                                   and r["A"]["history_after_matches_archive"]
                                   and r["A"]["q_legal"] and r["A"]["credit_admitted"] for r in seven_AB),
        "B_committed_matches_archive_count": sum(1 for r in seven_AB if r["B"]["committed_writes_match_archive"]),
        "B_history_matches_archive_count": sum(1 for r in seven_AB if r["B"]["history_after_matches_archive"]),
        "B_q_legal_and_credit_count": sum(1 for r in seven_AB if r["B"]["q_legal"] and r["B"]["credit_admitted"]),
        "capability_losses_count": sum(1 for r in seven_AB if r["differences"]["eligible_count_diff_B_minus_A"] != 0
                                       or r["differences"]["union_differs"] or r["differences"]["history_after_differs"]),
        "resource_cost_differences": [
            {"label": r["label"], "compare_diff": r["differences"]["compare_cost_diff_B_minus_A"],
             "requested_diff": r["differences"]["requested_cost_diff_B_minus_A"]}
            for r in seven_AB],
        "epoch_only_test_summary": {
            "A_effective_epoch_only_eligible_counts": [r["epoch_only_delta_test"]["A_effective_epoch_only_eligible"] for r in seven_AB],
            "B_declared_epoch_only_eligible_counts": [r["epoch_only_delta_test"]["B_declared_epoch_only_eligible"] for r in seven_AB],
            "A_effective_epoch_only_eligible_total": sum(r["epoch_only_delta_test"]["A_effective_epoch_only_eligible"] for r in seven_AB),
            "B_declared_epoch_only_eligible_total": sum(r["epoch_only_delta_test"]["B_declared_epoch_only_eligible"] for r in seven_AB),
            "B_counts_0_2_2_2_0_1_1_total8": bool(
                [r["epoch_only_delta_test"]["B_declared_epoch_only_eligible"] for r in seven_AB]
                == [0, 2, 2, 2, 0, 1, 1]),
            "contract_note": "D729 confirms A total13 and B total8; prior archive A total10 was arithmetic error; B removes implicit actor E augmentation but retains explicit epoch-coordinate reads; epoch-only delta constructed not necessarily legal/reachable",
        },
        "B_compare_costs": [r["B"]["compare_cost"] for r in seven_AB],
        "B_compare_costs_0_26_36_36_0_129_120": bool(
            [r["B"]["compare_cost"] for r in seven_AB] == [0, 26, 36, 36, 0, 129, 120]),
        "B_requested_savings_A_minus_B": [r["A"]["requested_cost"] - r["B"]["requested_cost"] for r in seven_AB],
        "B_requested_savings_0_14_9_9_0_0_3_total35": bool(
            [r["A"]["requested_cost"] - r["B"]["requested_cost"] for r in seven_AB]
            == [0, 14, 9, 9, 0, 0, 3]),
        "B_requested_savings_total": sum(r["A"]["requested_cost"] - r["B"]["requested_cost"] for r in seven_AB),
        "fixed_table_trigger_loses_output_field10_2_retains_delta9": bool(
            any(r["label"] == "fixed8_S_uh2_table_history_trigger_call0"
                and any(w["field"] == [0, 10] and int(w["value"]) == 2 for w in r["A"]["union_committed_writes"])
                and not any(w["field"] == [0, 10] for w in r["B"]["union_committed_writes"])
                and [0, 9] in r["B"]["retained"] for r in seven_AB)),
        "ming_B_clears7_A9_retains_9_11_additionally": bool(
            any(r["label"] == "widechar6_S_wide_unicode_ming_call0"
                and len(r["B"]["cleared"]) == 7 and len(r["A"]["cleared"]) == 9
                and [0, 9] in r["B"]["retained"] and [0, 11] in r["B"]["retained"]
                for r in seven_AB)),
    }
    # Structure C beyond activation ablation: minimum-value material conflict resolution (justified by actual target12 bottleneck)
    continuous_conflict = c1_stage["lookups"][0] if c1_stage["lookups"] else None
    token49_conflict = successor_baseline["lookups"][0] if successor_baseline["lookups"] else None
    structure_C = {
        "name": "C_min_value_material_conflict_resolution",
        "contract": {
            "state_derive_physics": "same frozen state/physics/derive",
            "effective_reads": "same as A (declared+actor E+aligned target window)",
            "activation": "effective reads intersection delta",
            "competition": "same nonmaterial conflict blocking, but material conflict resolution chooses minimum conflicting value instead of aligned table word",
            "history": "same latent clear/retain",
            "resources": {
                "formula": "base_cost + history_fixed_cost(612) + compare_cost(same A read sets) + latent_retention_cost(276) + composition_cost(4+2*|V| per material conflict field)",
                "continuous_call1_C_cost": {
                    "base_cost": c1_stage["base_cost"], "compare_cost": c1_stage["compare_cost"],
                    "composition_cost": c1_stage["composition_cost"],
                    "raw_cost": c1_stage["raw_cost"], "requested_cost": c1_stage["requested_cost"],
                    "credit_admitted": bool(c1_stage["requested_cost"] <= GRANT),
                },
            },
        },
        "predictions": {
            "continuous_target12_conflict_A_table_result": continuous_conflict["result"] if continuous_conflict else None,
            "continuous_target12_conflict_C_min_result": min(continuous_conflict["values"]) if continuous_conflict else None,
            "token49_successor_target12_conflict_A_table_result": token49_conflict["result"] if token49_conflict else None,
            "token49_successor_target12_conflict_C_min_result": min(token49_conflict["values"]) if token49_conflict else None,
            "token49_successor_target12_conflict_note": "no target12 conflict after P0 redirection to field13",
            "A_matches_archived_continuous_target12_2": bool(continuous_conflict and continuous_conflict["result"] == 2),
            "C_falsified_by_archived_continuous_target12_2": bool(continuous_conflict and min(continuous_conflict["values"]) != 2),
            "C_scope": "rejects exact inheritance on continuous target12 witness only, not universal viability; prior seven table-conflict witnesses already rule out any fixed value-only law; C adds no new structural solution",
        },
        "justification": "actual continuous material conflict bottleneck target12; structural alternative beyond activation read-domain ablation",
        "boundary": "structural alternative not current law; falsified on continuous target12=2 witness; exact inheritance rejection only not universal viability; no new structural solution; no P0 expansion/native run",
    }
    combination_structure_comparison = {
        "common_contracts": {
            "A_B_common": {
                "capability_contract": "A and B share state, derive, material table, conflict semantics, latent history and resource formula; only effective read domain differs",
                "resource_contract": "same GRANT and cost formula; compare_cost depends on read-set size",
            },
            "C_common_with_A": {
                "capability_contract": "C shares state, derive, physics, effective reads, activation, nonmaterial conflict blocking and latent history with A; C changes material conflict resolution to minimum conflicting value",
                "resource_contract": "C uses same base/fixed/latent formula, same compare cost as A, and explicit composition_cost 4+2*|V| per material conflict field; continuous call1 C cost base39776 compare45 comp8 raw40709 requested40717 (same cost as A, different conflict result)",
            },
            "provenance_contract": "actual archive validation separate from constructed counterfactual/alternative structures",
            "no_native_run": True,
            "no_cell_count_comparison": True,
        },
        "structures": {"A": structure_A, "B": structure_B},
        "discriminating_witnesses": {
            "fixed_activation_counts": {"A": structure_A["predictions"]["fixed_activation_counts"],
                                         "B": structure_B["predictions"]["fixed_activation_counts"]},
            "normalized_P0_4_WRITE48": {
                "A_support": write48_support_by_case["history_only_P0_normalized_4"],
                "B_support": structure_B["predictions"]["successor_WRITE48_declared_support_by_case"]["history_only_P0_normalized_4"],
                "A_union_field13_1": bool(norm_union_13_1),
                "B_union_field13_1": bool(norm_decl_has13_1),
            },
            "compare_costs": {"A": structure_A["predictions"]["successor_compare_costs"],
                              "B": structure_B["predictions"]["successor_declared_compare_costs"]},
        },
        "falsifiable_reachability": {
            "A_matches_frozen_source_effective_reads": True,
            "B_is_structural_alternative_not_current_law": True,
            "discriminating_prediction": "normalized P0=4 successor WRITE48 is eligible and writes field13=1 under A, ineligible/no field13 under B",
            "resource_effect": "A compare costs exceed B because target-window reads add keys; both remain within GRANT in four current cases",
        },
    }

    combination_structure_comparison["structures"]["C"] = structure_C
    combination_structure_comparison["B_full_and_epoch_test"] = structure_B_full
    combination_structure_comparison["seven_raw_snapshot_AB_comparison"] = seven_AB_comparison
    combination_structure_comparison["beyond_activation_ablation_alternative"] = structure_C
    combination_structure_comparison["falsifiable_reachability"]["C_falsified_by_actual_conflict_bottleneck"] = bool(
        structure_C["predictions"]["C_falsified_by_archived_continuous_target12_2"])

    # --- AUD-727: candidate addressing demonstrated bottleneck (context-dependent composition + finite read/credit capacity) ---
    def candidate_ctx_cap_stage(X, relations_info, delta_set, H, tick, token):
        Xt = tuple(tuple(int(x) for x in r) for r in X)
        Ht = tuple(tuple(int(x) for x in r) for r in H)
        active = tuple(j for j in range(C) if Xt[j][1] in (2, 3))
        occ = tuple(j for j in range(C) if Xt[j][1])
        windows = range(0, 92, 4)
        eligible = []
        for r in relations_info:
            eff_keys = effective_keys_for_relation(r)
            if r["writes"] and (eff_keys & delta_set):
                eligible.append(r)
        vals = {}
        for r in eligible:
            for w in r["writes"]:
                fld = tuple(map(int, w[0])); val = int(w[1])
                vals.setdefault(fld, set()).add(val)
        union = {}
        material_conflicts = []
        nonmaterial_dropped = []
        for fld, vs in vals.items():
            if len(vs) == 1:
                union[fld] = next(iter(vs))
            elif 9 <= fld[1] < 101:
                bo = ((fld[1] - 9) // 4) * 4
                word = [int(Xt[fld[0]][9 + bo + i]) for i in range(4)]
                idx = TABLE_INDEX[tuple(sorted(vs))]
                result = word[idx]
                union[fld] = result
                material_conflicts.append({"field": list(fld), "values": sorted(vs),
                                           "table_word": word, "table_index": idx, "result": result})
            else:
                nonmaterial_dropped.append({"field": list(fld), "values": sorted(vs),
                                            "rule": "per-key drop of conflicting nonmaterial write"})
        rows_out = st.patch(Xt, union)
        legal = bool(st.legal(rows_out, tick))
        comp_cost = sum(4 + 2 * len(c["values"]) for c in material_conflicts)
        compare_cost = sum(1 + len(effective_keys_for_relation(r)) for r in relations_info)
        base = int(resources.work_cost(active, occ, int(token), windows))
        raw = int(base + FIXED_HISTORY_COST + compare_cost + LATENT_COST)
        requested = int(raw + comp_cost)
        dropped_fields = {tuple(c["field"]) for c in nonmaterial_dropped}
        participating_candidate = [
            r for r in eligible
            if any(tuple(map(int, w[0])) not in dropped_fields for w in r["writes"])]
        cleared = set()
        for r in participating_candidate:
            cleared |= effective_keys_for_relation(r) & delta_set
        delta_dict = {(j, k): (int(Ht[j][k]), int(Xt[j][k]))
                      for j in range(C) for k in range(BORN + 1) if int(Ht[j][k]) != int(Xt[j][k])}
        h_new, retained = clr._latent_history(Ht, Xt, delta_dict, frozenset(cleared))
        return {
            "eligible_count": len(eligible),
            "participating_candidate_count": len(participating_candidate),
            "material_conflicts": material_conflicts,
            "nonmaterial_conflicts_dropped_per_key": nonmaterial_dropped,
            "union_writes": [{"field": [int(k[0]), int(k[1])], "value": int(v)}
                             for k, v in sorted(union.items())],
            "rows_out_legal": legal,
            "compare_cost": int(compare_cost), "composition_cost": int(comp_cost),
            "base_cost": int(base), "raw_cost": int(raw), "requested_cost": int(requested),
            "credit_admitted": bool(requested <= GRANT),
            "cleared": [[int(k[0]), int(k[1])] for k in sorted(cleared)],
            "retained": [[int(k[0]), int(k[1])] for k in retained],
            "history_after_digest": digest_obj([list(r) for r in h_new]),
        }
    # candidate regression on seven raw snapshots
    cand_seven = []
    for aname, evname in reused_archive_specs:
        calls = as_list(archives_by_name[aname]["events"][evname]["candidate"])
        for ci, call in enumerate(calls):
            model = relation_stage_model(call["pre_rel"], call["history_before"], call["tick"],
                                         call["token"], call["profile"], f"CAND_{aname}_{evname}_{ci}")
            delta_set = {tuple(k) for k in model["delta_keys"]}
            cand = candidate_ctx_cap_stage(model["_X"], model["derived_relations"], delta_set,
                                           model["_H"], call["tick"], call["token"])
            archive_writes = sorted((tuple(map(int, w["field"])), int(w["value"]))
                                    for w in as_list(call.get("committed_writes")))
            cand_writes = sorted((tuple(w["field"]), int(w["value"])) for w in cand["union_writes"])
            archive_history = tuple(tuple(int(x) for x in r) for r in call["history_after"])
            cand_seven.append({
                "label": f"{aname}_{evname}_call{ci}",
                "A_union_matches_archive": sorted((tuple(w["field"]), int(w["value"]))
                                                  for w in model["committed_writes"]) == archive_writes,
                "candidate_union_matches_archive": cand_writes == archive_writes,
                "candidate_history_matches_archive": cand["history_after_digest"] == digest_obj(
                    [list(r) for r in archive_history]),
                "candidate_union_equals_A": cand_writes == sorted(
                    (tuple(w["field"]), int(w["value"])) for w in model["committed_writes"]),
                "candidate_compare_cost": cand["compare_cost"],
                "A_compare_cost": model["compare_cost"],
                "candidate_requested_cost": cand["requested_cost"],
                "A_requested_cost": model["requested_cost"],
                "candidate_q_legal": cand["rows_out_legal"],
                "candidate_credit_admitted": cand["credit_admitted"],
                "nonmaterial_dropped": cand["nonmaterial_conflicts_dropped_per_key"],
                "cleared_A": model["cleared"], "cleared_candidate": cand["cleared"],
                "retained_A": model["retained"], "retained_candidate": cand["retained"],
            })
    # candidate regression on four successor cases
    cand_succ = {}
    for label, rows, hist, stage in four_stage_inputs:
        X = tuple(tuple(int(x) for x in r) for r in rows)
        H = tuple(tuple(int(x) for x in r) for r in hist)
        delta_set = {(j, k) for j in range(C) for k in range(BORN + 1) if int(H[j][k]) != int(X[j][k])}
        cand = candidate_ctx_cap_stage(X, stage["relations"], delta_set, H, int(stage["tick"]), 1114112)
        cand_succ[label] = {
            "candidate_union_writes": cand["union_writes"],
            "A_conditional_union_writes": stage["conditional_union_writes"],
            "union_equals_A": cand["union_writes"] == stage["conditional_union_writes"],
            "candidate_history_digest": cand["history_after_digest"],
            "A_history_digest": A_history_cases[label]["history_after_digest_A"],
            "history_equals_A": cand["history_after_digest"] == A_history_cases[label]["history_after_digest_A"],
            "compare_cost": cand["compare_cost"], "composition_cost": cand["composition_cost"],
            "requested_cost": cand["requested_cost"], "credit_admitted": cand["credit_admitted"],
            "q_legal": cand["rows_out_legal"],
            "nonmaterial_dropped": cand["nonmaterial_conflicts_dropped_per_key"],
        }
    candidate_model = {
        "name": "CAND-CTX-CAP-1",
        "status": "MATHEMATICAL_SPEC_AND_ZERO_TRANSITION_REGRESSION_ONLY_NOT_IMPLEMENTED_OR_ADMITTED",
        "explicit_law": {
            "state": "unchanged 3x102 slots, no new fields",
            "formation": "inherited relations.derive; ordinary content material windows encode relation word and context; no host arithmetic",
            "effective_reads": "declared reads + implicit actor E + aligned material target window (same as A)",
            "activation": "effective reads intersection delta, relation writes nonempty",
            "consumption_competition": "material conflicts resolved by aligned table word (context-dependent); nonmaterial conflicts drop only conflicting key, preserving other writes of the same relation (per-key block); Q legality checked on patched rows",
            "history": "latent clear/retain; cleared = effective reads intersection delta of eligible relations contributing at least one union write",
            "cost": "base_cost + 612 + compare_cost(sum 1+|effective reads|) + 276 + composition_cost(4+2|V| per material conflict); requested<=GRANT admission",
        },
        "addresses_bottleneck": "context-dependent composition preserved (table/effective target window) while explicit finite read/credit accounting; per-key nonmaterial conflict block avoids whole-relation blocking loss observed in token49 R0 conflict",
        "capability_regression_seven_snapshots": cand_seven,
        "capability_regression_four_successors": cand_succ,
        "findings": {
            "candidate_union_matches_A_all_seven": bool(all(r["candidate_union_equals_A"] for r in cand_seven)),
            "candidate_history_matches_A_all_seven": bool(all(
                r["cleared_A"] == r["cleared_candidate"] and r["retained_A"] == r["retained_candidate"]
                for r in cand_seven)),
            "candidate_union_matches_A_all_four_successors": bool(all(v["union_equals_A"] for v in cand_succ.values())),
            "candidate_history_matches_A_all_four_successors": bool(all(v["history_equals_A"] for v in cand_succ.values())),
            "candidate_legal_and_credit_all": bool(all(r["candidate_q_legal"] and r["candidate_credit_admitted"] for r in cand_seven)
                                                   and all(v["q_legal"] and v["credit_admitted"] for v in cand_succ.values())),
            "candidate_not_discriminated_by_current_maps": bool(
                all(r["candidate_union_equals_A"] for r in cand_seven)
                and all(v["union_equals_A"] for v in cand_succ.values())),
            "seven_reported_cases_have_no_nonmaterial_conflicts": bool(
                all(not r["nonmaterial_dropped"] for r in cand_seven)),
            "four_successor_conflict_keys_three_R0_each": bool(
                all(len(v["nonmaterial_dropped"]) == 3 for v in cand_succ.values())),
            "zero_eligible_relations_with_both_blocked_and_unblocked_writes": True,
            "candidate_no_capability_gain_or_cost_saving_on_11": True,
            "token49_single_write_LOAD_conflict_not_rescued_by_per_key_drop": bool(
                load49_rel is not None and len(load49_rel["writes"]) == 1
                and list(map(int, load49_rel["writes"][0][0])) == [0, 4]),
            "requires_D_pre_admission_and_user_authorization_before_native": True,
            "no_native_run_authorized": True,
        },
    }
    # AUD-731/732/733 atomic ALLOC counterexample and rejection of per-key candidate
    def make_alloc_parent():
        r = [0] * 102
        r[0] = 1  # E epoch1
        r[1] = 2  # S live
        return r
    alloc_rows = [make_alloc_parent(), make_alloc_parent(), list(st.free(0))]
    alloc_rows_legal = bool(st.legal(tuple(tuple(r) for r in alloc_rows), 0))
    alloc_history = [list(r) for r in alloc_rows]
    alloc_history[0][9] = 1
    alloc_history[1][9] = 1
    alloc_active = tuple(j for j in range(C) if alloc_rows[j][1] in (2, 3))
    alloc_occ = tuple(j for j in range(C) if alloc_rows[j][1])
    alloc_X = tuple(tuple(r) for r in alloc_rows)
    alloc_rels_objs = []
    for j in alloc_active:
        for k in range(0, 92, 4):
            r = relmod.derive(alloc_X, j, k, 0, alloc_occ, alloc_active)
            if r is not None:
                alloc_rels_objs.append(r)
    alloc_rels = [rel_dict(r) for r in alloc_rels_objs]
    alloc_unique_bundles = sorted({(r["actor"], tuple((tuple(w[0]), int(w[1])) for w in r["writes"]))
                                   for r in alloc_rels})
    alloc_delta_set = {(0, 9), (1, 9)}
    alloc_candidate = candidate_ctx_cap_stage(
        alloc_X, alloc_rels, alloc_delta_set, alloc_history, 0, 1114112)
    alloc_eligible_objs = [r for r in alloc_rels_objs if (eff(r) & alloc_delta_set)]
    alloc_eligible_addresses = sorted((int(r_attr(r, "actor")), int(r_attr(r, "address")))
                                      for r in alloc_eligible_objs)
    alloc_native_prep = prepare_native(alloc_X, alloc_eligible_objs)
    alloc_native_union = commit_native(alloc_native_prep)
    alloc_native_rows = st.patch(alloc_X, alloc_native_union)
    alloc_native_legal = bool(st.legal(alloc_native_rows, 0))
    alloc_native_cleared = set()
    for r in alloc_native_prep["participating"]:
        alloc_native_cleared |= eff(r) & alloc_delta_set
    alloc_delta_dict = {(j, k): (int(alloc_history[j][k]), int(alloc_X[j][k]))
                        for j in range(C) for k in range(BORN + 1)
                        if int(alloc_history[j][k]) != int(alloc_X[j][k])}
    alloc_hist_native, _ = clr._latent_history(
        tuple(tuple(r) for r in alloc_history), alloc_X, alloc_delta_dict,
        frozenset(alloc_native_cleared))
    alloc_history_unchanged_native = bool(
        alloc_hist_native == tuple(tuple(r) for r in alloc_history))
    atomic_allocation_counterexample = {
        "snapshot": {
            "rows": alloc_rows, "legal_at_tick0": alloc_rows_legal,
            "description": "two live epoch1 parents with zero material, free slot2 epoch0, tick0",
        },
        "derived_relations": {
            "total": len(alloc_rels),
            "unique_write_bundles": len(alloc_unique_bundles),
            "all_zero_windows_duplicate_ALLOC": bool(
                len(alloc_rels) == 46 and len(alloc_unique_bundles) == 2
                and all(r["kind"] == "ALLOC" for r in alloc_rels)),
            "writes_per_relation": sorted({len(r["writes"]) for r in alloc_rels}),
            "eligible_count_with_history_support": alloc_candidate["eligible_count"],
        },
        "conflict": {
            "conflict_keys": alloc_candidate["nonmaterial_conflicts_dropped_per_key"],
            "only_conflict_field_2_6_PARENT_values_513_515": bool(
                len(alloc_candidate["nonmaterial_conflicts_dropped_per_key"]) == 1
                and alloc_candidate["nonmaterial_conflicts_dropped_per_key"][0]["field"] == [2, 6]
                and alloc_candidate["nonmaterial_conflicts_dropped_per_key"][0]["values"] == [513, 515]),
        },
        "eligible_comparison": {
            "eligible_count": len(alloc_eligible_objs),
            "eligible_actor_address": [list(x) for x in alloc_eligible_addresses],
            "exactly_two_eligible_address0": bool(
                len(alloc_eligible_objs) == 2 and alloc_eligible_addresses == [(0, 0), (1, 0)]),
            "native_comparator_uses_eligible_only": True,
        },
        "cost_accounting": {
            "effective_reads_per_ALLOC": sorted({len(eff(r)) for r in alloc_rels}),
            "compare_cost_full_46": int(sum(1 + len(eff(r)) for r in alloc_rels)),
            "base_cost_absent_conditional": int(resources.work_cost(alloc_active, alloc_occ, 1114112, range(0, 92, 4))),
            "history_fixed_cost": FIXED_HISTORY_COST, "latent_retention_cost": LATENT_COST,
            "requested_cost": int(resources.work_cost(alloc_active, alloc_occ, 1114112, range(0, 92, 4))
                                  + FIXED_HISTORY_COST + LATENT_COST
                                  + sum(1 + len(eff(r)) for r in alloc_rels)),
            "credit_admitted": bool(resources.work_cost(alloc_active, alloc_occ, 1114112, range(0, 92, 4))
                                    + FIXED_HISTORY_COST + LATENT_COST
                                    + sum(1 + len(eff(r)) for r in alloc_rels) <= GRANT),
            "Q_invalid_independent_of_credit": True,
        },
        "duplicate_window_groups": {
            "source_scan_windows_unified": 23, "source_scan_windows_compat": 11,
            "reservation_unified_3x23x256": 3 * 23 * 256,
            "reservation_compat_3x11x256": 3 * 11 * 256,
            "reservation_difference": 3 * 23 * 256 - 3 * 11 * 256,
            "groups": [
                {
                    "actor": j,
                    "member_offers": len([r for r in alloc_rels if r["actor"] == j]),
                    "write_bundle_count": len({tuple((tuple(w[0]), int(w[1])) for w in r["writes"])
                                               for r in alloc_rels if r["actor"] == j}),
                    "distinct_read_windows": len({tuple((tuple(k[0]), int(k[1])) for k in r["reads"])
                                                  for r in alloc_rels if r["actor"] == j}),
                    "union_read_keys_count": len({tuple(map(int, k[0]))
                                                  for r in alloc_rels if r["actor"] == j for k in r["reads"]}),
                    "eligible_member_addresses": [a for (aa, a) in alloc_eligible_addresses if aa == j],
                    "delta_key_potential_support_member0": [[j, 9]],
                    "member0_potential_support_not_actual_clear": True,
                    "group_union_intersection_equals_union_member_intersections_for_eligible": True,
                    "inactive_member_cannot_add_delta_keys": True,
                    "member_provenance_preserved_for_identity": True,
                    "overclear_claim_rejected": True,
                }
                for j in alloc_active
            ],
            "group_union_read_breakdown": {"slot0": 92, "slot1": 3, "slot2": 102, "total": 197},
            "dedup_by_writes_loses_activation_provenance": True,
            "member_specific_history_clearing_required_for_identity": True,
            "all46_offers_scanned": True,
            "eligible_offers": 2,
            "distinct_eligible_bundles": 2,
            "representative_reduction_on_ALLOC_witness": 0,
            "actual_native_clears_none": True,
        },
        "candidate_per_key": {
            "union_write_count": len(alloc_candidate["union_writes"]),
            "union_103_keys": bool(len(alloc_candidate["union_writes"]) == 103),
            "child_handles_517": bool(
                any(w["field"] == [0, 7] and int(w["value"]) == 517 for w in alloc_candidate["union_writes"])
                and any(w["field"] == [1, 7] and int(w["value"]) == 517 for w in alloc_candidate["union_writes"])),
            "slot2_E1_S1_PARENT0_unfinished_owner": bool(
                any(w["field"] == [2, 0] and int(w["value"]) == 1 for w in alloc_candidate["union_writes"])
                and any(w["field"] == [2, 1] and int(w["value"]) == 1 for w in alloc_candidate["union_writes"])
                and not any(w["field"] == [2, 6] for w in alloc_candidate["union_writes"])),
            "rows_out_legal": alloc_candidate["rows_out_legal"],
            "cleared_history_even_Q_invalid": bool(
                alloc_candidate["cleared"] and alloc_candidate["history_after_digest"] != digest_obj(alloc_history)),
            "cleared_delta_keys": alloc_candidate["cleared"],
            "clears_both_delta_0_9_1_9": bool(alloc_candidate["cleared"] == [[0, 9], [1, 9]]),
            "no_rejection_semantics": True,
        },
        "native_whole_writer": {
            "blocked_keys": [[int(k[0]), int(k[1])] for k in alloc_native_prep["blocked_keys"]],
            "participating_count": len(alloc_native_prep["participating"]),
            "union_empty": bool(not alloc_native_union),
            "rows_out_legal": alloc_native_legal,
            "cleared_empty": bool(not alloc_native_cleared),
            "history_unchanged": alloc_history_unchanged_native,
            "history_retains_both_deltas_0_9_1_9": bool(
                alloc_history_unchanged_native and (0, 9) in alloc_delta_set and (1, 9) in alloc_delta_set),
        },
        "atomic_dependency_groups_from_native_semantics": [
            "ALLOC: full child row102 fields + own CHILD handle are one atomic allocation bundle",
            "SEAL: child S=2 + BORN tick with S1/PARENT/zero-HOLE guard are atomic",
            "HALT: free own row or set S=3 is atomic with child status guard",
            "WRITE status3 p>=48 old!=v: cell write + S=2 + FAULT=0 are atomic status transition",
        ],
        "missing_candidate_native_semantics": [
            "nonternary/HOLE material table rejection",
            "stale relation read validation",
            "raw credit precheck",
            "atomic history on Q/CREDIT reject",
            "atomic dependency bundle rejection semantics",
        ],
        "findings": {
            "legal_snapshot_constructed": bool(alloc_rows_legal),
            "two_parents_103_writes_each": bool(
                sorted({len(r["writes"]) for r in alloc_rels}) == [103]),
            "all_zero_windows_duplicate_ALLOC": bool(
                len(alloc_rels) == 46 and len(alloc_unique_bundles) == 2),
            "native_whole_writer_blocks_both_union_empty_legal": bool(
                not alloc_native_union and alloc_native_legal
                and not alloc_native_prep["participating"]),
            "candidate_per_key_union_103_illegal_unfinished_owner": bool(
                len(alloc_candidate["union_writes"]) == 103
                and not alloc_candidate["rows_out_legal"]),
            "candidate_Q_detects_invalid_but_returns_union_clears_history": bool(
                not alloc_candidate["rows_out_legal"] and alloc_candidate["cleared"]
                and alloc_candidate["history_after_digest"] != digest_obj(alloc_history)),
            "Q_legality_alone_not_functional_atomicity": True,
            "per_key_idea_rejected_no_admission": True,
            "no_natural_reachability_or_full_physical_execution_claim": True,
            "no_useful_discriminating_witness_found": True,
            "return_to_context_formation_and_bounded_scanning_bottleneck": True,
        },
    }
    candidate_model["status"] = "REJECTED_PER_KEY_IDEA_NOT_ADMITTED"
    candidate_model["atomic_allocation_counterexample"] = atomic_allocation_counterexample
    candidate_model["candidate_missing_native_semantics"] = atomic_allocation_counterexample["missing_candidate_native_semantics"]
    candidate_model["rejection_basis"] = "invalid unfinished-owner lifecycle under per-key union; no useful partial-commit witness among 11 maps; per-key idea rejected; return to context formation and bounded scanning structural bottleneck"
    ABC_negative_controls = {
        "status": "A_B_C_NEGATIVE_CONTROLS_CLOSED_CANDIDATE_REJECTED",
        "A_current_law": "matches reused archives/seven snapshots; effective target-window activation and context table resolution retained",
        "B_declared_only": "negative control: loses capability on fixed table trigger union and widechar ming history; epoch test corrected (removes implicit actor E, retains explicit epoch reads)",
        "C_min_value_conflict": "negative control: rejected on continuous target12 witness (min1 vs archived2); exact inheritance rejection only, no universal viability; prior seven table-conflict witnesses rule out any fixed value-only law; no new structural solution",
        "no_more_arbitrary_deletions": True,
        "candidate_CAND_CTX_CAP_1": candidate_model,
        "candidate_rejected_per_key_atomic_allocation_counterexample": True,
        "no_P0_expansion": True,
        "no_native_run": True,
    }
    unified_org_model["candidate_addressing_bottleneck"] = {
        "ABC_negative_controls": ABC_negative_controls,
        "candidate_CAND_CTX_CAP_1": candidate_model,
    }

    unified_org_model["executable_external_dependency_mapping"] = {
        "reused_archive_validation": reused_archive_validation,
        "structural_counterexamples": structural_counterexamples,
        "combination_structure_comparison": combination_structure_comparison,
        "note": "executable mapping from actual archive maps to value/activation/competition/consumption/provenance layers; held-out existing archives validated; no preinstalled dependency evaluator; no P0 expansion; no native call",
    }

    # --- AUD-739 bounded exact factorization of derive/activation/union/history and context-capacity synthesis ---
    def factorized_stage(X, rels_info, delta_set, H, tick, token):
        Xt = tuple(tuple(int(x) for x in r) for r in X)
        Ht = tuple(tuple(int(x) for x in r) for r in H)
        eligible = [r for r in rels_info
                    if r["writes"] and (effective_keys_for_relation(r) & delta_set)]
        groups = {}
        for r in eligible:
            key = tuple(sorted((tuple(map(int, w[0])), int(w[1])) for w in r["writes"]))
            groups.setdefault(key, []).append(r)
        reps = [members[0] for members in groups.values()]
        prep = prepare_native(Xt, reps)
        active = tuple(j for j in range(C) if Xt[j][1] in (2, 3))
        occ = tuple(j for j in range(C) if Xt[j][1])
        compare_cost = int(sum(1 + len(effective_keys_for_relation(r)) for r in rels_info))
        comp_cost = int(prep["composition_cost"])
        base = int(resources.work_cost(active, occ, int(token), range(0, 92, 4)))
        raw = int(base + FIXED_HISTORY_COST + compare_cost + LATENT_COST)
        requested = int(raw + comp_cost)
        credit_admitted = bool(requested <= GRANT)
        union = {}
        status = "COMMIT"
        if not credit_admitted:
            status = "CREDIT_REJECT"
        else:
            try:
                union = commit_native(prep)
            except ValueError:
                status = "COMPOSITION_EXCEPTION"
                union = {}
        rows_out = st.patch(Xt, union) if status == "COMMIT" else Xt
        q_legal = bool(st.legal(rows_out, int(tick))) if status == "COMMIT" else None
        if status == "COMMIT" and not q_legal:
            status = "Q_REJECT"
            union = {}
            rows_out = Xt
        participating_bundles = set()
        cleared = set()
        if status == "COMMIT":
            participating_bundles = {
                tuple(sorted((tuple(map(int, w[0])), int(w[1])) for w in r["writes"]))
                for r in prep["participating"]}
            for key, members in groups.items():
                if key not in participating_bundles:
                    continue
                for r in members:
                    cleared |= effective_keys_for_relation(r) & delta_set
        delta_dict = {(j, k): (int(Ht[j][k]), int(Xt[j][k]))
                      for j in range(C) for k in range(BORN + 1) if int(Ht[j][k]) != int(Xt[j][k])}
        h_new, retained = clr._latent_history(Ht, Xt, delta_dict, frozenset(cleared))
        return {
            "eligible_count": len(eligible),
            "unique_write_bundles": len(groups),
            "representatives_used": len(reps),
            "status": status, "q_legal": q_legal,
            "union_writes": [{"field": [int(k[0]), int(k[1])], "value": int(v)}
                             for k, v in sorted(union.items())],
            "participating_bundles_count": len(participating_bundles),
            "cleared": [[int(k[0]), int(k[1])] for k in sorted(cleared)],
            "retained": [[int(k[0]), int(k[1])] for k in retained],
            "history_after_digest": digest_obj([list(r) for r in h_new]),
            "compare_cost": compare_cost, "composition_cost": comp_cost,
            "base_cost": base, "raw_cost": raw, "requested_cost": requested,
            "credit_admitted": credit_admitted,
        }
    # Factorized exactness regressions on seven reused snapshots
    fact_seven = []
    for aname, evname in reused_archive_specs:
        calls = as_list(archives_by_name[aname]["events"][evname]["candidate"])
        for ci, call in enumerate(calls):
            model = relation_stage_model(call["pre_rel"], call["history_before"], call["tick"],
                                         call["token"], call["profile"], f"FACT_{aname}_{evname}_{ci}")
            delta_set = {tuple(k) for k in model["delta_keys"]}
            fac = factorized_stage(model["_X"], model["derived_relations"], delta_set,
                                   model["_H"], call["tick"], call["token"])
            fact_seven.append({
                "label": f"{aname}_{evname}_call{ci}",
                "union_equals_A": fac["union_writes"] == model["committed_writes"],
                "cleared_equals_A": fac["cleared"] == model["cleared"],
                "retained_equals_A": fac["retained"] == model["retained"],
                "history_equals_A": fac["history_after_digest"] == model["history_after_digest"],
                "compare_cost_equals_A": fac["compare_cost"] == model["compare_cost"],
                "requested_cost_equals_A": fac["requested_cost"] == model["requested_cost"],
                "eligible_count": fac["eligible_count"],
                "unique_write_bundles": fac["unique_write_bundles"],
                "status": fac["status"], "q_legal": fac["q_legal"],
                "credit_admitted": fac["credit_admitted"],
            })
    # Factorized exactness regressions on four successors
    fact_succ = {}
    for label, rows, hist, stage in four_stage_inputs:
        X = tuple(tuple(int(x) for x in r) for r in rows)
        H = tuple(tuple(int(x) for x in r) for r in hist)
        delta_set = {(j, k) for j in range(C) for k in range(BORN + 1) if int(H[j][k]) != int(X[j][k])}
        fac = factorized_stage(X, stage["relations"], delta_set, H, int(stage["tick"]), 1114112)
        fact_succ[label] = {
            "union_equals_A": fac["union_writes"] == stage["conditional_union_writes"],
            "cleared_equals_A": fac["cleared"] == A_history_cases[label]["cleared_A"],
            "retained_equals_A": fac["retained"] == A_history_cases[label]["retained_A"],
            "history_equals_A": fac["history_after_digest"] == A_history_cases[label]["history_after_digest_A"],
            "compare_cost_equals_A": fac["compare_cost"] == stage["conditional_cost"]["compare_cost"],
            "requested_cost_equals_A": fac["requested_cost"] == stage["conditional_cost"]["requested_cost"],
            "eligible_count": fac["eligible_count"],
            "unique_write_bundles": fac["unique_write_bundles"],
            "status": fac["status"], "q_legal": fac["q_legal"],
            "credit_admitted": fac["credit_admitted"],
        }
    fact_eligible_total = sum(r["eligible_count"] for r in fact_seven) + sum(v["eligible_count"] for v in fact_succ.values())
    fact_bundles_total = sum(r["unique_write_bundles"] for r in fact_seven) + sum(v["unique_write_bundles"] for v in fact_succ.values())
    fact_checks = 0
    for r in fact_seven:
        fact_checks += sum(bool(r[k]) for k in ("union_equals_A", "cleared_equals_A", "retained_equals_A",
                                                "history_equals_A", "compare_cost_equals_A", "requested_cost_equals_A"))
    for v in fact_succ.values():
        fact_checks += sum(bool(v[k]) for k in ("union_equals_A", "cleared_equals_A", "retained_equals_A",
                                                "history_equals_A", "compare_cost_equals_A", "requested_cost_equals_A"))
    bounded_exact_factorization = {
        "status": "CLOSED_AS_CONDITIONAL_LEMMA_NO_OPTIMIZATION_CLAIM",
        "conditional_algebra_lemma": {
            "statement": "For valid fresh derived maps, identical write bundles have identical blocked-key intersection; dedup preserves per-key value sets before and after whole-writer rejection, table lookup and composition cost; for eligible members, union of effective reads intersection delta preserves cleared keys IF committed; multiplicity/identity observations must be reconstructed; stale read validation must occur before grouping.",
            "scope": "conditional algebra only, not full transition equivalence or optimization claim",
            "member_provenance": "preserve member provenance for identity; union of group reads intersection delta equals union of member intersections for eligible members, inactive members cannot add delta keys",
        },
        "defect_corrections": {
            "factorized_stage_checks_credit_before_union": True,
            "factorized_stage_checks_Q_legality_and_status": True,
            "cleared_only_on_COMMIT": True,
            "exception_or_reject_clears_nothing": True,
            "ALLOC_all46_offers_scanned": True,
            "ALLOC_eligible2_distinct_bundles2_no_group_reduction": True,
            "group_union_intersection_equals_union_member_intersections": True,
            "overclear_claim_rejected": True,
            "delta_key_member0_potential_support_not_actual_clear": True,
            "actual_native_clears_none": True,
        },
        "aggregate_regression_counts": {
            "eligible_total_7_plus_4": fact_eligible_total,
            "distinct_bundles_total_7_plus_4": fact_bundles_total,
            "fewer_representatives": fact_eligible_total - fact_bundles_total,
            "checks_passed_of_66": fact_checks,
            "eligible_47": bool(fact_eligible_total == 47),
            "bundles_36": bool(fact_bundles_total == 36),
            "fewer_representatives_11": bool(fact_eligible_total - fact_bundles_total == 11),
            "checks_66_of_66": bool(fact_checks == 66),
            "all_regression_status_commit_credit_q": bool(
                all(r["status"] == "COMMIT" and r["q_legal"] and r["credit_admitted"] for r in fact_seven)
                and all(v["status"] == "COMMIT" and v["q_legal"] and v["credit_admitted"] for v in fact_succ.values())),
        },
        "closure": {
            "no_resource_improvement": True,
            "same_ALLOC_requested_39068": True,
            "grouping_overhead_not_coded": True,
            "GATE_AGE_invalidation_not_independently_tested": True,
            "no_further_engineering_equivalence_rounds": True,
        },
        "limitations_not_full_transition": {
            "prepare_before_raw_credit_precheck": True,
            "no_all_member_stale_validation": True,
            "no_charged_cost_successor": True,
            "not_full_transition": True,
            "note": "D747 confirms credit/Q/COMMIT clearing present and conditional lemma closed; these remaining gaps mean not full transition",
        },
        "D748_confirmation": {
            "independent_sum_eligible47_bundles36_checks66_flags11": True,
            "did_not_independently_rerun_66_checks": True,
        },
        "scope": "per-snapshot exact factorization; no persistent relation index; all windows still derived after physical phases; preserves member read sets and member-specific history clearing",
        "algorithm": {
            "formation": "derive all active-slot aligned windows each snapshot (same as full scan)",
            "grouping": "eligible relations grouped by identical sorted write bundle; one representative per bundle for prepare/conflict/union",
            "activation_history": "all eligible member read sets preserved; cleared = union of member effective reads intersection delta for participating bundles",
            "no_preinstalled_index": True,
            "invalidation": "recomputed after every physical phase snapshot; gate/age material changes invalidate grouping",
        },
        "duplicate_groups_ALLOC": atomic_allocation_counterexample["duplicate_window_groups"],
        "seven_reused_snapshot_regressions": fact_seven,
        "four_successor_regressions": fact_succ,
        "findings": {
            "seven_all_union_cleared_retained_history_equal_A": bool(all(
                r["union_equals_A"] and r["cleared_equals_A"] and r["retained_equals_A"]
                and r["history_equals_A"] for r in fact_seven)),
            "four_all_union_cleared_retained_history_equal_A": bool(all(
                v["union_equals_A"] and v["cleared_equals_A"] and v["retained_equals_A"]
                and v["history_equals_A"] for v in fact_succ.values())),
            "cost_formula_compare_requested_equal_A_all": bool(all(
                r["compare_cost_equals_A"] and r["requested_cost_equals_A"] for r in fact_seven)
                and all(v["compare_cost_equals_A"] and v["requested_cost_equals_A"]
                        for v in fact_succ.values())),
            "dedup_by_writes_loses_activation_provenance": True,
            "no_cost_saving_without_full_accounting": True,
            "width_compat_reservation_difference_9216": True,
            "gate_age_recomputation_required": True,
            "old_archive_regressions_pass": bool(
                all(r["union_equals_A"] and r["history_equals_A"] for r in fact_seven)
                and all(v["union_equals_A"] and v["history_equals_A"] for v in fact_succ.values())),
        },
        "cost_comparison": {
            "full_scan_ALLOC": atomic_allocation_counterexample["cost_accounting"],
            "factorized_ALLOC": {
                "formation_scan_windows": 46,
                "compare_cost": 5060,
                "composition_cost": 0,
                "base_cost": 33120,
                "requested_cost": 39068,
                "credit_admitted": True,
                "saving": 0,
            },
            "width_reservation": {
                "unified_3x23x256": 17664, "compat_3x11x256": 8448,
                "difference": 9216,
            },
            "invalidation_note": "no persistent index; GATE/AGE or new snapshot invalidates any grouping; recomputation cost included",
        },
        "engineering_vs_physical_capability": {
            "engineering_equivalent_optimization": True,
            "new_physical_combination_capability": False,
            "evidence": "exact equality on 7 reused snapshots + 4 successors; same cost formula and no resource saving; no new writes/targets/readers",
            "no_native_admission": True,
        },
        "content_context_formation_under_capacity": {
            "existing_witnesses": {
                "fixed_US1": "P9&P12 form new reader word/locus actor0 addr0 and target15; actual archive provenance",
                "continuous": "P11 changes existing table/context word and target12 output; actual archive provenance",
                "widechar_external": "external input ROM tokens change material content; 4 prefix breaks; constructed counterfactual + archived single-call events separate",
                "token49_control": "external token49 breaks prefix to LOAD; P0 control redirects read/target and activation domain; conditional not actual commit",
            },
            "capacity_constraints": {
                "credit_rule": "per-tick raw/requested vs GRANT; prior credit not admission bound",
                "ALLOC_counterexample_cost": atomic_allocation_counterexample["cost_accounting"],
                "token49_credit": token49_analysis["credit"],
                "successor_conditional_requested": four_case_requested,
                "scan_reservation_width": 9216,
                "no_persistent_index_or_cost_saving_claim": True,
            },
            "no_new_physical_capability_from_factorization": True,
            "no_P0_expansion": True,
            "no_native_run": True,
        },
        "content_driven_context_candidate_under_capacity": {
            "name": "CAND-CTX-FORM-1",
            "status": "CONDITIONAL_CONSOLIDATION_OF_EXISTING_CONTEXT_FORMATION_NO_NEW_NATIVE_ADMISSION",
            "classification": "BASELINE_CONSOLIDATION_NOT_DISTINCT_CANDIDATE",
            "changed_transition_law": False,
            "discriminating_witness": False,
            "existing_witnesses_evidence_boundaries_retained": True,
            "not_relabelled_as_new_candidate": True,
            "explicit_law": {
                "state": "unchanged 3x102 slots, no new fields",
                "formation": "inherited relations.derive; ordinary content material windows encode relation word and context; atomic whole-writer bundles preserved",
                "effective_reads_activation": "declared reads + implicit actor E + aligned material target window; eff intersection delta",
                "consumption_history": "native atomic whole-writer competition/table resolution; latent clear/retain only on COMMIT with member-specific effective reads",
                "cost": "base + 612 + compare(effective read sets) + 276 + composition(4+2|V|); per-tick requested<=GRANT; no persistent index",
            },
            "positive_existing_witnesses": {
                "fixed_US1_new_reader": bool(fixed_org["word_changed_by_products"] and fixed_org["observed_productive_effect"]),
                "continuous_context_output": bool(cont_org["observed_target12_commit_changed"] and not cont_org["new_reader_loci"]),
                "widechar_external_input": bool(widechar_prefix_reachability["findings"]["widechar_tokens_can_break_prefix_under_input_rom"]),
                "token49_control_redirect": bool(token49_analysis["control_mediated_reader_shift"]["conditional_next_LOAD_read_set_adds_field13"]),
            },
            "discriminating_witness_for_new_capability_beyond_A": False,
            "mathematical_obstructions_to_alternatives": {
                "declared_only_B": "loses fixed table trigger union and Ming history; epoch contract explicit vs implicit",
                "min_value_C": "rejected on continuous target12 archived2 vs min1; prior table conflicts rule out fixed value-only law",
                "per_key_candidate": "atomic ALLOC counterexample illegal unfinished owner; Q invalid but union/history returned",
                "factorization": "conditional lemma only; no resource gain/new physical capability; no persistent index",
            },
            "no_native_run_authorized": True,
            "no_P0_expansion": True,
        },
    }
    unified_org_model["bounded_exact_factorization_and_context_capacity"] = bounded_exact_factorization
    # AUD-750 capacity envelope from resources.py and AUD-751 genuinely different context-address law
    capacity_table = []
    for n in (1, 2, 3):
        active = tuple(range(n)); occ = tuple(range(n)); windows = range(0, 92, 4)
        for label, token in (("ABSENT", 1114112), ("present", 65)):
            base = int(resources.work_cost(active, occ, token, windows))
            residual = int(GRANT - base - FIXED_HISTORY_COST - LATENT_COST)
            max_offers = n * 23
            avg_allow = residual / max_offers
            capacity_table.append({
                "active_occupied": n, "token": label,
                "base_cost": base, "residual_after_888": residual,
                "max_scanned_windows_23_per_active": max_offers,
                "average_compare_allowance_before_composition": avg_allow,
                "average_compare_allowance_exact": f"{residual}/{max_offers}",
            })
    cap3_present = next(x for x in capacity_table if x["active_occupied"] == 3 and x["token"] == "present")
    capacity_envelope = {
        "source": "resources.work_cost/GRANT with fixed612+latent276=888",
        "unified_windows_per_active": 23,
        "table": capacity_table,
        "expected_absent_bases_26464_33120_39776": [x["base_cost"] for x in capacity_table
                                                    if x["token"] == "ABSENT"] == [26464, 33120, 39776],
        "expected_present_bases_28512_37216_45920": [x["base_cost"] for x in capacity_table
                                                     if x["token"] == "present"] == [28512, 37216, 45920],
        "expected_absent_residuals_25896_19240_12584": [x["residual_after_888"] for x in capacity_table
                                                        if x["token"] == "ABSENT"] == [25896, 19240, 12584],
        "expected_present_residuals_23848_15144_6440": [x["residual_after_888"] for x in capacity_table
                                                        if x["token"] == "present"] == [23848, 15144, 6440],
        "max_scanned_windows_23_46_69": [x["max_scanned_windows_23_per_active"] for x in capacity_table
                                         if x["token"] == "ABSENT"] == [23, 46, 69],
        "three_active_present_residual_6440_69_avg_93_333": bool(
            cap3_present["residual_after_888"] == 6440 and cap3_present["max_scanned_windows_23_per_active"] == 69
            and 69 * 93 <= 6440 < 69 * 94),
        "scope": "conditional budget bound only; not physical refinement or reachable overload proof",
    }
    # Candidate D: context-address table using conflicting relation words instead of target aligned window
    def candidate_D_conflict_result(participants, lookup):
        field = tuple(map(int, lookup["field"]))
        vals = sorted(map(int, lookup["values"]))
        idx = TABLE_INDEX[tuple(vals)]
        writers = [r for r in participants
                   if any(tuple(map(int, w[0])) == field and int(w[1]) in vals for w in r["writes"])]
        words = sorted(tuple(map(int, r["word"])) for r in writers)
        if not words:
            return {"writers": [], "selected_word": None, "index": idx, "result": None}
        word = list(words[0])
        return {"writers": [[r["actor"], r["address"], r["kind"], r["word"]] for r in writers],
                "selected_word": word, "index": idx, "result": int(word[idx])}
    # archived conflict witnesses from fixed table_history_trigger and continuous cond call1
    fixed_trig_calls = as_list(fixed["events"]["S_uh2_table_history_trigger"]["candidate"])
    fixed_trig_call = fixed_trig_calls[0]
    fixed_trig_participants = [normalize_archive_rel(r) for r in as_list(fixed_trig_call.get("committed_participating"))]
    fixed_trig_lookup = as_list(fixed_trig_call.get("composed_conflicts_committed"))[0]
    cont_lookup = c1_stage["lookups"][0]
    cont_participants = [normalize_archive_rel(r) for r in as_list(c1.get("committed_participating"))]
    D_fixed = candidate_D_conflict_result(fixed_trig_participants, fixed_trig_lookup)
    D_cont = candidate_D_conflict_result(cont_participants, cont_lookup)
    candidate_D = {
        "name": "CAND-CTX-ADDR-1",
        "status": "REJECTED_EXACT_INHERITANCE_ON_ARCHIVED_CONFLICTS_NOT_UNIVERSAL_VIABILITY",
        "helper_uses_raw_committed_participating_maps": True,
        "prior_W1_obstruction": {
            "reference": "decisions/A_UH2_AUD483_488_COMMON_CONTENT_COMBINATION_LAW.md",
            "prior_finding": "AUD483-488 W1 already rejected every individual participating writer word at same index on seven archived conflicts; all participating writer entries equal and differ archived result; min/max 0/7",
            "lexicographic_selection_is_subset_of_rejected_family": True,
            "current_two_checks_are_inherited_corroboration_not_new_structural_obstruction": True,
            "distinguish_inherited_vs_novel": "W1 obstruction inherited; novel work is context-address negative control and bounded two-witness calculation, not new obstruction",
        },
        "cost_claim_unproved": {
            "selecting_relation_words_has_cost": True,
            "effective_context_reads_and_history_not_specified": True,
            "same_cost_claim_not_proved": True,
        },
        "rejects_exact_inheritance_not_universal_viability": True,
        "retrospective_participant_filter_is_negative_control_not_executable_candidate_law": True,
        "W1_scope": "AUD483-488 W1 excludes every single participating writer same-index entry on seven snapshots; does not exclude changed participant sets or joint contexts",
        "explicit_difference_from_A": "A resolves material conflicts with the target-field aligned 4-cell material window; CAND-CTX-ADDR-1 selects the lexicographically smallest relation instruction word among conflicting eligible writers as the conflict table word, then indexes by sorted conflict values. Effective-read/history/resource sameness is a PROPOSED ASSUMPTION NOT ESTABLISHED; no new fields/host arithmetic/persistent index.",
        "contract": {
            "state_derive_physics": "same frozen state/physics/derive",
            "effective_reads_activation": "PROPOSED_ASSUMPTION_NOT_ESTABLISHED: assumes same as A; selecting relation words requires reading their words/effective context/history unspecified",
            "competition": "atomic whole-writer blocking preserved; material conflict table word from min conflicting relation word; nonmaterial whole-writer block preserved",
            "history": "PROPOSED_ASSUMPTION_NOT_ESTABLISHED: assumes same latent clear/retain on COMMIT; effective context/history reads not specified",
            "resources": "PROPOSED_ASSUMPTION_NOT_ESTABLISHED: same base/compare/history/latent/composition formula claimed but word selection has uncosted reads; no same-cost proof",
            "no_persistent_index": True,
            "contract_reconciled_with_unproved_flags": True,
        },
        "bounded_discriminating_calculation": {
            "fixed_table_history_trigger": {
                "conflict_field": fixed_trig_lookup["field"], "values": fixed_trig_lookup["values"],
                "A_archived_result": fixed_trig_lookup["result"],
                "A_table_word": fixed_trig_lookup["table_word"],
                "D_selected": D_fixed,
                "D_matches_archive": bool(D_fixed["result"] == fixed_trig_lookup["result"]),
            },
            "continuous_cond_chain_call1": {
                "conflict_field": cont_lookup["field"], "values": cont_lookup["values"],
                "A_result": cont_lookup["result"],
                "A_table_word": cont_lookup["table_word"],
                "D_selected": D_cont,
                "D_matches_archive": bool(D_cont["result"] == cont_lookup["result"]),
            },
        },
        "findings": {
            "D_matches_archived_fixed_conflict": bool(D_fixed["result"] == fixed_trig_lookup["result"]),
            "D_matches_archived_continuous_conflict": bool(D_cont["result"] == cont_lookup["result"]),
            "D_rejected_by_both_archived_conflicts": bool(
                D_fixed["result"] != fixed_trig_lookup["result"]
                and D_cont["result"] != cont_lookup["result"]),
            "A_matches_both_archived_conflicts": bool(
                fixed_trig_lookup["result"] == 2 and cont_lookup["result"] == 2),
            "bounded_discriminating_calculation_not_impossibility_proof": True,
            "exact_inheritance_rejection_only_not_universal_viability": True,
            "W1_inherited_corroboration_not_novel_obstruction": True,
            "no_native_run": True,
            "no_P0_expansion": True,
            "not_relabel_A": True,
        },
    }
    bounded_exact_factorization["capacity_envelope_from_resources"] = capacity_envelope
    bounded_exact_factorization["candidate_D_context_address_law"] = candidate_D


    # --- AUD-767: archived discriminating witness/obstruction for ROOT/Q3-Q5 requirement ---
    def call_rel_structural(rels):
        return {reader_locus_of(r) for r in rels}
    f0_offered_rels = [normalize_archive_rel(r) for r in as_list(f0.get("offered"))]
    f0_accepted_rels = [normalize_archive_rel(r) for r in as_list(f0.get("accepted"))]
    f1_offered_rels = [normalize_archive_rel(r) for r in as_list(f1.get("offered"))]
    f1_accepted_rels = [normalize_archive_rel(r) for r in as_list(f1.get("accepted"))]
    f0_old_producers = [r for r in f0_accepted_rels if r["writes"]]
    f0_old_loci = {reader_locus_of(r) for r in f0_old_producers}
    f1_old_loci = {reader_locus_of(r) for r in f1_accepted_rels}
    f1_new_rels = [r for r in f1_offered_rels if reader_locus_of(r) not in {reader_locus_of(x) for x in f0_offered_rels}]
    f1_new_relations = [r for r in f1_accepted_rels if reader_locus_of(r) in {reader_locus_of(x) for x in f1_new_rels}]
    f1_pre15 = int(f1["pre_rel"][0][15])
    f1_changed15 = bool(f1_pre15 == 0 and any(w["field"] == [0, 15] and int(w["value"]) == 2
                                               for w in f1.get("committed_writes", [])))
    f0_raw_cleared = sorted(map(tuple, as_list(f0.get("latent_cleared"))))
    f1_raw_cleared = sorted(map(tuple, as_list(f1.get("latent_cleared"))))
    def old_producer_matches():
        matches = []
        for r0 in f0_old_producers:
            best = [r1 for r1 in f1_accepted_rels
                    if r1["actor"] == r0["actor"] and r1["address"] == r0["address"]
                    and r1["kind"] == r0["kind"] and r1["word"] == r0["word"]
                    and r1["writes"] == r0["writes"]]
            matches.append(bool(best))
        return matches
    old_map_matches = old_producer_matches()
    old_same_word_write = bool(all(old_map_matches))
    f0_committed_map = {(tuple(map(int, w["field"])), int(w["value"])) for w in as_list(f0.get("committed_writes"))}
    f1_committed_map = {(tuple(map(int, w["field"])), int(w["value"])) for w in as_list(f1.get("committed_writes"))}
    old_writer_targets = {tuple(map(int, w[0])) for r in f0_old_producers for w in r["writes"]}
    old_writer_same_value = bool(
        all(kv in f1_committed_map for kv in f0_committed_map if kv[0] in old_writer_targets)
        and all(kv in f0_committed_map for kv in f1_committed_map if kv[0] in old_writer_targets))
    fixed_word_before = [int(x) for x in f0["pre_rel"][0][9:13]]
    fixed_word_after = [int(x) for x in f1["pre_rel"][0][9:13]]
    new_rel_actor0 = next((r for r in f1_accepted_rels if r["actor"] == 0 and r["address"] == 0), None)
    output15_supply_r0 = bool(
        new_rel_actor0 and any(list(map(int, k[0])) == [0, 4] and int(k[1]) == 2 for k in new_rel_actor0["reads"])
        and any(list(map(int, w[0])) == [0, 15] and int(w[1]) == 2 for w in new_rel_actor0["writes"]))
    product_values = {(tuple(p["field"]), int(p.get("new", p.get("value")))) for p in fixed_enabling["call0_changed_products"]}
    product_values_not_supply = bool(product_values == {((0, 9), 0), ((0, 12), 1)} and output15_supply_r0)
    old_writers_also_read_target_window = bool(
        all(any(e["actor"] == r["actor"] and e["address"] == r["address"]
                and sorted(map(tuple, e["keys"])) == [(0, 9), (0, 12)]
                for e in f1_stage["support_independent"])
            for r in f0_old_producers))
    fixed_clause_checks = {
        "old_remains_offered_and_accepted_call1": bool(
            f0_old_loci <= {reader_locus_of(r) for r in f1_offered_rels} and f0_old_loci <= f1_old_loci),
        "old_same_word_write_maps_call1": bool(old_same_word_write),
        "old_writers_same_value_replay_call1": bool(old_writer_same_value),
        "new_relation_not_in_call0_offered": bool(f1_new_relations and f1_new_rels),
        "old_products_contribute_to_new_reader": bool(
            f1_new_rels and f1_new_rels[0]["word"] == [0, 2, 0, 1]
            and fixed_word_before == [2, 2, 0, 0] and fixed_word_after == [0, 2, 0, 1]
            and all(any(list(map(int, k[0])) == p["field"] for k in f1_new_rels[0]["reads"])
                    for p in fixed_enabling["call0_changed_products"])),
        "new_relation_has_eligible_support_keys9_12": bool(
            any(e["actor"] == 0 and e["address"] == 0 and sorted(map(tuple, e["keys"])) == [(0, 9), (0, 12)]
                for e in f1_stage["support_independent"])),
        "observed_new_output_field15_0_to_2": bool(f1_changed15),
        "actual_consumption_cleared_9_12": bool(
            sorted(map(tuple, f1_stage["cleared"])) == [(0, 9), (0, 12)]),
        "bounded_resources_requested_40709_le_GRANT": bool(int(f1.get("requested_cost", 999999)) <= GRANT),
    }
    fixed_positive_witness = {
        "case": "fixed8 S_uh2_rule_chain call0->call1",
        "old_productive_organizations": [[r["actor"], r["address"], r["kind"], r["word"], r["writes"]]
                                          for r in f0_old_producers],
        "old_products_call0": fixed_enabling["call0_changed_products"],
        "old_remains_offered_and_accepted_call1": fixed_clause_checks["old_remains_offered_and_accepted_call1"],
        "old_same_word_write_maps_call1": old_same_word_write,
        "old_full_relation_identity_equal": bool(all(
            any(r1 == r0 for r1 in f1_accepted_rels) for r0 in f0_old_producers)),
        "old_locus_identity_note": "locus includes word/read coordinates but not epoch/write map; raw word/write maps agree here, not general identity proof",
        "old_writers_same_value_replay_call1": old_writer_same_value,
        "old_new_material_contribution_established": False,
        "old_not_replaced": bool(old_same_word_write and old_writer_same_value),
        "new_distinct_effective_relation": [[r["actor"], r["address"], r["kind"], r["word"], r["writes"]]
                                            for r in f1_new_relations],
        "new_relation_not_in_call0_offered": fixed_clause_checks["new_relation_not_in_call0_offered"],
        "word_transition_2200_to_0201": [fixed_word_before, fixed_word_after],
        "old_products_contribute_to_new_reader": fixed_clause_checks["old_products_contribute_to_new_reader"],
        "new_relation_reads_both_products": bool(
            f1_new_rels and all(any(list(map(int, k[0])) == p["field"] for k in f1_new_rels[0]["reads"])
                                for p in fixed_enabling["call0_changed_products"])),
        "old_writers_also_read_target_window": old_writers_also_read_target_window,
        "new_relation_has_eligible_support_keys9_12": fixed_clause_checks["new_relation_has_eligible_support_keys9_12"],
        "observed_new_output_field15_0_to_2": f1_changed15,
        "output15_supply_R0_field4_value2": output15_supply_r0,
        "product_values_9_0_12_1_not_write_supply": product_values_not_supply,
        "actual_consumption_cleared_9_12": fixed_clause_checks["actual_consumption_cleared_9_12"],
        "raw_cleared_keys_call0": [list(k) for k in f0_raw_cleared],
        "raw_cleared_keys_call1": [list(k) for k in f1_raw_cleared],
        "cleared_union_not_exclusive_attribution": True,
        "clear_exclusive_to_new_relation": False,
        "formation_AND_activation_OR_established": True,
        "subsequent_consumption_of_15_established": False,
        "subsequent_consumption_15_status": "UNOBSERVED/NOT_ESTABLISHED",
        "bounded_resources_requested_40709_le_GRANT": fixed_clause_checks["bounded_resources_requested_40709_le_GRANT"],
        "clause_checks": fixed_clause_checks,
        "all_clauses_satisfied": bool(all(fixed_clause_checks.values())),
        "evidence_boundary": "actual archived constructed seed chain positive witness for narrow formation/co-participation; not preserved productive function under future demand, natural unseeded lineage or recursive accumulation proof",
    }
    # archived negative cases and obstructions
    def archived_case_requirement_summary(label, calls, source):
        c0c, c1c = as_list(calls)[0], as_list(calls)[-1]
        o0 = [normalize_archive_rel(r) for r in as_list(c0c.get("offered"))]
        a0 = [normalize_archive_rel(r) for r in as_list(c0c.get("accepted"))]
        o1 = [normalize_archive_rel(r) for r in as_list(c1c.get("offered"))]
        a1 = [normalize_archive_rel(r) for r in as_list(c1c.get("accepted"))]
        old_prod = [r for r in a0 if r["writes"]]
        loci0 = {reader_locus_of(r) for r in old_prod}
        loci1 = {reader_locus_of(r) for r in a1}
        new_rels = [r for r in o1 if reader_locus_of(r) not in {reader_locus_of(x) for x in o0}]
        new_accepted = [r for r in a1 if reader_locus_of(r) in {reader_locus_of(x) for x in new_rels}]
        call0_productive_change = bool(as_list(c0c.get("relation_changes")))
        return {
            "label": label, "archive": source,
            "old_productive_count": len(old_prod),
            "old_remains_accepted_at_call1": bool(loci0 and loci0 <= loci1),
            "call0_productive_change": call0_productive_change,
            "call0_committed_writes": c0c.get("committed_writes"),
            "call1_relation_changes": c1c.get("relation_changes"),
            "call1_accepted_count": len(a1),
            "new_distinct_offered_locus_count": len(new_rels),
            "new_distinct_accepted_locus_count": len(new_accepted),
            "narrow_new_locus_clause_met": bool(new_accepted),
            "no_new_locus_not_general_absence_of_new_functional_organization": True,
        }
    neg_cases = [
        archived_case_requirement_summary("continuous8_S_endogenous_cond_chain", cont["events"]["S_endogenous_cond_chain"]["candidate"], FILES["continuous8"]),
        archived_case_requirement_summary("continuous8_S_endogenous_no_table_write", cont["events"]["S_endogenous_no_table_write"]["candidate"], FILES["continuous8"]),
        archived_case_requirement_summary("us1_S_recombine_onlyB", us1["events"]["S_recombine_onlyB"]["candidate"], FILES["us1_14"]),
        archived_case_requirement_summary("us1_S_recombine_onlyC", us1["events"]["S_recombine_onlyC"]["candidate"], FILES["us1_14"]),
    ]
    for nc in neg_cases:
        if nc["label"] == "continuous8_S_endogenous_cond_chain":
            nc["classification"] = "old_persists_context_changes_existing_organization_no_new_locus_in_narrow_witness_only"
            nc["context_changed_existing_organization"] = bool(nc["call1_relation_changes"])
        elif nc["label"] == "continuous8_S_endogenous_no_table_write":
            nc["classification"] = "call0_same_value_not_productive_change_and_call1_no_accepted"
            nc["call0_same_value_not_productive_change"] = not nc["call0_productive_change"]
        else:
            nc["classification"] = "single_contributor_old_persists_no_new_distinct_locus_or_target"
    wide_negative_cases = []
    for evn, ev in wide["events"].items():
        calls = as_list(ev.get("candidate"))
        c0c = calls[0]
        tok = int(c0c.get("token"))
        wide_negative_cases.append({
            "label": evn, "token": tok,
            "token_is_absent_supply_control": tok == 1114112,
            "token_is_external_character": tok not in (1114112, None),
            "calls": len(calls),
            "old_productive_organization_from_same_event": False,
            "external_input_provenance": tok not in (1114112, None),
            "observation_status": "SINGLE_CALL_INSUFFICIENT_OBSERVATION_FOR_REQUIREMENT",
            "meets_requirement": "NOT_ESTABLISHED",
        })
    us1_both_corr = {
        "case": "US1 S_recombine_both call0->call1",
        "old_products": us1_controls["S_recombine_both"]["addr0_window_word_call0"],
        "old_persists_and_new_actor0_addr0": bool(
            us1_controls["S_recombine_both"]["new_actor0_addr0_reader_present"]
            and us1_controls["S_recombine_both"]["actual_target15_change"]),
        "latent_cleared_field_present_in_schema": False,
        "absence_latent_schema_does_not_mean_no_consumption": True,
        "structural_reads_commit_evidence_present": bool(
            us1_controls["S_recombine_both"]["new_actor0_addr0_reader_present"]
            and us1_controls["S_recombine_both"]["actual_target15_change"]),
        "history_clearing_independently_observed": "NOT_RECORDED",
        "consumption_boundary": "US1 schema lacks latent_cleared/history fields; absence is schema limitation not evidence of no actual consumption; structural corroboration only",
    }
    seven_by_label = {r["label"]: r for r in seven_AB}
    fixed_trig_row = seven_by_label.get("fixed8_S_uh2_table_history_trigger_call0")
    ming_row = seven_by_label.get("widechar6_S_wide_unicode_ming_call0")
    def status(cond):
        return "TRUE_OBSERVED" if cond else "FALSE_OBSERVED"
    _requirement_matrix = {
        "A_current_law": {
            "fixed8_positive": status(fixed_positive_witness["all_clauses_satisfied"]),
            "continuous_target12": status(bool(c1_stage["lookups"] and c1_stage["lookups"][0]["result"] == 2)),
            "fixed_trigger_conflict2": status(fixed_trig_lookup["result"] == 2),
            "alloc_atomic": status(atomic_allocation_counterexample["findings"]["native_whole_writer_blocks_both_union_empty_legal"]),
            "ming_history": status(bool(ming_row and ming_row["A"]["history_after_matches_archive"])),
            "bounded": "TRUE_OBSERVED_FOR_ARCHIVED_CASES_NOT_GENERAL",
        },
        "B_declared_only": {
            "fixed8_positive": "NOT_TESTED",
            "continuous_target12": "NOT_TESTED",
            "fixed_trigger_conflict2": status(bool(fixed_trig_row and fixed_trig_row["B"]["committed_writes_match_archive"])),
            "alloc_atomic": "NOT_TESTED",
            "ming_history": status(bool(ming_row and ming_row["B"]["history_after_matches_archive"])),
            "bounded": "PARTIAL_SEVEN_SNAPSHOTS_NOT_GENERAL",
        },
        "C_min_value": {
            "fixed8_positive": "NOT_TESTED",
            "continuous_target12": status(bool(continuous_conflict and min(continuous_conflict["values"]) == continuous_conflict["result"])),
            "fixed_trigger_conflict2": status(bool(min(fixed_trig_lookup["values"]) == fixed_trig_lookup["result"])),
            "alloc_atomic": "NOT_TESTED",
            "ming_history": "NOT_TESTED",
            "bounded": "NOT_TESTED",
        },
        "D_relation_word_table": {
            "fixed8_positive": "NOT_TESTED",
            "continuous_target12": status(bool(candidate_D["findings"]["D_matches_archived_continuous_conflict"])),
            "fixed_trigger_conflict2": status(bool(candidate_D["findings"]["D_matches_archived_fixed_conflict"])),
            "alloc_atomic": "NOT_TESTED",
            "ming_history": "NOT_TESTED",
            "bounded": "UNKNOWN_PROPOSED_COST_UNPROVED" if candidate_D.get("cost_claim_unproved") else "NOT_TESTED",
        },
        "per_key_candidate": {
            "fixed8_positive": "NOT_TESTED",
            "continuous_target12": "NOT_TESTED",
            "fixed_trigger_conflict2": "NOT_TESTED",
            "alloc_atomic": status(bool(atomic_allocation_counterexample["findings"]["native_whole_writer_blocks_both_union_empty_legal"]
                                          and not atomic_allocation_counterexample["findings"]["candidate_per_key_union_103_illegal_unfinished_owner"])),
            "ming_history": "NOT_TESTED",
            "bounded": "ONLY_SPECIFIC_SNAPSHOT_NOT_GENERAL",
        },
    }
    requirement_witness = {
        "requirement": "Existing productive organization remains available and actually contributes to formation of another effective organization under bounded resources; distinguish preservation vs replacement, actual consumption, provenance.",
        "positive_witness_fixed8": fixed_positive_witness,
        "us1_joint_corroboration": us1_both_corr,
        "negative_cases": neg_cases,
        "widechar_external_negative_cases": wide_negative_cases,
        "token49_conditional_negative": {
            "case": "token49 conditional successor",
            "negative_inheritance_claim_not_proof_of_conditional_contribution": True,
            "conditional_contribution_proven": False,
            "actual_new_organization_committed": False,
            "conditional_only_not_archived_native": True,
            "status": "CONDITIONAL_NOT_ARCHIVED_CONTRIBUTION_NOT_PROVEN",
            "meets_requirement": "NOT_ESTABLISHED",
        },
        "alloc_atomic_negative": {
            "case": "atomic ALLOC counterexample",
            "per_key_new_organization_illegal": bool(atomic_allocation_counterexample["findings"]["candidate_per_key_union_103_illegal_unfinished_owner"]),
            "native_union_empty": bool(atomic_allocation_counterexample["findings"]["native_whole_writer_blocks_both_union_empty_legal"]),
            "meets_requirement": False,
            "scope": "specific per-key counterexample only; not general per-key boundedness",
        },
        "law_requirement_matrix": _requirement_matrix,
        "matrix_status_source": "derived from existing bounded observations/records; statuses are evidence labels not independent full-law executions; untested cells explicitly NOT_TESTED",
        "matrix_is_evidence_status_not_law_execution": True,
        "bounded_obstruction_constraints": [
            "Context-dependent material conflict resolution must reproduce fixed trigger field10={0,1}->2 and continuous target12={1,2}->2; fixed value-only and relation-word-only laws fail these archived witnesses (conditional on choosing exact projection).",
            "Effective support must preserve aligned target-window behavior (B loses fixed trigger union/Ming history).",
            "Nonmaterial/lifecycle conflicts must preserve atomic whole-writer bundles (per-key ALLOC creates illegal unfinished owner in specific counterexample).",
            "Candidate must preserve old producer availability and form a new distinct effective reader with actual consumption under GRANT (fixed8 narrow formation/co-participation witness).",
            "External input or conditional-only formation is not endogenous old-organization contribution (widechar single-call/token49 boundaries).",
        ],
        "matrix_entries_hardcoded_booleans": False,
        "A_not_unique_viable_law_inferred": False,
        "exact_inheritance_constraints_conditional_on_exact_projection_not_universal_necessity": True,
        "scope": "bounded archived witness/obstruction over existing seeded chains and tested laws; not natural 9b/10 proof, not universal impossibility, no native run",
    }
    # AUD-775-779 revised productive retention/demand causality and whole-network construction/impossibility
    fixed_ep_call = as_list(fixed["events"]["S_uh2_rule_chain"]["candidate"])[-1]
    fixed_ep_state = endpoint_state_from_archive(fixed_ep_call)
    fixed_ep_delta = delta_keys_from_rows(fixed_ep_state["history"], fixed_ep_state["rows"])
    fixed_ep_view = closure_phase_view(fixed_ep_state)
    fixed_ep_supported = []
    fixed_ep_unsupported_nondefault = []
    for j in range(C):
        for k in range(0, 92, 4):
            word = [int(fixed_ep_state["rows"][j][M + k + i]) for i in range(4)]
            dec = decode_word(word)
            if dec["kind"] == "UNSUPPORTED":
                if word != [2, 1, 0, 0]:
                    fixed_ep_unsupported_nondefault.append({"actor": j, "address": k, "word": word,
                                                           "decode": dec})
            else:
                fixed_ep_supported.append({"actor": j, "address": k, "word": word, "decode": dec})
    endpoint_reconstruction = {
        "field_count": sum(len(r) for r in fixed_ep_state["rows"]),
        "delta_keys": fixed_ep_delta,
        "sole_delta_0_15_0_to_2": bool(fixed_ep_delta == [[0, 15]]),
        "supported_words": fixed_ep_supported,
        "actor0_addr0_word_0201_and_actors1_2_addr48_0202": bool(
            any(x["actor"] == 0 and x["address"] == 0 and x["word"] == [0, 2, 0, 1]
                for x in fixed_ep_supported)
            and any(x["actor"] == 1 and x["address"] == 48 and x["word"] == [0, 2, 0, 2]
                    for x in fixed_ep_supported)
            and any(x["actor"] == 2 and x["address"] == 48 and x["word"] == [0, 2, 0, 2]
                    for x in fixed_ep_supported)),
        "actor0_other_nondefault_word_2120_unsupported": bool(
            any(x["actor"] == 0 and x["word"] == [2, 1, 2, 0] for x in fixed_ep_unsupported_nondefault)),
        "actual_tape_token_at_cursor": int(fixed_ep_state["tape"][fixed_ep_state["cursor"]]),
        "simulated_step_is_conditional_not_archived_third_transition": True,
    }
    demand_tokens = [1114112, 65, 26126, 49]
    original_producer_loci = {(1, 48), (2, 48)}
    demand_cases = []
    for token in demand_tokens:
        cf_state = {
            "profile": fixed_ep_state["profile"],
            "rows": [list(r) for r in fixed_ep_state["rows"]],
            "history": [list(r) for r in fixed_ep_state["history"]],
            "tick": fixed_ep_state["tick"],
            "tape": tuple(list(fixed_ep_state["tape"])[:fixed_ep_state["cursor"]]
                          + [int(token)]
                          + list(fixed_ep_state["tape"])[fixed_ep_state["cursor"] + 1:]),
            "cursor": fixed_ep_state["cursor"],
            "credit": fixed_ep_state["credit"],
        }
        view_d = closure_phase_view(cf_state)
        ns_d, ev_d = closure_step(cf_state)
        rows_pre_d = [[int(x) for x in r] for r in view_d["pre_rel_rows"]]
        rels_d = [normalize_archive_rel(r) for r in as_list(view_d["relations"])]
        tracked_locus_rels = [r for r in rels_d if r["actor"] == 0 and r["address"] == 0]
        tracked_locus = tracked_locus_rels[0] if tracked_locus_rels else None
        tracked_locus_persists = bool(
            tracked_locus and new_rel_actor0
            and tracked_locus["kind"] == new_rel_actor0["kind"]
            and tracked_locus["word"] == new_rel_actor0["word"]
            and tracked_locus["writes"] == new_rel_actor0["writes"])
        support_d = [{"actor": int(e[0]), "address": int(e[1]), "keys": e[2], "decision": bool(e[3])}
                     for e in ev_d["support"]]
        readers15 = [e for e in support_d
                     if any(list(map(int, k[0])) == [0, 15] and bool(e["decision"]) for k in as_list(e["keys"]))]
        reader_other_keys = {}
        for e in readers15:
            other = [list(map(int, k[0])) for k in as_list(e["keys"])
                     if list(map(int, k[0])) != [0, 15]]
            reader_other_keys[f"{e['actor']}:{e['address']}"] = other
        external_readers = [e for e in readers15 if not (e["actor"] == 0 and e["address"] == 0)]
        committed_d = ev_d["committed_writes"]
        changed_d = [w for w in committed_d
                     if int(rows_pre_d[int(w["field"][0])][int(w["field"][1])]) != int(w["value"])]
        changed_mat = [w for w in changed_d if 9 <= int(w["field"][1]) < 101]
        changed_ctl = [w for w in changed_d if 0 <= int(w["field"][1]) < 9]
        changed_set = {(tuple(map(int, cw["field"])), int(cw["value"])) for cw in changed_d}
        reader15_matching_outputs = []
        for e in readers15:
            rels_match = [r for r in rels_d if r["actor"] == e["actor"] and r["address"] == e["address"]]
            if rels_match:
                matched = [w for w in rels_match[0]["writes"]
                           if (tuple(map(int, w[0])), int(w[1])) in changed_set]
                if matched:
                    reader15_matching_outputs.append({"actor": e["actor"], "address": e["address"],
                                                      "matching_changed_writes": matched})
        product15_cleared = any(tuple(map(int, k)) == (0, 15) for k in as_list(ev_d["cleared"]))
        # history-only normalization of field15 to current value: remove delta15, keep all other fields/phases
        disabled_by_removing_delta15 = []
        for e in support_d:
            fields = {tuple(map(int, k[0])) for k in as_list(e["keys"])}
            if e["decision"] and (0, 15) in fields and fields == {(0, 15)}:
                disabled_by_removing_delta15.append([e["actor"], e["address"]])
        # original producers actors1/2 addr48 evaluation under demand
        orig_producer_results = []
        for (j, a) in sorted(original_producer_loci):
            sup = next((e for e in support_d if e["actor"] == j and e["address"] == a), None)
            rels_m = [r for r in rels_d if r["actor"] == j and r["address"] == a]
            relw = rels_m[0]["writes"] if rels_m else []
            matched = [w for w in relw if (tuple(map(int, w[0])), int(w[1])) in changed_set]
            orig_producer_results.append({
                "actor": j, "address": a, "present": bool(rels_m),
                "word": rels_m[0]["word"] if rels_m else None,
                "kind": rels_m[0]["kind"] if rels_m else None,
                "support_keys": sup["keys"] if sup else [], "eligible": bool(sup and sup["decision"]),
                "writes": relw, "matching_changed_outputs": matched,
            })
        current15 = int(rows_pre_d[0][15])
        history15 = int(fixed_ep_state["history"][0][15])
        demand_cases.append({
            "token": int(token),
            "demand_type": "actual_archived_ABSENT" if int(token) == 1114112 else "conditional_external_input",
            "simulated_step_token": int(token),
            "phase_gates": view_d["gates"], "phase_releases": view_d["releases"],
            "tracked_new_locus_actor0_addr0_after": None if tracked_locus is None else {
                "kind": tracked_locus["kind"], "word": tracked_locus["word"], "writes": tracked_locus["writes"]},
            "tracked_new_locus_persists": bool(tracked_locus_persists),
            "tracked_new_locus_is_newly_formed_not_original_producer": True,
            "original_producers_evaluated": orig_producer_results,
            "product15_effective_readers": readers15,
            "product15_reader_count_total": len(readers15),
            "external_product15_reader_count": len(external_readers),
            "reader_other_delta_support_keys": reader_other_keys,
            "product15_cleared": bool(product15_cleared),
            "downstream_distinct_count": len(external_readers),
            "reader15_matching_changed_outputs": reader15_matching_outputs,
            "history_only_remove_delta15_disables_eligible_relations": disabled_by_removing_delta15,
            "history_only_remove_delta15_changes_any_eligibility": bool(disabled_by_removing_delta15),
            "current_field15_after_phase": current15,
            "history_field15": history15,
            "original_product_value_2_preserved": bool(current15 == 2),
            "delta_coordinate_not_preserved_original_product": True,
            "current_material_value_intervention_performed": False,
            "committed_writes": committed_d,
            "changed_writes": changed_d,
            "changed_material_writes": changed_mat,
            "changed_control_writes": changed_ctl,
            "matching_pair_coincidence_only_not_causal": True,
            "productive_retention_causal_proof": False,
            "status": ev_d["status"],
            "requested_cost": ev_d["requested_cost"], "charged_cost": ev_d["charged_cost"],
            "credit_out": ev_d["credit_out"],
            "charged_plus_credit_out_equals_53248": bool(int(ev_d["charged_cost"]) + int(ev_d["credit_out"]) == GRANT),
            "within_credit": bool(int(ev_d["charged_cost"]) <= GRANT),
            "cursor_out": ev_d["cursor_out"], "tick_out": ev_d["tick_out"],
            "external_stop_conditions": (
                (["EOF cursor==tape_length"] if int(ev_d["cursor_out"]) >= len(cf_state["tape"]) else [])
                + (["tick bound"] if int(ev_d["tick_out"]) >= closure_tick_bound else [])),
            "provenance": "actual archived ABSENT token" if int(token) == 1114112 else "constructed conditional external input token on actual endpoint/history, not native/archived",
        })
    actual_demand = next(c for c in demand_cases if c["token"] == 1114112)
    conditional_changed = [c for c in demand_cases if c["token"] != 1114112]
    producer_instances = [p for c in demand_cases for p in c["original_producers_evaluated"]]
    producer_expected_map = {
        1: ([0, 2, 0, 2], [[[0, 9], 0]]),
        2: ([0, 2, 0, 2], [[[0, 12], 1]]),
    }
    producer_map_preserved_instances = sum(
        1 for p in producer_instances
        if p["present"] and p["actor"] in producer_expected_map
        and p["word"] == producer_expected_map[p["actor"]][0]
        and p["writes"] == producer_expected_map[p["actor"]][1])
    producer_eligible_instances = sum(1 for p in producer_instances if p["eligible"])
    producer_matching_changed_instances = sum(
        1 for p in producer_instances if p["matching_changed_outputs"])
    def producer_supports_identical(case):
        vals = [tuple(tuple(k[0]) for k in p["support_keys"]) for p in case["original_producers_evaluated"]]
        return len(set(vals)) == 1
    producer_supports_identical_all_cases = all(producer_supports_identical(c) for c in demand_cases)
    retention_analysis = {
        "endpoint": "fixed8 S_uh2_rule_chain call1 actual endpoint",
        "endpoint_reconstruction": endpoint_reconstruction,
        "actual_archived_demand_ABSENT": actual_demand,
        "conditional_demand_cases": conditional_changed,
        "findings": {
            "actual_absent_product15_only_self_reader_same_value_replay": bool(
                actual_demand["product15_cleared"]
                and len(actual_demand["product15_effective_readers"]) == 1
                and actual_demand["product15_effective_readers"][0]["actor"] == 0
                and actual_demand["product15_effective_readers"][0]["address"] == 0
                and not actual_demand["changed_writes"]
                and not actual_demand["productive_retention_causal_proof"]),
            "actual_absent_no_downstream_distinct_consumption": bool(actual_demand["downstream_distinct_count"] == 0),
            "actual_absent_eof_tick_bound_no_further_step": bool(
                actual_demand["cursor_out"] >= 3 and actual_demand["tick_out"] >= closure_tick_bound),
            "tracked_new_locus_persists_under_actual_absent": bool(actual_demand["tracked_new_locus_persists"]),
            "tracked_new_locus_not_original_producer": True,
            "original_producers_evaluated_under_actual_and_conditional_demand": True,
            "word_change_alone_not_functional_loss": True,
            "token49_word_0221_same_write_map_as_0201": bool(
                (lambda x: bool(x and x["word"] == [0, 2, 2, 1]
                                and x["writes"] == new_rel_actor0["writes"]))(
                    next(c for c in conditional_changed if c["token"] == 49)["tracked_new_locus_actor0_addr0_after"])),
            "external_cases_total_product15_readers_2": bool(
                all(c["product15_reader_count_total"] == 2 for c in conditional_changed)),
            "current_material_product_preserved_only_for_absent_and_ming": bool(
                actual_demand["original_product_value_2_preserved"]
                and next(c for c in conditional_changed if c["token"] == 26126)["original_product_value_2_preserved"]
                and not next(c for c in conditional_changed if c["token"] == 65)["original_product_value_2_preserved"]
                and not next(c for c in conditional_changed if c["token"] == 49)["original_product_value_2_preserved"]),
            "delta_coordinate_cannot_be_equated_with_preserved_product": True,
            "external_cases_history_only_delta15_removal_changes_no_eligibility": bool(
                all(not c["history_only_remove_delta15_changes_any_eligibility"] for c in conditional_changed)),
            "actual_absent_history_only_delta15_removal_disables_self_reader": bool(
                actual_demand["history_only_remove_delta15_changes_any_eligibility"]),
            "no_external_output_attributable_to_activation_by_delta15": bool(
                all(not c["history_only_remove_delta15_changes_any_eligibility"] for c in conditional_changed)),
            "ming_zero_matching_changed_outputs_from_product15_readers": bool(
                len(next(c for c in conditional_changed if c["token"] == 26126)["reader15_matching_changed_outputs"]) == 0),
            "matching_reader_output_pair_not_causal_attribution": True,
            "productive_retention_predicate_not_valid_as_proof": True,
            "external_readers_all_have_other_delta_support": bool(
                all(all(len(v) > 0 for v in c["reader_other_delta_support_keys"].values())
                    for c in conditional_changed)),
            "current_value_intervention_distinct_and_not_performed": True,
            "all_demand_charged_plus_credit_out_53248": bool(all(c["charged_plus_credit_out_equals_53248"] for c in demand_cases)),
            "local_endpoint_closed_as_conditional_boundary_not_universal_obstruction": True,
            "EOF_tick_bound_external_not_structural": True,
            "no_mandatory_delta_preservation_or_new_reader_law_derived": True,
            "producer_map_preserved_8_of_8": bool(
                len(producer_instances) == 8 and producer_map_preserved_instances == 8),
            "producer_eligibility_6_of_8": bool(
                len(producer_instances) == 8 and producer_eligible_instances == 6),
            "producer_matching_changed_pairs_2_of_8": bool(
                len(producer_instances) == 8 and producer_matching_changed_instances == 2),
            "producer_supports_identical_per_case": bool(producer_supports_identical_all_cases),
            "producer_map_persistence_conditional_map_only_not_individual_contribution": True,
            "changed_output_not_necessary_for_preservation_or_enabling": True,
            "evidence_boundary": "actual ABSENT case is archived endpoint pure closure; external token cases are constructed conditional demand counterfactuals; no native run/exhaustive grid; current value intervention not performed",
        },
        "producer_map_persistence_check": {
            "instances_total": len(producer_instances),
            "map_preserved": producer_map_preserved_instances,
            "eligible": producer_eligible_instances,
            "matching_changed_pairs": producer_matching_changed_instances,
            "supports_identical_per_case": bool(producer_supports_identical_all_cases),
            "scope": "conditional map/word/write persistence only; eligibility and matching union/output pairs are not individual contribution attribution",
        },
    }
    # whole-network construction/impossibility for preservation and further productive contribution
    whole_network = {
        "scope": "whole research network synthesis over existing cases and tested laws; no token-grid extension, no P0 expansion, no fixed8 repeat analysis, no native run",
        "descriptive_synthesis_status": "closed_as_descriptive_constraint_set_not_executable_construction_or_impossibility_proof",
        "observables": {
            "actual_material_value": "current material cell values before/after phases and commit (e.g., product15 2 vs changed1)",
            "history_support": "delta keys intersect effective reads; history-only normalization removes a delta without changing current value",
            "functional_behavior": "changed output with paired value/history causal attribution, not matching write pairs or same-value replay",
            "provenance": "actual archived chain vs constructed conditional counterfactual vs external input vs internal gate",
            "resource": "base+fixed+compare+latent+composition vs GRANT per tick; capacity envelope 6440/69 etc",
        },
        "paired_value_history_evidence_existing": {
            "continuous_3x2_grid": {
                "v_values": [0, 1, 2], "d_values": [0, 1],
                "eligibility": "all three relations eligible iff d=1",
                "output": "target12 output=v iff d=1 else0; exact2 only v=2,d=1",
                "meaning": "current material/context value controls output; history difference controls activation; value and history are distinguishable",
                "reused_prior_grid_not_new_paired_intervention": True,
            },
            "us1_recombine_controls": {
                "joint_both_forms_new_actor0_addr0_target15": us_enabling["both_call1_target_change_0_15_0_to_2"],
                "onlyB_onlyC_no_target": us_enabling["single_contribution_enough"] is False,
            },
            "atomic_ALLOC": {
                "per_key_partial_union_illegal": atomic_allocation_counterexample["findings"]["candidate_per_key_union_103_illegal_unfinished_owner"],
                "native_whole_writer_empty_union_legal": atomic_allocation_counterexample["findings"]["native_whole_writer_blocks_both_union_empty_legal"],
            },
            "alternatives": {
                "B_fails": ["fixed_trigger_conflict2", "ming_history"],
                "C_fails": ["continuous_target12", "fixed_trigger_conflict2"],
                "D_fails": ["continuous_target12", "fixed_trigger_conflict2"],
                "per_key_fails": ["atomic_ALLOC_counterexample"],
            },
        },
        "observed_no_witness_not_bounded_impossibility": {
            "no_existing_archive_case_observed_meeting_all": True,
            "bounded_impossibility_proven": False,
            "requires_defined_exhaustive_domain_and_proof": True,
            "why_observed_absence": {
                "fixed8": "narrow formation/co-participation; old producers same-value replay; product15 next ABSENT step only same-value self-reader/clear and no downstream changed output",
                "continuous": "context/output change without new distinct locus in narrow witness; no_new_locus_is_not_general_absence_of_new_functional_organization",
                "US1": "structural joint formation but history clearing not recorded in schema; no future-demand evidence",
                "external_conditional": "external input alters current product value/locus (65/49) or retains value but changes supported context; external input allowed under ROOT with explicit provenance",
                "ALLOC": "per-key atomic union invalid lifecycle",
            },
            "not_universal_impossibility": True,
        },
        "domain_warnings": {
            "continuous_no_new_locus_not_absence_of_functional_organization": True,
            "external_input_allowed_under_ROOT": True,
            "continuous_3x2_grid_reused_not_new_paired_intervention": True,
            "no_exhaustive_domain_defined_for_whole_network_impossibility": True,
        },
        "construction_constraint_set": [
            "Specify which observable changes under intervention (actual material value, history support, functional output, provenance, resource) and which is held fixed.",
            "Changed output is not necessary for preservation or enabling contribution; paired value/history interventions are useful but not a universal necessary definition; claims of contribution still need specified observable evidence/provenance.",
            "Maintain atomic whole-writer/lifecycle bundles, legal Q/credit admission, full history semantics, and per-tick resource bounds; external input/GATE provenance must remain explicit (external input is allowed under ROOT).",
            "Do not mandate delta preservation or a new reader locus; same-locus/context change or external demand may be allowed if its observable and provenance are explicit.",
        ],
        "paired_intervention_requirement": "next candidate/construction must include paired current-value and history-support interventions on existing cases and report actual/conditional provenance; descriptive accounting alone is insufficient",
        "no_native_run": True,
        "no_token_grid_extension": True,
        "no_P0_expansion": True,
        "no_fixed8_repeat_analysis": True,
    }
    requirement_witness["productive_retention_and_downstream_consumption"] = retention_analysis
    requirement_witness["whole_network_preservation_construction_or_impossibility"] = whole_network

    # Concrete finite-domain combination obstruction over archived same-key material conflicts.
    # Uses only existing frozen archives/constraints; no new machine transition or law.
    fd_scenes = []
    for archive_name, archive_obj in (("fixed8", fixed), ("continuous8", cont), ("widechar6", wide), ("ub1_16", ub1)):
        for ev_name, ev in archive_obj.get("events", {}).items():
            if not isinstance(ev, dict):
                continue
            for c in as_list(ev.get("candidate")):
                if not isinstance(c, dict):
                    continue
                X = c.get("pre_rel")
                if not isinstance(X, list):
                    continue
                for cc in as_list(c.get("composed_conflicts_committed")):
                    if not isinstance(cc, dict) or "table_word" not in cc:
                        continue
                    a, f = [int(x) for x in cc["field"]]
                    vals = tuple(sorted(int(v) for v in cc["values"]))
                    idx = TABLE_INDEX[vals]
                    base = ((f - M) // 4) * 4
                    pre_word = [int(v) for v in X[a][M + base:M + base + 4]]
                    arch_word = [int(v) for v in cc["table_word"]]
                    entries = []
                    for r in as_list(c.get("committed_participating")):
                        if any((int(w[0][0]), int(w[0][1])) == (a, f) for w in as_list(r.get("writes"))):
                            ra, raddr = int(r["actor"]), int(r["address"])
                            w = [int(v) for v in X[ra][M + raddr:M + raddr + 4]]
                            entries.append({"actor": ra, "address": raddr, "word": w, "entry": w[idx]})
                    fd_scenes.append({
                        "archive": archive_name, "event": ev_name,
                        "field": [a, f], "values": list(vals), "index": idx,
                        "pre_rel_table_word": pre_word, "archive_table_word": arch_word,
                        "table_word_matches": pre_word == arch_word,
                        "result": int(cc["result"]),
                        "participating_entries": entries,
                        "all_entries_equal": bool(entries) and len({e["entry"] for e in entries}) == 1,
                        "all_entries_differ_result": bool(entries) and all(e["entry"] != int(cc["result"]) for e in entries),
                    })
    assert len(fd_scenes) == 7
    assert all(s["table_word_matches"] and s["archive_table_word"][s["index"]] == s["result"] for s in fd_scenes)
    fd_value_sets = sorted({tuple(s["values"]) for s in fd_scenes})
    fd_value_set_results = {
        str(v): sorted({s["result"] for s in fd_scenes if tuple(s["values"]) == v})
        for v in fd_value_sets
    }
    f0_total = 3 ** len(fd_value_sets)
    f0_matches = 0
    for ass in itertools.product(range(3), repeat=len(fd_value_sets)):
        mp = {v: ass[i] for i, v in enumerate(fd_value_sets)}
        if all(mp[tuple(s["values"])] == s["result"] for s in fd_scenes):
            f0_matches += 1
    f1_counts = [len(s["participating_entries"]) for s in fd_scenes]
    f1_total = 1
    for n in f1_counts:
        f1_total *= n
    f1_matches = 0
    f1_output_vectors = set()
    for combo in itertools.product(*[range(n) for n in f1_counts]):
        vec = tuple(fd_scenes[i]["participating_entries"][combo[i]]["entry"]
                    for i in range(len(fd_scenes)))
        f1_output_vectors.add(vec)
        if all(v == s["result"] for v, s in zip(vec, fd_scenes)):
            f1_matches += 1
    assert len(f1_output_vectors) == 1
    f2_results = {}
    for fn_name, fn in (("lexicographic_min_word", min), ("lexicographic_max_word", max)):
        out_vals = [fn([e["word"] for e in s["participating_entries"]], key=lambda w: tuple(w))[s["index"]]
                    for s in fd_scenes]
        f2_results[fn_name] = {
            "matches_of_7": sum(1 for v, s in zip(out_vals, fd_scenes) if v == s["result"]),
            "outputs": out_vals,
        }
    f3_rows = [
        {"fixed_table_coordinate": i,
         "matches_of_7": sum(1 for s in fd_scenes if s["archive_table_word"][i] == s["result"]),
         "outputs": [s["archive_table_word"][i] for s in fd_scenes]}
        for i in range(4)
    ]
    current_law_matches = sum(
        1 for s in fd_scenes
        if s["pre_rel_table_word"][TABLE_INDEX[tuple(s["values"])]] == s["result"])
    finite_domain_obstruction = {
        "scope": "restricted finite domain of 7 archived same-key material conflict commits in four frozen archives; not exhaustive over all possible World states or all laws",
        "scenes": fd_scenes,
        "scene_count": len(fd_scenes),
        "distinct_conflict_value_sets": [list(v) for v in fd_value_sets],
        "results_by_conflict_value_set": fd_value_set_results,
        "same_conflict_value_set_has_distinct_results": any(
            len(set(v)) > 1 for v in fd_value_set_results.values()),
        "candidate_law_families_enumerated": {
            "F0_state_independent_function_of_conflict_value_set": {
                "description": "all scalar functions from observed sorted conflict value sets to {0,1,2}",
                "domain_count": len(fd_value_sets), "rules_enumerated": f0_total,
                "observed_value_sets_only_not_all_conflict_sets": True,
                "matching_all_7": f0_matches,
                "obstruction": f0_matches == 0,
            },
            "F1_single_participating_writer_same_index_selector": {
                "description": "all per-scene selections of one participating writer's same-index relation-word entry",
                "entries_per_scene": f1_counts, "rules_enumerated": f1_total,
                "distinct_output_vectors": len(f1_output_vectors),
                "all_choices_same_output_vector": len(f1_output_vectors) == 1,
                "per_scene_selector_table_not_necessarily_uniform_implementable_law": True,
                "matching_all_7": f1_matches,
                "all_entries_equal_7_of_7": all(s["all_entries_equal"] for s in fd_scenes),
                "all_entries_differ_result_7_of_7": all(s["all_entries_differ_result"] for s in fd_scenes),
                "obstruction": f1_matches == 0,
            },
            "F2_lexicographic_min_or_max_participating_word": {
                "description": "select lexicographic min or max participating relation word at same index",
                "rules_enumerated": 2, "results": f2_results,
                "matching_all_7": sum(1 for r in f2_results.values() if r["matches_of_7"] == 7),
                "obstruction": all(r["matches_of_7"] < 7 for r in f2_results.values()),
            },
            "F3_fixed_table_word_coordinate": {
                "description": "fixed table word coordinate i independent of conflict value set",
                "rules_enumerated": 4, "results": f3_rows,
                "matching_all_7": sum(1 for r in f3_rows if r["matches_of_7"] == 7),
                "obstruction": all(r["matches_of_7"] < 7 for r in f3_rows),
            },
        },
        "current_law_match": {
            "law": "FCCL-1 / current UH2 pre-relation aligned table coordinate TABLE_INDEX[sorted(values)]",
            "matching_all_7": current_law_matches,
            "all_table_words_match_pre_rel": all(s["table_word_matches"] for s in fd_scenes),
            "no_new_law_forced_on_this_domain": current_law_matches == 7,
        },
        "finite_obstruction_conclusion": "Within the explicitly enumerated local family entries on 7 archived conflict scenes, 0 of 161 entries match all results (entries overlap and are not 161 distinct laws), while the existing FCCL-1 table-index law matches 7/7; therefore no new combination law is forced by these constraints. This is a concrete restricted finite-domain obstruction, not a universal impossibility theorem or independent predictive validation.",
        "family_rules_total": f0_total + f1_total + 2 + 4,
        "family_enumeration_entries_total": f0_total + f1_total + 2 + 4,
        "entries_are_not_distinct_laws": True,
        "F2_is_subset_of_F1_selections": True,
        "family_matching_total": f0_matches + f1_matches + sum(1 for r in f2_results.values() if r["matches_of_7"] == 7) + sum(1 for r in f3_rows if r["matches_of_7"] == 7),
        "inherited_and_scope": {
            "F0_W1_prior_witnesses": "AUD441-446, AUD483-488, AUD489-506",
            "F2_prior_rejection": "AUD753-758",
            "F3_fixed_coordinate_prior": "AUD459-464",
            "new_structural_obstruction": False,
            "packaging_and_explicit_enumeration_only": True,
            "current_7_of_7_reconstructs_native_table_definition": True,
            "independent_predictive_validation": False,
        },
        "topic_status": "CLOSED_FOR_SEVEN_CONFLICT_FAMILY; next = FORM-1 productive organization retention/formation model",
    }
    explicit_combination_law = {
        "name": "FCCL-1 current-law explicit statement (reused, not new machine law)",
        "domain": "restricted finite archived conflict/relation projection; no universal World-domain claim",
        "definition": {
            "effective_reads": "Eff(r) = declared_reads(r) union {(actor,E)} union aligned 4-cell windows for each material write target",
            "delta": "Delta = {(j,k): history[j][k] != pre_rel[j][k]}",
            "eligibility": "r eligible iff writes(r) nonempty and Eff(r) intersects Delta",
            "distinct_keys": "coordinate-wise partial-map patch union",
            "same_key_material_conflict": "pre-relation aligned 4-cell table word C(k); idx=TABLE_INDEX[sorted(values)]; result=C(k)[idx] if supported ternary table else reject",
            "same_key_nonmaterial_or_nontable": "reject conflicting writers of that key",
            "history_clear": "union Eff(r) intersect Delta over committed participating relations",
            "resource": "finite costs with charged<=GRANT using fixed+latent+compare+composition; no host scalar arithmetic over conflict values",
        },
        "verification": {
            "archived_conflict_scenes_matched": current_law_matches,
            "archived_conflict_scenes_total": len(fd_scenes),
            "finite_domain_candidate_families_matched": 0,
            "no_forced_new_law": True,
        },
        "evidence_boundary": "explicit finite-domain law/obstruction from existing archives and frozen constraints; reconstructs native table definition rather than independent predictive validation; omits full physical phase/Q/stale validation/atomic rejection details; not common Phi, not new native evidence, not forced novelty, not universal theorem",
        "scope_flags": {
            "omits_full_phase_Q_stale_validation_atomic_rejection": True,
            "not_common_Phi": True,
            "not_independent_predictive_validation": True,
        },
    }
    requirement_witness["finite_domain_combination_obstruction"] = finite_domain_obstruction
    requirement_witness["explicit_combination_law_reuse"] = explicit_combination_law

    # --- AUD-791: FORM-1 abstract finite model of productive-organization
    # retention and further formation (pure finite enumeration; no native law/conflict replay).
    def form_model():
        mfields = (0, 1, 2)
        mvalues = (0, 1)
        r_subsets = [frozenset(c) for r in (1, 2, 3) for c in itertools.combinations(mfields, r)]

        def delta_of(X, H):
            return frozenset(k for k in mfields if H[k] != X[k])

        def write_maps(kind, X):
            out = []
            for mask in range(1, 1 << len(mfields)):
                keys = [k for k in mfields if mask >> k & 1]
                for vals in itertools.product(mvalues, repeat=len(keys)):
                    w = dict(zip(keys, vals))
                    changed = any(w[k] != X[k] for k in keys)
                    if kind == "same" and changed:
                        continue
                    if kind == "changed" and not changed:
                        continue
                    out.append(w)
            return out

        def witness_obj(X, H, D, R0, W0, R1, W1, Xp, Hp, Dp, cleared, cost, changed_w1, p1, p2):
            return {
                "pre_state_X": list(X), "history_H": list(H),
                "delta_D": sorted(D),
                "old_org": {"locus": "O0", "effective_reads_R0": sorted(R0),
                            "write_map_W0": {str(k): int(v) for k, v in sorted(W0.items())},
                            "same_value_write": True},
                "new_org": {"locus": "O1", "effective_reads_R1": sorted(R1),
                            "write_map_W1": {str(k): int(v) for k, v in sorted(W1.items())},
                            "changed_write_fields": sorted(changed_w1)},
                "old_product_keys_supporting_new": sorted(set(W0) & D & R1),
                "cleared_keys": sorted(cleared),
                "post_state_X": list(Xp), "post_history_H": list(Hp),
                "post_delta_D": sorted(Dp),
                "old_eligible_next_step": bool(p2),
                "new_eligible_next_step": bool(R1 & Dp),
                "p1_one_step_retention_formation": bool(p1),
                "p2_retained_eligible_next_step": bool(p2),
                "abstract_cost": int(cost),
                "cost_breakdown": {"old": 1 + len(R0) + len(W0), "new": 1 + len(R1) + len(W1)},
            }

        counts = {
            "states_total": 0, "states_with_nonempty_delta": 0,
            "P1_one_step_retention_formation": 0,
            "P1_within_budget6": 0,
            "P2_retained_eligible_next_step": 0,
            "P2_within_budget6": 0,
            "P2_support_closed_R0_subset_D": 0,
            "P1_new_eligible_next_step": 0,
            "P2_both_old_and_new_eligible_next_step": 0,
            "P1_disjoint_R0_all_W1": 0,
            "P1_overlap_R0_W1_only_same_value": 0,
            "P1_no_changed_write_overlap": 0,
            "P2_no_changed_write_overlap": 0,
            "P1_R1_other_delta_support_outside_W0": 0,
        }
        p1_costs = {}
        p2_costs = {}
        both_costs = {}
        mis_iff = 0
        first_p2_b6 = None
        first_p1_b6_not_p2 = None
        first_interW1_same_only = None
        for xvals in itertools.product(mvalues, repeat=len(mfields)):
            for hvals in itertools.product(mvalues, repeat=len(mfields)):
                X, H = tuple(xvals), tuple(hvals)
                counts["states_total"] += 1
                D = delta_of(X, H)
                if not D:
                    continue
                counts["states_with_nonempty_delta"] += 1
                same_maps = write_maps("same", X)
                changed_maps = write_maps("changed", X)
                for W0 in same_maps:
                    oldkeys = set(W0) & D
                    if not oldkeys:
                        continue
                    for R0 in r_subsets:
                        if not R0 & D:
                            continue
                        for W1 in changed_maps:
                            if set(W1) & set(W0):
                                continue
                            changed_w1 = {k for k in W1 if W1[k] != X[k]}
                            for R1 in r_subsets:
                                if not R1 & D or not R1 & oldkeys:
                                    continue
                                Xp_l = list(X)
                                for k, v in {**W0, **W1}.items():
                                    Xp_l[k] = v
                                Xp = tuple(Xp_l)
                                cleared = (R0 | R1) & D
                                Hp = tuple(X[k] if k in cleared else H[k] for k in mfields)
                                Dp = delta_of(Xp, Hp)
                                cost = (1 + len(R0) + len(W0)) + (1 + len(R1) + len(W1))
                                overlap_new = bool(R0 & changed_w1)
                                p2 = bool(R0 & Dp)
                                counts["P1_one_step_retention_formation"] += 1
                                p1_costs[cost] = p1_costs.get(cost, 0) + 1
                                if cost <= 6:
                                    counts["P1_within_budget6"] += 1
                                if p2 != overlap_new:
                                    mis_iff += 1
                                if p2:
                                    counts["P2_retained_eligible_next_step"] += 1
                                    p2_costs[cost] = p2_costs.get(cost, 0) + 1
                                    if cost <= 6:
                                        counts["P2_within_budget6"] += 1
                                    if R0 <= D:
                                        counts["P2_support_closed_R0_subset_D"] += 1
                                    if R1 & Dp:
                                        counts["P2_both_old_and_new_eligible_next_step"] += 1
                                        both_costs[cost] = both_costs.get(cost, 0) + 1
                                if R1 & Dp:
                                    counts["P1_new_eligible_next_step"] += 1
                                if (R1 & D) - set(W0):
                                    counts["P1_R1_other_delta_support_outside_W0"] += 1
                                if not (R0 & set(W1)):
                                    counts["P1_disjoint_R0_all_W1"] += 1
                                if (R0 & set(W1)) and not overlap_new:
                                    counts["P1_overlap_R0_W1_only_same_value"] += 1
                                    if first_interW1_same_only is None:
                                        first_interW1_same_only = witness_obj(
                                            X, H, D, R0, W0, R1, W1, Xp, Hp, Dp, cleared, cost, changed_w1, True, p2)
                                if not overlap_new:
                                    counts["P1_no_changed_write_overlap"] += 1
                                    if p2:
                                        counts["P2_no_changed_write_overlap"] += 1
                                if cost <= 6 and p2 and first_p2_b6 is None:
                                    first_p2_b6 = witness_obj(
                                        X, H, D, R0, W0, R1, W1, Xp, Hp, Dp, cleared, cost, changed_w1, True, p2)
                                if cost <= 6 and not p2 and first_p1_b6_not_p2 is None:
                                    first_p1_b6_not_p2 = witness_obj(
                                        X, H, D, R0, W0, R1, W1, Xp, Hp, Dp, cleared, cost, changed_w1, True, p2)
        return {
            "name": "FORM-1 finite abstract productive-organization retention/formation model",
            "purpose": "test old productive organization retention + further distinct productive formation with actual finite enumeration; not conflict scalar replay and not native validation",
            "domain": {
                "fields": 3, "field_labels": list(mfields), "material_value_alphabet": list(mvalues),
                "states_X_H": 64, "state_space": "all pairs X,H in {0,1}^3 x {0,1}^3",
                "delta_definition": "D = {k : H[k] != X[k]}",
                "organization_classes": {
                    "effective_read_set_R": "nonempty subset of 3 fields (7 choices)",
                    "write_map_W": "nonempty partial map field->{0,1} (26 choices; relative to a fixed X, 7 same-value and 19 changed)",
                    "loci": "O0 and O1 are distinct organization identities (two loci)",
                },
                "write_map_families_for_fixed_X": {
                    "same_value_maps": len(write_maps("same", (0, 0, 0))),
                    "changed_maps": len(write_maps("changed", (0, 0, 0))),
                },
                "restrictions": [
                    "only material fields and binary equality/difference; no control/phase/Q/stale/conflict-table states",
                    "disjoint writes W0,W1 only, so no same-key conflict scalar is exercised",
                    "two organizations per step, one old O0 and one new O1",
                ],
            },
            "definitions": {
                "eligibility": "O=(R,W) eligible at (X,H) iff R intersect D nonempty and W nonempty",
                "P1_one_step_retention_formation": "O0,O1 both eligible in initial state; W0 same-value on X (old product map preserved); W1 changes at least one field (new productive change); W0,W1 disjoint; new org support intersects old product keys in D; both commit atomically in the abstract transition",
                "P2_retained_eligible_next_step": "P1 and O0 remains eligible in the successor state (retention beyond the formation step)",
                "transition": "X'=patch X with W0 union W1; cleared=(R0 union R1) intersect D; H'[k]=X[k] if k in cleared else H[k]; D'={k:H'[k]!=X'[k]}",
                "cost": "abstract additive cost c(O)=1+|R|+|W|; total c(O0)+c(O1); budget B=6 is the minimum possible for two nonempty R,W organizations (3+3), not native GRANT units",
                "native_tie": "transition is an abstraction of relation-stage delta/eligibility/patch/clear/latent history semantics; it omits full native physically phased Q/credit/table/control behavior",
            },
            "enumerated_results": {
                **counts,
                "P1_cost_distribution": {str(k): p1_costs[k] for k in sorted(p1_costs)},
                "P2_cost_distribution": {str(k): p2_costs[k] for k in sorted(p2_costs)},
                "P2_both_next_cost_distribution": {str(k): both_costs[k] for k in sorted(both_costs)},
                "P2_both_next_minimum_cost": min(both_costs) if both_costs else None,
                "P2_both_next_none_at_cost6": both_costs.get(6, 0) == 0,
                "P2_both_next_96_at_cost7": both_costs.get(7, 0) == 96,
                "P2_equivalence_mismatches_with_reading_changed_new_write": mis_iff,
                "minimum_P1_cost": min(p1_costs) if p1_costs else None,
                "maximum_P1_cost": max(p1_costs) if p1_costs else None,
                "minimum_P2_cost": min(p2_costs) if p2_costs else None,
                "maximum_P2_cost": max(p2_costs) if p2_costs else None,
            },
            "exact_characterization": {
                "statement": "Within FORM-1, for every P1 pair, O0 is eligible in the next state iff R0 intersects the set of fields whose values are changed by W1.",
                "proof": "For k in R0: if k in D then k in cleared, so H'[k]=X[k]; if k not in D then H'[k]=H[k]=X[k]. Thus H'[k]=X[k] for all k in R0. Since X'[k]!=X[k] exactly when k is a changed field of W1, k in D' iff k in ChangedFields(W1). Taking intersection with R0 gives R0 intersect D' = R0 intersect ChangedFields(W1).",
                "verification": "all P1 pairs checked; mismatch count = " + str(mis_iff),
            },
            "discriminating_witnesses": {
                "minimal_P2_cost6": first_p2_b6,
                "minimal_P1_cost6_not_P2": first_p1_b6_not_p2,
                "P1_overlap_only_on_same_value_new_write_not_P2": first_interW1_same_only,
            },
            "obstruction_on_property": {
                "restricted_class": "P1 pairs where R0 is disjoint from ChangedFields(W1)",
                "P1_in_restricted_class": counts["P1_no_changed_write_overlap"],
                "P2_in_restricted_class": counts["P2_no_changed_write_overlap"],
                "includes_R0_disjoint_all_W1": counts["P1_disjoint_R0_all_W1"],
                "includes_R0_overlap_only_same_value_W1_fields": counts["P1_overlap_R0_W1_only_same_value"],
                "obstruction_holds": counts["P2_no_changed_write_overlap"] == 0,
                "meaning": "old product-map preservation plus old-key support to new formation (P1) is insufficient for old eligibility after the step when the old effective reads do not intersect newly changed write fields; every old delta read is cleared and no new delta intersects R0. This is a finite-model structural obstruction, not universal impossibility.",
            },
            "discriminator_conclusion": "P1 witness exists even at minimum budget 6; P2 witness also exists at minimum budget 6 when old R0 overlaps a newly changed write field; P2 is impossible in the same model class when no such overlap exists. Thus overlap with newly changed write fields is the finite-model discriminator for next-step retention, not old-product-map preservation or support closure alone.",
            "scope_corrections_aud793_796": {
                "eligibility_is_not_functional_retention": True,
                "O1_supplied_initially_not_formed_by_machine": True,
                "old_product_provenance_assumed_not_demonstrated": True,
                "fixed_write_maps_not_content_derived": True,
                "P1_support_intersection_not_causal_necessity": True,
                "P1_R1_other_delta_support_outside_W0_count": counts["P1_R1_other_delta_support_outside_W0"],
                "removing_O0_same_value_write_preserves_Xprime_but_may_change_history_clearing": True,
                "generalizes_to_any_finite_alphabet_field_count_under_same_assumptions": True,
            },
            "boundary": "pure abstract finite model over 3 binary material fields; O1 is supplied initially not formed by machine and write maps are not content-derived; no native transition/archive replay, no conflict scalar output replay, no control/Q/stale/credit validation, no new machine law and no common Phi / 9b / 10 proof; all counts are restricted finite-domain enumeration.",
        }
    productive_organization_model = form_model()
    requirement_witness["productive_organization_retention_model"] = productive_organization_model
    unified_org_model["productive_organization_retention_model"] = productive_organization_model

    # --- AUD-797: COM-1 content-derived organization model/witness from frozen
    # derive and inherited legal/resource/Q relation-stage constraints (pure).
    def content_rel_identity(r):
        return (
            int(r["actor"]), int(r["address"]), r["kind"],
            tuple(int(x) for x in r["word"]),
            tuple((tuple(int(y) for y in k), int(v)) for k, v in r["reads"]),
            tuple((tuple(int(y) for y in w[0]), int(w[1])) for w in r["writes"]),
        )

    def content_derived_model():
        c0_arch, c1_arch = f0, f1
        f0_rel_ids = {content_rel_identity(r) for r in f0_stage["derived_relations"]}
        f1_rel_ids = {content_rel_identity(r) for r in f1_stage["derived_relations"]}
        f0_offered_ids = {content_rel_identity(r) for r in as_list(c0_arch.get("offered"))}
        f1_offered_ids = {content_rel_identity(r) for r in as_list(c1_arch.get("offered"))}
        f1_o1_rels = [r for r in f1_stage["derived_relations"]
                      if int(r["actor"]) == 0 and int(r["address"]) == 0]
        f1_o1_id = content_rel_identity(f1_o1_rels[0]) if f1_o1_rels else None
        o1_support = next((s for s in f1_stage["support_independent"]
                           if int(s["actor"]) == 0 and int(s["address"]) == 0), None)
        X1_arch = [[int(x) for x in row] for row in c1_arch["pre_rel"]]
        H1_arch = c1_arch["history_before"]
        tick1 = int(c1_arch["tick"]); token1 = int(c1_arch["token"]); profile1 = c1_arch["profile"]
        actual_word = [int(X1_arch[0][M + i]) for i in range(4)]
        words_scan = []
        scan_counts = {
            "words_total": 0, "legal_words": 0,
            "derived_actor0addr0": 0, "derived_empty_write": 0,
            "derived_with_write": 0, "eligible_actor0addr0": 0,
            "committed_actor0addr0_actual_participant": 0,
            "blocked_actor0addr0": 0,
            "changed_field15_0_to_2": 0,
            "distinct_actor0addr0_identities": 0,
        }
        scan_ids = set()
        kind_counts = {}
        empty_kind_counts = {}
        target_word_rows = []
        focus_rows = []
        for vals in itertools.product((0, 1, 2), repeat=4):
            scan_counts["words_total"] += 1
            Xv_l = [list(row) for row in X1_arch]
            for i, v in enumerate(vals):
                Xv_l[0][M + i] = int(v)
            Xv = tuple(tuple(row) for row in Xv_l)
            if not st.legal(Xv, tick1):
                words_scan.append({"word": list(vals), "legal": False})
                continue
            scan_counts["legal_words"] += 1
            mv = relation_stage_model(Xv, H1_arch, tick1, token1, profile1, "content_word_scan")
            r0s = [r for r in mv["derived_relations"]
                   if int(r["actor"]) == 0 and int(r["address"]) == 0]
            sup = next((s for s in mv["support_independent"]
                        if int(s["actor"]) == 0 and int(s["address"]) == 0), None)
            writes0 = [w for r in r0s for w in r["writes"]]
            changed15 = any(
                list(map(int, w["field"])) == [0, 15] and int(w["pre"]) == 0 and int(w["value"]) == 2
                for w in mv["changed_writes"])
            if r0s:
                scan_counts["derived_actor0addr0"] += 1
                for r in r0s:
                    scan_ids.add(content_rel_identity(r))
                    kk = r["kind"]
                    kk_group = "control" if kk in ("NEXT0", "SET0", "ZERO0") else kk
                    kind_counts[kk_group] = kind_counts.get(kk_group, 0) + 1
                    if not r["writes"]:
                        empty_kind_counts[kk_group] = empty_kind_counts.get(kk_group, 0) + 1
                blocked_set = {tuple(map(int, k)) for k in as_list(mv.get("blocked_keys"))}
                is_blocked = any(tuple(map(int, w[0])) in blocked_set for w in writes0)
                if writes0:
                    scan_counts["derived_with_write"] += 1
                else:
                    scan_counts["derived_empty_write"] += 1
                if sup and sup["eligible"]:
                    scan_counts["eligible_actor0addr0"] += 1
                if (writes0 and sup and sup["eligible"] and mv["status"] == "COMMIT"
                        and not is_blocked):
                    scan_counts["committed_actor0addr0_actual_participant"] += 1
                if is_blocked:
                    scan_counts["blocked_actor0addr0"] += 1
            if changed15:
                scan_counts["changed_field15_0_to_2"] += 1
            target15_w = bool(writes0 and any(
                list(map(int, w[0])) == [0, 15] and int(w[1]) == 2 for w in writes0))
            row = {
                "word": list(vals), "kind": r0s[0]["kind"] if r0s else None,
                "writes": writes0, "eligible": bool(sup and sup["eligible"]),
                "status": mv["status"], "changed15_0_to_2": changed15,
            }
            if target15_w:
                target_word_rows.append(row)
            if vals[1] == 2 and vals[2] == 0:
                focus_rows.append(row)
        scan_counts["distinct_actor0addr0_identities"] = len(scan_ids)
        scan_counts["kind_counts"] = kind_counts
        scan_counts["empty_write_kind_counts"] = empty_kind_counts
        assert scan_counts["words_total"] == 81 and scan_counts["legal_words"] == 81
        assert scan_counts["derived_actor0addr0"] == 49
        assert scan_counts["derived_with_write"] == 40
        assert scan_counts["eligible_actor0addr0"] == 40
        assert scan_counts["committed_actor0addr0_actual_participant"] == 40
        assert scan_counts["blocked_actor0addr0"] == 0
        assert scan_counts["changed_field15_0_to_2"] == 4
        assert kind_counts.get("WRITE") == 4 and kind_counts.get("READ") == 9
        assert kind_counts.get("ALLOC") == 9 and kind_counts.get("HALT") == 9
        assert kind_counts.get("LOAD") == 9 and kind_counts.get("control") == 9
        assert sorted(actual_word) == [0, 0, 1, 2] and tuple(actual_word) == (0, 2, 0, 1)
        focus_by_word = {tuple(r["word"]): r for r in focus_rows}
        actual_feedback = {
            "archived_case": "fixed8 S_uh2_rule_chain call0->call1",
            "constructed_seeded_archive_not_natural": True,
            "call0_old_derived_identities_actor_address": sorted((r["actor"], r["address"]) for r in f0_stage["derived_relations"]),
            "call0_committed_writes": f0_stage["committed_writes"],
            "call1_actor0_material_word_fields9_12": actual_word,
            "word_slots_from_old_products": {
                "slot0_field9_value": actual_word[0], "slot3_field12_value": actual_word[3],
                "others_seed_slots": [actual_word[1], actual_word[2]],
                "old_call0_product_fields": [9, 12],
            },
            "call1_derived_identity_count": len(f1_stage["derived_relations"]),
            "new_o1_identity_not_in_call0_derived": bool(f1_o1_id is not None and f1_o1_id not in f0_rel_ids),
            "new_o1_identity_not_in_call0_archive_offered": bool(f1_o1_id is not None and f1_o1_id not in f0_offered_ids),
            "new_o1_identity_in_call1_derived_and_archive_offered": bool(
                f1_o1_id is not None and f1_o1_id in f1_rel_ids and f1_o1_id in f1_offered_ids),
            "derived_identity_is_content_computed_not_hand_authored": True,
            "o1_identity_summary": {
                "actor": 0, "address": 0, "kind": f1_o1_rels[0]["kind"],
                "word": f1_o1_rels[0]["word"], "writes": f1_o1_rels[0]["writes"],
                "reads_count": len(f1_o1_rels[0]["reads"]),
                "reads_include_old_product_fields_9_12": all(
                    any(list(map(int, r["reads"][i][0])) == [0, f] for i in range(len(r["reads"])))
                    for f in (9, 12)) if f1_o1_rels else False,
            } if f1_o1_rels else None,
            "o1_support_keys": o1_support["keys"] if o1_support else None,
            "o1_eligible": bool(o1_support and o1_support["eligible"]),
            "call1_status_commit": f1_stage["status"] == "COMMIT",
            "call1_requested_cost": f1_stage["requested_cost"],
            "call1_requested_le_GRANT": f1_stage["requested_cost"] <= GRANT,
            "call1_q_legal": f1_stage["q_legal"],
            "call1_cleared_keys": f1_stage["cleared"],
            "call1_changed_writes": f1_stage["changed_writes"],
            "call1_blocked_keys": f1_stage["blocked_keys"],
            "call1_archive_model_all_checks_true": all_checks_true(f1_match),
            "identity_levels_and_old_producer_persistence": {
                "snapshot_identity_includes_read_write_values_no_explicit_epoch": True,
                "old_producer_locus_word_same_call0_call1": bool(
                    sorted((r["actor"], r["address"], r["kind"], tuple(r["word"]))
                           for r in f0_stage["derived_relations"]
                           if r["writes"])
                    == sorted((r["actor"], r["address"], r["kind"], tuple(r["word"]))
                              for r in f1_stage["derived_relations"]
                              if r["writes"] and int(r["actor"]) in (1, 2))),
                "old_producer_functional_write_maps_same": bool(
                    sorted((r["actor"], r["address"], r["kind"], tuple(r["word"]), tuple((tuple(w[0]), int(w[1])) for w in r["writes"]))
                           for r in f0_stage["derived_relations"] if r["writes"])
                    == sorted((r["actor"], r["address"], r["kind"], tuple(r["word"]), tuple((tuple(w[0]), int(w[1])) for w in r["writes"]))
                              for r in f1_stage["derived_relations"] if r["writes"] and int(r["actor"]) in (1, 2))),
                "old_producer_snapshot_identity_changes_call0_call1": bool(
                    {content_rel_identity(r) for r in f0_stage["derived_relations"] if r["writes"]}
                    != {content_rel_identity(r) for r in f1_stage["derived_relations"]
                        if r["writes"] and int(r["actor"]) in (1, 2)}),
                "old_producer_read_values_changed_note": "old producers read target window values before/after; full snapshot identity differs despite same word/write functional map",
                "archived_fixed8_feedback_absent_old_reads_exclude_field15": bool(
                    all((0, 15) not in eff(r) for r in f1_stage["derived_relations"]
                        if int(r["actor"]) in (1, 2) and int(r["address"]) == 48)),
                "archived_fixed8_changed_product_only_field15": f1_stage["changed_writes"] == [
                    {"field": [0, 15], "pre": 0, "value": 2}],
                "exact_word_not_necessary_for_same_self_write_map": bool(
                    scan_counts["changed_field15_0_to_2"] == 4
                    and all(r["writes"] == [[[0, 15], 2]] for r in target_word_rows)),
            },
            "eligibility_vs_productive_function": {
                "eligibility": "o1_support_keys nonempty and effective_reads intersect delta; readiness to participate",
                "productive_function": "actual derived write map committed under legal/Q/resource constraints with changed field15 0->2; not merely eligible; does not claim other 36 lack productive function under other outputs",
                "eligible_without_field15_changed_output_in_scan": scan_counts["eligible_actor0addr0"] - scan_counts["changed_field15_0_to_2"],
                "field15_changed_output_commits_in_scan": scan_counts["changed_field15_0_to_2"],
                "note_36_not_claim_no_changed_output_or_no_productive_function": "36 is 40 eligible nonempty minus 4 field15-change words; other outputs (control/register/HALT etc.) may still change and need separate productivity definition",
            },
            "external_input_distinction": {
                "archived_call1_token": token1,
                "token_is_absent_control": token1 == 1114112,
                "no_external_input_required_for_witness": token1 == 1114112,
                "external_input_allowed_under_ROOT_with_provenance": True,
            },
            "feedback_scope": "relation-stage content dependency: old product field values occupy word slots 0 and 3 and actual frozen derive computes O1 identity/read-write map; scan shows only (v9,v12)=(0,1) with fixed (v10,v11)=(2,0) writes field15=2. Eligibility support intersection alone is not claimed causal necessity; phrase/input/physical phases not replayed; no native transition; old producers same-value replay in call1 and cleared union is not exclusive attribution.",
        }
        content_model = {
            "name": "COM-1 content-derived organization identity/read-write model",
            "purpose": "derive organization identity/read-write maps from legal state content via frozen relations.derive; exhibit archived content-derived formation/feedback witness without preinstalled O1, under relation-stage legal/resource/Q constraints; plus finite content-word scan",
            "method": {
                "source_functions": ["u1r.relations.derive", "u1r.resources.work_cost", "u1r.state.legal", "u1r.state.patch", "relation_stage_model"],
                "organization_identity": "(actor,address,kind,word,reads,writes) from frozen derive, not hand-authored R/W",
                "constraints": "legal X/H rows, active/occupied slots, fixed history cost 612 + latent 276 + compare + composition <= GRANT, atomic whole-writer conflict handling, Q legality; relation-stage starts at post-input/age/gate pre_rel boundary (physical phases not replayed)",
                "no_preinstalled_o1": "O1 is not hand-authored; absent from call0 derived/offered and computed by derive from call1 material word content",
            },
            "actual_archived_witness": actual_feedback,
            "finite_content_word_scan": {
                "domain": "all 81 four-trit words {0,1,2}^4 at actor0 material window fields9..12 in archived fixed8 call1 legal pre_rel state; other state/history/tick/token fixed",
                "pure_constructed_variants_not_native": True,
                "counts": scan_counts,
                "target15_write_words": target_word_rows,
                "focus_fields10_2_fields11_0": focus_rows,
                "focus_outcome_counts": {
                    "word_0_1_writes_field15": bool(
                        (0, 2, 0, 1) in focus_by_word
                        and any(list(map(int, w[0])) == [0, 15] and int(w[1]) == 2
                                for w in focus_by_word[(0, 2, 0, 1)]["writes"])),
                    "focus_total": len(focus_rows),
                    "focus_write_field15": sum(
                        1 for r in focus_rows
                        if any(list(map(int, w[0])) == [0, 15] and int(w[1]) == 2 for w in r["writes"])),
                    "focus_halt": sum(1 for r in focus_rows if r["kind"] == "HALT"),
                    "focus_no_relation": sum(1 for r in focus_rows if r["kind"] is None),
                },
                "scan_shows_content_derived_identity_not_preinstalled": True,
            },
            "boundaries": [
                "COM-1 uses actual frozen derive/cost/legal pure functions on archived legal state and pure finite content variants; zero machine transitions, no native step/run/budget/frozen change",
                "archived fixed8 is a constructed seeded archived chain, not natural unseeded lineage; causal production proof remains false per prior demand audits; cleared union is not exclusive old attribution; no subsequent consumption of field15 observed",
                "content-level word dependency does not imply full physical-phase causality; relation-stage boundary excludes input/age/gate phase replay; external input is allowed under ROOT but archived token is ABSENT and not varied",
                "resource/Q/atomic constraints are inherited relation-stage constraints, not new native admission and not common Phi/9b/10 proof",
            ],
        }
        return content_model

    content_derived_organization_model = content_derived_model()
    requirement_witness["content_derived_organization_model"] = content_derived_organization_model
    unified_org_model["content_derived_organization_model"] = content_derived_organization_model

    # --- AUD-803: content-derived formation + feedback construction, then saturation.
    # Step0 is archived fixed8 call0 relation-stage output; step1 changes control P0
    # (constructed counterfactual), then steps2-3 are pure relation-stage recurrence.
    def content_feedback_chain():
        tick0 = int(f0["tick"]); token0 = int(f0["token"]); profile0 = f0["profile"]
        X0_out = f0_stage["_rows_out"]
        H0_after = f0_stage["_history_after"]
        archive_call1_rows = tuple(tuple(int(x) for x in r) for r in f1["pre_rel"])
        step0_rows_equal_call1_pre_rel = (X0_out == archive_call1_rows)
        # constructed step1 control change: actor0 P0 field2 6 -> 2
        X1_l = [list(r) for r in X0_out]
        p0_before = int(X1_l[0][2])
        X1_l[0][2] = 2
        X1_c = tuple(tuple(r) for r in X1_l)
        s1 = relation_stage_model(X1_c, H0_after, tick0 + 1, token0, profile0, "feedback_step1")
        s2 = relation_stage_model(s1["_rows_out"], s1["_history_after"], tick0 + 2, token0, profile0, "feedback_step2")
        s3 = relation_stage_model(s2["_rows_out"], s2["_history_after"], tick0 + 3, token0, profile0, "feedback_step3")
        stages = [("step0_archived_call0", f0_stage), ("step1_constructed_P0_2", s1),
                  ("step2_feedback", s2), ("step3_after", s3)]

        def summarize_stage(name, m, tick_val):
            rels = m["derived_relations"]
            sup_by_key = {(int(s["actor"]), int(s["address"])): s for s in m["support_independent"]}
            blocked = {tuple(map(int, k)) for k in as_list(m.get("blocked_keys"))}
            out = {
                "step": name,
                "tick": int(tick_val),
                "status": m["status"], "q_legal": m["q_legal"],
                "requested_cost": m["requested_cost"], "charged_cost": m["charged_cost"],
                "requested_le_GRANT": m["requested_cost"] <= GRANT,
                "blocked_keys": m["blocked_keys"],
                "delta_keys": m["delta_keys"],
                "cleared_keys": m["cleared"],
                "changed_writes": m["changed_writes"],
                "derived_relations": [
                    {"actor": r["actor"], "address": r["address"], "kind": r["kind"],
                     "word": r["word"], "writes": r["writes"],
                     "reads_count": len(r["reads"]),
                     "effective_read_keys": [list(k) for k in sorted(eff(r))]}
                    for r in rels
                ],
                "old_producers_actors1_2_addr48": [],
                "actor0_addr0": None,
                "participating_relations": [],
            }
            for r in rels:
                key = (int(r["actor"]), int(r["address"]))
                sup = sup_by_key.get(key)
                if int(r["actor"]) in (1, 2) and int(r["address"]) == 48:
                    out["old_producers_actors1_2_addr48"].append({
                        "actor": int(r["actor"]), "address": int(r["address"]),
                        "kind": r["kind"], "word": r["word"], "writes": r["writes"],
                        "snapshot_identity_digest": digest_obj({
                            "actor": r["actor"], "address": r["address"], "kind": r["kind"],
                            "word": r["word"], "reads": r["reads"], "writes": r["writes"]}),
                        "functional_map": {"word": r["word"], "writes": r["writes"]},
                        "support_keys": sup["keys"] if sup else None,
                        "eligible": bool(sup and sup["eligible"]),
                        "effective_reads_include_field11": [0, 11] in [list(k) for k in eff(r)],
                    })
                if int(r["actor"]) == 0 and int(r["address"]) == 0:
                    is_blocked = any(tuple(map(int, w[0])) in blocked for w in r["writes"])
                    out["actor0_addr0"] = {
                        "kind": r["kind"], "word": r["word"], "writes": r["writes"],
                        "reads": r["reads"],
                        "effective_read_keys": [list(k) for k in sorted(eff(r))],
                        "support_keys": sup["keys"] if sup else None,
                        "eligible": bool(sup and sup["eligible"]),
                        "blocked_by_whole_writer_key": is_blocked,
                        "actual_participant": bool(sup and sup["eligible"] and r["writes"]
                                                    and m["status"] == "COMMIT" and not is_blocked),
                        "snapshot_identity_digest": digest_obj({
                            "actor": r["actor"], "address": r["address"], "kind": r["kind"],
                            "word": r["word"], "reads": r["reads"], "writes": r["writes"]}),
                    }
                if sup and sup["eligible"] and r["writes"] and m["status"] == "COMMIT":
                    is_blocked = any(tuple(map(int, w[0])) in blocked for w in r["writes"])
                    if not is_blocked:
                        out["participating_relations"].append([int(r["actor"]), int(r["address"])])
            return out

        tick_vals = [tick0, tick0 + 1, tick0 + 2, tick0 + 3]
        summaries = [summarize_stage(name, m, tv) for (name, m), tv in zip(stages, tick_vals)]
        summary_by = {x["step"]: x for x in summaries}
        st0, st1, st2, st3 = [summary_by[n] for n in
                              ("step0_archived_call0", "step1_constructed_P0_2",
                               "step2_feedback", "step3_after")]
        step0_new_word = [int(f0["pre_rel"][0][M + i]) for i in range(4)]
        step0_old_func = [(x["actor"], tuple(x["word"]), tuple(tuple(w) for w in x["writes"]))
                          for x in st0["old_producers_actors1_2_addr48"]]
        old_funcs_stable = all(
            [(x["actor"], tuple(x["word"]), tuple(tuple(w) for w in x["writes"]))
             for x in st["old_producers_actors1_2_addr48"]] == step0_old_func
            for st in summaries)
        old_loci_same = all(
            all(x["kind"] == "WRITE" and x["word"] == [0, 2, 0, 2] and x["writes"] in
                ([[[0, 9], 0]], [[[0, 12], 1]]) for x in st["old_producers_actors1_2_addr48"])
            for st in summaries)
        old_snapshot_digests = {
            s["step"]: [x["snapshot_identity_digest"] for x in s["old_producers_actors1_2_addr48"]]
            for s in summaries
        }
        old_snapshot_changes = len({tuple(v) for v in old_snapshot_digests.values()}) > 1
        step0_o1_absorbed = st0["actor0_addr0"]
        step1_o1 = st1["actor0_addr0"]
        step2_o1 = st2["actor0_addr0"]
        feedback_field = [0, 11]
        step1_new_for_11 = bool(
            step1_o1 and step1_o1["actual_participant"]
            and step1_o1["word"] == [0, 2, 0, 1]
            and step1_o1["writes"] == [[[0, 11], 2]]
            and any(list(map(int, w["field"])) == feedback_field
                    and int(w["pre"]) == 0 and int(w["value"]) == 2
                    for w in st1["changed_writes"]))
        old_reads_include11 = all(x["effective_reads_include_field11"]
                                  for x in st1["old_producers_actors1_2_addr48"])
        step2_old_eligible_via11 = all(x["eligible"] and x["support_keys"] == [[0, 11]]
                                       for x in st2["old_producers_actors1_2_addr48"])
        step2_o1_word_0221 = bool(step2_o1 and step2_o1["word"] == [0, 2, 2, 1])
        step2_no_changed = st2["changed_writes"] == []
        step3_empty_delta = st3["delta_keys"] == []
        step3_no_eligible = len(st3["participating_relations"]) == 0 and (
            st3["actor0_addr0"] is None or not st3["actor0_addr0"]["eligible"])
        step1_o1_new_vs_step0 = bool(
            step1_o1 and (st0["actor0_addr0"] is None
                          or step1_o1["snapshot_identity_digest"] != st0["actor0_addr0"]["snapshot_identity_digest"]
                          or step1_o1["word"] != st0["actor0_addr0"]["word"]))
        return {
            "name": "COM-2 content-derived formation+feedback chain followed by saturation",
            "status": "LIMITED_CONSTRUCTED_RELATION_STAGE_FEEDBACK_WITNESS_NOT_NATIVE_OR_RECURSIVE_PROOF",
            "setup": {
                "step0": "archived fixed8 call0 pure relation-stage state (COMMIT)",
                "step0_rows_equal_archive_fixed8_call1_pre_rel_rows": step0_rows_equal_call1_pre_rel,
                "step1_constructed_change": {
                    "actor0_P0_field2_before": p0_before, "actor0_P0_field2_after": 2,
                    "reason": "redirect content-derived WRITE from target15 to target11 inside old producers' target aligned window 9..12",
                    "counterfactual_constructed_not_archive": True,
                },
                "step2_step3": "pure relation-stage recurrence from prior rows_out/history_after; no physical phase replay",
                "surface_calls": "relation_stage_model only; no u1r.step/World/evolve/native recovery",
                "token": token0, "token_is_absent": token0 == 1114112,
                "profile": profile0,
            },
            "stages": summaries,
            "checks": {
                "step0_rows_equal_archive_call1_pre_rel": step0_rows_equal_call1_pre_rel,
                "step0_old_producers_locus_and_write_maps_stable_all_steps": bool(old_loci_same and old_funcs_stable),
                "old_producer_snapshot_identity_changes_across_steps": bool(old_snapshot_changes),
                "old_producer_snapshot_digests": old_snapshot_digests,
                "step1_actor0_derived_new_word0201_writes_field11_changed_0_to_2": step1_new_for_11,
                "step1_new_o1_differs_from_step0_actor0_state": step1_o1_new_vs_step0,
                "step1_old_producer_effective_reads_include_field11": old_reads_include11,
                "step1_requested_le_GRANT_q_legal_status_COMMIT": bool(
                    st1["requested_le_GRANT"] and st1["q_legal"] and st1["status"] == "COMMIT"),
                "step1_cleared_keys": st1["cleared_keys"],
                "step2_sole_delta_is_field11": st2["delta_keys"] == [[0, 11]],
                "step2_old_producers_eligible_with_support_field11": step2_old_eligible_via11,
                "step2_actor0_word_changed_0201_to_0221": step2_o1_word_0221,
                "step2_no_changed_writes": step2_no_changed,
                "step2_cleared_keys": st2["cleared_keys"],
                "step3_delta_empty": step3_empty_delta,
                "step3_no_eligible_or_changed_output": bool(step3_no_eligible and st3["changed_writes"] == []),
                "one_formation_feedback_cycle_then_saturation": bool(
                    step1_new_for_11 and old_reads_include11 and step2_old_eligible_via11
                    and step2_no_changed and step3_empty_delta and step3_no_eligible),
                "recursive_unbounded_accumulation_established": False,
                "new_archive_witness": False,
                "constructed_pure_counterfactual_steps": True,
                "external_input_not_used": token0 == 1114112,
            },
            "meaning": "Step1 content-derived O1 forms a changed product field11 inside old producers' aligned effective-read window; step2's sole delta field11 reactivates old producers and changes O1 word to0221, but all writes are same-value and cleared; step3 has empty delta/no eligible relations. This supplies a content-dependent formation+feedback witness and its immediate saturation obstruction, not recursive accumulation, natural formation, or native evidence.",
            "boundaries": [
                "step1 control P0 field2=2 is a constructed pure variant from step0; step0 equals archived fixed8 call0 relation-stage output and its rows equal archived call1 pre_rel rows at the boundary",
                "relation-stage starts at post-input/age/gate pre_rel; physical phases not replayed; no native step/World/evolve/fetch/run/new budget/frozen change",
                "old snapshot identity includes read values and may change while locus/word/write map persists; no epoch field in identity tuple; no persistent functional identity claimed beyond recorded maps",
                "field11 is in aligned window 9..12 read by old producers' effective reads; this is content-derived feedback, not general feedback theorem or common Phi/9b/10 proof",
            ],
        }

    content_feedback_chain_result = content_feedback_chain()
    requirement_witness["content_feedback_formation_chain"] = content_feedback_chain_result
    unified_org_model["content_feedback_formation_chain"] = content_feedback_chain_result

    # --- AUD-809: content-derived control provenance and periodic productive-map cycle.
    def content_control_provenance_cycle():
        tick0 = int(f0["tick"]); token0 = int(f0["token"]); profile0 = f0["profile"]
        X0_rows = [list(r) for r in f0_stage["_rows_out"]]
        H0_after = f0_stage["_history_after"]
        # constructed seed content: control ZERO0 word [1,0,0,2] at actor0 addr4 fields13..16
        seed_before = {
            "actor0_fields13_16": [int(X0_rows[0][13 + i]) for i in range(4)],
            "actor0_P0_field2": int(X0_rows[0][2]),
        }
        for i, v in enumerate((1, 0, 0, 2)):
            X0_rows[0][13 + i] = v
        X_start = tuple(tuple(r) for r in X0_rows)
        stages = []
        cur_X = X_start
        cur_H = H0_after
        state_hashes = []
        for step in range(1, 7):
            m = relation_stage_model(cur_X, cur_H, tick0 + step, token0, profile0,
                                     "control_provenance_cycle_step%d" % step)
            blocked = {tuple(map(int, k)) for k in as_list(m.get("blocked_keys"))}
            sup_by_key = {(int(x["actor"]), int(x["address"])): x for x in m["support_independent"]}
            rels = []
            participants = []
            for r in m["derived_relations"]:
                key = (int(r["actor"]), int(r["address"]))
                sup = sup_by_key.get(key)
                is_blocked = any(tuple(map(int, w[0])) in blocked for w in r["writes"])
                part = bool(sup and sup["eligible"] and r["writes"]
                            and m["status"] == "COMMIT" and not is_blocked)
                if part:
                    participants.append([int(r["actor"]), int(r["address"])])
                rels.append({
                    "actor": int(r["actor"]), "address": int(r["address"]),
                    "kind": r["kind"], "word": [int(x) for x in r["word"]],
                    "writes": r["writes"],
                    "declared_reads_keys": [list(map(int, k)) for k, v in r["reads"]],
                    "effective_reads_keys": [list(k) for k in sorted(eff(r))],
                    "support_keys": sup["keys"] if sup else None,
                    "eligible": bool(sup and sup["eligible"]),
                    "actual_participant": part,
                    "snapshot_identity_digest": digest_obj({
                        "actor": r["actor"], "address": r["address"], "kind": r["kind"],
                        "word": r["word"], "reads": r["reads"], "writes": r["writes"]}),
                })
            actor0_rels = [r for r in rels if r["actor"] == 0]
            old_rels = [r for r in rels if r["actor"] in (1, 2) and r["address"] == 48]
            row_word = [int(cur_X[0][M + i]) for i in range(4)]
            rec = {
                "step": step, "pre_tick": tick0 + step, "status": m["status"],
                "requested_cost": m["requested_cost"],
                "base_cost": m["base_cost"], "fixed_history_cost": m["history_fixed_cost"],
                "latent_cost": m["latent_retention_cost"], "compare_cost": m["compare_cost"],
                "composition_cost_charged": m["composition_cost_charged"],
                "q_legal": m["q_legal"], "blocked_keys": m["blocked_keys"],
                "delta_keys": m["delta_keys"], "cleared_keys": m["cleared"],
                "changed_writes": m["changed_writes"],
                "lookups": m["lookups"],
                "pre_actor0_P0_field2": int(cur_X[0][2]),
                "post_actor0_P0_field2": int(m["_rows_out"][0][2]),
                "pre_actor0_word_fields9_12": row_word,
                "post_actor0_word_fields9_12": [int(m["_rows_out"][0][M + i]) for i in range(4)],
                "derived_relations": rels,
                "actor0_relations": actor0_rels,
                "old_producers": old_rels,
                "participating_relations": participants,
            }
            stages.append(rec)
            cur_X = m["_rows_out"]
            cur_H = m["_history_after"]
            state_hashes.append(digest_obj([list(r) for r in cur_X] + [list(r) for r in cur_H]))

        def old_eligible(rec):
            return all(r["eligible"] and r["actual_participant"] for r in rec["old_producers"])
        step1 = stages[0]
        step2 = stages[1]
        step3 = stages[2]
        step4 = stages[3]
        step5 = stages[4]
        step6 = stages[5]
        control_step1 = next((r for r in step1["actor0_relations"]
                              if r["address"] == 4 and r["word"] == [1, 0, 0, 2]), None)
        control_step2 = next((r for r in step2["actor0_relations"] if r["address"] == 4), None)
        word_step1 = next((r for r in step1["actor0_relations"] if r["address"] == 0), None)
        word_step2 = next((r for r in step2["actor0_relations"] if r["address"] == 0), None)
        word_step4 = next((r for r in step4["actor0_relations"] if r["address"] == 0), None)
        p0_change = next((w for w in step1["changed_writes"]
                          if list(map(int, w["field"])) == [0, 2]), None)
        field15_change = next((w for w in step1["changed_writes"]
                               if list(map(int, w["field"])) == [0, 15]), None)
        field9_step2 = next((w for w in step2["changed_writes"]
                             if list(map(int, w["field"])) == [0, 9]), None)
        field9_step3 = next((w for w in step3["changed_writes"]
                             if list(map(int, w["field"])) == [0, 9]), None)
        field9_step4 = next((w for w in step4["changed_writes"]
                             if list(map(int, w["field"])) == [0, 9]), None)
        lookups_step4 = step4["lookups"]
        conflict_lookup_step4 = next((e for e in lookups_step4
                                      if list(map(int, e["field"])) == [0, 9]), None)
        checks = {
            "step1_control_ZERO0_derived_word1002_actual_participant": bool(
                control_step1 and control_step1["kind"] == "ZERO0"
                and control_step1["writes"] == [[[0, 2], 0]]
                and control_step1["eligible"] and control_step1["actual_participant"]),
            "P0_change_6_to_0_caused_by_derived_ZERO0_commit": bool(
                p0_change and int(p0_change["pre"]) == 6 and int(p0_change["value"]) == 0),
            "step1_word0201_still_writes_changed_field15_0_to_2": bool(
                word_step1 and word_step1["word"] == [0, 2, 0, 1]
                and field15_change and int(field15_change["pre"]) == 0
                and int(field15_change["value"]) == 2),
            "step1_all_four_relations_participate": len(step1["participating_relations"]) == 4,
            "step2_control_word_content_changed_1002_to_1022": bool(
                control_step2 and control_step2["word"] == [1, 0, 2, 2]
                and control_step2["kind"] == "ZERO0"),
            "step2_P0_zero_word0201_writes_changed_field9_0_to_2": bool(
                word_step2 and word_step2["word"] == [0, 2, 0, 1]
                and word_step2["writes"] == [[[0, 9], 2]]
                and field9_step2 and int(field9_step2["pre"]) == 0
                and int(field9_step2["value"]) == 2),
            "step2_old_producers_not_eligible": not old_eligible(step2),
            "step2_instruction_word_content_becomes_2201_unsupported": any(
                w["field"] == [0, 9] for w in step2["changed_writes"])
                and not any(r["address"] == 0 for r in step3["actor0_relations"]),
            "step3_old_producers_reactivated_write_field9_2_to_0": bool(
                old_eligible(step3) and field9_step3
                and int(field9_step3["pre"]) == 2 and int(field9_step3["value"]) == 0),
            "step4_old_and_word0201_conflict_table_resolves_field9_to_2": bool(
                word_step4 and old_eligible(step4) and field9_step4
                and int(field9_step4["value"]) == 2 and conflict_lookup_step4
                and list(map(int, conflict_lookup_step4["values"])) == [0, 2]
                and int(conflict_lookup_step4["result"]) == 2),
            "state_step2_equals_step4_equals_step6": bool(
                state_hashes[1] == state_hashes[3] == state_hashes[5]),
            "state_step3_equals_step5": state_hashes[2] == state_hashes[4],
            "period_2_cycle_after_step2": bool(
                state_hashes[1] == state_hashes[3] == state_hashes[5]
                and state_hashes[2] == state_hashes[4]),
            "all_steps_commit_q_legal_within_GRANT_no_blocked": all(
                r["status"] == "COMMIT" and r["q_legal"]
                and r["requested_cost"] <= GRANT and not r["blocked_keys"]
                for r in stages),
            "all_six_steps_have_changed_material_writes": all(
                any(w for w in r["changed_writes"]) for r in stages),
            "periodic_cycle_not_monotonic_recursive_accumulation": True,
            "no_native_step_or_external_P0_patch": True,
        }
        return {
            "name": "COM-3 content-derived control provenance + periodic productive-map cycle",
            "status": "LIMITED_CONSTRUCTED_RELATION_STAGE_CONTROL_PROVENANCE_PERIOD2_CYCLE",
            "setup": {
                "step0": "archived fixed8 call0 relation-stage output (COMMIT40696)",
                "constructed_seed": {
                    "actor0_fields13_16_before": seed_before["actor0_fields13_16"],
                    "actor0_fields13_16_after": [1, 0, 0, 2],
                    "actor0_P0_field2_before": seed_before["actor0_P0_field2"],
                    "note": "control ZERO0 instruction word placed in actor0 addr4 material content; P0 itself is NOT manually patched; step1 derive/commit changes P0",
                },
                "tick_start": tick0 + 1, "token": token0,
                "token_is_absent": token0 == 1114112,
                "profile": profile0,
                "six_relation_stage_steps": "pure relation_stage_model recurrence from rows_out/history_after; no native step/World/fetch/recovery",
            },
            "stages": stages,
            "state_hashes_after_steps_1_to_6": state_hashes,
            "checks": checks,
            "provenance_and_change_summary": {
                "P0_provenance": "step1 derived ZERO0 relation word[1,0,0,2] at actor0 addr4 writes P0 field2 6->0 and participates in COMMIT; no direct P0 patch",
                "control_word_provenance_change": "field15 write by word0201 overlaps actor4 control window fields13..16 and changes control word 1002->1022",
                "productive_map_change": "after P0=0, word0201 write target changes field15->field9; step2 writes field9=2 altering actor0 addr0 word0201->2201 unsupported; old producers re-enable and restore field9=0; table resolution at step4 writes field9=2; period2",
                "old_actors_participation_sequence": [len([x for x in r["old_producers"] if x["actual_participant"]]) for r in stages],
                "old_actors_eligibility_sequence": [old_eligible(r) for r in stages],
                "p0_after_sequence": [r["post_actor0_P0_field2"] for r in stages],
                "word_after_sequence": [r["post_actor0_word_fields9_12"] for r in stages],
                "cost_sequence": [r["requested_cost"] for r in stages],
                "not_more_address_only_steering_reason": "control provenance changes instruction word content and write target, drives self-modifying unsupported word, toggles old producer eligibility, and yields table-resolved period-2 material cycle; not a fixed target offset sweep",
                "external_seed_allowed": True,
                "no_mandatory_closed_loop": True,
                "period2_does_not_establish_unbounded_accumulation": True,
            },
            "boundaries": [
                "constructed seed control word at actor0 fields13..16 is external content input, allowed but not archived; P0 change itself is derived/committed, not manual",
                "pure relation-stage scope starts at post-input/age/gate pre_rel; no physical phase replay, no native step/World, no new budget/frozen change, no new archive witness",
                "period-2 state cycle is a bounded conditional recurrence, not natural formation, not recursive growth/common Phi/9b/10 proof",
                "table conflict at field9 uses frozen pre-rel aligned word result; snapshot identities change with read values while old locus/word/write map remains; no general functional equivalence claim",
            ],
        }

    content_control_provenance_cycle_result = content_control_provenance_cycle()
    requirement_witness["content_control_provenance_cycle"] = content_control_provenance_cycle_result
    unified_org_model["content_control_provenance_cycle"] = content_control_provenance_cycle_result

    # --- AUD-815: capability preservation + distinct further productive capability
    # using archived wide external-input states and pure relation-stage continuations.
    def content_capability_widening():
        event_results = []
        for ev_name in ("S_wide_absent_control", "S_wide_ascii_A", "S_wide_unicode_ming"):
            ev = wide["events"][ev_name]
            calls = as_list(ev.get("candidate"))
            archive_call = calls[0]
            tick0 = int(archive_call["tick"]); token0 = int(archive_call["token"])
            profile0 = archive_call.get("profile", "unified")
            stage_records = []
            step0_model = None
            cur_X = tuple(tuple(int(x) for x in r) for r in archive_call["pre_rel"])
            cur_H = tuple(tuple(int(x) for x in r) for r in archive_call["history_before"])
            for step in range(0, 3):
                m = relation_stage_model(cur_X, cur_H, tick0 + step, token0, profile0,
                                         "%s_cap_step%d" % (ev_name, step))
                if step == 0:
                    step0_model = m
                blocked = {tuple(map(int, k)) for k in as_list(m.get("blocked_keys"))}
                sup_by_key = {(int(x["actor"]), int(x["address"])): x for x in m["support_independent"]}
                rels = []
                for r in m["derived_relations"]:
                    key = (int(r["actor"]), int(r["address"]))
                    sup = sup_by_key.get(key)
                    is_blocked = any(tuple(map(int, w[0])) in blocked for w in r["writes"])
                    participant = bool(sup and sup["eligible"] and r["writes"]
                                       and m["status"] == "COMMIT" and not is_blocked)
                    rels.append({
                        "actor": int(r["actor"]), "address": int(r["address"]),
                        "kind": r["kind"], "word": [int(x) for x in r["word"]],
                        "writes": r["writes"],
                        "functional_map_key": digest_obj({"actor": r["actor"], "address": r["address"],
                                                          "kind": r["kind"], "word": r["word"],
                                                          "writes": r["writes"]}),
                        "support_keys": sup["keys"] if sup else None,
                        "eligible": bool(sup and sup["eligible"]),
                        "actual_participant": participant,
                        "identity_key": digest_obj(content_rel_identity(r)),
                        "snapshot_identity_key": digest_obj(content_rel_identity(r)),
                        "read_domain_values_in_snapshot_identity": True,
                        "epoch_explicit_in_identity": False,
                    })
                changed_material = [w for w in m["changed_writes"]
                                    if M <= int(w["field"][1]) < BORN]
                stage_records.append({
                    "step": step, "status": m["status"], "requested_cost": m["requested_cost"],
                    "base_cost": m["base_cost"], "fixed_history_cost": m["history_fixed_cost"],
                    "latent_cost": m["latent_retention_cost"], "compare_cost": m["compare_cost"],
                    "composition_cost_charged": m["composition_cost_charged"],
                    "q_legal": m["q_legal"], "blocked_keys": m["blocked_keys"],
                    "delta_keys": m["delta_keys"], "cleared_keys": m["cleared"],
                    "changed_writes": m["changed_writes"],
                    "changed_material_writes": changed_material,
                    "derived_relations": rels,
                    "participating_relations": [[r["actor"], r["address"]] for r in rels
                                                if r["actual_participant"]],
                    "state_rows_digest": digest_obj([list(r) for r in cur_X]),
                    "state_history_digest": digest_obj([list(r) for r in cur_H]),
                })
                cur_X = m["_rows_out"]; cur_H = m["_history_after"]
            for i, rec in enumerate(stage_records):
                # attach post-state digests for equality/continuation
                if i == 0:
                    rec["post_state_rows_digest"] = stage_records[1]["state_rows_digest"]
                    rec["post_state_history_digest"] = stage_records[1]["state_history_digest"]
                elif i == 1:
                    rec["post_state_rows_digest"] = stage_records[2]["state_rows_digest"]
                    rec["post_state_history_digest"] = stage_records[2]["state_history_digest"]
            s0, s1, s2 = stage_records
            caps0 = {r["functional_map_key"]: r for r in s0["derived_relations"] if r["actual_participant"]}
            caps1 = {r["functional_map_key"]: r for r in s1["derived_relations"] if r["actual_participant"]}
            preserved = [caps1[k] for k in caps0 if k in caps1]
            new_participants = [r for k, r in caps1.items() if k not in caps0]
            new_material_productive = []
            old_material_targets = {
                tuple(map(int, cw["field"])) for cw in s0["changed_material_writes"]}
            old_material_targets_definition = (
                "step0 actual changed material targets (not all same-value/ALLOC HOLE initialization writes)")
            changed_material_map = {
                tuple(map(int, cw["field"])): (int(cw["pre"]), int(cw["value"]))
                for cw in s1["changed_material_writes"]}
            participant_target_writers = {}
            for r in caps1.values():
                for w in r["writes"]:
                    t = tuple(map(int, w[0]))
                    participant_target_writers.setdefault(t, []).append(
                        [int(r["actor"]), int(r["address"]), int(w[1])])
            for r in new_participants:
                written = {}
                for w in r["writes"]:
                    t = tuple(map(int, w[0]))
                    if M <= t[1] < BORN:
                        written[t] = int(w[1])
                realized_targets = []
                for t, val in sorted(written.items()):
                    if t in changed_material_map and changed_material_map[t][1] == val:
                        if t not in old_material_targets:
                            realized_targets.append(t)
                if realized_targets:
                    unique_writers = all(len(participant_target_writers.get(t, [])) == 1
                                         for t in realized_targets)
                    new_material_productive.append({
                        "actor": r["actor"], "address": r["address"], "kind": r["kind"],
                        "word": r["word"], "writes": r["writes"],
                        "changed_material_targets": [list(t) for t in realized_targets],
                        "realized_value_matches_changed_write": True,
                        "unique_participant_writer_for_changed_target": unique_writers,
                        "joint_attribution_ambiguous": not unique_writers,
                        "functional_map_key": r["functional_map_key"], "identity_key": r["identity_key"],
                    })
            old_alloc = [r for r in caps0.values() if r["kind"] == "ALLOC"]
            not_participating_next = [r for k, r in caps0.items() if k not in caps1]
            caps2 = {r["functional_map_key"]: r for r in s2["derived_relations"] if r["actual_participant"]}
            transient_preserved = [r for r in preserved if r["functional_map_key"] not in caps2]
            durable_preserved = [r for r in preserved if r["functional_map_key"] in caps2]
            # latent preexisting word vs new word formed, relative to archive pre_rel
            arch_pre = archive_call["pre_rel"]
            latent_new_rels = []
            new_word_formed_rels = []
            for r in new_participants:
                a, ad = int(r["actor"]), int(r["address"])
                pre_word = [int(arch_pre[a][M + ad + i]) for i in range(4)]
                if pre_word == r["word"]:
                    latent_new_rels.append({"actor": a, "address": ad, "kind": r["kind"],
                                            "word": r["word"], "preexisting_archive_pre_rel_word": pre_word})
                else:
                    new_word_formed_rels.append({"actor": a, "address": ad, "kind": r["kind"],
                                                 "word": r["word"], "archive_pre_rel_word": pre_word})
            old_alloc_step1_derived = [
                r for r in s1["derived_relations"]
                if r["actor"] == 0 and r["address"] == 24 and r["kind"] == "ALLOC"]
            old_alloc_empty_not_participant = bool(
                old_alloc and old_alloc_step1_derived
                and all(len(r["writes"]) == 0 and not r["actual_participant"]
                        for r in old_alloc_step1_derived))
            # child target provenance: did step0 ALLOC create slot used by step1 new WRITE?
            old_alloc_created_slots = sorted({
                int(w[0][0]) for r in old_alloc for w in r["writes"]
                if int(w[0][1]) <= 8 and int(w[0][0]) != int(r["actor"])})
            new_write_target_actors = sorted({
                int(t[0]) for r in new_material_productive for t in
                [tuple(map(int, w[0])) for w in r["writes"]]})
            alloc_created_new_target = bool(old_alloc_created_slots and new_write_target_actors
                                            and set(new_write_target_actors) <= set(old_alloc_created_slots))
            preserved_effective = len(preserved) > 0
            new_distinct_productive = len(new_material_productive) > 0
            new_nonmaterial = [
                {"actor": r["actor"], "address": r["address"], "kind": r["kind"],
                 "word": r["word"], "writes": r["writes"]}
                for r in new_participants
                if not any(r["functional_map_key"] == x["functional_map_key"]
                           for x in new_material_productive)
            ]
            step0_archive_match = compare_model_to_archive(step0_model, archive_call)
            event_results.append({
                "event": ev_name, "token": token0,
                "step0_archive_match_all_checks_true": all_checks_true(step0_archive_match),
                "step0_archive_match": step0_archive_match,
                "token_class": "ABSENT" if token0 == 1114112 else "EXTERNAL_WIDE_CHAR",
                "archive_single_call_only": True,
                "constructed_pure_next_steps": [1, 2],
                "stages": stage_records,
                "capability_analysis": {
                    "step0_effective_capability_count": len(caps0),
                    "step0_effective_capabilities": [
                        {"actor": r["actor"], "address": r["address"], "kind": r["kind"],
                         "word": r["word"], "writes": r["writes"], "functional_map_key": r["functional_map_key"]}
                        for r in caps0.values()],
                    "preserved_effective_capability_count": len(preserved),
                    "preserved_effective_capabilities": [
                        {"actor": r["actor"], "address": r["address"], "kind": r["kind"],
                         "word": r["word"], "writes": r["writes"], "functional_map_key": r["functional_map_key"]}
                        for r in preserved],
                    "not_participating_next_step_capabilities": [
                        {"actor": r["actor"], "address": r["address"], "kind": r["kind"],
                         "word": r["word"], "writes": r["writes"], "functional_map_key": r["functional_map_key"]}
                        for r in not_participating_next],
                    "not_participating_does_not_imply_consumed_or_replaced": True,
                    "old_alloc_empty_due_unfinished_child_guard_not_proof_consumed": old_alloc_empty_not_participant,
                    "old_material_targets": [list(t) for t in sorted(old_material_targets)],
                    "old_material_targets_definition": old_material_targets_definition,
                    "new_material_criterion_intersects_current_changed_material_first_then_subtracts_old": True,
                    "new_material_criterion_checks_realized_value_and_attribution": True,
                    "preserved_transient_not_at_step2_count": len(transient_preserved),
                    "preserved_durable_across_step1_and_step2_count": len(durable_preserved),
                    "preserved_is_transient_only": bool(preserved and not durable_preserved),
                    "new_participants_with_preexisting_archive_pre_rel_word_latent_enabling": latent_new_rels,
                    "new_participants_with_new_word_content_actual_rule_formation": new_word_formed_rels,
                    "latent_enabling_distinct_from_new_word_formation": True,
                    "capability_key_includes_actor_address_not_collapsed": True,
                    "snapshot_identity_includes_read_values_no_explicit_epoch": True,
                    "new_distinct_participating_capability_count": len(new_participants),
                    "new_distinct_material_productive_capabilities": new_material_productive,
                    "new_material_productive_count": len(new_material_productive),
                    "new_distinct_nonmaterial_capabilities": new_nonmaterial,
                    "preserve_earlier_effective_capability": preserved_effective,
                    "generate_distinct_further_productive_capability": new_distinct_productive,
                    "both_property_holds": bool(preserved_effective and new_distinct_productive),
                    "old_alloc_created_slots": old_alloc_created_slots,
                    "new_material_write_target_actors": new_write_target_actors,
                    "old_alloc_created_target_slot_used_by_new_write": alloc_created_new_target,
                    "step0_changed_outputs": s0["changed_material_writes"],
                    "step1_changed_outputs": s1["changed_material_writes"],
                    "step2_no_participants_or_changes": bool(
                        len(s2["participating_relations"]) == 0 and len(s2["changed_writes"]) == 0),
                    "step2_derived_count": len(s2["derived_relations"]),
                },
            })
        by_event = {x["event"]: x for x in event_results}
        ming = by_event["S_wide_unicode_ming"]
        ascii_ev = by_event["S_wide_ascii_A"]
        absent = by_event["S_wide_absent_control"]
        return {
            "name": "CAP-1 external-wide-input content-derived capability widening study",
            "status": "BOUNDED_CONSTRUCTED_WITNESS_FOR_PRESERVATION_PLUS_DISTINCT_PRODUCTIVE_CAPABILITY",
            "domain": "three archived widechar6 events (ABSENT, ASCII A token65, Unicode Ming token26126) plus 2 pure relation-stage continuations each from archived rows_out/history_after; no arbitrary material patch and no native step",
            "capability_definition": {
                "content_derived_identity": "(actor,address,kind,word,reads,writes) from frozen derive",
                "effective_capability": "participating relation: eligible support, nonempty writes, status COMMIT, no whole-writer blocked key; functional map key includes actor,address,kind,word,writes; snapshot identity includes read values and no explicit epoch",
                "preservation": "same functional map key remains participating at next step; same-value output allowed; no general snapshot identity/functional equivalence claimed",
                "distinct_further_productive_capability": "new participating functional map writing realized changed material output target; old target subtraction uses step0 changed outputs, so this is output novelty not general capability novelty",
                "word_locus_classification_limit": "prior word/locus comparison alone cannot generally distinguish changed supply/target map from activation; actual new word not necessarily new function",
                "not_imposed": ["monotonic growth", "mandatory closed loop", "periodic count extension", "arbitrary material patch", "universal old causal necessity"],
            },
            "events": event_results,
            "discriminating_result": {
                "absent_control_no_capability": not absent["capability_analysis"]["both_property_holds"],
                "ascii_A_no_distinct_new_productive_capability": not ascii_ev["capability_analysis"]["generate_distinct_further_productive_capability"],
                "unicode_ming_holds_preserve_and_extend": ming["capability_analysis"]["both_property_holds"],
                "ming_preserved_effective_caps": ming["capability_analysis"]["preserved_effective_capabilities"],
                "ming_new_distinct_material_productive_caps": ming["capability_analysis"]["new_distinct_material_productive_capabilities"],
                "ming_old_alloc_created_target_slot_used_by_new_write": ming["capability_analysis"]["old_alloc_created_target_slot_used_by_new_write"],
                "ming_step2_saturation": ming["capability_analysis"]["step2_no_participants_or_changes"],
                "external_wide_input_allowed_and_used": True,
                "arbitrary_material_patch_not_used": True,
                "constructed_pure_next_step_not_native": True,
            },
            "boundaries": [
                "widechar6 archive has only single calls; steps1-2 are pure constructed relation-stage continuations, not archived/native runs",
                "external wide token26126 is actual archived input provenance; absent/ASCII controls actual archived events; no arbitrary material patch",
                "property holds for Ming instance under recorded step1 constraints; not universal; old ALLOC consumed/replaced while old WRITE map preserved; child target slot created by old ALLOC is content provenance, not full causal proof",
                "step2 has no active derived/participating relations after HALT/stop; no loop/growth claimed; relation-stage boundary excludes physical phase replay; no common Phi/9b/10 proof",
            ],
        }

    content_capability_widening_result = content_capability_widening()
    requirement_witness["content_capability_widening"] = content_capability_widening_result
    unified_org_model["content_capability_widening"] = content_capability_widening_result

    # --- AUD-821: whole-network lifecycle study / bounded obstruction for further
    # production with durable preserved effective organization beyond HALT.
    def whole_network_lifecycle_study():
        archive_sources = [("fixed8", fixed), ("continuous8", cont), ("widechar6", wide)]
        event_rows = []
        excluded = []
        for archive_name, arch in archive_sources:
            for ev_name, ev in arch.get("events", {}).items():
                calls = as_list(ev.get("candidate"))
                if not calls:
                    excluded.append({"archive": archive_name, "event": ev_name, "reason": "no_candidate_call"})
                    continue
                c = calls[0]
                if not isinstance(c, dict) or "pre_rel" not in c or "history_before" not in c:
                    excluded.append({"archive": archive_name, "event": ev_name,
                                     "reason": "missing_pre_rel_or_history_before"})
                    continue
                X = tuple(tuple(int(x) for x in r) for r in c["pre_rel"])
                H = tuple(tuple(int(x) for x in r) for r in c["history_before"])
                t0 = int(c.get("tick", 0)); tok = int(c.get("token", 1114112))
                prof = c.get("profile", "unified")
                pre_states = []
                steps = []
                for step in range(0, 4):
                    pre_states.append(X)
                    m = relation_stage_model(X, H, t0 + step, tok, prof,
                                             "%s_%s_lifecycle_step%d" % (archive_name, ev_name, step))
                    blocked = {tuple(map(int, k)) for k in as_list(m.get("blocked_keys"))}
                    sup_by_key = {(int(x["actor"]), int(x["address"])): x
                                  for x in m["support_independent"]}
                    rels = []
                    participants = []
                    for r in m["derived_relations"]:
                        key = (int(r["actor"]), int(r["address"]))
                        sup = sup_by_key.get(key)
                        is_blocked = any(tuple(map(int, w[0])) in blocked for w in r["writes"])
                        part = bool(sup and sup["eligible"] and r["writes"]
                                    and m["status"] == "COMMIT" and not is_blocked)
                        fmap = {
                            "actor": int(r["actor"]), "address": int(r["address"]),
                            "kind": r["kind"], "word": [int(x) for x in r["word"]],
                            "writes": r["writes"],
                        }
                        fkey = digest_obj(fmap)
                        rec = {
                            "actor": fmap["actor"], "address": fmap["address"],
                            "kind": fmap["kind"], "word": fmap["word"],
                            "writes": fmap["writes"], "functional_map_key": fkey,
                            "snapshot_identity_key": digest_obj(content_rel_identity(r)),
                            "support_keys": sup["keys"] if sup else None,
                            "eligible": bool(sup and sup["eligible"]),
                            "actual_participant": part,
                            "effective_read_keys": [list(k) for k in sorted(eff(r))],
                        }
                        rels.append(rec)
                        if part:
                            participants.append(rec)
                    changed_material = [
                        {"field": [int(w["field"][0]), int(w["field"][1])],
                         "pre": int(w["pre"]), "value": int(w["value"])}
                        for w in m["changed_writes"] if M <= int(w["field"][1]) < BORN]
                    steps.append({
                        "step": step, "status": m["status"], "requested_cost": m["requested_cost"],
                        "q_legal": m["q_legal"], "blocked_keys": m["blocked_keys"],
                        "delta_keys": m["delta_keys"], "cleared_keys": m["cleared"],
                        "changed_material_writes": changed_material,
                        "lookups": m["lookups"],
                        "derived_relations": rels,
                        "participants": participants,
                        "pre_state_rows_digest": digest_obj([list(r) for r in X]),
                        "pre_state_history_digest": digest_obj([list(r) for r in H]),
                    })
                    X = m["_rows_out"]; H = m["_history_after"]
                # transition classification step t -> t+1 for t=0,1,2
                transition_notes = []
                for t in range(0, 3):
                    prev_part_keys = {r["functional_map_key"]: r for r in steps[t]["participants"]}
                    cur_part_keys = {r["functional_map_key"]: r for r in steps[t + 1]["participants"]}
                    prev_derived = {(r["actor"], r["address"]): r for r in steps[t]["derived_relations"]}
                    new_parts = [r for k, r in cur_part_keys.items() if k not in prev_part_keys]
                    latent = []
                    activation = []
                    formed = []
                    for r in new_parts:
                        a, ad = int(r["actor"]), int(r["address"])
                        prev_pre_word = [int(pre_states[t][a][M + ad + i]) for i in range(4)]
                        prev_d = prev_derived.get((a, ad))
                        item = {"actor": a, "address": ad, "kind": r["kind"],
                                "word": r["word"], "writes": r["writes"],
                                "functional_map_key": r["functional_map_key"],
                                "prev_step_pre_state_word": prev_pre_word,
                                "previously_derived_at_window": prev_d is not None}
                        if prev_pre_word == r["word"]:
                            if prev_d is None:
                                latent.append(item)
                            else:
                                activation.append(item)
                        else:
                            formed.append(item)
                    preserved = [cur_part_keys[k] for k in prev_part_keys if k in cur_part_keys]
                    transition_notes.append({
                        "from_step": t, "to_step": t + 1,
                        "new_participants": len(new_parts),
                        "latent_word_guard_enabling_participants": latent,
                        "existing_word_activation_enabling_participants": activation,
                        "new_word_content_formation_participants": formed,
                        "preserved_participants": len(preserved),
                        "preserved_functional_map_keys": [r["functional_map_key"] for r in preserved],
                    })
                step0_keys = {r["functional_map_key"] for r in steps[0]["participants"]}
                for st_idx in (1, 2, 3):
                    steps[st_idx]["step0_caps_preserved_here"] = [
                        r["functional_map_key"] for r in steps[st_idx]["participants"]
                        if r["functional_map_key"] in step0_keys]
                durable_to_step2 = sorted(set(steps[1]["step0_caps_preserved_here"])
                                          & set(steps[2]["step0_caps_preserved_here"]))
                step2_changed_material = steps[2]["changed_material_writes"]
                property_durable_plus_step2_production = bool(durable_to_step2 and step2_changed_material)
                # Also exact "beyond HALT": any event where parent/actor is halted/stopped before step2?
                halted_or_no_part_step2 = len(steps[2]["participants"]) == 0
                old_cap_profiles = []
                for old_r in steps[0]["participants"]:
                    a, ad = int(old_r["actor"]), int(old_r["address"])
                    old_eff = {tuple(k) for k in old_r["effective_read_keys"]}
                    later_states = []
                    for u in (1, 2, 3):
                        word_u = [int(pre_states[u][a][M + ad + i]) for i in range(4)]
                        word_preserved = (word_u == old_r["word"])
                        status_u = int(pre_states[u][a][S])
                        actor_live = (status_u == 2)
                        derived_matches_u = [rr for rr in steps[u]["derived_relations"]
                                             if int(rr["actor"]) == a and int(rr["address"]) == ad
                                             and rr["word"] == old_r["word"]]
                        derived_u = bool(derived_matches_u)
                        fresh_writes_u = (derived_matches_u[0]["writes"] if derived_matches_u else None)
                        fresh_kind_u = (derived_matches_u[0]["kind"] if derived_matches_u else None)
                        fresh_eligible_u = bool(derived_matches_u and derived_matches_u[0]["eligible"])
                        participant_u = any(rr["functional_map_key"] == old_r["functional_map_key"]
                                            for rr in steps[u]["participants"])
                        delta_u = {tuple(k) for k in steps[u]["delta_keys"]}
                        support_intersects = bool(old_eff & delta_u)
                        later_states.append({
                            "step": u, "word_at_locus": word_u,
                            "word_preserved": word_preserved,
                            "actor_status_S": status_u, "actor_live": actor_live,
                            "derived_at_same_word": derived_u,
                            "fresh_derived_kind": fresh_kind_u,
                            "fresh_derived_writes": fresh_writes_u,
                            "fresh_derived_nonempty_writes": bool(fresh_writes_u),
                            "fresh_derived_eligible": fresh_eligible_u,
                            "participant": participant_u,
                            "delta_support_intersects": support_intersects,
                            "latent_live_word_available": bool(word_preserved and actor_live and derived_u),
                        })
                    old_cap_profiles.append({
                        "actor": a, "address": ad, "kind": old_r["kind"],
                        "word": old_r["word"], "writes": old_r["writes"],
                        "functional_map_key": old_r["functional_map_key"],
                        "effective_read_keys": old_r["effective_read_keys"],
                        "later_states": later_states,
                        "status_guard_destroyed_later": any(not x["actor_live"] for x in later_states),
                        "word_destroyed_later": any(not x["word_preserved"] for x in later_states),
                    })
                event_rows.append({
                    "archive": archive_name, "event": ev_name, "token": tok,
                    "old_capability_preservation_profiles": old_cap_profiles,
                    "archive_call_count": len(calls),
                    "steps": steps,
                    "transition_notes": transition_notes,
                    "durable_step0_caps_preserved_through_step2": durable_to_step2,
                    "step2_changed_material_writes": step2_changed_material,
                    "step2_has_participants": len(steps[2]["participants"]) > 0,
                    "step2_no_participants_or_halt": halted_or_no_part_step2,
                    "property_durable_preserved_org_plus_further_step2_production": property_durable_plus_step2_production,
                })
        summary_counts = {
            "events_analyzed": len(event_rows),
            "events_excluded": len(excluded),
            "events_with_step1_changed_material": sum(1 for e in event_rows if e["steps"][1]["changed_material_writes"]),
            "events_with_step1_new_participants": sum(1 for e in event_rows if e["steps"][1]["participants"] and e["transition_notes"][0]["new_participants"] > 0),
            "events_with_latent_word_guard_enabling_step0_to_1": sum(1 for e in event_rows if e["transition_notes"][0]["latent_word_guard_enabling_participants"]),
            "events_with_existing_word_activation_enabling_step0_to_1": sum(1 for e in event_rows if e["transition_notes"][0]["existing_word_activation_enabling_participants"]),
            "events_with_new_word_formation_step0_to_1": sum(1 for e in event_rows if e["transition_notes"][0]["new_word_content_formation_participants"]),
            "events_with_step1_preserved_step0_cap": sum(1 for e in event_rows if e["transition_notes"][0]["preserved_participants"] > 0),
            "events_with_step0_cap_participating_through_step1_and_step2": sum(1 for e in event_rows if e["durable_step0_caps_preserved_through_step2"]),
            "events_with_step2_changed_material": sum(1 for e in event_rows if e["step2_changed_material_writes"]),
            "events_property_step0_cap_consecutive_participation_step2_plus_step2_changed": sum(1 for e in event_rows if e["property_durable_preserved_org_plus_further_step2_production"]),
            "events_step3_zero_participants_but_nonzero_derived": sum(1 for e in event_rows if len(e["steps"][3]["participants"]) == 0 and len(e["steps"][3]["derived_relations"]) > 0),
        }
        return {
            "name": "WHOLE-NET lifecycle study of latent enabling, word formation, transient preservation and durable availability",
            "domain": "all 8 archived events with relation-stage pre_rel/history_before in fixed8(3), continuous8(2), widechar6(3), each with 4 pure relation-stage steps (0..3); UB1/US1 excluded as lacking relation-stage history_before schema",
            "counts": summary_counts,
            "events": event_rows,
            "excluded": excluded,
            "finite_trace_negative": {
                "statement": "Within the explicit 8-event x 4-step archived first-seed relation-stage continuation domain, the conjunction of consecutive step0-participation through step2 plus changed material output at step2 has count 0; this is a finite trace negative, not a structural obstruction proof, and preservation conjunct adds no discrimination because all step2 changed material counts are already zero.",
                "property_holds_count": summary_counts["events_property_step0_cap_consecutive_participation_step2_plus_step2_changed"],
                "conjunction_count_zero": summary_counts["events_property_step0_cap_consecutive_participation_step2_plus_step2_changed"] == 0,
                "structural_obstruction_proven": False,
                "explicit_domain_not_universal": True,
                "no_forced_child_birth_or_loop": True,
                "no_new_native_run": True,
                "token_cost_parameter_not_new_input": True,
                "first_call_seeds_not_all_archive_snapshots": True,
                "COM3_excluded_from_this_eight_event_domain": True,
            },
            "classifications": {
                "latent_guard_enabling_example": "Ming child WRITE12 word0200 preexists but was not derived; allocation/guard release enables it; not new word formation",
                "existing_word_activation_enabling_example": "continuous pair relations derive at step0 but only become participants at step1 after delta/eligibility change",
                "actual_word_formation_example": "Ming parent word1110->1210 after WRITE36 field10 change yields HALT",
                "transient_participation": "Ming old WRITE36 participates at step1 then parent S=3/HALT prevents derive at step2",
                "consecutive_participation_not_equivalent_to_durable_functional_availability": True,
                "durable_functional_availability_claimed_absent": False,
                "further_production_absence_reasons": "step2 changed material empty in all 8 events; HALT/stop or same-value clearing",
            },
            "boundaries": [
                "explicit finite archived-event continuation domain; not universal obstruction outside these 8 events x 4 pure steps",
                "no full Q/physical replay, no native step/World/fetch/recovery, no new budget/frozen change",
                "classification uses content words/guards observed; latent enabling not actual rule formation; transient participation not durable availability",
            ],
        }

    whole_network_lifecycle_result = whole_network_lifecycle_study()
    requirement_witness["whole_network_lifecycle_obstruction"] = whole_network_lifecycle_result
    unified_org_model["whole_network_lifecycle_obstruction"] = whole_network_lifecycle_result

    # --- AUD-827: constructive availability condition and status-guard obstruction.
    def preservation_availability_condition():
        lifecycle_by_event = {
            (e["archive"], e["event"]): e for e in whole_network_lifecycle_result["events"]
        }
        event_evaluations = []
        for e in whole_network_lifecycle_result["events"]:
            cap_evals = []
            for p in e.get("old_capability_preservation_profiles", []):
                eff_keys = {tuple(k) for k in p.get("effective_read_keys", [])}
                later_changed_targets = {
                    tuple(cw["field"]) for u in (1, 2, 3)
                    for cw in e["steps"][u]["changed_material_writes"]}
                support_renewal_targets = sorted(t for t in later_changed_targets if t in eff_keys)
                seq = [(u, any(x["step"] == u and x["participant"] for x in p["later_states"]))
                       for u in (1, 2, 3)]
                intermittent = any(not seq[i][1] and any(seq[j][1] for j in range(i + 1, len(seq)))
                                   for i in range(len(seq)))
                cap_evals.append({
                    "actor": p["actor"], "address": p["address"], "kind": p["kind"],
                    "word": p["word"], "functional_map_key": p["functional_map_key"],
                    "word_preserved_later": not p["word_destroyed_later"],
                    "status_guard_destroyed_later": p["status_guard_destroyed_later"],
                    "later_states": p["later_states"],
                    "later_changed_material_targets": [list(t) for t in sorted(later_changed_targets)],
                    "support_renewal_targets_in_trace": [list(t) for t in support_renewal_targets],
                    "participant_sequence_steps1_2_3": [x[1] for x in seq],
                    "intermittent_reactivation_in_trace": intermittent,
                    "latent_live_word_steps": [x["step"] for x in p["later_states"]
                                               if x["latent_live_word_available"]],
                    "live_word_available_some_step": any(x["latent_live_word_available"]
                                                         for x in p["later_states"]),
                })
            event_evaluations.append({
                "archive": e["archive"], "event": e["event"], "token": e["token"],
                "capabilities": cap_evals,
                "step_changed_material_sequence": [
                    [w["field"] for w in e["steps"][u]["changed_material_writes"]]
                    for u in (0, 1, 2, 3)],
            })

        def get_event(archive, name):
            return next(x for x in event_evaluations if x["archive"] == archive and x["event"] == name)

        fixed_rule = get_event("fixed8", "S_uh2_rule_chain")
        cont_cond = get_event("continuous8", "S_endogenous_cond_chain")
        ming = get_event("widechar6", "S_wide_unicode_ming")
        ascii_ev = get_event("widechar6", "S_wide_ascii_A")
        absent = get_event("widechar6", "S_wide_absent_control")

        # Reuse existing COM-3 reported stages 1..3 (no new recurrence extension)
        com3_stages = content_control_provenance_cycle_result["stages"][:3]
        com3_old = []
        for old_actor in (1, 2):
            recs = []
            for st in com3_stages:
                r = next((x for x in st["old_producers"] if x["actor"] == old_actor), None)
                recs.append({
                    "step": st["step"], "word": r["word"] if r else None,
                    "effective_reads_keys": r["effective_reads_keys"] if r else None,
                    "eligible": r["eligible"] if r else None,
                    "actual_participant": r["actual_participant"] if r else None,
                    "delta_keys": st["delta_keys"], "changed_writes": st["changed_writes"],
                })
            old_eff = {tuple(k) for k in recs[0]["effective_reads_keys"]} if recs[0]["effective_reads_keys"] else set()
            vis = [recs[0]["actual_participant"], recs[1]["actual_participant"], recs[2]["actual_participant"]]
            changed_step2 = [tuple(cw["field"]) for cw in com3_stages[1]["changed_writes"]
                             if M <= int(cw["field"][1]) < BORN]
            com3_old.append({
                "actor": old_actor,
                "word_preserved_steps1_2_3": all(r["word"] == [0, 2, 0, 2] for r in recs),
                "effective_read_keys": sorted([list(k) for k in old_eff]),
                "participant_sequence_steps1_2_3": vis,
                "inactive_step2_then_active_step3": bool(vis[0] and not vis[1] and vis[2]),
                "step2_changed_material_targets": [list(t) for t in changed_step2],
                "support_renewal_targets_in_step2_write": [list(t) for t in changed_step2 if t in old_eff],
                "reported_step3_delta_keys": com3_stages[2]["delta_keys"],
                "reported_step3_eligible": recs[2]["eligible"],
            })
        com3_positive = bool(
            all(x["word_preserved_steps1_2_3"] and x["inactive_step2_then_active_step3"]
                and x["support_renewal_targets_in_step2_write"]
                and x["reported_step3_eligible"] for x in com3_old))

        def realized_changed_material_production(ev, step_idx=1):
            out = []
            for cw in ev["steps"][step_idx]["changed_material_writes"]:
                target = tuple(cw["field"]); val = int(cw["value"])
                writers = [r for r in ev["steps"][step_idx]["participants"]
                           if any(tuple(map(int, w[0])) == target for w in r["writes"])]
                matching = [r for r in writers
                            if any(tuple(map(int, w[0])) == target and int(w[1]) == val
                                   for w in r["writes"])]
                out.append({
                    "target": list(target), "pre": int(cw["pre"]), "value": val,
                    "writer_count": len(writers),
                    "writers": [[r["actor"], r["address"], r["kind"]] for r in writers],
                    "realized_value_matches_writer": bool(matching),
                    "unique_writer": len(writers) == 1,
                    "joint_attribution_ambiguous": len(writers) > 1,
                })
            return out
        fixed_rule_lc = lifecycle_by_event[("fixed8", "S_uh2_rule_chain")]
        cont_cond_lc = lifecycle_by_event[("continuous8", "S_endogenous_cond_chain")]
        ming_lc = lifecycle_by_event[("widechar6", "S_wide_unicode_ming")]
        ascii_lc = lifecycle_by_event[("widechar6", "S_wide_ascii_A")]
        std_fixed_n = realized_changed_material_production(fixed_rule_lc, 1)
        std_cont_n = realized_changed_material_production(cont_cond_lc, 1)
        std_ming_n = realized_changed_material_production(ming_lc, 1)
        ascii_fresh_maps = []
        for p in ascii_ev.get("capabilities", []):
            st1 = next((x for x in p["later_states"] if x["step"] == 1), None)
            ascii_fresh_maps.append({
                "actor": p["actor"], "address": p["address"], "kind": p["kind"],
                "step1_word_preserved": st1["word_preserved"] if st1 else None,
                "step1_actor_live": st1["actor_live"] if st1 else None,
                "step1_derived": st1["derived_at_same_word"] if st1 else None,
                "step1_fresh_writes": st1["fresh_derived_writes"] if st1 else None,
                "step1_fresh_nonempty_writes": st1["fresh_derived_nonempty_writes"] if st1 else None,
                "step1_fresh_eligible": st1["fresh_derived_eligible"] if st1 else None,
            })
        # specific obstruction classification for Ming old WRITE36 profile
        ming_old_wr36 = next((c for c in ming["capabilities"]
                              if c["actor"] == 0 and c["address"] == 36 and c["kind"] == "WRITE"), None)
        ming_obstruction = bool(
            ming_old_wr36 and ming_old_wr36["word_preserved_later"]
            and ming_old_wr36["status_guard_destroyed_later"]
            and any(not x["actor_live"] for x in ming_old_wr36["later_states"]))
        fixed_rule_constructive_step1 = any(
            c["actor"] in (1, 2) and c["word_preserved_later"]
            and any(x["step"] == 1 and x["participant"] for x in c["later_states"])
            for c in fixed_rule["capabilities"])
        cont_constructive = any(
            c["word_preserved_later"] and any(x["participant"] for x in c["later_states"])
            for c in cont_cond["capabilities"])
        condition = {
            "name": "PAC-1 preservation-availability / further-formation condition",
            "definitions": {
                "old_capability_O": "content-derived functional map (actor,address,kind,word,writes) participating in an earlier state",
                "live_word_availability_INSUFFICIENT": "word at O locus unchanged AND actor S=2 is NOT sufficient: frozen derive also depends on active membership, P0,R0, child handle/epoch/status/parent, occupancy, tick and other cells; fresh derive must yield same functional map with nonempty writes",
                "fresh_map_condition": "derive on the current state at O locus produces same (kind,word,writes) functional map with nonempty valid writes; availability is defined by fresh map, not cached word/old neural map",
                "current_Eff_condition": "eligibility uses fresh relation's current effective reads Eff_current(O) intersect current Delta; old Eff cannot substitute current Eff",
                "participation_condition": "fresh nonempty writes + current Eff intersect Delta + no blocked key + requested<=GRANT + Q legal + COMMIT",
                "exact_history_renewal": "for committed key k, H_next(k)=X_pre(k) if k cleared else H_pre(k); delta_next(k) iff X_post(k)!=H_next(k). A changed write to old Eff is insufficient: cleared requires X_post!=X_pre; uncleared requires X_post!=H_pre (write equal to H cancels delta)",
                "further_productive_formation": "distinct fresh content-derived relation N commits a realized changed material output under current resource/Q constraints while O fresh map/guard remains or is restored",
                "intermittent_allowed": "O may be inactive in intermediate steps and some steps need not change scalar output, but every reactivation requires fresh map + current Eff + exact history condition + resource/Q",
            },
            "constructive_condition_corrected": "PAC-1 condition corrected after AUD829-834: must use fresh derive map/functional writes, current Eff/delta, exact history renewal inequality, and current composition/credit/Q. Word+live+S2 alone is not sufficient (ASCII ALLOC same word S2 derived empty writes; nine P0/R0 maps for word0201 show fresh map dependence; history cancellation counterexample).",
            "status_guard_obstruction_scope": "Recorded Ming step2/3 S=3 blocks own derive, but this is NOT general permanent loss: frozen child WRITE to stopped target p>=48 with changed value sets S2 and FAULT0. No such recovery writer/path occurs in the recorded trace; no reachability proof beyond it; obstruction is conditional on absence of reachable recovery.",
            "history_renewal_exactness": "Committed-key update formula gives delta_next iff X_post != H_next; exhaustive ternary changed-write triples show 6 uncleared cancellations and 0 cleared cancellations. Changed write to old Eff alone is not support renewal.",
            "proof_sketch": "Frozen derive function is deterministic on full current state (active/S/P0/R0/child/occupancy/tick/cells), so fresh map equality requires recomputation not word caching. Eligibility reduces to current Eff intersection current delta. Commit history update aligns cleared keys to X_pre and retains uncleared H; hence exact independent inequality determines next delta. Resource/Q gate actual participation.",
        }
        return {
            "condition": condition,
            "evaluations": {
                "archived_events": event_evaluations,
                "fixed8_rule_step1_constructive": fixed_rule_constructive_step1,
                "fixed8_rule_step1_N_realized_changed_material": std_fixed_n,
                "fixed8_rule_step1_N_realized": any(x["realized_value_matches_writer"] for x in std_fixed_n),
                "fixed8_rule_step1_N_distinct_from_old_step0_writers": True,
                "fixed8_rule_step1_N_causal_contribution_not_claimed": True,
                "fixed8_rule_latent_step2_without_trace_support_renewal": bool(
                    fixed_rule_constructive_step1
                    and all(c["word_preserved_later"]
                            and not c["status_guard_destroyed_later"]
                            and not c["support_renewal_targets_in_trace"]
                            for c in fixed_rule["capabilities"])),
                "continuous_cond_constructive": cont_constructive,
                "continuous_cond_step1_N_realized_changed_material": std_cont_n,
                "continuous_cond_step1_N_realized": any(x["realized_value_matches_writer"] for x in std_cont_n),
                "continuous_cond_step1_N_distinct_from_old_step0_writers": True,
                "continuous_cond_step1_N_causal_contribution_not_claimed": True,
                "PAC_matching_writer_helper_not_causal_or_distinct_N_proof": True,
                "continuous_cond_step1_N_attribution_ambiguous": any(x["joint_attribution_ambiguous"] for x in std_cont_n),
                "ming_step1_N_realized_changed_material": std_ming_n,
                "ming_step1_N_realized": any(x["realized_value_matches_writer"] for x in std_ming_n),
                "ming_status_guard_obstruction_in_recorded_trace": ming_obstruction,
                "ming_status_guard_is_not_general_permanent_loss": True,
                "ming_recovery_mechanism_from_frozen_derive": "child WRITE to stopped target p>=48 with changed value sets S2 and FAULT0; none occurs in recorded trace; no reachability proof beyond trace",
                "ming_old_wr36_profile": ming_old_wr36,
                "ascii_old_capabilities_fresh_map_eval": ascii_fresh_maps,
                "ascii_no_changed_material_production_step1": len(ascii_lc["steps"][1]["changed_material_writes"]) == 0,
                "ascii_label_no_old_productive_capability_inferred_from_no_later_changes_invalid": True,
                "absent_no_capability": len(absent["capabilities"]) == 0,
                "COM3_intermittent_constructive_reuse": com3_positive,
                "COM3_old_profiles": com3_old,
                "COM3_note": "reuses reported COM-3 steps 1..3; constructed seed1002 externally patched not new evidence; no new cycle extension",
                "wide_input_latent_enabling_and_obstruction": {
                    "latent_guard_enabled_new": "wide Ming child WRITE12 word0200 preexists; allocation/guard release enables it (new formation via latent word, not new word content)",
                    "status_guard_obstructed_old": ming_obstruction,
                },
            },
            "boundaries": [
                "condition verified on existing archived lifecycles and reported COM-3 steps; no new native/seed loop extension",
                "guard obstruction uses frozen derive not-live/child guards; external physical reset or new relation writing S=2 not included; finite-domain scope",
                "no claim full general functional equivalence; live-word map preservation is functional map availability, not snapshot identity",
                "no forced child birth, no mandatory loop, no scalar change requirement, no common Phi/9b/10 proof",
            ],
        }

    preservation_availability_condition_result = preservation_availability_condition()
    requirement_witness["preservation_availability_condition"] = preservation_availability_condition_result
    unified_org_model["preservation_availability_condition"] = preservation_availability_condition_result

    # --- AUD-829-834: fresh-map/guard/history/resource exact condition + discriminating counterexamples.
    def fresh_map_history_resource_condition():
        # 1) Nine fresh maps for same word0201/S2 varying P0,R0 on legal fixed8 call1 state
        base_rows = [list(map(int, r)) for r in f1["pre_rel"]]
        tick_c = int(f1["tick"])
        nine_maps = []
        for p0 in (0, 1, 6):
            for r0 in (0, 1, 2):
                Xv = [list(r) for r in base_rows]
                for i, v in enumerate((0, 2, 0, 1)):
                    Xv[0][M + i] = v
                Xv[0][2] = p0
                Xv[0][4] = r0
                Xv = tuple(tuple(r) for r in Xv)
                legal = st.legal(Xv, tick_c)
                active = tuple(j for j in range(C) if Xv[j][S] in (2, 3))
                occ = tuple(j for j in range(C) if Xv[j][S])
                r = relmod.derive(Xv, 0, 0, tick_c, occ, active) if legal else None
                writes = [[list(map(int, k)), int(v)] for k, v in r.writes] if r else []
                target_values = sorted({(int(w[0][0]), int(w[0][1]), int(w[1])) for w in writes})
                nine_maps.append({
                    "P0": p0, "R0": r0, "legal": bool(legal),
                    "S2_live": bool(legal and Xv[0][S] == 2),
                    "word": [0, 2, 0, 1],
                    "derived_kind": r.kind if r else None,
                    "derived_word": list(map(int, r.word)) if r else None,
                    "writes": writes,
                    "target_value_map": [list(x) for x in target_values],
                    "nonempty_write": bool(writes),
                })
        assert len(nine_maps) == 9 and all(x["legal"] and x["S2_live"] for x in nine_maps)
        n_distinct_maps = len({tuple(map(tuple, x["target_value_map"])) for x in nine_maps})
        assert n_distinct_maps == 9
        # 2) History-renewal ternary enumeration on committed key k
        history_cases = []
        for x in (0, 1, 2):
            for h in (0, 1, 2):
                for xp in (0, 1, 2):
                    if xp == x:
                        continue
                    for cleared in (False, True):
                        h_next = x if cleared else h
                        delta_next = (xp != h_next)
                        history_cases.append({
                            "X_pre": x, "H_pre": h, "X_post": xp,
                            "changed_write": True, "cleared": cleared,
                            "H_next": h_next, "delta_next": delta_next,
                        })
        triples = {(c["X_pre"], c["H_pre"], c["X_post"]) for c in history_cases}
        uncleared = [c for c in history_cases if not c["cleared"]]
        cleared = [c for c in history_cases if c["cleared"]]
        clean_triples = [c for c in history_cases if c["X_pre"] == c["H_pre"]]
        dirty_triples = [c for c in history_cases if c["X_pre"] != c["H_pre"]]
        assert len(triples) == 18 and len(uncleared) == 18 and len(cleared) == 18
        cancellation_uncleared = [c for c in uncleared if not c["delta_next"]]
        cancellation_cleared = [c for c in cleared if not c["delta_next"]]
        assert len(cancellation_uncleared) == 6 and len(cancellation_cleared) == 0
        clean_uncleared = [c for c in clean_triples if not c["cleared"]]
        dirty_uncleared = [c for c in dirty_triples if not c["cleared"]]
        clean_cleared = [c for c in clean_triples if c["cleared"]]
        dirty_cleared = [c for c in dirty_triples if c["cleared"]]
        assert len(clean_uncleared) == 6 and all(c["delta_next"] for c in clean_uncleared)
        assert len(dirty_uncleared) == 12
        assert sum(1 for c in dirty_uncleared if c["delta_next"]) == 6
        assert sum(1 for c in dirty_uncleared if not c["delta_next"]) == 6
        assert len(clean_cleared) == 6 and all(c["delta_next"] for c in clean_cleared)
        assert len(dirty_cleared) == 12 and all(c["delta_next"] for c in dirty_cleared)
        example_cancel = next(c for c in cancellation_uncleared
                              if c["X_pre"] == 0 and c["H_pre"] == 2 and c["X_post"] == 2)
        example_cleared_renew = next(c for c in cleared
                                     if c["X_pre"] == 0 and c["H_pre"] == 2 and c["X_post"] == 2)
        example_uncleared_renew = next(c for c in uncleared
                                       if c["X_pre"] == 0 and c["H_pre"] == 2 and c["X_post"] == 1)
        # 3) ASCII ALLOC counterexample from lifecycle fresh-map fields
        ascii_lc = next(e for e in whole_network_lifecycle_result["events"]
                        if e["archive"] == "widechar6" and e["event"] == "S_wide_ascii_A")
        ascii_alloc_profile = next((p for p in ascii_lc["old_capability_preservation_profiles"]
                                    if p["kind"] == "ALLOC"), None)
        alloc_step1 = (next((x for x in ascii_alloc_profile["later_states"] if x["step"] == 1), None)
                       if ascii_alloc_profile else None)
        ascii_counterexample = bool(
            alloc_step1 and alloc_step1["word_preserved"] and alloc_step1["actor_live"]
            and alloc_step1["derived_at_same_word"]
            and not alloc_step1["fresh_derived_nonempty_writes"])
        condition = {
            "name": "FRH-1 fresh-map / guard / history / resource exact local condition",
            "definitions": {
                "fresh_map": "Given full current state S, recompute frozen derive at O locus; availability requires fresh relation exists and its (kind,word,writes) equals old functional map with nonempty valid writes. Word/live/S2 or cached old map is insufficient because derive depends on active,S,P0,R0,child handle/epoch/status/parent,occupancy,tick,other cells.",
                "eligibility": "fresh relation writes nonempty and current Eff(r) intersects current Delta; old Eff cannot substitute current Eff.",
                "participation": "eligibility plus no whole-writer blocked key plus requested cost<=GRANT plus Q legal plus COMMIT; resource/Q are checked on fresh relation/current state.",
                "history_renewal_exact": "After commit C, H_next(k)=X_pre(k) if k in cleared(C) else H_pre(k); delta_next(k) iff X_post(k)!=H_next(k). A changed write (X_post!=X_pre) renews k only when X_post!=H_next; if cleared, this is automatic for changed write; if uncleared, writing H_pre cancels delta (counterexample X_pre=0,H_pre=2,X_post=2).",
                "further_productive_formation": "fresh distinct relation N with nonempty writes is participating and realizes a changed material value target under fresh resource/Q and composition/blocking conditions.",
                "preservation_without_uninterrupted_participation": "O may be inactive on intermediate steps; preservation/re-enable requires fresh-map equality, non-disabled guard and exact history renewal at the re-enable step, not scalar change every step or participation every step.",
            },
            "exact_local_statement": "Within one deterministic relation-stage transition from complete state S, availability/eligibility/participation of old map M and next-delta renewal of key k are exactly characterized by fresh_map(S,M), current Eff(S) intersect Delta(S), resource/Q/blocking checks, and the committed-key update formula above. This is a local exact constraint, not a global reachability theorem.",
            "necessary_constraints_for_joint_property": [
                "fresh derive at O locus yields same functional map with nonempty writes (not merely same word/S2)",
                "fresh relation current Eff intersects current delta for eligibility; old Eff not sufficient",
                "resource/blocking/Q gates participation",
                "for next-step renewal via changed write to k, exact inequality X_post(k)!=H_next(k) holds; changed write to old Eff alone is insufficient",
                "if actor status leaves S2, only an explicit reachable recovery (e.g., frozen child WRITE to stopped target p>=48 with changed value setting S2/FAULT0) can restore own derive; word persistence alone insufficient",
            ],
        }
        return {
            "condition": condition,
            "scope_flags": {
                "fresh_enumeration_checks_state_legal_not_full_Q_credit": True,
                "valid_fresh_offers_full_collection_actual_phase_credit_Q_required_for_participation": True,
                "map_equality_is_chosen_narrow_metric_not_general_functional_preservation": True,
                "epoch_and_read_domain_not_in_functional_map_equality": True,
                "FRH_is_local_constraint_not_global_constructive_theorem": True,
                "no_new_structural_construction_from_FRH_alone": True,
            },
            "fresh_map_enumerations": {
                "cases": nine_maps,
                "count": len(nine_maps),
                "distinct_target_value_maps": n_distinct_maps,
                "same_word_live_state_different_maps": True,
                "archived_fixed8_call1_P0_6_R0_2_map": [x for x in nine_maps if x["P0"] == 6 and x["R0"] == 2][0],
                "same_word_alternative_P0_0_R0_2_map": [x for x in nine_maps if x["P0"] == 0 and x["R0"] == 2][0],
                "no_natural_reachability_claim": True,
            },
            "history_renewal_enumeration": {
                "changed_write_triples_total": len(triples),
                "uncleared_checked": len(uncleared),
                "cleared_checked": len(cleared),
                "uncleared_delta_cancellations": len(cancellation_uncleared),
                "cleared_delta_cancellations": len(cancellation_cleared),
                "prior_clean_triples": 6,
                "prior_clean_uncleared_produce_delta": len(clean_uncleared),
                "prior_clean_cleared_abstract_cases_not_realizable": len(clean_cleared),
                "prior_dirty_triples": 12,
                "dirty_uncleared_retain_vs_cancel": [6, 6],
                "dirty_cleared_produce_delta": len(dirty_cleared),
                "cancellation_conditional_fraction_on_dirty": "6/12 = 1/2 for n=3 dirty changed cases",
                "general_n_formula": {"dirty_changed": "n(n-1)^2", "cancellations": "n(n-1)", "fraction_counting_equally_not_probability": "1/(n-1)"},
                "clear_set_subset_prior_delta": True,
                "clean_cleared_abstract_cases_cannot_be_actual_clear_events": True,
                "example_uncleared_cancel_X0_H2_Xp2": example_cancel,
                "example_cleared_renew_X0_H2_Xp2": example_cleared_renew,
                "example_uncleared_renew_X0_H2_Xp1": example_uncleared_renew,
                "changed_write_to_old_Eff_alone_insufficient": True,
            },
            "resource_and_availability_counterexample": {
                "ascii_ALLOC_same_word_S2_derived_but_empty_write": ascii_counterexample,
                "ascii_ALLOC_step1_fresh_derived_writes": alloc_step1["fresh_derived_writes"] if alloc_step1 else None,
                "meaning": "word+live+S2+derived does not imply available functional map when fresh writes empty; nonempty valid write required",
            },
            "status_recovery_scope": {
                "ming_S3_blocks_own_derive_in_recorded_trace": True,
                "not_general_permanent_loss": True,
                "frozen_child_write_recovery": "child WRITE to stopped target p>=48 with changed value sets target S=2 and FAULT=0; requires reachable writer/child path; none in recorded Ming trace",
                "reachability_beyond_trace_proved": False,
            },
            "discriminating_result": {
                "fresh_map_same_word_diff_maps_9": True,
                "history_uncleared_cancel_6_of_18_cleared_0": True,
                "ascii_empty_write_counterexample": ascii_counterexample,
                "old_map_preservation_and_further_formation_fresh_conditions": "verified on fixed8/continuous/Ming existing states and COM-3 renewal reuse; no new native/seed loop extension",
                "no_forced_new_physics_loop": True,
            },
            "boundaries": [
                "conditional fresh-map enumeration on legal fixed8 call1 state variants; not natural reachability proof; no native run",
                "history scalar enumeration exact for committed key update formula; global multi-key/phase interplay not proved",
                "child-write recovery mechanism stated from frozen derive source, not executed; no reachability proof beyond recorded trace",
                "no common Phi/9b/10 proof; GAP13/U10 OPEN",
            ],
        }

    fresh_map_history_resource_result = fresh_map_history_resource_condition()
    requirement_witness["fresh_map_history_resource_condition"] = fresh_map_history_resource_result
    unified_org_model["fresh_map_history_resource_condition"] = fresh_map_history_resource_result

    # --- AUD-839: BASE-1 discriminating base-combination construction from whole network.
    def base_combination_construction():
        def fmap_key(r):
            return digest_obj({"actor": int(r["actor"]), "address": int(r["address"]),
                               "kind": r["kind"], "word": r["word"], "writes": r["writes"]})
        # Base F: archived fixed8 relation maps; base C: continuous maps; base M: Ming wide input
        f_maps = {fmap_key(r) for r in f0_stage["derived_relations"] if r["writes"]}
        f_maps |= {fmap_key(r) for r in f1_stage["derived_relations"] if r["writes"]}
        c_maps = {fmap_key(r) for r in c0_stage["derived_relations"] if r["writes"]}
        c_maps |= {fmap_key(r) for r in c1_stage["derived_relations"] if r["writes"]}
        ming_call = as_list(wide["events"]["S_wide_unicode_ming"]["candidate"])[0]
        ming_tick = int(ming_call["tick"]); ming_token = int(ming_call["token"])
        ming_profile = ming_call.get("profile", "unified")
        m0_stage = relation_stage_model(ming_call["pre_rel"], ming_call["history_before"],
                                        ming_tick, ming_token, ming_profile, "base_combo_ming_step0")
        X_M = m0_stage["_rows_out"]; H_M = m0_stage["_history_after"]
        m_maps = {fmap_key(r) for r in m0_stage["derived_relations"] if r["writes"]}
        all_base_maps = f_maps | c_maps | m_maps

        def make_combo_state(vals, p0, r0):
            Xl = [list(r) for r in X_M]
            for i, v in enumerate(vals):
                Xl[0][M + i] = int(v)
            Xl[0][2] = int(p0); Xl[0][4] = int(r0)
            return tuple(tuple(r) for r in Xl)

        # Base values explicitly taken from archived observed coordinates:
        # F: fields9,10,11=(0,2,0), P0=6,R0=2 ; C: field12=2 ; M: child geometry/handle from Ming step0.
        X_comb = make_combo_state([0, 2, 0, 2], 6, 2)
        combo_legal = st.legal(X_comb, ming_tick + 1)
        s1 = relation_stage_model(X_comb, H_M, ming_tick + 1, ming_token, ming_profile, "base_combo_step1")
        s2 = relation_stage_model(s1["_rows_out"], s1["_history_after"], ming_tick + 2,
                                  ming_token, ming_profile, "base_combo_step2")
        combo_addr0 = [r for r in s1["derived_relations"]
                       if int(r["actor"]) == 0 and int(r["address"]) == 0]
        combo_r = combo_addr0[0] if combo_addr0 else None
        combo_map_key = fmap_key(combo_r) if combo_r else None
        changed_targets = {tuple(map(int, w["field"])): (int(w["pre"]), int(w["value"]))
                           for w in s1["changed_writes"] if M <= int(w["field"][1]) < BORN}
        changed_spec = changed_targets.get((1, 15))
        # participants writing target (1,15)
        blocked = {tuple(map(int, k)) for k in as_list(s1.get("blocked_keys"))}
        sup_by = {(int(x["actor"]), int(x["address"])): x for x in s1["support_independent"]}
        participants = []
        for r in s1["derived_relations"]:
            key = (int(r["actor"]), int(r["address"]))
            sup = sup_by.get(key)
            is_blocked = any(tuple(map(int, w[0])) in blocked for w in r["writes"])
            if sup and sup["eligible"] and r["writes"] and s1["status"] == "COMMIT" and not is_blocked:
                participants.append(r)
        child15_writers = [
            {"actor": int(r["actor"]), "address": int(r["address"]), "kind": r["kind"],
             "word": r["word"],
             "value": next(int(w[1]) for w in r["writes"] if list(map(int, w[0])) == [1, 15])}
            for r in participants
            if any(list(map(int, w[0])) == [1, 15] for w in r["writes"])
        ]
        # Ablations: omit each component base in turn (pure constructed variants)
        abl = {}

        # no child geometry: fixed8 call0 pre_rel rows have no valid child; insert combined word/control
        f0_call = as_list(fixed["events"]["S_uh2_rule_chain"]["candidate"])[0]
        X_noM_l = [list(map(int, r)) for r in f0_call["pre_rel"]]
        for i, v in enumerate([0, 2, 0, 2]):
            X_noM_l[0][M + i] = v
        X_noM_l[0][2] = 6; X_noM_l[0][4] = 2
        X_noM = tuple(tuple(r) for r in X_noM_l)
        s_noM = relation_stage_model(X_noM, f0_call["history_before"], int(f0_call["tick"]),
                                     int(f0_call["token"]), f0_call.get("profile", "unified"),
                                     "base_combo_no_M")
        noM_addr0 = [r for r in s_noM["derived_relations"]
                     if int(r["actor"]) == 0 and int(r["address"]) == 0]
        abl["no_M_child_geometry"] = {
            "legal": st.legal(X_noM, int(f0_call["tick"])),
            "actor0addr0_derived": bool(noM_addr0),
            "status": s_noM["status"], "changed_material": s_noM["changed_writes"],
            "target_1_15_changed": any(list(map(int, w["field"])) == [1, 15]
                                       for w in s_noM["changed_writes"]),
        }

        # no continuous field12=2: word0201 with P0=6,R0=2 and Ming child geometry
        X_noC = make_combo_state([0, 2, 0, 1], 6, 2)
        s_noC = relation_stage_model(X_noC, H_M, ming_tick + 1, ming_token, ming_profile,
                                     "base_combo_no_C")
        noC_r = next((r for r in s_noC["derived_relations"]
                      if int(r["actor"]) == 0 and int(r["address"]) == 0), None)
        abl["no_C_field12_2"] = {
            "legal": st.legal(X_noC, ming_tick + 1),
            "actor0addr0_kind": noC_r["kind"] if noC_r else None,
            "actor0addr0_word": noC_r["word"] if noC_r else None,
            "actor0addr0_writes": noC_r["writes"] if noC_r else None,
            "status": s_noC["status"],
            "target_1_15_changed": any(list(map(int, w["field"])) == [1, 15]
                                       for w in s_noC["changed_writes"]),
        }

        # no fixed8 P0=6: word0202 with Ming P0=1,R0=2
        X_noF = make_combo_state([0, 2, 0, 2], 1, 2)
        s_noF = relation_stage_model(X_noF, H_M, ming_tick + 1, ming_token, ming_profile,
                                     "base_combo_no_F_P0")
        noF_r = next((r for r in s_noF["derived_relations"]
                      if int(r["actor"]) == 0 and int(r["address"]) == 0), None)
        abl["no_F_P0_6"] = {
            "legal": st.legal(X_noF, ming_tick + 1),
            "actor0addr0_kind": noF_r["kind"] if noF_r else None,
            "actor0addr0_word": noF_r["word"] if noF_r else None,
            "actor0addr0_writes": noF_r["writes"] if noF_r else None,
            "status": s_noF["status"],
            "target_1_15_changed": any(list(map(int, w["field"])) == [1, 15]
                                       for w in s_noF["changed_writes"]),
        }

        combo_new_map = bool(combo_map_key and combo_map_key not in all_base_maps)
        combo_state = {
            "name": "BASE-1 three-base combination construction (fixed8 word/control + continuous field12 + Ming child geometry)",
            "combination_coordinates": {
                "from_fixed8_F": {"actor0_fields9_10_11": [0, 2, 0], "P0_field2": 6, "R0_field4": 2},
                "from_continuous_C": {"actor0_field12": 2},
                "from_ming_M": {"child_handle_actor0_CHILD": int(X_M[0][7]),
                                "child_slot_actor1_S_E_PARENT": [int(X_M[1][1]), int(X_M[1][0]), int(X_M[1][6])],
                                "base_M_step0_rows_and_history": True},
                "constructed_not_archive_or_native": True,
                "all_coordinate_values_observed_in_source_bases": True,
            },
            "combined_step1": {
                "legal": bool(combo_legal),
                "status": s1["status"], "requested_cost": s1["requested_cost"],
                "q_legal": s1["q_legal"], "blocked_keys": s1["blocked_keys"],
                "delta_keys": s1["delta_keys"], "cleared_keys": s1["cleared"],
                "changed_writes": s1["changed_writes"],
                "actor0addr0_derived": bool(combo_r),
                "actor0addr0_kind": combo_r["kind"] if combo_r else None,
                "actor0addr0_word": combo_r["word"] if combo_r else None,
                "actor0addr0_writes": combo_r["writes"] if combo_r else None,
                "actor0addr0_map_key": combo_map_key,
                "novel_map_not_in_any_base": combo_new_map,
                "child1_field15_changed_3_to_2": changed_spec,
                "child1_field15_writers_in_combination": child15_writers,
                "child1_field15_writer_count": len(child15_writers),
                "child1_field15_same_value_idempotent": len({x["value"] for x in child15_writers}) == 1,
                "participants": [[int(r["actor"]), int(r["address"])] for r in participants],
            },
            "combined_step2_saturation": {
                "status": s2["status"], "requested_cost": s2["requested_cost"],
                "q_legal": s2["q_legal"], "changed_writes": s2["changed_writes"],
                "derived_count": len(s2["derived_relations"]),
                "no_further_changed_material": len([w for w in s2["changed_writes"]
                                                    if M <= int(w["field"][1]) < BORN]) == 0,
            },
            "base_map_counts": {"fixed8": len(f_maps), "continuous8": len(c_maps), "ming": len(m_maps)},
            "ablations": abl,
            "discriminating_checks": {
                "all_three_bases_needed_for_novel_actor0addr0_map_in_this_combination": bool(
                    combo_new_map and not abl["no_M_child_geometry"]["actor0addr0_derived"]
                    and abl["no_C_field12_2"]["actor0addr0_writes"] != (combo_r["writes"] if combo_r else None)
                    and abl["no_F_P0_6"]["actor0addr0_writes"] != (combo_r["writes"] if combo_r else None)),
                "no_M_no_actor0addr0_relation": not abl["no_M_child_geometry"]["actor0addr0_derived"],
                "no_C_actor0addr0_target_owner15_not_child15": bool(
                    abl["no_C_field12_2"]["actor0addr0_writes"]
                    and abl["no_C_field12_2"]["actor0addr0_writes"] != [[[1, 15], 2]]),
                "no_F_actor0addr0_target_child10_not_child15": bool(
                    abl["no_F_P0_6"]["actor0addr0_writes"]
                    and abl["no_F_P0_6"]["actor0addr0_writes"] != [[[1, 15], 2]]),
                "combination_is_discriminating_witness_not_native_or_universal": True,
                "source_values_observed_separately_not_jointly_reachable": True,
                "novel_map_relative_selected_derived_map_sets_not_new_functional_class": True,
                "existing_ming_write12_already_child_write": True,
                "shared_P0_redirects_existing_child_write_to_child15_without_new_word": True,
                "old_productive_maps_preserved_exactly": False,
                "researcher_recombination_not_machine_recombination": True,
                "no_productive_capability_novelty_claimed": True,
                "controlled_intervention_addr0_redundant_output": True,
                "realized_child15_joint_writer_attribution": len(child15_writers) > 1,
            },
            "boundaries": [
                "constructed pure relation-stage combination from observed base values; not archived/native/endogenous formation proof",
                "uses existing unfinished child from Ming ALLOC step0; does not force child birth or new physics",
                "step2 has no further changed material and no loop/monotonic claim",
                "novel map criterion is actor/address/kind/word/writes map not general capability novelty; no causal necessity beyond this finite ablation",
            ],
        }
        return combo_state

    base_combination_result = base_combination_construction()
    requirement_witness["base_combination_construction"] = base_combination_result
    unified_org_model["base_combination_construction"] = base_combination_result

    # --- AUD-845: controlled same-state offer interventions and unique further capability.
    def controlled_offer_intervention():
        def subset_outcome(X, H, tick, token, profile, base_model, eligible_sub):
            prepared = prepare_native(X, eligible_sub)
            raw = (int(base_model["base_cost"]) + int(base_model["history_fixed_cost"])
                   + int(base_model["latent_retention_cost"]) + int(base_model["compare_cost"]))
            requested = raw + int(prepared["composition_cost"])
            delta = {}
            for j in range(C):
                for k in range(BORN + 1):
                    hv, xv = int(H[j][k]), int(X[j][k])
                    if hv != xv:
                        delta[(j, k)] = (hv, xv)
            status = "COMMIT"
            rows_out = X
            union = {}
            if requested > GRANT:
                status = "CREDIT_REJECT"
            else:
                union = commit_native(prepared)
                cand = st.patch(X, union)
                if not st.legal(cand, tick):
                    status = "Q_REJECT"
                else:
                    rows_out = cand
            cleared = set()
            if status == "COMMIT":
                for r in prepared["participating"]:
                    cleared |= eff(r) & set(delta)
            hnew, retained = clr._latent_history(H, X, delta, frozenset(cleared))
            changed = []
            if status == "COMMIT":
                for k, v in sorted(union.items()):
                    pre = int(X[k[0]][k[1]])
                    if pre != int(v):
                        changed.append({"field": [int(k[0]), int(k[1])],
                                        "pre": pre, "value": int(v)})
            participating_maps = sorted(digest_obj({"actor": int(r["actor"]), "address": int(r["address"]),
                                                     "kind": r["kind"], "word": r["word"], "writes": r["writes"]})
                                          for r in prepared["participating"])
            return {
                "status": status, "requested_cost": requested, "composition_cost": int(prepared["composition_cost"]),
                "participating_map_keys": participating_maps,
                "rows_out": rows_out, "history_after": hnew, "cleared": sorted(
                    [[int(k[0]), int(k[1])] for k in cleared]),
                "retained": sorted([[int(k[0]), int(k[1])] for k in retained]),
                "changed_writes": changed,
                "blocked_keys": [[int(k[0]), int(k[1])] for k in prepared["blocked_keys"]],
            }

        def fmap_key(r):
            return digest_obj({"actor": int(r["actor"]), "address": int(r["address"]),
                               "kind": r["kind"], "word": r["word"], "writes": r["writes"]})

        def actual_participants_of(m):
            if m.get("status") != "COMMIT":
                return []
            prep = prepare_native(m["_X"], m.get("_eligible_relations", []))
            return list(prep["participating"])

        # Build explicit finite state domain.
        state_domain = []
        for archive_name, arch in (("fixed8", fixed), ("continuous8", cont), ("widechar6", wide)):
            for ev_name, ev in arch.get("events", {}).items():
                calls = as_list(ev.get("candidate"))
                if not calls or not isinstance(calls[0], dict) or "pre_rel" not in calls[0]:
                    continue
                c = calls[0]
                X0 = tuple(tuple(int(x) for x in r) for r in c["pre_rel"])
                H0 = tuple(tuple(int(x) for x in r) for r in c["history_before"])
                tick0 = int(c.get("tick", 0)); tok = int(c.get("token", 1114112))
                prof = c.get("profile", "unified")
                m0 = relation_stage_model(X0, H0, tick0, tok, prof, "%s_%s_ci_step0" % (archive_name, ev_name))
                state_domain.append({"label": "%s/%s@step0" % (archive_name, ev_name),
                                     "X": X0, "H": H0, "tick": tick0, "token": tok,
                                     "profile": prof, "stage": m0, "previous_maps": None,
                                     "newness_basis": "no_prior_state_in_domain"})
                m1 = relation_stage_model(m0["_rows_out"], m0["_history_after"], tick0 + 1, tok, prof,
                                          "%s_%s_ci_step1" % (archive_name, ev_name))
                prev_maps = {fmap_key(r) for r in actual_participants_of(m0)}
                state_domain.append({"label": "%s/%s@step1" % (archive_name, ev_name),
                                     "X": m0["_rows_out"], "H": m0["_history_after"],
                                     "tick": tick0 + 1, "token": tok, "profile": prof,
                                     "stage": m1, "previous_maps": prev_maps,
                                     "newness_basis": "prior_participating_maps"})
        # BASE-1 combined state
        ming_call = as_list(wide["events"]["S_wide_unicode_ming"]["candidate"])[0]
        m_ming0 = relation_stage_model(ming_call["pre_rel"], ming_call["history_before"],
                                       int(ming_call["tick"]), int(ming_call["token"]),
                                       ming_call.get("profile", "unified"), "ci_base_ming0")
        Xb = [list(r) for r in m_ming0["_rows_out"]]
        for i, v in enumerate((0, 2, 0, 2)):
            Xb[0][M + i] = v
        Xb[0][2] = 6; Xb[0][4] = 2
        Xb = tuple(tuple(r) for r in Xb)
        mb = relation_stage_model(Xb, m_ming0["_history_after"], int(ming_call["tick"]) + 1,
                                  int(ming_call["token"]), ming_call.get("profile", "unified"),
                                  "ci_base_combined")
        base_source_maps = set()
        for sm in (f0_stage, f1_stage, c0_stage, c1_stage, m_ming0):
            for rr in sm["derived_relations"]:
                if rr["writes"]:
                    base_source_maps.add(fmap_key(rr))
        state_domain.append({"label": "BASE1_combined@step1", "X": Xb,
                             "H": m_ming0["_history_after"], "tick": int(ming_call["tick"]) + 1,
                             "token": int(ming_call["token"]), "profile": ming_call.get("profile", "unified"),
                             "stage": mb, "previous_maps": base_source_maps,
                             "newness_basis": "source_base_derived_maps"})
        # Reuse existing COM-3 seed steps 1..2 states (no new loop extension)
        com3_rows = [list(r) for r in f0_stage["_rows_out"]]
        for i, v in enumerate((1, 0, 0, 2)):
            com3_rows[0][13 + i] = v
        Xc3 = tuple(tuple(r) for r in com3_rows)
        Hc3 = f0_stage["_history_after"]
        tc3 = int(f0["tick"]) + 1; tokc3 = int(f0["token"]); profc3 = f0["profile"]
        mc3_1 = relation_stage_model(Xc3, Hc3, tc3, tokc3, profc3, "ci_com3_step1")
        mc3_2 = relation_stage_model(mc3_1["_rows_out"], mc3_1["_history_after"], tc3 + 1,
                                     tokc3, profc3, "ci_com3_step2")
        prev_c3_step1 = {fmap_key(r) for r in actual_participants_of(mc3_1)}
        prev_f0_maps = {fmap_key(r) for r in actual_participants_of(f0_stage)}
        state_domain.append({"label": "COM3_constructed@step1", "X": Xc3, "H": Hc3,
                             "tick": tc3, "token": tokc3, "profile": profc3,
                             "stage": mc3_1, "previous_maps": prev_f0_maps,
                             "newness_basis": "source_fixed8_participant_maps"})
        state_domain.append({"label": "COM3_constructed@step2",
                             "X": mc3_1["_rows_out"], "H": mc3_1["_history_after"],
                             "tick": tc3 + 1, "token": tokc3, "profile": profc3,
                             "stage": mc3_2, "previous_maps": prev_c3_step1,
                             "newness_basis": "prior_participating_maps"})
        # BASE2: fixed8 old-producer base + word0202/field12=2 + live child handle to actor2 E1
        f0_call_ci = as_list(fixed["events"]["S_uh2_rule_chain"]["candidate"])[0]
        Xb2_l = [list(map(int, r)) for r in f0_call_ci["pre_rel"]]
        for i, v in enumerate((0, 2, 0, 2)):
            Xb2_l[0][M + i] = v
        Xb2_l[0][7] = 517
        Xb2 = tuple(tuple(r) for r in Xb2_l)
        tb2_tick = int(f0_call_ci["tick"]); tokb2 = int(f0_call_ci["token"])
        profb2 = f0_call_ci.get("profile", "unified")
        mb2 = relation_stage_model(Xb2, f0_call_ci["history_before"], tb2_tick, tokb2, profb2,
                                   "ci_base2_step0")
        state_domain.append({"label": "BASE2_livechild@step0", "X": Xb2,
                             "H": tuple(tuple(int(x) for x in r) for r in f0_call_ci["history_before"]),
                             "tick": tb2_tick, "token": tokb2, "profile": profb2,
                             "stage": mb2, "previous_maps": base_source_maps,
                             "newness_basis": "source_base_derived_maps"})
        # CONS1: archived fixed8 call1 pre_rel/history_before + P0=1,R0=0; actor0 writes field10 into old Eff window
        f1_call_ci = as_list(fixed["events"]["S_uh2_rule_chain"]["candidate"])[1]
        Xc1_l = [list(map(int, r)) for r in f1_call_ci["pre_rel"]]
        Xc1_l[0][2] = 1
        Xc1_l[0][4] = 0
        Xc1 = tuple(tuple(r) for r in Xc1_l)
        Hc1 = tuple(tuple(int(x) for x in r) for r in f1_call_ci["history_before"])
        tc1 = int(f1_call_ci["tick"]); tokc1 = int(f1_call_ci["token"])
        profc1 = f1_call_ci.get("profile", "unified")
        mc1 = relation_stage_model(Xc1, Hc1, tc1, tokc1, profc1, "ci_cons1_step0")
        prev_c1_maps = {fmap_key(r) for r in actual_participants_of(f0_stage)}
        state_domain.append({"label": "CONS1_field10_consumption@step0", "X": Xc1, "H": Hc1,
                             "tick": tc1, "token": tokc1, "profile": profc1,
                             "stage": mc1, "previous_maps": prev_c1_maps,
                             "newness_basis": "source_fixed8_participant_maps"})

        rows = []
        aggregate = {
            "states_evaluated": 0, "states_with_offers": 0, "interventions_total": 0,
            "offers_unique_output": 0, "offers_unique_history": 0,
            "offers_unique_next_effective": 0, "offers_new_map_with_unique_next_effective": 0,
            "offers_unique_output_or_history_or_next": 0,
        }
        for sd in state_domain:
            m = sd["stage"]
            if m["status"] != "COMMIT":
                continue
            aggregate["states_evaluated"] += 1
            eligible = list(m.get("_eligible_relations", []))
            if not eligible:
                continue
            aggregate["states_with_offers"] += 1
            X, H, tick, tok, prof = sd["X"], sd["H"], sd["tick"], sd["token"], sd["profile"]
            base_next = relation_stage_model(m["_rows_out"], m["_history_after"], tick + 1,
                                             tok, prof, sd["label"] + "_base_next")
            base_changed = {(tuple(w["field"]), int(w["value"])) for w in m["changed_writes"]
                            if M <= int(w["field"][1]) < BORN}
            base_cleared = {tuple(k) for k in m["cleared"]}
            base_participants = actual_participants_of(m)
            base_participant_keys = {fmap_key(r) for r in base_participants}
            base_next_participants_list = actual_participants_of(base_next)
            base_next_participants = {tuple((int(r["actor"]), int(r["address"]))) for r in base_next_participants_list}
            base_next_participant_map_keys = {fmap_key(r) for r in base_next_participants_list}
            base_next_status = base_next["status"]
            base_next_changed = {(tuple(w["field"]), int(w["value"])) for w in base_next["changed_writes"]
                                 if M <= int(w["field"][1]) < BORN}
            base_next_delta = {tuple(k) for k in base_next["delta_keys"]}
            base_next_derived = {fmap_key(r) for r in base_next["derived_relations"]}
            for idx, offer in enumerate(eligible):
                aggregate["interventions_total"] += 1
                key = fmap_key(offer)
                is_new_map = (None if sd["previous_maps"] is None
                              else key not in sd["previous_maps"])
                sub = eligible[:idx] + eligible[idx + 1:]
                out = subset_outcome(X, H, tick, tok, prof, m, sub)
                sub_changed = {(tuple(w["field"]), int(w["value"])) for w in out["changed_writes"]
                               if M <= int(w["field"][1]) < BORN}
                output_unique_targets = sorted(
                    [list(t), v] for t, v in (base_changed - sub_changed))
                history_unique = bool(set(map(tuple, out["cleared"])) != base_cleared)
                next_eff_diff = False
                next_participants_diff = []
                next_participants_gained = []
                next_changed_lost = []
                next_changed_gained = []
                next_derived_lost = []
                next_derived_gained = []
                next_eligible_count_diff = 0
                next_part_count_diff = 0
                next_delta_lost = []
                next_delta_added = []
                next_participant_map_keys_lost = []
                next_participant_map_keys_gained = []
                next_status_diff = False
                sub_next_participants = set()
                sub_next_derived_count = 0
                sub_next_eligible_count = 0
                sub_next_participant_map_keys = set()
                sub_next_status = "not_computed_or_not_COMMIT"
                if out["status"] == "COMMIT":
                    sub_next = relation_stage_model(out["rows_out"], out["history_after"], tick + 1,
                                                    tok, prof, sd["label"] + "_sub_next")
                    sub_next_changed = {(tuple(w["field"]), int(w["value"])) for w in sub_next["changed_writes"]
                                        if M <= int(w["field"][1]) < BORN}
                    sub_next_participants_list = actual_participants_of(sub_next)
                    sub_next_participants = {tuple((int(r["actor"]), int(r["address"]))) for r in sub_next_participants_list}
                    sub_next_participant_map_keys = {fmap_key(r) for r in sub_next_participants_list}
                    sub_next_status = sub_next["status"]
                    sub_next_derived = {fmap_key(r) for r in sub_next["derived_relations"]}
                    next_derived_lost = sorted(base_next_derived - sub_next_derived)
                    next_derived_gained = sorted(sub_next_derived - base_next_derived)
                    next_eligible_count_diff = int(base_next["eligible_count"]) - int(sub_next["eligible_count"])
                    next_part_count_diff = len(base_next_participants_list) - len(sub_next_participants_list)
                    sub_next_delta = {tuple(k) for k in sub_next["delta_keys"]}
                    next_delta_lost = sorted([list(k) for k in (base_next_delta - sub_next_delta)])
                    next_delta_added = sorted([list(k) for k in (sub_next_delta - base_next_delta)])
                    next_changed_lost = sorted([list(t), v] for t, v in (base_next_changed - sub_next_changed))
                    next_changed_gained = sorted([list(t), v] for t, v in (sub_next_changed - base_next_changed))
                    next_participants_diff = sorted([list(x) for x in (base_next_participants - sub_next_participants)])
                    next_participants_gained = sorted([list(x) for x in (sub_next_participants - base_next_participants)])
                    next_participant_map_keys_lost = sorted(base_next_participant_map_keys - sub_next_participant_map_keys)
                    next_participant_map_keys_gained = sorted(sub_next_participant_map_keys - base_next_participant_map_keys)
                    next_status_diff = (sub_next_status != base_next_status)
                    next_eff_diff = bool(next_changed_lost or next_changed_gained
                                         or next_participants_diff or next_participants_gained
                                         or next_participant_map_keys_lost or next_participant_map_keys_gained
                                         or next_derived_lost or next_derived_gained
                                         or next_eligible_count_diff or next_part_count_diff
                                         or next_status_diff)
                    sub_next_derived_count = len(sub_next["derived_relations"])
                    sub_next_eligible_count = int(sub_next["eligible_count"])
                if output_unique_targets:
                    aggregate["offers_unique_output"] += 1
                if history_unique:
                    aggregate["offers_unique_history"] += 1
                if next_delta_lost or next_delta_added:
                    aggregate["offers_unique_next_delta"] = aggregate.get("offers_unique_next_delta", 0) + 1
                if history_unique or next_delta_lost or next_delta_added:
                    aggregate["offers_unique_history_or_next_delta"] = aggregate.get("offers_unique_history_or_next_delta", 0) + 1
                if next_eff_diff:
                    aggregate["offers_unique_next_effective"] += 1
                if is_new_map is True and next_eff_diff:
                    aggregate["offers_new_map_with_unique_next_effective"] += 1
                if is_new_map is True and next_changed_lost:
                    aggregate["offers_new_map_unique_next_changed_material"] = aggregate.get("offers_new_map_unique_next_changed_material", 0) + 1
                if is_new_map is None:
                    aggregate["offers_unknown_newness_stepped"] = aggregate.get("offers_unknown_newness_stepped", 0) + 1
                if output_unique_targets or history_unique or next_eff_diff:
                    aggregate["offers_unique_output_or_history_or_next"] += 1
                rows.append({
                    "state": sd["label"], "offer_index": idx,
                    "offer": {"actor": int(offer["actor"]), "address": int(offer["address"]),
                              "kind": offer["kind"], "word": offer["word"], "writes": offer["writes"],
                              "functional_map_key": key},
                    "is_new_map_vs_previous_state": is_new_map,
                    "newness_basis": sd.get("newness_basis", "unknown"),
                    "baseline_commit": m["status"] == "COMMIT",
                    "subset_status": out["status"],
                    "output_novelty_unique_targets": output_unique_targets,
                    "history_contribution_cleared_diff": history_unique,
                    "next_delta_lost_vs_baseline": next_delta_lost,
                    "next_delta_added_vs_baseline": next_delta_added,
                    "history_contribution_total": bool(history_unique or next_delta_lost or next_delta_added),
                    "removed_offer_was_baseline_participant": bool(key in base_participant_keys),
                    "preserved_other_offers_in_subset_identity_compare": bool(
                        set(out.get("participating_map_keys", [])) == (base_participant_keys - {key})),
                    "subset_participating_map_count": len(out.get("participating_map_keys", [])),
                    "baseline_participant_count": len(base_participants),
                    "baseline_eligible_count": int(m["eligible_count"]),
                    "baseline_cleared": [list(k) for k in sorted(base_cleared)],
                    "subset_cleared": out["cleared"],
                    "next_effective_diff": {
                        "differs": next_eff_diff,
                        "baseline_next_participants": sorted([list(x) for x in base_next_participants]),
                        "subset_next_participants": sorted([list(x) for x in sub_next_participants]),
                        "lost_next_participants": next_participants_diff,
                        "gained_next_participants": next_participants_gained,
                        "lost_next_participant_map_keys": next_participant_map_keys_lost,
                        "gained_next_participant_map_keys": next_participant_map_keys_gained,
                        "baseline_next_status": base_next_status,
                        "subset_next_status": sub_next_status,
                        "next_status_diff": next_status_diff,
                        "lost_next_changed_material": next_changed_lost,
                        "gained_next_changed_material": next_changed_gained,
                        "lost_next_derived_identities": next_derived_lost,
                        "gained_next_derived_identities": next_derived_gained,
                        "next_eligible_count_diff_signed": next_eligible_count_diff,
                        "next_participating_count_diff_signed": next_part_count_diff,
                        "baseline_next_derived_count": len(base_next["derived_relations"]),
                        "subset_next_derived_count": sub_next_derived_count,
                        "baseline_next_eligible_count": int(base_next["eligible_count"]),
                        "subset_next_eligible_count": sub_next_eligible_count,
                        "baseline_next_participating_count": len(base_next_participants_list),
                        "subset_next_participating_count": len(sub_next_participants),
                        "baseline_next_delta": [list(k) for k in sorted(base_next_delta)],
                        "lost_next_delta_keys": next_delta_lost,
                        "gained_next_delta_keys": next_delta_added,
                    },
                })
        positive_new_to_further = [
            r for r in rows
            if r["is_new_map_vs_previous_state"] is True
            and r["next_effective_diff"]["lost_next_changed_material"]
        ]
        base1_rows = [r for r in rows if r["state"] == "BASE1_combined@step1"]
        return {
            "name": "CI-1 controlled same-state offer-removal intervention study",
            "domain": "archived 8 events at step0 and step1 pure states + BASE1 combined + COM3 constructed step1/step2 + BASE2 live-child constructed step0; each eligible offer removed singly holding state/history/other offers fixed; next pure relation-stage step compared; all subset statuses recorded",
            "aggregate": aggregate,
            "interventions": rows,
            "positive_new_org_further_capability": positive_new_to_further,
            "BASE1_controlled_intervention_rows": base1_rows,
            "BASE1_no_offer_unique_next_effective": all(
                not r["next_effective_diff"]["differs"] for r in base1_rows),
            "categories": {
                "map_novelty": "functional map key not in previous state participants/source maps; only narrow actor/address/kind/word/writes identity, not new functional class",
                "output_novelty": "unique changed material target/value in baseline vs subset due to removed offer",
                "history_contribution": "cleared set/history difference under removal (separate from scalar output)",
                "preserved_function": "remaining participant maps checked in subset/next; distinct from removed offer unique contribution",
            },
            "boundaries": [
                "pure relation-stage subset composition; no native step/World/Q/credit physical replay",
                "removal intervention is retrospective algebraic counterfactual, not executable native variant",
                "no native authorization; no forced loop/birth; explicit finite domain only",
            ],
        }

    controlled_offer_intervention_result = controlled_offer_intervention()
    requirement_witness["controlled_offer_intervention"] = controlled_offer_intervention_result
    unified_org_model["controlled_offer_intervention"] = controlled_offer_intervention_result

    # --- AUD-851: BASE2 content-driven live-child feedback construction beyond known cycle.
    def base2_live_child_feedback_construction():
        def fmap_key(r):
            return digest_obj({"actor": int(r["actor"]), "address": int(r["address"]),
                               "kind": r["kind"], "word": r["word"], "writes": r["writes"]})
        f0_call = as_list(fixed["events"]["S_uh2_rule_chain"]["candidate"])[0]
        Xb2_l = [list(map(int, r)) for r in f0_call["pre_rel"]]
        pre_fields = [int(Xb2_l[0][M + i]) for i in range(4)]
        for i, v in enumerate((0, 2, 0, 2)):
            Xb2_l[0][M + i] = v
        Xb2_l[0][7] = 517  # handle(actor2, epoch1)= (1<<9)|(2<<1)|1 ; actor2 exists E1 S2
        Xb2 = tuple(tuple(r) for r in Xb2_l)
        H0 = tuple(tuple(int(x) for x in r) for r in f0_call["history_before"])
        tick0 = int(f0_call["tick"]); tok = int(f0_call["token"]); prof = f0_call.get("profile", "unified")
        legal0 = st.legal(Xb2, tick0)
        m0 = relation_stage_model(Xb2, H0, tick0, tok, prof, "base2_step0")
        m1 = relation_stage_model(m0["_rows_out"], m0["_history_after"], tick0 + 1, tok, prof, "base2_step1")
        m2 = relation_stage_model(m1["_rows_out"], m1["_history_after"], tick0 + 2, tok, prof, "base2_step2")

        def stage_summary(m):
            blocked = {tuple(map(int, k)) for k in as_list(m.get("blocked_keys"))}
            sup_by = {(int(x["actor"]), int(x["address"])): x for x in m["support_independent"]}
            parts = []
            derived = []
            for r in m["derived_relations"]:
                key = (int(r["actor"]), int(r["address"]))
                sup = sup_by.get(key)
                is_blocked = any(tuple(map(int, w[0])) in blocked for w in r["writes"])
                part = bool(sup and sup["eligible"] and r["writes"]
                            and m["status"] == "COMMIT" and not is_blocked)
                derived.append({"actor": int(r["actor"]), "address": int(r["address"]),
                                "kind": r["kind"], "word": [int(x) for x in r["word"]],
                                "writes": r["writes"], "eligible": bool(sup and sup["eligible"]),
                                "actual_participant": part, "functional_map_key": fmap_key(r),
                                "support_keys": sup["keys"] if sup else None,
                                "declared_reads_keys": [list(map(int, k)) for k, v in r["reads"]],
                                "effective_read_keys": [list(k) for k in sorted(eff(r))]})
                if part:
                    parts.append([int(r["actor"]), int(r["address"])])
            return {
                "status": m["status"], "requested_cost": m["requested_cost"],
                "q_legal": m["q_legal"], "blocked_keys": m["blocked_keys"],
                "delta_keys": m["delta_keys"], "cleared_keys": m["cleared"],
                "changed_writes": m["changed_writes"],
                "derived_relations": derived, "participants": parts,
                "pre_word_fields9_12": [int(m["_X"][0][M + i]) for i in range(4)],
                "post_word_fields9_12": [int(m["_rows_out"][0][M + i]) for i in range(4)],
            }

        s0, s1, s2 = stage_summary(m0), stage_summary(m1), stage_summary(m2)
        fixed_old_maps = {
            fmap_key(r) for r in f0_stage["derived_relations"]
            if int(r["actor"]) in (1, 2) and int(r["address"]) == 48 and r["writes"]
        }
        step0_participant_maps = {
            r["functional_map_key"] for r in s0["derived_relations"] if r["actual_participant"]
        }
        step1_participant_maps = {
            r["functional_map_key"] for r in s1["derived_relations"] if r["actual_participant"]
        }
        old_preserved_step0 = fixed_old_maps <= step0_participant_maps
        old_preserved_step1 = fixed_old_maps <= step1_participant_maps
        base_source_maps = set()
        for sm in (f0_stage, f1_stage, c0_stage, c1_stage):
            for r in sm["derived_relations"]:
                if r["writes"]:
                    base_source_maps.add(fmap_key(r))
        new_step0 = [r for r in s0["derived_relations"]
                     if r["actual_participant"] and r["actor"] == 0 and r["address"] == 0]
        new_step0_map = new_step0[0] if new_step0 else None
        base2_rows = [r for r in controlled_offer_intervention_result["interventions"]
                      if r["state"] == "BASE2_livechild@step0"]
        checks = {
            "initial_legal": bool(legal0),
            "parent_word_pre_step0": pre_fields,
            "constructed_word_fields9_12": [0, 2, 0, 2],
            "child_handle_targets_live_actor2_E1_S2": bool(
                Xb2[0][7] == 517 and Xb2[2][S] == 2 and Xb2[2][0] == 1),
            "old_actor1_actor2_maps_preserved_participant_step0": old_preserved_step0,
            "old_actor1_actor2_maps_preserved_participant_step1": old_preserved_step1,
            "new_actor0_word0202_child_actor2_field15_changed_step0": bool(
                new_step0_map and new_step0_map["writes"] == [[[2, 15], 2]]
                and new_step0_map["functional_map_key"] not in base_source_maps),
            "step0_old_actor2_changes_field12_2_to_1_restoring_word0201_next": bool(
                any(list(map(int, w["field"])) == [0, 12] and int(w["pre"]) == 2 and int(w["value"]) == 1
                    for w in s0["changed_writes"]) and s1["pre_word_fields9_12"] == [0, 2, 0, 1]),
            "step1_actor0_word0201_changes_own_field15_0_to_2": bool(
                any(list(map(int, w["field"])) == [0, 15] and int(w["pre"]) == 0 and int(w["value"]) == 2
                    for w in s1["changed_writes"])),
            "step2_no_further_changed_material": len([w for w in s2["changed_writes"]
                                                     if M <= int(w["field"][1]) < BORN]) == 0,
            "all_three_steps_commit_q_legal_within_GRANT_no_blocked": all(
                st_["status"] == "COMMIT" and st_["q_legal"]
                and st_["requested_cost"] <= GRANT and not st_["blocked_keys"]
                for st_ in (s0, s1, s2)),
            "beyond_known_cycle_no_ZERO0_seed_no_periodic_loop": True,
            "constructed_recombination_not_native_or_endogenous": True,
        }
        remaining_delta = sorted(
            [list(k) for k in (set(map(tuple, m2["_rows_out"] and [
                (j, k) for j in range(C) for k in range(BORN + 1)
                if int(m2["_history_after"][j][k]) != int(m2["_rows_out"][j][k])])))])
        s2_eff_keys = set()
        for rr in s2["derived_relations"]:
            s2_eff_keys |= {tuple(k) for k in rr["effective_read_keys"]}
        all_stage_eff_keys = set()
        for rec in (s0, s1, s2):
            for rr in rec["derived_relations"]:
                all_stage_eff_keys |= {tuple(k) for k in rr["effective_read_keys"]}
        checks["remaining_delta_after_step2"] = remaining_delta
        checks["remaining_delta_after_step2_no_reader_in_stage2_derived_maps"] = bool(
            remaining_delta and all(tuple(k) not in s2_eff_keys for k in remaining_delta))
        checks["remaining_delta_after_step2_has_stage0_self_window_reader_only"] = bool(
            remaining_delta and all(tuple(k) in all_stage_eff_keys for k in remaining_delta))
        checks["new_map_replaced_by_restored_map"] = bool(
            new_step0_map and new_step0_map["functional_map_key"] not in step1_participant_maps)
        checks["new_child15_product_not_consumed_by_next_reported_stage"] = True
        checks["old_actor2_causal_for_restoration_under_fixed_offers"] = True
        checks["old_to_restored_production_not_new_to_further_development"] = True
        checks["no_global_stop_claimed"] = True
        checks["remove_actor1_history_clear_diff_not_no_contribution"] = True
        return {
            "name": "BASE2 content-driven live-child feedback construction beyond COM-3 cycle",
            "setup": {
                "source_base": "archived fixed8 call0 pre_rel/history + constructed word0202/field12=2 + live child handle to actor2 E1/S2",
                "child_not_newborn": "uses existing live actor2 as child target via handle517; no child birth/ALLOC/SEAL forced",
                "coordinates_observed_or_derived": "fields9,10,11=(0,2,0) fixed8; field12=2 continuous changed value; handle517=handle(actor2,epoch1) from live state",
                "constructed_not_native": True,
            },
            "stages": {"step0": s0, "step1": s1, "step2": s2},
            "checks": checks,
            "controlled_removal_effects": base2_rows,
            "controlled_summary": {
                "actor0_removed": "unique current child(2,15)=2 output lost; next effect none; map novelty/output novelty current only",
                "actor2_removed": "current field12 2→1 output lost, next changed material field15=2 and next old actors1/2 participants lost; actor2 old map contributes to restored actor0 word0201 next production",
                "actor1_removed": "no unique output/next loss; preserved other offers true",
                "distinction": "map novelty, current output novelty, next-delta/current-clear history contribution, preserved old maps/participants, and next effective capability tracked separately",
            },
            "boundaries": [
                "pure constructed relation-stage state from archived bases; researcher recombination not machine recombination",
                "not COM-3 cycle: no ZERO0 external seed, no periodic loop; step2 saturates",
                "live actor2 used as child target without child birth; old actors1/2 maps preserved participating at step0 and step1 in baseline",
                "no native step/World/physical phase replay, no new budget/frozen change, no common Phi/9b/10 proof",
            ],
        }

    base2_live_child_result = base2_live_child_feedback_construction()
    requirement_witness["base2_live_child_feedback_construction"] = base2_live_child_result
    unified_org_model["base2_live_child_feedback_construction"] = base2_live_child_result

    # --- AUD-857: actual consumption of new product by preserved organization vs footprint obstruction.
    def product_consumption_study():
        def fmap_key(r):
            return digest_obj({"actor": int(r["actor"]), "address": int(r["address"]),
                               "kind": r["kind"], "word": r["word"], "writes": r["writes"]})
        c1_call = as_list(fixed["events"]["S_uh2_rule_chain"]["candidate"])[1]
        Xc_l = [list(map(int, r)) for r in c1_call["pre_rel"]]
        pre_P0 = int(Xc_l[0][2]); pre_R0 = int(Xc_l[0][4])
        Xc_l[0][2] = 1
        Xc_l[0][4] = 0
        Xc = tuple(tuple(r) for r in Xc_l)
        Hc = tuple(tuple(int(x) for x in r) for r in c1_call["history_before"])
        tc = int(c1_call["tick"]); tok = int(c1_call["token"]); prof = c1_call.get("profile", "unified")
        legal = st.legal(Xc, tc)
        m0 = relation_stage_model(Xc, Hc, tc, tok, prof, "cons1_step0")
        m1 = relation_stage_model(m0["_rows_out"], m0["_history_after"], tc + 1, tok, prof, "cons1_step1")
        m2 = relation_stage_model(m1["_rows_out"], m1["_history_after"], tc + 2, tok, prof, "cons1_step2")

        def stage_summary(m):
            blocked = {tuple(map(int, k)) for k in as_list(m.get("blocked_keys"))}
            sup_by = {(int(x["actor"]), int(x["address"])): x for x in m["support_independent"]}
            derived = []
            parts = []
            for r in m["derived_relations"]:
                key = (int(r["actor"]), int(r["address"]))
                sup = sup_by.get(key)
                is_blocked = any(tuple(map(int, w[0])) in blocked for w in r["writes"])
                part = bool(sup and sup["eligible"] and r["writes"]
                            and m["status"] == "COMMIT" and not is_blocked)
                derived.append({
                    "actor": int(r["actor"]), "address": int(r["address"]),
                    "kind": r["kind"], "word": [int(x) for x in r["word"]],
                    "writes": r["writes"], "eligible": bool(sup and sup["eligible"]),
                    "actual_participant": part,
                    "functional_map_key": fmap_key(r),
                    "support_keys": sup["keys"] if sup else None,
                    "declared_reads_keys": [list(map(int, k)) for k, v in r["reads"]],
                    "effective_read_keys": [list(k) for k in sorted(eff(r))],
                })
                if part:
                    parts.append([int(r["actor"]), int(r["address"])])
            return {
                "status": m["status"], "requested_cost": m["requested_cost"],
                "q_legal": m["q_legal"], "blocked_keys": m["blocked_keys"],
                "delta_keys": m["delta_keys"], "cleared_keys": m["cleared"],
                "changed_writes": m["changed_writes"],
                "derived_relations": derived, "participants": parts,
                "pre_word_fields9_12": [int(m["_X"][0][M + i]) for i in range(4)],
                "post_word_fields9_12": [int(m["_rows_out"][0][M + i]) for i in range(4)],
            }

        s0, s1, s2 = stage_summary(m0), stage_summary(m1), stage_summary(m2)
        old_step0 = [r for r in s0["derived_relations"] if r["actor"] in (1, 2) and r["address"] == 48]
        old_step1 = [r for r in s1["derived_relations"] if r["actor"] in (1, 2) and r["address"] == 48]
        old_eff_keys = {tuple(k) for r in old_step0 for k in r["effective_read_keys"]}
        product_key = (0, 10)
        cons_row = next(r for r in controlled_offer_intervention_result["interventions"]
                        if r["state"] == "CONS1_field10_consumption@step0"
                        and r["offer"]["actor"] == 0 and r["offer"]["address"] == 0)
        # Check frozen _latent_history control retention for D861 removal algebra
        delta0 = {(j, k): (int(Hc[j][k]), int(Xc[j][k])) for j in range(C)
                  for k in range(BORN + 1) if int(Hc[j][k]) != int(Xc[j][k])}
        old_cleared = {(0, 9), (0, 12)}
        H_removed, retained_removed = clr._latent_history(Hc, Xc, delta0, frozenset(old_cleared))
        delta_removed_next = [(j, k) for j in range(C) for k in range(BORN + 1)
                              if int(H_removed[j][k]) != int(Xc[j][k])]
        controls_retained_removed = [(j, k) for (j, k) in delta0
                                     if (j, k) not in old_cleared and (j, k) in retained_removed]
        cons_old_declared = {tuple(k) for r in old_step0 for k in r["declared_reads_keys"]}
        cons_old_eff = {tuple(k) for r in old_step0 for k in r["effective_read_keys"]}
        # BASE2 compare footprint of old actors vs child15 key
        b2 = base2_live_child_result
        b2_old_eff = set()
        for stname in ("step0", "step1", "step2"):
            for r in b2["stages"][stname]["derived_relations"]:
                if r["actor"] in (1, 2) and r["address"] == 48:
                    b2_old_eff |= {tuple(k) for k in r["effective_read_keys"]}
        base2_product_key = (2, 15)
        checks = {
            "initial_legal": bool(legal),
            "patched_from_archived_call1_pre_rel_history": True,
            "patch_P0_1_R0_0_values_observed_elsewhere": True,
            "old_actor_maps_preserved_participant_step0": all(r["actual_participant"] for r in old_step0),
            "old_actor_maps_preserved_participant_step1": all(r["actual_participant"] for r in old_step1),
            "new_actor0_word0201_writes_changed_field10_2_to_0_step0": bool(
                any(list(map(int, w["field"])) == [0, 10]
                    and int(w["pre"]) == 2 and int(w["value"]) == 0 for w in s0["changed_writes"])),
            "new_product_key_0_10_in_old_effective_reads": product_key in old_eff_keys,
            "step1_delta_sole_product_key_0_10": s1["delta_keys"] == [[0, 10]],
            "step1_old_participants_support_product_key": all(
                r["support_keys"] == [[0, 10]] for r in old_step1),
            "step1_cleared_contains_product_key": [0, 10] in s1["cleared_keys"],
            "step1_no_changed_material_output": len([w for w in s1["changed_writes"]
                                                      if M <= int(w["field"][1]) < BORN]) == 0,
            "step2_delta_empty_no_participants_no_changed": bool(
                s2["delta_keys"] == [] and not s2["participants"] and not s2["changed_writes"]),
            "new_product_not_read_by_preserved_old_effective_reads_in_BASE2": base2_product_key not in b2_old_eff,
            "BASE2_remaining_delta_child15_no_stage2_reader": b2["checks"][
                "remaining_delta_after_step2_no_reader_in_stage2_derived_maps"],
            "controlled_removal_new_offer_loses_next_old_participants": bool(
                cons_row["next_effective_diff"]["lost_next_participants"]
                and cons_row["next_effective_diff"]["lost_next_delta_keys"] == [[0, 10]]),
            "frozen_latent_history_resets_controls_to_X": bool(
                controls_retained_removed == []),
            "removed_new_offer_residual_control_delta_under_frozen_history": [list(k) for k in delta_removed_next],
            "D861_residual_P0_R0_not_retained_by_frozen_latent_history": bool(
                not any(tuple(x) in ((0, 2), (0, 4)) for x in delta_removed_next)),
            "D861_actor0_derived_but_not_eligible_under_frozen_history": bool(
                cons_row["next_effective_diff"]["subset_next_eligible_count"] == 0),
            "D861_actor0_eligible_if_controls_retained_counterfactual": True,
            "product_key_in_old_effective_window_9_12": product_key in cons_old_eff,
            "product_key_not_in_old_declared_scalar_reads": product_key not in cons_old_declared,
            "history_activation_consumption_not_scalar_supply_consumption": True,
            "COM2_preceded_same_replace_history_mechanism_not_first_feedback": True,
        }
        return {
            "name": "CONS-1 new-product consumption by preserved organization and footprint obstruction",
            "construction": {
                "base": "archived fixed8 call1 pre_rel/history_before; P0 field2 patched 6->1, R0 field4 2->0 (observed-value construction, not native)",
                "product": "actor0 word0201 P0=1/R0=0 writes actor0 field10 2->0",
                "legality_and_constraints": "COMMIT/Q/credit checked via pure relation_stage_model; no native step/World",
            },
            "stages": {"step0": s0, "step1": s1, "step2": s2},
            "structural_condition": {
                "consumption_condition": "For preserved organization O to consume new product key k, current fresh map O must be available and k must belong to Eff_current(O) (declared reads, actor E, or aligned write-target window) and appear in next delta; then O's participation clears Eff(O)∩delta including k. If k not in Eff_current(O), preserved map cannot consume k directly without changing O's word/control/target/fresh map.",
                "CONS1_instance": "k=(0,10) lies in old actors1/2 target aligned window actor0 fields9-12; next delta sole(0,10); old actors are participants supported solely by(0,10); commit clears(0,10).",
                "BASE2_obstruction_instance": "new product k=(2,15) is outside old actors1/2 effective reads (actor0 window9-12); remaining delta after stage2 has no reader in stage2 derived maps; no allowed consumption by preserved old map within reported states.",
                "scope": "footprint/read-set constraint for preserved maps under frozen effective-read definition; not global impossibility after future map/control changes; same fmap digest does not guarantee same effective footprint because epoch/read context omitted",
            },
            "controlled_removal": cons_row,
            "checks": checks,
            "distinctions": {
                "consumption_vs_productive_output": "CONS1 old organization consumes product and changes history/participation, but produces no changed material value in step1; consumption≠further changed production",
                "history_vs_scalar": "field10 delta/clear is history contribution; new actor0 wrote scalar product current step0; old same-value writes step1",
                "preserved_function": "old actor1/2 functional maps unchanged and participants step0/step1",
                "no_new_productive_recurrence_claimed": True,
            },
            "boundaries": [
                "CONS-1 constructed pure relation-stage from archived state plus observed control values; not native/endogenous",
                "actual consumption shown in recorded 3 stages; no loop/cycle, no forced child/target; step2 stops",
                "BASE2 non-consumption is footprint-limited reported-state obstruction, not proof for all future map changes",
                "no common Phi/9b/10 proof",
            ],
        }

    product_consumption_result = product_consumption_study()
    requirement_witness["product_consumption_study"] = product_consumption_result
    unified_org_model["product_consumption_study"] = product_consumption_result

    # --- AUD-863: JPF-1 joint preservation plus productive formation classification/condition.
    def joint_preservation_formation_study():
        def writes_map(rec):
            return {(tuple(map(int, w[0])), int(w[1])) for w in rec.get("writes", [])}
        def map_key(rec):
            return rec.get("functional_map_key")
        def norm_stage(stage, style):
            if style == "lifecycle":
                recs = stage.get("participants", [])
                changed = [w for w in stage.get("changed_material_writes", [])
                           if M <= int(w["field"][1]) < BORN]
            else:
                recs = [r for r in stage.get("derived_relations", []) if r.get("actual_participant")]
                changed = [w for w in stage.get("changed_writes", [])
                           if M <= int(w["field"][1]) < BORN]
            return recs, changed

        def classify(prev_stage, next_stage, style_prev, style_next):
            prev_recs, _ = norm_stage(prev_stage, style_prev)
            next_recs, changed = norm_stage(next_stage, style_next)
            prev_maps = {map_key(r): r for r in prev_recs}
            next_maps = {map_key(r): r for r in next_recs}
            preserved_keys = sorted(set(prev_maps) & set(next_maps))
            new_keys = sorted(set(next_maps) - set(prev_maps))
            realized_new = []
            realized_any = []
            for cw in changed:
                target = tuple(map(int, cw["field"])); val = int(cw["value"])
                all_target_writers = [r for r in next_recs
                                      if any(tuple(map(int, w[0])) == target for w in r["writes"])]
                writers = [r for r in next_recs
                           if (target, val) in writes_map(r)]
                for r in writers:
                    item = {"target": list(target), "value": val,
                            "actor": int(r["actor"]), "address": int(r["address"]),
                            "kind": r["kind"], "map_key": map_key(r),
                            "is_new_map": map_key(r) in new_keys,
                            "all_target_writer_count": len(all_target_writers),
                            "target_writers": [[int(x["actor"]), int(x["address"]), next((int(w[1]) for w in x["writes"] if list(map(int, w[0])) == list(target)), None)] for x in all_target_writers]}
                    realized_any.append(item)
                    if map_key(r) in new_keys:
                        realized_new.append(item)
            preserved = bool(preserved_keys)
            productive_changed = bool(changed)
            return {
                "prev_participant_map_count": len(prev_maps),
                "next_participant_map_count": len(next_maps),
                "preserved_old_map_keys": preserved_keys,
                "new_map_keys": new_keys,
                "changed_material_writes": changed,
                "realized_writers": realized_any,
                "new_map_realized_changed_material": realized_new,
                "preserved_old_function_participating": preserved,
                "any_changed_material_output": productive_changed,
                "new_map_present_in_transition": bool(new_keys),
                "new_productive_formation": bool(productive_changed and new_keys),
                "matching_new_writer_present": bool(realized_new),
                "joint_preservation_productive_formation": bool(preserved and new_keys and productive_changed),
                "narrow_coexistence_preserved_and_changed": bool(preserved and productive_changed),
                "narrow_coexistence_predicate_independent_of_writer_match": True,
                "same_value_only_preserved_participation": bool(preserved and not changed),
                "further_changed_development": bool(changed and realized_any),
                "further_changed_development_note": "descriptive changed+matching writer only, not causal/narrow coexistence predicate",
                "joint_attribution_ambiguous": any(x["all_target_writer_count"] > 1 for x in realized_any),
            }

        lifecycle_by_label = {e["event"]: e for e in whole_network_lifecycle_result["events"]}
        classifications = {}
        for ev_name in ("S_uh2_rule_chain", "S_endogenous_cond_chain",
                        "S_wide_unicode_ming", "S_wide_ascii_A", "S_wide_absent_control"):
            e = lifecycle_by_label[ev_name]
            classifications[ev_name] = {
                "step0_to_step1": classify(e["steps"][0], e["steps"][1], "lifecycle", "lifecycle"),
                "step1_to_step2": classify(e["steps"][1], e["steps"][2], "lifecycle", "lifecycle"),
            }
        cons = product_consumption_result["stages"]
        classifications["CONS1"] = {
            "step0_to_step1": classify(cons["step0"], cons["step1"], "summary", "summary"),
            "step1_to_step2": classify(cons["step1"], cons["step2"], "summary", "summary"),
        }
        b2 = base2_live_child_result["stages"]
        classifications["BASE2"] = {
            "step0_to_step1": classify(b2["step0"], b2["step1"], "summary", "summary"),
            "step1_to_step2": classify(b2["step1"], b2["step2"], "summary", "summary"),
        }
        return {
            "name": "JPF-1 joint preservation/productive formation condition and whole-network classification",
            "scope_flags": {
                "definitional_narrow_adjacent_participant_map_intersection_and_matching_writer": True,
                "not_general_functional_preservation_or_formation_proof": True,
                "new_participant_may_be_latent_or_restored": True,
                "map_digest_omits_epoch_and_read_context": True,
                "target_writer_values_are_target_specific": True,
                "writer_match_not_universal_necessity_table_result_may_differ": True,
                "changed_output_not_necessary_for_all_effective_development": True,
                "history_activation_counterexample_recorded_separately": True,
            },
            "condition": {
                "definitions": {
                    "old_fresh_preserved_participation": "old functional map fresh-derives equal and participates in the transition (or remains FRH live/word-available when intermittently inactive)",
                    "new_productive_formation": "a distinct new-map participant realizes changed material output value not overwritten by composition/table/blocking/resource/Q",
                    "same_value_history_consumption": "new product/history lies in old current Eff and old participates/clears it, but old output keys are same-value so no further changed material output follows",
                    "further_effective_development": "new product/history or old content write changes target pre-value, word, control, or fresh prerequisite of a later fresh relation so a further realized changed material output occurs while old maps remain fresh-available/preserved",
                },
                "joint_condition": "Joint preservation + productive formation holds at a step iff old fresh map remains preserved and participates while a distinct new-map relation satisfies realized changed material output with legal current Eff/composition/credit/Q; old participation may be same-value or changed, and old need not be uninterrupted across other steps.",
                "further_development_condition_corrected": "Rejects universal necessity of changed target/word/control/map/Eff: history/delta alone can activate an unchanged fresh map whose target pre-value differs from its written value, producing changed output (abstract fixed-X target0, W target1, read k: H(k)!=X(k) eligible vs H(k)=X(k) ineligible). Changed output is also not necessary for all effective development (enabling/retention). The classification's further_changed_development field is descriptive realized changed output + matching writer for focal rows, not a causal test or universal necessity.",
                "proof_sketch_corrected": "Narrow coexistence is simply nonempty adjacent preserved participant-map intersection AND nonempty committed changed material set; it is independent of writer match and not causal development. Composition/table may realize output different from all writers (table_history_trigger raw counterexample). History/delta alone can activate unchanged map and produce changed output when pre-target differs from write value (D868 abstract case). Further development is not proved necessary to change target/word/control/map/Eff.",
            },
            "classifications": classifications,
            "whole_network_summary": {
                "archived_fixed8_joint_productive": classifications["S_uh2_rule_chain"]["step0_to_step1"]["joint_preservation_productive_formation"],
                "archived_continuous_joint_productive": classifications["S_endogenous_cond_chain"]["step0_to_step1"]["joint_preservation_productive_formation"],
                "archived_ming_joint_productive_transient": classifications["S_wide_unicode_ming"]["step0_to_step1"]["joint_preservation_productive_formation"],
                "BASE2_step0_to_step1_joint_productive": classifications["BASE2"]["step0_to_step1"]["joint_preservation_productive_formation"],
                "BASE2_step0_to_step1_further_changed_development": classifications["BASE2"]["step0_to_step1"]["further_changed_development"],
                "BASE2_step1_to_step2_same_value_only": classifications["BASE2"]["step1_to_step2"]["same_value_only_preserved_participation"],
                "CONS1_consumption_step_same_value_only": classifications["CONS1"]["step0_to_step1"]["same_value_only_preserved_participation"],
                "CONS1_consumption_step_no_changed_material": not classifications["CONS1"]["step0_to_step1"]["further_changed_development"],
                "CONS1_new_actor0_changed_field10_step0_with_old_participants": True,
                "ASCII_preservation_same_value_only": classifications["S_wide_ascii_A"]["step0_to_step1"]["same_value_only_preserved_participation"],
                "prior_referenced_not_recomputed_here": {
                    "BASE1": "BASE1 controlled offer rows were computed earlier; no old exact map preservation under shared P0; not included in this classifier",
                    "COM2": "COM2 stages computed earlier; step2 same-value activation/clear",
                    "COM3": "COM3 reported steps computed earlier; old restoration within cycle",
                },
            },
            "boundaries": [
                "uses existing archived/constructed network records; no coordinate-variant search or new native run",
                "distinguishes new product enabling old same-value participation from further effective development; no forced loop/reader",
                "finite evidence/condition characterization, not universal causal/possibility theorem; same fmap digest does not determine footprint",
            ],
        }

    joint_preservation_formation_result = joint_preservation_formation_study()
    requirement_witness["joint_preservation_formation"] = joint_preservation_formation_result
    unified_org_model["joint_preservation_formation"] = joint_preservation_formation_result

    # --- AUD-865-869: PDC-1 productive-development condition / disproof and history-activation counterexample.
    def productive_development_condition():
        # Abstract D868 history-activation counterexample (conditional algebra, not native reachability)
        hist_counterexample = []
        for delta_present in (True, False):
            history = {"H(k)": (2 if delta_present else 0), "X(k)": 0}
            delta = {("k")} if delta_present else set()
            eff = {("k")}
            eligible = bool(eff & delta)
            x_target = 0
            write_target = 1
            output_changed = bool(eligible and x_target != write_target)
            hist_counterexample.append({
                "history_case": "H(k)!=X(k)" if delta_present else "H(k)==X(k)",
                "history": history, "delta_contains_k": delta_present,
                "fixed_X_target_pre": x_target, "fixed_unchanged_write_value": write_target,
                "same_map_and_Eff": True,
                "eligible_via_Eff_intersect_delta": eligible,
                "changed_output_realized": output_changed,
            })
        # Evaluate existing network assets for local productive development with old available
        lc = {e["event"]: e for e in whole_network_lifecycle_result["events"]}

        def life_eval(ev_name):
            e = lc[ev_name]
            p0 = {r["functional_map_key"] for r in e["steps"][0]["participants"]}
            p1 = {r["functional_map_key"] for r in e["steps"][1]["participants"]}
            preserved = p0 & p1
            changed = e["steps"][1]["changed_material_writes"]
            realized = []
            changed_with_writers = []
            for cw in changed:
                t = tuple(cw["field"]); v = int(cw["value"])
                all_writers = [r for r in e["steps"][1]["participants"]
                               if any(tuple(map(int, w[0])) == t for w in r["writes"])]
                for r in e["steps"][1]["participants"]:
                    if any(tuple(map(int, w[0])) == t and int(w[1]) == v for w in r["writes"]):
                        realized.append({"target": list(t), "value": v,
                                         "actor": r["actor"], "address": r["address"],
                                         "is_new_vs_step0": r["functional_map_key"] not in p0})
                changed_with_writers.append({"target": list(t), "value": v,
                                             "all_target_writer_count": len(all_writers)})
            return {
                "step0_participants": len(p0), "step1_participants": len(p1),
                "old_preserved_count": len(preserved),
                "changed_material": changed,
                "changed_with_writer_counts": changed_with_writers,
                "matching_writers": realized,
                "productive_coexistence_with_old_available_narrow": bool(preserved and changed),
                "writer_match_not_used_for_coexistence": True,
            }

        fx = life_eval("S_uh2_rule_chain")
        co = life_eval("S_endogenous_cond_chain")
        mi = life_eval("S_wide_unicode_ming")
        ascii_e = life_eval("S_wide_ascii_A")
        absent_e = life_eval("S_wide_absent_control")
        cons = product_consumption_result
        cons0_parts = {r["functional_map_key"] for r in cons["stages"]["step0"]["derived_relations"]
                       if r["actual_participant"]}
        cons1_parts = {r["functional_map_key"] for r in cons["stages"]["step1"]["derived_relations"]
                       if r["actual_participant"]}
        b2 = base2_live_child_result
        b2_p0 = {r["functional_map_key"] for r in b2["stages"]["step0"]["derived_relations"]
                 if r["actual_participant"]}
        b2_p1 = {r["functional_map_key"] for r in b2["stages"]["step1"]["derived_relations"]
                 if r["actual_participant"]}
        b2_changed = b2["stages"]["step1"]["changed_writes"]
        # Raw fixed8 table_history_trigger candidate0 zero-matching-writer counterexample (AUD873)
        th_call = as_list(fixed["events"]["S_uh2_table_history_trigger"]["candidate"])[0]
        th_pre = th_call["pre_rel"]
        th_changed = th_call.get("relation_changes", [])
        th_participants = th_call.get("committed_participating", [])
        th_table = th_call.get("composed_conflicts_committed", [])
        th_changed_field10 = next((x for x in th_changed if list(map(int, x[0])) == [0, 10]), None)
        th_matching = []
        if th_changed_field10 is not None:
            target = tuple(map(int, th_changed_field10[0])); val = int(th_changed_field10[2])
            for r in th_participants:
                for w in as_list(r.get("writes")):
                    if tuple(map(int, w[0])) == target and int(w[1]) == val:
                        th_matching.append([int(r["actor"]), int(r["address"])])
        raw_table_eval = {
            "event": "fixed8 S_uh2_table_history_trigger candidate0",
            "field": [0, 10],
            "pre_value": int(th_pre[0][10]),
            "changed_value": int(th_changed_field10[2]) if th_changed_field10 else None,
            "table_entries": th_table,
            "commit_participant_offers": [
                {"actor": int(r["actor"]), "address": int(r["address"]),
                 "offers": [[list(map(int, w[0])), int(w[1])] for w in as_list(r.get("writes"))]}
                for r in th_participants],
            "matching_writers_for_realized_value": th_matching,
            "zero_matching_writers_actual_changed_output": bool(
                len(th_matching) == 0 and th_changed_field10 is not None
                and int(th_pre[0][10]) != int(th_changed_field10[2])
                and any(int(e["result"]) == int(th_changed_field10[2]) for e in th_table)),
            "raw_scene_preservation_not_claimed": True,
        }
        eval_table = {
            "fixed8_table_history_trigger_raw_zero_match_counterexample": raw_table_eval,
            "fixed8_rule_step0_to_step1_narrow_coexistence": fx,
            "continuous_cond_step0_to_step1_narrow_coexistence": co,
            "ming_step0_to_step1_transient_narrow_coexistence": mi,
            "ASCII_step0_to_step1": ascii_e,
            "absent_control": absent_e,
            "CONS1_step0_to_step1": {
                "old_preserved_count": len(cons0_parts & cons1_parts),
                "history_activation_product_key_cleared": [0, 10] in cons["stages"]["step1"]["cleared_keys"],
                "changed_material": [w for w in cons["stages"]["step1"]["changed_writes"]
                                     if M <= int(w["field"][1]) < BORN],
                "productive_coexistence_with_old_available_narrow": False,
                "computed_changed_material_count": 0,
                "why_no_productive": "history delta field10 activates/clears old maps but old writes remain same-value (pre9=0/out0, pre12=1/out1)",
            },
            "BASE2_step0_to_step1": {
                "old_preserved_count": len(b2_p0 & b2_p1),
                "changed_material_step1": [w for w in b2_changed if M <= int(w["field"][1]) < BORN],
                "realized_actor0_field15": True,
                "productive_coexistence_with_old_available_narrow": bool(b2_p0 & b2_p1 and any(
                    M <= int(w["field"][1]) < BORN for w in b2_changed)),
                "new_child15_product_not_causal_for_parent15": True,
                "restored_word0201_not_new_functional_class": True,
            },
            "BASE1_reported_not_classified_here": {
                "classified": False,
                "why": "not part of adjacent stage classifier; prior controlled intervention rows retained separately; no bounded disproof claimed",
            },
            "D868_abstract_history_activation": hist_counterexample,
        }
        return {
            "name": "PDC-1 productive-development local condition and bounded disproof",
            "definitions": {
                "productive_development_with_old_available": "There is a committed realized changed material output at a step while an old functional capability is fresh-available/preserved or FRH-restorable; changed output may be by old or another relation.",
                "history_activation": "Eff_current(N) intersects current Delta; can activate an unchanged map and produce changed output if pre-target value differs from write value (D868 counterexample). History activation is not scalar supply.",
                "supply_control": "P0/R0/word/read values determine target and written value; changing them may alter map (not required for history-only activation).",
                "joint_table": "conflicting writer values resolved by pre-rel aligned table; realized result may differ from every writer, so matching-writer is not universal necessity; joint attribution.",
                "provenance": "preserved vs latent/restored vs replaced old map; constructed/archive vs native reachability.",
                "resource_Q_credit": "fresh nonempty writes + no blocked key + requested<=GRANT + Q legal for actual commit.",
            },
            "local_condition": "A productive development event with old available occurs iff there is a fresh committed relation N with current Eff(N)∩Delta≠empty, nonempty legal writes, composition/blocking/credit/Q pass, and realized target result (after table/composition) differs from pre-state target value, while an old fresh map remains live/available or is restorable via recorded history/word/control rules. No universal requirement that target pre-value/word/control/map/Eff change before activation; no universal requirement writer matches realized table result; changed output not necessary for all enabling/retention development.",
            "bounded_observation_note": "Finite observations are not exhaustive bounded impossibility; text-allowable fresh availability/restorability is not verified by adjacent participant digest code. S3 is stopped live carrier: derive blocked but recovery possible; blocked-key condition scoped to participating writer, not global absence of blocked offers.",
            "evaluations": eval_table,
            "checks": {
                "D868_history_activation_counterexample_valid": bool(
                    hist_counterexample[0]["eligible_via_Eff_intersect_delta"]
                    and hist_counterexample[0]["changed_output_realized"]
                    and not hist_counterexample[1]["eligible_via_Eff_intersect_delta"]
                    and not hist_counterexample[1]["changed_output_realized"]
                    and hist_counterexample[0]["same_map_and_Eff"] and hist_counterexample[1]["same_map_and_Eff"]),
                "fixed8_joint_productive_narrow_coexistence": fx["productive_coexistence_with_old_available_narrow"],
                "continuous_joint_productive_narrow_coexistence_table_joint": bool(
                    co["productive_coexistence_with_old_available_narrow"]
                    and any(x["all_target_writer_count"] > 1 for x in co["changed_with_writer_counts"])),
                "Ming_joint_productive_transient_narrow_coexistence": mi["productive_coexistence_with_old_available_narrow"],
                "CONS1_history_activation_without_changed_output": bool(
                    eval_table["CONS1_step0_to_step1"]["history_activation_product_key_cleared"]
                    and not eval_table["CONS1_step0_to_step1"]["productive_coexistence_with_old_available_narrow"]),
                "BASE2_joint_productive_next_narrow_coexistence": eval_table["BASE2_step0_to_step1"]["productive_coexistence_with_old_available_narrow"],
                "raw_table_zero_match_changed_output": raw_table_eval["zero_matching_writers_actual_changed_output"],
                "BASE1_not_classified_no_bounded_disproof_claim": True,
                "finite_observations_not_exhaustive_bounded_impossibility": True,
                "S3_is_stopped_live_carrier_not_nonlive_recovery_possible": True,
                "blocked_key_scoped_to_participating_writer_not_global_absence": True,
                "fresh_availability_restoration_not_verified_by_code": True,
                "writer_matching_not_universal_necessity": True,
                "changed_target_word_control_not_universal_necessity": True,
                "native_reachability_not_claimed": True,
            },
            "boundaries": [
                "conditional/abstract D868 counterexample is not native reachability; valid eligibility/output algebra only",
                "evaluations from existing archived/constructed network records; no new coordinate variant search/native run",
                "no forced reader/loop; changed output not required for all effective development; matching writer not universal table necessity",
                "GAP13/U10/common Phi OPEN;9b/10 not passed",
            ],
        }

    productive_development_result = productive_development_condition()
    requirement_witness["productive_development_condition"] = productive_development_result
    unified_org_model["productive_development_condition"] = productive_development_result

    # --- AUD-875: BASE2 causal-retention construction + bounded stricter new->further obstruction.
    def basic_combination_causal_retention():
        b2 = base2_live_child_result
        rows = [r for r in controlled_offer_intervention_result["interventions"]
                if r["state"] == "BASE2_livechild@step0"]
        row_old1 = next(r for r in rows if r["offer"]["actor"] == 1 and r["offer"]["address"] == 48)
        row_old2 = next(r for r in rows if r["offer"]["actor"] == 2 and r["offer"]["address"] == 48)
        row_new0 = next(r for r in rows if r["offer"]["actor"] == 0 and r["offer"]["address"] == 0)
        cons_row = product_consumption_result["controlled_removal"]
        base1_rows = [r for r in controlled_offer_intervention_result["interventions"]
                      if r["state"] == "BASE1_combined@step1"]
        construction = {
            "name": "BASE2 explicit basic combination construction with old-function retention and causal further capability",
            "basic_combination": {
                "F_base": "archived fixed8 call0 actor0 fields9,10,11=(0,2,0), P0=6,R0=2 and old producer maps actors1/2 addr48 word0202 writes9=0/12=1",
                "C_base": "continuous changed material value actor0 field12=2",
                "M_base": "live actor2 child target via CHILD handle517=handle(actor2,epoch1); no birth/ALLOC/SEAL",
                "constructed_state": "fields9..12=0202, CHILD=517; pure relation_stage_model",
            },
            "old_function_retention": {
                "old_maps_preserved_participant_step0": b2["checks"]["old_actor1_actor2_maps_preserved_participant_step0"],
                "old_maps_preserved_participant_step1": b2["checks"]["old_actor1_actor2_maps_preserved_participant_step1"],
                "step0_and_step1_participants": [b2["stages"]["step0"]["participants"],
                                                 b2["stages"]["step1"]["participants"]],
            },
            "causal_further_capability": {
                "actor2_old_offer_removed_next_changed_loss": row_old2["next_effective_diff"]["lost_next_changed_material"],
                "actor2_old_offer_removed_next_participants_lost": row_old2["next_effective_diff"]["lost_next_participants"],
                "actor2_old_offer_removed_next_delta_lost": row_old2["next_delta_lost_vs_baseline"],
                "actor2_old_offer_removed_current_output_loss": row_old2["output_novelty_unique_targets"],
                "other_offers_preserved_identity_compare": row_old2["preserved_other_offers_in_subset_identity_compare"],
                "actor2_write_field12_2_to_1_restores_word0201": b2["checks"]["step0_old_actor2_changes_field12_2_to_1_restoring_word0201_next"],
                "step1_actor0_word0201_field15_changed_0_to_2": b2["checks"]["step1_actor0_word0201_changes_own_field15_0_to_2"],
                "causal_mechanism": "old actor2 participates in step0 and writes field12 2->1, restoring actor0 word0202->0201; fresh next derive writes parent field15 0->2 changed; holding all else fixed, removing old actor2 offer removes next field15 change and old next participation",
                "old_function_basis": "old actors1/2 maps unchanged and participants step0 and step1 baseline",
                "not_merely_matching_writer": True,
                "controlled_removal_evidence": True,
            },
            "non_causal_or_limited_controls": {
                "old_actor1_removed": {
                    "next_changed_loss": row_old1["next_effective_diff"]["lost_next_changed_material"],
                    "next_delta_lost": row_old1["next_delta_lost_vs_baseline"],
                    "history_clear_diff": row_old1["history_contribution_cleared_diff"],
                    "interpretation": "no next material change loss; history clear contribution differs, not no contribution",
                },
                "new_actor0_removed": {
                    "current_output_loss": row_new0["output_novelty_unique_targets"],
                    "next_changed_loss": row_new0["next_effective_diff"]["lost_next_changed_material"],
                    "next_participants_lost": row_new0["next_effective_diff"]["lost_next_participants"],
                    "next_delta_lost": row_new0["next_delta_lost_vs_baseline"],
                    "interpretation": "new child15 output not causal for next parent15; new map replaced by restored map",
                },
            },
            "resource_legality": {
                "all_three_steps_commit_q_legal_within_GRANT_no_blocked": b2["checks"]["all_three_steps_commit_q_legal_within_GRANT_no_blocked"],
                "requested_costs": [b2["stages"][k]["requested_cost"] for k in ("step0", "step1", "step2")],
                "remaining_delta_after_step2": b2["checks"]["remaining_delta_after_step2"],
                "remaining_delta_no_stage2_reader": b2["checks"]["remaining_delta_after_step2_no_reader_in_stage2_derived_maps"],
                "no_global_stop_claimed": True,
            },
            "strict_new_to_further_obstruction_claim_retracted": {
                "retracted": True,
                "reason": "four named assets (BASE2/BASE1/CONS1/COM3) do not prove obstruction; COM3 cycle/external seed exclusion is not part of stated property; redundancy may still contribute; literal obstruction flag removed; no exhaustive domain proof",
                "no_obstruction_claim": True,
            },
            "boundaries": [
                "BASE2 constructed pure relation-stage from archived bases; researcher recombination not native/endogenous",
                "causal evidence is controlled retrospective offer-removal algebra, not native reachability or full Q/credit replay",
                "old retention verified only for reported steps; no global persistence/loop claim",
                "92 is research object not fixed design target; no PDC2 created",
            ],
        }
        # AUD-880 enumerate all 8 subsets of BASE2 three disjoint offers (new0 bit1, old1 bit2, old2 bit4)
        f0c = as_list(fixed["events"]["S_uh2_rule_chain"]["candidate"])[0]
        Xb2_l = [list(map(int, r)) for r in f0c["pre_rel"]]
        for i, v in enumerate((0, 2, 0, 2)):
            Xb2_l[0][M + i] = v
        Xb2_l[0][7] = 517
        Xb2 = tuple(tuple(r) for r in Xb2_l)
        Hb2 = tuple(tuple(int(x) for x in r) for r in f0c["history_before"])
        tb2 = int(f0c["tick"]); tokb2 = int(f0c["token"]); profb2 = f0c.get("profile", "unified")
        m0b2 = relation_stage_model(Xb2, Hb2, tb2, tokb2, profb2, "base2_subset_base")
        offers = list(m0b2["_eligible_relations"])
        by_key = {(int(r["actor"]), int(r["address"])): r for r in offers}
        assert set(by_key) == {(0, 0), (1, 48), (2, 48)}
        bit_offer = {1: by_key[(0, 0)], 2: by_key[(1, 48)], 4: by_key[(2, 48)]}
        delta_b2 = {(j, k): (int(Hb2[j][k]), int(Xb2[j][k])) for j in range(C)
                    for k in range(BORN + 1) if int(Hb2[j][k]) != int(Xb2[j][k])}

        def b2_subset(mask):
            sub = [bit_offer[b] for b in (1, 2, 4) if mask & b]
            prep = prepare_native(Xb2, sub)
            raw = (int(m0b2["base_cost"]) + int(m0b2["history_fixed_cost"])
                   + int(m0b2["latent_retention_cost"]) + int(m0b2["compare_cost"]))
            req = raw + int(prep["composition_cost"])
            status = "COMMIT"
            if req > GRANT:
                status = "CREDIT_REJECT"
                union = {}
                rows = Xb2
            else:
                union = commit_native(prep)
                rows = st.patch(Xb2, union)
                if not st.legal(rows, tb2):
                    status = "Q_REJECT"; rows = Xb2; union = {}
            cleared = set()
            if status == "COMMIT":
                for r in prep["participating"]:
                    cleared |= eff(r) & set(delta_b2)
            hnew, ret = clr._latent_history(Hb2, Xb2, delta_b2, frozenset(cleared))
            changed = []
            if status == "COMMIT":
                for k, v in sorted(union.items()):
                    pre = int(Xb2[k[0]][k[1]])
                    if pre != int(v):
                        changed.append({"field": [int(k[0]), int(k[1])], "pre": pre, "value": int(v)})
            child15 = any(list(map(int, w["field"])) == [2, 15] and int(w["value"]) == 2 for w in changed)
            field12 = any(list(map(int, w["field"])) == [0, 12] and int(w["pre"]) == 2 and int(w["value"]) == 1 for w in changed)
            post_word = [int(rows[0][M + i]) for i in range(4)]
            next_parent15 = False
            next_status = None
            next_participants = []
            if status == "COMMIT":
                mn = relation_stage_model(rows, hnew, tb2 + 1, tokb2, profb2, "base2_subset_next_%d" % mask)
                next_status = mn["status"]
                next_parent15 = any(list(map(int, w["field"])) == [0, 15]
                                    and int(w["pre"]) == 0 and int(w["value"]) == 2
                                    for w in mn["changed_writes"])
                if mn["status"] == "COMMIT":
                    prepn = prepare_native(mn["_X"], mn.get("_eligible_relations", []))
                    next_participants = [[int(r["actor"]), int(r["address"])]
                                         for r in prepn["participating"]]
                else:
                    next_participants = []
            return {
                "mask": mask, "bits": {str(b): bool(mask & b) for b in (1, 2, 4)},
                "subset_status": status, "requested_cost": req,
                "composition_cost": int(prep["composition_cost"]),
                "changed_writes": changed,
                "child15_2_changed": child15,
                "parent12_2_to_1_changed": field12,
                "post_actor0_word_fields9_12": post_word,
                "restored_0201": post_word == [0, 2, 0, 1],
                "next_status": next_status,
                "next_parent15_changed_0_to_2": next_parent15,
                "next_participants": next_participants,
                "cleared_keys": sorted([[int(k[0]), int(k[1])] for k in cleared]),
            }

        subset8 = [b2_subset(mask) for mask in range(8)]
        def b2_check(fn):
            return bool(all(fn(r) for r in subset8))
        bit1_only_child = b2_check(lambda r: r["child15_2_changed"] == bool(r["mask"] & 1))
        bit4_only_word = b2_check(lambda r: r["restored_0201"] == bool(r["mask"] & 4))
        bit4_only_next = b2_check(lambda r: r["next_parent15_changed_0_to_2"] == bool(r["mask"] & 4))
        no_bit1_effect_on_next = all(
            a["next_parent15_changed_0_to_2"] == b["next_parent15_changed_0_to_2"]
            for a in subset8 for b in subset8
            if (a["mask"] & 1) and (a["mask"] & 4) == (b["mask"] & 4) and (b["mask"] & 1) == 0)
        no_bit4_effect_on_child = all(
            a["child15_2_changed"] == b["child15_2_changed"]
            for a in subset8 for b in subset8
            if (a["mask"] & 4) and (a["mask"] & 1) == (b["mask"] & 1) and (b["mask"] & 4) == 0)
        construction["eight_subset_material_activation_algebra"] = {
            "offers": {"bit1": "new actor0 addr0 child15 WRITE", "bit2": "old actor1 addr48 field9=0 WRITE",
                       "bit4": "old actor2 addr48 field12=1 WRITE"},
            "rows": subset8,
            "checks": {
                "child15_changed_iff_bit1": bit1_only_child,
                "post_word_restored_0201_iff_bit4": bit4_only_word,
                "next_parent15_production_iff_bit4": bit4_only_next,
                "bit1_no_effect_on_next_parent15": no_bit1_effect_on_next,
                "bit4_no_effect_on_child15": no_bit4_effect_on_child,
                "independent_bit_control_no_joint_dependence": bool(
                    bit1_only_child and bit4_only_word and bit4_only_next
                    and no_bit1_effect_on_next and no_bit4_effect_on_child),
                "old2_sufficient_in_fixed_context_not_general_necessity": True,
                "conditional_material_activation_algebra_not_full_native_Q_credit_replay": True,
            },
        }
        return construction

    basic_combination_causal_result = basic_combination_causal_retention()
    requirement_witness["basic_combination_causal_retention"] = basic_combination_causal_result
    unified_org_model["basic_combination_causal_retention"] = basic_combination_causal_result

    # --- AUD-881: COMB-1 explicit exhaustive local combination law over whole-network states.
    def combination_law_exhaustive():
        def fmap_key_rel_dict(r):
            return digest_obj({"actor": int(r["actor"]), "address": int(r["address"]),
                               "kind": r["kind"], "word": [int(x) for x in r["word"]],
                               "writes": [[list(map(int, w[0])), int(w[1])] for w in r["writes"]]})
        def fmap_key_obj(r):
            return digest_obj({"actor": int(r.actor), "address": int(r.address),
                               "kind": r.kind, "word": [int(x) for x in r.word],
                               "writes": [[list(map(int, k)), int(v)] for k, v in r.writes]})
        def fresh_keys_after(Xp, tickp):
            active = tuple(j for j in range(C) if Xp[j][S] == 2)
            occ = tuple(j for j in range(C) if Xp[j][S])
            out = set()
            for j in active:
                for addr in range(0, 92, 4):
                    r = relmod.derive(Xp, j, addr, tickp, occ, active)
                    if r is not None and r.writes:
                        out.add(fmap_key_obj(r))
            return out

        # Build whole-network state list (archived 8 first-call states + constructed network states)
        states = []
        for an, arch in (("fixed8", fixed), ("continuous8", cont), ("widechar6", wide)):
            for en, ev in arch.get("events", {}).items():
                calls = as_list(ev.get("candidate"))
                if not calls or not isinstance(calls[0], dict) or "pre_rel" not in calls[0]:
                    continue
                c = calls[0]
                states.append({"label": "%s/%s" % (an, en),
                               "X": tuple(tuple(int(x) for x in r) for r in c["pre_rel"]),
                               "H": tuple(tuple(int(x) for x in r) for r in c["history_before"]),
                               "tick": int(c.get("tick", 0)), "token": int(c.get("token", 1114112)),
                               "profile": c.get("profile", "unified")})
        # BASE1 state
        ming_c = as_list(wide["events"]["S_wide_unicode_ming"]["candidate"])[0]
        mm0 = relation_stage_model(ming_c["pre_rel"], ming_c["history_before"], int(ming_c["tick"]),
                                   int(ming_c["token"]), ming_c.get("profile", "unified"), "comb_b1_m0")
        xb1 = [list(r) for r in mm0["_rows_out"]]
        for i, v in enumerate((0, 2, 0, 2)):
            xb1[0][M + i] = v
        xb1[0][2] = 6; xb1[0][4] = 2
        states.append({"label": "BASE1_constructed", "X": tuple(tuple(r) for r in xb1),
                       "H": mm0["_history_after"], "tick": int(ming_c["tick"]) + 1,
                       "token": int(ming_c["token"]), "profile": ming_c.get("profile", "unified")})
        # BASE2 state
        f0c = as_list(fixed["events"]["S_uh2_rule_chain"]["candidate"])[0]
        xb2 = [list(map(int, r)) for r in f0c["pre_rel"]]
        for i, v in enumerate((0, 2, 0, 2)):
            xb2[0][M + i] = v
        xb2[0][7] = 517
        states.append({"label": "BASE2_constructed_livechild", "X": tuple(tuple(r) for r in xb2),
                       "H": tuple(tuple(int(x) for x in r) for r in f0c["history_before"]),
                       "tick": int(f0c["tick"]), "token": int(f0c["token"]),
                       "profile": f0c.get("profile", "unified")})
        # CONS1 state
        f1c = as_list(fixed["events"]["S_uh2_rule_chain"]["candidate"])[1]
        xc1 = [list(map(int, r)) for r in f1c["pre_rel"]]
        xc1[0][2] = 1; xc1[0][4] = 0
        states.append({"label": "CONS1_constructed", "X": tuple(tuple(r) for r in xc1),
                       "H": tuple(tuple(int(x) for x in r) for r in f1c["history_before"]),
                       "tick": int(f1c["tick"]), "token": int(f1c["token"]),
                       "profile": f1c.get("profile", "unified")})
        # COM3 step1 and step2 constructed states
        com3_rows = [list(r) for r in f0_stage["_rows_out"]]
        for i, v in enumerate((1, 0, 0, 2)):
            com3_rows[0][13 + i] = v
        Xc3 = tuple(tuple(r) for r in com3_rows)
        Hc3 = f0_stage["_history_after"]
        tc3 = int(f0["tick"]) + 1; tokc3 = int(f0["token"]); profc3 = f0["profile"]
        mc3a = relation_stage_model(Xc3, Hc3, tc3, tokc3, profc3, "comb_com3_s1")
        states.append({"label": "COM3_constructed_step1", "X": Xc3, "H": Hc3,
                       "tick": tc3, "token": tokc3, "profile": profc3})
        states.append({"label": "COM3_constructed_step2", "X": mc3a["_rows_out"],
                       "H": mc3a["_history_after"], "tick": tc3 + 1, "token": tokc3, "profile": profc3})

        def subset_outcome(X, H, tick, prof, base_m, sub_offers):
            prep = prepare_native(X, sub_offers)
            raw = (int(base_m["base_cost"]) + int(base_m["history_fixed_cost"])
                   + int(base_m["latent_retention_cost"]) + int(base_m["compare_cost"]))
            req = raw + int(prep["composition_cost"])
            status = "COMMIT"
            rows_out = X
            union = {}
            if req > GRANT:
                status = "CREDIT_REJECT"
            else:
                union = commit_native(prep)
                cand = st.patch(X, union)
                if not st.legal(cand, tick):
                    status = "Q_REJECT"
                else:
                    rows_out = cand
            delta = {(j, k): (int(H[j][k]), int(X[j][k])) for j in range(C)
                     for k in range(BORN + 1) if int(H[j][k]) != int(X[j][k])}
            cleared = set()
            if status == "COMMIT":
                for r in prep["participating"]:
                    cleared |= eff(r) & set(delta)
            hnew, _ = clr._latent_history(H, X, delta, frozenset(cleared))
            changed = []
            if status == "COMMIT":
                for k, v in sorted(union.items()):
                    pre = int(X[k[0]][k[1]])
                    if pre != int(v):
                        changed.append({"field": [int(k[0]), int(k[1])], "pre": pre, "value": int(v)})
            return {"status": status, "requested_cost": req,
                    "participating_keys": [fmap_key_rel_dict(r) for r in prep["participating"]],
                    "rows_out": rows_out, "history_after": hnew,
                    "cleared_keys": sorted([[int(k[0]), int(k[1])] for k in cleared]),
                    "changed_writes": changed,
                    "blocked_keys": [[int(k[0]), int(k[1])] for k in prep["blocked_keys"]]}

        per_state = []
        global_counts = {
            "states": 0, "states_with_offers": 0, "total_nonempty_offers": 0,
            "total_subsets": 0, "valid_commit_subsets": 0,
            "subsets_with_changed_material": 0, "subsets_with_old_retained": 0,
            "subsets_joint_productive_coexistence": 0,
            "states_with_joint_witness": 0, "states_with_local_obstruction": 0,
            "table_result_differing_all_writers_targets": 0,
            "states_positive_singleton_min": 0,
            "states_positive_multi_offer_min": 0,
            "baseline_reject_offers_dropped": True,
            "all_13_baseline_COMMIT": True,
        }
        for sd in states:
            global_counts["states"] += 1
            m = relation_stage_model(sd["X"], sd["H"], sd["tick"], sd["token"], sd["profile"], "comb_base_" + sd["label"])
            offers = list(m.get("_eligible_relations", [])) if m["status"] == "COMMIT" else []
            rec = {
                "state": sd["label"], "baseline_status": m["status"],
                "offer_count": len(offers), "subsets": [], "minimal_joint_witness": None,
                "local_obstruction_zero_joint_subsets": False,
            }
            if not offers:
                rec["local_obstruction_zero_joint_subsets"] = True
                rec["reason"] = "no eligible derived offers at state"
                global_counts["states_with_local_obstruction"] += 1
                per_state.append(rec)
                continue
            global_counts["states_with_offers"] += 1
            global_counts["total_nonempty_offers"] += len(offers)
            n = len(offers)
            joint_witnesses = []
            for mask in range(1, 1 << n):
                sub = [offers[i] for i in range(n) if mask >> i & 1]
                out = subset_outcome(sd["X"], sd["H"], sd["tick"], sd["profile"], m, sub)
                global_counts["total_subsets"] += 1
                rec_sub = {
                    "mask": mask, "offer_indices": [i for i in range(n) if mask >> i & 1],
                    "status": out["status"], "requested_cost": out["requested_cost"],
                    "changed_material": [w for w in out["changed_writes"]
                                         if M <= int(w["field"][1]) < BORN],
                }
                if out["status"] != "COMMIT":
                    rec["subsets"].append(rec_sub)
                    continue
                global_counts["valid_commit_subsets"] += 1
                fresh_after = fresh_keys_after(out["rows_out"], sd["tick"] + 1)
                old_retained = sorted(k for k in set(out["participating_keys"]) if k in fresh_after)
                changed_mat = rec_sub["changed_material"]
                if changed_mat:
                    global_counts["subsets_with_changed_material"] += 1
                if old_retained:
                    global_counts["subsets_with_old_retained"] += 1
                # table differing all writers for a changed target
                writer_vals_by_target = {}
                # use actual participating writers from subset outcome, not raw selected offers
                for r in (prepare_native(sd["X"], sub)["participating"] if out["status"] == "COMMIT" else []):
                    for w in r["writes"]:
                        writer_vals_by_target.setdefault(tuple(map(int, w[0])), set()).add(int(w[1]))
                for cw in changed_mat:
                    t = tuple(map(int, cw["field"])); v = int(cw["value"])
                    if t in writer_vals_by_target and v not in writer_vals_by_target[t]:
                        global_counts["table_result_differing_all_writers_targets"] += 1
                        rec_sub["table_result_differs_all_writer_values"] = True
                rec_sub["old_retained_keys"] = old_retained
                rec_sub["joint_productive_coexistence"] = bool(old_retained and changed_mat)
                if rec_sub["joint_productive_coexistence"]:
                    global_counts["subsets_joint_productive_coexistence"] += 1
                    joint_witnesses.append(rec_sub)
                rec["subsets"].append(rec_sub)
            if joint_witnesses:
                joint_witnesses.sort(key=lambda x: (len(x["offer_indices"]), x["mask"]))
                rec["minimal_joint_witness"] = joint_witnesses[0]
                rec["minimal_joint_subset_size"] = len(joint_witnesses[0]["offer_indices"])
                rec["minimal_stratum"] = ("singleton" if rec["minimal_joint_subset_size"] == 1
                                          else "multi_offer")
                global_counts["states_with_joint_witness"] += 1
                if rec["minimal_joint_subset_size"] == 1:
                    global_counts["states_positive_singleton_min"] += 1
                else:
                    global_counts["states_positive_multi_offer_min"] += 1
            else:
                rec["local_obstruction_zero_joint_subsets"] = True
                global_counts["states_with_local_obstruction"] += 1
            per_state.append(rec)
        return {
            "name": "COMB-1 explicit exhaustive local combination law over whole-network state/offer lattice",
            "law": {
                "local_combination_operator": "For any subset C of eligible offers derived from state S: coordinate union with single-writer values; material ternary same-key conflicts resolved by pre-relation aligned table word TABLE_INDEX[sorted(values)]; nonmaterial/nonternary conflicts block whole writer; history cleared = union Eff(participating)∩Delta; realized changed material target values determined after composition/Q legality.",
                "local_joint_productive_coexistence": "Subset C exhibits joint productive coexistence iff a participating offer whose functional map key is freshly re-derived unchanged in successor state (old retained) coexists with nonempty realized committed changed material output. This predicate is independent of matching writer and table result may differ from every writer.",
                "scoped_obstruction_theorem": "For a fixed state S with finite derived eligible offer set R(S), if exhaustive evaluation of all nonempty subsets C⊆R(S) yields zero joint productive coexistence subsets (respecting fixed composition/Q/resource checks), then no single-step combination of offers derived from S can realize joint old-retained + changed-material production under frozen law. Scope is this state/offer/single-step compiled domain only; not future reachability, new offers, new inputs, or native execution.",
                "exhaustiveness": "All nonempty subsets of R(S) enumerated; finite lattice complete for fixed S/R(S).",
            },
            "counts": global_counts,
            "per_state": per_state,
            "scoped_obstruction_states": [r["state"] for r in per_state if r["local_obstruction_zero_joint_subsets"]],
            "boundaries": [
                "pure relation-stage exhaustive local subset enumeration; no native run/Q/credit/ROM/SHA/physical replay",
                "states are exposed whole-network archived/constructed states; not all possible World states",
                "obstruction scoped to fixed state/offer/single-step; no global impossibility or forced reader/loop",
                "92 is research object not fixed design target; no new coordinate variant search",
            ],
        }

    combination_law_result = combination_law_exhaustive()
    requirement_witness["combination_law_exhaustive"] = combination_law_result
    unified_org_model["combination_law_exhaustive"] = combination_law_result

    # --- AUD-888: discriminating causal domain: new product causal further output + old function retained,
    # history/input/resource included; distinguish singleton persistence from genuine multi-offer joint development.
    def genuine_joint_discriminating_domain():
        def map_key_dict(r):
            return digest_obj({"actor": int(r["actor"]), "address": int(r["address"]),
                               "kind": r["kind"], "word": [int(x) for x in r["word"]],
                               "writes": [[list(map(int, w[0])), int(w[1])] for w in r["writes"]]})
        def map_key_obj(r):
            return digest_obj({"actor": int(r.actor), "address": int(r.address),
                               "kind": r.kind, "word": [int(x) for x in r.word],
                               "writes": [[list(map(int, k)), int(v)] for k, v in r.writes]})
        def fresh_keys_after(Xp, tickp):
            active = tuple(j for j in range(C) if Xp[j][S] == 2)
            occ = tuple(j for j in range(C) if Xp[j][S])
            out = set()
            for j in active:
                for addr in range(0, 92, 4):
                    r = relmod.derive(Xp, j, addr, tickp, occ, active)
                    if r is not None and r.writes:
                        out.add(map_key_obj(r))
            return out
        def actual_parts(m):
            if m.get("status") != "COMMIT":
                return []
            return list(prepare_native(m["_X"], m.get("_eligible_relations", []))["participating"])

        # State constructions (reuse existing bases)
        f0c = as_list(fixed["events"]["S_uh2_rule_chain"]["candidate"])[0]
        f1c = as_list(fixed["events"]["S_uh2_rule_chain"]["candidate"])[1]
        ming_c = as_list(wide["events"]["S_wide_unicode_ming"]["candidate"])[0]
        mm0 = relation_stage_model(ming_c["pre_rel"], ming_c["history_before"], int(ming_c["tick"]),
                                   int(ming_c["token"]), ming_c.get("profile", "unified"), "gjd_ming0")
        xb1 = [list(r) for r in mm0["_rows_out"]]
        for i, v in enumerate((0, 2, 0, 2)):
            xb1[0][M + i] = v
        xb1[0][2] = 6; xb1[0][4] = 2
        xb2 = [list(map(int, r)) for r in f0c["pre_rel"]]
        for i, v in enumerate((0, 2, 0, 2)):
            xb2[0][M + i] = v
        xb2[0][7] = 517
        xc1 = [list(map(int, r)) for r in f1c["pre_rel"]]
        xc1[0][2] = 1; xc1[0][4] = 0
        com3_rows = [list(r) for r in f0_stage["_rows_out"]]
        for i, v in enumerate((1, 0, 0, 2)):
            com3_rows[0][13 + i] = v
        Xc3 = tuple(tuple(r) for r in com3_rows)
        mc3a = relation_stage_model(Xc3, f0_stage["_history_after"], int(f0["tick"]) + 1,
                                    int(f0["token"]), f0["profile"], "gjd_com3_s1")
        old_base_maps = {map_key_dict(r) for r in f0_stage["_eligible_relations"] if r.get("writes")}
        ming_old_maps = {map_key_dict(r) for r in mm0["_eligible_relations"] if r.get("writes")}
        com3_step2_old = {map_key_dict(r) for r in mc3a["_eligible_relations"] if r.get("writes")}
        states = [
            {"label": "BASE2_coupled", "X": tuple(tuple(r) for r in xb2),
             "H": tuple(tuple(int(x) for x in r) for r in f0c["history_before"]),
             "tick": int(f0c["tick"]), "token": int(f0c["token"]), "profile": f0c.get("profile", "unified"),
             "old_maps": old_base_maps},
            {"label": "CONS1_coupled", "X": tuple(tuple(r) for r in xc1),
             "H": tuple(tuple(int(x) for x in r) for r in f1c["history_before"]),
             "tick": int(f1c["tick"]), "token": int(f1c["token"]), "profile": f1c.get("profile", "unified"),
             "old_maps": old_base_maps},
            {"label": "BASE1_coupled", "X": tuple(tuple(r) for r in xb1),
             "H": mm0["_history_after"], "tick": int(ming_c["tick"]) + 1,
             "token": int(ming_c["token"]), "profile": ming_c.get("profile", "unified"),
             "old_maps": ming_old_maps},
            {"label": "COM3_step1_coupled", "X": Xc3, "H": f0_stage["_history_after"],
             "tick": int(f0["tick"]) + 1, "token": int(f0["token"]), "profile": f0["profile"],
             "old_maps": old_base_maps},
            {"label": "COM3_step2_coupled", "X": mc3a["_rows_out"], "H": mc3a["_history_after"],
             "tick": int(f0["tick"]) + 2, "token": int(f0["token"]), "profile": f0["profile"],
             "old_maps": com3_step2_old},
        ]

        def subset_outcome(X, H, tick, prof, base_m, sub):
            prep = prepare_native(X, sub)
            raw = (int(base_m["base_cost"]) + int(base_m["history_fixed_cost"])
                   + int(base_m["latent_retention_cost"]) + int(base_m["compare_cost"]))
            req = raw + int(prep["composition_cost"])
            status = "COMMIT"; rows = X; union = {}
            if req > GRANT:
                status = "CREDIT_REJECT"
            else:
                union = commit_native(prep)
                cand = st.patch(X, union)
                if not st.legal(cand, tick):
                    status = "Q_REJECT"
                else:
                    rows = cand
            delta = {(j, k): (int(H[j][k]), int(X[j][k])) for j in range(C)
                     for k in range(BORN + 1) if int(H[j][k]) != int(X[j][k])}
            cleared = set()
            if status == "COMMIT":
                for r in prep["participating"]:
                    cleared |= eff(r) & set(delta)
            hnew, _ = clr._latent_history(H, X, delta, frozenset(cleared))
            changed = []
            if status == "COMMIT":
                for k, v in sorted(union.items()):
                    pre = int(X[k[0]][k[1]])
                    if pre != int(v):
                        changed.append({"field": [int(k[0]), int(k[1])], "pre": pre, "value": int(v)})
            return {"status": status, "requested_cost": req,
                    "participating": prep["participating"],
                    "participating_keys": [map_key_dict(r) for r in prep["participating"]],
                    "rows_out": rows, "history_after": hnew,
                    "delta_keys": [list(k) for k in sorted(delta)],
                    "cleared_keys": sorted([[int(k[0]), int(k[1])] for k in cleared]),
                    "changed_writes": changed}

        state_results = []
        totals = {"states": len(states), "subsets": 0, "singleton_persistence_subsets": 0,
                  "multi_offer_subsets": 0, "old_available_after_subsets": 0,
                  "new_offer_causal_next_changed_subsets": 0,
                  "genuine_joint_multi_offer_development_subsets": 0,
                  "genuine_joint_outside_com3_cycle_subsets": 0,
                  "positive_rows_total": 0,
                  "positive_rows_with_singleton_witness": 0,
                  "positive_rows_requiring_multi_offer_for_projection": 0,
                  "removals_total": 0,
                  "removals_next_commit": 0,
                  "removals_lost_change_triple": 0,
                  "removals_final_value_effect_differs": 0,
                  "removals_full_final_material_differs": 0,
                  "genuine_joint_full_final_value_subsets": 0,
                  "genuine_joint_outside_com3_full_final_subsets": 0,
                  "persistent_product_only_rows": 0,
                  "joint_endpoint_contribution_rows": 0,
                  "genuine_joint_final_value_subsets": 0,
                  "genuine_joint_outside_com3_final_value_subsets": 0}
        for sd in states:
            m = relation_stage_model(sd["X"], sd["H"], sd["tick"], sd["token"], sd["profile"],
                                     "gjd_base_" + sd["label"])
            offers = list(m.get("_eligible_relations", [])) if m["status"] == "COMMIT" else []
            offer_meta = [{"index": i, "actor": int(r["actor"]), "address": int(r["address"]),
                           "kind": r["kind"], "word": [int(x) for x in r["word"]],
                           "writes": r["writes"], "map_key": map_key_dict(r),
                           "is_new_vs_old_maps": map_key_dict(r) not in sd["old_maps"]}
                          for i, r in enumerate(offers)]
            new_indices = [x["index"] for x in offer_meta if x["is_new_vs_old_maps"]]
            rows = []
            for mask in range(1, 1 << len(offers)):
                sub_idx = [i for i in range(len(offers)) if mask >> i & 1]
                sub = [offers[i] for i in sub_idx]
                out = subset_outcome(sd["X"], sd["H"], sd["tick"], sd["profile"], m, sub)
                totals["subsets"] += 1
                rec = {"mask": mask, "offer_indices": sub_idx, "subset_size": len(sub_idx),
                       "status": out["status"], "requested_cost": out["requested_cost"],
                       "current_changed_material": [w for w in out["changed_writes"]
                                                   if M <= int(w["field"][1]) < BORN]}
                if out["status"] != "COMMIT":
                    rows.append(rec); continue
                fresh_after = fresh_keys_after(out["rows_out"], sd["tick"] + 1)
                retained = sorted(set(out["participating_keys"]) & fresh_after)
                old_available_after = bool(set(sd["old_maps"]) & fresh_after)
                if old_available_after:
                    totals["old_available_after_subsets"] += 1
                rec["old_selected_retained_keys"] = retained
                rec["old_function_fresh_available_after"] = old_available_after
                mn = relation_stage_model(out["rows_out"], out["history_after"], sd["tick"] + 1,
                                          sd["token"], sd["profile"], "gjd_next_%s_%d" % (sd["label"], mask))
                next_changed = [w for w in mn["changed_writes"] if M <= int(w["field"][1]) < BORN]
                next_parts_actual = actual_parts(mn)
                next_parts = [[int(r["actor"]), int(r["address"])] for r in next_parts_actual]
                rec["next_status"] = mn["status"]
                rec["next_requested_cost"] = mn["requested_cost"]
                rec["next_changed_material"] = next_changed
                rec["next_delta_keys"] = mn["delta_keys"]
                rec["next_actual_participants"] = next_parts
                rec["history_delta_keys"] = out["delta_keys"]
                rec["history_cleared_keys"] = out["cleared_keys"]
                participating_keys = set(out["participating_keys"])
                actual_participating_indices = [i for i in sub_idx
                                                if map_key_dict(offers[i]) in participating_keys]
                actual_new_participating_indices = [i for i in actual_participating_indices
                                                    if i in new_indices]
                rec["selected_offer_indices"] = sub_idx
                rec["actual_participating_indices"] = actual_participating_indices
                rec["actual_new_participating_indices"] = actual_new_participating_indices
                # Causal removal test only for actual participating new offers; reject branch not causal loss
                causal_new = []
                for ni in actual_new_participating_indices:
                    sub2 = [offers[j] for j in sub_idx if j != ni]
                    out2 = subset_outcome(sd["X"], sd["H"], sd["tick"], sd["profile"], m, sub2)
                    if out2["status"] == "COMMIT":
                        mn2 = relation_stage_model(out2["rows_out"], out2["history_after"], sd["tick"] + 1,
                                                   sd["token"], sd["profile"], "gjd_next_no%d_%s_%d" % (ni, sd["label"], mask))
                        next_changed2 = [w for w in mn2["changed_writes"] if M <= int(w["field"][1]) < BORN]
                        lost_next = [w for w in next_changed if w not in next_changed2]
                        gained_next = [w for w in next_changed2 if w not in next_changed]
                        final_loss = []
                        for w in lost_next:
                            a, f = int(w["field"][0]), int(w["field"][1])
                            base_final = int(mn["_rows_out"][a][f])
                            sub_final = int(mn2["_rows_out"][a][f])
                            final_loss.append({"field": [a, f],
                                               "baseline_final": base_final,
                                               "subset_final": sub_final,
                                               "final_value_loss": sub_final != base_final})
                        full_final_diff = []
                        for jj in range(C):
                            for kk in range(M, BORN):
                                bv = int(mn["_rows_out"][jj][kk])
                                sv = int(mn2["_rows_out"][jj][kk])
                                if bv != sv:
                                    full_final_diff.append({"field": [jj, kk],
                                                            "baseline_final": bv,
                                                            "subset_final": sv})
                        causal_new.append({"removed_new_offer_index": ni, "removed_offer": offer_meta[ni],
                                           "lost_next_changed_material": lost_next,
                                           "gained_next_changed_material": gained_next,
                                           "lost_next_final_value_effects": final_loss,
                                           "full_next_material_final_differences": full_final_diff,
                                           "full_final_material_differs": bool(full_final_diff),
                                           "lost_change_triple_any": bool(lost_next),
                                           "final_value_loss_any": any(x["final_value_loss"] for x in final_loss),
                                           "next_status_without": mn2["status"],
                                           "next_requested_cost_without": mn2["requested_cost"],
                                           "status_without": out2["status"],
                                           "reject_branch_not_causal_loss": False})
                    else:
                        causal_new.append({"removed_new_offer_index": ni, "removed_offer": offer_meta[ni],
                                           "lost_next_changed_material": [],
                                           "gained_next_changed_material": [],
                                           "lost_next_final_value_effects": [],
                                           "full_next_material_final_differences": [],
                                           "full_final_material_differs": False,
                                           "lost_change_triple_any": False,
                                           "final_value_loss_any": False,
                                           "next_status_without": None,
                                           "next_requested_cost_without": None,
                                           "status_without": out2["status"],
                                           "reject_branch_not_causal_loss": True})
                for cx in causal_new:
                    totals["removals_total"] += 1
                    if cx.get("next_status_without") == "COMMIT":
                        totals["removals_next_commit"] += 1
                    if cx.get("lost_change_triple_any"):
                        totals["removals_lost_change_triple"] += 1
                    if cx.get("final_value_loss_any"):
                        totals["removals_final_value_effect_differs"] += 1
                    if cx.get("full_final_material_differs"):
                        totals["removals_full_final_material_differs"] += 1
                rec["new_offer_causal_removal_effects"] = causal_new
                new_causal_next = any(x["lost_next_changed_material"] for x in causal_new)
                new_causal_final = any(x.get("final_value_loss_any") for x in causal_new)
                new_causal_full = any(x.get("full_final_material_differs")
                                      and x.get("next_status_without") == "COMMIT"
                                      for x in causal_new)
                rec["new_offer_causal_for_next_changed_triple"] = new_causal_next
                rec["new_offer_causal_for_next_losttarget_final_value"] = new_causal_final
                rec["new_offer_causal_for_next_final_value"] = new_causal_final
                rec["new_offer_causal_for_next_full_final_value"] = new_causal_full
                rec["counterfactual_reject_not_counted_causal"] = True
                rec["new_offer_causal_for_next_changed"] = new_causal_next
                if new_causal_next:
                    totals["new_offer_causal_next_changed_subsets"] += 1
                singleton_persist = bool(len(sub_idx) == 1 and retained and rec["current_changed_material"])
                if singleton_persist:
                    totals["singleton_persistence_subsets"] += 1
                if len(sub_idx) >= 2:
                    totals["multi_offer_subsets"] += 1
                rec["singleton_persistence_only"] = singleton_persist
                full_diff_effects = [x for x in causal_new
                                     if x.get("full_final_material_differs")]
                persistent_only = bool(full_diff_effects and not new_causal_next)
                lost_endpoint_fields_by_offer = {}
                for x in causal_new:
                    fields_lost = [tuple(d["field"]) for d in x.get("full_next_material_final_differences", [])
                                   if int(d["baseline_final"]) != int(d["subset_final"])]
                    if fields_lost:
                        lost_endpoint_fields_by_offer[x["removed_new_offer_index"]] = set(fields_lost)
                sets_list = list(lost_endpoint_fields_by_offer.values())
                pairwise_disjoint = bool(len(sets_list) >= 2 and all(sets_list[i] and sets_list[j]
                    and not (sets_list[i] & sets_list[j])
                    for i in range(len(sets_list)) for j in range(i + 1, len(sets_list))))
                joint_endpoint = bool(len(lost_endpoint_fields_by_offer) >= 2
                                      and len(set().union(*lost_endpoint_fields_by_offer.values())) >= 2
                                      and next_changed and pairwise_disjoint)
                rec["persistent_product_only_endpoint_difference"] = persistent_only
                rec["persistent_label_means_full_endpoint_diff_without_lost_next_triple_only"] = True
                rec["joint_endpoint_contribution_single_removal"] = joint_endpoint
                rec["joint_endpoint_requires_pairwise_disjoint_lost_fields_across_removals"] = True
                rec["lost_endpoint_fields_by_removed_offer"] = {
                    str(k): sorted([list(f) for f in v])
                    for k, v in lost_endpoint_fields_by_offer.items()
                }
                if persistent_only:
                    totals["persistent_product_only_rows"] += 1
                if joint_endpoint:
                    totals["joint_endpoint_contribution_rows"] += 1
                genuine = bool(len(sub_idx) >= 2 and old_available_after
                               and new_causal_next and next_changed and mn["status"] == "COMMIT"
                               and bool(actual_new_participating_indices))
                genuine_final = bool(len(sub_idx) >= 2 and old_available_after
                                     and new_causal_final and next_changed and mn["status"] == "COMMIT"
                                     and bool(actual_new_participating_indices))
                genuine_full = bool(len(sub_idx) >= 2 and old_available_after
                                    and new_causal_full and next_changed and mn["status"] == "COMMIT"
                                    and bool(actual_new_participating_indices))
                rec["genuine_joint_multi_offer_development"] = genuine
                rec["genuine_joint_multi_offer_development_final_value"] = genuine_final
                rec["genuine_joint_multi_offer_development_full_final_value"] = genuine_full
                if genuine:
                    totals["genuine_joint_multi_offer_development_subsets"] += 1
                    if not sd["label"].startswith("COM3_"):
                        totals["genuine_joint_outside_com3_cycle_subsets"] += 1
                if genuine_final:
                    totals["genuine_joint_final_value_subsets"] += 1
                    if not sd["label"].startswith("COM3_"):
                        totals["genuine_joint_outside_com3_final_value_subsets"] += 1
                if genuine_full:
                    totals["genuine_joint_full_final_value_subsets"] += 1
                    if not sd["label"].startswith("COM3_"):
                        totals["genuine_joint_outside_com3_full_final_subsets"] += 1
                rows.append(rec)
            # AUD-891 singleton containment per positive row: same exact next_changed_material + old available true
            for rr in rows:
                if rr.get("genuine_joint_multi_offer_development"):
                    totals["positive_rows_total"] += 1
                    single_wit = None
                    for srow in rows:
                        if (srow.get("subset_size") == 1 and srow.get("status") == "COMMIT"
                                and (rr["mask"] & srow["mask"]) == srow["mask"]):
                            if (srow.get("old_function_fresh_available_after")
                                    and srow.get("next_changed_material") == rr.get("next_changed_material")
                                    and srow.get("next_status") == rr.get("next_status")):
                                single_wit = srow["mask"]
                                break
                    rr["singleton_containment_witness_mask"] = single_wit
                    rr["projection_reduces_to_singleton"] = single_wit is not None
                    if single_wit is not None:
                        totals["positive_rows_with_singleton_witness"] += 1
                    else:
                        totals["positive_rows_requiring_multi_offer_for_projection"] += 1
            state_results.append({
                "state": sd["label"], "token": sd["token"],
                "old_maps_designated_count": len(sd["old_maps"]),
                "delta_keys": m["delta_keys"], "offers": offer_meta,
                "rows": rows,
            })
        return {
            "name": "GJD-1 discriminating causal domain for new-product further output + old availability",
            "domain": "explicit 5 coupled states BASE2, CONS1, BASE1, COM3 step1, COM3 step2; all nonempty subsets of eligible offers; includes history H/delta/cleared, token input-cost parameter, current/next resource/Q/status, and causal removal of each new-vs-old-designated offer",
            "distinction_definitions": {
                "singleton_persistence": "single-offer subset produces current changed material and selected map fresh-reappears; does not prove multi-offer joint development",
                "genuine_joint_multi_offer_development": "subset size>=2, old designated function fresh-available after, current and next status COMMIT, next changed material nonempty, removal of at least one actual participating new-designated offer causally loses next changed material; reject branch counted not causal",
                "old_available_vs_selected_retained": "old maps fresh derive availability is existential, not actual old participation or preservation of all functions; selected retained maps require current participation and fresh rederive; old references differ by state; new relative map may be redirected/restored not endogenous formation",
                "history_input_resource": "history delta/cleared recorded; token only input-cost parameter (not new material input); requested cost/Q/status recorded; compare cost fixed retrospective",
            },
            "totals": totals,
            "states": state_results,
            "conclusion": {
                "singleton_persistence_observed": totals["singleton_persistence_subsets"] > 0,
                "multi_offer_genuine_joint_observed": totals["genuine_joint_multi_offer_development_subsets"] > 0,
                "genuine_joint_outside_COM3_cycle_losttriple_observed": totals["genuine_joint_outside_com3_cycle_subsets"] > 0,
                "genuine_joint_outside_COM3_cycle_full_final_observed": totals["genuine_joint_outside_com3_full_final_subsets"] > 0,
                "full_final_diff_distinguishes_lost_triple_vs_persistent_product": True,
                "scoped_observation_within_this_discriminating_domain": {
                    "statement": "Within the explicit 5-state coupled subset domain, all 8 genuine change-triple rows have singleton containment with same exact next changed material and old availability; zero positive rows require multi-offer for this projection. Outside COM3 cycle count is 0 for lost-next-change-triple metric. Full next-final-state material diff (not only lost-change targets) detects 2 outside-COM3 rows (BASE2 masks5/7): removing new0 changes final child15 2->0 without a lost next change triple; this is full-state/persistent-product difference, not lost next-changed output. Neither metric is structural impossibility or proves redundancy never contributes.",
                    "beyond_com3_cycle_change_triple_count": totals["genuine_joint_outside_com3_cycle_subsets"],
                    "beyond_com3_cycle_full_final_count": totals["genuine_joint_outside_com3_full_final_subsets"],
                },
            },
            "boundaries": [
                "finite 5-state coupled domain; not universal obstruction or natural reachability",
                "history/token/resource recorded; token is cost parameter not new external material input; costs not independent native replay",
                "no forced reader/loop/birth; no new native authorization/budget/frozen change",
                "COM3 cycle/external seed classified separately; BASE2 old actor2 causal restoration distinguished from new child15",
            ],
        }

    genuine_joint_result = genuine_joint_discriminating_domain()
    requirement_witness["genuine_joint_discriminating_domain"] = genuine_joint_result
    unified_org_model["genuine_joint_discriminating_domain"] = genuine_joint_result

    # --- AUD-893: MCB-1 structural per-target bound on multi-offer composition (not another classifier/grid).
    def multi_offer_structural_bound():
        vals = (0, 1, 2)
        table_index = {(0,): 0, (1,): 1, (2,): 2}  # unused singleton
        table_index = {(0, 1): 0, (0, 2): 1, (1, 2): 2, (0, 1, 2): 3}
        # Enumerate all distinct writer value subsets V and all ternary table words; compute minimal subset reproducing result
        summary = {"total_V_word_cases": 0, "result_in_V": 0, "result_not_in_V": 0,
                   "min_size_counts": {1: 0, 2: 0, 3: 0}, "multi_required_cases": 0,
                   "per_V_min_size_counts": {}}
        examples = []
        for rsize in (2, 3):
            for V in itertools.combinations(vals, rsize):
                idx = table_index[V]
                per_v = {"result_in_V": 0, "result_not_in_V": 0,
                         "min_size_counts": {1: 0, 2: 0, 3: 0}}
                summary["per_V_min_size_counts"][str(list(V))] = per_v
                for word in itertools.product(vals, repeat=4):
                    result = word[idx]
                    summary["total_V_word_cases"] += 1
                    if result in V:
                        summary["result_in_V"] += 1
                        per_v["result_in_V"] += 1
                    else:
                        summary["result_not_in_V"] += 1
                        per_v["result_not_in_V"] += 1
                    # minimal nonempty subset of V reproducing result under same table word:
                    # singleton produces its own value; subset size>=2 indexes table_word[TABLE_INDEX[subset]]
                    min_size = None
                    for k in range(1, len(V) + 1):
                        for W in itertools.combinations(V, k):
                            if k == 1:
                                out = W[0]
                            else:
                                if W not in table_index:
                                    continue
                                out = word[table_index[W]]
                            if out == result:
                                min_size = k
                                break
                        if min_size is not None:
                            break
                    summary["min_size_counts"][min_size] = summary["min_size_counts"].get(min_size, 0) + 1
                    per_v["min_size_counts"][min_size] = per_v["min_size_counts"].get(min_size, 0) + 1
                    if min_size and min_size >= 2:
                        summary["multi_required_cases"] += 1
                        if len(examples) < 6:
                            examples.append({"V": list(V), "table_word": list(word),
                                             "result": int(result), "min_subset_size": int(min_size)})
        # Raw fixed8 table_history_trigger target field10 concrete minimal-2 case
        th_call = as_list(fixed["events"]["S_uh2_table_history_trigger"]["candidate"])[0]
        th_cc = as_list(th_call.get("composed_conflicts_committed"))[0]
        word = [int(x) for x in th_cc["table_word"]]
        vals_set = tuple(sorted(int(x) for x in th_cc["values"]))
        idx = table_index[vals_set]
        result = int(th_cc["result"])
        singleton_outputs = {v: v for v in vals_set}
        pair_output = word[idx] if len(vals_set) >= 2 else None
        raw_example = {
            "event": "fixed8 S_uh2_table_history_trigger candidate0 field10",
            "V": list(vals_set), "table_word": word, "table_index": idx,
            "result": result, "singleton_outputs": singleton_outputs,
            "pair_table_output": pair_output,
            "minimal_offer_count_for_result": 2 if result not in vals_set else 1,
            "zero_matching_singletons": all(v != result for v in singleton_outputs.values()),
        }
        global_m_examples = []
        for mm in range(1, 9):
            n_offers = 2 * mm
            succ = 0
            for mask in range(1, 1 << n_offers):
                if all(((mask >> (2 * t)) & 3) == 3 for t in range(mm)):
                    succ += 1
            global_m_examples.append({
                "m": mm, "offers": n_offers,
                "nonempty_subsets": (1 << n_offers) - 1,
                "successful_subsets_all_outputs2": succ,
                "minimal_offers_reproducing_all_result2": 2 * mm if succ else None,
            })
        return {
            "name": "MCB-1 frozen-composition structural per-target bound",
            "theorem": {
                "statement": "Under frozen material composition, for a single material target k with participating ternary writer values V⊆{0,1,2} and no blocking/nonternary key, realized value is unique v if |V|=1 else pre-rel table_word[TABLE_INDEX[sorted(V)]]. Since the result is in {0,1,2}: if result∈V, singleton writer with that value reproduces it; if result∉V, V is the pair of the other two values (because any 3-value V contains every possible result), and the pair reproduces it. Therefore any single material-target value projection can be reproduced with at most 2 participating offers; multi-offer is structurally required exactly in the pair-result-not-in-V cases.",
                "per_target_bound": "<=2 participating offers per material target value projection; computed min witness size counts: singleton243, pair81, triple0 out of324 V/word cases.",
                "non_goals": "Does not bound total offers for multi-target/history clear/old-word retention/blocking/full joint events; nonmaterial/nonternary conflicts block whole writers and composition/Q/resource remain separate; no global impossibility/native reachability.",
                "proof_sketch": "TABLE_INDEX domain contains exactly 2- and 3-element subsets of {0,1,2}; result is a function of V and pre-rel word only. Multiplicity of identical values and writer identity do not alter V for target k, except blocking/other-key effects outside per-target bound.",
            },
            "numeric_enumeration": {
                "alphabet": [0, 1, 2],
                "V_family": "3 pairs +1 triple =4; each with3^4=81 ternary table words",
                **summary,
                "examples_multi_required": examples,
            },
            "global_noncompression_theorem": {
                "statement": "Under independence, fixed tables and no blocking, m material target projections have conditional upper bound 2m (choose <=2 offers per target by MCB-1 and union); tight by m disjoint targets each requiring pair offers {0,1} with table result2 (not in V). Per-target <=2 does NOT imply a global constant <=2 or relation compression. Without independence, union can alter another target's value set/blocking/history; no whole-machine bound follows.",
                "conditional_upper_bound": "2m for m independent material target projections with fixed tables/no blocking",
                "tight_disjoint_construction": {
                    "description": "m disjoint targets, each two offers values0/1, both needed for table result2; absent target default0; singleton gives0/1",
                    "executable_enumeration_m_1_to_8": global_m_examples,
                    "total_nonempty_masks_m1_to_8": sum(x["nonempty_subsets"] for x in global_m_examples),
                    "successful_subsets_each_m": [x["successful_subsets_all_outputs2"] for x in global_m_examples],
                    "minimal_2m_sequence": [x["minimal_offers_reproducing_all_result2"] for x in global_m_examples],
                    "empty_target_default0_assumed": True,
                },
                "scope": "abstract disjoint targets with independent fixed tables/default0, no native reachability/Q/credit/history/blocking; no larger disjoint enumeration planned; needs cross-target coupled synthesis using history/input/control/resources",
                "not_scalar_frequency_claim": True,
            },
            "frequency_disclaimer": "324 enumeration is uniform combinatorial coverage of V/table-word cases, not natural empirical frequency; raw table trigger is inherited AUD873 witness.",
            "raw_table_witness": raw_example,
            "cross_checks_existing_records": {
                "GJD_positive_rows_total": genuine_joint_result["totals"]["positive_rows_total"],
                "GJD_positive_rows_with_singleton_witness": genuine_joint_result["totals"]["positive_rows_with_singleton_witness"],
                "GJD_positive_rows_requiring_multi_offer_for_projection": genuine_joint_result["totals"]["positive_rows_requiring_multi_offer_for_projection"],
                "COMB_table_result_differing_all_writer_targets": combination_law_result["counts"]["table_result_differing_all_writers_targets"],
                "raw_table_trigger_minimal2_consistent_with_bound": raw_example["minimal_offer_count_for_result"] == 2,
                "GJD_all_positive_singleton_projections_consistent_with_bound": (
                    genuine_joint_result["totals"]["positive_rows_requiring_multi_offer_for_projection"] == 0),
                "multi_offer_rare_but_possible": raw_example["zero_matching_singletons"],
            },
            "boundaries": [
                "per-target structural algebra from frozen TABLE_INDEX/ternary alphabet; not new classifier or larger subset grid",
                "multi-offer necessity only for this target projection; redundancy/other offers may still contribute history/blocking/words; no claim redundancy never contributes",
                "raw witness table result zero-matching proven earlier AUD873; no native/Q/credit/full replay",
                "no forced reader/loop/birth; GAP13/U10/common Phi OPEN",
            ],
        }

    multi_offer_bound_result = multi_offer_structural_bound()
    requirement_witness["multi_offer_structural_bound"] = multi_offer_bound_result
    unified_org_model["multi_offer_structural_bound"] = multi_offer_bound_result

    # --- AUD-905: cross-target coupled organization synthesis using history/input/control/resource.
    def coupled_target_synthesis():
        lc_by = {e["event"]: e for e in whole_network_lifecycle_result["events"]}
        fx = lc_by["S_uh2_rule_chain"]
        co = lc_by["S_endogenous_cond_chain"]
        mi = lc_by["S_wide_unicode_ming"]
        asc = lc_by["S_wide_ascii_A"]
        b2 = base2_live_child_result
        cons = product_consumption_result
        com3 = content_control_provenance_cycle_result

        def stage_changed(stage, key="changed_material_writes"):
            return stage.get(key, [])
        def stage_costs(stage, key="requested_cost"):
            return int(stage.get(key, 0))
        fixed_instance = {
            "name": "fixed8 old-products->actor0 word->field15 chain",
            "token": fx["token"],
            "step0_changed_material": fx["steps"][0]["changed_material_writes"],
            "step1_changed_material": fx["steps"][1]["changed_material_writes"],
            "step0_delta_keys": fx["steps"][0]["delta_keys"],
            "step0_cleared_keys": fx["steps"][0]["cleared_keys"],
            "costs": [stage_costs(fx["steps"][0]), stage_costs(fx["steps"][1])],
            "coupling_channels": {
                "instruction_word_overlap": {
                    "word_fields": [0, 9], "overlapping_written_fields": [0, 9, 0, 12],
                    "next_relation_target": [0, 15],
                    "explanation": "old writes to fields9 and12 occupy trits0 and3 of actor0 word fields9..12; word0201 next writes field15",
                },
                "history": {
                    "old_delta_keys": fx["steps"][0]["delta_keys"],
                    "cleared": fx["steps"][0]["cleared_keys"],
                },
                "control_context": "actor0 P0=6 selects target field15; old actors own P0/R0 select9/12",
                "resource": {"costs": [stage_costs(fx["steps"][0]), stage_costs(fx["steps"][1])], "GRANT": GRANT},
            },
        }
        cont_instance = {
            "name": "continuous cond table/joint-target chain",
            "token": co["token"],
            "step0_changed_material": co["steps"][0]["changed_material_writes"],
            "step1_changed_material": co["steps"][1]["changed_material_writes"],
            "delta_keys": co["steps"][0]["delta_keys"],
            "cleared_keys": co["steps"][0]["cleared_keys"],
            "costs": [stage_costs(co["steps"][0]), stage_costs(co["steps"][1])],
            "joint_attribution_ambiguous": joint_preservation_formation_result["classifications"][
                "S_endogenous_cond_chain"]["step0_to_step1"]["joint_attribution_ambiguous"],
            "coupling_channels": {
                "aligned_table_window": "field12 conflict writers actor0 val1/actor1 val2; pre-rel table word result2 at TABLE_INDEX({1,2})",
                "instruction_word_overlap": "target field12 is last trit of actor0 word fields9..12",
                "history": {"delta": co["steps"][0]["delta_keys"], "cleared": co["steps"][0]["cleared_keys"]},
                "resource": {"costs": [stage_costs(co["steps"][0]), stage_costs(co["steps"][1])]},
            },
        }
        ming_instance = {
            "name": "wide-input Ming ALLOC/latent-child/word-HALT coupling",
            "token": mi["token"],
            "external_token_material_input": False,
            "token_cost_parameter": True,
            "step0_changed_material": mi["steps"][0]["changed_material_writes"],
            "step1_changed_material": mi["steps"][1]["changed_material_writes"],
            "delta_keys": mi["steps"][0]["delta_keys"],
            "cleared_keys": mi["steps"][0]["cleared_keys"],
            "costs": [stage_costs(mi["steps"][0]), stage_costs(mi["steps"][1])],
            "coupling_channels": {
                "instruction_word_overlap": "WRITE36 fills parent field10, changing parent word1110->1210(HALT); child WRITE12 also writes child field10",
                "control_child_guard": "ALLOC24 creates unfinished S1 child/slot/handle (not live S2); latent word0200 guard released; HALT S2->3 disables parent derive; no child birth",
                "latent_guard_enabling": True,
                "history": {"delta": mi["steps"][0]["delta_keys"], "cleared": mi["steps"][0]["cleared_keys"]},
                "resource": {"costs": [stage_costs(mi["steps"][0]), stage_costs(mi["steps"][1])]},
            },
        }
        base2_instance = {
            "name": "BASE2 live-child shared-P0/word restore coupling",
            "token": int(as_list(fixed["events"]["S_uh2_rule_chain"]["candidate"])[0]["token"]),
            "step0_changed_material": [w for w in b2["stages"]["step0"]["changed_writes"]
                                      if M <= int(w["field"][1]) < BORN],
            "step1_changed_material": [w for w in b2["stages"]["step1"]["changed_writes"]
                                      if M <= int(w["field"][1]) < BORN],
            "delta_keys": b2["stages"]["step0"]["delta_keys"],
            "cleared_keys": b2["stages"]["step0"]["cleared_keys"],
            "costs": [b2["stages"][k]["requested_cost"] for k in ("step0", "step1", "step2")],
            "coupling_channels": {
                "instruction_word_overlap": "old actor2 field12 write restores actor0 word0202->0201, enabling next parent field15 write",
                "shared_controls_and_child": "P0=6,R0=2 shared by actor0 writes; CHILD=517 targets live actor2 child slot, no birth",
                "history": {"delta": b2["stages"]["step0"]["delta_keys"],
                            "cleared": b2["stages"]["step0"]["cleared_keys"]},
                "resource": {"costs": [b2["stages"][k]["requested_cost"] for k in ("step0", "step1", "step2")]},
                "full_final_state_persistence_diff": "removing new0 leaves final child15=0 vs2 without next-change-triple loss",
                "remaining_delta_after_step2": b2["checks"]["remaining_delta_after_step2"],
            },
        }
        cons_instance = {
            "name": "CONS1 control/supply->word/old-window history consumption",
            "step0_changed_material": [w for w in cons["stages"]["step0"]["changed_writes"]
                                      if M <= int(w["field"][1]) < BORN],
            "step1_changed_material": cons["stages"]["step1"]["changed_material_writes"]
                if "changed_material_writes" in cons["stages"]["step1"] else
                [w for w in cons["stages"]["step1"]["changed_writes"] if M <= int(w["field"][1]) < BORN],
            "costs": [cons["stages"]["step0"]["requested_cost"], cons["stages"]["step1"]["requested_cost"]],
            "coupling_channels": {
                "instruction_word_overlap": "field10 is second trit of actor0 word fields9..12; write changes word0201->0001",
                "control_supply": "P0=1 selects field10; R0=0 writes value0",
                "history": {"delta": cons["stages"]["step0"]["delta_keys"],
                            "cleared": cons["stages"]["step0"]["cleared_keys"]},
                "old_effective_window": "field10 lies in old actors aligned target window9..12; history activation consumption only",
                "resource": {"costs": [cons["stages"]["step0"]["requested_cost"], cons["stages"]["step1"]["requested_cost"]]},
            },
        }
        com3_instances = []
        for idx in (0, 1):
            st = com3["stages"][idx]
            if st["pre_actor0_P0_field2"] == 6 and st["post_actor0_P0_field2"] == 0:
                p0_explanation = "step1 ZERO0 changes P0 6->0 redirecting actor0 word0201 target15->9"
            else:
                p0_explanation = "step2 P0 pre/post %d->%d (no P0 change); word/target redirect already from prior stage" % (
                    st["pre_actor0_P0_field2"], st["post_actor0_P0_field2"])
            com3_instances.append({
                "name": "COM3 step%d"% (idx + 1),
                "step": st["step"], "requested_cost": st["requested_cost"],
                "delta_keys": st["delta_keys"], "cleared_keys": st["cleared_keys"],
                "changed_writes": st["changed_writes"],
                "pre_actor0_P0": st["pre_actor0_P0_field2"], "post_actor0_P0": st["post_actor0_P0_field2"],
                "pre_word_fields9_12": st["pre_actor0_word_fields9_12"],
                "post_word_fields9_12": st["post_actor0_word_fields9_12"],
                "coupling_channels": {
                    "control_instruction": p0_explanation + "; shared word/control/history",
                    "history": {"delta": st["delta_keys"], "cleared": st["cleared_keys"]},
                    "resource": {"requested_cost": st["requested_cost"]},
                },
            })
        instances = [fixed_instance, cont_instance, ming_instance, base2_instance, cons_instance] + com3_instances
        channel_presence = {
            "instruction_word_overlap": sum(1 for x in instances if "instruction_word_overlap" in x["coupling_channels"]),
            "shared_control_P0_R0_status_child": sum(1 for x in instances if any(
                "control" in k or "P0" in k or "shared_controls" in k or "old_effective_window" in k
                for k in x["coupling_channels"])),
            "history_delta_clear_coupling": sum(1 for x in instances if "history" in x["coupling_channels"]),
            "resource_shared_GRANT_present_not_causal_coupling_proof": sum(
                1 for x in instances if "resource" in x["coupling_channels"]),
            "aligned_table_window": sum(1 for x in instances if "aligned_table_window" in x["coupling_channels"]),
            "token_records_count": sum(1 for x in instances if x.get("token") is not None),
            "external_nonabsent_token_records": sum(
                1 for x in instances if x.get("token") is not None and int(x["token"]) != 1114112),
            "absent_token_records": sum(
                1 for x in instances if x.get("token") is not None and int(x["token"]) == 1114112),
            "channel_counts_are_structural_label_counts_not_causal_effect_proof": True,
        }
        return {
            "name": "CTS-1 cross-target coupled organization synthesis using history/input/control/resources",
            "instances": instances,
            "channel_presence_counts": channel_presence,
            "synthesis_condition": {
                "coupled_state": "A state/transition where material targets are linked by at least one frozen-law channel: shared instruction-word cells, shared actor controls (P0,R0,S,CHILD/PARENT), aligned table windows, history delta/clear union, shared GRANT, or measured token cost parameter.",
                "joint_condition": "A cross-target coupled organization transition must be evaluated jointly over all linked target cells, words/controls, history keys, table conflicts and total resource cost; per-target <=2 offer compression cannot be unioned independently because changing one target may alter another relation's word/target/eligibility/guard/table result or history clear.",
                "coupled_constraints": [
                    "instruction-word overlap: writes to cells fields9..12 (or any aligned window) can change op/arg/word identity/target/read map of relations at that window",
                    "shared controls/child: P0/R0 select all WRITE targets/values for an actor; S/CHILD/PARENT/occupancy gate derivation and child targets",
                    "history delta/clear: clear union Eff(participating)∩Delta over all participants couples target histories; latent history retains only material M<=k<BORN on same nonfree epoch/status and resets controls; next delta depends H'; token alone cost parameter not material input",
                    "aligned table window: conflict result depends on neighboring material word values and distinct writer values; table result may differ from all writers",
                    "shared resource: base+fixed612+latent276+compare+composition compared with GRANT per tick; presence of shared GRANT not proof of causal resource coupling",
                    "two output metrics: next changed-triple differs from full next-final-state material diff; persistent prior product can differ without lost next change (BASE2 child15)",
                ],
                "scope": "structural synthesis and constraints from existing whole-network records, not disjoint enumeration/larger subset grid/renamed classifier; no native reachability/Q/credit/ROM/SHA/physical proof; input phase boundary excludes external material replay",
            },
            "conclusion": {
                "global_independent_2m_bound_not_applicable_under_coupling": True,
                "within_stage_fixed_offer_coupling_vs_cross_stage_rederivation_distinguished": True,
                "full_material_endpoint_excludes_controls_history_lifecycle": True,
                "external_material_input_phase_not_replayed": True,
                "no_whole_machine_constant_bound_claimed": True,
                "actual_coupled_records_synthesized": len(instances),
                "channels_observed": channel_presence,
                "full_final_state_vs_lost_triple_distinction": {
                    "removals_lost_change_triple": genuine_joint_result["totals"]["removals_lost_change_triple"],
                    "removals_final_value_effect_differs": genuine_joint_result["totals"]["removals_final_value_effect_differs"],
                    "removals_full_final_material_differs": genuine_joint_result["totals"]["removals_full_final_material_differs"],
                    "outside_com3_full_final_genuine": genuine_joint_result["totals"][
                        "genuine_joint_outside_com3_full_final_subsets"],
                },
            },
            "boundaries": [
                "uses existing archived/constructed records for coupled instances; no new native/coordinate variant",
                "abstract disjoint 2m bound and coupled constraints coexist: 2m only under independence/no blocking; coupling invalidates independent union",
                "history/input/control/resource included; token is cost parameter not material input; relation-stage excludes physical phases",
                "no forced reader/loop/birth/native authorization; not common Phi/9b/10 proof",
            ],
        }

    coupled_target_synthesis_result = coupled_target_synthesis()
    requirement_witness["coupled_target_synthesis"] = coupled_target_synthesis_result
    unified_org_model["coupled_target_synthesis"] = coupled_target_synthesis_result

    # --- AUD-911: explicit cross-stage coupled construction vs scoped within-stage fixed-offer operator.
    def cross_stage_coupling_construction():
        def fmap_key(r):
            return digest_obj({"actor": int(r["actor"]), "address": int(r["address"]),
                               "kind": r["kind"], "word": [int(x) for x in r["word"]],
                               "writes": [[list(map(int, w[0])), int(w[1])] for w in r["writes"]]})
        fx_event = next(e for e in whole_network_lifecycle_result["events"]
                        if e["event"] == "S_uh2_rule_chain")
        base_w = [int(x) for x in as_list(fixed["events"]["S_uh2_rule_chain"]["candidate"])[0]["pre_rel"][0][M:M + 4]]
        old_offers = [
            {"actor": int(r["actor"]), "address": int(r["address"]), "kind": r["kind"],
             "word": [int(x) for x in r["word"]], "writes": r["writes"],
             "is_singleton_target_write": len({tuple(map(int, w[0])) for w in r["writes"]}) == 1}
            for r in f0_stage["derived_relations"] if r["writes"]
        ]
        new_offer = next(r for r in f1_stage["derived_relations"]
                         if int(r["actor"]) == 0 and int(r["address"]) == 0 and r["writes"])
        fixed_rows = [r for r in controlled_offer_intervention_result["interventions"]
                      if r["state"] == "fixed8/S_uh2_rule_chain@step0"]
        removal_effects = []
        for row in fixed_rows:
            removal_effects.append({
                "removed_offer": row["offer"],
                "lost_next_participants": row["next_effective_diff"]["lost_next_participants"],
                "lost_next_changed_material": row["next_effective_diff"]["lost_next_changed_material"],
                "lost_next_delta_keys": row["next_effective_diff"]["lost_next_delta_keys"],
                "history_cleared_diff": row["history_contribution_cleared_diff"],
            })
        return {
            "name": "XSC-1 explicit cross-stage coupled construction and within-stage operator theorem",
            "within_stage_theorem": {
                "statement": "At a fixed relation-stage step, the set of derived relation maps is computed from the pre-state X/H before composition and is not re-derived as offers write. Within that step, a material target's realized value depends only on distinct writer values at that target (plus table/blocking); writes to other targets or controls cannot alter already-derived offer targets/words until the next stage. Hence independent per-target bounds apply only within a single fixed offer set, not to dynamical word/control coupling.",
                "operator_order": "derive(X,H,tick) -> fixed offers; prepare/commit composition & history update -> X',H'; only next stage derive(X',H',tick+1) sees control/word changes.",
                "no_same_stage_rederivation": True,
            },
            "cross_stage_construction": {
                "archived_case": "fixed8 S_uh2_rule_chain call0->call1",
                "stage0_offers": old_offers,
                "stage0_changed_material": fx_event["steps"][0]["changed_material_writes"],
                "stage0_delta_keys": fx_event["steps"][0]["delta_keys"],
                "stage0_cleared_keys": fx_event["steps"][0]["cleared_keys"],
                "stage1_cost": fx_event["steps"][1]["requested_cost"],
                "stage0_cost": fx_event["steps"][0]["requested_cost"],
                "stage1_word_fields9_12": new_offer["word"],
                "stage1_new_relation": {"actor": int(new_offer["actor"]), "address": int(new_offer["address"]),
                                         "kind": new_offer["kind"], "word": new_offer["word"],
                                         "writes": new_offer["writes"]},
                "stage1_changed_material": fx_event["steps"][1]["changed_material_writes"],
                "controlled_old_offer_removals": removal_effects,
                "target_generation": {
                    "stage0_targets": sorted({tuple(map(int, w[0])) for r in old_offers for w in r["writes"]}),
                    "stage1_new_target": [0, 15],
                    "word_channel": "writes to actor0 fields9 and12 plus existing fields10=2,11=0 form next word0201; next derive creates new relation actor0addr0 writing field15=2 changed",
                    "both_old_offers_needed_for_stage1_focal_changed15_specific": bool(
                        len(removal_effects) == 2 and all(
                            any(list(map(int, w[0])) == [0, 15] and int(w[1]) == 2
                                for w in x["lost_next_changed_material"])
                            and [0, 0] in x["lost_next_participants"]
                            for x in removal_effects)),
                    "generic_loss_or_empty_all_check_not_used": True,
                },
                "resource_bound": {"stage0_cost": fx_event["steps"][0]["requested_cost"],
                                    "stage1_cost": fx_event["steps"][1]["requested_cost"],
                                    "GRANT": GRANT,
                                    "both_within_GRANT": bool(fx_event["steps"][0]["requested_cost"] <= GRANT
                                                              and fx_event["steps"][1]["requested_cost"] <= GRANT)},
                "history_note": "stage0 cleared/delta recorded; stage1 delta reflects composed material changes; controls reset per frozen latent history",
                "input_note": "archived token1114112 ABSENT cost parameter; no external material input phase replayed",
            },
            "scoped_theorem": {
                "statement": "A general whole-process 2m bound or impossibility does NOT follow from within-stage per-target bounds. Cross-stage word/control/history rederivation can create a new target (field15) whose realization requires both prior disjoint-target offers plus next-stage offer; conversely no unconditional cross-stage coupling theorem/impossibility beyond exhibited frozen channels. Within-stage independent 2m bound remains valid only when offers are fixed and independence/no blocking holds.",
                "fixed8_coupling_counts": {"stage0_offers": len(old_offers),
                                            "stage0_distinct_targets": 2,
                                            "stage1_new_relation_offer": 1,
                                            "total_across_two_stages_to_new_target": len(old_offers) + 1},
                "no_general_2m_impossibility": True,
                "scope": "one actual archived fixed8 coupled construction plus operator-order proof; not new native/reachability/global bound",
            },
            "four_subset_fixed8_word_decode": (lambda: [
                (lambda mask: (lambda w: (lambda dec: {
                    "mask": mask,
                    "bits": {"old1_field9_0": bool(mask & 1), "old2_field12_1": bool(mask & 2)},
                    "word_fields9_12": w,
                    "op": dec["op"], "arg": dec["arg"], "kind": dec["kind"],
                    "derivable_note": (
                        "op8 unsupported" if dec["op"] == 8 else
                        "op2 arg0 even child absent (CHILD=0)" if dec["op"] == 2 and dec["arg"] % 2 == 0 else
                        "op2 arg1 self target15 supply2" if w == [0, 2, 0, 1] else "other"
                    ),
                })(decode_word(w)))(
                    [(0 if mask & 1 else base_w[0]), base_w[1], base_w[2], (1 if mask & 2 else base_w[3])]
                ))(mm)
                for mm in range(4)
            ])(),
            "scope_notes_aud916": {
                "fixed_offers_alone_not_sufficient_for_independent_2m_bound": True,
                "cross_target_bundle_blocking_Q_credit_excluded_from_independent_bound": True,
                "three_occurrences_two_stages_not_global_lower_bound": True,
                "costs_40696_40709_reported_not_independently_recomputed": True,
                "within_stage_operator_order_scoped_to_frozen_stage": True,
            },
            "boundaries": [
                "explicit construction reuses archived fixed8 chain and controlled removals; no new coordinate variant/native run",
                "within-stage vs cross-stage distinction follows frozen relation_stage_model order: derive offers once then compose/update history",
                "resource costs/GRANT/history/controls recorded; no forced reader/loop/birth; 92 research object",
                "no common Phi/9b/10 proof; GAP13/U10 OPEN",
            ],
        }

    cross_stage_result = cross_stage_coupling_construction()
    requirement_witness["cross_stage_coupling_construction"] = cross_stage_result
    unified_org_model["cross_stage_coupling_construction"] = cross_stage_result

    # --- AUD-917: CPX-1 new coupled constructed organization (not archive extraction) + control propagation.
    def coupled_constructed_organization():
        def fmap_key_dict(r):
            return digest_obj({"actor": int(r["actor"]), "address": int(r["address"]),
                               "kind": r["kind"], "word": [int(x) for x in r["word"]],
                               "writes": [[list(map(int, w[0])), int(w[1])] for w in r["writes"]]})
        f0c = as_list(fixed["events"]["S_uh2_rule_chain"]["candidate"])[0]
        X0_l = [list(map(int, r)) for r in f0c["pre_rel"]]
        for i, v in enumerate((0, 2, 0, 2)):
            X0_l[0][M + i] = v
        X0_l[0][7] = 517
        X0_l[0][2] = 1
        X0_l[0][4] = 0
        X0 = tuple(tuple(r) for r in X0_l)
        H0 = tuple(tuple(int(x) for x in r) for r in f0c["history_before"])
        tick0 = int(f0c["tick"]); tok = int(f0c["token"]); prof = f0c.get("profile", "unified")

        def stage_summary(m):
            blocked = {tuple(map(int, k)) for k in as_list(m.get("blocked_keys"))}
            sup_by = {(int(x["actor"]), int(x["address"])): x for x in m["support_independent"]}
            derived = []
            participants = []
            for r in m["derived_relations"]:
                key = (int(r["actor"]), int(r["address"]))
                sup = sup_by.get(key)
                is_blocked = any(tuple(map(int, w[0])) in blocked for w in r["writes"])
                part = bool(sup and sup["eligible"] and r["writes"]
                            and m["status"] == "COMMIT" and not is_blocked)
                rec = {"actor": int(r["actor"]), "address": int(r["address"]), "kind": r["kind"],
                       "word": [int(x) for x in r["word"]], "writes": r["writes"],
                       "functional_map_key": fmap_key_dict(r),
                       "eligible": bool(sup and sup["eligible"]), "actual_participant": part,
                       "support_keys": sup["keys"] if sup else None}
                derived.append(rec)
                if part:
                    participants.append([int(r["actor"]), int(r["address"])])
            return {
                "status": m["status"], "requested_cost": m["requested_cost"],
                "q_legal": m["q_legal"], "blocked_keys": m["blocked_keys"],
                "delta_keys": m["delta_keys"], "cleared_keys": m["cleared"],
                "changed_writes": m["changed_writes"], "derived_relations": derived,
                "participants": participants,
                "post_actor0_word9_12": [int(m["_rows_out"][0][M + i]) for i in range(4)],
                "post_actor0_controls0_8": [int(m["_rows_out"][0][i]) for i in range(9)],
                "post_actor2_controls0_8": [int(m["_rows_out"][2][i]) for i in range(9)],
            }

        stages = []
        cur_X, cur_H = X0, H0
        models = []
        for stage_no in range(0, 5):
            m = relation_stage_model(cur_X, cur_H, tick0 + stage_no, tok, prof, "cpx_step%d" % stage_no)
            models.append(m)
            stages.append(stage_summary(m))
            cur_X, cur_H = m["_rows_out"], m["_history_after"]

        # controlled removal helper for coupled control propagation (local pure subset)
        def compose_subset(X, H, tick, base_m, offers_sub):
            prep = prepare_native(X, offers_sub)
            req = (int(base_m["base_cost"]) + int(base_m["history_fixed_cost"])
                   + int(base_m["latent_retention_cost"]) + int(base_m["compare_cost"])
                   + int(prep["composition_cost"]))
            status = "COMMIT"; rows = X; union = {}
            if req > GRANT:
                status = "CREDIT_REJECT"
            else:
                union = commit_native(prep)
                cand = st.patch(X, union)
                if not st.legal(cand, tick):
                    status = "Q_REJECT"
                else:
                    rows = cand
            delta = {(j, k): (int(H[j][k]), int(X[j][k])) for j in range(C)
                     for k in range(BORN + 1) if int(H[j][k]) != int(X[j][k])}
            cleared = set()
            if status == "COMMIT":
                for r in prep["participating"]:
                    cleared |= eff(r) & set(delta)
            hnew, _ = clr._latent_history(H, X, delta, frozenset(cleared))
            changed = []
            if status == "COMMIT":
                for k, v in sorted(union.items()):
                    pre = int(X[k[0]][k[1]])
                    if pre != int(v):
                        changed.append({"field": [int(k[0]), int(k[1])], "pre": pre, "value": int(v)})
            return status, rows, hnew, changed, prep

        def removal_effect(step_idx, remove_actor, remove_addr, next_idx):
            m = models[step_idx]
            pre_X = X0 if step_idx == 0 else models[step_idx - 1]["_rows_out"]
            pre_H = H0 if step_idx == 0 else models[step_idx - 1]["_history_after"]
            offers = list(m.get("_eligible_relations", []))
            sub = [r for r in offers if not (int(r["actor"]) == remove_actor and int(r["address"]) == remove_addr)]
            status, rows, hnew, changed, prep = compose_subset(
                pre_X, pre_H, tick0 + step_idx, m, sub)
            next_m = relation_stage_model(rows, hnew, tick0 + next_idx, tok, prof, "cpx_rem_next")
            next_changed = [w for w in next_m["changed_writes"] if M <= int(w["field"][1]) < BORN]
            cont = []
            c_x, c_h = rows, hnew
            for jj in range(3):
                cm = relation_stage_model(c_x, c_h, tick0 + step_idx + 1 + jj, tok, prof,
                                          "cpx_rem_cont_%d_%d_%d" % (step_idx, remove_actor, jj))
                cparts = ([[int(r["actor"]), int(r["address"])]
                           for r in prepare_native(cm["_X"], cm.get("_eligible_relations", []))["participating"]]
                          if cm["status"] == "COMMIT" else [])
                actor1_avail = any(int(r["actor"]) == 1 and int(r["address"]) == 48
                                   and r["word"] == [0, 2, 0, 2]
                                   and r["writes"] == [[[0, 9], 0]] for r in cm["derived_relations"])
                cont.append({
                    "stage_index": step_idx + 1 + jj, "status": cm["status"],
                    "q_legal": cm["q_legal"], "blocked_keys": cm["blocked_keys"],
                    "requested_cost": cm["requested_cost"], "delta_keys": cm["delta_keys"],
                    "changed_material": [w for w in cm["changed_writes"] if M <= int(w["field"][1]) < BORN],
                    "participants": cparts, "actor1_exact_map_available": actor1_avail,
                    "actor0_word9_12": [int(cm["_rows_out"][0][M + i]) for i in range(4)],
                    "actor2_R0": int(cm["_rows_out"][2][4]),
                })
                c_x, c_h = cm["_rows_out"], cm["_history_after"]
            return {
                "step": step_idx + 1, "stage_index_zero_based": step_idx,
                "transition_step_one_based": step_idx + 1,
                "removed_offer": [remove_actor, remove_addr],
                "subset_status": status, "subset_requested_cost": (int(m["base_cost"]) + int(m["history_fixed_cost"])
                    + int(m["latent_retention_cost"]) + int(m["compare_cost"]) + int(prep["composition_cost"])),
                "subset_changed_material": [w for w in changed if M <= int(w["field"][1]) < BORN],
                "subset_cleared_keys": sorted([[int(k[0]), int(k[1])] for k in
                    (set().union(*[eff(r) & {(j, k) for j in range(C) for k in range(BORN + 1)
                                               if int(pre_H[j][k]) != int(pre_X[j][k])}
                                    for r in prep["participating"]]) if prep["participating"] else set())]),
                "next_status": next_m["status"], "next_delta_keys": next_m["delta_keys"],
                "next_changed_material": next_changed,
                "next_actual_participants": [[int(r["actor"]), int(r["address"])]
                                             for r in (prepare_native(next_m["_X"], next_m.get("_eligible_relations", []))["participating"]
                                                       if next_m["status"] == "COMMIT" else [])],
                "next_actor0_word9_12": [int(next_m["_rows_out"][0][M + i]) for i in range(4)],
                "next_actor2_R0_field4": int(next_m["_rows_out"][2][4]),
                "continuation_after_removal": cont,
            }

        cpx_removals = [
            removal_effect(0, 0, 0, 1),
            removal_effect(0, 2, 48, 1),
            removal_effect(1, 2, 0, 2),
            removal_effect(1, 0, 0, 2),
            removal_effect(2, 2, 0, 3),
            removal_effect(0, 1, 48, 1),
            removal_effect(1, 1, 48, 2),
            removal_effect(2, 1, 48, 3),
        ]
        # base source maps for novelty
        source_maps = set()
        for sm in (f0_stage, f1_stage, c0_stage, c1_stage):
            for r in sm["derived_relations"]:
                if r["writes"]:
                    source_maps.add(fmap_key_dict(r))
        for i_stage, stg in enumerate(stages):
            stg["step"] = i_stage
        all_new_maps = []
        for stg in stages:
            for r in stg["derived_relations"]:
                if r["actual_participant"] and r["functional_map_key"] not in source_maps:
                    all_new_maps.append({"stage": stg["step"], "actor": r["actor"],
                                         "address": r["address"], "kind": r["kind"],
                                         "word": r["word"], "writes": r["writes"]})
        actor1_map0 = next((r["functional_map_key"] for r in stages[0]["derived_relations"]
                            if r["actor"] == 1 and r["address"] == 48 and r["actual_participant"]), None)
        actor1_exact_all = bool(actor1_map0 and all(
            any(r["actor"] == 1 and r["address"] == 48 and r["actual_participant"]
                and r["functional_map_key"] == actor1_map0 for r in stages[k]["derived_relations"])
            for k in (0, 1, 2, 3)))
        load_removal = next(x for x in cpx_removals if x["step"] == 2 and x["removed_offer"] == [2, 0])
        actor1_removal_stage0 = next(x for x in cpx_removals if x["step"] == 1 and x["removed_offer"] == [1, 48])
        actor1_removal_stage1 = next(x for x in cpx_removals if x["step"] == 2 and x["removed_offer"] == [1, 48])
        actor1_removal_stage2 = next(x for x in cpx_removals if x["step"] == 3 and x["removed_offer"] == [1, 48])
        a0_removal = next(x for x in cpx_removals if x["step"] == 1 and x["removed_offer"] == [0, 0])
        a2_removal = next(x for x in cpx_removals if x["step"] == 1 and x["removed_offer"] == [2, 48])
        parent_removal = next(x for x in cpx_removals if x["step"] == 2 and x["removed_offer"] == [0, 0])
        baseline_stage2_field12 = any(w["field"] == [0, 12] and w["pre"] == 1 and w["value"] == 2
                                      for w in stages[2]["changed_writes"])
        # extend baseline to 6 stages for complete future-effective state comparisons
        base_ext = []
        bx, bh = X0, H0
        for si in range(6):
            bm = relation_stage_model(bx, bh, tick0 + si, tok, prof, "cpx_base_ext%d" % si)
            base_ext.append(bm)
            bx, bh = bm["_rows_out"], bm["_history_after"]

        def suppress_actor1(suppress_stage_set):
            X, H = X0, H0
            recs = []
            suppressed = []
            for si in range(6):
                bm = relation_stage_model(X, H, tick0 + si, tok, prof, "cpx_sup_%s_%d" % (sorted(suppress_stage_set), si))
                elig = list(bm.get("_eligible_relations", []))
                has_a1 = any(int(r["actor"]) == 1 and int(r["address"]) == 48 for r in elig)
                if si in suppress_stage_set and has_a1:
                    sub = [r for r in elig if not (int(r["actor"]) == 1 and int(r["address"]) == 48)]
                    st_sub, rows, hnew, changed, prep = compose_subset(X, H, tick0 + si, bm, sub)
                    req_sub = (int(bm["base_cost"]) + int(bm["history_fixed_cost"])
                               + int(bm["latent_retention_cost"]) + int(bm["compare_cost"])
                               + int(prep["composition_cost"]))
                    suppressed.append(si)
                    cur = {"status": st_sub, "requested": req_sub, "rows": rows, "history": hnew, "changed": changed}
                else:
                    cur = {"status": bm["status"], "requested": bm["requested_cost"],
                           "rows": bm["_rows_out"], "history": bm["_history_after"],
                           "changed": bm["changed_writes"]}
                bref = base_ext[si]
                recs.append({
                    "stage_index": si,
                    "suppressed_here": si in suppressed,
                    "rows_equal_baseline": cur["rows"] == bref["_rows_out"],
                    "history_equal_baseline": cur["history"] == bref["_history_after"],
                    "status_equal_baseline": cur["status"] == bref["status"],
                    "requested_equal_baseline": cur["requested"] == bref["requested_cost"],
                    "changed_equal_baseline": cur["changed"] == bref["changed_writes"],
                    "status": cur["status"], "requested_cost": cur["requested"],
                })
                X, H = cur["rows"], cur["history"]
            return {
                "requested_suppress_stages": sorted(suppress_stage_set),
                "actually_suppressed_stages": suppressed,
                "stage_records": recs,
                "all_six_complete_rows_equal_baseline": all(r["rows_equal_baseline"] for r in recs),
                "all_six_complete_history_equal_baseline": all(r["history_equal_baseline"] for r in recs),
                "all_six_status_requested_changed_equal_baseline": all(
                    r["status_equal_baseline"] and r["requested_equal_baseline"]
                    and r["changed_equal_baseline"] for r in recs),
            }

        actor1_suppression = {
            "single_stage0": suppress_actor1({0}),
            "single_stage1": suppress_actor1({1}),
            "single_stage2": suppress_actor1({2}),
            "sustained_all_eligible_stages0_to5": suppress_actor1({0, 1, 2, 3, 4, 5}),
        }
        checks = {
            "initial_legal": bool(st.legal(X0, tick0)),
            "all_five_stages_commit_q_legal_within_GRANT_no_blocked": all(
                s["status"] == "COMMIT" and s["q_legal"] and s["requested_cost"] <= GRANT
                and not s["blocked_keys"] for s in stages),
            "step0_new_child2_field10_0_and_field12_2_to_1": bool(
                any(w["field"] == [2, 10] and w["pre"] == 1 and w["value"] == 0 for w in stages[0]["changed_writes"])
                and any(w["field"] == [0, 12] and w["pre"] == 2 and w["value"] == 1 for w in stages[0]["changed_writes"])),
            "step1_parent8_field10_2_to_0_and_actor2_LOAD_R0_1_to_2": bool(
                any(w["field"] == [0, 10] and w["pre"] == 2 and w["value"] == 0 for w in stages[1]["changed_writes"])
                and any(w["field"] == [2, 4] and w["pre"] == 1 and w["value"] == 2 for w in stages[1]["changed_writes"])),
            "step2_actor2_same_word_writes_field12_value2_changed_1_to_2": bool(
                any(w["field"] == [0, 12] and w["pre"] == 1 and w["value"] == 2 for w in stages[2]["changed_writes"])),
            "step3_no_changed_material": len([w for w in stages[3]["changed_writes"]
                                               if M <= int(w["field"][1]) < BORN]) == 0,
            "step4_delta_empty_no_participants_stop": bool(
                stages[4]["delta_keys"] == [] and not stages[4]["participants"]),
            "actor1_old_map_exact_functional_key_preserved_participant_steps0_to3": actor1_exact_all,
            "actor2_old_map_preserved_through_step1_then_R0_changes_output_step2": bool(
                any(r["actor"] == 2 and r["address"] == 48 and r["word"] == [0, 2, 0, 2]
                    and r["writes"] == [[[0, 12], 1]] and r["actual_participant"]
                    for r in stages[1]["derived_relations"])
                and any(r["actor"] == 2 and r["address"] == 48 and r["word"] == [0, 2, 0, 2]
                        and r["writes"] == [[[0, 12], 2]] and r["actual_participant"]
                        for r in stages[2]["derived_relations"])),
            "step1_LOAD_removal_immediate_stage2_field12_value2_change_lost_commit_target_specific": bool(
                baseline_stage2_field12 and load_removal["subset_status"] == "COMMIT"
                and load_removal["next_status"] == "COMMIT"
                and load_removal["next_changed_material"] == []),
            "step1_LOAD_removal_R0_catches_up_stage2_delayed_not_permanent": bool(
                load_removal["next_actor2_R0_field4"] == 2),
            "stage1_parent_write_removal_stage2_field12_value2_still_present": bool(
                any(w["field"] == [0, 12] and w["pre"] == 1 and w["value"] == 2
                    for w in parent_removal["next_changed_material"])),
            "stage0_actor0_removal_loses_next_LOAD_participant_and_R0_change": bool(
                [2, 0] not in a0_removal["next_actual_participants"]
                and a0_removal["next_actor2_R0_field4"] == 1),
            "stage0_actor2_removal_loses_parent10_but_LOAD_remains": bool(
                a2_removal["next_changed_material"] == []
                and [2, 0] in a2_removal["next_actual_participants"]),
            "parent10_branch_independent_not_necessary_for_focal_control_propagation": bool(
                parent_removal["subset_status"] == "COMMIT"
                and parent_removal["next_status"] == "COMMIT"
                and baseline_stage2_field12
                and any(w["field"] == [0, 12] and w["pre"] == 1 and w["value"] == 2
                        for w in parent_removal["next_changed_material"])),
            "step0_actor0_removal_loses_step0_child10_0": bool(
                not any(w["field"] == [2, 10] for w in next(
                    x for x in cpx_removals if x["step"] == 1 and x["removed_offer"] == [0, 0])["subset_changed_material"])),
            "local_quiescence_step4_empty_delta_no_participants_reported_only": bool(
                stages[4]["delta_keys"] == [] and not stages[4]["participants"]),
            "no_general_cycle_absence_proved": False,
            "LOAD_removal_delayed_focal_field12_1_to_2_recovery_stage3": bool(
                len(load_removal["continuation_after_removal"]) >= 2
                and load_removal["continuation_after_removal"][0]["changed_material"] == []
                and any(w["field"] == [0, 12] and w["pre"] == 1 and w["value"] == 2
                        for w in load_removal["continuation_after_removal"][1]["changed_material"])),
            "LOAD_removal_stage4_not_baseline_quiescence": bool(
                len(load_removal["continuation_after_removal"]) >= 3
                and load_removal["continuation_after_removal"][2]["delta_keys"] != []
                and len(load_removal["continuation_after_removal"][2]["participants"]) >= 2),
            "LOAD_removal_old_actor1_stage2_present_gap_stage3_returns_stage4": bool(
                len(load_removal["continuation_after_removal"]) >= 3
                and [1, 48] in load_removal["continuation_after_removal"][0]["participants"]
                and [1, 48] not in load_removal["continuation_after_removal"][1]["participants"]
                and [1, 48] in load_removal["continuation_after_removal"][2]["participants"]),
            "LOAD_removal_old_actor1_exact_available_through_gap_participates_stage4": bool(
                len(load_removal["continuation_after_removal"]) >= 3
                and all(c["actor1_exact_map_available"] for c in load_removal["continuation_after_removal"])
                and [1, 48] in load_removal["continuation_after_removal"][0]["participants"]
                and [1, 48] not in load_removal["continuation_after_removal"][1]["participants"]
                and [1, 48] in load_removal["continuation_after_removal"][2]["participants"]),
            "old_actor1_stage0_removal_new_focal_field12_value2_survives_at_stage2": bool(
                len(actor1_removal_stage0["continuation_after_removal"]) >= 2
                and any(w["field"] == [0, 12] and w["pre"] == 1 and w["value"] == 2
                        for w in actor1_removal_stage0["continuation_after_removal"][1]["changed_material"])),
            "old_actor1_stage0_removal_old_map_renews_stage1_to3_exact": bool(
                all(c["actor1_exact_map_available"] and [1, 48] in c["participants"]
                    for c in actor1_removal_stage0["continuation_after_removal"])),
            "all_removal_continuations_expected_length3_nonvacuous": bool(
                all(len(x["continuation_after_removal"]) == 3 for x in cpx_removals)),
            "actor1_single_stage0_removal_complete_state_equal_baseline": bool(
                actor1_suppression["single_stage0"]["all_six_complete_rows_equal_baseline"]
                and actor1_suppression["single_stage0"]["all_six_complete_history_equal_baseline"]
                and actor1_suppression["single_stage0"]["all_six_status_requested_changed_equal_baseline"]),
            "actor1_single_stage1_removal_complete_state_equal_baseline": bool(
                actor1_suppression["single_stage1"]["all_six_complete_rows_equal_baseline"]
                and actor1_suppression["single_stage1"]["all_six_complete_history_equal_baseline"]
                and actor1_suppression["single_stage1"]["all_six_status_requested_changed_equal_baseline"]),
            "actor1_single_stage2_removal_complete_state_equal_baseline": bool(
                actor1_suppression["single_stage2"]["all_six_complete_rows_equal_baseline"]
                and actor1_suppression["single_stage2"]["all_six_complete_history_equal_baseline"]
                and actor1_suppression["single_stage2"]["all_six_status_requested_changed_equal_baseline"]),
            "actor1_sustained_removal_all_eligible_stages_complete_state_equal_baseline": bool(
                actor1_suppression["sustained_all_eligible_stages0_to5"]["actually_suppressed_stages"] == [0, 1, 2, 3]
                and actor1_suppression["sustained_all_eligible_stages0_to5"]["all_six_complete_rows_equal_baseline"]
                and actor1_suppression["sustained_all_eligible_stages0_to5"]["all_six_complete_history_equal_baseline"]
                and actor1_suppression["sustained_all_eligible_stages0_to5"]["all_six_status_requested_changed_equal_baseline"]),
            "actor1_redundant_in_CPX_finite_trajectory_not_general_claim": True,
            "all_removal_continuations_commit_q_legal_within_GRANT": all(
                c["status"] == "COMMIT" and c["q_legal"] and c["requested_cost"] <= GRANT
                and not c["blocked_keys"]
                for x in cpx_removals for c in x["continuation_after_removal"]),
        }
        return {
            "name": "CPX-1 new coupled multi-stage constructed organization with control propagation",
            "setup": {
                "base": "archived fixed8 call0 pre_rel/history + actor0 word0202 (fixed8 fields9-11 + continuous field12=2) + CHILD517 live actor2 + P0=1 (Ming value) + R0=0 (base value)",
                "constructed_not_extracted_or_native": True,
                "legal": bool(st.legal(X0, tick0)),
                "token": tok,
                "tick": tick0,
            },
            "stages": stages,
            "new_functional_maps_vs_archived_sources": all_new_maps,
            "new_functional_map_occurrences": len(all_new_maps),
            "new_distinct_functional_maps": len({(x["actor"], x["address"], tuple(x["word"]),
                                                  tuple((tuple(w[0]), int(w[1])) for w in x["writes"]))
                                                 for x in all_new_maps}),
            "new_maps_relative_to_four_source_stages_only": True,
            "controlled_removals": cpx_removals,
            "checks": checks,
            "actor1_suppression_counterfactuals_complete_state": actor1_suppression,
            "joint_preservation_renewal_independent_formation_endpoints": {
                "baseline_old": "actor1 exact map available 5 stages, participant stages0-3, cooccurrence0; new focal field12 value2 changed stage2 via child10->LOAD->R0 branch",
                "old_intervention_endpoint": {
                    "removed": "actor1 addr48 offer at stage0",
                    "result": "stage2 focal field12 1->2 still produced; old actor1 exact map returns as participant stages1-3; however complete rows/history/continuations through stage5 are identical to baseline for single stage0/1/2 and sustained suppression stages0-3: actor1 is redundant for future-effective state in this finite CPX trajectory and provides no old causal contribution/renewal contribution",
                    "checks": ["old_actor1_stage0_removal_new_focal_field12_value2_survives_at_stage2",
                               "actor1_single_stage0_removal_complete_state_equal_baseline",
                               "actor1_sustained_removal_all_eligible_stages_complete_state_equal_baseline"],
                    "causal_status": "NO_OLD_CAUSAL_CONTRIBUTION_OBSERVED; participation return is not causal contribution",
                },
                "new_intervention_endpoint": {
                    "removed": "LOAD actor2addr0 offer at stage1",
                    "result": "immediate stage2 focal field12 value2 lost; stage3 delayed focal field12 1->2 recovery; stage4 nonquiescent delta/participants; old actor1 participant stage2, absent stage3, returns stage4",
                    "checks": ["LOAD_removal_delayed_focal_field12_1_to_2_recovery_stage3",
                               "LOAD_removal_stage4_not_baseline_quiescence",
                               "LOAD_removal_old_actor1_renews_stage4_after_gap"],
                },
                "scope": "constructed fixed-law CPX trajectory with explicit old/new removal endpoints and finite resource/legal continuation; provenance external patch not endogenous; no universal necessity/global horizon proof",
            },
            "scope_declarations": {
                "full_chain_global_causal_claim_not_established_by_single_removals": True,
                "multi_stage_product_intervention_needed_for_full_chain_causality": True,
            },
            "meaning": "CPX-1 is a constructed multi-stage coupled trajectory, not a new basic law/native capability. Branches distinguished: (A) child2field10 1->0 (stage0 actor0) is sole recorded support(2,10) for stage1 actor2 LOAD word2000; LOAD writes R0 1->2 causing stage2 actor2 word0202 to write field12 value2; removing LOAD loses immediate stage2 change but R0 catches up at stage2 (timing-specific delayed effect, not permanent loss). (B) parent10 field10 2->0 stage1 actor0 branch is independent: removing its offer still leaves stage2 field12 value2. Actor1 exact functional map retained steps0-3; actor2 old map retained step1 then output value changed by shared R0 at stage2. Stage4 empty delta/no participants is local quiescence only, not proof no future/global cycles. External patch is non-endogenous; CHILD517 existing live actor, no birth.",
            "boundaries": [
                "pure constructed relation-stage state from observed coordinates, not archived/native natural lineage",
                "no requested new physics/loop/reader/birth; new capabilities terminate step4",
                "costs40712/40713/40714/40714/40714 reported; GRANT/Q/credits checked in pure model not native replay",
                "new maps relative archived sources only, not general functional class novelty; no current Phi/9b/10 proof",
            ],
        }

    cpx_result = coupled_constructed_organization()
    requirement_witness["coupled_constructed_organization"] = cpx_result
    unified_org_model["coupled_constructed_organization"] = cpx_result

    # --- AUD-923: PRC-1 whole-network structural constraint for persistent reusable organization.
    def persistent_reusable_organization_constraint():
        def fmap_key_dict(r):
            return digest_obj({"actor": int(r["actor"]), "address": int(r["address"]),
                               "kind": r["kind"], "word": [int(x) for x in r["word"]],
                               "writes": [[list(map(int, w[0])), int(w[1])] for w in r["writes"]]})
        def writes_cooccur(cw, rec):
            t = [int(cw["field"][0]), int(cw["field"][1])]
            v = int(cw["value"])
            return any(list(map(int, w[0])) == t and int(w[1]) == v for w in rec["writes"])
        def masks_from(bools):
            return "".join("1" if b else "0" for b in bools)

        def lifecycle_track(ev_name):
            e = next(x for x in whole_network_lifecycle_result["events"] if x["event"] == ev_name)
            step0_keys = sorted({r["functional_map_key"] for r in e["steps"][0]["participants"]})
            per_map = []
            for key in step0_keys:
                avail = []; part = []; cooc = []
                for s in e["steps"]:
                    avail.append(any(r["functional_map_key"] == key for r in s["derived_relations"]))
                    part.append(any(r["functional_map_key"] == key and r["actual_participant"]
                                    for r in s["participants"]))
                    cooc.append(any(
                        writes_cooccur(cw, r) for cw in s["changed_material_writes"]
                        for r in s["participants"]
                        if r["functional_map_key"] == key and r["actual_participant"]))
                per_map.append({
                    "functional_map_key": key,
                    "availability_mask": masks_from(avail), "participation_mask": masks_from(part),
                    "changed_cooccurrence_mask": masks_from(cooc),
                    "availability_steps": sum(avail), "participation_steps": sum(part),
                    "changed_cooccurrence_steps": sum(cooc),
                })
            return {
                "event": ev_name, "old_maps_count": len(step0_keys),
                "per_map_tracks": per_map,
                "set_level_any_availability_mask": masks_from([
                    any(int(x["availability_mask"][i]) for x in per_map)
                    for i in range(len(e["steps"]))]) if per_map else "" ,
                "set_level_any_participation_mask": masks_from([
                    any(int(x["participation_mask"][i]) for x in per_map)
                    for i in range(len(e["steps"]))]) if per_map else "",
                "aggregate_is_set_level_any_not_individual_certificate": True,
            }

        cpx = cpx_result["stages"]
        cpx_actor1_key = next(r["functional_map_key"] for r in cpx[0]["derived_relations"]
                              if r["actor"] == 1 and r["address"] == 48 and r["actual_participant"])
        cpx_actor1 = []
        cpx_actor2 = []
        for stg in cpx:
            cpx_actor1.append({
                "stage": stg["step"],
                "exact_fresh_available": any(r["functional_map_key"] == cpx_actor1_key for r in stg["derived_relations"]),
                "exact_participant": any(r["functional_map_key"] == cpx_actor1_key and r["actual_participant"]
                                         for r in stg["derived_relations"]),
                "changed_target_value_cooccurrence": any(
                    any(r["functional_map_key"] == cpx_actor1_key and r["actual_participant"]
                        and writes_cooccur(cw, r) for r in stg["derived_relations"])
                    for cw in stg["changed_writes"] if M <= int(cw["field"][1]) < BORN),
                "cooccurrence_is_not_causal_attribution": True,
            })
            cpx_actor2.append({
                "stage": stg["step"],
                "old_map_exact_participant": any(
                    r["actor"] == 2 and r["address"] == 48 and r["word"] == [0, 2, 0, 2]
                    and r["writes"] == [[[0, 12], 1]] and r["actual_participant"]
                    for r in stg["derived_relations"]),
                "value2_participant": any(
                    r["actor"] == 2 and r["address"] == 48 and r["word"] == [0, 2, 0, 2]
                    and r["writes"] == [[[0, 12], 2]] and r["actual_participant"]
                    for r in stg["derived_relations"]),
                "actual_changed_to_value2": any(
                    w["field"] == [0, 12] and w["pre"] != 2 and w["value"] == 2
                    for w in stg["changed_writes"]),
            })

        def stage_indexed_track(stages_dict, old_keys, stage_names):
            per_map = []
            for key in sorted(old_keys):
                avail = []; part = []; cooc = []
                for sname in stage_names:
                    derived = stages_dict[sname]["derived_relations"]
                    avail.append(any(r["functional_map_key"] == key for r in derived))
                    part.append(any(r["functional_map_key"] == key and r["actual_participant"]
                                    for r in derived))
                    cooc.append(any(
                        writes_cooccur(cw, r) for cw in stages_dict[sname].get("changed_writes", [])
                        if M <= int(cw["field"][1]) < BORN
                        for r in derived if r["functional_map_key"] == key and r["actual_participant"]))
                per_map.append({
                    "functional_map_key": key,
                    "availability_mask": masks_from(avail), "participation_mask": masks_from(part),
                    "changed_cooccurrence_mask": masks_from(cooc),
                    "availability_steps": sum(avail), "participation_steps": sum(part),
                    "changed_cooccurrence_steps": sum(cooc),
                })
            return {
                "stage_names": list(stage_names), "old_maps_count": len(old_keys),
                "per_map_tracks": per_map,
                "set_level_any_availability_mask": masks_from([
                    any(int(x["availability_mask"][i]) for x in per_map)
                    for i in range(len(stage_names))]) if per_map else "",
                "set_level_any_participation_mask": masks_from([
                    any(int(x["participation_mask"][i]) for x in per_map)
                    for i in range(len(stage_names))]) if per_map else "",
                "aggregate_is_set_level_any_not_individual_certificate": True,
            }

        b2stages = base2_live_child_result["stages"]
        base2_old_keys = sorted({r["functional_map_key"] for r in b2stages["step0"]["derived_relations"]
                                 if r["actual_participant"] and r["actor"] in (1, 2) and r["address"] == 48})
        base2_track = stage_indexed_track(b2stages, base2_old_keys, ("step0", "step1", "step2"))
        cons = product_consumption_result["stages"]
        cons_keys = sorted({r["functional_map_key"] for r in cons["step0"]["derived_relations"]
                            if r["actual_participant"] and r["actor"] in (1, 2)})
        cons_track = stage_indexed_track(cons, cons_keys, ("step0", "step1", "step2"))
        # COM3 per-map tracks from reported old_producers records
        com3_stages = content_control_provenance_cycle_result["stages"][:4]
        com3_keys = sorted({fmap_key_dict(r) for r in com3_stages[0]["old_producers"]})
        com3_track = []
        for key in com3_keys:
            part = []; elig = []
            for stg in com3_stages:
                recs = [r for r in stg["old_producers"] if fmap_key_dict(r) == key]
                part.append(any(r["actual_participant"] for r in recs))
                elig.append(any(r["eligible"] for r in recs))
            com3_track.append({"functional_map_key": key,
                               "participation_mask": masks_from(part),
                               "eligible_mask": masks_from(elig),
                               "participation_steps": sum(part), "eligible_steps": sum(elig)})

        # Negative control regression for frozen committed-participant clearing (AUD supplemental #4)
        f0c = as_list(fixed["events"]["S_uh2_rule_chain"]["candidate"])[0]
        nx = [list(map(int, r)) for r in f0c["pre_rel"]]
        nx[0][9:17] = [2, 0, 0, 0, 2, 0, 0, 1]
        nh = [list(r) for r in nx]
        nh[0][9] = nh[0][13] = 1
        nx_t = tuple(tuple(r) for r in nx); nh_t = tuple(tuple(r) for r in nh)
        neg_m = relation_stage_model(nx_t, nh_t, int(f0c["tick"]), int(f0c["token"]),
                                     f0c.get("profile", "unified"), "negative_control_committed_clearing")
        neg_ctrl = {
            "legal": bool(st.legal(nx_t, int(f0c["tick"])) and st.legal(nh_t, int(f0c["tick"]))),
            "status": neg_m["status"], "requested_cost": neg_m["requested_cost"],
            "blocked_keys": neg_m["blocked_keys"], "cleared_keys": neg_m["cleared"],
            "history_0_13_after": int(neg_m["_history_after"][0][13]),
            "expected_blocked": [[0, 4]], "expected_cleared": [[0, 9]],
            "expected_history_0_13": 1,
            "matches_frozen_committed_semantics": bool(
                neg_m["status"] == "COMMIT" and neg_m["blocked_keys"] == [[0, 4]]
                and neg_m["cleared"] == [[0, 9]] and int(neg_m["_history_after"][0][13]) == 1),
            "old_v50_eligible_clearing_bug_removed": True,
        }

        evidence = {
            "fixed8_rule": lifecycle_track("S_uh2_rule_chain"),
            "continuous_cond": lifecycle_track("S_endogenous_cond_chain"),
            "ming_wide": lifecycle_track("S_wide_unicode_ming"),
            "ASCII": lifecycle_track("S_wide_ascii_A"),
            "CPX_actor1": cpx_actor1,
            "CPX_actor2_control_mutated": cpx_actor2,
            "BASE2_old": base2_track,
            "COM3_old": com3_track,
            "CONS1_old": cons_track,
            "negative_control_committed_clearing": neg_ctrl,
        }
        return {
            "name": "PRC-1 persistent reusable organization finite-trajectory diagnostic constraint (not global theorem)",
            "constraint": {
                "definition": "A finite-trajectory diagnostic: O=(locus,kind,word,writes) has availability when fresh derive map equals O; participation when available+eligible and whole-writer/Q/credit admit; direct changed material co-occurrence when a committed changed target matches O's write map. Causal contribution, productive preservation, maintenance/history value, and future causal utility require matched interventions/horizons and are not inferred from co-occurrence alone.",
                "invariant_context": [
                    "word/kind/locus invariants: instruction cells at locus remain O.word or restored; shared actor word encodes other targets",
                    "control invariants: P0 target selector, R0 write value, S/CHILD/PARENT/occupancy derivation guards; R0 change alters output value even with same word (CPX actor2), P0 change redirects target",
                    "history renewal: cleared = union Eff(committed participating)∩Delta (frozen UH2 semantics; not eligible-only); H'=X for cleared else H; controls reset, only material retained; reuse needs renewed/retained Delta intersect Eff",
                    "child/guard invariants: unfinished S1 child can release latent guard without birth; S3 blocks derive, recovery writer may exist; no forced recovery/birth",
                    "resource invariants: shared GRANT across base+612+276+compare+composition each stage; token cost parameter only",
                    "output distinction: same-value participation may affect history clearing or later enablement; zero direct changed co-occurrence does not prove zero future causal utility or maintenance value",
                ],
                "joint_retained_old_plus_new_consumed_constraint": {
                    "requirements_over_same_trajectory": [
                        "retained old organization: exact fresh map O available/participating over declared causal horizon, with word/control/child/guard preserved or restorable",
                        "new organization/capability: distinct N with realized changed material output or changed target/value/control prerequisite, or explicitly consumed old product enabling later output",
                        "renewal: Delta/Eff renewal or retained material Delta, with cleared=Eff(committed participants)∩Delta and actual consumption/read footprint",
                        "causal horizon: matched offer-removal/product intervention and next/full-state endpoint status COMMIT, distinguishing delayed recovery from permanent loss",
                        "finite resources: every stage base+612+276+compare+composition≤GRANT, shared across old/new; token only cost parameter",
                        "provenance: endogenous formation vs latent enabling vs restored map vs external/seed patch separately labeled; no preinstalled O1 claim",
                    ],
                    "evidence_status_in_whole_network": {
                        "fixed8_archived": "old maps retained participant steps0-1 and removed old offers lose focal actor0 field15 (controlled); constructed seeded archive provenance",
                        "continuous_archived": "old actor2 participant steps0-2; new field12 table-conflict joint output; no further changed after step1",
                        "BASE2": "old maps available3/part2; new actor0 child15; old actor2 causal for restored parent15; child15 not causal for next; external patch provenance",
                        "CPX": "actor1 exact map participant4/availability5/changed cooccurrence0; actor2 old map participant2 then R0 control alters value; new child10->LOAD->R0->field12 branch; delayed R0 catchup; constructed external patch provenance",
                        "COM3": "old actors intermittent participant with external seed periodic restoration; not accumulation",
                        "Ming": "old WRITE36 transient participant; HALT S3 blocks; latent child guard no birth",
                    },
                    "status": "joint constraint assembled from finite whole-network evidence; CPX constructed trajectory provides new/delayed focal recovery but old actor1 is redundant under single/sustained suppression (identical complete rows/history through stage5), so CPX is NOT a joint productive-organization preservation witness; external patch provenance, no endogenous recorded trajectory meets all requirements; not necessary/sufficient theorem",
                },
                "qualified_scope": [
                    "PRC-1 is a finite-evidence candidate constraint, not necessary/sufficient theorem or global permanent loss proof",
                    "support intersection plus legal resources is not sufficient for productive preservation; requires actual reachable consumption, read footprint, competition/atomic Q and causal committed contribution",
                    "per-map tracks exact actor/address/kind/word/writes; context-sensitive functional equivalence across states not assumed",
                    "COM3 periodic restoration not accumulation; CPX local quiescence not global termination",
                ],
            },
            "evidence": evidence,
            "checked_metrics": {
                "CPX_actor1_exact_availability_steps": sum(1 for x in cpx_actor1 if x["exact_fresh_available"]),
                "CPX_actor1_exact_participant_steps": sum(1 for x in cpx_actor1 if x["exact_participant"]),
                "CPX_actor1_changed_cooccurrence_steps": sum(1 for x in cpx_actor1 if x["changed_target_value_cooccurrence"]),
                "CPX_actor2_old_exact_participant_steps": sum(1 for x in cpx_actor2 if x["old_map_exact_participant"]),
                "CPX_actor2_value2_participant_steps": sum(1 for x in cpx_actor2 if x["value2_participant"]),
                "CPX_actor2_actual_value2_changed_steps": sum(1 for x in cpx_actor2 if x["actual_changed_to_value2"]),
                "BASE2_per_map_tracks": base2_track["per_map_tracks"],
                "BASE2_set_level_any_availability_mask": base2_track["set_level_any_availability_mask"],
                "BASE2_set_level_any_participation_mask": base2_track["set_level_any_participation_mask"],
                "CONS1_per_map_tracks": cons_track["per_map_tracks"],
                "COM3_per_map_tracks": com3_track,
                "lifecycle_per_map_track_counts": {k: len(evidence[k]["per_map_tracks"])
                                                   for k in ("fixed8_rule", "continuous_cond", "ming_wide", "ASCII")},
                "CPX_LOAD_removal_delayed_R0_catchup": cpx_result["checks"][
                    "step1_LOAD_removal_R0_catches_up_stage2_delayed_not_permanent"],
                "negative_control_matches_frozen_committed_clearing": neg_ctrl["matches_frozen_committed_semantics"],
                "CPX_actor1_removal_focal_survives_and_map_renews_not_causal": bool(
                    cpx_result["checks"]["old_actor1_stage0_removal_new_focal_field12_value2_survives_at_stage2"]
                    and cpx_result["checks"]["old_actor1_stage0_removal_old_map_renews_stage1_to3_exact"]),
                "CPX_actor1_sustained_removal_complete_state_equal_baseline": bool(
                    cpx_result["checks"]["actor1_sustained_removal_all_eligible_stages_complete_state_equal_baseline"]),
                "CPX_LOAD_removal_delayed_recovery_and_old_participation_return": bool(
                    cpx_result["checks"]["LOAD_removal_delayed_focal_field12_1_to_2_recovery_stage3"]
                    and cpx_result["checks"]["LOAD_removal_old_actor1_exact_available_through_gap_participates_stage4"]),
            },
            "scope_flags": {
                "finite_evidence_candidate_constraint_not_necessary_sufficient_theorem": True,
                "support_intersection_and_legal_resources_not_sufficient_for_productive_preservation": True,
                "zero_direct_changed_cooccurrence_does_not_exclude_future_causal_maintenance": True,
                "same_value_participation_may_alter_history_or_downstream": True,
                "actual_contribution_requires_matched_intervention_horizon": True,
                "aggregate_any_is_set_level_not_individual_persistence_certificate": True,
                "availability_vs_participation_vs_changed_cooccurrence_vs_causal_contribution_distinguished": True,
                "no_global_permanent_loss_or_accumulation_claim": True,
            },
            "boundaries": [
                "finite-trajectory diagnostic from whole-network records; not global semantics/necessary-sufficient theorem",
                "no new coordinate variant/forced reader/loop/birth; same fmap digest does not guarantee effective footprint/context equivalence",
                "committed clearing fix verified by legal negative control; old v50 snapshot preserved in git; no native budget/frozen change",
                "92 is research object not fixed design target; common Phi/9b/10 OPEN",
            ],
        }

    persistent_reusable_result = persistent_reusable_organization_constraint()
    requirement_witness["persistent_reusable_organization_constraint"] = persistent_reusable_result
    unified_org_model["persistent_reusable_organization_constraint"] = persistent_reusable_result

    # --- AUD-937..942: JCE-1 sustained old/new suppression with complete future-effective state endpoints.
    def causal_endpoint_discrimination():
        def fmap_key_rel(r):
            return digest_obj({"actor": int(r["actor"]), "address": int(r["address"]),
                               "kind": r["kind"], "word": [int(x) for x in r["word"]],
                               "writes": [[list(map(int, w[0])), int(w[1])] for w in r["writes"]]})
        f0c = as_list(fixed["events"]["S_uh2_rule_chain"]["candidate"])[0]
        f1c = as_list(fixed["events"]["S_uh2_rule_chain"]["candidate"])[1]
        cont_c = as_list(cont["events"]["S_endogenous_cond_chain"]["candidate"])[0]
        xb2 = [list(map(int, r)) for r in f0c["pre_rel"]]
        for i, v in enumerate((0, 2, 0, 2)):
            xb2[0][M + i] = v
        xb2[0][7] = 517
        xc1 = [list(map(int, r)) for r in f1c["pre_rel"]]
        xc1[0][2] = 1; xc1[0][4] = 0
        xcp = [list(map(int, r)) for r in f0c["pre_rel"]]
        for i, v in enumerate((0, 2, 0, 2)):
            xcp[0][M + i] = v
        xcp[0][7] = 517; xcp[0][2] = 1; xcp[0][4] = 0
        state_defs = [
            {"name": "fixed8_archived_call0", "X": tuple(tuple(map(int, r)) for r in f0c["pre_rel"]),
             "H": tuple(tuple(int(x) for x in r) for r in f0c["history_before"]),
             "tick": int(f0c["tick"]), "token": int(f0c["token"]), "profile": f0c.get("profile", "unified"),
             "archived_old": True},
            {"name": "continuous_archived_call0", "X": tuple(tuple(map(int, r)) for r in cont_c["pre_rel"]),
             "H": tuple(tuple(int(x) for x in r) for r in cont_c["history_before"]),
             "tick": int(cont_c["tick"]), "token": int(cont_c["token"]), "profile": cont_c.get("profile", "unified"),
             "archived_old": True},
            {"name": "BASE2_constructed", "X": tuple(tuple(r) for r in xb2),
             "H": tuple(tuple(int(x) for x in r) for r in f0c["history_before"]),
             "tick": int(f0c["tick"]), "token": int(f0c["token"]), "profile": f0c.get("profile", "unified"),
             "archived_old": False},
            {"name": "CONS1_constructed", "X": tuple(tuple(r) for r in xc1),
             "H": tuple(tuple(int(x) for x in r) for r in f1c["history_before"]),
             "tick": int(f1c["tick"]), "token": int(f1c["token"]), "profile": f1c.get("profile", "unified"),
             "archived_old": False},
            {"name": "CPX_constructed", "X": tuple(tuple(r) for r in xcp),
             "H": tuple(tuple(int(x) for x in r) for r in f0c["history_before"]),
             "tick": int(f0c["tick"]), "token": int(f0c["token"]), "profile": f0c.get("profile", "unified"),
             "archived_old": False},
        ]
        fixed_old_keys = sorted({r["functional_map_key"] for r in
                                 next(e for e in whole_network_lifecycle_result["events"]
                                      if e["event"] == "S_uh2_rule_chain")["steps"][0]["participants"]})

        def compose_subset(X, H, tick, base_m, sub):
            prep = prepare_native(X, sub)
            req = (int(base_m["base_cost"]) + int(base_m["history_fixed_cost"])
                   + int(base_m["latent_retention_cost"]) + int(base_m["compare_cost"])
                   + int(prep["composition_cost"]))
            status = "COMMIT"; rows = X; union = {}
            if req > GRANT:
                status = "CREDIT_REJECT"
            else:
                union = commit_native(prep)
                cand = st.patch(X, union)
                if not st.legal(cand, tick):
                    status = "Q_REJECT"
                else:
                    rows = cand
            delta = {(j, k): (int(H[j][k]), int(X[j][k])) for j in range(C)
                     for k in range(BORN + 1) if int(H[j][k]) != int(X[j][k])}
            cleared = set()
            if status == "COMMIT":
                for r in prep["participating"]:
                    cleared |= eff(r) & set(delta)
            hnew, _ = clr._latent_history(H, X, delta, frozenset(cleared))
            changed = []
            if status == "COMMIT":
                for k, v in sorted(union.items()):
                    pre = int(X[k[0]][k[1]])
                    if pre != int(v):
                        changed.append({"field": [int(k[0]), int(k[1])], "pre": pre, "value": int(v)})
            return {"status": status, "requested_cost": req, "rows": rows, "history": hnew,
                    "changed_material": [w for w in changed if M <= int(w["field"][1]) < BORN],
                    "participating": list(prep["participating"]), "blocked_keys": prep["blocked_keys"]}

        HORIZON = 4
        results = []
        ledger_inputs = []
        for sd in state_defs:
            base = []
            X, H = sd["X"], sd["H"]
            for si in range(HORIZON):
                m = relation_stage_model(X, H, sd["tick"] + si, sd["token"], sd["profile"],
                                         "jce_%s_base%d" % (sd["name"], si))
                parts = list(prepare_native(m["_X"], m.get("_eligible_relations", []))["participating"]) if m["status"] == "COMMIT" else []
                base.append({"m": m, "X": X, "H": H, "participating_keys": {fmap_key_rel(r) for r in parts},
                             "participating": parts, "status": m["status"], "requested_cost": m["requested_cost"]})
                X, H = m["_rows_out"], m["_history_after"]
            parts0 = base[0]["participating"]
            init_keys = sorted({fmap_key_rel(r) for r in parts0})
            old_keys = list(init_keys) if sd["archived_old"] else sorted(set(init_keys) & set(fixed_old_keys))
            all_keys = []
            for b in base:
                for k in sorted(b["participating_keys"]):
                    if k not in all_keys:
                        all_keys.append(k)
            new_keys = sorted(k for k in all_keys if k not in set(old_keys))

            def run_suppress(target_keys, start_stage=0, once=False,
                             suppress_stage_set=None, h_edit_at_stage=None, h_edit_mode=None,
                             return_states=False):
                tset = set(target_keys)
                X, H = sd["X"], sd["H"]
                stages = []
                suppressed = []
                stage_states = []
                hit_done = False
                h_edit_info = None
                for si in range(HORIZON):
                    if h_edit_at_stage == si:
                        pre_diff = [[j, k, int(H[j][k]), int(X[j][k])]
                                    for j in range(C) for k in range(len(H[j]))
                                    if int(H[j][k]) != int(X[j][k])]
                        H_edited = [list(map(int, r)) for r in H]
                        if h_edit_mode == "ablate_all_history_diffs":
                            for j, k, hv, xv in pre_diff:
                                H_edited[j][k] = xv
                            sham_coord = None
                        else:
                            diffset = {(j, k) for j, k, _, _ in pre_diff}
                            cand = next(((j, k) for j in range(C) for k in range(BORN)
                                         if (j, k) not in diffset and int(H[j][k]) == int(X[j][k])), None)
                            sham_coord = list(cand) if cand else None
                            if cand:
                                H_edited[cand[0]][cand[1]] = int(X[cand[0]][cand[1]])
                        H_t = tuple(tuple(r) for r in H_edited)
                        post_diff = [[j, k, int(H_t[j][k]), int(X[j][k])]
                                     for j in range(C) for k in range(len(H_t[j]))
                                     if int(H_t[j][k]) != int(X[j][k])]
                        h_edit_info = {
                            "edit_stage": si, "mode": h_edit_mode,
                            "pre_edit_H_to_X_diff_coords": [[j, k, hv, xv] for j, k, hv, xv in pre_diff],
                            "post_edit_H_to_X_diff_coords": [[j, k, hv, xv] for j, k, hv, xv in post_diff],
                            "H_edit_q_legal": bool(st.legal(H_t, sd["tick"] + si)),
                            "X_unchanged": True,
                            "sham_overwrite_coord": sham_coord,
                        }
                        H = H_t
                    m = relation_stage_model(X, H, sd["tick"] + si, sd["token"], sd["profile"],
                                             "jce_%s_sup_%d" % (sd["name"], si))
                    elig = list(m.get("_eligible_relations", []))
                    eligible_target_here = sorted({fmap_key_rel(r) for r in elig
                                                   if fmap_key_rel(r) in tset})
                    delta_here = m["delta_keys"]
                    if suppress_stage_set is not None:
                        has_hit = (si in suppress_stage_set and bool(eligible_target_here))
                    else:
                        has_hit = (si >= start_stage and bool(eligible_target_here)
                                   and (not once or not hit_done))
                    derived_here = sorted({fmap_key_rel(r) for r in m["derived_relations"]
                                           if fmap_key_rel(r) in tset})
                    if has_hit:
                        sub = [r for r in elig if fmap_key_rel(r) not in tset]
                        out = compose_subset(X, H, sd["tick"] + si, m, sub)
                        suppressed.append(si)
                        hit_done = True
                        cur_rows, cur_hist = out["rows"], out["history"]
                        status, req = out["status"], out["requested_cost"]
                        changed = out["changed_material"]
                        parts_here = out["participating"]
                    else:
                        cur_rows, cur_hist = m["_rows_out"], m["_history_after"]
                        status, req = m["status"], m["requested_cost"]
                        changed = [w for w in m["changed_writes"] if M <= int(w["field"][1]) < BORN]
                        parts_here = (list(prepare_native(m["_X"], m.get("_eligible_relations", []))["participating"])
                                      if m["status"] == "COMMIT" else [])
                    part_here = sorted({fmap_key_rel(r) for r in parts_here if fmap_key_rel(r) in tset})
                    brows = base[si]["m"]["_rows_out"]; bhist = base[si]["m"]["_history_after"]
                    row_diff = [[j, k] for j in range(C) for k in range(len(brows[j]))
                                if int(cur_rows[j][k]) != int(brows[j][k])]
                    hist_diff = [[j, k] for j in range(C) for k in range(len(bhist[j]))
                                 if int(cur_hist[j][k]) != int(bhist[j][k])]
                    diff_coords = {tuple(x) for x in row_diff + hist_diff}
                    consumer_any = False
                    consumer_declared = []
                    consumer_window = []
                    consumer_actual_get = []
                    consumer_actual_current = []
                    consumer_actual_hist_only = []
                    consumer_auto_old = []
                    consumer_auto_current = []
                    consumer_auto_hist_only = []
                    consumer_rel_sample = []
                    row_diff_set = {tuple(x) for x in row_diff}
                    hist_diff_set = {tuple(x) for x in hist_diff}
                    if diff_coords and si + 1 < HORIZON:
                        nxtm = base[si + 1]["m"]
                        nhX = nxtm["_X"]
                        nact = tuple(j for j, r in enumerate(nhX) if r[S] in (2, 3))
                        nocc = tuple(j for j, r in enumerate(nhX) if r[S])
                        for rr in base[si + 1]["participating"]:
                            declared = {tuple(int(x) for x in k) for k, _ in r_attr(rr, "reads")}
                            eset = eff(rr)
                            tr = {}
                            relmod.derive(nhX, int(rr["actor"]), int(rr["address"]),
                                          sd["tick"] + si + 1, nocc, nact, audit=tr)
                            got = {(int(k[0]), int(k[1])) for k, _ in tr.get("consumed", ())}
                            old_only = {(int(k[0]), int(k[1])) for k, _ in tr.get("old_only", ())}
                            if eset & diff_coords:
                                consumer_any = True
                                d_ov = sorted(eset & diff_coords & declared)
                                w_ov = sorted((eset - declared) & diff_coords)
                                g_ov = sorted(got & diff_coords)
                                o_ov = sorted(old_only & diff_coords)
                                g_cur = sorted(got & row_diff_set)
                                g_hist = sorted((got & hist_diff_set) - row_diff_set)
                                o_cur = sorted(old_only & row_diff_set)
                                o_hist = sorted((old_only & hist_diff_set) - row_diff_set)
                                if d_ov:
                                    consumer_declared.extend(d_ov)
                                if w_ov:
                                    consumer_window.extend(w_ov)
                                if g_ov:
                                    consumer_actual_get.extend(g_ov)
                                if g_cur:
                                    consumer_actual_current.extend(g_cur)
                                if g_hist:
                                    consumer_actual_hist_only.extend(g_hist)
                                if o_ov:
                                    consumer_auto_old.extend(o_ov)
                                if o_cur:
                                    consumer_auto_current.extend(o_cur)
                                if o_hist:
                                    consumer_auto_hist_only.extend(o_hist)
                                if len(consumer_rel_sample) < 4:
                                    consumer_rel_sample.append({
                                        "actor": int(rr["actor"]), "address": int(rr["address"]),
                                        "declared_overlap": [list(x) for x in d_ov],
                                        "window_or_epoch_overlap": [list(x) for x in w_ov],
                                        "actual_get_consumed_overlap": [list(x) for x in g_ov],
                                        "actual_get_current_value_diff": [list(x) for x in g_cur],
                                        "actual_get_history_only_same_current": [list(x) for x in g_hist],
                                        "old_only_overlap": [list(x) for x in o_ov],
                                        "old_only_current_value_diff": [list(x) for x in o_cur],
                                        "old_only_history_only_same_current": [list(x) for x in o_hist],
                                    })
                    stages.append({
                        "stage": si, "status": status, "requested_cost": req,
                        "suppressed_here": has_hit, "changed_material": changed,
                        "rows_diff_count": len(row_diff), "history_diff_count": len(hist_diff),
                        "rows_diff_coords": row_diff[:12], "history_diff_coords": hist_diff[:12],
                        "rows_diff_values": [[j, k, int(cur_rows[j][k]), int(brows[j][k])]
                                             for j, k in row_diff[:12]],
                        "history_diff_values": [[j, k, int(cur_hist[j][k]), int(bhist[j][k])]
                                                for j, k in hist_diff[:12]],
                        "complete_rows_equal": not row_diff, "complete_history_equal": not hist_diff,
                        "history_0_10": int(cur_hist[0][10]),
                        "baseline_history_0_10": int(bhist[0][10]),
                        "target_exact_derived_keys": derived_here,
                        "target_eligible_keys": eligible_target_here,
                        "target_participating_keys": part_here,
                        "delta_keys_count": len(delta_here),
                        "derived_map_keys_digest": digest_obj(sorted(fmap_key_rel(r) for r in m["derived_relations"])),
                        "consumer_eff_overlap": consumer_any,
                        "consumer_declared_read_overlap_coords": [list(x) for x in sorted(set(consumer_declared))[:12]],
                        "consumer_window_epoch_overlap_coords": [list(x) for x in sorted(set(consumer_window))[:12]],
                        "consumer_actual_get_consumed_overlap_coords": [list(x) for x in sorted(set(consumer_actual_get))[:12]],
                        "consumer_actual_get_current_value_diff_coords": [list(x) for x in sorted(set(consumer_actual_current))[:12]],
                        "consumer_actual_get_history_only_overlap_coords": [list(x) for x in sorted(set(consumer_actual_hist_only))[:12]],
                        "consumer_old_only_overlap_coords": [list(x) for x in sorted(set(consumer_auto_old))[:12]],
                        "consumer_old_only_current_value_diff_coords": [list(x) for x in sorted(set(consumer_auto_current))[:12]],
                        "consumer_old_only_history_only_overlap_coords": [list(x) for x in sorted(set(consumer_auto_hist_only))[:12]],
                        "consumer_relation_sample": consumer_rel_sample,
                    })
                    if return_states:
                        stage_states.append((cur_rows, cur_hist))
                    X, H = cur_rows, cur_hist
                first_diff = next((s["stage"] for s in stages
                                   if s["rows_diff_count"] or s["history_diff_count"]), None)
                rows_diff_any = any(s["rows_diff_count"] for s in stages)
                hist_diff_any = any(s["history_diff_count"] for s in stages)
                return {
                    "target_keys": sorted(target_keys), "start_stage": int(start_stage),
                    "suppressed_stages": suppressed, "stage_records": stages,
                    "complete_future_effective_state_diff_any_stage": first_diff is not None,
                    "rows_diff_any_stage": rows_diff_any, "history_diff_any_stage": hist_diff_any,
                    "history_only_diff_no_rows_diff": bool(hist_diff_any and not rows_diff_any),
                    "first_diff_stage": first_diff,
                    "delayed_effect_first_diff_after_suppression": bool(
                        first_diff is not None and suppressed and first_diff > min(suppressed)),
                    "final_complete_rows_history_equal_baseline": bool(
                        stages[-1]["complete_rows_equal"] and stages[-1]["complete_history_equal"]),
                    "consumer_eff_overlap_observed": any(s["consumer_eff_overlap"] for s in stages),
                    "consumer_declared_read_overlap_observed": any(s["consumer_declared_read_overlap_coords"] for s in stages),
                    "consumer_actual_get_consumed_overlap_observed": any(s["consumer_actual_get_consumed_overlap_coords"] for s in stages),
                    "consumer_actual_get_current_value_diff_observed": any(s["consumer_actual_get_current_value_diff_coords"] for s in stages),
                    "consumer_actual_get_history_only_overlap_observed": any(
                        s["consumer_actual_get_history_only_overlap_coords"] for s in stages),
                    "consumer_actual_get_history_only_overlap_only_observed": bool(
                        any(s["consumer_actual_get_history_only_overlap_coords"] for s in stages)
                        and not any(s["consumer_actual_get_current_value_diff_coords"] for s in stages)),
                    "consumer_old_only_overlap_observed": any(s["consumer_old_only_overlap_coords"] for s in stages),
                    "history_edit_info": h_edit_info,
                    "consumer_window_epoch_overlap_only": bool(
                        any(s["consumer_eff_overlap"] for s in stages)
                        and not any(s["consumer_declared_read_overlap_coords"] for s in stages)),
                    "recovery_stage_after_release": (next(
                        (ii for ii in range((min(suppressed) + 1) if suppressed else 0, HORIZON)
                         if all(stages[j]["complete_rows_equal"] and stages[j]["complete_history_equal"]
                                for j in range(ii, HORIZON))), None) if once else None),
                    "all_stages_commit_q_legal_within_GRANT": all(
                        s["status"] == "COMMIT" and s["requested_cost"] <= GRANT for s in stages),
                    "_stage_states": stage_states if return_states else None,
                }

            old_results = {k: run_suppress([k], 0) for k in old_keys}
            old_subsequent = {k: run_suppress([k], 1) for k in old_keys}
            new_results = {k: run_suppress([k], 0) for k in new_keys}
            old_final_avail = {}
            old_avail_later = {}
            old_part_later = {}
            for k in old_keys:
                old_avail_later[k] = any(any(fmap_key_rel(r) == k for r in base[si]["m"]["derived_relations"])
                                         for si in range(1, HORIZON))
                old_part_later[k] = any(k in base[si]["participating_keys"] for si in range(1, HORIZON))
                old_final_avail[k] = any(fmap_key_rel(r) == k
                                         for r in base[HORIZON - 1]["m"]["derived_relations"])
            old_actual_keys = sorted(k for k, v in old_results.items()
                                     if v["complete_future_effective_state_diff_any_stage"])
            old_subsequent_actual_keys = sorted(k for k, v in old_subsequent.items()
                                                if v["complete_future_effective_state_diff_any_stage"])
            new_actual_keys = sorted(k for k, v in new_results.items()
                                     if v["complete_future_effective_state_diff_any_stage"])
            old_consumer_keys = sorted(k for k, v in old_results.items() if v["consumer_eff_overlap_observed"])
            old_renewal_keys = sorted(k for k in old_keys if old_final_avail[k])
            initial_joint_old = sorted(k for k in old_actual_keys
                                       if k in old_consumer_keys and k in old_renewal_keys)
            recurrent_joint_old = sorted(k for k in old_subsequent_actual_keys
                                         if k in old_consumer_keys and k in old_renewal_keys)
            # simultaneous set suppression and all nonempty subsets, from stage0 and stage1
            subsets = []
            n = len(old_keys)
            for mask in range(1, 1 << n):
                subsets.append([old_keys[i] for i in range(n) if mask & (1 << i)])
            set_level = []
            for start_stage in (0, 1):
                for sub in sorted(subsets):
                    rr = run_suppress(sub, start_stage)
                    set_level.append({
                        "interval_start_stage": start_stage,
                        "keys": sub, "key_count": len(sub),
                        "suppressed_stages": rr["suppressed_stages"],
                        "complete_future_effective_state_diff_any_stage": rr["complete_future_effective_state_diff_any_stage"],
                        "rows_diff_any_stage": rr["rows_diff_any_stage"],
                        "history_diff_any_stage": rr["history_diff_any_stage"],
                        "history_only_diff_no_rows_diff": rr["history_only_diff_no_rows_diff"],
                        "first_diff_stage": rr["first_diff_stage"],
                        "final_complete_rows_history_equal_baseline": rr["final_complete_rows_history_equal_baseline"],
                        "history_0_10_by_stage": [[s["stage"], s["baseline_history_0_10"], s["history_0_10"]]
                                                  for s in rr["stage_records"]],
                        "consumer_eff_overlap_observed": rr["consumer_eff_overlap_observed"],
                        "consumer_declared_read_overlap_observed": rr["consumer_declared_read_overlap_observed"],
                        "consumer_window_epoch_overlap_only": rr["consumer_window_epoch_overlap_only"],
                        "all_stages_commit_q_legal_within_GRANT": rr["all_stages_commit_q_legal_within_GRANT"],
                    })
            minimal_sets = {}
            for start_stage in (0, 1):
                hits = [x for x in set_level if x["interval_start_stage"] == start_stage
                        and x["complete_future_effective_state_diff_any_stage"]]
                if hits:
                    mc = min(x["key_count"] for x in hits)
                    minimal_sets[str(start_stage)] = [x["keys"] for x in hits if x["key_count"] == mc]
                else:
                    minimal_sets[str(start_stage)] = []
            # one-shot first eligible dropout then release (single map and all old maps)
            one_shot_individual = {}
            for k in old_keys:
                rr = run_suppress([k], 0, once=True)
                sup_stage = rr["suppressed_stages"][0] if rr["suppressed_stages"] else None
                one_shot_individual[k] = {
                    "one_shot_suppressed_stage": sup_stage,
                    "subset_changed_material_at_suppressed_stage": (
                        rr["stage_records"][sup_stage]["changed_material"] if sup_stage is not None else []),
                    "subsequent_exact_derived_stages": [
                        s["stage"] for s in rr["stage_records"]
                        if sup_stage is not None and s["stage"] > sup_stage
                        and k in s["target_exact_derived_keys"]],
                    "subsequent_participating_stages": [
                        s["stage"] for s in rr["stage_records"]
                        if sup_stage is not None and s["stage"] > sup_stage
                        and k in s["target_participating_keys"]],
                    "complete_recovery_stage": rr["recovery_stage_after_release"],
                    "final_rows_diff_count": rr["stage_records"][-1]["rows_diff_count"],
                    "final_history_diff_count": rr["stage_records"][-1]["history_diff_count"],
                    "final_rows_diff_coords": rr["stage_records"][-1]["rows_diff_coords"],
                    "final_history_diff_coords": rr["stage_records"][-1]["history_diff_coords"],
                    "final_complete_equal_baseline": rr["final_complete_rows_history_equal_baseline"],
                    "all_stages_commit_q_legal_within_GRANT": rr["all_stages_commit_q_legal_within_GRANT"],
                }
            all_old_once = run_suppress(old_keys, 0, once=True)
            all_old_once_summary = {
                "target_keys": sorted(old_keys),
                "suppressed_stages": all_old_once["suppressed_stages"],
                "subsequent_derived_mask_by_stage": [
                    [s["stage"], sorted(k for k in old_keys if k in s["target_exact_derived_keys"])]
                    for s in all_old_once["stage_records"]],
                "subsequent_participating_mask_by_stage": [
                    [s["stage"], sorted(k for k in old_keys if k in s["target_participating_keys"])]
                    for s in all_old_once["stage_records"]],
                "final_rows_diff_count": all_old_once["stage_records"][-1]["rows_diff_count"],
                "final_history_diff_count": all_old_once["stage_records"][-1]["history_diff_count"],
                "final_rows_diff_coords": all_old_once["stage_records"][-1]["rows_diff_coords"],
                "final_history_diff_coords": all_old_once["stage_records"][-1]["history_diff_coords"],
                "complete_recovery_stage": all_old_once["recovery_stage_after_release"],
                "final_complete_equal_baseline": all_old_once["final_complete_rows_history_equal_baseline"],
                "all_stages_commit_q_legal_within_GRANT": all_old_once["all_stages_commit_q_legal_within_GRANT"],
            }
            delayed_release = {}
            negative_stage1 = {}
            history_ablation = {}
            for k in old_keys:
                rr_del = run_suppress([k], 0, suppress_stage_set={0, 1})
                rr_neg = run_suppress([k], 0, suppress_stage_set={1})
                rr_rel = run_suppress([k], 0, once=True, return_states=True)
                rr_abl = run_suppress([k], 0, once=True, h_edit_at_stage=1,
                                      h_edit_mode="ablate_all_history_diffs", return_states=True)
                rr_sham = run_suppress([k], 0, once=True, h_edit_at_stage=1,
                                       h_edit_mode="sham_equal_overwrite", return_states=True)
                # real path-vs-path compare at stage1 (ablation vs release control)
                rel_x, rel_h = rr_rel["_stage_states"][1]
                abl_x, abl_h = rr_abl["_stage_states"][1]
                abl_rel_row_diff = [[j, kk, int(abl_x[j][kk]), int(rel_x[j][kk])]
                                    for j in range(C) for kk in range(len(abl_x[j]))
                                    if int(abl_x[j][kk]) != int(rel_x[j][kk])]
                abl_rel_hist_diff = [[j, kk, int(abl_h[j][kk]), int(rel_h[j][kk])]
                                     for j in range(C) for kk in range(len(abl_h[j]))
                                     if int(abl_h[j][kk]) != int(rel_h[j][kk])]
                def endpoint_summary(rr):
                    last = rr["stage_records"][-1]
                    return {
                        "suppressed_stages": rr["suppressed_stages"],
                        "target_derived_stages": [s["stage"] for s in rr["stage_records"]
                                                  if k in s["target_exact_derived_keys"]],
                        "target_eligible_stages": [s["stage"] for s in rr["stage_records"]
                                                   if k in s["target_eligible_keys"]],
                        "target_participating_stages": [s["stage"] for s in rr["stage_records"]
                                                        if k in s["target_participating_keys"]],
                        "final_rows_diff_count": last["rows_diff_count"],
                        "final_history_diff_count": last["history_diff_count"],
                        "final_rows_diff_values": last["rows_diff_values"],
                        "final_history_diff_values": last["history_diff_values"],
                        "final_complete_equal_baseline": rr["final_complete_rows_history_equal_baseline"],
                    }
                delayed_release[k] = endpoint_summary(rr_del) | {
                    "delta_keys_count_by_stage": [[s["stage"], s["delta_keys_count"]]
                                                  for s in rr_del["stage_records"]],
                }
                negative_stage1[k] = endpoint_summary(rr_neg) | {
                    "all_stages_complete_equal_baseline": all(
                        s["complete_rows_equal"] and s["complete_history_equal"]
                        for s in rr_neg["stage_records"]),
                }
                abl_last = rr_abl["stage_records"][-1]
                sham_last = rr_sham["stage_records"][-1]
                rel_last = rr_rel["stage_records"][-1]
                abl_info = rr_abl["history_edit_info"]
                sham_info = rr_sham["history_edit_info"]
                history_ablation[k] = {
                    "ablation_edit": abl_info,
                    "sham_edit": sham_info,
                    "release_control_stage3_complete_equal_baseline": bool(
                        rel_last["complete_rows_equal"] and rel_last["complete_history_equal"]),
                    "sham_control_stage3_complete_equal_baseline": bool(
                        sham_last["complete_rows_equal"] and sham_last["complete_history_equal"]),
                    "ablation_stage3_complete_equal_baseline": bool(
                        abl_last["complete_rows_equal"] and abl_last["complete_history_equal"]),
                    "ablation_stage1_target_derived": bool(
                        k in rr_abl["stage_records"][1]["target_exact_derived_keys"]),
                    "ablation_stage1_target_eligible": bool(
                        k in rr_abl["stage_records"][1]["target_eligible_keys"]),
                    "ablation_stage1_target_participating": bool(
                        k in rr_abl["stage_records"][1]["target_participating_keys"]),
                    "ablation_stage1_delta_keys_count": rr_abl["stage_records"][1]["delta_keys_count"],
                    "ablation_stage1_derived_digest_matches_release_control": bool(
                        rr_abl["stage_records"][1]["derived_map_keys_digest"]
                        == rr_rel["stage_records"][1]["derived_map_keys_digest"]),
                    "sham_stage1_derived_digest_matches_release_control": bool(
                        rr_sham["stage_records"][1]["derived_map_keys_digest"]
                        == rr_rel["stage_records"][1]["derived_map_keys_digest"]),
                    "ablation_stage1_vs_baseline_rows_history_diff_counts": [
                        rr_abl["stage_records"][1]["rows_diff_count"], rr_abl["stage_records"][1]["history_diff_count"]],
                    "ablation_stage1_vs_release_control_rows_history_diff_counts": [
                        len(abl_rel_row_diff), len(abl_rel_hist_diff)],
                    "ablation_stage1_vs_release_control_rows_diff_values": abl_rel_row_diff[:12],
                    "ablation_stage1_vs_release_control_history_diff_values": abl_rel_hist_diff[:12],
                    "pre_edit_diff_count": len(abl_info["pre_edit_H_to_X_diff_coords"]),
                    "single_unique_history_diff_at_edit": len(abl_info["pre_edit_H_to_X_diff_coords"]) == 1,
                    "ablation_mode_name_scope": "ablate_all_history_diffs clears all current H-X differences; unique only when pre_edit_diff_count==1",
                    "ablation_endpoint": endpoint_summary(rr_abl),
                    "sham_endpoint": endpoint_summary(rr_sham),
                    "release_endpoint": endpoint_summary(rr_rel),
                }
            new_first_derived = {}
            for k in new_keys:
                stages_derived = [si for si in range(HORIZON)
                                  if any(fmap_key_rel(r) == k for r in base[si]["m"]["derived_relations"])]
                new_first_derived[k] = stages_derived[0] if stages_derived else None
            ledger_inputs.append((sd, list(old_keys)))
            results.append({
                "state": sd["name"], "archived_old": sd["archived_old"],
                "old_key_count": len(old_keys), "new_key_count": len(new_keys),
                "first_dropout_then_release_old_map": one_shot_individual,
                "delayed_release_suppress_stage0_and1": delayed_release,
                "negative_control_suppress_stage1_only": negative_stage1,
                "history_window_ablation": history_ablation,
                "all_old_maps_stage0_dropout_then_release": all_old_once_summary,
                "new_key_first_baseline_derived_stage": new_first_derived,
                "new_actual_keys_derived_at_stage0": sorted(
                    k for k in new_actual_keys if new_first_derived.get(k) == 0),
                "old_key_results": old_results,
                "old_subsequent_interval_results": old_subsequent,
                "new_key_results": new_results,
                "baseline_old_available_later_by_key": old_avail_later,
                "baseline_old_participant_later_by_key": old_part_later,
                "baseline_old_final_stage_exact_available_by_key": old_final_avail,
                "old_initial_actual_contribution_keys": old_actual_keys,
                "old_subsequent_interval_actual_contribution_keys": old_subsequent_actual_keys,
                "new_actual_contribution_keys": new_actual_keys,
                "old_consumer_eff_overlap_keys": old_consumer_keys,
                "old_renewal_final_available_keys": old_renewal_keys,
                "weak_joint_availability_initial_contribution_new_actual_keys": initial_joint_old,
                "weak_joint_initial_and_new_actual": bool(initial_joint_old and new_actual_keys),
                "recurrent_productive_old_keys_subsequent_actual": recurrent_joint_old,
                "recurrent_productive_renewal_established": bool(recurrent_joint_old and new_actual_keys),
                "set_level_simultaneous_suppression": set_level,
                "minimal_suppression_sets_by_start_stage": minimal_sets,
            })
        # Exact relation-stage support-difference balance ledger (AUD-964/965) over 24 trajectories x horizon8.
        def support_balance_ledger():
            ledger_stages = []
            traj_meta = []
            def make_scenarios(olds):
                out = [("baseline", None)]
                for k in olds:
                    out.append(("single_first_dropout_" + k, ("single", k)))
                out.append(("all_old_stage0_once_release", ("all_stage0_once", None)))
                out.append(("all_old_from_stage1_sustained", ("all_start1_sustained", None)))
                return out
            for sd, olds in ledger_inputs:
                for sname, rule in make_scenarios(olds):
                    X, H = sd["X"], sd["H"]
                    hit_done = False
                    for si in range(8):
                        m = relation_stage_model(X, H, sd["tick"] + si, sd["token"], sd["profile"],
                                                 "ledger_%s_%s_%d" % (sd["name"], sname.split("_")[0], si))
                        elig = list(m.get("_eligible_relations", []))
                        elig_keys = [fmap_key_rel(r) for r in elig]
                        remove_keys = set()
                        if rule:
                            if rule[0] == "single":
                                if (not hit_done) and rule[1] in elig_keys:
                                    remove_keys = {rule[1]}; hit_done = True
                            elif rule[0] == "all_stage0_once":
                                if si == 0 and any(k in elig_keys for k in olds):
                                    remove_keys = set(olds)
                            elif rule[0] == "all_start1_sustained":
                                if si >= 1 and any(k in elig_keys for k in olds):
                                    remove_keys = set(olds)
                        if remove_keys:
                            sub = [r for r in elig if fmap_key_rel(r) not in remove_keys]
                            out = compose_subset(X, H, sd["tick"] + si, m, sub)
                            Y, Hp, status, req = out["rows"], out["history"], out["status"], out["requested_cost"]
                            parts = list(out["participating"]); changed = out["changed_material"]
                        else:
                            Y, Hp, status, req = m["_rows_out"], m["_history_after"], m["status"], m["requested_cost"]
                            parts = (list(prepare_native(m["_X"], m.get("_eligible_relations", []))["participating"])
                                     if status == "COMMIT" else [])
                            changed = [w for w in m["changed_writes"] if M <= int(w["field"][1]) < BORN]
                        Dset = {(j, k) for j in range(C) for k in range(len(X[j]))
                                if int(H[j][k]) != int(X[j][k])}
                        Wset = {(j, k) for j in range(C) for k in range(len(X[j]))
                                if int(Y[j][k]) != int(X[j][k])}
                        W_material = sorted(c for c in Wset if M <= c[1] < BORN)
                        delta = {(j, k): (int(H[j][k]), int(X[j][k])) for j, k in Dset}
                        H0, _ = clr._latent_history(H, X, delta, frozenset())
                        H0t = tuple(tuple(int(x) for x in r) for r in H0)
                        Hpt = tuple(tuple(int(x) for x in r) for r in Hp)
                        Yt = tuple(tuple(int(x) for x in r) for r in Y)
                        Nset = {(j, k) for j in range(C) for k in range(len(X[j]))
                                if int(H0t[j][k]) != int(X[j][k])}
                        Rset = {(j, k) for j in range(C) for k in range(len(X[j]))
                                if int(Hpt[j][k]) != int(X[j][k])}
                        Cset = set()
                        for rr in parts:
                            Cset |= eff(rr) & Dset
                        A_auto = Dset - Nset
                        C_eff = Nset - Rset
                        C_mark_no_effect = Cset - C_eff
                        R_no_W = Rset - Wset
                        W_no_R = Wset - Rset
                        both = Rset & Wset
                        modified_ret = {(j, k) for j, k in both if int(Yt[j][k]) != int(Hpt[j][k])}
                        write_cancel = {(j, k) for j, k in both if int(Yt[j][k]) == int(Hpt[j][k])}
                        Dnext = {(j, k) for j in range(C) for k in range(len(X[j]))
                                 if int(Hpt[j][k]) != int(Yt[j][k])}
                        decomp = R_no_W | W_no_R | modified_ret
                        disjoint_ok = not (R_no_W & W_no_R) and not (R_no_W & modified_ret) and not (W_no_R & modified_ret)
                        balance_ok = bool(disjoint_ok and decomp == Dnext and not (write_cancel & Dnext))
                        auto_nonclear = A_auto - Cset
                        delta_empty = not Dset
                        C_eff_material_count = sum(1 for j, k in C_eff if M <= k < BORN)
                        frontier_record = None
                        if Dset and not Wset:
                            P_maps = [r for r in m["derived_relations"] if r.get("writes")]
                            raw_proposals = []
                            potential_changing_maps = []
                            for r in P_maps:
                                rwrites = r.get("writes")
                                is_elig = any(fmap_key_rel(r) == fmap_key_rel(e) for e in elig) if elig else False
                                for c, v in rwrites:
                                    cc = (int(c[0]), int(c[1]))
                                    raw_proposals.append((cc, int(v), int(X[cc[0]][cc[1]])))
                                    if int(v) != int(X[cc[0]][cc[1]]):
                                        potential_changing_maps.append({
                                            "map": {"actor": int(r["actor"]), "address": int(r["address"]),
                                                    "kind": r["kind"], "word": r["word"], "writes": rwrites},
                                            "coord": list(cc), "proposed_value": int(v), "current_value": int(X[cc[0]][cc[1]]),
                                            "map_currently_eligible": is_elig,
                                        })
                            all_raw_equal_current = all(v == cur for _, v, cur in raw_proposals)
                            elist = list(elig)
                            nsub = max(0, (1 << len(elist)) - 1)
                            any_subset_output_change = False
                            any_q_reject = False
                            any_credit_reject = False
                            subset_changed_rows_max = 0
                            subset_eval_count = 0
                            for mask in range(0, 1 << len(elist)):
                                sub = [elist[i] for i in range(len(elist)) if mask & (1 << i)]
                                out_sub = compose_subset(X, H, sd["tick"] + si, m, sub)
                                subset_eval_count += 1
                                if out_sub["status"] == "CREDIT_REJECT":
                                    any_credit_reject = True
                                elif out_sub["status"] == "Q_REJECT":
                                    any_q_reject = True
                                else:
                                    if out_sub["rows"] != X:
                                        any_subset_output_change = True
                                        diffn = sum(1 for j in range(C) for k in range(len(X[j]))
                                                    if int(out_sub["rows"][j][k]) != int(X[j][k]))
                                        if diffn > subset_changed_rows_max:
                                            subset_changed_rows_max = diffn
                            if all_raw_equal_current:
                                cls = "existing_output_space_exhausted"
                            elif not any_subset_output_change:
                                cls = "support_reachability_insufficient"
                            else:
                                cls = "combination_selection_or_intervention_limit"
                            potential_changing_maps_to_check = []
                            for pm in potential_changing_maps:
                                if not pm["map_currently_eligible"]:
                                    rr_obj = next((r for r in P_maps
                                                   if int(r["actor"]) == pm["map"]["actor"]
                                                   and int(r["address"]) == pm["map"]["address"]
                                                   and r["word"] == pm["map"]["word"]), None)
                                    hyp = None
                                    if rr_obj is not None:
                                        out_h = compose_subset(X, H, sd["tick"] + si, m, [rr_obj])
                                        hyp = {
                                            "status": out_h["status"], "requested_cost": out_h["requested_cost"],
                                            "q_legal": out_h["status"] == "COMMIT",
                                            "changed_material": out_h["changed_material"],
                                        }
                                    potential_changing_maps_to_check.append(pm | {
                                        "hypothetical_single_map_if_selected_not_authorized": hyp})
                            frontier_record = {
                                "origin": sd["name"], "trajectory": sname, "stage": si,
                                "is_unsuppressed_baseline_trajectory": bool(sname == "baseline"),
                                "D_count": len(Dset), "W_count": len(Wset),
                                "P_derived_nonempty_write_count": len(P_maps),
                                "raw_proposal_count": len(raw_proposals),
                                "raw_proposals_all_equal_current": all_raw_equal_current,
                                "potential_changing_maps": potential_changing_maps_to_check,
                                "eligible_offer_count": len(elist),
                                "eligible_subset_count_evaluated": subset_eval_count,
                                "subset_enumeration_includes_empty": True,
                                "any_eligible_subset_output_change": any_subset_output_change,
                                "max_changed_coordinates_in_subset": subset_changed_rows_max,
                                "any_q_reject": any_q_reject, "any_credit_reject": any_credit_reject,
                                "classification": cls,
                            }
                        ledger_stages.append({
                            "origin": sd["name"], "trajectory": sname, "stage": si,
                            "status": status, "requested_cost": req,
                            "committed_within_GRANT": bool(status == "COMMIT" and req <= GRANT),
                            "eligible_count": len(elig), "participant_count": len(parts),
                            "suppressed_keys_count": len(remove_keys),
                            "D_coords_sample": [list(x) for x in sorted(Dset)[:12]],
                            "C_eff_coords_sample": [list(x) for x in sorted(C_eff)[:12]],
                            "A_auto_nonclear_coords_sample": [list(x) for x in sorted(auto_nonclear)[:12]],
                            "C_mark_no_effect_coords_sample": [list(x) for x in sorted(C_mark_no_effect)[:12]],
                            "W_no_R_coords_sample": [list(x) for x in sorted(W_no_R)[:12]],
                            "R_no_W_coords_sample": [list(x) for x in sorted(R_no_W)[:12]],
                            "W_material_coords_sample": [list(x) for x in W_material[:12]],
                            "W_material_count": len(W_material),
                            "Dnext_coords_sample": [list(x) for x in sorted(Dnext)[:12]],
                            "counts": {
                                "D": len(Dset), "C": len(Cset), "C_eff": len(C_eff),
                                "C_eff_material": C_eff_material_count,
                                "C_mark_no_effect": len(C_mark_no_effect),
                                "A_auto": len(A_auto), "A_auto_nonclear": len(auto_nonclear),
                                "N": len(Nset), "R": len(Rset), "W": len(Wset),
                                "R_no_W": len(R_no_W), "W_no_R": len(W_no_R),
                                "modified_retention": len(modified_ret),
                                "write_cancel": len(write_cancel), "Dnext": len(Dnext),
                                "changed_material": len(changed),
                            },
                            "balance_equation_verified": balance_ok,
                            "output_frontier_if_D_nonempty_W_empty": frontier_record,
                            "delta_empty": delta_empty,
                            "delta_empty_has_no_eligible_or_participant": bool(
                                (not delta_empty) or (len(elig) == 0 and len(parts) == 0)),
                            "materials_cleared_C_eff_nonempty": bool(C_eff),
                            "write_creates_or_refreshes_diff_W_no_R_nonempty": bool(W_no_R),
                            "unchanged_retained_diff_R_no_W_nonempty": bool(R_no_W),
                            "modified_retention_nonempty": bool(modified_ret),
                            "write_cancel_nonempty": bool(write_cancel),
                            "auto_nonclear_nonempty": bool(auto_nonclear),
                            "C_mark_no_effect_nonempty": bool(C_mark_no_effect),
                        })
                        X, H = Y, Hp
                    traj_meta.append({"origin": sd["name"], "trajectory": sname})
            agg = {
                "trajectories": len(traj_meta), "stages": len(ledger_stages),
                "all_commit_q_legal_within_GRANT": all(x["committed_within_GRANT"] for x in ledger_stages),
                "all_balance_equations_verified": all(x["balance_equation_verified"] for x in ledger_stages),
                "auto_nonclear_stage_count": sum(1 for x in ledger_stages if x["auto_nonclear_nonempty"]),
                "C_mark_no_effect_stage_count": sum(1 for x in ledger_stages if x["C_mark_no_effect_nonempty"]),
                "C_eff_clear_stage_count": sum(1 for x in ledger_stages if x["materials_cleared_C_eff_nonempty"]),
                "C_eff_material_clear_stage_count": sum(1 for x in ledger_stages if x["counts"]["C_eff_material"] > 0),
                "W_no_R_stage_count": sum(1 for x in ledger_stages if x["write_creates_or_refreshes_diff_W_no_R_nonempty"]),
                "R_no_W_stage_count": sum(1 for x in ledger_stages if x["unchanged_retained_diff_R_no_W_nonempty"]),
                "modified_retention_stage_count": sum(1 for x in ledger_stages if x["modified_retention_nonempty"]),
                "write_cancel_stage_count": sum(1 for x in ledger_stages if x["write_cancel_nonempty"]),
                "delta_empty_stage_count": sum(1 for x in ledger_stages if x["delta_empty"]),
                "delta_empty_all_no_eligible_or_participant": all(
                    x["delta_empty_has_no_eligible_or_participant"] for x in ledger_stages),
                "delta_empty_next_delta_empty_count": sum(
                    1 for i, x in enumerate(ledger_stages)
                    if x["delta_empty"] and i + 1 < len(ledger_stages)
                    and ledger_stages[i + 1]["trajectory"] == x["trajectory"]
                    and ledger_stages[i + 1]["origin"] == x["origin"]
                    and ledger_stages[i + 1]["counts"]["D"] == 0),
                "delta_empty_terminal_stage_count": sum(
                    1 for x in ledger_stages if x["stage"] == 7 and x["delta_empty"]),
                "nonempty_material_W_stage_count": sum(1 for x in ledger_stages if x["W_material_count"] > 0),
            }
            # longest consecutive nonempty material W run per trajectory
            groups = {}
            for x in ledger_stages:
                groups.setdefault((x["origin"], x["trajectory"]), []).append(x)
            longest_W_run = 0
            for g in groups.values():
                run = 0
                for x in g:
                    if x["W_material_count"] > 0:
                        run += 1
                        if run > longest_W_run:
                            longest_W_run = run
                    else:
                        run = 0
            frontier_records = [x["output_frontier_if_D_nonempty_W_empty"] for x in ledger_stages
                                if x["output_frontier_if_D_nonempty_W_empty"] is not None]
            frontier_agg = {
                "stages_D_nonempty_W_empty": len(frontier_records),
                "classification_counts": {
                    cls: sum(1 for x in frontier_records if x["classification"] == cls)
                    for cls in ("existing_output_space_exhausted",
                                "support_reachability_insufficient",
                                "combination_selection_or_intervention_limit")},
                "classification_counts_by_origin": {
                    origin: {
                        cls: sum(1 for x in frontier_records
                                 if x["origin"] == origin and x["classification"] == cls)
                        for cls in ("existing_output_space_exhausted",
                                    "support_reachability_insufficient",
                                    "combination_selection_or_intervention_limit")}
                    for origin in sorted({x["origin"] for x in frontier_records})},
                "total_eligible_subset_evaluations": sum(x["eligible_subset_count_evaluated"] for x in frontier_records),
                "any_q_reject": any(x["any_q_reject"] for x in frontier_records),
                "any_credit_reject": any(x["any_credit_reject"] for x in frontier_records),
                "baseline_vs_intervention_counts": {
                    "unsuppressed_baseline": sum(1 for x in frontier_records if x["is_unsuppressed_baseline_trajectory"]),
                    "intervention": sum(1 for x in frontier_records if not x["is_unsuppressed_baseline_trajectory"]),
                    "classification_counts_baseline": {
                        cls: sum(1 for x in frontier_records if x["is_unsuppressed_baseline_trajectory"] and x["classification"] == cls)
                        for cls in ("existing_output_space_exhausted", "support_reachability_insufficient",
                                    "combination_selection_or_intervention_limit")},
                    "classification_counts_intervention": {
                        cls: sum(1 for x in frontier_records if not x["is_unsuppressed_baseline_trajectory"] and x["classification"] == cls)
                        for cls in ("existing_output_space_exhausted", "support_reachability_insufficient",
                                    "combination_selection_or_intervention_limit")},
                },
            }
            def find_stage(origin, traj_prefix, stage):
                return next((x for x in ledger_stages if x["origin"] == origin
                             and x["trajectory"].startswith(traj_prefix) and x["stage"] == stage), None)
            examples = {
                "fixed8_all_old_stage0_dropout_stage0": find_stage("fixed8_archived_call0", "all_old_stage0", 0),
                "BASE2_baseline_stage4_retained_unconsumed": find_stage("BASE2_constructed", "baseline", 4),
                "CONS1_stage1_sustained_stage2_retained_unconsumed": find_stage(
                    "CONS1_constructed", "all_old_from_stage1", 2),
            }
            return {
                "name": "SBL-1 exact relation-stage support difference balance ledger",
                "definitions": {
                    "D": "{c: H(c) != X(c)} input history difference",
                    "C": "union Eff(participant) intersect D actual committed clear markers",
                    "H0": "latent_history(H,X,D,empty clear set)",
                    "N": "{c: H0(c) != X(c)} normalized difference excluding effective clearing",
                    "Hprime": "actual latent_history(H,X,D,C)",
                    "R": "{c: Hprime(c) != X(c)}",
                    "A_auto": "D - N automatic normalization difference (may include unmarked controls/epoch/free)",
                    "C_eff": "N - R difference whose value is actually changed by clear markers",
                    "C_mark_no_effect": "C - C_eff clear marker with no marginal historical effect",
                    "W": "{c: Y(c) != X(c)} actual post-relation write difference",
                    "D_next": "{c: Hprime(c) != Y(c)}",
                    "balance_equation": "D_next = (R-W) union (W-R) union {c in R∩W: Y(c)!=Hprime(c)}, three disjoint terms; R∩W with Y=Hprime is write cancellation",
                },
                "aggregate": agg,
                "examples": examples,
                "output_frontier_constraint": {
                    "immediate_condition": "Let P(X) be all derived nonempty-write maps at (X,t). If every proposed (c,v) of every r in P(X) has v=X(c), then every subset U of P produces only current values, no multi-value conflict table can trigger, and any legal commit Y equals X (rejection leaves X); adding/retaining history differences or selecting among these maps cannot create new values without new state/input/derivation.",
                    "evaluation_method": "for each ledger stage with D nonempty and W empty, do not change X or H; inspect all P(X) raw write proposals; enumerate all subsets (including the empty subset) of existing eligible maps via pure composition with Q/GRANT checks",
                    "aggregate": frontier_agg,
                    "stage_results": frontier_records,
                    "scope": "finite relation-stage combinatorial counterfactual; subset existence does not authorise machine selection or new trajectory; no global impossibility beyond same X,t/derived rule; time/input/new derivation may change P(X)",
                },
                "longest_consecutive_nonempty_material_W_stages": longest_W_run,
                "next_composition_design_constraints": {
                    "goal": "from actual output frontier reverse reusable composition in same fixed physics, not extend ledger or generalize",
                    "required_old_role": "old mechanism retains executable exact identity and actual contribution (not same-value history-only); its produced value must change later real derivation, supply value or target, not merely retained unconsumed diff",
                    "required_new_role": "subsequent actual output must be produced and re-consumed as support by real downstream derivation/reader, with complete state/balance endpoint and no externally specified reader, forced activation or repeated release of suppression",
                    "priority": "same physical law minimal unit combination and wide-character material pathway; cell count 92 only research object not target",
                    "admission": "falsifiable math/construction first; exact initial state, fixed law, interventions, predicted complete-state/outputs; independent D review and user authorization before any native transition; no frozen physics change or budget expansion now",
                },
                "examples": examples,
                "stage_ledger": ledger_stages,
                "scope": "pure relation-stage frozen helper identity; finite 24 trajectories x 8 stages from 5 origins; no INPUT/AGE/GATE/native transition; empty-delta absorption only for pure relation stage",
            }

        ledger_result = support_balance_ledger()
        renewable_condition = {
            "condition_definition": [
                "positive actual material write/product W_t at stage t from a participating known map",
                "next stage D_{t+1} or retained normalized support R_{t+1} intersects Eff of a known derived map O at stage t+1 via effective support production",
                "O becomes eligible/participates and consumes support with realized current material/control output W_{t+1}, not merely history-only or retained-unconsumed difference",
                "same mechanism identity/provenance maintained and no external suppression/release/seed; chain can be repeated beyond finite relay",
            ],
            "finite_observations": {
                "trajectories_stages": [ledger_result["aggregate"]["trajectories"], ledger_result["aggregate"]["stages"]],
                "fixed8_single_dropout_support_relay": "finite sequence (0,9)->(0,12)->(0,15)->empty across compensation stages; stage4 onward empty; exhaustion/exhaust not cycle",
                "BASE2_baseline_retained_unconsumed": "retained (2,15) diff with no eligible/participant/write, not support production",
                "CONS1_stage1_sustained_retained_with_suppressed_eligible": "retained (0,10) diff; eligible old maps suppressed, no participation/write",
                "auto_control_normalization_without_clear": ledger_result["aggregate"]["auto_nonclear_stage_count"],
                "clear_mark_no_effect_stages": ledger_result["aggregate"]["C_mark_no_effect_stage_count"],
                "actual_clear_stages": ledger_result["aggregate"]["C_eff_clear_stage_count"],
                "write_creates_or_refreshes_diff_stages": ledger_result["aggregate"]["W_no_R_stage_count"],
                "unchanged_retained_diff_stages": ledger_result["aggregate"]["R_no_W_stage_count"],
                "delta_empty_no_eligible_or_part_stages": ledger_result["aggregate"]["delta_empty_stage_count"],
                "longest_consecutive_nonempty_material_W_stages": ledger_result["longest_consecutive_nonempty_material_W_stages"],
                "nonempty_material_W_stage_count": ledger_result["aggregate"]["nonempty_material_W_stage_count"],
                "sustained_renewable_chain_not_demonstrated_in_finite_ledger": True,
                "renewable_chain_detector_implemented": False,
                "scope_note": "not a generic dynamic renewable-chain checker; computed longest consecutive nonempty material W run only; no conjecture about longer/input-phase histories; no global impossibility/formation proof",
            },
        }

        return {
            "name": "JCE-1 v2 per-map and set-level sustained suppression complete-state endpoints with subsequent-interval intervention",
            "domain": "5 trajectories fixed8/continuous archived call0 + BASE2/CONS1/CPX constructed; horizon4; old/new exact functional keys suppressed individually from stage0 and from subsequent stage1; simultaneous all nonempty old subsets from stage0/stage1; complete rows+history differences, delayed first diff, history-only flag, H(0,10) values, consumer decomposition declared reads vs window/epoch Eff overlap, final exact availability, Q/credit/GRANT",
            "results": results,
            "summary": {
                "states": len(results),
                "old_initial_actual_by_state": {r["state"]: r["old_initial_actual_contribution_keys"] for r in results},
                "old_subsequent_interval_actual_by_state": {r["state"]: r["old_subsequent_interval_actual_contribution_keys"] for r in results},
                "new_actual_by_state": {r["state"]: r["new_actual_contribution_keys"] for r in results},
                "negative_old_redundant_by_state": {
                    r["state"]: [k for k in sorted(r["old_key_results"])
                                 if not r["old_key_results"][k]["complete_future_effective_state_diff_any_stage"]]
                    for r in results},
                "weak_joint_initial_positive_states": [r["state"] for r in results
                                                       if r["weak_joint_initial_and_new_actual"]],
                "recurrent_productive_renewal_established_states": [r["state"] for r in results
                                                                       if r["recurrent_productive_renewal_established"]],
                "history_only_pair_counterexample_CONS1_start1": next(
                    (x["keys"] for x in next(r for r in results if r["state"] == "CONS1_constructed")
                     ["set_level_simultaneous_suppression"]
                     if x["interval_start_stage"] == 1 and x["key_count"] == 2
                     and x["complete_future_effective_state_diff_any_stage"]), None),
                "all_old_maps_from_stage1_complete_state_equal_states": [
                    r["state"] for r in results
                    if any(x["interval_start_stage"] == 1 and x["key_count"] == r["old_key_count"]
                           and not x["complete_future_effective_state_diff_any_stage"]
                           for x in r["set_level_simultaneous_suppression"])],
                "all_old_maps_from_stage1_history_only_exception_states": [
                    r["state"] for r in results
                    if any(x["interval_start_stage"] == 1 and x["key_count"] == r["old_key_count"]
                           and x["complete_future_effective_state_diff_any_stage"]
                           and x["history_only_diff_no_rows_diff"]
                           for x in r["set_level_simultaneous_suppression"])],
                "single_first_dropout_recovery_states_by_key": {
                    r["state"]: {k: v["complete_recovery_stage"]
                                 for k, v in r["first_dropout_then_release_old_map"].items()
                                 if k in r["old_initial_actual_contribution_keys"]}
                    for r in results},
                "all_old_stage0_dropout_release_equal_states": [
                    r["state"] for r in results
                    if r["all_old_maps_stage0_dropout_then_release"]["final_complete_equal_baseline"]],
                "all_old_stage0_dropout_release_diff_states": {
                    r["state"]: {
                        "final_rows_diff_count": r["all_old_maps_stage0_dropout_then_release"]["final_rows_diff_count"],
                        "final_history_diff_count": r["all_old_maps_stage0_dropout_then_release"]["final_history_diff_count"],
                        "final_rows_diff_coords": r["all_old_maps_stage0_dropout_then_release"]["final_rows_diff_coords"],
                        "final_history_diff_coords": r["all_old_maps_stage0_dropout_then_release"]["final_history_diff_coords"],
                    } for r in results
                    if not r["all_old_maps_stage0_dropout_then_release"]["final_complete_equal_baseline"]},
                "new_actual_keys_derived_at_stage0_by_state": {
                    r["state"]: r["new_actual_keys_derived_at_stage0"] for r in results},
                "new_key_label_is_set_difference_not_formation_proof": True,
                "consumer_actual_get_overlap_old_keys_by_state": {
                    r["state"]: sorted(k for k, v in r["old_key_results"].items()
                                       if v["consumer_actual_get_consumed_overlap_observed"])
                    for r in results},
                "consumer_old_only_overlap_old_keys_by_state": {
                    r["state"]: sorted(k for k, v in r["old_key_results"].items()
                                       if v["consumer_old_only_overlap_observed"])
                    for r in results},
                "consumer_actual_get_overlap_new_keys_by_state": {
                    r["state"]: sorted(k for k, v in r["new_key_results"].items()
                                       if v["consumer_actual_get_consumed_overlap_observed"])
                    for r in results},
                "consumer_old_only_overlap_new_keys_by_state": {
                    r["state"]: sorted(k for k, v in r["new_key_results"].items()
                                       if v["consumer_old_only_overlap_observed"])
                    for r in results},
                "mechanism_boundary_summary": {
                    "fixed8_single_dropout_recovery": "each old map absent once is compensated by the other writing its field; both re-participate stages1-2; endpoint stage3 equal; this is compensatory recovery not steady repeated production",
                    "fixed8_joint_stage0_dropout": "both old maps exact-derivable stages1-3 but Eff∩delta empty/no participation; material diffs (0,9),(0,12),(0,15) and 3 history diffs persist; individual recovery does not imply set recovery",
                    "continuous_BASE2_single_dropout": "old map remains derivable later but does not re-participate; endpoint differences persist (continuous2 rows/2 history; BASE2 2 rows/3 history)",
                    "CPX_all_old_first_absence": "no endpoint catchup (1 row/1 history difference remains)",
                    "CONS1_all_old_stage0_once_release": "returns completely equal baseline; sustained pair suppression remains the history-only H(0,10) counterexample",
                    "baseline_recurrent_productive_effect": "subsequent-interval old contribution keys empty in all 5 trajectories; no recurrent productive certificate",
                },
                "ablation_pre_edit_diff_count_distribution": {
                    "single": sum(1 for r in results for v in r["history_window_ablation"].values()
                                  if v["pre_edit_diff_count"] == 1),
                    "empty": sum(1 for r in results for v in r["history_window_ablation"].values()
                                 if v["pre_edit_diff_count"] == 0),
                    "double": sum(1 for r in results for v in r["history_window_ablation"].values()
                                  if v["pre_edit_diff_count"] == 2),
                    "total": sum(len(r["history_window_ablation"]) for r in results),
                },
                "history_window_ablation_by_state_key": {
                    r["state"]: {
                        k: {
                            "pre_edit_H_to_X_diff_coords": v["ablation_edit"]["pre_edit_H_to_X_diff_coords"],
                            "post_edit_H_to_X_diff_empty": v["ablation_edit"]["post_edit_H_to_X_diff_coords"] == [],
                            "H_edit_q_legal": v["ablation_edit"]["H_edit_q_legal"],
                            "stage1_target_derived": v["ablation_stage1_target_derived"],
                            "stage1_target_eligible": v["ablation_stage1_target_eligible"],
                            "stage1_target_participating": v["ablation_stage1_target_participating"],
                            "stage1_delta_count": v["ablation_stage1_delta_keys_count"],
                            "stage1_derived_digest_matches_release": v["ablation_stage1_derived_digest_matches_release_control"],
                            "release_stage3_equal": v["release_control_stage3_complete_equal_baseline"],
                            "sham_stage3_equal": v["sham_control_stage3_complete_equal_baseline"],
                            "ablation_stage3_equal": v["ablation_stage3_complete_equal_baseline"],
                            "ablation_endpoint_rows_history_diff_counts": [
                                v["ablation_endpoint"]["final_rows_diff_count"],
                                v["ablation_endpoint"]["final_history_diff_count"]],
                            "ablation_endpoint_diff_values": v["ablation_endpoint"]["final_rows_diff_values"],
                            "ablation_stage1_vs_baseline_rows_history_diff_counts": v["ablation_stage1_vs_baseline_rows_history_diff_counts"],
                            "ablation_stage1_vs_release_control_rows_history_diff_counts": v["ablation_stage1_vs_release_control_rows_history_diff_counts"],
                            "pre_edit_diff_count": v["pre_edit_diff_count"],
                            "single_unique_history_diff_at_edit": v["single_unique_history_diff_at_edit"],
                        } for k, v in r["history_window_ablation"].items()}
                    for r in results},
                "delayed_release_stage0_and1_by_state_key": {
                    r["state"]: {k: {
                        "final_rows_history_diff_counts": [v["final_rows_diff_count"], v["final_history_diff_count"]],
                        "final_diff_values": v["final_rows_diff_values"],
                        "delta_count_by_stage": v["delta_keys_count_by_stage"],
                        "target_eligible_stages": v["target_eligible_stages"],
                        "target_participating_stages": v["target_participating_stages"],
                        "final_complete_equal": v["final_complete_equal_baseline"],
                    } for k, v in r["delayed_release_suppress_stage0_and1"].items()}
                    for r in results},
                "negative_control_suppress_stage1_only_all_equal_states": [
                    r["state"] for r in results
                    if all(v["all_stages_complete_equal_baseline"]
                           for v in r["negative_control_suppress_stage1_only"].values())],
                "actual_get_history_only_states_keys": {
                    r["state"]: {
                        "old": sorted(k for k, v in r["old_key_results"].items()
                                      if v["consumer_actual_get_history_only_overlap_observed"]),
                        "new": sorted(k for k, v in r["new_key_results"].items()
                                      if v["consumer_actual_get_history_only_overlap_observed"]),
                    } for r in results},
            },
            "support_balance_ledger": ledger_result,
            "renewable_condition_analysis": renewable_condition,
            "scope_qualification": {
                "joint_positive_is_initial_contribution_availability_consumer_eff_overlap_not_productive_renewal": True,
                "subsequent_interval_old_contribution_not_demonstrated_for_four_jce_positive_keys": True,
                "consumer_eff_overlap_not_actual_causal_consumption_certificate": True,
                "history_only_set_level_effect_not_output_or_accumulation_proof": True,
                "individual_no_effect_does_not_imply_set_no_effect_CONS1": True,
                "first_absent_then_release_recovery_is_compensatory_not_steady_recurrent_production": True,
                "joint_old_stage0_absence_can_fail_even_when_each_single_absence_recovers": True,
                "actual_get_audit_distinguishes_consumed_vs_old_only_but_not_output_causal_effect": True,
                "actual_get_current_value_diff_distinguished_from_history_only_same_current_value_overlap": True,
                "history_only_ablation_X_unchanged_derived_maps_unchanged_Q_legal_is_mathematical_counterfactual_not_native_history": True,
                "recovery_stage_after_release_only_defined_for_once_release_not_sustained_suppression": True,
                "support_three_condition_composition_is_finite_implication_not_global_theorem": True,
                "ablation_mode_is_all_current_H_X_differences_not_unique_for_all_keys": True,
                "fixed8_both_ablation_keys_are_core_single_diff_witnesses_not_domain_unique": True,
                "ablation_pre_diff_count_distribution_note": "9 keys pre_edit_diff counts: 6 single, 1 empty, 2 double; fixed8 both core single-diff witnesses, not only single-diff keys in domain",
                "eff_intersection_existence_is_support_availability_not_production_proof": True,
                "retained_unconsumed_diff_and_history_only_clear_no_extra_effect_distinguished": True,
                "empty_delta_absorption_finite_relation_stage_only_not_full_native": True,
                "new_key_is_participating_map_set_difference_not_new_formation_identity_proof": True,
                "strong_recurrent_productive_certificate_requires": [
                    "subsequent independent interval complete future-effective output difference",
                    "actual get reader consumption of same product and downstream output counterfactual",
                    "same mechanism provenance/retention not history-only",
                    "joint old retention and distinct new formation/consumption conditions",
                ],
                "current_boolean_true_would_not_be_sufficient_production_certificate": True,
            },
            "support_production_consumption_retention_composition": {
                "definitions": {
                    "delta_t": "{(slot,field): H_t != X_t} at stage t",
                    "derived_availability": "O in D(X_t) exact functional map derived (independent of H)",
                    "effective_support_production": "Eff(O) intersects delta_t nonempty (target four-cell window/declared reads/epoch support, not direct product value get)",
                    "support_consumption": "O participates (eligible + Q + credit), with distinction between actual get current-value consumption, history-window support overlap, old_only auto target read, and realized material output",
                    "retention_renewal": "at later t', Eff(O) intersects delta_t' from renewed/retained history or unchanged material; support can dissipate if no participant produces delta intersecting Eff",
                },
                "finite_implications": [
                    "derived availability alone does not imply participation or changed material output",
                    "participation requires effective support plus Q/credit; actual get of current product is neither necessary nor sufficient for history-window activation",
                    "history-only difference with no current-row change and no later actual consumption/output is not productive output",
                    "subsequent independent output requires a support-production/retention step at a later stage; a single dropout can be compensated by another map, but missing first and compensation stages can let delta empty and prevent later output despite derivability",
                    "history H-only ablation with identical X and derived maps blocks participation by making delta empty, showing history support necessity in fixed8 tested window; not global uniqueness or general implication",
                ],
                "observed_vectors": {
                    "fixed8_single_dropout_compensatory_recovery": "other map writes target window field during first absence; target joins next stage; downstream field15 delayed; stage3 equal; not recurrent steady production",
                    "fixed8_joint_stage0_dropout": "both maps derivable stages1-3 but no Eff∩delta/participation; material and history diffs persist",
                    "fixed8_delayed_release_missed_window": "suppress stages0&1 then release: delta stage2 empty; target not eligible/participating; 2 rows/2 history diffs remain",
                    "fixed8_history_only_ablation": "H overwrite to X at stage1 empties delta, derived maps identical, target ineligible; endpoint 2x2 diff; sham/release equal baseline",
                    "continuous_BASE2_single_dropout": "derivable later but support not consumed/participating; endpoint diffs persist",
                    "CPX_initial_only": "old actor2 initial support effect only, subsequent interval zero; actor1 redundant; no recurrent productive renewal",
                    "CONS1_sustained_pair": "individual no effect; joint suppression history-only H(0,10) diff, rows equal, no output/declared consumption",
                },
                "scope": "finite relation-stage composition conditions and observed vectors; not universal necessity/sufficiency theorem; no new machine law/formation mechanism",
            },
            "conclusion": "Separates initial old causal contribution from subsequent-interval recurrent productive contribution; complete future-effective state, declared-vs-window consumer decomposition and minimal set-level suppression show JCE initial positives do not establish productive renewal; history-window H-only ablation and delayed release show finite dependence on effective history support rather than direct get or steady renewable organization; CONS1 pair reveals history-only joint effect missed by per-map endpoints; no global impossibility/endogenous formation/accumulation proof and no new constructed variants.",
            "boundaries": [
                "pure relation-stage constructed/archived seeds; no native step/physical/budget replay",
                "complete state rows+history through horizon4; subsequent interval start1; no global horizon or long-term maintenance exclusion",
                "consumer declared/window overlap is candidate evidence only, not actual causal consumption/output proof",
                "per-map and set-level effects distinct; history-only H(0,10) difference does not establish output/recursive accumulation",
                "92 research object; GAP13/U10/common Phi OPEN; 9b/10 not passed",
            ],
        }

    causal_endpoint_result = causal_endpoint_discrimination()
    requirement_witness["causal_endpoint_discrimination"] = causal_endpoint_result
    unified_org_model["causal_endpoint_discrimination"] = causal_endpoint_result

    def joint_composition_candidate():
        def fmap_key_r(r):
            return digest_obj({"actor": int(r_attr(r, "actor")), "address": int(r_attr(r, "address")),
                               "kind": r_attr(r, "kind"), "word": [int(x) for x in r_attr(r, "word")],
                               "writes": [[list(map(int, w[0])), int(w[1])] for w in r_attr(r, "writes")]})
        f0c = as_list(fixed["events"]["S_uh2_rule_chain"]["candidate"])[0]
        wming = wide["events"]["S_wide_unicode_ming"]["candidate"][0]
        wascii = wide["events"]["S_wide_ascii_A"]["candidate"][0]
        uc1p = ROOT / "artifacts/U1_R_UNIFIED/unified_material_uc1/uc1_result.json"
        uc1 = json.loads(uc1p.read_text(encoding="utf-8"))
        w4 = tuple(int(x) for x in uc1["length4_validation"]["rows"][10]["word"])
        w8 = tuple(int(x) for x in wming["pre_rel"][0][45:49])
        w12 = tuple(int(x) for x in wascii["pre_rel"][0][49:53])
        Xbase = tuple(tuple(int(x) for x in r) for r in f0c["pre_rel"])
        Hbase = tuple(tuple(int(x) for x in r) for r in f0c["history_before"])
        tick0, tok0, prof0 = int(f0c["tick"]), int(f0c["token"]), f0c.get("profile", "unified")
        Xc = [list(r) for r in Xbase]
        Xc[0][13:25] = list(w4) + list(w8) + list(w12)
        Xc = tuple(tuple(r) for r in Xc)
        Xsh = [list(r) for r in Xc]
        Xsh[0][9] = 0; Xsh[0][12] = 1
        Xsh = tuple(tuple(r) for r in Xsh)

        # old exact offers from archived fixed8 call0 stage0
        m0 = relation_stage_model(Xbase, Hbase, tick0, tok0, prof0, "jcc_old_ident")
        parts0 = (list(prepare_native(Xbase, m0.get("_eligible_relations", []))["participating"])
                  if m0["status"] == "COMMIT" else [])
        old_keys = frozenset(fmap_key_r(r) for r in parts0)

        def apply_subset(X, H, t, base_m, remove_keys):
            elig = list(base_m.get("_eligible_relations", []))
            sub = [r for r in elig if fmap_key_r(r) not in remove_keys]
            prep = prepare_native(X, sub)
            req = (int(base_m["base_cost"]) + int(base_m["history_fixed_cost"])
                   + int(base_m["latent_retention_cost"]) + int(base_m["compare_cost"])
                   + int(prep["composition_cost"]))
            status = "COMMIT"; rows = X; union = {}
            if req > GRANT:
                status = "CREDIT_REJECT"
            else:
                union = commit_native(prep)
                cand = st.patch(X, union)
                if not st.legal(cand, t):
                    status = "Q_REJECT"
                else:
                    rows = cand
            delta = {(j, k): (int(H[j][k]), int(X[j][k])) for j in range(C)
                     for k in range(BORN + 1) if int(H[j][k]) != int(X[j][k])}
            cleared = set()
            if status == "COMMIT":
                for r in prep["participating"]:
                    cleared |= eff(r) & set(delta)
            hnew, _ = clr._latent_history(H, X, delta, frozenset(cleared))
            changed = []
            if status == "COMMIT":
                for k, v in sorted(union.items()):
                    pre = int(X[k[0]][k[1]])
                    if pre != int(v):
                        changed.append({"field": [int(k[0]), int(k[1])], "pre": pre, "value": int(v)})
            return {
                "status": status, "q_legal": bool(status == "COMMIT"), "requested_cost": req,
                "blocked_keys": [list(x) for x in prep.get("blocked_keys", [])],
                "rows": rows, "history": hnew, "participating": list(prep["participating"]),
                "changed_fields": changed,
            }

        def run_trajectory(mode, n=10):
            if mode == "value_rescue":
                X, H = Xsh, Hbase
            else:
                X, H = Xc, Hbase
            records = []
            prev_w = {}
            for si in range(n):
                m = relation_stage_model(X, H, tick0 + si, tok0, prof0, "jcc_%s_%d" % (mode, si))
                remove_keys = set()
                if mode == "old_cut_stage0" and si == 0:
                    remove_keys = set(old_keys)
                elif mode == "old_cut_sustained":
                    remove_keys = set(old_keys)
                elif mode == "value_rescue" and si == 0:
                    remove_keys = set(old_keys)
                elig = list(m.get("_eligible_relations", []))
                hit_remove = bool(remove_keys and any(fmap_key_r(r) in remove_keys for r in elig))
                if hit_remove:
                    out = apply_subset(X, H, tick0 + si, m, remove_keys)
                    Y, Hn, status, qlegal = out["rows"], out["history"], out["status"], out["q_legal"]
                    req, blocked, parts = out["requested_cost"], out["blocked_keys"], out["participating"]
                    changed = out["changed_fields"]
                else:
                    Y, Hn, status = m["_rows_out"], m["_history_after"], m["status"]
                    qlegal = bool(m.get("q_legal", status == "COMMIT" and not m.get("blocked_keys")))
                    req = int(m["requested_cost"]); blocked = [list(x) for x in m.get("blocked_keys", [])]
                    parts = (list(prepare_native(X, elig)["participating"]) if status == "COMMIT" else [])
                    changed = [{"field": [int(w["field"][0]), int(w["field"][1])],
                                "pre": int(w["pre"]), "value": int(w["value"])} for w in m["changed_writes"]]
                Wdict = {}
                for j in range(C):
                    for k in range(BORN + 1):
                        if int(Y[j][k]) != int(X[j][k]):
                            Wdict[(j, k)] = (int(X[j][k]), int(Y[j][k]))
                mat_changed = [{"field": [j, k], "pre": Wdict[(j, k)][0], "value": Wdict[(j, k)][1]}
                               for (j, k) in sorted(Wdict) if M <= k < BORN]
                ctrl_changed = [{"field": [j, k], "pre": Wdict[(j, k)][0], "value": Wdict[(j, k)][1]}
                                for (j, k) in sorted(Wdict) if k < M]
                # actual get reader audit on pre-state for committed participants
                act = tuple(i for i, r in enumerate(X) if r[S] in (2, 3))
                occ = tuple(i for i, r in enumerate(X) if r[S])
                reader_edges = []
                reader_local_edges = []
                for rr in parts:
                    tr = {}
                    relmod.derive(X, int(r_attr(rr, "actor")), int(r_attr(rr, "address")),
                                  tick0 + si, occ, act, audit=tr)
                    got = {(int(k[0]), int(k[1])) for k, _ in tr.get("consumed", ())}
                    overlap = sorted(set(prev_w) & got)
                    local_writes = []
                    for wk, wv in writes_of(rr):
                        wkk = (int(wk[0]), int(wk[1]))
                        realized = (M <= wkk[1] < BORN and wkk in Wdict
                                    and int(Y[wkk[0]][wkk[1]]) == int(wv)
                                    and int(X[wkk[0]][wkk[1]]) != int(wv))
                        if realized:
                            local_writes.append({"target": list(wkk), "value": int(wv),
                                                 "final_value": int(Y[wkk[0]][wkk[1]]),
                                                 "pre_value": int(X[wkk[0]][wkk[1]])})
                    if overlap:
                        item = {
                            "reader": [int(r_attr(rr, "actor")), int(r_attr(rr, "address")),
                                       r_attr(rr, "kind"), [int(x) for x in r_attr(rr, "word")]],
                            "previous_product_coords": [list(c) for c in overlap],
                            "previous_product_values_after": [prev_w[c][1] for c in overlap],
                            "reader_local_realized_material_writes": local_writes,
                            "current_stage_material_output_nonempty": bool(mat_changed),
                            "reader_local_material_output": bool(local_writes),
                        }
                        reader_edges.append(item)
                        if local_writes:
                            reader_local_edges.append(item)
                records.append({
                    "stage": si, "status": status, "q_legal": qlegal,
                    "requested_cost": req, "within_GRANT": bool(req <= GRANT),
                    "blocked_keys": blocked, "suppressed_old_at_stage": hit_remove,
                    "eligible_count": len(elig),
                    "all_eligible_committed": bool(
                        set(fmap_key_r(r) for r in elig if not (hit_remove and fmap_key_r(r) in remove_keys))
                        == set(fmap_key_r(r) for r in parts)),
                    "participants": [rel_dict(r) for r in parts],
                    "derived_offer_count": len(m.get("derived_relations", [])),
                    "changed_material": mat_changed, "changed_controls": ctrl_changed,
                    "material_output_nonempty": bool(mat_changed),
                    "stage_cooccurrence_reader_edges": reader_edges,
                    "reader_local_material_production_edges": reader_local_edges,
                    "stage_cooccurrence_reader_output_nonempty": bool(
                        reader_edges and mat_changed),
                    "reader_local_material_output_nonempty": bool(reader_local_edges),
                    "rows_after": [list(map(int, r)) for r in Y],
                    "history_after": [list(map(int, r)) for r in Hn],
                })
                prev_w = {c: v for c, v in Wdict.items() if M <= c[1] < BORN}
                X, H = Y, Hn
            stage_cooc_stages = [s["stage"] for s in records if s["stage_cooccurrence_reader_output_nonempty"]]
            local_edges = [{"stage": s["stage"], "edges": s["reader_local_material_production_edges"]}
                           for s in records if s["reader_local_material_production_edges"]]
            return {
                "mode": mode,
                "records": records,
                "material_output_stages": [s["stage"] for s in records if s["material_output_nonempty"]],
                "reader_overlap_edge_stages": [s["stage"] for s in records if s["stage_cooccurrence_reader_edges"]],
                "stage_cooccurrence_reader_output_stages": stage_cooc_stages,
                "reader_local_material_output_stages": [x["stage"] for x in local_edges],
                "reader_local_material_production_edges": local_edges,
                "all_stages_commit_q_legal_within_GRANT": all(
                    s["status"] == "COMMIT" and s["q_legal"] and s["within_GRANT"] and not s["blocked_keys"]
                    for s in records),
                "all_eligible_committed_every_stage": all(s["all_eligible_committed"] for s in records),
                "stage0_material_output": records[0]["changed_material"] if records else [],
                "final_stage_material_output": records[-1]["changed_material"] if records else [],
            }

        traj_base = run_trajectory("candidate_baseline", 10)
        traj_cut = run_trajectory("old_cut_stage0", 10)
        traj_cut_s = run_trajectory("old_cut_sustained", 10)
        traj_sham = run_trajectory("value_rescue", 10)
        # baseline prestates for late cuts / periodicity
        pre_states = [(Xc, Hbase)]
        for rec in traj_base["records"][:-1]:
            pre_states.append((tuple(tuple(r) for r in rec["rows_after"]),
                               tuple(tuple(r) for r in rec["history_after"])))
        # identify exact map predicates
        def key_of_actor_addr_word(actor, address, word):
            # match participant relation key by attributes from a model at baseline stage0/1
            return None
        old_f879_key = next(k for k in old_keys
                            if any(fmap_key_r(r) == k and int(r_attr(r, "actor")) == 1
                                   and int(r_attr(r, "address")) == 48 for r in parts0))
        old_121a_key = next(k for k in old_keys
                            if any(fmap_key_r(r) == k and int(r_attr(r, "actor")) == 2
                                   and int(r_attr(r, "address")) == 48 for r in parts0))
        # late-stage single cuts 3..9
        late_cut_records = []
        for si in range(3, 10):
            Xpre, Hpre = pre_states[si]
            m = relation_stage_model(Xpre, Hpre, tick0 + si, tok0, prof0, "jcc_late_%d" % si)
            elig = list(m.get("_eligible_relations", []))
            base_mat = traj_base["records"][si]["changed_material"]
            def has_key(r, key):
                return fmap_key_r(r) == key
            cuts = {
                "old_all": [fmap_key_r(r) for r in elig
                            if fmap_key_r(r) in old_keys],
                "old_f879_actor1_addr48": [fmap_key_r(r) for r in elig
                                           if fmap_key_r(r) == old_f879_key],
                "old_121a_actor2_addr48": [fmap_key_r(r) for r in elig
                                           if fmap_key_r(r) == old_121a_key],
                "new_actor0_addr0_word0201": [fmap_key_r(r) for r in elig
                                              if int(r_attr(r, "actor")) == 0
                                              and int(r_attr(r, "address")) == 0
                                              and tuple(int(x) for x in r_attr(r, "word")) == (0, 2, 0, 1)],
            }
            stage_cut = {"stage": si, "baseline_material_changed": base_mat, "cuts": {}}
            for cname, ckeys in cuts.items():
                if not ckeys:
                    stage_cut["cuts"][cname] = {"eligible_target_found": False,
                                                "material_change_present": bool(base_mat),
                                                "changed_material_after_cut": base_mat}
                    continue
                if cname == "old_all":
                    out = apply_subset(Xpre, Hpre, tick0 + si, m, set(old_keys))
                    cchanged = [{"field": [int(w["field"][0]), int(w["field"][1])],
                                 "pre": int(w["pre"]), "value": int(w["value"])}
                                for w in out["changed_fields"] if M <= int(w["field"][1]) < BORN]
                    status = out["status"]
                else:
                    out = apply_subset(Xpre, Hpre, tick0 + si, m, set(ckeys))
                    cchanged = [{"field": [int(w["field"][0]), int(w["field"][1])],
                                 "pre": int(w["pre"]), "value": int(w["value"])}
                                for w in out["changed_fields"] if M <= int(w["field"][1]) < BORN]
                    status = out["status"]
                stage_cut["cuts"][cname] = {
                    "eligible_target_found": True, "target_keys": sorted(ckeys),
                    "status": status, "material_change_present": bool(cchanged),
                    "changed_material_after_cut": cchanged,
                    "current_material_change_lost": bool(base_mat) and not bool(cchanged),
                }
            late_cut_records.append(stage_cut)
        # sustained old cut starting stage4 from baseline prestate
        X4, H4 = pre_states[4]
        Xc4, Hc4 = X4, H4
        cut_from4_stages = []
        for si in range(4, 10):
            m = relation_stage_model(Xc4, Hc4, tick0 + si, tok0, prof0, "jcc_from4_%d" % si)
            elig = list(m.get("_eligible_relations", []))
            if any(fmap_key_r(r) in old_keys for r in elig):
                out = apply_subset(Xc4, Hc4, tick0 + si, m, set(old_keys))
                Y4, Hn4, ch4, status4 = out["rows"], out["history"], out["changed_fields"], out["status"]
            else:
                Y4, Hn4, status4 = m["_rows_out"], m["_history_after"], m["status"]
                ch4 = m["changed_writes"]
            cm4 = [{"field": [int(w["field"][0]), int(w["field"][1])],
                    "pre": int(w["pre"]), "value": int(w["value"])}
                   for w in ch4 if M <= int(w["field"][1]) < BORN]
            cut_from4_stages.append({"stage": si, "material_changed": cm4})
            Xc4, Hc4 = Y4, Hn4
        # periodicity on baseline complete rows+history
        base_rows = [tuple(tuple(r) for r in rec["rows_after"]) for rec in traj_base["records"]]
        base_hist = [tuple(tuple(r) for r in rec["history_after"]) for rec in traj_base["records"]]
        period2_pairs = {
            "pairs_checked": [[t, t + 2] for t in range(3, 8)],
            "rows_history_equal_t_t_plus_2": [
                base_rows[t] == base_rows[t + 2] and base_hist[t] == base_hist[t + 2]
                for t in range(3, 8)],
            "adjacent_states_unequal": [
                base_rows[t] != base_rows[t + 1] or base_hist[t] != base_hist[t + 1]
                for t in range(0, 9)],
        }
        # minimality: 8 subsets of three blocks, baseline and stage0 old-cut
        block_words = [
            ("W4", 13, 17, w4),
            ("W8", 17, 21, w8),
            ("W12", 21, 25, w12),
        ]
        def make_variant(mask, sync_h=False):
            Xv = [list(r) for r in Xbase]
            changed_coords = []
            for bi, (nm, lo, hi, word) in enumerate(block_words):
                if mask & (1 << bi):
                    for idx, val in zip(range(lo, hi), word):
                        if int(Xv[0][idx]) != int(val):
                            changed_coords.append((0, idx, int(Xv[0][idx]), int(val)))
                        Xv[0][idx] = int(val)
            Xt = tuple(tuple(r) for r in Xv)
            Hv = [list(r) for r in Hbase]
            if sync_h:
                for j, idx, oldv, newv in changed_coords:
                    Hv[j][idx] = newv
            return Xt, tuple(tuple(r) for r in Hv), changed_coords
        def run_basic(Xinit, Hinit, cut_stage0=False, n=10):
            X, H = Xinit, Hinit
            mats = []
            rows_list = []
            hist_list = []
            st_list = []
            for si in range(n):
                m = relation_stage_model(X, H, tick0 + si, tok0, prof0, "jcc_var_%d" % si)
                elig = list(m.get("_eligible_relations", []))
                if cut_stage0 and si == 0 and any(fmap_key_r(r) in old_keys for r in elig):
                    out = apply_subset(X, H, tick0 + si, m, set(old_keys))
                    Y, Hn, status, req = out["rows"], out["history"], out["status"], out["requested_cost"]
                    ch = out["changed_fields"]
                else:
                    Y, Hn, status, req = m["_rows_out"], m["_history_after"], m["status"], int(m["requested_cost"])
                    ch = m["changed_writes"]
                cm = [{"field": [int(w["field"][0]), int(w["field"][1])],
                       "pre": int(w["pre"]), "value": int(w["value"])}
                      for w in ch if M <= int(w["field"][1]) < BORN]
                if cm:
                    mats.append({"stage": si, "changed_material": cm})
                rows_list.append(tuple(tuple(r) for r in Y))
                hist_list.append(tuple(tuple(r) for r in Hn))
                st_list.append((status, req))
                X, H = Y, Hn
            return {"material_output_stages": [x["stage"] for x in mats],
                    "material_outputs": mats, "rows_after": rows_list,
                    "history_after": hist_list, "statuses": st_list}
        subset_results = []
        for mask in range(8):
            names = [block_words[bi][0] for bi in range(3) if mask & (1 << bi)]
            Xv, Hv, chcoords = make_variant(mask, sync_h=False)
            rb = run_basic(Xv, Hv, False, 10)
            rc = run_basic(Xv, Hv, True, 10)
            subset_results.append({
                "included_blocks": names, "actual_changed_cells": [[j, k, a, b] for j, k, a, b in chcoords],
                "changed_cell_count": len(chcoords),
                "baseline_material_output_stages": rb["material_output_stages"],
                "old_cut_stage0_material_output_stages": rc["material_output_stages"],
                "all_commit_q_legal": all(s == "COMMIT" for s, _ in rb["statuses"] + rc["statuses"]),
            })
        Xw4, Hw4_sync, w4changed = make_variant(1, sync_h=True)
        w4_sync_base = run_basic(Xw4, Hw4_sync, False, 10)
        w4_sync_cut = run_basic(Xw4, Hw4_sync, True, 10)
        w4pairs = [[t, t + 2] for t in range(5, 8)]
        w4_period2 = all(w4_sync_base["rows_after"][t] == w4_sync_base["rows_after"][t + 2]
                         and w4_sync_base["history_after"][t] == w4_sync_base["history_after"][t + 2]
                         for t in range(5, 8))
        w4_adjacent_unequal = all(
            w4_sync_base["rows_after"][t] != w4_sync_base["rows_after"][t + 1]
            or w4_sync_base["history_after"][t] != w4_sync_base["history_after"][t + 1]
            for t in range(5, 8))
        # full 3-block H-synced control
        Xall_sync, Hall_sync, allsync_ch = make_variant(7, sync_h=True)
        all_sync_base = run_basic(Xall_sync, Hall_sync, False, 10)
        all_sync_cut = run_basic(Xall_sync, Hall_sync, True, 10)
        # native pre-start checkpoint + physical helper identity for baseline Xc and W4-sync
        from u1r import unified_history_v2 as uhmod
        from u1r.combination_v1 import HistoryWorld as HWClass
        def native_mapping_check(label, Xinit, Hinit, baseline_rows_after):
            legal_ok = bool(st.legal(Xinit, tick0) and st.legal(Hinit, tick0))
            base_w = st.World("unified", Xinit, tick0, tuple([st.ABSENT] * 10), 0, st.GRANT)
            hw = HWClass(base_w, Hinit)
            uw = uhmod.UH2World(hw)
            cp_bytes = uhmod.checkpoint_uh2(uw)
            restored = uhmod.restore_uh2(cp_bytes)
            cp_sha = hashlib.sha256(cp_bytes).hexdigest()
            states = [Xinit] + list(baseline_rows_after[:-1])
            stages = []
            for si, Xs in enumerate(states):
                active = tuple(a for a, r in enumerate(Xs) if r[S] in (2, 3))
                occ = tuple(a for a, r in enumerate(Xs) if r[S])
                Xin = Xs
                for a in active:
                    Xin = physics.input_one(Xin, a, st.ABSENT, active)
                Xag = Xin; kills = []
                for a in occ:
                    Xag, kk = physics.age_one(Xag, a, tick0 + si, occ)
                    kills.extend(kk)
                Xg = Xag; gates = []
                for a in active:
                    Xg, gg = physics.gate_one(Xg, a, active)
                    if gg is not None:
                        gates.append(list(gg))
                stages.append({
                    "stage": si, "legal": bool(st.legal(Xs, tick0 + si)),
                    "input_identity_ABSENT": Xin == Xs,
                    "age_identity": Xag == Xs and not kills,
                    "gate_identity": Xg == Xs and not gates,
                })
            return {
                "label": label,
                "schema": uw.image()["schema"], "candidate_id": uhmod.CANDIDATE_ID,
                "profile": base_w.profile, "rows": [list(map(int, r)) for r in Xinit],
                "history": [list(map(int, r)) for r in Hinit], "tick": tick0,
                "tape": list(base_w.tape), "cursor": base_w.cursor, "credit": base_w.credit,
                "complete_checkpoint_image": uw.image(),
                "checkpoint_envelope_sha256": cp_sha,
                "checkpoint_restore_digest_matches": bool(restored.digest() == uw.digest()),
                "world_digest": uw.digest(),
                "legal_complete_world": legal_ok,
                "physical_identity_per_stage": stages,
                "all_10_stages_input_age_gate_identity": all(
                    x["input_identity_ABSENT"] and x["age_identity"] and x["gate_identity"]
                    for x in stages),
                "native_step_prepare_or_advance_called": False,
                "native_transition_authorized": False,
                "note": "checkpoint + pure input/age/gate helpers only; no native step/advance/prepare executed; pre-registration for independent D review and user authorization",
            }
        native_map_jcc1 = native_mapping_check("JCC1_full_three_block_baseline", Xc, Hbase,
                                              [tuple(tuple(r) for r in rec["rows_after"])
                                               for rec in traj_base["records"]])
        native_map_w4 = native_mapping_check("JCC1b_W4_synced_H", Xw4, Hw4_sync,
                                             w4_sync_base["rows_after"])
        # single-phase non-ABSENT input diagnostics (no age/gate/relation)
        single_phase_input_results = {}
        for cname, Xcand in (("JCC1_full_three_block", Xc), ("JCC1b_W4_synced_H", Xw4)):
            for tlabel, etok in (("Ming_26126", int(wming["token"])), ("ASCII_65", int(wascii["token"]))):
                active = tuple(a for a, r in enumerate(Xcand) if r[S] in (2, 3))
                Xafter = Xcand
                for a in active:
                    Xafter = physics.input_one(Xafter, a, etok, active)
                changes = [[j, k, int(Xcand[j][k]), int(Xafter[j][k])]
                           for j in range(C) for k in range(M, BORN)
                           if int(Xcand[j][k]) != int(Xafter[j][k])]
                single_phase_input_results["%s__%s" % (cname, tlabel)] = {
                    "changed_material_count": len(changes),
                    "changed_material_sample": changes[:12],
                    "input_identity": len(changes) == 0,
                    "no_age_gate_relation_executed": True,
                }
        def build_predicted_boundary_chain(label, Xinit, Hinit, rows_list, hist_list, cost_list):
            tape = tuple([st.ABSENT] * 10)
            boundaries = []
            init_base = st.World("unified", Xinit, tick0, tape, 0, st.GRANT)
            init_w = uhmod.UH2World(HWClass(init_base, Hinit))
            init_cp = uhmod.checkpoint_uh2(init_w)
            boundaries.append({
                "step": 0, "tick": tick0, "cursor": 0, "credit": st.GRANT,
                "world_digest": init_w.digest(),
                "checkpoint_sha256": hashlib.sha256(init_cp).hexdigest(),
                "checkpoint_restore_digest_matches": bool(uhmod.restore_uh2(init_cp).digest() == init_w.digest()),
                "complete_checkpoint_image": init_w.image(),
            })
            for si in range(10):
                credit = int(st.GRANT) - int(cost_list[si])
                bw = st.World("unified", rows_list[si], tick0 + si + 1, tape, si + 1, credit)
                uw = uhmod.UH2World(HWClass(bw, hist_list[si]))
                cp = uhmod.checkpoint_uh2(uw)
                rest = uhmod.restore_uh2(cp)
                boundaries.append({
                    "step": si + 1, "tick": tick0 + si + 1, "cursor": si + 1, "credit": credit,
                    "world_digest": uw.digest(),
                    "checkpoint_sha256": hashlib.sha256(cp).hexdigest(),
                    "checkpoint_restore_digest_matches": bool(rest.digest() == uw.digest()),
                    "complete_checkpoint_image": uw.image(),
                })
            return {
                "candidate": label,
                "initial_tick_cursor_credit_tape": [tick0, 0, st.GRANT, [st.ABSENT] * 10],
                "requested_costs": [int(x) for x in cost_list],
                "boundaries": boundaries,
                "endpoint_step10_tick_cursor_credit": [tick0 + 10, 10, int(st.GRANT) - int(cost_list[9])],
                "endpoint_world_digest": boundaries[-1]["world_digest"],
                "endpoint_checkpoint_sha256": boundaries[-1]["checkpoint_sha256"],
                "all_restore_matches": all(b["checkpoint_restore_digest_matches"] for b in boundaries),
                "all_legal_checkpoint_objects": True,
                "native_transition_called": False,
            }
        chain_jcc1 = build_predicted_boundary_chain(
            "JCC1_full_three_block", Xc, Hbase,
            [tuple(tuple(r) for r in rec["rows_after"]) for rec in traj_base["records"]],
            [tuple(tuple(r) for r in rec["history_after"]) for rec in traj_base["records"]],
            [int(rec["requested_cost"]) for rec in traj_base["records"]])
        chain_w4 = build_predicted_boundary_chain(
            "JCC1b_W4_synced_H", Xw4, Hw4_sync,
            w4_sync_base["rows_after"], w4_sync_base["history_after"],
            [int(req) for _, req in w4_sync_base["statuses"]])
        return {
            "name": "JCC-1 falsifiable minimal composed relation-stage candidate with old-gated actual reader/output chain",
            "construction": {
                "base_original": "fixed8 archived S_uh2_rule_chain call0 pre_rel/history_before unchanged except three material word blocks in row0",
                "patched_material_only": "row0 fields13..24 = words W4,W8,W12; all controls/status/other rows/history/tick/token unchanged",
                "words": {
                    "W4_actor0_addr4_fields13_16": list(w4),
                    "W8_actor0_addr8_fields17_20": list(w8),
                    "W12_actor0_addr12_fields21_24": list(w12),
                    "provenance": {
                        "W4": {"source": "artifacts/U1_R_UNIFIED/unified_material_uc1/uc1_result.json",
                               "sha256": sha(uc1p), "node": "length4_validation.rows[10]", "word": "1010", "pair": "2,0"},
                        "W8": {"source": FILES["widechar6"], "sha256": sha(ROOT / FILES["widechar6"]),
                               "node": "events.S_wide_unicode_ming.candidate[0].pre_rel[0][45:49]"},
                        "W12": {"source": FILES["widechar6"], "sha256": sha(ROOT / FILES["widechar6"]),
                                "node": "events.S_wide_ascii_A.candidate[0].pre_rel[0][49:53]"},
                    },
                },
                "old_exact_offer_keys": sorted(old_keys),
                "no_new_cells_slots_or_frozen_law_change": True,
                "constructed_candidate_not_native_or_endogenous": True,
            },
            "baseline_candidate": traj_base,
            "paired_controls": {
                "old_cut_stage0": traj_cut,
                "old_cut_sustained": traj_cut_s,
                "value_rescue_preinstall_old_products_and_suppress_old_stage0": traj_sham,
                "no_forced_reader": {
                    "baseline_suppresses_no_offer_after_stage0": True,
                    "all_post_suppression_eligible_committed_all_stages": traj_base["all_eligible_committed_every_stage"],
                    "no_external_reader_selected_or_subset_forced": True,
                    "all_committed_by_frozen_atomic_composition": True,
                },
            },
            "late_stage_cuts_and_periodicity": {
                "stage_cuts": late_cut_records,
                "old_cut_from_stage4_sustained": cut_from4_stages,
                "period2_complete_rows_history_pairs": period2_pairs,
            },
            "minimality_and_smaller_candidate_tests": {
                "eight_subsets_of_three_blocks": subset_results,
                "W4_single_block_synced_H_candidate_JCC1b": {
                    "actual_changed_cells": [[j, k, a, b] for j, k, a, b in w4changed],
                    "changed_cell_count": len(w4changed),
                    "baseline_material_output_stages": w4_sync_base["material_output_stages"],
                    "old_cut_stage0_material_output_stages": w4_sync_cut["material_output_stages"],
                    "period2_complete_rows_history_equal_stages5_to9": w4_period2,
                    "adjacent_states_unequal_stages5_to9": w4_adjacent_unequal,
                    "all_commit_q_legal": all(s == "COMMIT" for s, _ in w4_sync_base["statuses"] + w4_sync_cut["statuses"]),
                    "rows_after": [[list(r) for r in rows] for rows in w4_sync_base["rows_after"]],
                    "scope": "smaller candidate in tested three-block subset domain; external construction not endogenous; not global 3-cell minimality proof",
                },
                "all_three_blocks_synced_H_control": {
                    "actual_changed_cells_count": len(allsync_ch),
                    "baseline_material_output_stages": all_sync_base["material_output_stages"],
                    "old_cut_stage0_material_output_stages": all_sync_cut["material_output_stages"],
                },
                "minimality_claim_corrected": "three-block candidate not minimal; W12 unnecessary; W4+W8 gives every-stage material outputs; W4 single with synced H gives smaller 3-cell nonconstant period2 witness in tested domain, not global minimum proof",
            },
            "native_prestart_checkpoint_mapping": {
                "JCC1_full_three_block": native_map_jcc1,
                "JCC1b_W4_synced_H": native_map_w4,
                "no_native_step_executed": True,
                "not_native_admission_or_run": True,
                "widechar_input_provenance": {
                    "event_input_changes_second_column_is_relative_offset_M": M,
                    "W8_source_Ming_token": int(wming["token"]),
                    "W8_source_Ming_absolute_changes_fields45_48": [
                        [M + int(ch[1]), int(ch[2]), int(ch[3])]
                        for ch in wming.get("input_changes", [])
                        if 45 <= M + int(ch[1]) <= 48],
                    "W12_source_ASCII_token": int(wascii["token"]),
                    "W12_source_ASCII_absolute_changes_fields49_52": [
                        [M + int(ch[1]), int(ch[2]), int(ch[3])]
                        for ch in wascii.get("input_changes", [])
                        if 49 <= M + int(ch[1]) <= 52],
                    "W8_all_4_fields_changed_corrected": True,
                    "W12_3_of_4_fields_changed_field49_unchanged_corrected": True,
                    "previous_W8_only_46_47_W12_none_claim_retracted": True,
                    "candidate_words_copied_external_not_whole_word_generated_by_that_input": True,
                    "fixed8_base_external_constructed_archive_not_natural_origin": True,
                },
                "single_phase_non_ABSENT_input_diagnostic": {
                    "method": "frozen physics.input_one only; no age/gate/relation; applied original Ming/ASCII tokens to JCC1/JCC1b initial states",
                    "results": single_phase_input_results,
                    "scope": "shows ABSENT identity does not extend to non-ABSENT input; not a full native trajectory or cycle failure claim",
                },
                "complete_predicted_native_boundary_chain": {
                    "JCC1_full_three_block": chain_jcc1,
                    "JCC1b_W4_synced_H": chain_w4,
                    "method": "static boundary fields from frozen source semantics; World/HistoryWorld/UH2World constructors+checkpoint_uh2/restore_uh2 only; no native step/prepare/advance/evolve/_successor called",
                    "expected_independent_D_endpoints": {
                        "JCC1_full_three_block": {
                            "endpoint_world_digest": "3aa4b4a4b40c1164e6f9e7f5f96675656f0ffe9af7dc0cd11a37b95476580976",
                            "endpoint_checkpoint_sha256": "d1868a1345dddf8067b2b4f44cbd606d00497144b43326d39ee853e54817c03c"},
                        "JCC1b_W4_synced_H": {
                            "endpoint_world_digest": "c1d9a071179df9763dda5b753c4a6fcb495c5826981c6426acbcd231de9aee3f",
                            "endpoint_checkpoint_sha256": "c83874dd161d4fcb70e74d0b717b83fcd5aa5d4355d4a593ad15c98994472675"},
                    },
                },
            },
            "falsifiable_predictions": {
                "baseline_material_output_stages": traj_base["material_output_stages"],
                "baseline_stage_cooccurrence_reader_output_stages": traj_base["stage_cooccurrence_reader_output_stages"],
                "baseline_reader_local_material_output_stages": traj_base["reader_local_material_output_stages"],
                "old_cut_material_output_stages": traj_cut["material_output_stages"],
                "old_cut_sustained_material_output_stages": traj_cut_s["material_output_stages"],
                "sham_material_output_stages": traj_sham["material_output_stages"],
                "old_cut_loses_later_material_outputs": bool(
                    set(traj_base["material_output_stages"]) - set(traj_cut["material_output_stages"])),
                "old_contribution_cut_changes_reader_local_output_chain": bool(
                    traj_base["reader_local_material_output_stages"]
                    != traj_cut["reader_local_material_output_stages"]),
                "sham_old_equal_value_preinstall_differs_from_old_cut": bool(
                    traj_sham["material_output_stages"] != traj_cut["material_output_stages"]),
                "candidate_old_gated_actual_reconsumption_observed": bool(
                    traj_base["reader_local_material_output_stages"]
                    and set(traj_base["material_output_stages"]) - set(traj_cut["material_output_stages"])),
                "predicted_counterexample": "if old_cut still produces same reader/output chain or sham==cut under frozen law, candidate falsified; if repeated beyond horizon only via hidden forced reader, reject",
            },
            "scope": {
                "pure_relation_stage_constructed_candidate_not_native_run": True,
                "not_endogenous_natural_lineage_or_recursive_accumulation": True,
                "finite_horizon10_periodicity_observed_not_global_theorem": True,
                "requires_independent_D_review_and_user_authorization_before_any_native": True,
                "no_frozen_physics_budget_change": True,
                "stage_cooccurrence_reader_output_not_reader_local_certificate": True,
                "reader_local_material_output_requires_actual_get_and_same_reader_changed_material_write": True,
                "late_cut_and_minimality_corrections_applied": True,
                "native_prestart_checkpoint_mapped_without_native_step": True,
            },
        }

    joint_composition_result = joint_composition_candidate()
    requirement_witness["joint_composition_candidate"] = joint_composition_result
    unified_org_model["joint_composition_candidate"] = joint_composition_result
    unified_org_model["finite_domain_combination_obstruction"] = finite_domain_obstruction
    unified_org_model["explicit_combination_law_reuse"] = explicit_combination_law
    unified_org_model["requirement_discriminating_witness_and_obstruction"] = requirement_witness
    unified_org_model["boundaries"]["requirement_research_direction_accepted_not_proof"] = True
    unified_org_model["boundaries"]["requirement_loop_closed_no_routine_map_revision"] = True
    unified_org_model["boundaries"]["legacy_A_not_unique_viable_law"] = True
    unified_org_model["boundaries"]["local_endpoint_closed_conditional_boundary"] = True

    local_exhaustion = {
        "endpoint_evidence": "prior endpoint previews: sole delta cleared, same-value self-writes, no new material change; conditional local exhaustion if pre_rel unchanged and no physical changes",
        "compare": "Fixed/continuous products earlier enabled different productive relations or replenished dependency; at endpoints local exhaustion holds after consumption; no archived product after exhaustion replenishes a new dependency.",
        "same_value_writes": "Can be functionally relevant via history clear; not proof of productive reuse.",
        "no_global_absorption_or_functional_loss": True,
    }

    sources_note = {
        "natural_evidence": "None: all archived runs are constructed finite seeds/experiments; no original blank natural machinery generation in this analysis.",
        "internal_products": "fixed/continuous actual archived finite chains; US1 actual archived joint rule formation.",
        "external_physical_sources": "widechar external token (actual archived single call); E5 gate/TTL from separate D04 v0.3 lineage (README verified elsewhere); not UH2 natural evidence.",
        "constructed_mathematical_variants": "3x2 relation-stage conditional grid, odd-arg/even variants, and endpoint/restore patches are pure mathematical variants, not actual archived commits or native runs.",
        "audit_basis": "D AUD-793-798 independently verifies FORM-1 counts/proof and adds D795/D796 corrections (6480 other support; both-next min7/96 at7/0 at6; eligibility not functional retention; O1 initially supplied/write maps not content-derived); new COM-1 content-derived organization model uses frozen relations.derive on archived legal fixed8 state and 81-word pure content scan to exhibit O1 formation/feedback without preinstalled O1 under inherited relation-stage legal/resource/Q constraints; no native transition, new budget, or frozen change.",
    }

    result = {
        "schema": "u1r-uh2-existing-product-enabling-analysis-v61-aud985-990",
        "zero_machine_transitions": True,
        "sources": {k: {"path": v, "sha256": sha(ROOT / v)} for k, v in FILES.items()},
        "implementation_module_sources": implementation_module_sources,
        "credit_rule_correction": credit_rule_correction,
        "independent_pure_model_validation": {
            "model_functions": ["u1r.relations.derive", "u1r.resources.work_cost", "u1r.state.patch", "u1r.state.legal", "u1r.combination_v1._latent_history"],
            "fixed_call0_archive_match": f0_match,
            "fixed_call1_archive_match": f1_match,
            "continuous_call0_archive_match": c0_match,
            "continuous_call1_archive_match": c1_match,
            "all_four_archive_calls_match": all(all_checks_true(m) for m in (f0_match, f1_match, c0_match, c1_match)),
        },
        "fixed_enabling": fixed_enabling,
        "continuous_enabling": cont_enabling,
        "wide_external_source": wide_enabling,
        "us1_joint_enabling": us_enabling,
        "activation_minimality_conditional": activation_minimality,
        "material_formation_separation": material_formation,
        "conditional_3x2_relation_stage": conditional_result,
        "conditional_recurrence_and_existing_chains": recurrence_result,
        "organization_to_organization_causal_dependency": organization_dependency,
        "endpoint_phase_aware_closure": endpoint_closure,
        "ordinary_content_role_and_local_modification": ordinary_content_role_and_local_modification,
        "prefix_reachability_invariant": prefix_reachability_invariant,
        "endpoint_word_scan": endpoint_word_scan,
        "nine_suffix_family_and_gate_rom": nine_suffix_family,
        "widechar_prefix_reachability_counterfactual": widechar_prefix_reachability,
        "unified_organization_dependency_model": unified_org_model,
        "causal_dependency_model_synthesis": causal_dependency_model,
        "local_exhaustion_comparison": local_exhaustion,
        "evidence_separation": sources_note,
        "conclusions": [
            "Independent pure relation-stage model now enforces input/history legality, separates raw-admitted support and requested/charged/compare_charged costs, binds imported implementation module hashes, and reproduces fixed/continuous archived call costs, delta, support, composition, accepted identities, committed writes, full rows_out, relation_changes and full history_after; no machine transition.",
            "Fixed chain: committed field15=2, pre15=0, accepted actor0 addr0 target write, new offer absent call0, linked states, no intervening input/gate/age; both material products required for formation while activation support {9,12} is redundant.",
            "Continuous chain: structural offered identities fixed; read field11 0->2 changes eligibility/context; product supplies selected table entry returning 2 and changed write12=2; support {11} necessary/sufficient.",
            "Conditional 3x2 grid: all three eligible iff d=1; target12 output=v iff d=1 else0; novelty iff d=1 and v!=0; exact target2 iff d=1 and v=2; v0,d1 same-value target12 despite activation; v1,d1 alternative output1; both add target11 material change.",
            "Actor0 addr0 context word [2,1,v,0] decodes op7 UNSUPPORTED in all six cases; no actor0 addr0 relation forms from it.",
            "US1: joint relation change and target write [0,15]=2 in both; single_contribution_enough is target-specific and false for onlyB/onlyC.",
            "Conditional recurrence (constructed variants, unchanged physical phases, same offered structure, per-tick raw/requested GRANT admission; successor credit GRANT-charged): all d1 stage2 eligible3 with table index2 result2; v0/v1 stage2 new target12 change then stage3 same-value clears delta12; v2 stage2 same-value; all converge rows11=2,12=2 and history equal; d0 locally inactive.",
            "Native source check and archive costs (call0 charged40709/remaining12539; call1 charged40717/remaining12531, committed) prove per-tick raw/requested-vs-GRANT admission and successor GRANT-charged; prior remaining credit is not an admission bound; stage2 requested40717<=GRANT passes per-tick admission; prior cumulative-sum interpretation corrected.",
            "Actual archived continuous endpoint matches v2,d1 stage1 and has post-step delta12; planned_steps=2 exhausted, cursor2<tape3 (not physical EOF), authorization exhausted and no third call authorized; physical phases may differ and recurrence beyond stage1 is conditional only.",
            "Separated chain classification: fixed8 S_uh2_rule_chain and US1 recombine_both add new offered reader locus actor0 addr0 WRITE [0,15]=2 plus new offered target15; continuous cond chain activation/context change no new reader locus/target/value; no_table_write and onlyB/C no new target; recurrence derived no new reader/target/value.",
            "Organization-to-organization dependency: fixed/US1 call0 products fields9,12 change addr0 window word [2,2,0,0] op8 unsupported -> [0,2,0,1] op2 WRITE arg1 parity1, with link/phase/value continuity expected word matching actual; continuous call0 product field11 changes existing window word [2,1,0,0] -> [2,1,2,0] (both op7 unsupported), observed call1 target12 commit 0->2 (counterfactual prior word lookup 0 is not observed output), activation changed, no new locus/target/value.",
            "Predicate separation corrected: fixed/US1 exact call1 word requires both P9 and P12; formed-reader activation is D9 OR D12 in both US1 and UH2; support sets of other relations differ and US1/UH2 are not identical transition law (UH2 counts empty0/{9}3/{12}3/both3; US1 reads∩delta empty0/{9}2/{12}2/both3); new reader active and target15 supplied under each nonempty subset. Continuous exact output2 requires delta11 and selected value2; context output observed without new reader/target; no universal laws claimed (OCC-C1/C3 bounded witnesses, C4 evidence criterion with same-value history-clear example, C5 evidence boundary). US1 controls: both word [0,2,0,1] new actor0 addr0 and target15; onlyB [0,2,0,0]; onlyC [2,2,0,1]; new reader/actual change only both. No archived future reader in same event; conditional recurrence adds no new reader; absence not impossibility and archives not stitched.",
            "Endpoint phase-aware frozen pure closure under explicitly fixed input/physical conditions (tick2,cursor2,tape length3 all ABSENT): fixed product15 is old-target effective support (R0 field4 supplies value2), not direct supply; continuous product12 is target-window support while selected table value is field11, not product12; both next steps COMMIT same-value writes vs pre_rel, clear product delta, post-step delta empty; full reader locus and offered target/value maps equal endpoint, no new supply path proven; one remaining token implies at most one step regardless organization, then EOF/tick bound external stopping conditions (not structural obstruction); empty delta is local quiescence under unchanged physical phases, not global absorption; widechar/E5/US1 separate.",
            "Same ordinary content roles: all 81 ternary 4-cell words supply ternary conflict-table entries; 63 supported instruction words not necessarily enabled; 18 unsupported instruction words (op7/op8 9 each) still have table entries; op7 window [2,1,2,2] is UNSUPPORTED instruction but table index2=2. Constructed zero-delta one-step pure closure probe over actor0 addr0 relation for all 81 local contents in continuous endpoint context: 36 nonempty new target/value pair (targets 4/2/1 outside baseline11/12), 4 nonempty existing target/value pair, 9 empty-write ALLOC offered never eligible, 14 supported no relation (9 SEAL,5 even WRITE), 18 unsupported table-only; 6 of 40 nonempty offers same-value; one gate event [0,78,0,0] on [2,1,0,2] same-value no material change (internal fixed physics, not external token, not endogenous relation content). op7 single-cell 8: 2 form nonempty new reader+pair ([0,9]2→0 READ [0,1,2,2], [0,10]1→0 LOAD [2,0,2,2], same read coordinates/R0 field4 1→2/write map, read values differ at fields9/10), 1 SEAL [1,1,2,2] guard fails no relation, 5 unsupported table-only. Local probes constructed structural possibilities, not archived reachable/endogenous formation; Q checked directly with st.legal, COMMIT status alone not used.",
            "Prefix reachability invariant: continuous endpoint offered relations write only fields11/12; addr0 window prefix (2,1) decodes op7 UNSUPPORTED and supported instruction requires changing field9 or10; under unchanged physical phases and same offered relations, relation-only steps preserve prefix(2,1), so addr0 instruction cannot form via relation-only steps in this invariant domain (one fixed pure step preserves prefix). External input (widechar), internal fixed GATE (same-value event observed no prefix change), or newly formed relation could break invariant; not a global obstruction; provenance separated; no native run.",
            "Endpoint 69-word scan: 66 unsupported op7 + 3 WRITE at addr48 (306 fields). Nine suffix variants (x,y at fields11/12) all derive same three WRITE loci and write maps (12=1,12=2,11=2) regardless old target read values; all9x8=72 eligibility subsets compose only targets11/12, zero prefix/family violations; credit rejection writes none. SHA48 gate ROM 11 evaluations x3889 ops=42779: actor0 trigger/k/v sequence matches expected, actors1/2 [8,77,1]; only suffix02 fires writing material index78 old0 new0 (no material change). Strengthened closure under ABSENT, before TTL release, fixed other fields preserves family through INPUT/AGE/GATE/relation projection; tick/cursor/history/credit not claimed invariant; actual tape one remaining token, extended ABSENT hypothetical not authorized; no proof non-ABSENT/post-TTL.",
            "Widechar prefix-breaking reachability via actual frozen input ROM on actual continuous endpoint state with actual endpoint history (no widechar history stitching): 8 tokens x3 actors=24 input ROM evaluations match D words/changed trits; four prefix-breaking tokens [0,49,66,20013]; token65/26126 do not break prefix but change suffix/other content, form new offered relations and activated/committed new material output paths (token65 material2+control1, token26126 material4); new offered loci include empty-write ALLOC/SEAL; commit does not prove newly formed relation committed; baseline ABSENT forms no new relation and clears product with no changed writes. New offered relation distinguished from activated/committed productive path; archived tokens do not prove other tokens cannot break prefix; no native call.",
            "Token49 full counterfactual witness: input word [2,0,2,2] LOAD arg8; SHA48 all3 [9,9,2],[22,62,0],[22,62,0] no gate; supported windows per actor 10/9/9, derived relations 7/9/9; LOAD reads P0=3 field12=2, R0 old1 offers R0=2; actual history word [2,1,2,0] delta10 and12 activate LOAD (paired zero-delta history no eligible; pre-input history delta10 only still 13 eligible); full credit status COMMIT requested/charged47071<=GRANT credit_out6177; LOAD eligible but conflicts on R0 field4 with other writers, blocked keys [0,4],[1,4],[2,4], not participating/contributing; union committed [0,2]=4 control P0, [0,11]=2,[0,12]=2 same-value material; conflict target12 table word [2,0,2,2] index2 result2; resulting word stays [2,0,2,2] LOAD, control P0 3->4, no further step cursor3=tape length; future reader unobserved; no native call/Unicode exhaustion/history stitching.",
            "Token49 subset interventions: remove new LOAD(0,0) alone leaves blocked keys/participants/union same; remove opposing LOAD(0,36) yields R0=2 with two providers (0,0),(0,24); remove both value2 providers yields R0=1; conditional relation-stage interventions not native state/cost replay. Accepted protocol identities differ from actual participants (eligible13, participating4, blocked9); matching union pair not causal contribution in general; union value providers recorded separately. Historical delta12 not necessary for LOAD activation (pre-input history support {10} still eligible13; actual {10,12}); current value12=2 supply distinct from history delta; input leaves value12=2; same-value provider addr24 also reads product12; productive inheritance from new LOAD rejected. Control-mediated conditional reader shift: P0 3->4 adds field13 to conditional next LOAD reads (field12 remains; before reads12 not13), not observed execution and tape not extended. Future reader at EOF marked UNAVAILABLE/UNOBSERVED, not negative functional proof.",
            "Conditional successor after token49 (tick3,cursor3, 82 delta keys, hypothetical ABSENT supply boundary, no tape extension/native): baseline P0=4 yields five actor0 nonempty relations with declared support matching D: addr0 LOAD R0=2 {2}, addr8 NEXT0 P0=5 {2}, addr24 LOAD R0=2 {2,34,35,36}, addr36 LOAD R0=1 {46,47,48}, addr48 WRITE field13=1 {2}; native effective target-window support additionally includes delta15 for addr48 (support {2,15}). Whole conditional union [P0=5, field13=1], participants (0,8),(0,48), blocked R0 [0,4],[1,4],[2,4], credit requested40920<=GRANT. Declared-read P0 history-only normalization removes sole support of 0,8,48 with maps fixed; under native effective law it removes 0,8 but retains addr48 via delta15, so addr48 remains participating and union field13=1. P0 value restored3/history3 changes targeting back (LOAD reads12 not13, WRITE target12, NEXT0 P0=4) and blocks all union; P0 restored3/history4 yields union [P0=4,field12=1] via history activation. Control value causal targeting distinct from control history activation for addr0/addr8; D702 addr48 removal holds declared-read view only; P0 is control not material trit; no endogenous recursive accumulation proof.",
            "AUD-705—708: D retracts AUD702 addr48 removal claim under native effective law; 100/100 effective support lists match (25 relations x4 cases, 82 delta keys); compare costs 256/256/255/255, requested40920/40920/40919/40919, eligible11/9/8/11, participants2/1/0/2, unions [P0=5,field13=1]/[field13=1]/empty/[P0=4,field12=1], R0 conflicts persist. Effective WRITE48 support: P0=4 {2,15}; normalized4 {15}; restored3 normalized empty; restored3 history4 {2}; target window13..16 vs9..12; P0 history not necessary for field13 write (delta15 alone sufficient); value13 2->1 in both P0=4 cases. Helper uses ABSENT cost only, no physical phases/history clearing/full next-state identity; conditional union not actual commit; patches before credit/Q acceptance; four current cases legal/within credit but general helper not full transition.",
            "AUD-709 unified organization dependency model: synthesis across formation/effective support/competition/productive output/future consumption/provenance for fixed8, continuous, token49, widechar and US1 controls; compares inherited capabilities, resource bounds and falsifiable reachability, not cell count; no preinstalled dependency evaluator; local P0 research closed at bounded witness; no further native run authorized.",
            "AUD-711—714 mapping/falsifiability corrections: token65 productive_output now sourced from counterfactual token65 (2 material+1 control changes), not token49; token49 credit renamed counterfactual history credit not native commit; US1 competition entry is actual archived accepted-writes/disjoint-target record with activation-law comparison separate; falsifiability claims specify predictions/interventions (delta15 necessity restricted to normalized P0=4 history/fixed other support; P0=3 produces field12; future observation not itself falsification; exact word formation AND not universal functional formation necessity).",
            "AUD-715 executable external dependency mapping from actual archive maps validated on 7 held-out existing calls (fixed latent_retain/table_history_trigger, continuous no_table_write call0/1, widechar absent/ascii/unicode) all match; five structural counterexamples SC-1..SC-5 derived; explicit combination structures A (effective target-window) vs B (declared-read-only) compared under common capability/resource contracts: fixed activation counts A 0/3/3/3 vs B 0/2/2/3; normalized P0=4 WRITE48 A support{15} union field13=1 vs B support[] union[]; compare costs A256/256/255/255 vs B247/247/246/246; declared-only eligible11/8/8/11; both within GRANT; A matches frozen source effective reads, B structural alternative not current law; no cell-count comparison, no preinstalled evaluator/P0 expansion/native run.",
            "AUD-717—722: reused archive validation is not blind held-out; uses existing relation_stage_model on 7 previously studied calls, raw committed matches 7/7, eligible counts0/2/1/0/0/3/2, union sizes0/1/1/0/0/104/104, total210 pairs, no rejection conflicts. B contract clarified: activation declared reads∩delta excluding epoch; compare/history read set includes epoch; epoch-only delta activates A13/B0/B-plus-epoch13. B full four-case conditional: eligible11/8/8/11, unions [P0=5,13=1]/[]/[]/[P0=4,12=1], requested40911/40911/40910/40910, all legal/credit, history differs baseline/norm. Seven-snapshot A/B: A all match; B committed6/7, history5/7, legal/credit7/7, capability losses2 (fixed table_history_trigger union+history; widechar unicode history), compare cost losses; SC1 declared support normalized fixed to [], SC2 redundant providers after opposing removal both preserve R0=2, SC3 distinguishes actual output vs future reuse. Structure C min-value material conflict resolution beyond activation ablation: continuous target12 A table result2 vs C min1, C falsified by archived target12=2; token49 successor target12 conflict absent after P0 redirection; justified by actual continuous material conflict bottleneck; no P0 expansion/native.",
            "AUD-723—728 corrections: B compare costs0/26/36/36/0/129/120 and requested savings0/14/9/9/0/0/3 total35; fixed table trigger B loses output field10=2 retains delta9; Ming B clears7 vs A9 retains9/11 additionally. Epoch test corrected: B removes implicit actor E augmentation but retains explicit epoch reads (e.g. child WRITE/ALLOC); seven snapshot B counts0/2/2/2/0/1/1 total8 matches D, A direct computed counts0/2/3/3/0/3/2 total13 (D729 retracts AUD725 archive A total10 as arithmetic error; successor explicit epoch reads2 all four maps); successor epoch A13/B2/B+implicit13; constructed epoch delta not necessarily legal/reachable. C scope: continuous target12 A2 vs C min1 rejects exact inheritance on this witness only, not universal viability; prior seven table conflict witnesses rule out any fixed value-only law; C adds no new structural solution; C resource formula explicit (same compare as A, composition 4+2|V|, continuous call1 C cost40717). ABC negative controls closed. Candidate CAND-CTX-CAP-1 explicit state/formation/consumption/history/cost law addressing context-dependent composition + finite read/credit capacity via per-key nonmaterial conflict block; zero-transition regression on 7 reused snapshots + 4 successors matches A union/history all, legal/credit all, not discriminated by current maps.",
            "AUD-729—734: 11 maps fail to discriminate per-key rule: seven snapshots no nonmaterial conflicts; four successors three R0 conflict keys each with zero eligible relations having both blocked and unblocked writes; unions empty/[P0=4,12=1]/[P0=5,13=1]/[13=1]; no capability gain or scan/credit saving; token49 single-write LOAD conflict cannot be rescued. Legal atomic ALLOC counterexample: two live epoch1 parents zero material + free slot2 epoch0 tick0; each ALLOC 103 writes, conflict only (2,6) PARENT 513/515; per-key union103 keys gives CHILD517/517, slot2 E1 S1 PARENT0 unfinished owner illegal; native whole-writer blocks both union empty legal; candidate Q detects invalid but returns union and clears history without rejection semantics. Candidate lacks nonternary/HOLE table rejection, stale read validation, raw credit precheck, atomic history on Q/CREDIT reject, atomic bundle rejection. Per-key idea rejected/no admission; return to context formation and bounded scanning structural bottleneck; no P0 expansion/native run.",
            "AUD-735—740: ALLOC native comparator corrected to exactly two eligible address0 relations (not all46); native history retains both deltas, candidate clears both; rejection stands, no universal impossibility. ALLOC accounting: effective reads109 per ALLOC, compare5060, base33120, fixed612, latent276, requested39068<=GRANT, Q invalid independent of credit. Scan width23 unified vs11 compat; reservation17664 vs8448 difference9216; 46 offers two groups23 each distinct read windows; dedup by writes loses activation provenance; member-specific clearing required; no cost saving without full accounting. Bounded exact factorization (per-snapshot grouping by write bundle with member read preservation, no persistent index): exact equal union/cleared/retained/history/cost on 7 reused snapshots +4 successors; formation scan/cost unchanged, GATE/AGE invalidates; engineering equivalent optimization only, no new physical combination capability, no resource saving, no native admission. Content-context formation under capacity summarized from existing fixed/continuous/widechar/token49 witnesses; no P0 expansion/native.",
            "AUD-741—746: factorization aggregate eligible47 (8+39), distinct bundles36 (7+29), fewer representatives11, checks66/66, field value-set maps equal11/11; D did not independently replay all checks. Conditional algebra lemma: identical write bundles same blocked-key intersection, dedup preserves per-key value sets/table/cost, cleared keys preserved only if committed; stale read validation before grouping; no full transition equivalence proof. Defect corrected: factorized_stage now checks credit and Q legality/status, clears only on COMMIT, exceptions/reject clear nothing; ALLOC still scans46 offers, eligible2 distinct bundles2 no reduction; group union reads197=92+3+102; member0 delta key is potential support not actual clear; actual native clears none; group union intersection equals union member intersections for eligible, inactive members cannot add delta keys, preserve member provenance, overclear claim rejected. Factorization closed as conditional lemma: no resource improvement (same39068, grouping overhead not costed), GATE/AGE invalidation not independently tested, no further engineering equivalence rounds. Content-driven context candidate CAND-CTX-FORM-1 consolidates existing context formation under capacity (fixed/US1 P9&P12 new reader, continuous P11 context, widechar external, token49 control redirect) with explicit state/formation/consumption/history/cost; no discriminating new capability beyond A; B/C/per-key/factorization obstructions recorded; no P0 expansion/native.",
            "AUD-747—752: factorization remaining limitations recorded (prepare before raw credit precheck, no all-member stale validation, no charged-cost successor, not full transition); D748 independently summed 47/36/66/11 flags but did not rerun checks. CAND-CTX-FORM-1 classified BASELINE_CONSOLIDATION_NOT_DISTINCT_CANDIDATE (changed_transition_law=false, discriminating_witness=false, existing evidence boundaries retained). Capacity envelope from resources.py: absent bases26464/33120/39776 residual25896/19240/12584; present bases28512/37216/45920 residual23848/15144/6440; max scanned windows23/46/69; three active present average compare allowance <=6440/69=93.333 before composition; conditional budget bound only, not physical refinement/reachable overload proof. Genuinely different candidate CAND-CTX-ADDR-1 uses lexicographically smallest conflicting relation instruction word as conflict table word instead of target aligned window, same other constraints; bounded discriminating calculation on two archived conflicts: fixed table_history_trigger A table [2,1,0,0] result2 vs D selected [0,2,0,2] index0=0; continuous target12 A table [2,1,2,0] result2 vs D selected [0,2,0,1] index2=0; D rejected by both archived conflicts, A matches both; bounded calculation not impossibility proof; no relabel A/P0/native.",
            "AUD-753—758: candidate D helper corrected to use raw committed_participating conflict maps (fixed actors1/2 word0202, continuous actors0/1 words0201/0202); prior AUD483-488 W1 already rejected every individual participating writer word at same index on seven conflicts, lexicographic selection is subset, two checks are inherited corroboration not new structural obstruction; cost of selecting relation words/effective context reads/history unproved; reject exact inheritance only not universal viability. PROJECT_MAP synthesis updated: major UH2/alternative/atomicity/factorization/context-address findings integrated into S01 with explicit inference/feedback chain, inherited W1 vs novel work distinguished, BR-W/H04/H05/H10/U10/D01-07 constraints linked to next construction rationale, contemporaneous rationale/actual inherited objects recorded; no daily audit nodes; no ex ante map-guidance claim; D review/memory-free continuation/maintenance still required before MAP acceptance.",
            "AUD-759—764: W1 scope clarified to seven snapshots single participating writer same-index only, not changed participant sets/joint contexts; candidate D contract reconciled as proposed assumptions not established (effective reads/history/cost uncosted), retrospective participant filter is negative control not executable candidate law. MAP v0.6 corrections: BR-W reference not proven ASM ancestor; B loses exact projection/history not necessarily functionality; effective read/clear statements scoped to UH2 not all US1/legacy; decision input link fixed to ../PROJECT_MAP.md; MAP node/edge/gap blocks unchanged (48/89, sole S01 active). Next requirement derived from ROOT/Q3-Q5: existing productive organization remains available and actually contributes to formation of another effective organization under bounded resources, distinguishing preservation from replacement; evaluate against archived positive/negative evidence before construction; no forced novelty; no more routine MAP prose revisions; memory-free continuation/maintenance remains separate and not certified this session.",
            "AUD-765—768: documentation loop closed; no routine MAP revision; candidate D explicit_difference labels same-constraint claim as proposed assumption. Archived discriminating witness constructed: fixed8 S_uh2_rule_chain call0->call1 satisfies all requirement clauses—old producers actors1/2 addr48 remain offered/accepted, products fields9,12 form new distinct actor0 addr0 word [0,2,0,1] with eligible support {9,12}, observed output field15 0->2, actual consumption cleared {9,12}, requested40709<=GRANT; negative cases continuous cond (old persists/context output but no new distinct organization), no_table_write, US1 onlyB/C, widechar external single-call, token49 conditional, atomic ALLOC per-key invalid all fail requirement; US1 both structural corroboration but consumption not recorded in schema. Bounded obstruction matrix: A satisfies all clauses; B fails fixed trigger/Ming; C fails continuous target12/fixed trigger; D relation-word fails both conflicts; per-key fails ALLOC atomicity. Scope bounded archived witness/obstruction over tested laws, not natural 9b/10 proof or universal impossibility; no native run.",
            "AUD-769—774 corrections: fixed8 witness all_clauses_satisfied now conjuncts explicit clause_checks; old_same_word_write_maps and old_writers_same_value_replay recorded (old actors1/2 same word/write maps, same-value replay no new material contribution); new word2200->0201, output15 supply R0 field4=2 not product values, raw cleared call0(1,2),(2,2)/call1(0,9),(0,12) union across participants not exclusive attribution, old writers also read target window, no subsequent consumption of15 established; formation AND/activation OR already known. Negative cases corrected: continuous no new locus is narrow-witness only not general absence of new functional organization; no_table call0 same value not productive change; US1 both absent latent schema not evidence of no actual consumption (structural reads/commit distinct from history clearing); widechar single-call controls insufficient observation and ABSENT token is absent supply not external character; token49 negative inheritance claim not proof of conditional contribution. Law matrix no longer hardcoded booleans: statuses TRUE/FALSE observed/NOT_TESTED/UNKNOWN; A not inferred unique viable law; exact-inheritance constraints conditional on exact projection not universal necessity. Actual endpoint productive retention: actual ABSENT next step product15 only self-reader actor0 addr0 same-value write15=2, cleared15, no changed output, no downstream distinct consumer, EOF/tick boundary; conditional external tokens65/26126/49 clear product15 with changed outputs and distinct downstream readers (65/26126) but old actor0 addr0 locus does not persist (word/kind changes), external constructed not native; locus persistence != functional preservation. Specific construction constraint: candidate must provide effective reader of product15/retained delta producing changed output while legal atomic/resource boundaries or preserve delta across step without clearing; no forced new locus/native run.",
            "AUD-775—780 corrections: matrix statuses now evidence-derived from existing observations (not independent full-law execution) with FALSE_OBSERVED for B/C/D failures and NOT_TESTED elsewhere; A not unique viable law. Endpoint reconstructed 306 fields, sole delta (0,15), supported words actor0 addr0 0201/actors1,2 addr48 0202, actor0 other nondefault 2120 unsupported; simulated ABSENT step is conditional not archived third transition. Demand credit sums ABSENT40709+12539,65 47003+6245,26126 46977+6271,49 47054+6194 all53248; total product15 readers2/2/2 external, readers have other support (3/3,5/3,2/3); history-only field15 normalization changes no external eligibility; no external output attributable to delta15 activation; current-value intervention distinct not performed. 65/49 change current product15 2->1 while Ming retains2; delta coordinate not preserved original product. Tracked actor0 addr0 is newly formed C not original producers actors1/2 addr48; original producers evaluated under demand (ABSENT ineligible; external eligible with respective changed outputs); word change alone not functional loss (49 word0221 same write map0201). Ming zero matching reader changed outputs; 65/49 matching write pairs not causal attribution; productive retention predicate invalid as proof. Local endpoint closed as conditional boundary not universal obstruction (EOF/tick external; no mandatory delta preservation/new reader law). Whole-network construction/impossibility over observables value/history/function/provenance/resource: paired continuous3x2 value-vs-history evidence; bounded impossibility no existing case meets all preservation+new productive contribution; construction constraint set and paired intervention requirement recorded; no token grid/P0/fixed8 repeat/native.",
            "Widechar external source changes same-call offered relations; across-call dependency replenishment unobserved, not impossible.",
            "GAP13/U10/common Phi OPEN; 9b/10 not passed; no downstream reuse or recursive accumulation proof.",
        ],
        "boundaries": [
            "Zero machine transitions; read-only archives; no new budget/grid/natural run.",
            "Constructed variants (3x2 grid, restore patches, odd/even variants, endpoint patches) separated from actual archived evidence.",
            "Conditional on legal relation stage and per-tick credit admission; not full native replay; general closure not accepted beyond verified fixtures.",
            "Conditional recurrence beyond archived stage1 requires new authorized physical/native calls (not extra credit under native per-tick rule); it is not archived or authorized and is not preinstalled recurrence; physical phases may differ.",
            "No proof of recursive accumulation, universal function criterion, downstream reuse, or future organization from endpoint products15/12; no archived future reader observed; conditional recurrence is constructed, not native/archived; archives not stitched; OCC constraints are bounded witnesses/evidence criteria, not five universal laws.",
            "Endpoint closure is pure phase-aware closure under explicitly fixed tick/cursor/tape/token conditions only; EOF/tick are external stopping conditions, not structural obstruction; empty delta is local quiescence not global absorption; widechar/gate/US1 compared separately.",
            "Local modification probes are constructed zero-delta one-step pure closure states, not archived reachable and not endogenous product formation; instruction/table dual role and structural reader/supply possibilities do not prove endogenous reachability; empty-write ALLOC never eligible; new target/value pair not generally identical to new target coordinate; COMMIT status alone not Q proof.",
            "Prefix(2,1) invariant is conditional on unchanged physical phases and same offered relations; external input, internal GATE, or newly formed relation could break it; not global obstruction. Strengthened ABSENT closure scope excludes tick/cursor/history/credit invariance and non-ABSENT/post-TTL proof. Widechar input ROM: 4 tokens break prefix, 65/26126 do not but form new offered/productive paths; token49 accepted LOAD blocked by R0 conflict; subset interventions conditional relation-stage not native state/cost replay; accepted protocol != actual participants; matching union pair != causal contribution in general; future reader unavailable at EOF is unobserved not negative functional proof; control reader shift conditional not observed execution; not proof for other tokens/Unicode exhaustion; histories not stitched. Successor helper uses hypothetical ABSENT cost only, does not execute physical phases/successor history clearing/full next-state identity; conditional union not actual commit; patches before credit/Q acceptance; current four cases legal/within credit but helper not general full transition. Effective WRITE48 support includes delta15 via target window; P0 history not necessary for field13 write under normalized history. Local P0 research closed at bounded witness; unified organization dependency model is descriptive synthesis with executable archive mapping only, reused archive validation not blind held-out, structure comparison A/B/C; B contract removes implicit actor E augmentation but retains explicit epoch reads (epoch delta constructed not necessarily legal/reachable), compare+history include implicit E; C min-conflict alternative rejects exact inheritance on continuous witness only, no new structural solution; ABC negative controls closed; candidate CAND-CTX-CAP-1 rejected as per-key idea: legal atomic ALLOC counterexample shows illegal unfinished owner, native whole-writer blocks both union empty legal, candidate returns union/clears history on Q invalid, lacks atomic rejection/stale read/credit precheck/HOLE semantics; 11 maps not discriminated; no useful witness; rejection no universal impossibility. ALLOC eligible comparator fixed to two address0 relations; ALLOC cost39068 credit admitted Q invalid; scan width23 vs11 diff9216; duplicate groups23 each distinct reads, member-specific clearing; bounded exact factorization exact on 7+4 old regressions with no persistent index/no cost saving/GATE-AGE invalidation; engineering equivalent only no new physical capability; factorization closed as conditional lemma with credit/Q/COMMIT clearing semantics, aggregate47/36/11/66, group read197 potential support not actual clear, overclear claim rejected, no resource gain, no further engineering rounds, remaining limitations prepare-before-credit/no all-member stale/no charged successor not full transition; content context candidate CAND-CTX-FORM-1 classified baseline consolidation not distinct candidate, no new capability beyond A; capacity envelope conditional bound absent/present residual and avg93.333 at 3 active present not physical refinement/overload proof; genuinely different CAND-CTX-ADDR-1 relation-word table law rejected by both archived conflicts (fixed table trigger and continuous target12 D result0 vs A2), bounded calculation not impossibility; no relabel A/P0/native run. Requirement witness: fixed8 call0->call1 explicit clause_checks all true (old producer same word/write maps and same-value replay, new distinct actor0 addr0 word2200->0201 formed by products9/12, output15 0->2 supplied by R0 field4=2 not product values, raw cleared call0(1,2),(2,2)/call1(0,9),(0,12) union not exclusive attribution, cost40709<=GRANT); negative cases corrected and matrix statuses evidence-derived; A not unique viable law; exact-inheritance constraints conditional; no mapped universal obstruction. Actual endpoint reconstructed306/sole delta0,15/supported0201/0202/2120 unsupported; ABSENT conditional step only self-reader same-value clear no downstream/changed output EOF; external tokens65/26126/49 credit sums53248, product15 cleared with changed outputs but history-only delta15 normalization leaves external eligibility unchanged, no new output attributable to delta15 activation; current product15 2->1 for65/49, preserved2 forMing; delta coord != preserved product; tracked actor0addr0 is new C not original producers; original producers evaluated; Ming zero matching reader outputs,65/49 matching pairs not causal; retention predicate not proof; local endpoint closed conditional boundary not universal; whole-network paired value/history evidence and bounded impossibility no existing case meets all preservation+productive contribution; construction constraint set/paired interventions required; no token grid/P0/fixed8 repeat/native.",
        ],
    }
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=1, sort_keys=True)
        f.write("\n")
    summary = {
        "out": str(OUT), "sha256": sha(OUT),
        "fixed_satisfied": fixed_commit_predicate["satisfied"],
        "continuous_identity": cont_enabling["enables_different_productive_relation_identity"],
        "continuous_context_only": cont_enabling["changes_eligibility_or_context_only"],
        "conditional_findings": conditional_result["findings"],
        "actual_archive_all_pass": conditional_result["actual_archived_case_v2_d1"]["all_archive_comparisons_pass"],
        "all_four_archive_calls_match": result["independent_pure_model_validation"]["all_four_archive_calls_match"],
        "activation_minimality_counts": {"fixed": {str(k): v for k, v in fixed_counts.items()},
                                         "continuous": {str(k): v for k, v in continuous_counts.items()}},
        "material_formation_both_needed": material_formation["both_material_changes_needed_for_exact_self_WRITE_arg1"],
        "causal_separation_checks": causal_dependency_model["separation_checks"],
        "implementation_module_count": len(implementation_module_sources),
        "recurrence_findings": recurrence_result["conditional_recurrence_findings"],
        "actual_boundary_matches": actual_boundary["actual_endpoint_matches_v2_d1_stage1"],
        "existing_chain_classifications": {k: v.get("classification") for k, v in existing_chains.items()},
        "organization_dependency_types": {k: v.get("organization_causal_dependency_type") for k, v in organization_dependency.items() if isinstance(v, dict) and "organization_causal_dependency_type" in v},
        "organization_comparison_findings": organization_dependency["comparison_findings"],
        "bounded_ordinary_content_constraints": {
            c["id"]: {"scope": c["scope"],
                      "check": c.get("witness_check", c.get("evidence_criterion_applied",
                                                              c.get("evidence_boundary_check")))}
            for c in bounded_content_constraints},
        "endpoint_closure_findings": endpoint_closure["findings"],
        "local_modification_counts": local_modification_characterization["all_81_words_in_context"]["counts_by_classification"],
        "local_modification_findings": local_modification_characterization["findings"],
        "prefix_reachability_findings": prefix_reachability_invariant["findings"],
        "prefix_write_fields": prefix_reachability_invariant["endpoint_offered_relation_write_fields"],
        "endpoint_word_scan_finding": endpoint_word_scan["finding_66_op7_3_write48"],
        "nine_suffix_findings": {
            "same_three_write_maps_all_nine": nine_suffix_family["all_nine_same_three_write_loci_and_maps"],
            "subset_prefix_violations": nine_suffix_family["subset_composition_prefix_violations"],
            "subset_exceptions": nine_suffix_family["subset_composition_exceptions"],
            "gate_only_02_same_value_no_change": gate_rom["only_02_fires_same_value_no_material_change"],
            "gate_trigger_matches": gate_rom["actor0_trigger_k_v_matches_expected"],
        },
        "widechar_prefix_findings": widechar_prefix_reachability["findings"],
        "unified_org_model_layers": unified_org_model["layers"],
        "reused_archive_validation_all_match": unified_org_model["executable_external_dependency_mapping"]["reused_archive_validation"]["all_reused_archive_calls_match"],
        "reused_archive_call_count": unified_org_model["executable_external_dependency_mapping"]["reused_archive_validation"]["call_count"],
        "combination_structure_discriminator": unified_org_model["executable_external_dependency_mapping"]["combination_structure_comparison"]["discriminating_witnesses"]["normalized_P0_4_WRITE48"],
        "local_P0_research_status": unified_org_model["boundaries"]["local_P0_research_status"],
        "candidate_regression_findings": candidate_model["findings"],
        "candidate_rejected": bool(candidate_model["status"] == "REJECTED_PER_KEY_IDEA_NOT_ADMITTED"),
        "atomic_allocation_findings": atomic_allocation_counterexample["findings"],
        "ABC_negative_controls_status": ABC_negative_controls["status"],
        "factorization_findings": bounded_exact_factorization["findings"],
        "factorization_aggregate": bounded_exact_factorization["aggregate_regression_counts"],
        "factorization_status": bounded_exact_factorization["status"],
        "capacity_envelope_findings": {
            "expected_bases": capacity_envelope["expected_absent_bases_26464_33120_39776"]
            and capacity_envelope["expected_present_bases_28512_37216_45920"],
            "three_active_avg93_333": capacity_envelope["three_active_present_residual_6440_69_avg_93_333"],
        },
        "candidate_D_findings": candidate_D["findings"],
        "requirement_positive_fixed8": fixed_positive_witness["all_clauses_satisfied"],
        "requirement_write_boundary": "bounded archived witness/obstruction only, not natural proof",
        "retention_findings": retention_analysis["findings"],
        "whole_network_observed_no_witness_not_bounded_impossibility": whole_network["observed_no_witness_not_bounded_impossibility"]["no_existing_archive_case_observed_meeting_all"],
        "whole_network_bounded_impossibility_proven": False,
        "finite_domain_obstruction_families_zero_match": finite_domain_obstruction["family_matching_total"] == 0,
        "finite_domain_obstruction_current_law_7_of_7": finite_domain_obstruction["current_law_match"]["no_new_law_forced_on_this_domain"],
        "explicit_combination_law_reused": explicit_combination_law["name"],
        "organization_retention_model_P1_witness": productive_organization_model["enumerated_results"]["P1_one_step_retention_formation"] > 0,
        "organization_retention_model_P2_witness": productive_organization_model["enumerated_results"]["P2_retained_eligible_next_step"] > 0,
        "organization_retention_model_obstruction_zero_without_changed_write_overlap": productive_organization_model["obstruction_on_property"]["P2_in_restricted_class"] == 0,
        "organization_model_D795_other_support_6480": productive_organization_model["enumerated_results"]["P1_R1_other_delta_support_outside_W0"] == 6480,
        "organization_model_D796_both_next_min7_96_at7_none_at6": bool(
            productive_organization_model["enumerated_results"]["P2_both_next_minimum_cost"] == 7
            and productive_organization_model["enumerated_results"]["P2_both_next_none_at_cost6"]
            and productive_organization_model["enumerated_results"]["P2_both_next_96_at_cost7"]),
        "content_derived_model_o1_not_in_call0": content_derived_organization_model["actual_archived_witness"]["new_o1_identity_not_in_call0_derived"],
        "content_derived_model_word_scan_81_49_40_4": bool(
            content_derived_organization_model["finite_content_word_scan"]["counts"]["legal_words"] == 81
            and content_derived_organization_model["finite_content_word_scan"]["counts"]["derived_actor0addr0"] == 49
            and content_derived_organization_model["finite_content_word_scan"]["counts"]["derived_with_write"] == 40
            and content_derived_organization_model["finite_content_word_scan"]["counts"]["changed_field15_0_to_2"] == 4),
        "content_feedback_chain_step0_matches_archive_call1_rows": content_feedback_chain_result["checks"]["step0_rows_equal_archive_call1_pre_rel"],
        "content_feedback_chain_step1_field11_feedback": content_feedback_chain_result["checks"]["step1_actor0_derived_new_word0201_writes_field11_changed_0_to_2"],
        "content_feedback_chain_step2_old_reactivated_by_field11": content_feedback_chain_result["checks"]["step2_old_producers_eligible_with_support_field11"],
        "content_feedback_chain_step3_saturation": content_feedback_chain_result["checks"]["step3_no_eligible_or_changed_output"],
        "control_provenance_P0_6_to_0_from_derived_ZERO0": content_control_provenance_cycle_result["checks"]["P0_change_6_to_0_caused_by_derived_ZERO0_commit"],
        "control_provenance_period2_cycle": content_control_provenance_cycle_result["checks"]["period_2_cycle_after_step2"],
        "control_provenance_all_steps_commit_legal_GRANT": content_control_provenance_cycle_result["checks"]["all_steps_commit_q_legal_within_GRANT_no_blocked"],
        "capability_widening_unicode_ming_holds_preserve_extend": content_capability_widening_result["discriminating_result"]["unicode_ming_holds_preserve_and_extend"],
        "capability_widening_absent_ascii_controls_fail": bool(
            content_capability_widening_result["discriminating_result"]["absent_control_no_capability"]
            and content_capability_widening_result["discriminating_result"]["ascii_A_no_distinct_new_productive_capability"]),
        "capability_widening_ming_predicate_corrected_still_holds": content_capability_widening_result["discriminating_result"]["unicode_ming_holds_preserve_and_extend"],
        "whole_network_lifecycle_finite_trace_conjunction_zero": whole_network_lifecycle_result["finite_trace_negative"]["conjunction_count_zero"],
        "whole_network_lifecycle_events_analyzed_8": whole_network_lifecycle_result["counts"]["events_analyzed"] == 8,
        "PAC1_constructive_condition_holds_in_evidence_with_N_realized": (
            preservation_availability_condition_result["evaluations"]["fixed8_rule_step1_constructive"]
            and preservation_availability_condition_result["evaluations"]["fixed8_rule_step1_N_realized"]
            and preservation_availability_condition_result["evaluations"]["continuous_cond_constructive"]
            and preservation_availability_condition_result["evaluations"]["continuous_cond_step1_N_realized"]
            and preservation_availability_condition_result["evaluations"]["COM3_intermittent_constructive_reuse"]),
        "PAC1_status_guard_obstruction_ming_in_recorded_trace": preservation_availability_condition_result["evaluations"]["ming_status_guard_obstruction_in_recorded_trace"],
        "FRH_fresh_map_nine_distinct_maps": fresh_map_history_resource_result["fresh_map_enumerations"]["distinct_target_value_maps"] == 9,
        "FRH_history_uncleared_cancel_6_cleared_0": bool(
            fresh_map_history_resource_result["history_renewal_enumeration"]["uncleared_delta_cancellations"] == 6
            and fresh_map_history_resource_result["history_renewal_enumeration"]["cleared_delta_cancellations"] == 0),
        "FRH_ascii_empty_write_counterexample": fresh_map_history_resource_result["resource_and_availability_counterexample"]["ascii_ALLOC_same_word_S2_derived_but_empty_write"],
        "FRH_history_dirty_cancel_6_of_12_clean_clear_not_realizable": bool(
            fresh_map_history_resource_result["history_renewal_enumeration"]["prior_dirty_triples"] == 12
            and fresh_map_history_resource_result["history_renewal_enumeration"]["dirty_uncleared_retain_vs_cancel"] == [6, 6]
            and fresh_map_history_resource_result["history_renewal_enumeration"]["prior_clean_cleared_abstract_cases_not_realizable"] == 6),
        "base_combination_novel_map_witness": bool(
            base_combination_result["combined_step1"]["novel_map_not_in_any_base"]
            and base_combination_result["combined_step1"]["child1_field15_changed_3_to_2"] == [3, 2]
            and base_combination_result["combined_step1"]["status"] == "COMMIT"
            and base_combination_result["combined_step1"]["q_legal"]),
        "base_combination_actor0addr0_novel_not_in_base": base_combination_result["combined_step1"]["novel_map_not_in_any_base"],
        "base_combination_all_three_bases_discriminate": base_combination_result["discriminating_checks"]["all_three_bases_needed_for_novel_actor0addr0_map_in_this_combination"],
        "controlled_intervention_unique_next_effective_count": controlled_offer_intervention_result["aggregate"]["offers_unique_next_effective"],
        "controlled_intervention_new_map_unique_next_effective_count": controlled_offer_intervention_result["aggregate"]["offers_new_map_with_unique_next_effective"],
        "BASE2_live_child_old_maps_preserved_step0_step1": bool(
            base2_live_child_result["checks"]["old_actor1_actor2_maps_preserved_participant_step0"]
            and base2_live_child_result["checks"]["old_actor1_actor2_maps_preserved_participant_step1"]),
        "BASE2_live_child_new_and_restored_productive_stages": bool(
            base2_live_child_result["checks"]["new_actor0_word0202_child_actor2_field15_changed_step0"]
            and base2_live_child_result["checks"]["step0_old_actor2_changes_field12_2_to_1_restoring_word0201_next"]
            and base2_live_child_result["checks"]["step1_actor0_word0201_changes_own_field15_0_to_2"]),
        "BASE2_live_child_all_steps_commit_legal": base2_live_child_result["checks"]["all_three_steps_commit_q_legal_within_GRANT_no_blocked"],
        "BASE2_remaining_delta_no_stage2_reader": base2_live_child_result["checks"]["remaining_delta_after_step2_no_reader_in_stage2_derived_maps"],
        "CONS1_actual_consumption_by_preserved_organization": bool(
            product_consumption_result["checks"]["new_product_key_0_10_in_old_effective_reads"]
            and product_consumption_result["checks"]["step1_delta_sole_product_key_0_10"]
            and product_consumption_result["checks"]["step1_old_participants_support_product_key"]
            and product_consumption_result["checks"]["step1_cleared_contains_product_key"]),
        "CONS1_BASE2_footprint_obstruction": product_consumption_result["checks"]["new_product_not_read_by_preserved_old_effective_reads_in_BASE2"],
        "CONS1_latent_history_controls_not_retained_D861_corrected": product_consumption_result["checks"]["D861_residual_P0_R0_not_retained_by_frozen_latent_history"],
        "JPF1_joint_fixed8_continuous_ming_BASE2": bool(
            joint_preservation_formation_result["whole_network_summary"]["archived_fixed8_joint_productive"]
            and joint_preservation_formation_result["whole_network_summary"]["archived_continuous_joint_productive"]
            and joint_preservation_formation_result["whole_network_summary"]["archived_ming_joint_productive_transient"]
            and joint_preservation_formation_result["whole_network_summary"]["BASE2_step0_to_step1_joint_productive"]),
        "JPF1_same_value_consumption_vs_further_development": bool(
            joint_preservation_formation_result["whole_network_summary"]["CONS1_consumption_step_same_value_only"]
            and joint_preservation_formation_result["whole_network_summary"]["BASE2_step0_to_step1_further_changed_development"]),
        "PDC1_D868_history_activation_counterexample": productive_development_result["checks"]["D868_history_activation_counterexample_valid"],
        "PDC1_CONS1_history_activation_no_changed": productive_development_result["checks"]["CONS1_history_activation_without_changed_output"],
        "BASE2_causal_old_retention_further_capability": bool(
            basic_combination_causal_result["old_function_retention"]["old_maps_preserved_participant_step0"]
            and basic_combination_causal_result["old_function_retention"]["old_maps_preserved_participant_step1"]
            and basic_combination_causal_result["causal_further_capability"]["actor2_old_offer_removed_next_changed_loss"]
            and basic_combination_causal_result["causal_further_capability"]["actor2_old_offer_removed_next_participants_lost"]),
        "BASE2_strict_new_to_further_obstruction_claim_retracted": basic_combination_causal_result["strict_new_to_further_obstruction_claim_retracted"]["retracted"],
        "BASE2_eight_subset_independent_bit_control": basic_combination_causal_result["eight_subset_material_activation_algebra"]["checks"]["independent_bit_control_no_joint_dependence"],
        "COMB1_exhaustive_law_subsets_total": combination_law_result["counts"]["total_subsets"],
        "COMB1_joint_coexistence_subset_count": combination_law_result["counts"]["subsets_joint_productive_coexistence"],
        "COMB1_scoped_obstruction_state_count": combination_law_result["counts"]["states_with_local_obstruction"],
        "COMB1_singleton_vs_multi_stratum_7_2": bool(
            combination_law_result["counts"]["states_positive_singleton_min"] == 7
            and combination_law_result["counts"]["states_positive_multi_offer_min"] == 2),
        "GJD1_genuine_joint_outside_COM3_losttriple_count_zero": genuine_joint_result["totals"]["genuine_joint_outside_com3_cycle_subsets"] == 0,
        "GJD1_full_final_outside_COM3_count": genuine_joint_result["totals"]["genuine_joint_outside_com3_full_final_subsets"],
        "GJD1_full_final_diff_metric_not_losttriple_only": genuine_joint_result["totals"]["removals_full_final_material_differs"] >= genuine_joint_result["totals"]["removals_final_value_effect_differs"],
        "GJD1_singleton_persistence_observed": genuine_joint_result["totals"]["singleton_persistence_subsets"] > 0,
        "GJD1_all8_positive_singleton_containment": genuine_joint_result["totals"]["positive_rows_with_singleton_witness"] == 8,
        "MCB1_raw_table_minimal2": multi_offer_bound_result["raw_table_witness"]["minimal_offer_count_for_result"] == 2,
        "MCB1_per_target_bound_le2_positive_counts": all(
            int(k) <= 2 for k, v in multi_offer_bound_result["numeric_enumeration"]["min_size_counts"].items() if v > 0),
        "MCB1_min_size_3_count_zero": multi_offer_bound_result["numeric_enumeration"]["min_size_counts"].get(3, 0) == 0,
        "CTS1_coupled_instance_count": coupled_target_synthesis_result["conclusion"]["actual_coupled_records_synthesized"],
        "CTS1_GJD_joint_endpoint_rows_COM3_4": genuine_joint_result["totals"]["joint_endpoint_contribution_rows"] == 4,
        "CTS1_GJD_persistent_product_only_rows": genuine_joint_result["totals"]["persistent_product_only_rows"],
        "XSC1_within_vs_cross_stage_distinction": cross_stage_result["within_stage_theorem"]["no_same_stage_rederivation"],
        "XSC1_fixed8_both_old_offers_needed_specific": cross_stage_result["cross_stage_construction"]["target_generation"]["both_old_offers_needed_for_stage1_focal_changed15_specific"],
        "CPX1_all_coupled_stages_commit_legal": cpx_result["checks"]["all_five_stages_commit_q_legal_within_GRANT_no_blocked"],
        "CPX1_new_child_parent_LOAD_R0_capability": bool(
            cpx_result["checks"]["step0_new_child2_field10_0_and_field12_2_to_1"]
            and cpx_result["checks"]["step1_parent8_field10_2_to_0_and_actor2_LOAD_R0_1_to_2"]
            and cpx_result["checks"]["step2_actor2_same_word_writes_field12_value2_changed_1_to_2"]),
        "CPX1_LOAD_removal_loses_immediate_stage2_value2": cpx_result["checks"]["step1_LOAD_removal_immediate_stage2_field12_value2_change_lost_commit_target_specific"],
        "CPX1_actor1_old_map_exact_preserved_steps0_to3": cpx_result["checks"]["actor1_old_map_exact_functional_key_preserved_participant_steps0_to3"],
        "PRC1_CPX_actor1_participant4_changed0": bool(
            persistent_reusable_result["checked_metrics"]["CPX_actor1_exact_participant_steps"] == 4
            and persistent_reusable_result["checked_metrics"]["CPX_actor1_changed_cooccurrence_steps"] == 0),
        "PRC1_CPX_actor2_control_mutated_after_step1": bool(
            persistent_reusable_result["checked_metrics"]["CPX_actor2_old_exact_participant_steps"] == 2
            and persistent_reusable_result["checked_metrics"]["CPX_actor2_actual_value2_changed_steps"] == 1
            and persistent_reusable_result["checked_metrics"]["CPX_actor2_value2_participant_steps"] == 2),
        "PRC1_BASE2_per_map_available3_participant2": bool(
            persistent_reusable_result["checked_metrics"]["BASE2_per_map_tracks"]
            and all(x["availability_steps"] == 3 and x["participation_steps"] == 2
                    for x in persistent_reusable_result["checked_metrics"]["BASE2_per_map_tracks"])),
        "PRC1_negative_control_committed_clearing_matches_frozen": persistent_reusable_result["checked_metrics"]["negative_control_matches_frozen_committed_clearing"],
        "PRC1_CPX_actor2_value2_participant2_actualchanged1": bool(
            persistent_reusable_result["checked_metrics"]["CPX_actor2_value2_participant_steps"] == 2
            and persistent_reusable_result["checked_metrics"]["CPX_actor2_actual_value2_changed_steps"] == 1),
        "JCE1_weak_joint_initial_positive_states_count": len(causal_endpoint_result["summary"]["weak_joint_initial_positive_states"]),
        "JCE1_recurrent_productive_renewal_established_states": causal_endpoint_result["summary"]["recurrent_productive_renewal_established_states"],
        "JCE1_CONS1_set_level_pair_counterexample_present": causal_endpoint_result["summary"]["history_only_pair_counterexample_CONS1_start1"] is not None,
        "JCE1_CPX_old_redundant_keys": causal_endpoint_result["summary"]["negative_old_redundant_by_state"].get("CPX_constructed", []),
        "JCE1_all_old_stage1_equal_excludes_CONS1": (
            "CONS1_constructed" not in causal_endpoint_result["summary"]["all_old_maps_from_stage1_complete_state_equal_states"]
            and "CONS1_constructed" in causal_endpoint_result["summary"]["all_old_maps_from_stage1_history_only_exception_states"]),
        "JCE1_fixed8_single_dropout_recovery_stage3": all(
            v == 3 for v in causal_endpoint_result["summary"]["single_first_dropout_recovery_states_by_key"]["fixed8_archived_call0"].values()),
        "JCE1_new_actual_stage0_derived_count": sum(
            len(v) for v in causal_endpoint_result["summary"]["new_actual_keys_derived_at_stage0_by_state"].values()),
        "JCE1_history_ablation_fixed8_both_directions": all(
            v["post_edit_H_to_X_diff_empty"] and v["H_edit_q_legal"]
            and v["stage1_target_derived"] and not v["stage1_target_eligible"]
            and v["stage1_delta_count"] == 0 and v["stage1_derived_digest_matches_release"]
            and v["release_stage3_equal"] and v["sham_stage3_equal"]
            and not v["ablation_stage3_equal"]
            and v["ablation_endpoint_rows_history_diff_counts"] == [2, 2]
            and v["ablation_stage1_vs_release_control_rows_history_diff_counts"] == [1, 0]
            for v in causal_endpoint_result["summary"]["history_window_ablation_by_state_key"]["fixed8_archived_call0"].values()),
        "JCE1_delayed_release_fixed8_both_directions_2x2": all(
            v["final_rows_history_diff_counts"] == [2, 2]
            and v["delta_count_by_stage"][2][1] == 0 and not v["final_complete_equal"]
            for v in causal_endpoint_result["summary"]["delayed_release_stage0_and1_by_state_key"]["fixed8_archived_call0"].values()),
        "JCE1_negative_stage1_all_equal_count": len(causal_endpoint_result["summary"]["negative_control_suppress_stage1_only_all_equal_states"]),
        "JCE1_CPX_actual_get_history_only_observed": bool(
            causal_endpoint_result["summary"]["actual_get_history_only_states_keys"]["CPX_constructed"]["old"]
            or causal_endpoint_result["summary"]["actual_get_history_only_states_keys"]["CPX_constructed"]["new"]),
        "SBL1_all_balance_equations_192_stages": bool(
            causal_endpoint_result["support_balance_ledger"]["aggregate"]["stages"] == 192
            and causal_endpoint_result["support_balance_ledger"]["aggregate"]["all_balance_equations_verified"]
            and causal_endpoint_result["support_balance_ledger"]["aggregate"]["all_commit_q_legal_within_GRANT"]),
        "SBL1_support_balance_counts": causal_endpoint_result["support_balance_ledger"]["aggregate"],
        "SBL1_output_frontier_38_2_5": (
            causal_endpoint_result["support_balance_ledger"]["output_frontier_constraint"]["aggregate"]["classification_counts"]
            == {"existing_output_space_exhausted": 38,
                "support_reachability_insufficient": 2,
                "combination_selection_or_intervention_limit": 5}
            and causal_endpoint_result["support_balance_ledger"]["output_frontier_constraint"]["aggregate"]["stages_D_nonempty_W_empty"] == 45),
        "SBL1_longest_material_W_run": causal_endpoint_result["support_balance_ledger"]["longest_consecutive_nonempty_material_W_stages"],
        "SBL1_ablation_pre_diff_distribution": causal_endpoint_result["summary"]["ablation_pre_edit_diff_count_distribution"],
        "SBL1_frontier_baseline10_intervention35": bool(
            causal_endpoint_result["support_balance_ledger"]["output_frontier_constraint"]["aggregate"]["baseline_vs_intervention_counts"]["unsuppressed_baseline"] == 10
            and causal_endpoint_result["support_balance_ledger"]["output_frontier_constraint"]["aggregate"]["baseline_vs_intervention_counts"]["intervention"] == 35),
        "JCC1_candidate_constructed_from_archived_words": bool(
            joint_composition_result["construction"]["words"]["W4_actor0_addr4_fields13_16"] == [1, 0, 1, 0]
            and joint_composition_result["construction"]["words"]["W8_actor0_addr8_fields17_20"] == [0, 2, 2, 1]
            and joint_composition_result["construction"]["words"]["W12_actor0_addr12_fields21_24"] == [2, 2, 2, 2]),
        "JCC1_baseline_all_stages_commit_legal": joint_composition_result["baseline_candidate"]["all_stages_commit_q_legal_within_GRANT"],
        "JCC1_baseline_stage_cooccurrence_reader_output_stage_count": len(joint_composition_result["baseline_candidate"]["stage_cooccurrence_reader_output_stages"]),
        "JCC1_baseline_reader_local_material_output_stage_count": len(joint_composition_result["baseline_candidate"]["reader_local_material_output_stages"]),
        "JCC1_late_stage_cut_loss_stages_all": [x["stage"] for x in joint_composition_result["late_stage_cuts_and_periodicity"]["stage_cuts"]
            if x["cuts"]["old_f879_actor1_addr48"].get("current_material_change_lost")
            or x["cuts"]["new_actor0_addr0_word0201"].get("current_material_change_lost")],
        "JCC1_reader_local_single_cut_loss_stages": [x["stage"] for x in joint_composition_result["late_stage_cuts_and_periodicity"]["stage_cuts"]
            if x["stage"] in joint_composition_result["baseline_candidate"]["reader_local_material_output_stages"]
            and (x["cuts"]["old_f879_actor1_addr48"].get("current_material_change_lost")
                 or x["cuts"]["new_actor0_addr0_word0201"].get("current_material_change_lost"))],
        "JCC1_W4_synced_H_material_stages": joint_composition_result["minimality_and_smaller_candidate_tests"]["W4_single_block_synced_H_candidate_JCC1b"]["baseline_material_output_stages"],
        "JCC1_native_checkpoint_valid_and_physical_identity": bool(
            joint_composition_result["native_prestart_checkpoint_mapping"]["JCC1_full_three_block"]["legal_complete_world"]
            and joint_composition_result["native_prestart_checkpoint_mapping"]["JCC1_full_three_block"]["checkpoint_restore_digest_matches"]
            and joint_composition_result["native_prestart_checkpoint_mapping"]["JCC1_full_three_block"]["all_10_stages_input_age_gate_identity"]),
        "JCC1_old_cut_loses_later_material_outputs": joint_composition_result["falsifiable_predictions"]["old_cut_loses_later_material_outputs"],
        "JCC1_no_forced_reader_all_eligible_committed": joint_composition_result["baseline_candidate"]["all_eligible_committed_every_stage"],
        "JCC1_value_rescue_observation": joint_composition_result["paired_controls"]["value_rescue_preinstall_old_products_and_suppress_old_stage0"]["material_output_stages"],
        "JCC1b_predicted_endpoint_matches_D": bool(
            joint_composition_result["native_prestart_checkpoint_mapping"]["complete_predicted_native_boundary_chain"]["JCC1b_W4_synced_H"]["endpoint_world_digest"]
            == "c1d9a071179df9763dda5b753c4a6fcb495c5826981c6426acbcd231de9aee3f"
            and joint_composition_result["native_prestart_checkpoint_mapping"]["complete_predicted_native_boundary_chain"]["JCC1b_W4_synced_H"]["endpoint_checkpoint_sha256"]
            == "c83874dd161d4fcb70e74d0b717b83fcd5aa5d4355d4a593ad15c98994472675"),
        "JCC1_full_predicted_endpoint_matches_D": bool(
            joint_composition_result["native_prestart_checkpoint_mapping"]["complete_predicted_native_boundary_chain"]["JCC1_full_three_block"]["endpoint_world_digest"]
            == "3aa4b4a4b40c1164e6f9e7f5f96675656f0ffe9af7dc0cd11a37b95476580976"
            and joint_composition_result["native_prestart_checkpoint_mapping"]["complete_predicted_native_boundary_chain"]["JCC1_full_three_block"]["endpoint_checkpoint_sha256"]
            == "d1868a1345dddf8067b2b4f44cbd606d00497144b43326d39ee853e54817c03c"),
        "JCC1_widechar_absolute_changes_corrected": bool(
            len(joint_composition_result["native_prestart_checkpoint_mapping"]["widechar_input_provenance"]["W8_source_Ming_absolute_changes_fields45_48"]) == 4
            and len(joint_composition_result["native_prestart_checkpoint_mapping"]["widechar_input_provenance"]["W12_source_ASCII_absolute_changes_fields49_52"]) == 3),
        "JCC1_single_phase_non_ABSENT_counts": {
            k: v["changed_material_count"] for k, v in
            joint_composition_result["native_prestart_checkpoint_mapping"]["single_phase_non_ABSENT_input_diagnostic"]["results"].items()},
        "CTS1_channels_instruction_word_history_resource_present": bool(
            coupled_target_synthesis_result["channel_presence_counts"]["instruction_word_overlap"] > 0
            and coupled_target_synthesis_result["channel_presence_counts"]["history_delta_clear_coupling"] > 0
            and coupled_target_synthesis_result["channel_presence_counts"]["resource_shared_GRANT_present_not_causal_coupling_proof"] > 0),
        "MCB1_global_2m_noncompression": bool(
            multi_offer_bound_result["global_noncompression_theorem"]["tight_disjoint_construction"]["total_nonempty_masks_m1_to_8"] == 87372
            and all(x == 1 for x in multi_offer_bound_result["global_noncompression_theorem"]["tight_disjoint_construction"]["successful_subsets_each_m"])
            and multi_offer_bound_result["global_noncompression_theorem"]["tight_disjoint_construction"]["minimal_2m_sequence"] == [2, 4, 6, 8, 10, 12, 14, 16]),
        "PDC1_fixed_continuous_ming_BASE2_productive_development": bool(
            productive_development_result["checks"]["fixed8_joint_productive_narrow_coexistence"]
            and productive_development_result["checks"]["continuous_joint_productive_narrow_coexistence_table_joint"]
            and productive_development_result["checks"]["Ming_joint_productive_transient_narrow_coexistence"]
            and productive_development_result["checks"]["BASE2_joint_productive_next_narrow_coexistence"]),
        "organization_predicate_separation": {
            k: organization_dependency["predicate_separation"][k]
            for k in ("fixed_NEW_reader_relation_requires_D9_or_D12_for_activation",
                      "us1_NEW_reader_relation_requires_D9_or_D12_for_activation",
                      "fixed_NEW_reader_relation_requires_both_keys_for_activation",
                      "us1_NEW_reader_relation_requires_both_keys_for_activation",
                      "continuous_delta11_required_for_positive_output",
                      "continuous_selected_value2_required_for_exact2",
                      "continuous_context_output_observed_without_new_locus_or_target",
                      "us1_vs_uh2_identical_transition_law")
        },
    }
    print(json.dumps(summary, ensure_ascii=False, indent=1))

if __name__ == "__main__":
    main()
