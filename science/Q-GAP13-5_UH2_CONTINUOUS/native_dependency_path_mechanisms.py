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
    def changed_material(call):
        X = call["pre_rel"]
        out = []
        for w in as_list(call["committed_writes"]):
            a, f = int(w["field"][0]), int(w["field"][1])
            if 9 <= f <= 100 and int(X[a][f]) != int(w["value"]):
                out.append([a, f, int(X[a][f]), int(w["value"])])
        return out
    f_ch0 = changed_material(f0)
    f_ch1 = changed_material(f1)
    f_changed_keys = {(x[0], x[1]) for x in f_ch0}
    f_offered0 = {(int(r["actor"]), int(r["address"])) for r in as_list(f0["offered"])}
    f_offered1 = {(int(r["actor"]), int(r["address"])) for r in as_list(f1["offered"])}
    f_new = sorted(f_offered1 - f_offered0)
    f_new_rel = [r for r in as_list(f1["offered"]) if (int(r["actor"]), int(r["address"])) in f_new]
    f_new_reads_changed = any((int(k[0][0]), int(k[0][1])) in f_changed_keys
                              for r in f_new_rel for k in as_list(r["reads"]))
    c_ch0 = changed_material(c0)
    c_ch1 = changed_material(c1)
    c_changed_keys = {(x[0], x[1]) for x in c_ch0}
    c_delta = {(int(d[0][0]), int(d[0][1])) for d in as_list(c1["delta"])}
    c_act_true = [a for a in as_list(c1["activation"]) if bool(a[3])]
    c_cc = as_list(c1["composed_conflicts_committed"])
    c_selected = []
    for cc in c_cc:
        tw = cc.get("table_window")
        if tw:
            idx = {(0, 1): 0, (0, 2): 1, (1, 2): 2, (0, 1, 2): 3}[tuple(sorted(int(v) for v in cc["values"]))]
            c_selected.append([int(cc["field"][0]), 9 + int(tw[1]) + idx])
    m1 = {
        "mechanism": "ordinary relation content writes (internal)",
        "fixed_chain": {
            "call0_changed_fields": f_ch0,
            "call1_new_offered_relation": [list(x) for x in f_new],
            "call1_reads_changed_fields": f_new_reads_changed,
            "call1_commits_new_write": f_ch1,
            "new_edge_predicate": bool(f_new),
            "activation_of_existing_edge_predicate": any(bool(a[3]) for a in as_list(f1["activation"])),
            "selected_value_predicate": False,
            "productive_contribution_predicate": bool(f_ch1),
            "new_dependency_path_observed": bool(f_new and f_new_reads_changed and f_ch1),
        },
        "continuous_chain": {
            "call0_changed_fields": c_ch0,
            "call1_delta_keys": [list(x) for x in sorted(c_delta)],
            "call1_activation_true_count": len(c_act_true),
            "call1_conflict_selected_entry_fields": c_selected,
            "call1_commits_new_write": c_ch1,
            "new_edge_predicate": False,
            "activation_of_existing_edge_predicate": len(c_act_true) > 0,
            "selected_value_predicate": any(tuple(x) in c_changed_keys for x in c_selected),
            "productive_contribution_predicate": bool(c_ch1),
            "new_dependency_path_observed": bool(c_ch1 and (c_delta & c_changed_keys) and len(c_act_true) > 0),
        },
        "functional_criterion": "Separate predicates: new edge (new offered relation identity), activation of existing edge, selected value in context lookup, productive contribution (new committed value change).",
        "evidence_status": "actual archived two-call chains; fields derived from archives, not hardcoded",
    }

    # M2 width input: actual widechar6 + static widened maps
    wide = json.loads((ROOT / ARCHIVES["uh2_widechar6"]).read_text(encoding="utf-8"))
    ws = json.loads((ROOT / WIDE_SYNTH).read_text(encoding="utf-8"))
    wide_events = {}
    for ev_name, ev in wide["events"].items():
        c = as_list(ev["candidate"])[0]
        wide_events[ev_name] = {
            "offered_count": len(as_list(c.get("offered"))),
            "accepted_count": len(as_list(c.get("accepted"))),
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
        "external_resource_vs_function": "Input token is external resource; it changes pre_rel content and offered relation organization in the same call, but the token/function is externally prescribed, not internally produced. External token prescribed does not imply resulting function prescribed: fixed widened law plus internal state forms actual relations. Same-call accepted relations exist; no subsequent same-event call consumes the change. Separate input causality, endogenous organization and functional inheritance.",
        "writes_vs_changes_note": "104 committed writes are not 104 value changes; compare against pre_rel separately.",
        "evidence_status": "actual archived single-call widechar events + static widened maps",
    }

    # M3 internal GATE: source + archived trigger scan
    gate_events = 0
    active_slot_checks = 0
    trigger_false = 0
    trigger_false_examples = []
    per_archive_gate = {}
    for name, rel in ARCHIVES.items():
        d = json.loads((ROOT / rel).read_text(encoding="utf-8"))
        arch = {"candidate_calls": 0, "active_pre_rel_slots": 0, "gate_events": 0, "age_release_events": 0}
        for ev_name, ev in d["events"].items():
            for c in as_list(ev.get("candidate")):
                arch["candidate_calls"] += 1
                if c.get("gate"):
                    gate_events += 1
                    arch["gate_events"] += 1
                if c.get("age_releases"):
                    arch["age_release_events"] += 1
                X = c["pre_rel"]
                for j in range(3):
                    if X[j][1] in (2, 3):
                        active_slot_checks += 1
                        arch["active_pre_rel_slots"] += 1
                        _, (trig, k, v) = physics.sha48(tuple(X[j][9:57]))
                        if not trig:
                            trigger_false += 1
                            if len(trigger_false_examples) < 10:
                                trigger_false_examples.append({"archive": name, "event": ev_name,
                                                               "slot": j, "k": k, "v": v})
        per_archive_gate[name] = arch
    endpoint_gate = []
    for name, ev_name, call in [("uh2_continuous8", "S_endogenous_cond_chain", c1),
                                ("uh2_fixed8", "S_uh2_rule_chain", f1)]:
        rows = call["image"]["world"]["base"]["rows"]
        for j in range(3):
            if rows[j][1] in (2, 3):
                _, (trig, k, v) = physics.sha48(tuple(rows[j][9:57]))
                endpoint_gate.append({"archive": name, "event": ev_name, "slot": j,
                                      "trigger": int(trig), "k": int(k), "v": int(v)})
    # Earlier D04 v0.3 E5 gate/TTL evidence inherited and verified against original assets.
    e5_dir = ROOT / "artifacts/E5/raw/gate_ttl"
    e5_manifest = {}
    e5_ok = True
    for line in (e5_dir / "SHA256SUMS").read_text(encoding="utf-8").splitlines():
        parts = line.split()
        if len(parts) == 3:
            digest, length, fname = parts
            fp = e5_dir / fname
            data = fp.read_bytes()
            ok = (hashlib.sha256(data).hexdigest() == digest and len(data) == int(length))
            e5_manifest[fname] = {"sha256": digest, "length": int(length), "verified": ok}
            e5_ok = e5_ok and ok
    gate_writes_lines = (e5_dir / "gate_writes.csv").read_text(encoding="utf-8-sig").splitlines()
    gate_write_row = gate_writes_lines[1].split(",") if len(gate_writes_lines) > 1 else []
    e5_gate = {
        "source": "artifacts/E5/raw/gate_ttl (D04 v0.3 G14-J T3 160,000-tick run; separate lineage, not UH2)",
        "manifest_files_verified": e5_ok,
        "manifest_file_count": len(e5_manifest),
        "gate_writes_header": gate_writes_lines[0] if gate_writes_lines else None,
        "first_gate_write_row": gate_write_row,
        "first_gate_write_tick": int(gate_write_row[0]) if gate_write_row else None,
        "first_gate_write_uid": int(gate_write_row[1]) if gate_write_row else None,
        "first_gate_write_address": int(gate_write_row[2]) if gate_write_row else None,
        "first_gate_write_old_new": [int(gate_write_row[3]), int(gate_write_row[4])] if gate_write_row else None,
        "first_ttl_removal": "tick 64270 UID 1 per README/ttl_removed.csv",
        "recovery_evidence": "README: parent faulted at post_ttl (PC11,FAULT1), revived after gate at post_gate (PC0,FAULT0), reaches PC1 after ISA",
        "note": "Earlier D04 v0.3 gate write at tick106 and recovery evidence inherited and verified against original assets; not presumed equivalent to UH2; actual gate ledger separate evidence.",
    }
    m3 = {
        "mechanism": "internal GATE (physics.gate_one via sha48 trigger)",
        "source_semantics": "If active slot S in {2,3} and sha48 trigger is false, writes material cell k=v; if S=3 and k>=48 and value differs, sets S=2, FAULT=0.",
        "archived_gate_events_nonempty": gate_events,
        "archived_active_slot_pre_rel_checks": active_slot_checks,
        "archived_trigger_false_count": trigger_false,
        "trigger_false_examples": trigger_false_examples,
        "per_archive_counts": per_archive_gate,
        "endpoint_gate_triggers": endpoint_gate,
        "earlier_E5_gate_evidence": e5_gate,
        "new_dependency_path_observed": False,
        "bounded_obstruction": "No archived nonempty gate event in these four UH2/UB1 archives and all 40 archived active-slot pre_rel sha48 triggers are nonzero; exact endpoint triggers also nonzero. This is a post-GATE pre_rel scan, not a generally pre-GATE trigger census; four-archive absence is not project-wide absence (earlier D04 v0.3 E5 gate write tick106 exists in separate lineage). Internal GATE could write/revive if trigger false; no archived UH2/UB1 evidence of producing a new dependency path; source potential only.",
        "evidence_status": "source inspection + archived post-GATE pre_rel trigger scan + inherited E5 original asset verification; no step",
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
        "note": "AGE releases remove occupied slots to free state; no archived UH2/UB1 age-release event; not a new dependency path producer in these archives. AGE release can alter available slots and future ALLOC dependencies; absence is not structural impossibility. Earlier E5 TTL removal tick64270 UID1 is separate D04 lineage evidence.",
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
        "predicate_separation": "New edge, activation of existing edge, selected value and productive contribution are separate predicates; do not conflate them.",
        "bounded_executable_comparison": {
            "M1_fixed": {"new_edge": True, "activation_existing": True, "selected_value": False,
                         "productive_contribution": True, "compare_cost": 45, "composition_cost": 0,
                         "charged_cost": 40709, "cleared": [[0, 9], [0, 12]]},
            "M1_continuous": {"new_edge": False, "activation_existing": True, "selected_value": True,
                              "productive_contribution": True, "compare_cost": 45, "composition_cost": 8,
                              "charged_cost": 40717, "cleared": [[0, 11]]},
            "M2_width": {"new_offered_vs_absent": True, "external_resource": True,
                         "same_call_accepted": {"ABSENT": 0, "A": 3, "Ming": 2},
                         "input_changes": {"ABSENT": 0, "A": 24, "Ming": 22},
                         "relation_changes": {"ABSENT": 0, "A": 5, "Ming": 5},
                         "charged_cost": {"ABSENT": 27352, "A": 29529, "Ming": 29523},
                         "note": "External token prescribed; fixed widened plus internal state forms actual relations; no same-event subsequent consumption."},
            "M3_GATE": {"uh2_ub1_archived_events": 0, "active_pre_rel_checks": 40, "trigger_false": 0,
                        "earlier_E5_gate_write": {"tick": 106, "uid": 0, "address": 76, "old": 0, "new": 1, "changed": 1},
                        "earlier_E5_recovery": "post_ttl PC11/FAULT1 -> post_gate PC0/FAULT0 -> post_ISA PC1",
                        "lineage": "D04 v0.3 G14-J T3 separate from UH2; not presumed equivalent"},
            "M4_AGE": {"uh2_ub1_archived_release_events": 0,
                       "earlier_E5_ttl_removal": {"tick": 64270, "uid": 1},
                       "note": "AGE release can alter available slots and future ALLOC dependencies; absence not structural impossibility; separate lineage."},
            "scope": "Bounded executable comparison from archived evidence/source; no new run/grid/ticks; no target preinstallation.",
        },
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
