#!/usr/bin/env python3
"""Bounded executable mathematical model for dependency formation/activation/
availability/preservation/resource-history predicates. Pure Python; no u1r
import/step; no machine transition."""
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = Path(__file__).resolve().parent / "bounded_mechanism_model.json"
M = 9

def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for c in iter(lambda: f.read(1 << 20), b""):
            h.update(c)
    return h.hexdigest()

def decode_word(w):
    op = 3 * w[0] + w[1]
    arg = 3 * w[2] + w[3]
    if op == 2:
        return {"op": op, "arg": arg, "kind": "WRITE", "available": True}
    if op in (0, 1, 4, 5, 6):
        return {"op": op, "arg": arg, "kind": {0: "ALLOC", 1: "READ", 4: "SEAL", 5: "HALT", 6: "LOAD"}[op], "available": True}
    if op == 3:
        return {"op": op, "arg": arg, "kind": ("NEXT0", "SET0", "ZERO0")[arg % 3], "available": True}
    return {"op": op, "arg": arg, "kind": "UNSUPPORTED", "available": False}

def state(word, delta_keys, history, base, credit, relations):
    return {"word": list(word), "delta_keys": set(delta_keys), "history": dict(history),
            "base": dict(base), "credit": credit, "relations": relations}

def available(s, window=(0, 1, 2, 3)):
    w = [s["word"][i] for i in window]
    return decode_word(w)["available"]

def relation_effective_reads(rel, ctx_window):
    reads = set(rel["reads"])
    if rel.get("material_write"):
        reads |= set(ctx_window)
    return reads

def activated(s, rel, ctx_window):
    return bool(rel["writes"] and (relation_effective_reads(rel, ctx_window) & s["delta_keys"]))

def formed(new_rel, before_rels, after_rels):
    return new_rel in after_rels and new_rel not in before_rels

def _rid(rel):
    return rel.get("id") if isinstance(rel, dict) else rel

def newly_activated_existing(rel, before_state, after_state, ctx_window):
    rid = _rid(rel)
    return (rid in before_state["relations"] and rid in after_state["relations"]
            and not activated(before_state, rel, ctx_window)
            and activated(after_state, rel, ctx_window))

def maintained_active_existing(rel, before_state, after_state, ctx_window):
    rid = _rid(rel)
    return (rid in before_state["relations"] and rid in after_state["relations"]
            and activated(before_state, rel, ctx_window)
            and activated(after_state, rel, ctx_window))

def material_preserved(key, before_state, after_state):
    return before_state["base"].get(key) == after_state["base"].get(key)

def functional_available(s, rel, ctx_window, hypothetical_delta):
    """Availability of rule/relation independent of current eligibility: can be
    activated if an appropriate delta returns."""
    s2 = dict(s); s2["delta_keys"] = set(hypothetical_delta)
    rid = rel.get("id") if isinstance(rel, dict) else rel
    return rid in s["relations"] and activated(s2, rel, ctx_window)

def state_value_at(s, key):
    return (s["base"].get(key), key in s["delta_keys"])

def productive_contribution(change_key, change_value, baseline_state, intervention_state,
                            next_rel, ctx_window, observable, intervention_changed_key=None,
                            intervention_changed_value=None):
    """Descriptive paired-intervention observable difference only. Attribution
    requires both matching intervention metadata AND an actual state difference
    at change_key; matching labels alone do not establish attribution."""
    if next_rel is None:
        return {"status": "OPEN", "reason": "no next relation/step archived for specified downstream question"}
    if intervention_changed_key != change_key or intervention_changed_value != change_value:
        return {"status": "OPEN/UNATTRIBUTED",
                "reason": "intervention metadata does not explicitly alter the claimed change_key/change_value; observable difference cannot be attributed to it"}
    if state_value_at(baseline_state, change_key) == state_value_at(intervention_state, change_key):
        return {"status": "OPEN/UNATTRIBUTED_STATE_DIFF_MISMATCH",
                "reason": "matching metadata labels but actual state at claimed change_key is unchanged between baseline/intervention; no attribution"}
    base_obs = observable(baseline_state, next_rel, ctx_window)
    int_obs = observable(intervention_state, next_rel, ctx_window)
    if base_obs == int_obs:
        return {"status": "OPEN/NOT_DISTINGUISHED",
                "baseline_observable": base_obs, "intervention_observable": int_obs,
                "reason": "paired intervention does not change specified observable; value change alone not proof"}
    return {"status": "DESCRIPTIVE_OBSERVABLE_DIFFERENCE_ONLY", "baseline_observable": base_obs,
            "intervention_observable": int_obs,
            "note": "Descriptive difference only; matching metadata plus state difference at key is necessary but not sufficient causal attribution; necessity vs redundant joint contribution/same-value maintenance require analysis."}

def main():
    # Counterexample 1: availability vs current activation (fixed endpoint word remains encoded).
    fixed_word = [0, 2, 0, 1]  # WRITE arg1
    rel_fixed = {"id": "fixed_actor0_addr0", "reads": {(0, 9), (0, 12)}, "writes": {(0, 15)},
                 "material_write": True}
    s_after_clear = state(fixed_word, delta_keys=set(), history={}, base={(0, 15): 2},
                          credit=12539, relations=[rel_fixed["id"]])
    s_with_delta = state(fixed_word, delta_keys={(0, 15)}, history={}, base={(0, 15): 2},
                         credit=12539, relations=[rel_fixed["id"]])
    ce_availability = {
        "word": fixed_word, "decode": decode_word(fixed_word),
        "available_after_clear": available(s_after_clear),
        "activated_after_clear": activated(s_after_clear, rel_fixed, {(0, 13), (0, 14), (0, 15), (0, 16)}),
        "functional_available_if_delta_returns": functional_available(
            s_after_clear, rel_fixed, {(0, 13), (0, 14), (0, 15), (0, 16)}, {(0, 15)}),
        "activated_with_delta": activated(s_with_delta, rel_fixed, {(0, 13), (0, 14), (0, 15), (0, 16)}),
        "lesson": "Rule availability is distinct from current activation; empty eligibility is not functional identity loss.",
    }
    assert ce_availability["available_after_clear"] and not ce_availability["activated_after_clear"]
    assert ce_availability["functional_available_if_delta_returns"] and ce_availability["activated_with_delta"]

    # Counterexample 2: material retention vs functional retention (endpoint product retained, delta cleared).
    s_before = state([2, 1, 2, 2], delta_keys={(0, 12)}, history={(0, 12): 0},
                     base={(0, 12): 2}, credit=12531, relations=["rel0"])
    s_after = state([2, 1, 2, 2], delta_keys=set(), history={(0, 12): 2},
                    base={(0, 12): 2}, credit=12531, relations=["rel0"])
    ce_retention = {
        "material_preserved": material_preserved((0, 12), s_before, s_after),
        "current_activation_after_clear": activated(s_after, {"reads": {(0, 12)}, "writes": {(0, 12)}, "material_write": True}, {(0, 9), (0, 10), (0, 11), (0, 12)}),
        "functional_available_if_delta_returns": functional_available(
            s_after, {"id": "rel0", "reads": {(0, 12)}, "writes": {(0, 12)}, "material_write": True},
            {(0, 9), (0, 10), (0, 11), (0, 12)}, {(0, 12)}),
        "lesson": "Material retention does not equal functional retention; availability can persist while current activation is empty.",
    }
    assert ce_retention["material_preserved"] and not ce_retention["current_activation_after_clear"]
    assert ce_retention["functional_available_if_delta_returns"]

    # Counterexample 3: new edge vs newly activated existing edge (fixed vs continuous).
    rel_existing = {"id": "existing", "reads": {(0, 11)}, "writes": {(0, 12)}, "material_write": True}
    rel_new = {"id": "new", "reads": {(0, 9), (0, 12)}, "writes": {(0, 15)}, "material_write": True}
    ctx = {(0, 9), (0, 10), (0, 11), (0, 12)}
    ce_edge = {
        "fixed_new_edge": formed("new", ["existing"], ["existing", "new"]),
        "fixed_newly_activated_existing": newly_activated_existing(
            rel_existing, state([0, 2, 0, 1], {(0, 9), (0, 12)}, {}, {}, 0, ["existing"]),
            state([0, 2, 0, 1], {(0, 9), (0, 12)}, {}, {}, 0, ["existing", "new"]), ctx),
        "continuous_new_edge": formed("existing", ["existing"], ["existing"]),
        "continuous_newly_activated_existing": newly_activated_existing(
            rel_existing, state([2, 1, 2, 2], set(), {}, {}, 0, ["existing"]),
            state([2, 1, 2, 2], {(0, 11)}, {}, {}, 0, ["existing"]), ctx),
        "lesson": "New edge and newly activated existing edge are distinct predicates; actor/address alone is not full relation identity.",
    }
    assert ce_edge["fixed_new_edge"] and not ce_edge["fixed_newly_activated_existing"]
    assert not ce_edge["continuous_new_edge"] and ce_edge["continuous_newly_activated_existing"]

    # Counterexample 4: productive contribution requires next relation; value change alone is not enough.
    def obs_activation_commit(state, rel, ctx_window):
        return (activated(state, rel, ctx_window),
                tuple(sorted(rel.get("writes", set()))) if activated(state, rel, ctx_window) else ())
    # A's previous false YES fixture: change_key (0,12), delta (0,15), rel reads (0,9),(0,12), ctx 13..16.
    # Activation is true via ctx (0,15) regardless of change_key; paired intervention does not use change_value;
    # no commit/outcome comparison. Mark NOT_DISTINGUISHED rather than YES.
    s_prev_baseline = s_with_delta
    s_prev_intervention = state([2, 1, 2, 2], delta_keys=set(), history={}, base={(0, 15): 2},
                                credit=12539, relations=[rel_fixed["id"]])
    ce_productive = {
        "no_next_relation": productive_contribution((0, 12), 2, s_after, s_after, None, ctx,
                                                     obs_activation_commit, (0, 12), 2),
        "previous_false_yes_fixture_rejected": productive_contribution(
            (0, 12), 2, s_prev_baseline, s_prev_intervention, rel_fixed,
            {(0, 13), (0, 14), (0, 15), (0, 16)}, obs_activation_commit, (0, 12), 2),
        "lesson": "Value change alone is not productive contribution; activation true via effective-read context does not prove change_key contribution; paired intervention must change specified observable. Same-value maintenance may be productive; no-next OPEN is only for the specified downstream question.",
    }
    ce_productive["arbitrary_intervention_regression"] = productive_contribution(
        (0, 12), 2, s_with_delta, s_prev_intervention, rel_fixed,
        {(0, 13), (0, 14), (0, 15), (0, 16)}, obs_activation_commit, (0, 15), 0)
    assert ce_productive["no_next_relation"]["status"] == "OPEN"
    assert ce_productive["arbitrary_intervention_regression"]["status"] == "OPEN/UNATTRIBUTED"
    assert ce_productive["previous_false_yes_fixture_rejected"]["status"] == "OPEN/UNATTRIBUTED_STATE_DIFF_MISMATCH"

    # Map existing witnesses without merging lineages.
    witnesses = [
        {"witness": "UH2 fixed S_uh2_rule_chain", "lineage": "UH2 fixed8 constructed seed",
         "new_edge": True, "maintained_active_existing": True, "newly_activated_existing": False,
         "selected_value": False, "value_change": True, "productive_contribution": "OPEN",
         "resource_history": {"compare_cost": 45, "composition_cost": 0, "charged_cost": 40709,
                              "cleared": [[0, 9], [0, 12]]}},
        {"witness": "UH2 continuous S_endogenous_cond_chain", "lineage": "UH2 continuous8 constructed seed",
         "new_edge": False, "maintained_active_existing": True, "newly_activated_existing": True,
         "selected_value": True, "value_change": True, "productive_contribution": "OPEN",
         "resource_history": {"compare_cost": 45, "composition_cost": 8, "charged_cost": 40717,
                              "cleared": [[0, 11]]}},
        {"witness": "UH2 widechar A/Ming", "lineage": "UH2 widechar6 constructed seed",
         "external_resource": True, "new_offered_vs_absent": True,
         "same_call_accepted": {"ABSENT": 0, "A": 3, "Ming": 2},
         "productive_contribution": "OPEN/no same-event subsequent consumption",
         "resource_history": {"charged_cost": {"ABSENT": 27352, "A": 29529, "Ming": 29523}}},
        {"witness": "D04 v0.3 E5 gate write/recovery", "lineage": "D04 v0.3 G14-J T3 separate lineage",
         "gate_write": {"tick": 106, "uid": 0, "address": 76, "old": 0, "new": 1},
         "recovery": "post_ttl PC11/FAULT1 -> post_gate PC0/FAULT0 -> post_ISA PC1",
         "productive_contribution": "OPEN/not proven later functional reuse",
         "resource_history": "not compared to UH2"},
        {"witness": "D04 v0.3 E5 TTL release", "lineage": "D04 v0.3 G14-J T3 separate lineage",
         "ttl_removal": {"tick": 64270, "uid": 1},
         "productive_contribution": "OPEN/not proven new allocation caused by release",
         "resource_history": "not compared to UH2"},
    ]

    result = {
        "schema": "u1r-uh2-bounded-mechanism-model-v4-aud585-589",
        "zero_machine_transitions": True,
        "sources": {"physics.py": sha(ROOT / "bases/U1-R/src/u1r/physics.py"),
                    "state.py": sha(ROOT / "bases/U1-R/src/u1r/state.py")},
        "shared_state": {
            "positions": "finite material/control positions; word window 4 trits",
            "state_fields": ["word", "delta_keys", "history", "base", "credit", "relations"],
            "dependency_relation": "effective reads = native reads union context window for material writes; activation iff writes nonempty and effective reads intersect delta",
            "resource_history_transition": "cost and cleared delta keys; history update; finite credit",
        },
        "predicates": {
            "available": "rule word decodes to supported op/arg",
            "formed": "new relation identity appears after content change",
            "activated": "existing relation eligible via effective reads intersect delta",
            "newly_activated_existing": "existing relation inactive before, active after",
            "maintained_active_existing": "existing relation active before and after",
            "material_preserved": "base value retained",
            "functional_available": "rule/relation can be activated if appropriate delta returns",
            "productive_contribution": "paired intervention with specified observable difference; activation true via context does not prove change_key contribution; OPEN if no next relation or no observable difference",
        },
        "rejected_previous_false_yes": "The earlier productive_contribution returned YES for change_key (0,12) because rel_fixed was activated via context (0,15) even without (0,12) in delta; change_value unused and no commit/outcome comparison. Now classified via paired intervention observable; rejection is not proof of no possible supply contribution.",
        "discriminating_counterexamples": {
            "availability_vs_activation": ce_availability,
            "material_vs_functional_retention": ce_retention,
            "new_edge_vs_newly_activated_existing": ce_edge,
            "value_change_vs_productive_contribution": ce_productive,
        },
        "mapped_witnesses_without_lineage_merge": witnesses,
        "conclusions": [
            "Bounded executable model separates availability, formation, activation, material preservation, functional availability and productive contribution.",
            "Existing witnesses map to distinct predicate profiles and lineages; no lineage merging or common Phi proof.",
            "No automatic new run, grid change, perpetual activation or target preinstallation; GAP13/U10/common Phi OPEN; 9b/10 not passed.",
        ],
        "boundaries": [
            "Pure mathematical bounded model; not u1r runtime, not native transition, not new machine capability.",
            "Witness mapping uses archived evidence; productive contribution remains OPEN where no next relation/consumption is archived.",
        ],
    }
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=1, sort_keys=True)
        f.write("\n")
    print(json.dumps({"out": str(OUT), "sha256": sha(OUT),
                      "availability": ce_availability,
                      "retention": ce_retention,
                      "edge": ce_edge,
                      "productive": ce_productive}, ensure_ascii=False, indent=1))

if __name__ == "__main__":
    main()
