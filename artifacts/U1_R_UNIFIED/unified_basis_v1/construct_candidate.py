#!/usr/bin/env python3
"""Zero-transition preregistration for U1-R-UB-1 (material-defined window composition).

No candidate or legacy transition is executed.  Seeds are constructed and
checkpoint-roundtripped only.  Static predictions are pure read-only snapshot
evaluations using frozen prepare/derive and the pure candidate composition
helpers; no step_*/evolve_history/World successor or credit history update is
called for prediction.
"""
if not __debug__:
    raise RuntimeError("assertions required")
import hashlib
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[3]
SRC = ROOT / "bases/U1-R/src/u1r"
CANDIDATE = SRC / "unified_basis_v1.py"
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
READ = [0, 1, 0, 0]
LOAD1 = [2, 0, 0, 1]


def row(st, p0=0, r0=0, window48=FILTER, content=None, child=0,
        window52=None, window60=None, born=0, epoch=1, status=2, parent=0):
    r = [0] * 102
    r[st.E] = epoch
    r[st.S] = status
    r[st.PARENT] = parent
    r[st.CHILD] = child
    r[st.BORN] = born
    r[st.P0] = p0
    r[st.R0] = r0
    cells = list(content) if content is not None else [0] * 48
    assert len(cells) == 48
    for _ in range(11):
        cells.extend(FILTER)
    cells[48:52] = window48
    if window52 is not None:
        cells[52:56] = window52
    if window60 is not None:
        cells[60:64] = window60
    for i, v in enumerate(cells):
        r[st.M + i] = v
    return tuple(r)


def concat_rows(rows):
    return [list(r) for r in rows]


def seed_specs(st):
    specs = {}

    # 1. Table slot 0 = 2 resolves {0,1} -> 2 (a value proposed by neither writer).
    a = row(st, p0=1, r0=0, window48=WRITE, content=[2] + [0] * 47)
    b = row(st, p0=1, r0=1, window48=WRITE_CHILD,
            content=[0] * 48, child=st.handle(0, 1))
    rows = (a, b, st.free(0))
    hist = concat_rows(rows)
    hist[0][st.P0] = 0
    hist[1][st.P0] = 0
    specs["S_table_new_value"] = ("compat", rows, hist)

    # 2. Same conflict {0,1}, but table slot 0 = 1 -> result 1.
    a = row(st, p0=1, r0=0, window48=WRITE, content=[1, 2] + [0] * 46)
    b = row(st, p0=1, r0=1, window48=WRITE_CHILD,
            content=[0] * 48, child=st.handle(0, 1))
    rows = (a, b, st.free(0))
    hist = concat_rows(rows)
    hist[0][st.P0] = 0
    hist[1][st.P0] = 0
    specs["S_table_control_slot1"] = ("compat", rows, hist)

    # 3. Conflict {0,2} uses table index 1 in the target's aligned window (base 4).
    a_content = [0] * 48
    a_content[5] = 1
    a = row(st, p0=4, r0=0, window48=WRITE, content=a_content)
    b = row(st, p0=4, r0=2, window48=WRITE_CHILD,
            content=[0] * 48, child=st.handle(0, 1))
    rows = (a, b, st.free(0))
    hist = concat_rows(rows)
    hist[0][st.P0] = 0
    hist[1][st.P0] = 0
    specs["S_table_set02_index1"] = ("compat", rows, hist)

    # 4. No-conflict compatibility control: ordinary single WRITE.
    a = row(st, p0=1, r0=2, window48=WRITE, content=[0] * 48)
    rows = (a, st.free(0), st.free(0))
    hist = concat_rows(rows)
    hist[0][st.P0] = 0
    specs["S_no_conflict_control"] = ("compat", rows, hist)

    # 5. Non-material conflict on R0: READ writes 2, LOAD writes 0 -> reject both.
    a = row(st, p0=0, r0=0, window48=READ,
            content=[2, 0] + [0] * 46, window52=LOAD1)
    rows = (a, st.free(0), st.free(0))
    hist = concat_rows(rows)
    hist[0][st.P0] = 1
    hist[0][st.M + 1] = 1
    specs["S_nonmaterial_conflict_control"] = ("compat", rows, hist)

    # 6. Unified profile: content window 0 itself encodes a WRITE relation.
    content = []
    for _ in range(12):
        content.extend(FILTER)
    content[0:4] = WRITE
    a = row(st, p0=6, r0=2, window48=FILTER, content=content)
    rows = (a, st.free(0), st.free(0))
    hist = concat_rows(rows)
    hist[0][st.P0] = 0
    specs["S_unified_content_rule"] = ("unified", rows, hist)

    # 7. Two-step chain: C writes table cell A.cell0 1->2 while A/B conflict on
    # A.cell1; step1 table result=1, step2 changed table result=2.
    a = row(st, p0=1, r0=0, window48=WRITE, content=[1] + [0] * 47)
    b = row(st, p0=1, r0=1, window48=WRITE_CHILD,
            content=[0] * 48, child=st.handle(0, 1))
    c = row(st, p0=0, r0=2, window48=WRITE_CHILD,
            content=[0] * 48, child=st.handle(0, 1))
    rows = (a, b, c)
    hist = concat_rows(rows)
    hist[0][st.P0] = 0
    hist[1][st.P0] = 0
    hist[2][st.P0] = 1
    specs["S_table_update_chain"] = ("compat", rows, hist)

    return specs


def _rel_brief(r):
    return {"actor": int(r.actor), "address": int(r.address),
            "kind": r.kind, "writes": [[int(k[0]), int(k[1]), int(v)]
                                        for k, v in r.writes]}


def preview_snapshot(st, tr, rel, ub, profile, rows, hist_rows, tick,
                     tape, cursor, credit, arm):
    """Pure single-snapshot static prediction; no transition/step is executed."""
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
    composed_attempted = []
    composed_committed = []
    table_lookups = []
    committed_writes = []
    nonmat = []
    nonternary = []
    invalid_table = []
    attempted_count = 0
    committed_count = 0
    if arm == "candidate":
        if raw_total > st.GRANT:
            requested = raw_total
            charged = base_cost + tr.FIXED_HISTORY_COST
            rows_out = X
            status = "CREDIT_REJECT"
            conflict = []
            compare_charged = False
            comp_charged = 0
        else:
            for r in rels:
                reads = {k for k, _ in r.reads} | {(r.actor, st.E)}
                keys = reads.intersection(delta)
                decision = bool(r.writes and keys)
                causes = tuple((key, *delta[key]) for key in sorted(keys))
                support.append((r.actor, r.address, causes, decision))
                if decision:
                    eligible.append(r)
            (_, nonmat, nonternary, invalid_table, rejected, participating,
             pvalues, material_conflicts, table_lookups, composition_cost
             ) = ub._prepare_composition(X, eligible)
            conflict = sorted(set(nonmat) | set(nonternary) | set(invalid_table))
            requested = raw_total + composition_cost
            if requested > st.GRANT:
                charged = base_cost + tr.FIXED_HISTORY_COST
                rows_out = X
                status = "CREDIT_REJECT"
                compare_charged = False
                comp_charged = 0
                attempted_count = len(participating)
                committed_count = 0
            else:
                charged = requested
                compare_charged = True
                comp_charged = composition_cost
                (rows_out, attempted_participating, committed_participating,
                 composed_attempted, composed_committed, table_lookups,
                 committed_writes, realization, status) = ub._compose_ub1(
                    X, participating, pvalues, material_conflicts,
                    tuple(table_lookups), tick)
                attempted_count = len(attempted_participating)
                committed_count = len(committed_participating)
    else:
        if raw_total > st.GRANT:
            requested = raw_total
            charged = base_cost + tr.FIXED_HISTORY_COST
            rows_out = X
            status = "CREDIT_REJECT"
            conflict = []
            compare_charged = False
            comp_charged = 0
        else:
            for r in rels:
                reads = {k for k, _ in r.reads} | {(r.actor, st.E)}
                keys = reads.intersection(delta)
                decision = bool(r.writes and keys)
                causes = tuple((key, *delta[key]) for key in sorted(keys))
                support.append((r.actor, r.address, causes, decision))
                if decision:
                    eligible.append(r)
            rows_out, accepted, conflict, status = rel._compose_derived(X, eligible, tick)
            requested = raw_total
            charged = raw_total
            compare_charged = True
            comp_charged = 0
            attempted_count = committed_count = len(accepted)
    changes = [[[j, k], int(x), int(y)]
               for j in range(st.C)
               for k, (x, y) in enumerate(zip(X[j], rows_out[j])) if x != y]
    return {
        "tick": tick,
        "profile": profile,
        "arm": arm,
        "status": status,
        "offered": [_rel_brief(r) for r in offered],
        "eligible_count": len(eligible),
        "attempted_participating_count": int(attempted_count),
        "committed_participating_count": int(committed_count),
        "conflict": [[int(k[0]), int(k[1])] for k in conflict],
        "nonmaterial_conflict": [[int(k[0]), int(k[1])] for k in nonmat],
        "nonternary_material_conflict": [[int(k[0]), int(k[1])] for k in nonternary],
        "invalid_table_conflict": [[int(k[0]), int(k[1])] for k in invalid_table],
        "composed_attempted": [dict(x) for x in composed_attempted],
        "composed_committed": [dict(x) for x in composed_committed],
        "table_lookups": [dict(x) for x in table_lookups],
        "committed_writes": [{"field": [int(k[0]), int(k[1])], "value": int(v)}
                             for k, v in committed_writes],
        "relation_changes": changes,
        "requested_cost": int(requested),
        "charged_cost": int(charged),
        "cost_components": {
            "base_cost": int(base_cost),
            "history_fixed_cost": int(tr.FIXED_HISTORY_COST),
            "compare_cost": int(compare_cost),
            "composition_cost": int(comp_charged),
            "compare_charged": bool(compare_charged),
        },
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
    from u1r import unified_basis_v1 as ub

    specs = seed_specs(st)
    seeds = {}
    for sid, (profile, rows, hist) in specs.items():
        rows = tuple(tuple(r) for r in rows)
        hist = tuple(tuple(r) for r in hist)
        assert st.legal(rows, 0), (sid, "illegal rows")
        assert st.legal(hist, 0), (sid, "illegal history")
        base = st.World(profile, rows, 0, (st.ABSENT,) * 3, 0, 0)
        hw = st.HistoryWorld(base, hist)
        cw = ub.UB1World(hw)
        assert ub.restore_ub1(ub.checkpoint_ub1(cw)) == cw, sid
        seeds[sid] = {
            "seed_id": sid,
            "profile": profile,
            "tick": 0,
            "tape": [st.ABSENT] * 3,
            "cursor": 0,
            "credit": 0,
            "rows": [list(r) for r in rows],
            "history_rows": [list(r) for r in hist],
            "legacy_inner_digest": hw.digest(),
            "candidate_world_digest": cw.digest(),
            "candidate_checkpoint_roundtrip": True,
        }

    preds = {}
    chains = {}
    for sid, (profile, rows, hist) in specs.items():
        rows = [list(r) for r in rows]
        hist = [list(r) for r in hist]
        preds[sid] = {}
        for arm in ("candidate", "legacy"):
            preds[sid][arm] = preview_snapshot(
                st, tr, rel, ub, profile, rows, hist, 0,
                [st.ABSENT] * 3, 0, 0, arm)
        if sid == "S_table_update_chain":
            chains[sid] = {}
            for arm in ("candidate", "legacy"):
                p1 = preview_snapshot(st, tr, rel, ub, profile, rows, hist, 0,
                                      [st.ABSENT] * 3, 0, 0, arm)
                p2 = preview_snapshot(
                    st, tr, rel, ub, profile, p1["rows_out"],
                    p1["history_next"], 1,
                    [st.ABSENT] * 3, 1, p1["credit_after"], arm)
                chains[sid][arm] = [p1, p2]

    # Independent hand-derived assertions for the key new outcomes.
    p = preds["S_table_new_value"]
    assert p["candidate"]["status"] == "COMMIT"
    assert p["candidate"]["committed_participating_count"] == 2
    assert p["candidate"]["composed_committed"][0]["values"] == [0, 1]
    assert p["candidate"]["composed_committed"][0]["table_word"] == [2, 0, 0, 0]
    assert p["candidate"]["composed_committed"][0]["result"] == 2
    assert p["candidate"]["relation_changes"] == [[[0, st.M + 1], 0, 2]]
    assert p["legacy"]["conflict"] == [[0, st.M + 1]]
    assert p["legacy"]["relation_changes"] == []
    p = preds["S_table_control_slot1"]
    assert p["candidate"]["composed_committed"][0]["result"] == 1
    assert p["candidate"]["relation_changes"] == [[[0, st.M + 1], 2, 1]]
    p = preds["S_table_set02_index1"]
    assert p["candidate"]["composed_committed"][0]["values"] == [0, 2]
    assert p["candidate"]["composed_committed"][0]["table_index"] == 1
    assert p["candidate"]["composed_committed"][0]["result"] == 1
    assert p["candidate"]["relation_changes"] == [[[0, st.M + 4], 0, 1]]
    p = preds["S_no_conflict_control"]
    assert p["candidate"]["relation_changes"] == p["legacy"]["relation_changes"] == [[[0, st.M + 1], 0, 2]]
    assert p["candidate"]["composed_committed"] == []
    p = preds["S_nonmaterial_conflict_control"]
    assert p["candidate"]["conflict"] == p["legacy"]["conflict"] == [[0, st.R0]]
    assert p["candidate"]["committed_participating_count"] == 0
    assert p["candidate"]["relation_changes"] == []
    p = preds["S_unified_content_rule"]
    assert p["candidate"]["offered"] == [{"actor": 0, "address": 0, "kind": "WRITE",
                                          "writes": [[0, st.M + 6, 2]]}]
    assert p["candidate"]["relation_changes"] == [[[0, st.M + 6], 0, 2]]
    assert p["legacy"]["relation_changes"] == [[[0, st.M + 6], 0, 2]]
    c1, c2 = chains["S_table_update_chain"]["candidate"]
    l1, l2 = chains["S_table_update_chain"]["legacy"]
    assert c1["composed_committed"][0]["result"] == 1
    assert c1["relation_changes"] == [[[0, st.M], 1, 2], [[0, st.M + 1], 0, 1]]
    assert c2["composed_committed"][0]["result"] == 2
    assert c2["composed_committed"][0]["table_word"] == [2, 1, 0, 0]
    assert c2["relation_changes"] == [[[0, st.M + 1], 1, 2]]
    assert int(c2["rows_out"][0][st.M]) == 2 and int(c2["rows_out"][0][st.M + 1]) == 2
    assert l1["relation_changes"] == [[[0, st.M], 1, 2]]
    assert l2["relation_changes"] == []
    assert int(l2["rows_out"][0][st.M + 1]) == 0

    prereg = {
        "schema": "u1r-ub1-material-defined-window-composition-prereg-v1",
        "candidate_id": ub.CANDIDATE_ID,
        "law_name": ub.LAW_NAME,
        "status": "CONSTRUCTED_NO_TRANSITION_EXECUTED_PENDING_INDEPENDENT_D_AND_USER",
        "candidate_source": {"path": "bases/U1-R/src/u1r/unified_basis_v1.py",
                             "sha256": csha},
        "frozen_source_sha256": FROZEN,
        "fixed_rom_sha256": ROM,
        "law_spec": ub.law_spec(),
        "candidate_checkpoint_schema": ub.CANDIDATE_CHECKPOINT_SCHEMA,
        "current_u1r_step_unchanged": True,
        "zero_transition_method": ("Seeds constructed/checkpoint-roundtripped only; static "
                                   "predictions are pure read-only snapshot previews using "
                                   "frozen prepare/derive/cost and pure composition helpers; "
                                   "no step_ub1, advance_ub1, evolve_history or World._successor "
                                   "was called during construction."),
        "candidate_transition_calls_executed": 0,
        "legacy_transition_calls_executed": 0,
        "natural_transition_calls_executed": 0,
        "seeds": seeds,
        "static_predictions": preds,
        "static_chain_predictions": chains,
        "audit_boundaries": {
            "AUD-244": "No claim that fixed ternary arithmetic is impossible in a whole machine; UB-1 does not hard-code arithmetic, it reads ordinary material table trits. Its table index mapping and window alignment are fixed test-law interfaces, not universal foundations.",
            "AUD-245": "Material-defined composition is a falsifiable HYPOTHESIS; table content determines results in fixed windows, and unified profile lets content windows form relations via inherited derive.",
            "AUD-246": "No Python formula-selection interpreter or special cache is added; the table is ordinary mutable material, and chain step2 tests that an ordinary relation write to the table changes the next composition result.",
            "AUD-247": "Current 92/3-slot/102-field schema is inherited as the versioned testbed, not declared final basic physics; interface reversal remains open.",
            "AUD-248": "This is an actual versioned candidate source + zero-transition prereg for independent D; no execution or admission is claimed.",
            "legacy_boundary": "On non-conflicting legal worlds UB-1 agrees with frozen originals by construction; old-F domain, full downstream production, full D04 cost and natural formation remain unverified.",
        },
        "pending": ["independent D pre-admission (independent identity required)",
                    "explicit user execution authorization",
                    "fixed gated executor and finite budget prereg"],
    }
    (out / "candidate_prereg.json").write_text(
        json.dumps(prereg, sort_keys=True, indent=2, ensure_ascii=False) + "\n")
    print(json.dumps({"candidate_sha256": csha,
                      "seeds": list(seeds),
                      "status": prereg["status"],
                      "transitions_executed": 0}, sort_keys=True))


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else str(ROOT / "artifacts/U1_R_UNIFIED/unified_basis_v1"))
