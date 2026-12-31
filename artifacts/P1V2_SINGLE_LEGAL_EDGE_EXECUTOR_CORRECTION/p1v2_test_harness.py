#!/usr/bin/env python3
"""Isolated non-physics test harness for P1-v2 control-flow only.

Uses a stub step function (never u1r.step) and temporary claim roots.  All
results are labelled MOCK_STUB_NOT_PHYSICS_CONTROL_ONLY and are not machine
execution or capability evidence.
"""
from __future__ import annotations
import json, sys
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
U1R_SRC = ROOT / 'bases/U1-R/src'
M8_DIR = ROOT / 'artifacts/M8_MINIMAL_UNIT_WHOLE_COMPOSITION'
for p in (str(HERE), str(U1R_SRC), str(M8_DIR)):
    if p not in sys.path:
        sys.path.insert(0, p)
from u1r import state as st
import p1v2_executor as ex
import p1v2_executor_core as core

PRESTATE_PATH = ROOT / ex.PRESTATE_REL


def prepare_claim_root(root, sentinel_state='UNCONSUMED', sentinel_id='p1v2-mock-sentinel-001'):
    root = Path(root)
    root.mkdir(parents=True, exist_ok=True)
    doc = ex._sentinel_expected_fields()
    doc.update({'sentinel_id': sentinel_id, 'state': sentinel_state})
    (root / 'sentinel.json').write_text(json.dumps(doc, sort_keys=True) + '\n', encoding='utf-8')
    return root


def prestate_bytes():
    return PRESTATE_PATH.read_bytes()


def make_identity_stub():
    calls = {'count': 0}
    def stub(state0):
        calls['count'] += 1
        return st.HistoryWorld.restore(prestate_bytes()), {'accepted': []}
    return stub, calls


def make_protected_conflict_stub():
    calls = {'count': 0}
    raw = prestate_bytes()
    hw = st.HistoryWorld.restore(raw)
    val = hw.base.rows[1][st.M + 84]
    def stub(state0):
        calls['count'] += 1
        obs = {'accepted': [{'actor': 0, 'address': 0, 'kind': 'WRITE',
                             'word': [0, 0, 0, 0],
                             'writes': [[[1, st.M + 84], val]]}]}
        return st.HistoryWorld.restore(raw), obs
    return stub, calls


def make_exception_stub():
    calls = {'count': 0}
    def stub(state0):
        calls['count'] += 1
        raise RuntimeError('mock_stub_failure')
    return stub, calls


def run_mock(claim_root, stub):
    return ex.execute_edge_with_step(stub, claim_root, ex.AUTH_TOKEN, ex.MOCK_MODE)
