#!/usr/bin/env python3
"""Static verification of U1H5 preregistered result and ledger; no machine rerun."""
from __future__ import annotations

import gzip
import hashlib
import json
import sys
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent


def sha_file(p):
    h = hashlib.sha256()
    with p.open("rb") as f:
        for c in iter(lambda: f.read(1 << 20), b""):
            h.update(c)
    return h.hexdigest()


def main():
    res_p = HERE / "u1h5_result.json"
    led_p = HERE / "u1h5_events.jsonl.gz"
    r = json.loads(res_p.read_text())
    assert r["status"] == "U1H5_PREREGISTERED_PRODUCT_READABLE_CHAIN_POSITIVE"
    assert r["pre_registration_separate_commit_sha"] == "15a80e83c4f24d8882c27ea2ffd4562640763719"
    assert r["natural_run"] is False and r["ready_to_run"] is False
    assert r["pins"]["g1_ok"] and r["pins"]["sources_ok"]
    assert r["pins"]["contract_sha256"] == "c1fabc017d61d73e278d6ddffd304243c468fc0df617c3e792b65fb6802dc909"
    assert r["pins"]["candidate_sha256"] == "b54e7ff567aeacd0f281b74b724adae04da55f754d85668df8e8f81bf0c0609f"
    assert r["pins"]["runner_sha256"] == "3bd737d82050aef9b5cb699acdaf1acea0c3a7228d58fa1deafd48af35a4d4ea"
    assert sha_file(HERE / "U1H5_PREREGISTRATION.md") == "c1fabc017d61d73e278d6ddffd304243c468fc0df617c3e792b65fb6802dc909"
    assert sha_file(HERE / "candidate/candidate_rt1.py") == "b54e7ff567aeacd0f281b74b724adae04da55f754d85668df8e8f81bf0c0609f"
    assert sha_file(HERE / "u1h5_runner.py") == "3bd737d82050aef9b5cb699acdaf1acea0c3a7228d58fa1deafd48af35a4d4ea"
    assert sha_file(res_p) == "47e26948b80fdd735be902311aa9e7f88ee36f404423708767cec6ebae75477e"
    assert sha_file(led_p) == "8c001ce92e8fb02fb264059795a1d086630760fed2f8dc8d2c4e6e7211b17766"
    assert r["matrix"]["total_engineering_transitions"] == 18
    assert r["matrix"]["all_baseline_identity_ok"] is True
    assert r["matrix"]["ledger_sha256"] == "8c001ce92e8fb02fb264059795a1d086630760fed2f8dc8d2c4e6e7211b17766"
    assert r["errors"] == []
    # Ledger exactly 18 entries matching matrix.
    with gzip.open(led_p, "rt") as f:
        led = [json.loads(line) for line in f]
    assert len(led) == 18
    keys = {(e["opening_idx"], e["arm"], e["step"]) for e in led}
    assert keys == {(i, a, s) for i in (257, 288)
                    for a in ("baseline_current", "candidate_readthrough_actual",
                              "candidate_readthrough_material_withheld")
                    for s in range(3)}
    assert r["summary"]["positive_chain_openings"] == [288]
    assert r["summary"]["positive_chain_count"] == 1
    by = {o["opening_idx"]: o for o in r["openings"]}
    assert set(by) == {257, 288}
    for o in by.values():
        assert o["baseline_identity_ok"] is True
    # Opening 257: real material read-through and state consequence, but literal C3 step2 false.
    o257 = by[257]
    assert o257["pre_registered_positive_chain"] is False
    assert o257["c1_material_read"] is True and o257["c4_material_counterfactual"] is True
    assert o257["c5_ok"] is True and len(o257["c2_successor_consequence"]) == 1
    rs = o257["material_read_steps"]
    assert len(rs) == 1 and rs[0]["tick"] == 2244 and rs[0]["actor"] == 0
    assert rs[0]["address"] == 88 and rs[0]["kind"] == "SEAL"
    assert rs[0]["diff_material_reads"] == [[[1, 9], 2, 0]]
    assert rs[0]["writes"] == [[[1, 1], 2], [[1, 101], 2244]]
    c2 = o257["c2_successor_consequence"][0]
    assert c2["step"] == 1 and c2["tick"] == 2244
    assert c2["diff"]["state_diffs_withheld_to_actual"] == [[1, 1, 1, 2], [1, 101, 0, 2244]]
    assert c2["diff"]["seal_equal"] is False
    assert [x["step"] for x in o257["c3_details"] if not x["first_pass_equals_baseline"]] == [2]
    assert all(x["actual_final_contains_first_pass"] for x in o257["c3_details"])
    assert all(x["withheld_first_pass_equals_baseline"] for x in o257["c3_details"])
    assert all(x["accepted_equal_baseline"] and x["rows_equal_baseline"]
               and x["withheld_second_accepted_empty"] and x["withheld_read_diff_zero"]
               for x in o257["c4_details"])
    # Opening 288: pre-registered runner label positive from accepted difference only.
    o288 = by[288]
    assert o288["pre_registered_positive_chain"] is True
    assert o288["c1_material_read"] is True and len(o288["material_read_steps"]) == 3
    assert all(x["tick"] == 4450 and x["actor"] == 1 and x["kind"] == "READ"
               and x["diff_material_reads"] == [[[1, 27], 0, 2]]
               and x["writes"] == [[[1, 4], 2]] for x in o288["material_read_steps"])
    assert o288["c3_old_relations_preserved"] is True
    assert o288["c4_material_counterfactual"] is True
    assert o288["c5_ok"] is True
    # Crucial caveat: across all 3 steps actual vs withheld have identical after digests,
    # identical final rows, no state diffs, same firstfill/seal; only accepted relation list differs at step0.
    for s, d in enumerate(o288["diffs_per_step"]):
        assert d["after_digest_equal"] is True
        assert d["state_diffs_withheld_to_actual"] == []
        assert d["firstfill_equal"] is True and d["seal_equal"] is True and d["relation_changes_equal"] is True
        if s == 0:
            assert d["accepted_equal"] is False
        else:
            assert d["accepted_equal"] is True
    # Boundaries.
    b = r["boundaries"]
    assert b["fixed_inputs_only"] and b["separate_preregistration_commit_before_execution"]
    assert b["no_post_run_extension_or_rerun"] and b["frozen_U1R_unmodified"]
    assert b["independent_candidate_module_only"] and b["stage9_10_not_passed"]
    print("U1H5_TESTS_PASS")


if __name__ == "__main__":
    main()
