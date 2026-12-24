#!/usr/bin/env python3
"""Zero-transition preregistration for U1-R-US-1 (unified material-rule substrate).

No candidate or legacy transition is executed.  Seeds are constructed and
checkpoint-roundtripped only.  Static predictions are pure read-only snapshot
evaluations using frozen prepare/derive/cost/_compose_derived; no
step_us1/advance_us1/u1r.step/evolve_history/World._successor is called for
prediction.
"""
if not __debug__:
    raise RuntimeError("assertions required")
import hashlib
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[3]
SRC = ROOT / "bases/U1-R/src/u1r"
CANDIDATE = SRC / "unified_substrate_v1.py"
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
FILTER = [2, 1, 0, 0]
WRITE = [0, 2, 0, 1]
WRITE_CHILD = [0, 2, 0, 2]


def active_row(st, p0=0, r0=0, child=0, window0=None, window48=FILTER,
               epoch=1):
    r = [0] * 102
    r[st.E] = epoch
    r[st.S] = 2
    r[st.P0] = p0
    r[st.R0] = r0
    r[st.CHILD] = child
    r[st.BORN] = 0
    # All 23 aligned material windows initially unsupported FILTER (op=7).
    cells = []
    for _ in range(23):
        cells.extend(FILTER)
    cells[0:4] = window0 if window0 is not None else FILTER
    cells[48:52] = window48
    for i, v in enumerate(cells):
        r[st.M + i] = v
    return tuple(r)


def concat_rows(rows):
    return [list(r) for r in rows]


def seed_specs(st):
    specs = {}

    # Joint recombination: B writes A.cell0 2->0, C writes A.cell3 0->1.
    # Together they turn A window0 from unsupported [2,2,0,0] into WRITE [0,2,0,1].
    a = active_row(st, p0=6, r0=2, window0=[2, 2, 0, 0])
    b = active_row(st, p0=0, r0=0, child=st.handle(0, 1),
                   window0=FILTER, window48=WRITE_CHILD)
    c = active_row(st, p0=3, r0=1, child=st.handle(0, 1),
                   window0=FILTER, window48=WRITE_CHILD)
    rows = (a, b, c)
    hist = concat_rows(rows)
    hist[1][st.P0] = 1   # base 0 -> delta 1->0
    hist[2][st.P0] = 2   # base 3 -> delta 2->3
    specs["S_recombine_both"] = (rows, hist)

    # Only B contributes: A window0 becomes [0,2,0,0] (WRITE_CHILD with no child -> no rule).
    a = active_row(st, p0=6, r0=2, window0=[2, 2, 0, 0])
    b = active_row(st, p0=0, r0=0, child=st.handle(0, 1),
                   window0=FILTER, window48=WRITE_CHILD)
    c = active_row(st, p0=0, r0=0, child=st.handle(0, 1),
                   window0=FILTER, window48=FILTER)
    rows = (a, b, c)
    hist = concat_rows(rows)
    hist[1][st.P0] = 1
    specs["S_recombine_onlyB"] = (rows, hist)

    # Only C contributes: A window0 stays unsupported [2,2,0,1] (op8).
    a = active_row(st, p0=6, r0=2, window0=[2, 2, 0, 0])
    b = active_row(st, p0=0, r0=0, child=st.handle(0, 1),
                   window0=FILTER, window48=FILTER)
    c = active_row(st, p0=3, r0=1, child=st.handle(0, 1),
                   window0=FILTER, window48=WRITE_CHILD)
    rows = (a, b, c)
    hist = concat_rows(rows)
    hist[2][st.P0] = 2
    specs["S_recombine_onlyC"] = (rows, hist)

    # No-conflict compatibility control: ordinary program-window WRITE.
    a = active_row(st, p0=2, r0=2, window0=FILTER, window48=WRITE)
    rows = (a, st.free(0), st.free(0))
    hist = concat_rows(rows)
    hist[0][st.P0] = 1
    specs["S_no_conflict_control"] = (rows, hist)

    return specs


def preview_snapshot(st, tr, rel, profile, rows, hist_rows, tick, tape,
                     cursor, credit):
    """Pure frozen-law snapshot preview; no transition/step is executed."""
    base = st.World(profile, tuple(tuple(r) for r in rows), tick,
                    tuple(tape), cursor, credit)
    hw = st.HistoryWorld(base, tuple(tuple(r) for r in hist_rows))
    X, token, active, occ, after_input, releases, gates, rels, base_cost = tr.prepare(base, False)
    offered = tuple(sorted(rels, key=lambda r: (r.actor, r.address)))
    compare_cost = sum(1 + len(r.reads) for r in rels)
    delta = {(j, k): (h, x) for j in range(st.C)
             for k, (h, x) in enumerate(zip(hw.history[j], X[j])) if h != x}
    raw_total = base_cost + tr.FIXED_HISTORY_COST + compare_cost
    support = []
    eligible = []
    if raw_total > st.GRANT:
        requested = raw_total
        charged = base_cost + tr.FIXED_HISTORY_COST
        rows_out = X
        workflow = "CREDIT_REJECT"
        accepted = ()
        conflict = ()
    else:
        for r in rels:
            reads = {k for k, _ in r.reads} | {(r.actor, st.E)}
            keys = reads.intersection(delta)
            decision = bool(r.writes and keys)
            causes = tuple((key, *delta[key]) for key in sorted(keys))
            support.append((r.actor, r.address, causes, decision))
            if decision:
                eligible.append(r)
        rows_out, accepted, conflict, workflow = rel._compose_derived(X, eligible, tick)
        requested = raw_total
        charged = raw_total if workflow != "CREDIT_REJECT" else base_cost + tr.FIXED_HISTORY_COST
    changes = [[[j, k], int(x), int(y)]
               for j in range(st.C)
               for k, (x, y) in enumerate(zip(X[j], rows_out[j])) if x != y]
    def rb(r):
        return {"actor": int(r.actor), "address": int(r.address),
                "kind": r.kind,
                "reads": [[[int(k[0]), int(k[1])], int(v)] for k, v in r.reads],
                "writes": [[[int(k[0]), int(k[1])], int(v)] for k, v in r.writes],
                "decision": bool(r in eligible)}
    return {
        "tick": tick,
        "profile": profile,
        "status": workflow,
        "offered": [rb(r) for r in offered],
        "eligible_count": len(eligible),
        "accepted": [rb(r) for r in accepted],
        "conflict": [[int(k[0]), int(k[1])] for k in conflict],
        "activation": [[int(a), int(b), [[[int(k[0]), int(k[1])], int(h), int(x)]
                                          for k, h, x in causes], bool(dec)]
                       for a, b, causes, dec in support],
        "relation_changes": changes,
        "requested_cost": int(requested),
        "charged_cost": int(charged),
        "cost_components": {"base_cost": int(base_cost),
                            "history_fixed_cost": int(tr.FIXED_HISTORY_COST),
                            "compare_cost": int(compare_cost)},
        "rows_out": [list(r) for r in rows_out],
        "history_next": [list(r) for r in X],
        "credit_after": int(st.GRANT - charged),
    }


def main(outdir):
    out = pathlib.Path(outdir)
    out.mkdir(parents=True, exist_ok=True)
    for name, expected in FROZEN.items():
        actual = hashlib.sha256((SRC / name).read_bytes()).hexdigest()
        if actual != expected:
            raise SystemExit(("frozen SHA mismatch", name, actual, expected))
    for rel_path, expected in ROM.items():
        actual = hashlib.sha256((ROOT / rel_path).read_bytes()).hexdigest()
        if actual != expected:
            raise SystemExit(("ROM SHA mismatch", rel_path, actual, expected))
    csha = hashlib.sha256(CANDIDATE.read_bytes()).hexdigest()
    sys.path.insert(0, str(ROOT / "bases/U1-R/src"))
    from u1r import state as st
    from u1r import transition as tr
    from u1r import relations as rel
    from u1r import unified_substrate_v1 as us

    specs = seed_specs(st)
    seeds = {}
    for sid, (rows, hist) in specs.items():
        rows = tuple(tuple(r) for r in rows)
        hist = tuple(tuple(r) for r in hist)
        assert st.legal(rows, 0), (sid, "illegal rows")
        assert st.legal(hist, 0), (sid, "illegal history")
        cbase = st.World("unified", rows, 0, (st.ABSENT,) * 3, 0, 0)
        lhw = st.HistoryWorld(st.World("compat", rows, 0, (st.ABSENT,) * 3, 0, 0), hist)
        cw = us.US1World(st.HistoryWorld(cbase, hist))
        assert us.restore_us1(us.checkpoint_us1(cw)) == cw, sid
        seeds[sid] = {
            "seed_id": sid,
            "tick": 0, "tape": [st.ABSENT] * 3, "cursor": 0, "credit": 0,
            "rows": [list(r) for r in rows],
            "history_rows": [list(r) for r in hist],
            "candidate_profile": "unified",
            "legacy_profile": "compat",
            "candidate_world_digest": cw.digest(),
            "legacy_inner_digest": lhw.digest(),
            "candidate_checkpoint_roundtrip": True,
        }

    preds = {}
    chains = {}
    for sid, (rows, hist) in specs.items():
        rows = [list(r) for r in rows]
        hist = [list(r) for r in hist]
        preds[sid] = {
            "candidate": preview_snapshot(st, tr, rel, "unified", rows, hist,
                                           0, [st.ABSENT] * 3, 0, 0),
            "legacy": preview_snapshot(st, tr, rel, "compat", rows, hist,
                                       0, [st.ABSENT] * 3, 0, 0),
        }
        if sid.startswith("S_recombine"):
            chains[sid] = {}
            for arm, profile in (("candidate", "unified"), ("legacy", "compat")):
                p1 = preview_snapshot(st, tr, rel, profile, rows, hist, 0,
                                      [st.ABSENT] * 3, 0, 0)
                p2 = preview_snapshot(st, tr, rel, profile, p1["rows_out"],
                                      p1["history_next"], 1,
                                      [st.ABSENT] * 3, 1, p1["credit_after"])
                chains[sid][arm] = [p1, p2]

    # Hand-derived key outcome assertions.
    c1, c2 = chains["S_recombine_both"]["candidate"]
    l1, l2 = chains["S_recombine_both"]["legacy"]
    assert c1["relation_changes"] == [[[0, st.M], 2, 0], [[0, st.M + 3], 0, 1]]
    assert len(c1["accepted"]) == 2
    assert len(c2["offered"]) == 3
    assert c2["relation_changes"] == [[[0, st.M + 6], 0, 2]]
    assert len(c2["accepted"]) == 3
    assert l1["relation_changes"] == c1["relation_changes"]
    assert len(l1["accepted"]) == 2
    assert len(l2["offered"]) == 2
    assert l2["relation_changes"] == []
    assert len(l2["accepted"]) == 2
    assert c2["rows_out"][0][st.M + 6] == 2 and l2["rows_out"][0][st.M + 6] == 0
    for arm in ("candidate", "legacy"):
        b1, b2 = chains["S_recombine_onlyB"][arm]
        d1, d2 = chains["S_recombine_onlyC"][arm]
        assert b1["relation_changes"] == [[[0, st.M], 2, 0]]
        assert b2["relation_changes"] == []
        assert b2["rows_out"][0][st.M + 6] == 0
        assert d1["relation_changes"] == [[[0, st.M + 3], 0, 1]]
        assert d2["relation_changes"] == []
        assert d2["rows_out"][0][st.M + 6] == 0
    nc = preds["S_no_conflict_control"]
    assert nc["candidate"]["relation_changes"] == [[[0, st.M + 2], 0, 2]]
    assert nc["legacy"]["relation_changes"] == [[[0, st.M + 2], 0, 2]]
    assert nc["candidate"]["charged_cost"] > nc["legacy"]["charged_cost"]

    prereg = {
        "schema": "u1r-us1-unified-material-rule-substrate-prereg-v1",
        "candidate_id": us.CANDIDATE_ID,
        "law_name": us.LAW_NAME,
        "status": "CONSTRUCTED_NO_TRANSITION_EXECUTED_PENDING_INDEPENDENT_D_AND_USER",
        "candidate_source": {"path": "bases/U1-R/src/u1r/unified_substrate_v1.py",
                             "sha256": csha},
        "frozen_source_sha256": FROZEN,
        "fixed_rom_sha256": ROM,
        "law_spec": us.law_spec(),
        "candidate_checkpoint_schema": us.CANDIDATE_CHECKPOINT_SCHEMA,
        "current_u1r_step_unchanged": True,
        "zero_transition_method": ("Seeds constructed/checkpoint-roundtripped only; static "
                                   "predictions are pure read-only snapshot previews using "
                                   "frozen prepare/derive/cost/_compose_derived; no step_us1, "
                                   "advance_us1, u1r.step, evolve_history or World._successor "
                                   "was called during construction."),
        "candidate_transition_calls_executed": 0,
        "legacy_transition_calls_executed": 0,
        "natural_transition_calls_executed": 0,
        "experimental_arm_boundary": ("Candidate arm uses profile='unified' (all aligned material "
                                      "windows 0..88 as rule content); legacy arm uses frozen "
                                      "profile='compat' (program windows 48..88 only) on identical "
                                      "rows/history. Frozen u1r.step already supports unified; US-1 "
                                      "is a versioned protocol candidate promoting that substrate, "
                                      "not a claim of new host physics."),
        "seeds": seeds,
        "static_predictions": preds,
        "static_chain_predictions": chains,
        "fixed_budget_calls": 14,
        "budget_breakdown": "S_recombine_both 2 steps x2 arms=4; onlyB 2x2=4; onlyC 2x2=4; no_conflict 1x2=2; total14",
        "audit_boundaries": {
            "AUD-260": "UB-1 original assets untouched.",
            "AUD-261": "No claim reads∩delta is universal activation axiom; candidate event separates all reads from actual trigger causes and output writes; candidate uses frozen activation as selected mechanism for this protocol.",
            "AUD-262": "History compression judged by effective future behavior; frozen H'=X read-delta is a bounded memory, not preservation of all history.",
            "AUD-263": "Seeds cover material rule formation/recombination/reuse of written conditions and old compat control, not only independent table activation; retention/long-term growth and recursive accumulation remain open.",
            "AUD-264": "MAP update stays minimal; no node/edge changes.",
            "AUD-265": "Deliverable is executable candidate source + prereg + fixed gated runner, not another standalone contract.",
        },
        "pending": ["independent D pre-admission (independent identity required)",
                    "explicit user execution authorization",
                    "actual fixed 14-call execution"],
    }
    (out / "candidate_prereg.json").write_text(
        json.dumps(prereg, sort_keys=True, indent=2, ensure_ascii=False) + "\n")
    print(json.dumps({"candidate_sha256": csha,
                      "seeds": list(seeds),
                      "status": prereg["status"],
                      "transitions_executed": 0}, sort_keys=True))


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else str(ROOT / "artifacts/U1_R_UNIFIED/unified_substrate_v1"))
