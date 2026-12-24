#!/usr/bin/env python3
"""Zero-transition preregistration for U1-R-UR-1 unified multiset rewrite model.

No step_ur1/advance_ur1 is executed.  Seeds are constructed and checkpoint-
roundtripped; static predictions use pure read-only multiset match helpers and
never construct a successor world or observation event.
"""
if not __debug__:
    raise RuntimeError("assertions required")
from collections import Counter
import hashlib
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[3]
SRC = ROOT / "bases/U1-R/src/u1r"
CANDIDATE = SRC / "unified_rewrite_v1.py"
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


def seed_tokens(ub):
    new_rule = ub.mk_rule(0, (("sub", 1), ("delay", 1)), (("out", 1),))
    r_boot = ub.mk_rule(0, (("s1", 1), ("s2", 1)),
                        ((new_rule, 1), ("seedcond", 1)))
    r_cond = ub.mk_rule(1, (("seedcond", 1),), (("delay", 1),))
    r_change = ub.mk_rule(0, (("c1", 1),), (("c2", 1),))
    r_use1 = ub.mk_rule(1, (("c1", 1), ("target", 1)), (("out1", 1),))
    r_use2 = ub.mk_rule(2, (("c2", 1), ("target", 1)), (("out2", 1),))
    seeds = {
        "S_joint_rule_delay": ub._canon_tokens(
            (r_boot, r_cond, "s1", "s2", "sub")),
        "S_only_s1": ub._canon_tokens((r_boot, r_cond, "s1", "sub")),
        "S_only_s2": ub._canon_tokens((r_boot, r_cond, "s2", "sub")),
        "S_cond_change": ub._canon_tokens(
            (r_change, r_use1, r_use2, "c1", "target")),
        "S_cond_no_change": ub._canon_tokens(
            (r_use1, r_use2, "c1", "target")),
    }
    steps = {
        "S_joint_rule_delay": 3,
        "S_only_s1": 1,
        "S_only_s2": 1,
        "S_cond_change": 2,
        "S_cond_no_change": 1,
    }
    return seeds, steps


def preview(ub, tokens, credit):
    """Pure read-only single rewrite prediction; no step_ur1 call."""
    counts = Counter(tokens)
    rules = ub._rules_in_state(tokens)
    tested = 0
    match_checks = 0
    selected = None
    for rule in rules:
        tested += 1
        ok, checks = ub._match(rule, counts, [])
        match_checks += checks
        if ok:
            selected = rule
            break
    discovery = len(tokens)
    resolve = tested
    if selected is None:
        new_tokens = tokens
        consumed = []
        produced = []
        rewrite = 0
        status = "NO_MATCH"
    else:
        consumed = [(ub._token_to_json(t), int(c)) for t, c in selected[2]]
        produced = [(ub._token_to_json(t), int(c)) for t, c in selected[3]]
        nc = counts.copy()
        for t, c in selected[2]:
            nc[t] -= c
            if nc[t] == 0:
                del nc[t]
        for t, c in selected[3]:
            nc[t] += c
        new_tokens = ub._canon_tokens(
            [t for t, c in nc.items() for _ in range(c)])
        rewrite = sum(c for _, c in selected[2]) + sum(c for _, c in selected[3])
        status = "REWRITE"
    maintain = len(new_tokens)
    total = discovery + match_checks + resolve + rewrite + maintain
    assert total <= credit
    selected_json = (None if selected is None else ub._token_to_json(selected))
    return {
        "status": status,
        "selected_rule": selected_json,
        "rule_candidates": len(rules),
        "tested_rules": tested,
        "match_checks": match_checks,
        "consumed": consumed,
        "produced": produced,
        "cost_discovery": discovery,
        "cost_match": match_checks,
        "cost_resolve": resolve,
        "cost_rewrite": rewrite,
        "cost_maintain": maintain,
        "cost_total": total,
        "credit_after": credit - total,
        "tokens_out": [ub._token_to_json(t) for t in new_tokens],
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
    from u1r import unified_rewrite_v1 as ur
    seeds_tok, steps = seed_tokens(ur)
    seeds = {}
    preds = {}
    for sid, toks in seeds_tok.items():
        w = ur.UR1World(toks, 0, ur.GRANT)
        assert ur.restore_ur1(ur.checkpoint_ur1(w)) == w, sid
        seeds[sid] = {
            "seed_id": sid,
            "tokens": [ur._token_to_json(t) for t in toks],
            "tick": 0,
            "credit": ur.GRANT,
            "world_digest": w.digest(),
            "checkpoint_roundtrip": True,
            "planned_steps": steps[sid],
        }
        cur = toks
        credit = ur.GRANT
        preds[sid] = []
        for step in range(1, steps[sid] + 1):
            p = preview(ur, cur, credit)
            preds[sid].append(p)
            cur = ur._canon_tokens(
                [ur._freeze_token(tj) for tj in p["tokens_out"]])
            credit = p["credit_after"]
            assert p["status"] in ("REWRITE", "NO_MATCH")
    # Hand-derived key assertions.
    p = preds["S_joint_rule_delay"]
    assert p[0]["status"] == "REWRITE"
    toks1 = [ur._freeze_token(x) for x in p[0]["tokens_out"]]
    assert "s1" not in toks1 and "s2" not in toks1 and "seedcond" in toks1
    assert any(ur._is_rule(t) and t[1] == 0 and
               set(t[2]) == {("sub", 1), ("delay", 1)} and
               set(t[3]) == {("out", 1)} for t in toks1)
    toks2 = [ur._freeze_token(x) for x in p[1]["tokens_out"]]
    assert "seedcond" not in toks2 and "delay" in toks2 and "out" not in toks2
    toks3 = [ur._freeze_token(x) for x in p[2]["tokens_out"]]
    assert "sub" not in toks3 and "delay" not in toks3 and "out" in toks3
    for sid in ("S_only_s1", "S_only_s2"):
        q = preds[sid][0]
        assert q["status"] == "NO_MATCH" and q["tested_rules"] == 2
        assert q["tokens_out"] == seeds[sid]["tokens"]
        assert q["cost_discovery"] > 0 and q["cost_match"] > 0 and q["cost_resolve"] == 2
    p = preds["S_cond_change"]
    assert p[0]["status"] == "REWRITE"
    toks_c1 = [ur._freeze_token(x) for x in p[0]["tokens_out"]]
    assert "c1" not in toks_c1 and "c2" in toks_c1 and "target" in toks_c1
    toks_c2 = [ur._freeze_token(x) for x in p[1]["tokens_out"]]
    assert "out2" in toks_c2 and "out1" not in toks_c2
    q = preds["S_cond_no_change"][0]
    toks_n = [ur._freeze_token(x) for x in q["tokens_out"]]
    assert q["status"] == "REWRITE" and "out1" in toks_n and "out2" not in toks_n

    prereg = {
        "schema": "u1r-ur1-unified-multiset-rewrite-prereg-v1",
        "candidate_id": ur.CANDIDATE_ID,
        "law_name": ur.LAW_NAME,
        "status": "CONSTRUCTED_NO_TRANSITION_EXECUTED_PENDING_INDEPENDENT_D_AND_USER",
        "candidate_source": {"path": "bases/U1-R/src/u1r/unified_rewrite_v1.py",
                             "sha256": csha},
        "frozen_source_sha256": FROZEN,
        "fixed_rom_sha256": ROM,
        "law_spec": ur.law_spec(),
        "candidate_checkpoint_schema": ur.CANDIDATE_CHECKPOINT_SCHEMA,
        "current_u1r_step_unchanged": True,
        "zero_transition_method": ("Seeds constructed/checkpoint-roundtripped only; static "
                                   "predictions use pure read-only token/rule matching helpers; "
                                   "no step_ur1 or advance_ur1 was called during construction."),
        "candidate_transition_calls_executed": 0,
        "natural_transition_calls_executed": 0,
        "seeds": seeds,
        "static_predictions": preds,
        "fixed_budget_calls": sum(steps.values()),
        "budget_breakdown": "S_joint_rule_delay 3 + S_only_s1 1 + S_only_s2 1 + S_cond_change 2 + S_cond_no_change 1 = 8",
        "audit_boundaries": {
            "AUD-288": "US-1 assets unchanged; this is a new separate versioned candidate protocol.",
            "AUD-290": "Single token datatype and one fixed rewrite law; no host branching by material/rule/condition/history role; rule tokens are ordinary state tokens.",
            "AUD-291": "Matching law fixes only discovery/priority/submultiset match/consume/produce; no built-in delay/combination/condition/rule-formation module; those arise from rule tokens and token context.",
            "AUD-292": "Charges discovery scan, failed and successful match checks, deterministic resolution, rewrite and maintenance; NO_MATCH also charged.",
            "AUD-293": "This is an initial executable H-U prototype, not yet derived from full history or old-F embedding; old U1-R/compat not replaced or claimed preserved.",
            "AUD-294": "MAP not expanded with status logs; only S01 evidence summary updated minimally.",
        },
        "pending": ["independent D pre-admission (independent identity required)",
                    "explicit user execution authorization",
                    "actual fixed 8-call execution and post-run audit"],
    }
    (out / "candidate_prereg.json").write_text(
        json.dumps(prereg, sort_keys=True, indent=2, ensure_ascii=False) + "\n")
    print(json.dumps({"candidate_sha256": csha,
                      "seeds": list(seeds), "budget": prereg["fixed_budget_calls"],
                      "transitions_executed": 0}, sort_keys=True))


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else str(ROOT / "artifacts/U1_R_UNIFIED/unified_rewrite_v1"))
