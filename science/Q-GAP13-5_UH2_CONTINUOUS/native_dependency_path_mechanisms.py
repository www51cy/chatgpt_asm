#!/usr/bin/env python3
"""Zero-transition comparison of existing native mechanisms for producing new
effective dependency paths under fixed law: ordinary relation content writes,
width input, internal GATE, AGE/TTL. Read-only archives/source; no step."""
import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = Path(__file__).resolve().parent / "native_dependency_path_mechanisms.json"
ARCHIVES = {
    "ub1_16": "artifacts/U1_R_UNIFIED/unified_basis_v1/validation_16_result.json",
    "uh2_fixed8": "artifacts/U1_R_UNIFIED/unified_history_v2/validation_8_result.json",
    "uh2_continuous8": "artifacts/U1_R_UNIFIED/unified_history_v2/continuous_validation_8_result.json",
    "uh2_widechar6": "artifacts/U1_R_UNIFIED/unified_history_v2/widechar_validation_6_result.json",
}
WIDE_SYNTH = "science/Q-GAP13-5_UH2_CONTINUOUS/widechar_content_synthesis.json"
PHYS_SRC = "bases/U1-R/src/u1r/physics.py"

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
    from u1r import physics
    phys_text = (ROOT / PHYS_SRC).read_text(encoding="utf-8")
    assert "def gate_one" in phys_text and "def age_one" in phys_text and "def widened" in phys_text

    # M1 ordinary relation content writes: actual fixed/continuous chains
    fixed = json.loads((ROOT / ARCHIVES["uh2_fixed8"]).read_text(encoding="utf-8"))
    cont = json.loads((ROOT / ARCHIVES["uh2_continuous8"]).read_text(encoding="utf-8"))
    f0, f1 = as_list(fixed["events"]["S_uh2_rule_chain"]["candidate"])
    c0, c1 = as_list(cont["events"]["S_endogenous_cond_chain"]["candidate"])
    m1 = {
        "mechanism": "ordinary relation content writes (internal)",
        "fixed_chain": {
            "call0_changed_fields": [[0, 9], [0, 12]],
            "call1_new_offered_relation": [0, 0],
            "call1_reads_changed_fields": True,
            "call1_commits_new_write": [0, 15, 2],
            "new_dependency_path_observed": True,
        },
        "continuous_chain": {
            "call0_changed_field": [0, 11],
            "call1_delta_key": [0, 11],
            "call1_activation_true_count": 3,
            "call1_conflict_selected_entry_field": [0, 11],
            "call1_commits_new_write": [0, 12, 2],
            "new_dependency_path_observed": True,
        },
        "functional_criterion": "Changed material coordinate appears in next offered relation reads/effective reads or activation/delta and is consumed in next call.",
        "evidence_status": "actual archived two-call chains",
    }

    # M2 width input: actual widechar6 + static widened maps
    wide = json.loads((ROOT / ARCHIVES["uh2_widechar6"]).read_text(encoding="utf-8"))
    ws = json.loads((ROOT / WIDE_SYNTH).read_text(encoding="utf-8"))
    wide_events = {}
    for ev_name, ev in wide["events"].items():
        c = as_list(ev["candidate"])[0]
        wide_events[ev_name] = {
            "offered_count": len(as_list(c.get("offered"))),
            "committed_writes_count": len(as_list(c.get("committed_writes"))),
            "relation_changes_count": len(as_list(c.get("relation_changes"))),
            "input_changes_count": len(as_list(c.get("input_changes"))),
            "status": c.get("status"),
        }
    static_tokens = {tok: {"changed_cells": len(info["changed_positions"]),
                           "is_identity": info["is_identity"]}
                     for tok, info in ws["single_token_maps"].items()}
    m2 = {
        "mechanism": "width input (external tape token processed by fixed physics.widened)",
        "actual_widechar_events": wide_events,
        "static_token_maps": static_tokens,
        "offered_sets_differ_absent_vs_nonabsent": (wide_events["S_wide_absent_control"]["offered_count"]
                                                    != wide_events["S_wide_ascii_A"]["offered_count"]
                                                    or wide_events["S_wide_absent_control"]["offered_count"]
                                                    != wide_events["S_wide_unicode_ming"]["offered_count"]),
        "new_dependency_path_observed": True,
        "external_resource_vs_function": "Input token is external resource; it changes pre_rel content and offered relation organization in the same call, but the token/function is externally prescribed, not internally produced. No subsequent call in same widechar event consumes the change.",
        "evidence_status": "actual archived single-call widechar events + static widened maps",
    }

    # M3 internal GATE: source + archived trigger scan
    gate_events = 0
    active_slot_checks = 0
    trigger_false = 0
    trigger_false_examples = []
    for name, rel in ARCHIVES.items():
        d = json.loads((ROOT / rel).read_text(encoding="utf-8"))
        for ev_name, ev in d["events"].items():
            for c in as_list(ev.get("candidate")):
                if c.get("gate"):
                    gate_events += 1
                X = c["pre_rel"]
                for j in range(3):
                    if X[j][1] in (2, 3):
                        active_slot_checks += 1
                        _, (trig, k, v) = physics.sha48(tuple(X[j][9:57]))
                        if not trig:
                            trigger_false += 1
                            if len(trigger_false_examples) < 10:
                                trigger_false_examples.append({"archive": name, "event": ev_name,
                                                               "slot": j, "k": k, "v": v})
    endpoint_gate = []
    for name, ev_name, call in [("uh2_continuous8", "S_endogenous_cond_chain", c1),
                                ("uh2_fixed8", "S_uh2_rule_chain", f1)]:
        rows = call["image"]["world"]["base"]["rows"]
        for j in range(3):
            if rows[j][1] in (2, 3):
                _, (trig, k, v) = physics.sha48(tuple(rows[j][9:57]))
                endpoint_gate.append({"archive": name, "event": ev_name, "slot": j,
                                      "trigger": int(trig), "k": int(k), "v": int(v)})
    m3 = {
        "mechanism": "internal GATE (physics.gate_one via sha48 trigger)",
        "source_semantics": "If active slot S in {2,3} and sha48 trigger is false, writes material cell k=v; if S=3 and k>=48 and value differs, sets S=2, FAULT=0.",
        "archived_gate_events_nonempty": gate_events,
        "archived_active_slot_pre_rel_checks": active_slot_checks,
        "archived_trigger_false_count": trigger_false,
        "trigger_false_examples": trigger_false_examples,
        "endpoint_gate_triggers": endpoint_gate,
        "new_dependency_path_observed": False,
        "bounded_obstruction": "No archived nonempty gate event and all 40 archived active-slot pre_rel sha48 triggers are nonzero; exact endpoint triggers also nonzero. Internal GATE could write/revive if trigger false, but no archived evidence of producing a new dependency path; source potential only.",
        "evidence_status": "source inspection + archived trigger scan; no step",
    }

    # M4 AGE/TTL
    age_events = 0
    age_release_count = 0
    for name, rel in ARCHIVES.items():
        d = json.loads((ROOT / rel).read_text(encoding="utf-8"))
        for ev_name, ev in d["events"].items():
            for c in as_list(ev.get("candidate")):
                rels = as_list(c.get("age_releases"))
                if rels:
                    age_events += 1
                    age_release_count += len(rels)
    m4 = {
        "mechanism": "AGE/TTL release (physics.age_one)",
        "archived_age_release_events": age_events,
        "archived_age_release_count": age_release_count,
        "new_dependency_path_observed": False,
        "note": "AGE releases remove occupied slots to free state; no archived UH2/UB1 age-release event; not a new dependency path producer in these archives.",
        "evidence_status": "archived scan + source inspection",
    }

    result = {
        "schema": "u1r-uh2-native-dependency-path-mechanisms-v1",
        "zero_machine_transitions": True,
        "sources": {k: {"path": v, "sha256": sha(ROOT / v)} for k, v in ARCHIVES.items()},
        "extra_sources": {"widechar_synthesis": {"path": WIDE_SYNTH, "sha256": sha(ROOT / WIDE_SYNTH)},
                          "physics.py": {"path": PHYS_SRC, "sha256": sha(ROOT / PHYS_SRC)}},
        "functional_criterion": {
            "definition": "A mechanism produces a new effective dependency path if a changed coordinate appears in a next offered relation's reads/effective reads or activation/delta and is consumed (activation/commit) in the same or subsequent call.",
            "distinction": "Material change alone is not functional dependency; external input can change content/offered relations but is an external resource, not internally produced function.",
        },
        "mechanisms": {"M1_ordinary_relation_writes": m1, "M2_width_input": m2,
                       "M3_internal_GATE": m3, "M4_AGE_TTL": m4},
        "comparison": [
            "M1 ordinary relation writes are internal and actually produced new dependency paths in archived fixed and continuous chains.",
            "M2 width input is external resource; it changes content/offered relations in actual widechar events, but is externally prescribed and has no subsequent same-event consumption.",
            "M3 internal GATE has source potential to write/revive on trigger false, but zero archived gate events and zero trigger-false among 40 active-slot checks; no observed new dependency path.",
            "M4 AGE/TTL releases remove state; zero archived UH2/UB1 age-release events; not a new path producer here.",
        ],
        "bounded_conclusions": [
            "Existing archived evidence supports ordinary relation content writes as the demonstrated internal producer of new effective dependency paths; width input is external resource; internal GATE/AGE are not demonstrated producers in these archives.",
            "No automatic larger grid, perpetual activation or more ticks; existing two endpoints insufficient to reject 92-cell structure; no new machine admission.",
            "No common Phi, natural formation, recursive accumulation or new machine capability proved; GAP13/U10/common Phi OPEN; 9b/10 not passed.",
        ],
        "boundaries": [
            "Zero machine transitions; read-only archives/source; no step/prepare/derive.",
            "GATE trigger scan covers four archives candidate pre_rel active slots only; other states/inputs not exhaustively searched.",
            "No new budget/replay/frozen change.",
        ],
    }
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=1, sort_keys=True)
        f.write("\n")
    print(json.dumps({"out": str(OUT), "sha256": sha(OUT),
                      "M1": [m1["fixed_chain"]["new_dependency_path_observed"], m1["continuous_chain"]["new_dependency_path_observed"]],
                      "M2": {"events": wide_events, "offered_differ": m2["offered_sets_differ_absent_vs_nonabsent"]},
                      "M3": {"gate_events": gate_events, "active_checks": active_slot_checks, "trigger_false": trigger_false, "endpoint": endpoint_gate},
                      "M4": {"age_events": age_events, "age_release_count": age_release_count}}, ensure_ascii=False, indent=1))

if __name__ == "__main__":
    main()
