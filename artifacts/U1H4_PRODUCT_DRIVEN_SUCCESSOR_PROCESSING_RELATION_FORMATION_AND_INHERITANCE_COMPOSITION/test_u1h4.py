#!/usr/bin/env python3
"""Static tests for U1H4 pre-registered bounded engineering result; no machine re-execution."""
from __future__ import annotations

import gzip
import hashlib
import json
import sys
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def sha_file(path):
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def main():
    result_path = HERE / "u1h4_result.json"
    ledger_path = HERE / "u1h4_events.jsonl.gz"
    res = json.loads(result_path.read_text())
    assert res["status"] == "U1H4_PREREGISTERED_BOUNDED_CHAIN_POSITIVE"
    assert res["natural_run"] is False and res["ready_to_run"] is False
    assert res["old_algebra_rerun"] is False
    assert res["pins"]["g1_ok"] is True and res["pins"]["sources_ok"] is True
    assert res["matrix"]["total_engineering_transitions"] == 72
    assert res["matrix"]["steps_per_arm"] == 3
    assert res["matrix"]["arms"] == ["baseline_current", "candidate_actual", "candidate_control0"]
    assert len(res["matrix"]["openings"]) == 8
    assert [o["idx"] for o in res["matrix"]["openings"]] == [8, 240, 256, 264, 272, 288, 296, 304]
    assert res["matrix"]["all_baseline_identity_ok"] is True
    assert res["matrix"]["ledger_sha256"] == "829f09af1845ca1f37d70e81e2ef5ebdf8a3728f638f650e883fc5127d5f6a30"
    assert sha_file(ledger_path) == res["matrix"]["ledger_sha256"]
    assert sha_file(result_path) == "e754c621b29cc8e00ad616594a36d6f710c21298a59d35db892667ccd219f2d2"
    # Ledger: exactly 72 entries covering matrix once.
    entries = []
    with gzip.open(ledger_path, "rt") as f:
        for line in f:
            entries.append(json.loads(line))
    assert len(entries) == 72
    seen = set()
    for e in entries:
        key = (e["opening_idx"], e["arm"], e["step"])
        assert key not in seen
        seen.add(key)
        assert e["arm"] in res["matrix"]["arms"]
        assert 0 <= e["step"] < 3
    assert len(seen) == 72
    # All opening baseline identities true; only opening 240 positive.
    assert res["summary"]["positive_chain_openings"] == [240]
    assert res["summary"]["positive_chain_count"] == 1
    for r in res["openings"]:
        assert r["baseline_identity_ok"] is True
        assert r["pre_registered_positive_chain"] == (r["opening_idx"] == 240)
        if r["opening_idx"] != 240:
            assert not r["pre_registered_positive_chain"]
    r = [o for o in res["openings"] if o["opening_idx"] == 240][0]
    assert r["opening"]["profile"] == "compat" and r["opening"]["tick"] == 353
    # Baseline == control0 state digests for opening 240 all steps.
    for s in range(3):
        b = r["arm_summaries"]["baseline_current"][s]["event"]["after"]
        c = r["arm_summaries"]["candidate_control0"][s]["event"]["after"]
        assert b == c
    # Exact chain facts.
    a0 = r["arm_summaries"]["candidate_actual"][0]["event"]
    a1 = r["arm_summaries"]["candidate_actual"][1]["event"]
    a2 = r["arm_summaries"]["candidate_actual"][2]["event"]
    c1 = r["arm_summaries"]["candidate_control0"][1]["event"]
    c2ev = r["arm_summaries"]["candidate_control0"][2]["event"]
    assert a0["tick"] == 354 and a0["P0_after"] == [0, 0, 0]
    assert a1["tick"] == 355 and a1["P0_after"] == [2, 0, 0] and c1["P0_after"] == [0, 0, 0]
    assert a1["relation_changes"] == [[[0, 2], 0, 2], [[0, 4], 2, 1], [[1, 9], 3, 2]]
    assert a1["firstfill"] == [[1, 0, 2]]
    assert any(z["actor"] == 0 and z["kind"] == "WRITE" and z["address"] == 56 and
               [[[0, 2], 2], [[1, 9], 2]] in [z["writes"]] for z in a1["accepted"])
    assert a2["tick"] == 356 and a2["P0_after"] == [3, 0, 0] and c2ev["P0_after"] == [0, 0, 0]
    assert a2["relation_changes"] == [[[0, 2], 2, 3], [[1, 11], 3, 1]]
    assert a2["firstfill"] == [[1, 2, 1]]
    assert c2ev["relation_changes"] == [[[1, 9], 2, 1]]
    assert c2ev["firstfill"] == []
    d = r["diff_per_step"]
    assert d[1]["P0_diff_rows"] == [0]
    assert d[1]["accepted_write_values_diff"] == [{
        "actual": [[[0, 2], 2], [[1, 9], 2]],
        "control": [[[0, 2], 0], [[1, 9], 2]],
        "key": [0, 56, "WRITE"],
    }]
    assert d[1]["non_P0_R0_state_diffs"] == []
    assert d[2]["P0_diff_rows"] == [0]
    assert d[2]["non_P0_R0_state_diffs"] == [[1, 9, 1, 2], [1, 11, 3, 1]]
    assert d[2]["firstfill_diff"] == {"actual": [[1, 2, 1]], "control": [], "equal": False}
    assert d[2]["relation_changes_equal"] is False
    assert len(r["c1_product_address_steps"]) == 2
    assert r["c1_product_address_steps"][0]["step"] == 1
    assert r["c1_product_address_steps"][0]["material_write_value"] == 2
    assert len(r["c2_successor_consumption_diffs"]) == 1
    assert r["c2_successor_consumption_diffs"][0]["source_step"] == 1
    assert r["c2_successor_consumption_diffs"][0]["diff_step"] == 2
    assert len(r["old_production_same_actual_control"]) >= 1
    # Candidate source present outside frozen tree; frozen source unchanged pins.
    assert sha_file(HERE / "candidate/candidate_wpc1.py") == "4967574da652e9faf6d779c52e85a03fd164c4bdf7280c952f33270cdf44cef6"
    assert sha_file(HERE / "U1H4_CONTRACT.md") == "2ab236d192cf7cdd8136e39591209a814b6f21021479a956cf230b8a8ba25f6f"
    assert "p + contribution" in (HERE / "candidate/candidate_wpc1.py").read_text()
    # Boundaries.
    b = res["boundaries"]
    assert b["fixed_inputs_only"] and b["pre_registered_before_run"]
    assert b["no_search_or_extension"] and b["no_natural_original_opening_or_natural_lineage"]
    assert b["frozen_U1R_unmodified"] and b["candidate_independent_module_only"]
    assert b["stage9_10_not_passed"]
    assert b["result_is_bounded_engineering_evidence_not_new_whole_machine_or_natural"] is True
    json.loads(json.dumps(res, allow_nan=False))
    print("U1H4_TESTS_PASS")


if __name__ == "__main__":
    main()
