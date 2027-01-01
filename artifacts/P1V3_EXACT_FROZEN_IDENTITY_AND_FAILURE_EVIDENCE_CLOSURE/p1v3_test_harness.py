#!/usr/bin/env python3
"""Isolated non-physics test harness for P1-v3 control-flow/fault injection only."""
from __future__ import annotations
import json, socket, sys
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
U1R_SRC = ROOT / 'bases/U1-R/src'
M8_DIR = ROOT / 'artifacts/M8_MINIMAL_UNIT_WHOLE_COMPOSITION'
P1V2_DIR = ROOT / 'artifacts/P1V2_SINGLE_LEGAL_EDGE_EXECUTOR_CORRECTION'
for p in (str(HERE), str(U1R_SRC), str(M8_DIR), str(P1V2_DIR)):
    if p not in sys.path:
        sys.path.insert(0, p)
from u1r import state as st
import p1v3_executor as ex

PRESTATE_PATH = ROOT / ex.PRESTATE_REL


def prestate_bytes():
    return PRESTATE_PATH.read_bytes()


def prepare_claim_root(root, *, sentinel_state='UNCONSUMED', sentinel_id='p1v3-mock-sentinel-001',
                       approved_commit=None, approved_host=None,
                       approved_authority='MOCK_TEST_AUTHORITY_NOT_NATIVE'):
    root = Path(root)
    root.mkdir(parents=True, exist_ok=True)
    doc = ex._sentinel_expected_fields()
    doc.update({
        'sentinel_id': sentinel_id,
        'state': sentinel_state,
        'approved_reviewed_commit': approved_commit if approved_commit is not None else ex.current_git_head(),
        'approved_host': approved_host if approved_host is not None else socket.gethostname(),
        'approved_authority': approved_authority,
    })
    (root / 'sentinel.json').write_text(json.dumps(doc, sort_keys=True) + '\n', encoding='utf-8')
    return root


def make_identity_stub():
    calls = {'count': 0}
    raw = prestate_bytes()
    def stub(state0):
        calls['count'] += 1
        return st.HistoryWorld.restore(raw), {'accepted': []}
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


class LegacyCheckpointFailProxy:
    """Proxy around a real stub-returned state whose checkpoint() raises; mock only."""
    def __init__(self, state):
        self._state = state
        self.base = state.base
        self.history = state.history
    def digest(self):
        return self._state.digest()
    def checkpoint(self):
        raise RuntimeError('mock_legacy_checkpoint_export_failure')


def make_legacy_checkpoint_fail_stub():
    calls = {'count': 0}
    raw = prestate_bytes()
    def stub(state0):
        calls['count'] += 1
        return LegacyCheckpointFailProxy(st.HistoryWorld.restore(raw)), {'accepted': []}
    return stub, calls


def run_mock(claim_root, stub):
    return ex.execute_edge_with_step(stub, claim_root, ex.AUTH_TOKEN, ex.MOCK_MODE)
