#!/usr/bin/env python3
"""D/user-gated fixed 8-call validation runner for U1-R-UR-1.

Expected values are read from hash-bound prereg static_predictions (single
source), including full discovery/match/resolve/rewrite/maintenance costs.
No transition executes on import or without exact admission/authorization.
"""
if not __debug__:
    raise RuntimeError("assertions required")
import hashlib
import json
import pathlib
import re
import sys

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[2]
SRC = ROOT / "bases/U1-R/src/u1r"
PREREG = HERE / "candidate_prereg.json"
EXPECTED_PREREG_SHA256 = "27a0967bd84c7d6ccfcc3998997d89f484985cee89b3c6b1f3190f86b3205fd8"
EXPECTED_SOURCE_SHA = "8fb138dcdc9efa3e8998c8c135ccab7ebfef2fa90352e7bce62aad9ae00dcf7c"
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


def eq(a, b, label):
    if a != b:
        raise AssertionError(f"{label}: actual={a!r} expected={b!r}")


def pairs_pairs(items, token_json):
    return [[token_json(tok), int(cnt)] for tok, cnt in items]


def validate_prereg(data):
    eq(data["schema"], "u1r-ur1-unified-multiset-rewrite-prereg-v1", "schema")
    eq(data["candidate_source"]["sha256"], EXPECTED_SOURCE_SHA, "source_sha")
    eq(data["fixed_budget_calls"], 8, "budget")
    eq(data["candidate_transition_calls_executed"], 0, "zero_calls")
    expected = {"S_joint_rule_delay", "S_only_s1", "S_only_s2",
                "S_cond_change", "S_cond_no_change"}
    eq(set(data["seeds"]), expected, "seeds")
    total_steps = 0
    for sid in sorted(expected):
        ss = data["seeds"][sid]
        ps = data["static_predictions"][sid]
        eq(len(ps), ss["planned_steps"], sid + ".planned_steps")
        total_steps += len(ps)
        prev_credit = ss["credit"]
        for i, p in enumerate(ps, 1):
            eq(p["cost_total"], p["cost_discovery"] + p["cost_match"] +
               p["cost_resolve"] + p["cost_rewrite"] + p["cost_maintain"],
               f"{sid}.s{i}.cost_sum")
            eq(p["credit_after"], prev_credit - p["cost_total"],
               f"{sid}.s{i}.credit_chain")
            if p["cost_total"] > prev_credit:
                raise AssertionError(f"{sid}.s{i}.credit_bound")
            prev_credit = p["credit_after"]
    eq(total_steps, 8, "total_planned_steps")


def main():
    if (len(sys.argv) != 7 or sys.argv[2] != "--execute-after-d-admission" or
            sys.argv[3] != "--d-admission-file" or
            sys.argv[5] != "--user-authorization-file"):
        raise SystemExit("REFUSED: usage OUT --execute-after-d-admission --d-admission-file D --user-authorization-file U")
    out_path = pathlib.Path(sys.argv[1])
    d_path = pathlib.Path(sys.argv[4])
    u_path = pathlib.Path(sys.argv[6])
    raw = PREREG.read_bytes()
    prereg_sha = hashlib.sha256(raw).hexdigest()
    if prereg_sha != EXPECTED_PREREG_SHA256:
        raise SystemExit("REFUSED: UR1 prereg SHA mismatch")
    data = json.loads(raw)
    validate_prereg(data)
    for name, expected in FROZEN.items():
        if hashlib.sha256((SRC / name).read_bytes()).hexdigest() != expected:
            raise SystemExit(("REFUSED: frozen mismatch", name))
    if hashlib.sha256((SRC / "unified_rewrite_v1.py").read_bytes()).hexdigest() != EXPECTED_SOURCE_SHA:
        raise SystemExit("REFUSED: UR1 source SHA mismatch")
    for rel_path, expected in ROM.items():
        if hashlib.sha256((ROOT / rel_path).read_bytes()).hexdigest() != expected:
            raise SystemExit(("REFUSED: ROM mismatch", rel_path))
    if not d_path.is_file() or not u_path.is_file():
        raise SystemExit("REFUSED: D and user authorization files required")
    d = json.loads(d_path.read_text())
    u = json.loads(u_path.read_text())
    executor_sha = hashlib.sha256(pathlib.Path(__file__).read_bytes()).hexdigest()
    if (d.get("schema") != "u1r-ur1-d-admission-v1" or
            d.get("candidate_id") != "U1-R-UR-1" or
            d.get("decision") != "ADMIT_UR1_VALIDATION_8" or
            d.get("prereg_sha256") != prereg_sha or
            d.get("executor_sha256") != executor_sha or
            not re.fullmatch(r"[0-9a-f]{40}", str(d.get("d_audit_commit", ""))) or
            "UR1" not in str(d.get("scope", "")) or "8" not in str(d.get("scope", ""))):
        raise SystemExit("REFUSED: D admission does not bind UR1 prereg/executor/8 budget")
    if (u.get("schema") != "u1r-ur1-user-authorization-v1" or
            u.get("authorized") is not True or
            u.get("budget_calls") != 8 or
            u.get("prereg_sha256") != prereg_sha or
            "UR1" not in str(u.get("scope", "")) or "8" not in str(u.get("scope", ""))):
        raise SystemExit("REFUSED: explicit UR1/8 user authorization missing")

    sys.path.insert(0, str(ROOT / "bases/U1-R/src"))
    from u1r import unified_rewrite_v1 as ur

    progress = {"attempted": 0, "completed": 0}
    out = {"schema": "u1r-ur1-validation-result-v1",
           "candidate_source_sha256": EXPECTED_SOURCE_SHA,
           "prereg_sha256": prereg_sha,
           "executor_sha256": executor_sha,
           "state": "FAILED", "executed": False, "events": {}}

    def event_to_json(ev):
        tj = ur._token_to_json
        return {
            "before": ev.before, "after": ev.after, "tick": int(ev.tick),
            "status": ev.status,
            "selected_rule": None if ev.selected_rule is None else tj(ev.selected_rule),
            "rule_candidates": int(ev.rule_candidates),
            "tested_rules": int(ev.tested_rules),
            "match_checks": int(ev.match_checks),
            "consumed": pairs_pairs(ev.consumed, tj),
            "produced": pairs_pairs(ev.produced, tj),
            "cost_discovery": int(ev.cost_discovery),
            "cost_match": int(ev.cost_match),
            "cost_resolve": int(ev.cost_resolve),
            "cost_rewrite": int(ev.cost_rewrite),
            "cost_maintain": int(ev.cost_maintain),
            "cost_total": int(ev.cost_total),
            "credit_after": int(ev.credit_after),
        }

    try:
        for sid in sorted(data["seeds"]):
            seed = data["seeds"][sid]
            toks = ur._canon_tokens([ur._freeze_token(x) for x in seed["tokens"]])
            w = ur.UR1World(toks, int(seed["tick"]), int(seed["credit"]))
            eq(w.digest(), seed["world_digest"], sid + ".digest")
            eq(ur.restore_ur1(ur.checkpoint_ur1(w)), w, sid + ".checkpoint")
            rec = []
            out["events"][sid] = rec
            for step, pred in enumerate(data["static_predictions"][sid], 1):
                progress["attempted"] += 1
                before_digest = w.digest()
                after, ev = ur.step_ur1(w)
                progress["completed"] += 1
                ej = event_to_json(ev)
                rec.append(ej)
                eq(ej["before"], before_digest, f"{sid}.s{step}.before_identity")
                eq(ej["after"], after.digest(), f"{sid}.s{step}.after_identity")
                for key in ("status", "selected_rule", "rule_candidates",
                            "tested_rules", "match_checks", "consumed", "produced",
                            "cost_discovery", "cost_match", "cost_resolve",
                            "cost_rewrite", "cost_maintain", "cost_total",
                            "credit_after"):
                    eq(ej[key], pred[key], f"{sid}.s{step}.{key}")
                eq([ur._token_to_json(t) for t in after.tokens], pred["tokens_out"],
                   f"{sid}.s{step}.tokens_out")
                eq(after.tick, int(seed["tick"]) + step, f"{sid}.s{step}.tick")
                eq(after.credit, pred["credit_after"], f"{sid}.s{step}.world_credit")
                w = after
        eq(progress["completed"], 8, "total_calls")
        out.update({
            "state": "PASS_UR1_VALIDATION_8",
            "executed": True,
            "total_calls": progress["completed"],
            "calls_attempted": progress["attempted"],
            "checks": {
                "before_after_identity_all": True,
                "event_matches_prereg_all": True,
                "joint_rule_delay_chain": True,
                "single_contribution_no_match_controls": True,
                "condition_change_outcome_controls": True,
                "full_resource_components_charged": True,
                "token_multiset_roundtrip": True,
            },
        })
    except Exception as exc:
        out.update({"state": "FAILED", "executed": False, "error": str(exc),
                    "error_type": type(exc).__name__,
                    "calls_attempted": progress["attempted"],
                    "calls_completed": progress["completed"]})
        out_path.write_text(json.dumps(out, sort_keys=True, indent=2) + "\n")
        raise SystemExit(2)
    out_path.write_text(json.dumps(out, sort_keys=True, indent=2) + "\n")
    print(json.dumps({k: out[k] for k in ("state", "executed", "total_calls", "checks")},
                     sort_keys=True, indent=2))


if __name__ == "__main__":
    main()
