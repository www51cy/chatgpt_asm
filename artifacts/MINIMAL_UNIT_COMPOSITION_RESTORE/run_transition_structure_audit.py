#!/usr/bin/env python3
"""Run the restored historical transition-structure audit on the frozen input.

The restored original script expects brw_behavior_merge_results.json beside it;
stage a temporary copy with the frozen snapshot input, execute without network,
and archive stdout and hashes. No machine/natural run.
"""
import hashlib
import json
import pathlib
import shutil
import subprocess
import sys
import tempfile

ROOT = pathlib.Path(__file__).resolve().parents[2].resolve()
HERE = pathlib.Path(__file__).resolve().parent
SCRIPT = HERE / "scripts/brw_transition_structure_audit.py"
INPUT = ROOT / "bases/MINIMAL_UNIT/tmp/brw_behavior_merge_results.json"


def main(out_json):
    out_json = pathlib.Path(out_json).resolve()
    out_txt = out_json.with_name("transition_structure_audit_output.txt")
    with tempfile.TemporaryDirectory() as td:
        td = pathlib.Path(td)
        shutil.copy2(SCRIPT, td / SCRIPT.name)
        shutil.copy2(INPUT, td / INPUT.name)
        cp = subprocess.run(
            [sys.executable, "-B", "-I", str(td / SCRIPT.name)],
            cwd=td, text=True, capture_output=True, timeout=300,
        )
    out_txt.write_text(cp.stdout)
    result = {
        "schema": "brw-transition-structure-audit-run-v1",
        "role": "A preserved-run record; not an independent D audit",
        "source_script_sha256": hashlib.sha256(SCRIPT.read_bytes()).hexdigest(),
        "frozen_input_path": str(INPUT.relative_to(ROOT)),
        "frozen_input_sha256": hashlib.sha256(INPUT.read_bytes()).hexdigest(),
        "returncode": cp.returncode,
        "stderr": cp.stderr,
        "all_checks_pass": "TRANSITION STRUCTURE AUDIT: ALL CHECKS PASS" in cp.stdout,
        "stdout_path": str(out_txt.relative_to(ROOT)),
        "stdout_sha256": hashlib.sha256(cp.stdout.encode()).hexdigest(),
        "boundary": "Finite BR-W frozen-snapshot script replay; no machine/natural run or new mechanism proof.",
    }
    out_json.write_text(json.dumps(result, sort_keys=True, indent=2) + "\n")
    if cp.returncode != 0 or not result["all_checks_pass"]:
        raise SystemExit(f"transition audit failed: rc={cp.returncode} stderr={cp.stderr}")
    print(json.dumps(result, sort_keys=True, indent=2))


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("usage: run_transition_structure_audit.py OUT_JSON")
    main(sys.argv[1])
