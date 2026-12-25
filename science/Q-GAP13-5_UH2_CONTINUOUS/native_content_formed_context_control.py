#!/usr/bin/env python3
"""Zero-transition analysis: existing native relation content controls another
relation's context in archived continuous chain. Read-only archives; no step."""
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = Path(__file__).resolve().parent / "native_content_formed_context_control.json"
CONT = "artifacts/U1_R_UNIFIED/unified_history_v2/continuous_validation_8_result.json"
FIXED = "artifacts/U1_R_UNIFIED/unified_history_v2/validation_8_result.json"
M = 9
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
    cont = json.loads((ROOT / CONT).read_text(encoding="utf-8"))
    calls = as_list(cont["events"]["S_endogenous_cond_chain"]["candidate"])
    assert len(calls) == 2
    c0, c1 = calls
    X0, X1 = c0["pre_rel"], c1["pre_rel"]
    w0 = [int(w["value"]) for w in c0["committed_writes"] if w["field"] == [0, 11]]
    assert w0 == [2]
    pre11 = int(X0[0][M + 2])
    assert pre11 == 0
    assert int(X1[0][M + 2]) == 2
    # call1 conflict and table
    cc = as_list(c1["composed_conflicts_committed"])
    assert len(cc) == 1
    cc = cc[0]
    assert cc["field"] == [0, 12] and sorted(cc["values"]) == [1, 2]
    tw = cc["table_window"]
    assert tw == [0, 0]
    word = [int(v) for v in X1[0][M + tw[1]:M + tw[1] + 4]]
    idx = TABLE_INDEX[tuple(sorted(cc["values"]))]
    selected_field = [0, M + tw[1] + idx]
    assert selected_field == [0, 11]
    assert word == [2, 1, 2, 0] and word[idx] == 2 and cc["result"] == 2
    # activation/delta/clear/cost
    delta_keys = [[int(d[0][0]), int(d[0][1])] for d in c1["delta"]]
    assert delta_keys == [[0, 11]]
    act_true = []
    for a in c1["activation"]:
        if bool(a[3]):
            act_true.append({"actor": int(a[0]), "address": int(a[1]),
                             "keys": [[int(k[0][0]), int(k[0][1])] for k in a[2]]})
    assert len(act_true) == 3 and all(x["keys"] == [[0, 11]] for x in act_true)
    assert c1["latent_cleared"] == [[0, 11]]
    assert c1["cost_components"]["compare_cost"] == 45
    assert c1["cost_components"]["composition_cost"] == 8
    assert c1["charged_cost"] == 40717
    assert c0["after"] == c1["before"]
    assert not c0["input_changes"] and not c1["input_changes"]
    assert not c0["age_releases"] and not c1["age_releases"]
    assert not c0["gate"] and not c1["gate"]
    # mathematical table lookup intervention on field11 value
    lookup_table = []
    for v in (0, 1, 2):
        mod_word = list(word)
        mod_word[idx] = v
        lookup_table.append({"field11_value": v, "table_word": mod_word,
                             "selected_entry_value": mod_word[idx],
                             "conflict_result": mod_word[idx]})
    # fixed rule_chain formation control (existing native relation controls another relation's formation)
    fixed = json.loads((ROOT / FIXED).read_text(encoding="utf-8"))
    fc = as_list(fixed["events"]["S_uh2_rule_chain"]["candidate"])
    assert len(fc) == 2
    f0, f1 = fc
    fword0 = [int(v) for v in f0["pre_rel"][0][M:M + 4]]
    fword1 = [int(v) for v in f1["pre_rel"][0][M:M + 4]]
    assert fword0 == [2, 2, 0, 0] and fword1 == [0, 2, 0, 1]
    new_rel = [r for r in f1["offered"] if int(r["actor"]) == 0 and int(r["address"]) == 0]
    assert len(new_rel) == 1
    assert f0["after"] == f1["before"]
    f0_writes = {(int(w["field"][0]), int(w["field"][1])): int(w["value"]) for w in f0["committed_writes"]}
    assert f0_writes.get((0, 9)) == 0 and f0_writes.get((0, 12)) == 1
    f1_delta = {(int(d[0][0]), int(d[0][1])) for d in f1["delta"]}
    assert f1_delta == {(0, 9), (0, 12)}
    f1_act_true = [a for a in f1["activation"] if bool(a[3])]
    assert len(f1_act_true) == 3
    assert not f1["composed_conflicts_committed"]
    f1_writes = {(int(w["field"][0]), int(w["field"][1])): int(w["value"]) for w in f1["committed_writes"]}
    assert f1_writes.get((0, 15)) == 2
    assert f1["charged_cost"] == 40709
    # continuous negative control event (separate seed; changes C.R0, not isolated table-value intervention)
    neg_calls = as_list(cont["events"]["S_endogenous_no_table_write"]["candidate"])
    assert len(neg_calls) == 2
    n0, n1 = neg_calls
    n0_writes = {(int(w["field"][0]), int(w["field"][1])): int(w["value"]) for w in n0["committed_writes"]}
    assert n0_writes.get((0, 11)) == 0
    assert n1["delta"] == [] and all(not bool(a[3]) for a in n1["activation"])
    assert n1["committed_writes"] == []
    result = {
        "schema": "u1r-uh2-native-content-formed-context-control-v1",
        "zero_machine_transitions": True,
        "sources": {"continuous": {"path": CONT, "sha256": sha(ROOT / CONT)},
                    "fixed": {"path": FIXED, "sha256": sha(ROOT / FIXED)}},
        "continuous_chain": {
            "call0_changed_field": [0, 11], "call0_pre_value": pre11, "call0_written_value": 2,
            "call1_delta_keys": delta_keys,
            "call1_activation_true": act_true,
            "call1_cleared": c1["latent_cleared"],
            "call1_conflict": {"field": cc["field"], "values": cc["values"], "table_window": tw,
                               "table_word": word, "table_index": idx,
                               "selected_entry_field": selected_field,
                               "selected_entry_value": word[idx], "result": cc["result"]},
            "call1_committed_writes": c1["committed_writes"],
            "call1_compare_cost": c1["cost_components"]["compare_cost"],
            "call1_composition_cost": c1["cost_components"]["composition_cost"],
            "call1_charged_cost": c1["charged_cost"],
            "phase_checks": {"after_equals_before": c0["after"] == c1["before"],
                             "input_changes_empty": True, "age_releases_empty": True,
                             "gate_empty": True},
            "finding": "Existing native relation actor2 addr48 writes [0,11] 0->2 in call0; call1 history delta [0,11] activates all three offered relations, and conflict on [0,12] values{1,2} index2 reads context window0 table_word [2,1,2,0] whose selected entry field11 is exactly the call0-written value2, yielding result2 and committing [0,12] 0->2. No new primitive is needed for this archived content-formed context control.",
        },
        "mathematical_table_intervention": {
            "description": "Hold call1 pre_rel other fields fixed and vary field11 value; selected entry index2 is field11, so conditional table result equals field11 value. This is conditional on fixed offered/eligible set, not a whole-transition intervention.",
            "rows": lookup_table,
            "activation_note": "At value0 the sole delta [0,11] disappears; the actual separate negative-control event S_endogenous_no_table_write (first writes field11=0 same value, second delta empty/all inactive/no commits) confirms no activation, but that control changes C.R0 and is not an isolated table-value intervention. At value1 a different history remains but no actual execution exists; do not equate conditional table output with native result.",
            "scope_note": "Context content value is formed by call0; context addressing/index law is fixed. No evidence machine forms selector or relation type system.",
        },
        "continuous_negative_control": {
            "event": "S_endogenous_no_table_write", "separate_seed": True,
            "call0_write": [0, 11, 0], "call1_delta": [], "call1_activation_true_count": 0,
            "call1_committed_writes": [],
            "note": "Control changes C.R0 relative to positive seed; not isolated table-value intervention.",
        },
        "fixed_formation_control": {
            "call0_word_fields9_12": fword0, "call1_word_fields9_12": fword1,
            "new_offered_relation": {"actor": int(new_rel[0]["actor"]), "address": int(new_rel[0]["address"]),
                                     "kind": new_rel[0]["kind"],
                                     "writes": [[list(map(int, k[0])), int(k[1])] for k in new_rel[0]["writes"]]},
            "finding": "Existing native call0 writes fields9/12 changing rule word [2,2,0,0]->[0,2,0,1] (WRITE arg1); call1 newly offers relation (0,0) reading changed fields and writing [0,15]=2. Existing native relations control both relation formation and context table entry.",
            "checks": {"after_equals_before": True, "call0_writes_fields9_0_12_1": True,
                       "call1_delta_fields9_12": True, "three_active": True,
                       "no_conflict": True, "call1_commits_field15_2": True,
                       "charged_cost": 40709,
                       "distinct_trajectory_not_concatenated_with_continuous": True,
                       "field9_alone_note": "Field9 alone enables opcode WRITE arg0; both changed cells are not individually necessary for formation generally."},
        },
        "dependency_and_resource_closure": {
            "pre_eligibility_dependencies": "call1 offered material writes target [0,12] and [0,11]; UH2 effective reads include aligned target window0 fields9..12; delta [0,11] is in effective reads; activation true keys [0,11] for all three; cleared [0,11].",
            "resource": "compare45 + composition8 + base39776 + fixed612 + latent276 = 40717 charged <= GRANT53248; no CREDIT_REJECT in this archived call.",
            "scope": "Local archived two-call closure only; not full Q/legality/epoch/global resource closure.",
        },
        "bounded_conclusions": [
            "Existing native relations already provide an actual archived content-formed relation controlling another relation's context (continuous chain) and formation (fixed chain), with explicit pre-eligibility dependencies, activation/clear and local resource accounting.",
            "No third-call downstream consumption of [0,12] or [0,15] is archived; no recursive accumulation, common Phi, natural formation or new machine capability is proved.",
            "P/ECP-1 is not needed for this witness; no new primitive/candidate/run is authorized.",
        ],
        "boundaries": [
            "Zero machine transitions; read-only committed archive analysis; no step/prepare/derive.",
            "Mathematical table intervention varies archived snapshot field values; not executed machine intervention.",
            "GAP13/U10/common Phi OPEN; 9b/10 not passed; no budget/replay/frozen change.",
        ],
    }
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=1, sort_keys=True)
        f.write("\n")
    print(json.dumps({"out": str(OUT), "sha256": sha(OUT),
                      "continuous": result["continuous_chain"]["finding"],
                      "lookup_table": lookup_table,
                      "fixed": result["fixed_formation_control"]["finding"]}, ensure_ascii=False, indent=1))

if __name__ == "__main__":
    main()
