#!/usr/bin/env python3
"""D- and user-gated execution harness for RM-1.

This is a pre-registered runner only.  It performs NO U1-R transition unless
all source/ROM/prereg hashes match, an independent D admission artifact with
the exact prereg SHA is supplied, and a separate explicit user-authorization
artifact is supplied.  A CLI flag alone is deliberately insufficient.

Intended use only after independent D admission and explicit user authorization:
    python3 -I -B run_rm1_after_admission.py PREREG_JSON OUT_JSON \
        --execute-after-d-admission \
        --d-admission-file D_ADMISSION.json \
        --user-authorization-file USER_AUTH.json
"""
if not __debug__:
    raise RuntimeError("acceptance requires enabled assertions; do not use -O")
import hashlib
import json
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parents[3]
EXPECTED_PREREG_SHA256 = "6bba004feeeaa9c8d659510d493eb434e38694126633290201c81b48e388d2b0"
EXPECTED_SOURCE = {
    "__init__.py": "c359377aab7371acfc99ce37dd5cdca28d90ddfbf7d38600a543c7679633b686",
    "state.py": "aa20dec2b941997ad3fd67b4aa14b88fe9a32c3e08f2a459c3900dd8a221e1c9",
    "physics.py": "2814b5ae1523ec64feb053beef6c67d6b6bf9040f8ecdeda04dab9e5d999c1ca",
    "relations.py": "431f3f6e51f93496fbaab65633b286a5345ba695ee580feb408c70097df24eeb",
    "resources.py": "64ea91b41d8c6b044f673a1301c47c1e373817f52363d9bd6e211f550929ce59",
    "transition.py": "fde052e5802c4b6ae91d1b385fe8557b4ab693182412fafac5348d9cd0f28a05",
    "observe.py": "ff3adbdb87454ca6c39cc388e3f7b37060b46d4fd0b736d73531a17118d377f4",
}
EXPECTED_ROM = {
    "artifacts/D09_I08_ORIGIN144/unified/candidate/D04_MICROPROGRAM_CONTRACT.json":
        "10c07c4bf98bc32165f97db5b9d0e94d84ef0ee5fcda4a402f4812da34a12d4d",
    "design/D04_SHA48_MICROPROGRAM.json":
        "bb536f149291990824f22defcac6333af5b151636073141d8ef1e3155037b27f",
}
FILLER = [2, 1, 0, 0]


def expect_eq(actual, expected, where):
    if actual != expected:
        raise AssertionError(f"{where}: actual={actual!r} expected={expected!r}")


def norm_offered(ev):
    return [[int(r["address"]), r["kind"]] for r in ev["offered"]]


def norm_delta(ev):
    return [[[int(k[0]), int(k[1])], int(h), int(x)] for k, h, x in ev["delta"]]


def norm_changes(ev):
    return [[[int(k[0]), int(k[1])], int(x), int(y)]
            for k, x, y in ev["relation_changes"]]


def norm_activation(ev):
    out = []
    for actor, address, causes, decision in ev["activation"]:
        out.append([int(actor), int(address),
                    [[[int(k[0]), int(k[1])], int(h), int(x)]
                     for k, h, x in causes],
                    bool(decision)])
    return out


def norm_accepted_writes(ev):
    out = []
    for rel in ev["accepted"]:
        for key, value in rel["writes"]:
            out.append([[int(key[0]), int(key[1])], int(value)])
    return out


def validate_event(ev, exp, before, after, label):
    expect_eq(ev["status"], exp["status"], f"{label}.status")
    expect_eq(int(ev["tick"]), exp["tick"], f"{label}.tick")
    expect_eq(int(ev["token"]), int(st.ABSENT), f"{label}.token")
    expect_eq([int(x) for x in ev["active"]], [1], f"{label}.active")
    expect_eq([int(x) for x in ev["occupied"]], [1], f"{label}.occupied")
    expect_eq(list(ev["conflict"]), [], f"{label}.conflict")
    expect_eq(norm_offered(ev), exp["offered"], f"{label}.offered")
    expect_eq([r["kind"] for r in ev["accepted"]],
              exp["accepted_kinds"], f"{label}.accepted_kinds")
    expect_eq(norm_delta(ev), exp["delta"], f"{label}.delta")
    expect_eq(norm_changes(ev), exp["relation_changes"],
              f"{label}.relation_changes")
    expect_eq(norm_activation(ev), exp["activation"],
              f"{label}.activation")
    expect_eq(norm_accepted_writes(ev), exp["accepted_writes"],
              f"{label}.accepted_writes")
    expect_eq(int(ev["cost"]), exp["cost"], f"{label}.cost")
    expect_eq(int(ev["base_cost"]), exp["base_cost"], f"{label}.base_cost")
    expect_eq(int(ev["history_fixed_cost"]), exp["history_fixed_cost"],
              f"{label}.history_fixed_cost")
    expect_eq(int(ev["compare_cost"]), exp["compare_cost"],
              f"{label}.compare_cost")
    expect_eq(ev["cost"], ev["base_cost"] + ev["history_fixed_cost"] +
              ev["compare_cost"], f"{label}.cost_ledger_identity")
    expect_eq(int(after.base.credit), exp["credit_after"],
              f"{label}.credit_after")
    expect_eq(int(after.base.credit), int(st.GRANT) - int(ev["cost"]),
              f"{label}.credit_identity")
    expect_eq(int(after.base.cursor), exp["cursor_after"],
              f"{label}.cursor_after")
    expect_eq(int(after.base.tick), int(before.base.tick) + 1,
              f"{label}.tick_successor")
    expect_eq(int(after.base.cursor), int(before.base.cursor) + 1,
              f"{label}.cursor_successor")
    expect_eq(ev["before"], before.digest(), f"{label}.before_digest")
    expect_eq(ev["after"], after.digest(), f"{label}.after_digest")
    expect_eq(ev["image"], after.image(), f"{label}.after_image")
    expect_eq(ev["input_changes"], [], f"{label}.input_changes")
    expect_eq(list(ev["age_releases"]), [], f"{label}.age_releases")
    expect_eq(ev["gate"], [], f"{label}.gate")
    expect_eq(ev["firstfill"], [], f"{label}.firstfill")
    expect_eq(ev["allocation"], [], f"{label}.allocation")
    expect_eq(ev["seal"], [], f"{label}.seal")
    expect_eq(ev["released"], [], f"{label}.released")
    if not st.legal(after.base.rows, after.base.tick):
        raise AssertionError(f"{label}: successor base rows not legal")
    if not st.legal(after.history, after.base.tick):
        raise AssertionError(f"{label}: successor history rows not legal")
    if st.HistoryWorld.restore(after.checkpoint()) != after:
        raise AssertionError(f"{label}: HistoryWorld checkpoint restore mismatch")
    if st.World.restore(after.base.checkpoint()) != after.base:
        raise AssertionError(f"{label}: World checkpoint restore mismatch")


def event_summary(step, ev, before, after):
    return {
        "step": step,
        "tick": ev["tick"],
        "status": ev["status"],
        "offered": norm_offered(ev),
        "accepted_kinds": [r["kind"] for r in ev["accepted"]],
        "accepted_writes": norm_accepted_writes(ev),
        "delta": norm_delta(ev),
        "activation": norm_activation(ev),
        "relation_changes": norm_changes(ev),
        "cost": ev["cost"],
        "base_cost": ev["base_cost"],
        "history_fixed_cost": ev["history_fixed_cost"],
        "compare_cost": ev["compare_cost"],
        "credit_after": after.base.credit,
        "cursor_after": after.base.cursor,
        "before_digest": before.digest(),
        "after_digest": after.digest(),
        "checkpoint_restore_exact": True,
        "event": ev,
    }


def main():
    if len(sys.argv) != 8:
        raise SystemExit(
            "REFUSED: usage PREREG OUT --execute-after-d-admission "
            "--d-admission-file D.json --user-authorization-file U.json")
    prereg_path = pathlib.Path(sys.argv[1])
    out_path = pathlib.Path(sys.argv[2])
    if (sys.argv[3] != "--execute-after-d-admission" or
            sys.argv[4] != "--d-admission-file" or
            sys.argv[6] != "--user-authorization-file"):
        raise SystemExit("REFUSED: exact D/user-gated flags required")
    d_path = pathlib.Path(sys.argv[5])
    u_path = pathlib.Path(sys.argv[7])

    prereg_bytes = prereg_path.read_bytes()
    actual_prereg_sha = hashlib.sha256(prereg_bytes).hexdigest()
    if actual_prereg_sha != EXPECTED_PREREG_SHA256:
        raise SystemExit(("REFUSED: prereg file SHA256 mismatch",
                          actual_prereg_sha))
    try:
        data = json.loads(prereg_bytes)
    except Exception as exc:
        raise SystemExit(("REFUSED: invalid prereg JSON", repr(exc)))
    if data.get("schema") != "u1r-rm1-relation-material-program-prereg-v2":
        raise SystemExit("REFUSED: unexpected prereg schema")
    if data.get("status") != ("PREREGISTERED_NO_TRANSITION_EXECUTED_"
                              "PENDING_INDEPENDENT_D_AND_USER_AUTH"):
        raise SystemExit("REFUSED: unexpected prereg status")
    if data.get("source_sha256") != EXPECTED_SOURCE:
        raise SystemExit("REFUSED: prereg source map differs from pin")
    if data.get("fixed_rom_sha256") != EXPECTED_ROM:
        raise SystemExit("REFUSED: prereg ROM map differs from pin")
    for name, expected in EXPECTED_SOURCE.items():
        actual = hashlib.sha256(
            (ROOT / "bases/U1-R/src/u1r" / name).read_bytes()).hexdigest()
        if actual != expected:
            raise SystemExit(("REFUSED: source SHA mismatch", name))
    for rel, expected in EXPECTED_ROM.items():
        actual = hashlib.sha256((ROOT / rel).read_bytes()).hexdigest()
        if actual != expected:
            raise SystemExit(("REFUSED: fixed ROM SHA mismatch", rel))
    if data.get("transition_call_budget", {}).get("total") != 14:
        raise SystemExit("REFUSED: transition budget is not the pinned 14")
    if len(data.get("expected_unexecuted_trace", [])) != 3:
        raise SystemExit("REFUSED: expected trace is not 3 steps")
    arms = {a.get("arm"): a for a in data.get("control_arms", [])}
    expected_arms = {
        "control_initial_history_no_delta",
        "control_no_first_program_write",
        "control_step2_no_new_relation_consumption",
    }
    if set(arms) != expected_arms:
        raise SystemExit("REFUSED: control arm set mismatch")

    if not d_path.is_file() or not u_path.is_file():
        raise SystemExit("REFUSED: D admission and user authorization files required")
    try:
        d_doc = json.loads(d_path.read_text())
        u_doc = json.loads(u_path.read_text())
    except Exception as exc:
        raise SystemExit(("REFUSED: invalid admission/authorization JSON", repr(exc)))
    if (d_doc.get("schema") != "u1r-rm1-d-admission-v1" or
            d_doc.get("candidate") != "RM-1" or
            d_doc.get("decision") != "ADMIT_EXECUTION" or
            d_doc.get("prereg_sha256") != actual_prereg_sha or
            not re.fullmatch(r"[0-9a-f]{40}",
                             str(d_doc.get("d_audit_commit", ""))) or
            not isinstance(d_doc.get("scope"), str) or
            "RM-1" not in d_doc["scope"]):
        raise SystemExit("REFUSED: D admission artifact does not bind this prereg")
    if (u_doc.get("schema") != "u1r-rm1-user-authorization-v1" or
            u_doc.get("authorized") is not True or
            not isinstance(u_doc.get("scope"), str) or
            "RM-1" not in u_doc["scope"] or
            not isinstance(u_doc.get("reference"), str) or
            not u_doc["reference"].strip()):
        raise SystemExit("REFUSED: explicit user authorization artifact missing")

    sys.path.insert(0, str(ROOT / "bases/U1-R/src"))
    from u1r import state as st, step as u1r_step, advance_state as u1r_advance
    # st is also needed by validate_event; bind a module-level alias below.
    globals()["st"] = st

    progress = {"stages": [], "transition_calls_attempted": 0}
    out_doc = {
        "schema": "u1r-rm1-execution-result-v2",
        "state": "FAILED",
        "executed": False,
        "executed_definition": "complete preregistered run passed all assertions",
        "prereg_sha256": actual_prereg_sha,
        "admission_binding": {
            "d_audit_commit": d_doc["d_audit_commit"],
            "scope": d_doc["scope"],
            "user_authorization_reference": u_doc["reference"],
        },
        "boundary": data["boundary"],
    }

    def call_step(w, label):
        progress["transition_calls_attempted"] += 1
        progress["stages"].append(label)
        return u1r_step(w)

    def call_advance(w, label):
        progress["transition_calls_attempted"] += 1
        progress["stages"].append(label)
        return u1r_advance(w)

    try:
        # Natural RM-1 arm and paired observer-noninterference shadow.
        seed_base = st.World(
            "compat", tuple(tuple(r) for r in data["base_rows"]),
            int(data["tick"]), tuple(data["tape"]), 0, 0)
        natural = st.HistoryWorld(
            seed_base, tuple(tuple(r) for r in data["history_rows"]))
        expect_eq(natural.digest(), data["initial_historyworld_digest"],
                  "initial_historyworld_digest")
        expect_eq(seed_base.digest(), data["initial_world_digest"],
                  "initial_world_digest")
        if st.HistoryWorld.restore(natural.checkpoint()) != natural:
            raise AssertionError("initial checkpoint restore mismatch")
        shadow = natural
        natural_events = []
        natural1 = None
        for idx, exp in enumerate(data["expected_unexecuted_trace"]):
            before = natural
            after, ev = call_step(natural, f"natural_step{idx+1}")
            if shadow != before:
                raise AssertionError(f"observer paired before state differs at step {idx+1}")
            shadow_next = call_advance(shadow, f"observer_shadow_step{idx+1}")
            expect_eq(shadow_next, after,
                      f"observer_noninterference_step{idx+1}")
            validate_event(ev, exp, before, after, f"natural_step{idx+1}")
            natural_events.append(event_summary(idx + 1, ev, before, after))
            natural = after
            shadow = shadow_next
            if idx == 0:
                natural1 = natural
        expect_eq(shadow, natural, "observer_noninterference_final")
        progress["stages"].append("natural_and_observer_passed")
        final_natural_rows = natural.base.rows
        expect_eq(final_natural_rows[1][st.P0], 0, "natural_final_P0")
        expect_eq(final_natural_rows[1][st.M], 2, "natural_final_content_cell0")
        expect_eq(final_natural_rows[1][st.M + 63], 2, "natural_final_program_cell63")
        expect_eq(final_natural_rows[1][st.M + 64], 2, "natural_final_program_cell64")

        # Engineering control 1: initial history without delta.
        arm_a = arms["control_initial_history_no_delta"]
        base_a = st.World("compat", tuple(tuple(r) for r in data["base_rows"]),
                          int(data["tick"]), tuple(data["tape"]), 0, 0)
        hw_a = st.HistoryWorld(base_a, base_a.rows)
        events_a = []
        for idx, exp in enumerate(arm_a["expected"]):
            before = hw_a
            after, ev = call_step(hw_a, f"controlA_step{idx+1}")
            validate_event(ev, exp, before, after, f"controlA_step{idx+1}")
            events_a.append(event_summary(idx + 1, ev, before, after))
            hw_a = after
        expect_eq(hw_a.base.rows, base_a.rows, "controlA_rows_unchanged")
        progress["stages"].append("controlA_passed")

        # Engineering control 2: first WRITE program word replaced by filler.
        arm_b = arms["control_no_first_program_write"]
        rows_b = [list(r) for r in data["base_rows"]]
        rows_b[1][st.M + 48:st.M + 52] = FILLER
        hist_b = [list(r) for r in rows_b]
        hist_b[1][st.M + 63] = 1
        base_b = st.World("compat", tuple(tuple(r) for r in rows_b),
                          int(data["tick"]), tuple(data["tape"]), 0, 0)
        hw_b = st.HistoryWorld(base_b, tuple(tuple(r) for r in hist_b))
        events_b = []
        for idx, exp in enumerate(arm_b["expected"]):
            before = hw_b
            after, ev = call_step(hw_b, f"controlB_step{idx+1}")
            validate_event(ev, exp, before, after, f"controlB_step{idx+1}")
            events_b.append(event_summary(idx + 1, ev, before, after))
            hw_b = after
        expect_eq(hw_b.base.rows[1][st.P0], 66, "controlB_final_P0")
        expect_eq(hw_b.base.rows[1][st.M + 63], 0, "controlB_program_cell63")
        expect_eq(hw_b.base.rows[1][st.M], 0, "controlB_content_cell0")
        progress["stages"].append("controlB_passed")

        # Engineering control 3: post-step1 history reset removes step2 delta.
        arm_c = arms["control_step2_no_new_relation_consumption"]
        if natural1 is None:
            raise AssertionError("natural step1 state missing")
        hw_c = st.HistoryWorld(natural1.base, natural1.base.rows)
        expect_eq(hw_c.base, natural1.base, "controlC_base_matches_natural1")
        events_c = []
        for idx, exp in enumerate(arm_c["expected"]):
            before = hw_c
            after, ev = call_step(hw_c, f"controlC_step{idx+1}")
            validate_event(ev, exp, before, after, f"controlC_step{idx+1}")
            events_c.append(event_summary(idx + 1, ev, before, after))
            hw_c = after
        expect_eq(hw_c.base.rows, natural1.base.rows,
                  "controlC_rows_unchanged_from_natural1")
        expect_eq(hw_c.base.rows[1][st.P0], 64, "controlC_final_P0")
        expect_eq(hw_c.base.rows[1][st.M], 0, "controlC_content_cell0")
        progress["stages"].append("controlC_passed")

        expect_eq(progress["transition_calls_attempted"], 14,
                  "total_transition_calls")
        out_doc.update({
            "state": "PASS",
            "executed": True,
            "transition_calls_total": progress["transition_calls_attempted"],
            "natural_events": natural_events,
            "control_events": {
                "control_initial_history_no_delta": events_a,
                "control_no_first_program_write": events_b,
                "control_step2_no_new_relation_consumption": events_c,
            },
            "observer_noninterference": {
                "paired_calls": 3,
                "step_equal": True,
                "final_equal": True,
            },
            "stages_completed": list(progress["stages"]),
        })
    except Exception as exc:
        out_doc.update({
            "state": "FAILED",
            "executed": False,
            "error": str(exc),
            "error_type": type(exc).__name__,
            "transition_calls_attempted": progress["transition_calls_attempted"],
            "stages": list(progress["stages"]),
        })
        out_path.write_text(json.dumps(out_doc, sort_keys=True, indent=2) + "\n")
        raise SystemExit(2)

    out_path.write_text(json.dumps(out_doc, sort_keys=True, indent=2) + "\n")
    print(json.dumps({
        "state": out_doc["state"],
        "executed": out_doc["executed"],
        "transition_calls_total": out_doc.get("transition_calls_total"),
        "prereg_sha256": out_doc["prereg_sha256"],
        "out": str(out_path),
    }, sort_keys=True, indent=2))


if __name__ == "__main__":
    main()
