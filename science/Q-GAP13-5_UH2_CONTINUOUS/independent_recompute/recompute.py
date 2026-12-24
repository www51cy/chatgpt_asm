#!/usr/bin/env python3
"""D-authorized zero-transition independent recompute for UH-2 continuous prereg.

Authorization: D-UH2-CONTINUOUS-ZERO-VERIFY-01
Audited commit: d986bb4f5b49f23fd67fc2936dd91746f7e742a1
No machine transition is executed.  The audited constructor is run only on an
isolated git-archive checkout; it uses pure preview helpers, not step_uh2/u1r.step.
"""
if not __debug__:
    raise RuntimeError("assertions required")
import ast
import hashlib
import json
import pathlib
import subprocess
import sys

AUTH_ID = "D-UH2-CONTINUOUS-ZERO-VERIFY-01"
AUDITED_COMMIT = "d986bb4f5b49f23fd67fc2936dd91746f7e742a1"
AUDIT_COMMIT = "283bbff638c66054fb5462a9bf4d7c6c338fa37a"
EXPECT_SHA = {
 "bases/U1-R/src/u1r/__init__.py": "c359377aab7371acfc99ce37dd5cdca28d90ddfbf7d38600a543c7679633b686",
 "bases/U1-R/src/u1r/state.py": "aa20dec2b941997ad3fd67b4aa14b88fe9a32c3e08f2a459c3900dd8a221e1c9",
 "bases/U1-R/src/u1r/physics.py": "2814b5ae1523ec64feb053beef6c67d6b6bf9040f8ecdeda04dab9e5d999c1ca",
 "bases/U1-R/src/u1r/relations.py": "431f3f6e51f93496fbaab65633b286a5345ba695ee580feb408c70097df24eeb",
 "bases/U1-R/src/u1r/resources.py": "64ea91b41d8c6b044f673a1301c47c1e373817f52363d9bd6e211f550929ce59",
 "bases/U1-R/src/u1r/transition.py": "fde052e5802c4b6ae91d1b385fe8557b4ab693182412fafac5348d9cd0f28a05",
 "bases/U1-R/src/u1r/observe.py": "ff3adbdb87454ca6c39cc388e3f7b37060b46d4fd0b736d73531a17118d377f4",
 "bases/U1-R/src/u1r/unified_basis_v1.py": "6d29d53d905734f4f379a0689808b459194c6fc67f24e670eddce5088fb8d63c",
 "bases/U1-R/src/u1r/combination_v1.py": "6b4306a8b3297bad335e204a4c8f136bee9ee592dd06345f3fd7b542bfcfec18",
 "artifacts/D09_I08_ORIGIN144/unified/candidate/D04_MICROPROGRAM_CONTRACT.json": "10c07c4bf98bc32165f97db5b9d0e94d84ef0ee5fcda4a402f4812da34a12d4d",
 "design/D04_SHA48_MICROPROGRAM.json": "bb536f149291990824f22defcac6333af5b151636073141d8ef1e3155037b27f",
 "bases/U1-R/src/u1r/unified_history_v2.py": "1802885ae7852492173330d3d039b6ac8072274417b3a0c2356510bd50d5f9e3",
 "artifacts/U1_R_UNIFIED/unified_history_v2/continuous_prereg.json": "8af5928e0224cc18b5f35378a014dba5b4d5b02dea0acf7366a1e8cb313cdfef",
 "artifacts/U1_R_UNIFIED/unified_history_v2/construct_continuous.py": "e40f0f53b99ea1111320aa48378ca8ba54b18335449478c3a96f77caaee2a46e",
 "artifacts/U1_R_UNIFIED/unified_history_v2/run_uh2_continuous_after_admission.py": "f8b9e6483babec64f5c4760fef9f137abf5eabf30cdbf998b577595d360e4bc1",
 "artifacts/U1_R_UNIFIED/unified_history_v2/run_uh2_validation_after_admission.py": "5d1ffe4dd76c40730e11492d767f3524697fb34425b44e6a0294cec76a53e84a",
 "artifacts/U1_R_UNIFIED/unified_history_v2/continuous_pre_execution_verification.json": "bb41b87694d5139ecb5913a0353adfb433a6d31372f2174b7445f39975d3beda",
}
BASE_REL = "artifacts/U1_R_UNIFIED/unified_history_v2"
DOCS = ["README.md", "CHARTER.md", "AGENTS.md", "GOVERNANCE.md", "PROJECT_MAP.md", "CURRENT.md",
        "artifacts/U1_R_UNIFIED/HANDOFF.md"]


def sha(b):
    return hashlib.sha256(b).hexdigest()


def main():
    if len(sys.argv) != 5 or sys.argv[1] != "--isolated-root" or sys.argv[3] != "--outdir":
        raise SystemExit("usage: recompute.py --isolated-root ISO --outdir OUT")
    iso = pathlib.Path(sys.argv[2]).resolve()
    outdir = pathlib.Path(sys.argv[4]).resolve()
    outdir.mkdir(parents=True, exist_ok=True)
    checks = {}
    checks["hashlib_abc_vector"] = sha(b"abc") == "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad"
    # Read required governance docs in isolated audited checkout (hash record).
    docs = {}
    for rel in DOCS:
        p = iso / rel
        docs[rel] = {"exists": p.is_file(), "sha256": sha(p.read_bytes()) if p.is_file() else None}
    checks["required_docs_present"] = all(v["exists"] for v in docs.values())
    # 17 dependency/file identities.
    id_results = {}
    for rel, expected in EXPECT_SHA.items():
        p = iso / rel
        actual = sha(p.read_bytes()) if p.is_file() else None
        id_results[rel] = {"expected": expected, "actual": actual, "match": actual == expected}
    checks["identities_all_match"] = all(v["match"] for v in id_results.values())
    checks["identities_count"] = len(id_results)
    # Static AST call audit: constructor must not call machine transition entries.
    ctor = iso / BASE_REL / "construct_continuous.py"
    tree = ast.parse(ctor.read_text())
    called = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Call):
            if isinstance(node.func, ast.Attribute):
                called.append(node.func.attr)
            elif isinstance(node.func, ast.Name):
                called.append(node.func.id)
    banned = {"step_uh2", "advance_uh2", "step_latent", "advance_latent", "step_cb1", "advance_cb1"}
    banned_calls = sorted(set(called) & banned)
    checks["constructor_ast_banned_calls"] = banned_calls
    checks["constructor_no_banned_call"] = not banned_calls
    # Snapshot prereg bytes, run constructor in isolated checkout only, compare bytes.
    prereg = iso / BASE_REL / "continuous_prereg.json"
    before = prereg.read_bytes()
    proc = subprocess.run([sys.executable, "-B", str(ctor)], cwd=str(iso),
                          capture_output=True, text=True, timeout=60)
    after = prereg.read_bytes()
    log = "command: python3 -B construct_continuous.py\nreturncode: %d\nstdout:\n%s\nstderr:\n%s\n" % (
        proc.returncode, proc.stdout, proc.stderr)
    (outdir / "run.log").write_text(log)
    checks["constructor_returncode"] = proc.returncode
    checks["prereg_regenerated_byte_identical"] = before == after
    checks["regenerated_prereg_sha256"] = sha(after)
    checks["expected_prereg_sha256"] = EXPECT_SHA[f"{BASE_REL}/continuous_prereg.json"]
    checks["regenerated_hash_matches"] = checks["regenerated_prereg_sha256"] == checks["expected_prereg_sha256"]
    data = json.loads(prereg.read_text())
    # Seed diff.
    s1 = data["seeds"]["S_endogenous_cond_chain"]
    s2 = data["seeds"]["S_endogenous_no_table_write"]
    row_diffs, hist_diffs = [], []
    for j in range(3):
        for k in range(102):
            if s1["rows"][j][k] != s2["rows"][j][k]:
                row_diffs.append([j, k, s1["rows"][j][k], s2["rows"][j][k]])
            if s1["history_rows"][j][k] != s2["history_rows"][j][k]:
                hist_diffs.append([j, k, s1["history_rows"][j][k], s2["history_rows"][j][k]])
    checks["seed_diff_rows"] = row_diffs
    checks["seed_diff_history"] = hist_diffs
    checks["single_logical_variable_control"] = row_diffs == [[2, 4, 2, 0]] and hist_diffs == [[2, 4, 2, 0]]
    # Predictions, costs and credit.
    pred_summary = {}
    all_commit = True
    credit_balances = []
    total_calls = 0
    for sid in sorted(data["seeds"]):
        pred_summary[sid] = {}
        for arm in ("candidate", "legacy"):
            arr = []
            for i, p in enumerate(data["static_predictions"][sid][arm], 1):
                total_calls += 1
                all_commit = all_commit and p["status"] == "COMMIT"
                bal = p["charged_cost"] + p["credit_after"] == 53248
                credit_balances.append({"seed": sid, "arm": arm, "step": i,
                                        "charged_cost": p["charged_cost"],
                                        "credit_after": p["credit_after"], "balance_ok": bal})
                arr.append({"step": i, "status": p["status"], "committed_count": p["committed_count"],
                            "relation_changes": p["relation_changes"], "charged_cost": p["charged_cost"],
                            "credit_after": p["credit_after"]})
            pred_summary[sid][arm] = arr
    checks["prediction_records"] = pred_summary
    checks["predictions_all_commit"] = all_commit
    checks["credit_balances"] = credit_balances
    checks["credit_balances_all_ok"] = all(x["balance_ok"] for x in credit_balances)
    checks["fixed_budget_calls"] = data["fixed_budget_calls"]
    checks["prediction_count"] = total_calls
    checks["budget_matches"] = data["fixed_budget_calls"] == total_calls == 8
    # Bindings in runner source constants and constructor no claim/result files.
    runner = (iso / BASE_REL / "run_uh2_continuous_after_admission.py").read_text()
    checks["runner_binds_prereg"] = ("EXPECTED_PREREG_SHA256='8af5928e0224cc18b5f35378a014dba5b4d5b02dea0acf7366a1e8cb313cdfef'" in runner)
    checks["runner_binds_source"] = ("EXPECTED_SOURCE_SHA='1802885ae7852492173330d3d039b6ac8072274417b3a0c2356510bd50d5f9e3'" in runner)
    checks["runner_binds_helper"] = ("BASE_RUNNER_SHA256='5d1ffe4dd76c40730e11492d767f3524697fb34425b44e6a0294cec76a53e84a'" in runner)
    claim = iso / BASE_REL / "UH2_CONTINUOUS_ONE_SHOT_CLAIM.json"
    result = iso / BASE_REL / "continuous_validation_8_result.json"
    checks["claim_file_absent_after_recompute"] = not claim.exists()
    checks["result_file_absent_after_recompute"] = not result.exists()
    other_cont = sorted(p.name for p in (iso / BASE_REL).glob("*CONTINUOUS*ADMISSION*")) + sorted(
        p.name for p in (iso / BASE_REL).glob("*CONTINUOUS*USER*"))
    checks["no_continuous_admission_or_user_files"] = len(other_cont) == 0
    # Isolated tree must not create claim/result anywhere.
    checks["any_claim_in_isolated"] = sorted(str(p.relative_to(iso)) for p in iso.rglob("UH2_CONTINUOUS_ONE_SHOT_CLAIM.json"))
    checks["any_result_in_isolated"] = sorted(str(p.relative_to(iso)) for p in iso.rglob("continuous_validation_8_result.json"))
    # Overall status.
    critical = ["hashlib_abc_vector", "required_docs_present", "identities_all_match",
                "constructor_no_banned_call", "constructor_returncode", "prereg_regenerated_byte_identical",
                "regenerated_hash_matches", "single_logical_variable_control", "predictions_all_commit",
                "credit_balances_all_ok", "budget_matches", "runner_binds_prereg", "runner_binds_source",
                "runner_binds_helper", "claim_file_absent_after_recompute", "result_file_absent_after_recompute",
                "no_continuous_admission_or_user_files"]
    ok = all(bool(checks[k]) and (checks[k] != 0 if k == "constructor_returncode" else True) for k in critical)
    # constructor_returncode bool handling: 0 is falsey; compare separately
    ok = (checks["constructor_returncode"] == 0) and all(bool(checks[k]) for k in critical if k != "constructor_returncode")
    result_obj = {
        "schema": "u1r-uh2-continuous-independent-recompute-v1",
        "authorization_id": AUTH_ID,
        "role": "D independent scientific auditor (per user authorization)",
        "audited_commit": AUDITED_COMMIT,
        "d_audit_commit": AUDIT_COMMIT,
        "evidence_commit_main_at_run": "current repository HEAD when archived",
        "zero_machine_transitions": True,
        "no_final_admission_issued": True,
        "no_user_authorization_inferred": True,
        "status": "PASS_INDEPENDENT_ZERO_TRANSITION_RECOMPUTE" if ok else "FAIL_INDEPENDENT_ZERO_TRANSITION_RECOMPUTE",
        "checks": checks,
        "documents_read": docs,
        "constructor_stdout": proc.stdout,
        "constructor_stderr": proc.stderr,
        "bound_identities": {
            "prereg_sha256": EXPECT_SHA[f"{BASE_REL}/continuous_prereg.json"],
            "source_sha256": EXPECT_SHA["bases/U1-R/src/u1r/unified_history_v2.py"],
            "executor_sha256": EXPECT_SHA[f"{BASE_REL}/run_uh2_continuous_after_admission.py"],
            "helper_runner_sha256": EXPECT_SHA[f"{BASE_REL}/run_uh2_validation_after_admission.py"],
        },
        "boundaries": [
            "Zero-transition verification only; no step_uh2/advance_uh2/u1r.step or machine budget consumed.",
            "No ADMIT_UH2_CONTINUOUS_8 credential issued; final running admission remains independent D work + explicit user authorization.",
            "No wide-character input in this experiment; local internal-cell causal test only, not common Phi/natural formation/9b/10."
        ]
    }
    (outdir / "result.json").write_text(json.dumps(result_obj, sort_keys=True, indent=2, ensure_ascii=False) + "\n")
    print(json.dumps({"status": result_obj["status"], "identities_count": len(id_results),
                      "prediction_count": total_calls, "prereg_sha256": checks["regenerated_prereg_sha256"]}, sort_keys=True))


if __name__ == "__main__":
    main()
