#!/usr/bin/env python3
"""Execution harness for RM-1; refuses to run without explicit D flag.

This file is a pre-registered runner only. It performs no action on import.
After independent D admission and explicit user authorization, run:
    python3 -I -B run_rm1_after_admission.py PREREG_JSON OUT_JSON --execute-after-d-admission
No natural run is authorized by this file.
"""
if not __debug__:
    raise RuntimeError("acceptance requires enabled assertions; do not use -O")
import hashlib
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "bases/U1-R/src"))
from u1r import state as st, step as u1r_step  # noqa: E402


def main():
    if len(sys.argv) != 5 or sys.argv[3] != "--execute-after-d-admission":
        raise SystemExit("REFUSED: requires PREREG OUT --execute-after-d-admission after D admission")
    prereg_path, out_path = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2])
    data = json.loads(prereg_path.read_text())
    if data.get("schema") != "u1r-rm1-relation-material-program-prereg-v1":
        raise SystemExit("unexpected prereg schema")
    for name, expected in data["source_sha256"].items():
        raw = (ROOT / "bases/U1-R/src/u1r" / name).read_bytes()
        if hashlib.sha256(raw).hexdigest() != expected:
            raise SystemExit(("source hash mismatch", name))
    base = st.World(data["profile"], tuple(tuple(r) for r in data["base_rows"]),
                    data["tick"], tuple(data["tape"]), data["cursor"], data["credit"])
    hw = st.HistoryWorld(base, tuple(tuple(r) for r in data["history_rows"]))
    if hw.digest() != data["initial_historyworld_digest"]:
        raise AssertionError("seed digest mismatch")
    if st.HistoryWorld.restore(hw.checkpoint()) != hw:
        raise AssertionError("checkpoint restore mismatch")
    events = []
    for step in (1, 2, 3):
        before = hw
        hw, ev = u1r_step(hw)
        accepted_kinds = [r["kind"] for r in ev["accepted"]]
        changes = ev["relation_changes"]
        offered_windows = sorted({(r["address"], r["kind"]) for r in ev["offered"]})
        events.append({"step": step, "tick": ev["tick"], "status": ev["status"],
                       "accepted_kinds": accepted_kinds, "offered": offered_windows,
                       "relation_changes": changes,
                       "after_digest": hw.digest(),
                       "checkpoint_restore_exact": st.HistoryWorld.restore(hw.checkpoint()) == hw})
    out = {"schema": "u1r-rm1-execution-result-v1", "events": events,
           "expected_trace": data["expected_unexecuted_trace"],
           "executed": True, "boundary": data["boundary"]}
    out_path.write_text(json.dumps(out, sort_keys=True, indent=2) + "\n")
    print(json.dumps(out, sort_keys=True, indent=2))


if __name__ == "__main__":
    main()
