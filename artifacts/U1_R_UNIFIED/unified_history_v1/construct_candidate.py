#!/usr/bin/env python3
"""Zero-transition preregistration for U1-R-UH-1 unified history/condition law."""
if not __debug__:
    raise RuntimeError("assertions required")
import hashlib
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[3]
SRC = ROOT / "bases/U1-R/src/u1r"
CANDIDATE = SRC / "unified_history_v1.py"
DEPS = {
    "unified_history_v1.py": None,
    "unified_basis_v1.py": "6d29d53d905734f4f379a0689808b459194c6fc67f24e670eddce5088fb8d63c",
    "combination_v1.py": "6b4306a8b3297bad335e204a4c8f136bee9ee592dd06345f3fd7b542bfcfec18",
}
FROZEN = {
    "__init__.py": "c359377aab7371acfc99ce37dd5cdca28d90ddfbf7d38600a543c7679633b686",
    "state.py": "aa20dec2b941997ad3fd67b4aa14b88fe9a32c3e08f2a459c3900dd8a221e1c9",
    "physics.py": "2814b5ae1523ec64feb053beef6c67d6b6bf9040f8ecdeda04dab9e5d999c1ca",
    "relations.py": "431f3f6e51f93496fbaab65633b286a5345ba695ee580feb408c70097df24eeb",
    "resources.py": "64ea91b41d8c6b044f673a1301c47c1e373817f52363d9bd6e211f550929ce59",
    "transition.py": "fde052e5802c4b6ae91d1b385fe8557b4ab693182412fafac5348d9cd0f28a05",
    "observe.py": "ff3adbdb87454ca6c39cc388e3f7b37060b46d4fd0b736d73531a17118d377f4",
}
ROM = {
    "artifacts/D09_I08_ORIGIN144/unified/candidate/D04_MICROPROGRAM_CONTRACT.json":
        "10c07c4bf98bc32165f97db5b9d0e94d84ef0ee5fcda4a402f4812da34a12d4d",
    "design/D04_SHA48_MICROPROGRAM.json":
        "bb536f149291990824f22defcac6333af5b151636073141d8ef1e3155037b27f",
}


def load_old_seed(rel, sid):
    p = json.loads((ROOT / rel).read_text())
    s = p["seeds"][sid]
    return s


def preview(st, tr, ub, clr, profile, rows, hist, tick, tape, cursor, credit):
    base = st.World(profile, tuple(tuple(r) for r in rows), tick, tuple(tape), cursor, credit)
    hw = st.HistoryWorld(base, tuple(tuple(r) for r in hist))
    X, token, active, occ, after_input, releases, gates, rels, base_cost = tr.prepare(base, False)
    offered = tuple(sorted(rels, key=lambda r: (r.actor, r.address)))
    compare_cost = sum(1 + len(r.reads) for r in rels)
    delta_map = ub._delta_dict(hw.history, X)
    raw_total = base_cost + tr.FIXED_HISTORY_COST + compare_cost + clr.LATENT_RETENTION_COST
    support = []
    eligible = []
    composed_a = []
    composed_c = []
    lookups = []
    cwrites = []
    realization = []
    if raw_total > st.GRANT:
        requested = raw_total
        charged = base_cost + tr.FIXED_HISTORY_COST + clr.LATENT_RETENTION_COST
        rows_out = X
        status = "CREDIT_REJECT"
        attempted = ()
        committed = ()
        conflict = []
        comp_cost = 0
        compare_charged = False
        comp_charged = 0
        rejected = ()
    else:
        for r in rels:
            reads = {k for k, _ in r.reads} | {(r.actor, st.E)}
            keys = reads.intersection(delta_map)
            decision = bool(r.writes and keys)
            causes = tuple((key, *delta_map[key]) for key in sorted(keys))
            support.append((r.actor, r.address, causes, decision))
            if decision:
                eligible.append(r)
        (_, nonmat, nontern, invalid, rejected, participating, pvalues,
         material_conflicts, lookups, comp_cost) = ub._prepare_composition(X, eligible)
        conflict_keys = sorted(set(nonmat) | set(nontern) | set(invalid))
        requested = raw_total + comp_cost
        if requested > st.GRANT:
            charged = base_cost + tr.FIXED_HISTORY_COST + clr.LATENT_RETENTION_COST
            rows_out = X
            status = "CREDIT_REJECT"
            attempted = participating
            committed = ()
            compare_charged = False
            comp_charged = 0
        else:
            charged = requested
            compare_charged = True
            comp_charged = comp_cost
            (rows_out, attempted, committed, composed_a, composed_c,
             lookups, cwrites, realization, status) = ub._compose_ub1(
                X, participating, pvalues, material_conflicts, tuple(lookups), tick)
        conflict = conflict_keys
    cleared = frozenset()
    if status == "COMMIT":
        cleared = frozenset(
            {key for r in committed for key, _ in r.reads if key in delta_map} |
            {(r.actor, st.E) for r in committed if (r.actor, st.E) in delta_map})
    h_new, retained = clr._latent_history(hw.history, X, delta_map, cleared)
    changes = [[[j, k], int(x), int(y)] for j in range(st.C)
               for k, (x, y) in enumerate(zip(X[j], rows_out[j])) if x != y]
    def rb(r):
        return {"actor": int(r.actor), "address": int(r.address), "kind": r.kind,
                "reads": [[[int(k[0]), int(k[1])], int(v)] for k, v in r.reads],
                "writes": [[[int(k[0]), int(k[1])], int(v)] for k, v in r.writes]}
    return {
        "status": status,
        "offered": [rb(r) for r in offered],
        "activation": [[int(a), int(b), [[[int(k[0]), int(k[1])], int(h), int(x)]
                                          for k, h, x in cs], bool(d)]
                       for a, b, cs, d in support],
        "attempted_count": len(attempted),
        "committed_count": len(committed),
        "accepted": [rb(r) for r in sorted(committed, key=lambda r: (r.actor, r.address))],
        "conflict": [[int(k[0]), int(k[1])] for k in conflict],
        "composed_attempted": [dict(x) for x in composed_a],
        "composed_committed": [dict(x) for x in composed_c],
        "table_lookups": [dict(x) for x in lookups],
        "committed_writes": [{"field": [int(k[0]), int(k[1])], "value": int(v)} for k, v in cwrites],
        "raw_realization": [dict(x) for x in realization],
        "latent_cleared": [[int(k[0]), int(k[1])] for k in sorted(cleared)],
        "latent_retained": [[int(k[0]), int(k[1])] for k in retained],
        "relation_changes": changes,
        "requested_cost": int(requested),
        "charged_cost": int(charged),
        "cost_components": {
            "base_cost": int(base_cost),
            "history_fixed_cost": int(tr.FIXED_HISTORY_COST),
            "compare_cost": int(compare_cost if compare_charged else 0),
            "latent_retention_cost": int(clr.LATENT_RETENTION_COST),
            "composition_cost": int(comp_charged),
        },
        "tokens_out": {"rows": [list(r) for r in rows_out],
                       "history": [list(r) for r in h_new]},
        "credit_after": int(st.GRANT - charged),
    }


def main(outdir):
    out = pathlib.Path(outdir)
    out.mkdir(parents=True, exist_ok=True)
    for name, expected in FROZEN.items():
        a = hashlib.sha256((SRC / name).read_bytes()).hexdigest()
        if a != expected:
            raise SystemExit(("frozen mismatch", name, a))
    for name, expected in DEPS.items():
        if expected is None:
            continue
        a = hashlib.sha256((SRC / name).read_bytes()).hexdigest()
        if a != expected:
            raise SystemExit(("dependency mismatch", name, a))
    for rel, expected in ROM.items():
        a = hashlib.sha256((ROOT / rel).read_bytes()).hexdigest()
        if a != expected:
            raise SystemExit(("ROM mismatch", rel, a))
    csha = hashlib.sha256(CANDIDATE.read_bytes()).hexdigest()
    sys.path.insert(0, str(ROOT / "bases/U1-R/src"))
    from u1r import state as st
    from u1r import transition as tr
    from u1r import unified_basis_v1 as ub
    from u1r import combination_v1 as clr
    from u1r import unified_history_v1 as uh

    raw = {
        "S_uh_latent": (load_old_seed("artifacts/U1_R_UNIFIED/latent_history_combination_v1/exact_validation_prereg.json", "S_latent_filler"), 1),
        "S_uh_table_chain": (load_old_seed("artifacts/U1_R_UNIFIED/unified_basis_v1/candidate_prereg.json", "S_table_update_chain"), 2),
        "S_uh_rule_chain": (load_old_seed("artifacts/U1_R_UNIFIED/unified_substrate_v1/candidate_prereg.json", "S_recombine_both"), 2),
    }
    seeds = {}
    preds = {}
    for sid, (old, steps) in raw.items():
        rows = [list(r) for r in old["rows"]]
        hist = [list(r) for r in old["history_rows"]]
        profile = old.get("profile", old.get("candidate_profile", "compat"))
        tick = int(old.get("tick", 0))
        tape = [int(x) for x in old.get("tape", [st.ABSENT] * 3)]
        cursor = int(old.get("cursor", 0))
        credit = 0
        base = st.World(profile, tuple(tuple(r) for r in rows), tick, tuple(tape), cursor, credit)
        hw = st.HistoryWorld(base, tuple(tuple(r) for r in hist))
        cw = uh.UH1World(hw)
        assert st.legal(tuple(tuple(r) for r in rows), tick)
        assert st.legal(tuple(tuple(r) for r in hist), tick)
        assert uh.restore_uh1(uh.checkpoint_uh1(cw)) == cw, sid
        seeds[sid] = {
            "seed_id": sid, "profile": profile, "tick": tick, "cursor": cursor,
            "credit": credit, "tape": tape, "rows": rows, "history_rows": hist,
            "candidate_world_digest": cw.digest(),
            "legacy_inner_digest": hw.digest(),
            "checkpoint_roundtrip": True, "planned_steps": steps,
            "source_seed": sid if sid == "S_uh_latent" else (
                "S_latent_filler" if sid == "S_uh_latent" else sid),
        }
        cur_rows, cur_hist, cur_tick, cur_cur, cur_credit = rows, hist, tick, cursor, credit
        preds[sid] = []
        for i in range(steps):
            p = preview(st, tr, ub, clr, profile, cur_rows, cur_hist,
                        cur_tick, tape, cur_cur, cur_credit)
            preds[sid].append(p)
            cur_rows = p["tokens_out"]["rows"]
            cur_hist = p["tokens_out"]["history"]
            cur_tick += 1
            cur_cur += 1
            cur_credit = p["credit_after"]

    assert preds["S_uh_latent"][0]["committed_count"] == 0
    assert preds["S_uh_latent"][0]["latent_retained"] != []
    assert preds["S_uh_latent"][0]["relation_changes"] == []
    t1, t2 = preds["S_uh_table_chain"]
    assert t1["composed_committed"], "table conflict composition expected step1"
    assert any(c["field"] == [0, 10] for c in t1["composed_committed"])
    assert t1["relation_changes"]
    assert t2["composed_committed"], "step2 composition expected after table update"
    r1, r2 = preds["S_uh_rule_chain"]
    assert r1["relation_changes"] and len(r1["accepted"]) == 2
    assert len(r2["offered"]) >= 3
    assert any(o["actor"] == 0 and o["address"] == 0 and o["kind"] == "WRITE"
               for o in r2["offered"])
    assert r2["relation_changes"]

    prereg = {
        "schema": "u1r-uh1-unified-history-material-table-prereg-v1",
        "candidate_id": uh.CANDIDATE_ID,
        "law_name": uh.LAW_NAME,
        "status": "CONSTRUCTED_NO_TRANSITION_EXECUTED_PENDING_INDEPENDENT_D_AND_USER",
        "candidate_source": {"path": "bases/U1-R/src/u1r/unified_history_v1.py",
                             "sha256": csha, "deps": DEPS},
        "frozen_source_sha256": FROZEN,
        "fixed_rom_sha256": ROM,
        "law_spec": uh.law_spec(),
        "candidate_checkpoint_schema": uh.CANDIDATE_CHECKPOINT_SCHEMA,
        "current_u1r_step_unchanged": True,
        "zero_transition_method": "construct seeds/checkpoint only; pure preview with frozen prepare + existing pure helpers; no step_uh1/advance_uh1 called",
        "candidate_transition_calls_executed": 0,
        "natural_transition_calls_executed": 0,
        "seeds": seeds,
        "static_predictions": preds,
        "fixed_budget_calls": sum(s["planned_steps"] for s in seeds.values()),
        "budget_breakdown": "S_uh_latent 1 + S_uh_table_chain 2 + S_uh_rule_chain 2 = 5",
        "audit_boundaries": {
            "AUD-306": "Finite state space Q retained; test asks whether new rule structures in Q\\R0 can form from material writes (US1 seed) while preserving history/table behaviors.",
            "AUD-307": "Integration candidate, not merely rule assembly: latent history retention, material-table composition and uniform material rules in one U1-R state law; does not narrow to one local question.",
            "AUD-308": "No new state schema/slot axioms; inherits canonical 3x102 rows and existing derive physically, explores combined effects rather than pre-fixing rule-slot structures.",
            "AUD-297": "Unlike UR-1 nested-token release, UH-1 uses existing unified material windows so new rule word is formed by ordinary writes of content cells; no preloaded complete rule target word.",
        },
        "pending": ["independent D pre-admission", "explicit user authorization",
                    "fixed 5-call execution and post-run audit"],
    }
    (out / "candidate_prereg.json").write_text(
        json.dumps(prereg, sort_keys=True, indent=2, ensure_ascii=False) + "\n")
    print(json.dumps({"candidate_sha256": csha, "seeds": list(seeds),
                      "budget": prereg["fixed_budget_calls"], "transitions_executed": 0}, sort_keys=True))


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else str(ROOT / "artifacts/U1_R_UNIFIED/unified_history_v1"))
