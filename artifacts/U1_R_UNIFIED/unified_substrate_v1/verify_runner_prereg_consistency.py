#!/usr/bin/env python3
"""Zero-transition consistency check: US-1 runner comparator vs prereg predictions.

No machine transition is executed.  Loads the hash-bound prereg, validates its
sanity constraints, and feeds synthetic event/world objects shaped from each
static prediction through the runner's compare_step.  Also asserts the runner
no longer contains duplicated hard-coded expected relation kinds/costs.
"""
if not __debug__:
    raise RuntimeError("assertions required")
import hashlib
import importlib.util
import json
import pathlib
import sys
from types import SimpleNamespace

HERE = pathlib.Path(__file__).resolve().parent
PREREG = HERE / "candidate_prereg.json"
RUNNER = HERE / "run_us1_validation_after_admission.py"


def load_runner():
    spec = importlib.util.spec_from_file_location("us1_runner", RUNNER)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def main():
    raw = PREREG.read_bytes()
    sha = hashlib.sha256(raw).hexdigest()
    data = json.loads(raw)
    runner = load_runner()
    assert sha == runner.EXPECTED_PREREG_SHA256
    runner.validate_prereg_sanity(data, sha)
    text = RUNNER.read_text()
    for forbidden in ('"WRITE_CHILD"', 'e["charged_cost"]', 'ev["charged_cost"]',
                      '"committed_participating"'):
        assert forbidden not in text, ("duplicated/stale runner literal", forbidden)
    checked = 0
    steps = []
    for sid in sorted(data["seeds"]):
        if sid in data["static_chain_predictions"]:
            preds = data["static_chain_predictions"][sid]
        else:
            preds = {arm: [data["static_predictions"][sid][arm]]
                     for arm in ("candidate", "legacy")}
        for arm in ("candidate", "legacy"):
            for step, pred in enumerate(preds[arm], 1):
                ev = {
                    "status": pred["status"],
                    "offered": pred["offered"],
                    "accepted": pred["accepted"],
                    "conflict": pred["conflict"],
                    "relation_changes": pred["relation_changes"],
                    "activation": pred["activation"],
                    "cost": pred["charged_cost"],
                    "base_cost": pred["cost_components"]["base_cost"],
                    "history_fixed_cost": pred["cost_components"]["history_fixed_cost"],
                    "compare_cost": pred["cost_components"]["compare_cost"],
                }
                if arm == "candidate":
                    ev["dependencies"] = runner.expected_dependencies(pred)
                after = SimpleNamespace(
                    base=SimpleNamespace(rows=pred["rows_out"],
                                         credit=pred["credit_after"]),
                    history=pred["history_next"],
                )
                runner.compare_step(f"{sid}.{arm}.s{step}", ev, after, pred, arm)
                checked += 1
                steps.append({"seed": sid, "arm": arm, "step": step})
    result = {
        "schema": "u1r-us1-runner-prereg-consistency-v1",
        "zero_machine_transitions": True,
        "status": "PASS_RUNNER_PREREG_CONSISTENT",
        "prereg_sha256": sha,
        "source_sha256": runner.EXPECTED_SOURCE_SHA,
        "runner_sha256": hashlib.sha256(RUNNER.read_bytes()).hexdigest(),
        "prediction_steps_checked": checked,
        "steps": steps,
        "checks": [
            "prereg schema/seeds/budget/zero-calls/relation-kind sanity",
            "runner uses prereg expected values, no duplicated WRITE_CHILD/charged_cost/committed_participating literals",
            "compare_step accepts all prereg-shaped synthetic events for both arms and chain steps",
        ],
    }
    out = HERE / "runner_prereg_consistency_result.json"
    out.write_text(json.dumps(result, sort_keys=True, indent=2) + "\n")
    print(json.dumps({"status": result["status"],
                      "prediction_steps_checked": checked,
                      "runner_sha256": result["runner_sha256"]}, sort_keys=True))


if __name__ == "__main__":
    main()
