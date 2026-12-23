#!/usr/bin/env python3
"""RM-1: versioned U1-R relation/material program candidate pre-registration.

Builds and statically validates a complete legal U1-R World/HistoryWorld seed
using the unchanged frozen kernel. NO transition is executed here. The
candidate uses only existing program-word operations:
  window 48 word [0,2,0,1] = WRITE (op2, arg1 self target, p=P0, v=R0)
  window 60 word [1,0,0,0] = NEXT0 (op3, arg0)
After accepted WRITE changes program cell 63 (field 72), window 60's material
word becomes [1,0,0,2] = ZERO0 on the next tick. Thus a relation result is
written into the same program/material cells that form future relations; no
new field, bit, unit, or opcode is introduced.
"""
if not __debug__:
    raise RuntimeError("acceptance requires enabled assertions; do not use -O")
import hashlib
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "bases/U1-R/src"))
from u1r import state as st  # noqa: E402

SRC = ROOT / "bases/U1-R/src/u1r"
EXPECTED_SOURCE = {
    "state.py": "aa20dec2b941997ad3fd67b4aa14b88fe9a32c3e08f2a459c3900dd8a221e1c9",
    "physics.py": "2814b5ae1523ec64feb053beef6c67d6b6bf9040f8ecdeda04dab9e5d999c1ca",
    "relations.py": "431f3f6e51f93496fbaab65633b286a5345ba695ee580feb408c70097df24eeb",
    "transition.py": "fde052e5802c4b6ae91d1b385fe8557b4ab693182412fafac5348d9cd0f28a05",
}
FILLER = [2, 1, 0, 0]  # op 7 unsupported-control -> derive returns None
WRITE_WORD = [0, 2, 0, 1]   # op 2 WRITE, arg 1 (self target)
NEXT0_WORD = [1, 0, 0, 0]   # op 3 NEXT0, arg 0


def make_active_row():
    row = [0] * 102
    row[st.E] = 1
    row[st.S] = 2
    row[st.P0] = 63   # target cell index 63 -> absolute row field M+63=72
    row[st.P1] = 0
    row[st.R0] = 2    # WRITE value 2
    row[st.R1] = 0
    row[st.PARENT] = 0
    row[st.CHILD] = 0
    row[st.FAULT] = 0
    row[st.BORN] = 0
    cells = [0] * 92
    # program area cells 48..91: 11 four-trit words
    for base in range(48, 92, 4):
        cells[base:base + 4] = FILLER
    cells[48:52] = WRITE_WORD
    cells[60:64] = NEXT0_WORD
    for i, v in enumerate(cells):
        row[st.M + i] = v
    return tuple(row)


def main(outdir):
    out = pathlib.Path(outdir)
    out.mkdir(parents=True, exist_ok=True)
    src_hashes = {}
    for name, expected in EXPECTED_SOURCE.items():
        actual = hashlib.sha256((SRC / name).read_bytes()).hexdigest()
        if actual != expected:
            raise SystemExit(("source SHA mismatch", name))
        src_hashes[name] = actual

    active = make_active_row()
    rows = (st.free(0), active, st.free(0))
    # Seed history: only cell63 (absolute field72) differs (1 vs 0) to provide
    # a legal nonempty delta so both offered relations are activated on step1.
    hist_rows = [list(r) for r in rows]
    hist_rows[1][st.M + 63] = 1
    history = tuple(tuple(r) for r in hist_rows)
    if not st.legal(rows, 0):
        raise AssertionError("base rows not legal")
    if not st.legal(history, 0):
        raise AssertionError("history rows not legal")
    tape = (st.ABSENT, st.ABSENT, st.ABSENT)
    base = st.World("compat", rows, 0, tape, 0, 0)
    hw = st.HistoryWorld(base, history)  # validates both rows and epoch range
    assert st.HistoryWorld.restore(hw.checkpoint()) == hw
    # zero-step assertions only: no evolve_history / u1r.step called
    prereg = {
        "schema": "u1r-rm1-relation-material-program-prereg-v1",
        "status": "PREREGISTERED_NO_TRANSITION_EXECUTED_PENDING_INDEPENDENT_D",
        "source_sha256": src_hashes,
        "kernel_unchanged": True,
        "checkpoint_roundtrip_exact": True,
        "profile": "compat",
        "tick": 0,
        "tape": [st.ABSENT, st.ABSENT, st.ABSENT],
        "cursor": 0,
        "credit": 0,
        "base_rows": [list(r) for r in rows],
        "history_rows": [list(r) for r in history],
        "initial_world_digest": base.digest(),
        "initial_historyworld_digest": hw.digest(),
        "seed_program": {
            "active_slot": 1,
            "E": 1, "S": 2, "P0": 63, "R0": 2,
            "window48": {"word": WRITE_WORD, "op": 2, "arg": 1, "kind": "WRITE"},
            "window60_initial": {"word": NEXT0_WORD, "op": 3, "arg": 0, "kind": "NEXT0"},
            "window60_after_field72_2": {"word": [1, 0, 0, 2], "op": 3, "arg": 2, "kind": "ZERO0"},
            "filler_word": FILLER,
            "program_windows": list(range(48, 92, 4)),
        },
        "expected_unexecuted_trace": [
            {
                "step": 1,
                "offered_nonempty_windows": [48, 60],
                "accepted_kinds": ["WRITE", "NEXT0"],
                "expected_state_changes": {"1:72": [0, 2], "1:2": [63, 64]},
                "note": "WRITE window48 sets program cell63 (field72) 0->2; NEXT0 window60 sets P0 63->64; history delta field72 from seed history activates both",
            },
            {
                "step": 2,
                "offered_nonempty_windows": [48, 60],
                "window60_word": [1, 0, 0, 2],
                "window60_kind": "ZERO0",
                "accepted_kinds": ["WRITE", "ZERO0"],
                "expected_state_changes": {"1:2": [64, 0]},
                "accepted_noop_writes": ["1:73=2"],
                "note": "program cell63=2 changes window60 word; ZERO0 sets P0 64->0; window48 writes cell64 field73 same value2 no-op (not in relation_changes)",
            },
            {
                "step": 3,
                "offered_nonempty_windows": [48, 60],
                "accepted_kinds": ["WRITE"],
                "expected_state_changes": {"1:9": [0, 2]},
                "note": "P0=0: window48 WRITE writes content cell0 (field9)=2; window60 ZERO0 lacks delta read key so is ineligible",
            },
        ],
        "old_f_preservation": {
            "kernel_unchanged": True,
            "no_new_fields_or_opcodes": True,
            "existing_verify_single_engine_suite_not_rerun_here": True,
            "note": "candidate is a legal U1-R seed/program configuration using frozen kernel; all existing machine laws/ports unchanged",
        },
        "boundary": (
            "RM-1 is an engineering seed/program construction with public preloaded program words; "
            "it is not a natural blank-start origin, not a claimed new mechanism, not proof of "
            "functional evolution. This script performs zero U1-R transitions; execution is "
            "forbidden until independent D admission and explicit authorization."
        ),
    }
    outfile = out / "rm1_prereg.json"
    outfile.write_text(json.dumps(prereg, sort_keys=True, indent=2) + "\n")
    print(json.dumps({k: prereg[k] for k in ("status", "profile", "initial_world_digest",
                                            "initial_historyworld_digest", "boundary")},
                     sort_keys=True, indent=2))


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("usage: construct_rm1.py OUTDIR")
    main(sys.argv[1])
