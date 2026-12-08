#!/usr/bin/env python3
"""Driver: run each p0_matrix case in its own process and record real exit codes.

For each case name this spawns
    python3 p0_matrix.py --case NAME
captures stdout/stderr/returncode, and aggregates a matrix. Exit 0 iff every
case returned 0 (expected outcome achieved). MiniPool only: zero machine steps.

Run from the repository root:
    PYTHONPATH=engineering/interfaces python3 \
        artifacts/U1_FUTURE_STATE_CLOSURE/corrective_round_29/run_p0_cases.py
"""
from __future__ import annotations

import json
import os
import pathlib
import subprocess
import sys

HERE = pathlib.Path(__file__).resolve().parent
MATRIX = HERE / "p0_matrix.py"

ORDER = [
    "pos_multi_group_from_start",
    "pos_multi_group_from_middle",
    "neg_single_run_id",
    "neg_single_interior_endpoint",
    "neg_single_segment_rows",
    "neg_single_final_boundary",
    "mal_group_gap",
    "mal_group_overlap",
    "mal_ordinal",
    "mal_rows_manifest",
    "mal_endpoint_file",
    "mal_run_id_file",
]


def main():
    env = dict(os.environ)
    if "PYTHONPATH" not in env:
        env["PYTHONPATH"] = str(HERE.parents[3] / "engineering" / "interfaces")
    cases = []
    for name in ORDER:
        proc = subprocess.run(
            [sys.executable, str(MATRIX), "--case", name],
            capture_output=True, text=True, env=env,
        )
        parsed = None
        try:
            parsed = json.loads(proc.stdout)
        except Exception:  # noqa: BLE001 - keep raw if not JSON
            parsed = None
        cases.append({
            "case": name,
            "exit_code": proc.returncode,
            "outcome": (parsed or {}).get("outcome"),
            "expected": (parsed or {}).get("expected"),
            "message": (parsed or {}).get("message"),
            "ok": bool((parsed or {}).get("ok")) and proc.returncode == 0,
            "stderr": proc.stderr.strip() or None,
        })
    all_ok = all(c["ok"] for c in cases)
    report = {
        "fixture": "P0_MATRIX",
        "machine_steps": 0,
        # Task decision-HEAD (§29 authorization) vs. the interface baseline that
        # introduced the multi-group bug reproduced here.
        "task_input_head": "d2283964d3d67eb11a2273f0ea5ef3adaac42c6c",
        "interface_baseline_commit": "4d073ec5e94fca40a5324042df6496dd1f0dc57a",
        "cases": cases,
        "all_ok": all_ok,
        "passed": sum(1 for c in cases if c["ok"]),
        "total": len(cases),
    }
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0 if all_ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
