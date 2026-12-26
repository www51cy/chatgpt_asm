#!/usr/bin/env python3
"""Independent D audit of immutable prereg v1; no native transitions or authorization."""
import ast
import hashlib
import json
import pathlib
import runpy
import subprocess
import sys

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[1]
P = HERE / "jcc1b_native_acceptance_prereg_v1.json"
R = HERE / "run_jcc1b_native_acceptance.py"
A = HERE / "existing_product_enabling_analysis.json"
D = HERE / "jcc1_v60_independent_result.json"
I = HERE / "jcc1b_absent10_prestart_d_verified.json"
CLAIM = HERE / "JCC1B_NATIVE_ONE_SHOT_CLAIM.json"
OUT = HERE / "jcc1b_prereg_v1_independent_result.json"
def sha(b):
    return hashlib.sha256(b).hexdigest()
def canon(x):
    return json.dumps(x, sort_keys=True, separators=(",", ":")).encode()
def checkpoint(x):
    b = canon(x)
    return b'{"image":' + b + b',"sha256":"' + sha(b).encode() + b'"}'
def read(p):
    return json.loads(p.read_bytes())
p, a, d = map(read, (P, A, D))
hashes = {x.name: sha(x.read_bytes()) for x in (P, R, A, D, I)}
assert hashes[P.name] == "a8f8931efb433964820ff20f2b0e349f14488ba2c50724b6923deccd6e25415f"
assert hashes[D.name] == "d7219519a7665f815035cd75f3a3b097e25e95b3de529ae3b149086d8a094f11"
assert hashes[R.name] == p["host_lock"]["locked_runner_sha256"]
assert hashes[A.name] == p["analysis_evidence"]["sha256"]
assert hashes[I.name] == p["initial_checkpoint"]["file_sha256"]
locks = {**p["frozen_files"], **p["analysis_locked_files"], p["analysis_evidence"]["path"]: p["analysis_evidence"]["sha256"]}
for rel, expected in locks.items():
    assert sha((ROOT / rel).read_bytes()) == expected, rel
claim_was_absent = not CLAIM.exists()
assert claim_was_absent
sys.path.insert(0, str(ROOT / "bases/U1-R/src"))
from u1r import unified_history_v2 as uh
forbidden = []
def guard(frame, event, arg):
    if event != "call":
        return
    n = frame.f_code.co_name
    loc = frame.f_code.co_filename.replace("\\", "/")
    if "/u1r/" in loc and (n.startswith(("step", "advance", "_evolve", "evolve", "prepare", "_prepare")) or n in ("_successor", "physical", "_physical")):
        forbidden.append(n)
        raise RuntimeError("native entry forbidden: " + n)
def assertion_message(f):
    try:
        f()
    except AssertionError as ex:
        return str(ex)
    raise AssertionError("expected refusal, not acceptance")
sys.setprofile(guard)
try:
    # Load immutable runner definitions without executing main via __main__.
    runner = runpy.run_path(str(R), run_name="d_audit_dormant")
    main = runner["main"]
    # Actual main must fail before host/authorization checks. No receipt is
    # created, no path to any native transition is exercised.
    argv = sys.argv[:]
    try:
        sys.argv = [str(R), "NO_AUDIT_EXECUTION_OUTPUT", "--execute-after-d-admission",
                    "--d-admission-file", "NO_D_RECEIPT", "--user-authorization-file", "NO_USER_RECEIPT"]
        first_failure = assertion_message(main)
    finally:
        sys.argv = argv
    assert first_failure.startswith("locked runner sha: actual=None expected=")
    # Independently invoke actual comparison for next path gate, even if the
    # previous schema error is corrected; don't modify the runner.
    wrong_root = runner["ROOT"]
    assert wrong_root == ROOT.parent
    path_failure = assertion_message(lambda: runner["eq"](p["initial_checkpoint"]["file"], str(I.relative_to(wrong_root)), "initial checkpoint path"))
    assert path_failure.startswith("initial checkpoint path:")
    assert not CLAIM.exists()
    m = a["unified_organization_dependency_model"]["joint_composition_candidate"]["native_prestart_checkpoint_mapping"]["complete_predicted_native_boundary_chain"]
    controls = []
    for prev in d["native_boundary_mapping_predictions"]:
        label = prev["label"]
        ac = m[label]
        assert ac["native_transition_called"] is False
        assert len(ac["boundaries"]) == len(prev["boundary_images"]) == 11
        assert ac["requested_costs"] == [x["requested_and_charged_cost"] for x in prev["stages"]]
        rows = []
        for idx, (ar, dr) in enumerate(zip(ac["boundaries"], prev["boundary_images"])):
            image = ar["complete_checkpoint_image"]
            assert image == dr["image"]
            cp = checkpoint(image)
            w = uh.restore_uh2(cp)
            assert w.checkpoint() == cp
            assert uh.checkpoint_uh2(w) == cp
            assert sha(cp) == ar["checkpoint_sha256"] == dr["checkpoint_sha256"]
            assert w.digest() == sha(canon(image)) == ar["world_digest"] == dr["world_digest"]
            assert (w.base.tick, w.base.cursor, w.base.credit) == (ar["tick"], ar["cursor"], ar["credit"])
            assert canon(w.image()) == canon(image)
            raw_eq = w.image() == image
            assert not raw_eq
            if label == "JCC1b_W4_synced_H":
                chain = p["predicted_boundary_chain"]
                assert image == chain["boundary_images"][idx]
                assert w.digest() == chain["boundary_world_digests"][idx]
                assert sha(cp) == chain["boundary_checkpoint_sha256"][idx]
                assert ac["requested_costs"] == chain["requested_costs"]
                if idx == 0:
                    assert cp == I.read_bytes()
                # Exact runner equality check fails without a single native call.
                error = assertion_message(lambda: runner["eq"](w.image(), chain["boundary_images"][idx], "complete boundary image"))
                assert error.startswith("complete boundary image:")
            rows.append({"boundary": idx, "world_digest": w.digest(),
                         "checkpoint_sha256": sha(cp), "canonical_native_image_equals_JSON": True,
                         "raw_native_image_equals_JSON": raw_eq,
                         "tick_cursor_credit": [w.base.tick, w.base.cursor, w.base.credit]})
        assert rows[-1]["world_digest"] == prev["end_digest"] == ac["endpoint_world_digest"]
        assert rows[-1]["checkpoint_sha256"] == prev["end_checkpoint_sha256"] == ac["endpoint_checkpoint_sha256"]
        controls.append({"candidate": label, "boundary_matches": 11, "cost_matches": 10,
                         "boundaries": rows, "requested_costs": ac["requested_costs"]})
    assert p["predicted_endpoint"]["world_digest"] == controls[1]["boundaries"][-1]["world_digest"]
    assert p["predicted_endpoint"]["checkpoint_sha256"] == controls[1]["boundaries"][-1]["checkpoint_sha256"]
finally:
    sys.setprofile(None)
assert forbidden == []
refusal = subprocess.run([sys.executable, "-I", "-B", str(R)], capture_output=True, text=True)
assert refusal.returncode != 0 and refusal.stderr.startswith("REFUSED: usage")
assert not CLAIM.exists()
tree = ast.parse(R.read_text())
eq_calls = [n for n in ast.walk(tree) if isinstance(n, ast.Call) and isinstance(n.func, ast.Name) and n.func.id == "eq"]
eq_exprs = [(n.lineno, ast.unparse(n)) for n in eq_calls]
assert not any(any(k in expr for k in ("input_changes", "age_releases", "e['gate']", "boundary_checkpoint_sha256")) for _, expr in eq_exprs)
native = [n for n in ast.walk(tree) if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute) and n.func.attr == "step_uh2"]
assert len(native) == 1
append = [n for n in ast.walk(tree) if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute) and n.func.attr == "append"]
writes = [n for n in ast.walk(tree) if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute) and n.func.attr == "write_text"]
assert len(append) == 1 and len(writes) == 2 and native[0].lineno < append[0].lineno < min(n.lineno for n in writes)
res = {
    "audit": "AUD-991--996",
    "audited_commit": "9dfda356a3d4d15be730a8ea106f83ed1fddfc1d",
    "decision": "LIMITED_ACCEPTANCE_PREDICTIONS__BLOCKED_RUNNER__NO_ADMISSION",
    "native_transitions": 0, "forbidden_entry_calls": forbidden,
    "hashes": hashes, "prereg_file_locks_verified": locks,
    "predictions": controls, "total_complete_boundaries_matched": 22, "total_costs_matched": 20,
    "runner_tests": {
        "no_cli_flags_refused": refusal.returncode != 0, "first_main_refusal": first_failure,
        "second_path_comparison_refused": path_failure.replace(str(ROOT.parent), "<repo-parent>").replace(ROOT.name + "/", "<repo>/"),
        "declared_runner_hash_location": "host_lock.locked_runner_sha256",
        "runner_hash_lookup_location": "locked_runner_sha256",
        "observed_native_representation_mismatch": "22/22 restored boundary images differ under raw Python equality; canonical bytes and checksums match; 11/11 JCC1b exact runner checks reject",
        "eq_checks": sorted(eq_exprs), "native_step_source_line": native[0].lineno,
        "in_memory_append_source_line": append[0].lineno, "result_write_source_lines": sorted(n.lineno for n in writes),
        "assert_input_age_gate": False, "assert_each_boundary_checkpoint_hash": False,
        "claim_before_and_after_absent": True,
        "authorization_created": False
    },
    "limits": "Conditional model/checkpoint predictions only; no observed native event, no natural genesis, no recursion or widechar chain."
}
OUT.write_text(json.dumps(res, sort_keys=True, indent=2) + "\n")
print(res["decision"], "boundaries=22/22 costs=20/20 raw-mismatch=22/22; native=0; locks=", len(locks))
