#!/usr/bin/env python3
"""P1 single-edge joint W=P+2Q candidate implementation (pre-registration only).

No native transition is executed unless this module is called with the explicit
one-shot authorization token by a separately authorized user/A run.  The P1
checker only calls preflight()/confirms unauthorized calls fail before step.
"""
from __future__ import annotations
import hashlib, sys
from pathlib import Path

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[2]
U1R_SRC = ROOT / 'bases/U1-R/src'
M8_DIR = ROOT / 'artifacts/M8_MINIMAL_UNIT_WHOLE_COMPOSITION'
for p in (str(U1R_SRC), str(M8_DIR)):
    if p not in sys.path:
        sys.path.insert(0, p)
from u1r import state as st
import u1r
import m8_candidate as m8

HERE = Path(__file__).resolve().parent
PRESTATE_PATH = HERE / 'p1_prestate_checkpoint.json'
EXPECTED_PRESTATE_SHA256 = '7bc61ec7a4ba94d20bdde912fe49592ea53d2b296061c64cc939e62bf8c7179a'
AUTH_TOKEN = 'A_USER_ONE_SHOT_P1_EDGE_AUTHORIZATION_REQUIRED'
P = (0, 2, 2)
Q = (1, 1, 0)
SIDE_MARKERS = tuple(range(84, 90))


def _sha(b):
    return hashlib.sha256(b).hexdigest()


def load_prestate():
    raw = PRESTATE_PATH.read_bytes()
    if _sha(raw) != EXPECTED_PRESTATE_SHA256:
        raise ValueError('prestate SHA256 mismatch')
    return st.HistoryWorld.restore(raw), raw


def preflight():
    """No-step static legality/qualification of the fixed synthetic prestate."""
    hw, raw = load_prestate()
    material = tuple(hw.base.rows[1][st.M:st.BORN])
    units = sorted(m8.recognize_units(material), key=lambda u: u['base'])
    u0 = [u for u in units if u['base'] == 0]
    u1 = [u for u in units if u['base'] == 12]
    ok = (
        len(units) == 2 and len(u0) == 1 and len(u1) == 1 and
        tuple(u0[0]['p']) == (1,) + P and tuple(u1[0]['p']) == (1,) + Q and
        all(material[b + 8 + j] == m8.HOLE for b in (0, 12) for j in range(3)) and
        st.legal(hw.base.rows, hw.base.tick)
    )
    return {
        'ok': ok, 'prestate_sha256': _sha(raw),
        'digest': hw.digest(), 'tick': hw.base.tick,
        'cursor': hw.base.cursor, 'credit': hw.base.credit,
        'units': [u['base'] for u in units],
        'P': list(u0[0]['p'][1:4]) if u0 else None,
        'Q': list(u1[0]['p'][1:4]) if u1 else None,
        'product_cells_all_HOLE': all(material[b + 8 + j] == m8.HOLE for b in (0, 12) for j in range(3)),
        'checkpoint_roundtrip': st.HistoryWorld.restore(raw).digest() == hw.digest(),
    }


def execute_one_authorized_edge(authorization=None):
    """ONE bounded native edge, only with explicit separate authorization.

    Without the exact token this raises before any u1r.step call.  Authorized
    execution is atomic with respect to candidate writes: all planned candidate
    cells are checked against the real legacy accepted footprint before any
    candidate write; any conflict returns structured STOP, never overwrites a
    protected offset, never retries/steps again.
    """
    if authorization != AUTH_TOKEN:
        raise PermissionError('separate A/user one-shot authorization required; P1 pre-registration does not authorize native run')
    pre = preflight()
    if not pre['ok']:
        return {'status': 'P1_STOP_PREFLIGHT_FAIL', 'preflight': pre}
    raw = PRESTATE_PATH.read_bytes()
    try:
        state0 = st.HistoryWorld.restore(raw)
    except Exception as e:
        return {'status': 'P1_STOP_PRESTATE_INVALID', 'error': type(e).__name__ + ': ' + str(e)}
    try:
        legacy_after, legacy_obs = u1r.step(state0)
    except Exception as e:
        return {'status': 'P1_STOP_LEGACY_EXCEPTION', 'error': type(e).__name__ + ': ' + str(e)}
    protected, old_fields, old_material_writes, old_writers = m8._old_footprint(
        state0, legacy_after, legacy_obs)
    R, Rinfo = m8.runtime_operand(state0, legacy_after)
    mat0 = list(legacy_after.base.rows[1][st.M:st.BORN])
    units = sorted(m8.recognize_units(tuple(mat0)), key=lambda u: u['base'])
    if [u['base'] for u in units] != [0, 12]:
        return {'status': 'P1_STOP_UNITS_NOT_TWO_BASES_0_12',
                'recognized': [u['base'] for u in units], 'runtime_R': list(R),
                'protected_offsets': sorted(protected)}
    P_live = tuple(units[0]['p'][1:4])
    Q_live = tuple(units[1]['p'][1:4])
    ready = units[0]['p'][0] == 1 and units[1]['p'][0] == 1
    if not ready or P_live != P or Q_live != Q:
        return {'status': 'P1_STOP_PRODUCTION_QUALIFICATION_OR_RULE_CHANGED',
                'ready': ready, 'P_live': list(P_live), 'Q_live': list(Q_live),
                'runtime_R': list(R), 'protected_offsets': sorted(protected)}
    blank = m8.find_blank_span(tuple(mat0), units)
    if blank is None:
        return {'status': 'P1_STOP_NO_BLANK_SPAN', 'runtime_R': list(R),
                'protected_offsets': sorted(protected)}
    # Plan oldP/q accepted current-edge production, feedback, joint consumer
    # formation, consumer production/feedback entirely before candidate writes.
    old_prod = {b: m8.eval_rule(tuple(u['p']), R) for b, u in zip((0, 12), units)}
    W = tuple((P_live[i] + 2 * Q_live[i]) % 3 for i in range(3))
    cp = (1,) + W
    cf = (1, 0, m8.sig_a(cp), m8.sig_b(cp))
    cchk = m8.unit_check(cp, cf, blank)
    stable = [(0, (1,) + P, tuple(units[0]['f'])),
              (12, (1,) + Q, tuple(units[1]['f'])),
              (blank, cp, cf)]
    marks = m8.org_markers(stable)
    cons_prod = m8.eval_rule(cp, R)
    q0_prod = m8.eval_rule((1,) + P_live, R)
    planned_cells = set()
    for b in (0, 12):
        planned_cells.update([b + 8, b + 9, b + 10, b, b + 5])
    planned_cells.update(range(blank, blank + 8))
    planned_cells.add(blank + 11)
    planned_cells.update(SIDE_MARKERS)
    planned_cells.update([blank + 8, blank + 9, blank + 10, blank, blank + 5])
    conflicts = sorted(planned_cells & protected)
    if conflicts:
        return {'status': 'P1_STOP_PROTECTED_CONFLICT_ATOMIC',
                'protected_conflict_cells': conflicts,
                'protected_offsets': sorted(protected),
                'runtime_R': list(R)}
    # Atomic candidate write block (all planned cells verified unprotected).
    for b in (0, 12):
        prod = old_prod[b]
        for j in range(3):
            mat0[b + 8 + j] = prod[j]
        mat0[b] = m8.TOKEN_READY
        mat0[b + 5] = (mat0[b + 5] + 1) % 3
    for i in range(4):
        mat0[blank + i] = cp[i]
        mat0[blank + 4 + i] = cf[i]
    mat0[blank + 11] = cchk
    for cell, v in zip(SIDE_MARKERS, marks):
        mat0[cell] = v
    for j in range(3):
        mat0[blank + 8 + j] = cons_prod[j]
    mat0[blank] = m8.TOKEN_READY
    mat0[blank + 5] = (mat0[blank + 5] + 1) % 3
    rec = m8.recognize_units(tuple(mat0))
    feedback_ok = (
        tuple(mat0[0 + 8 + j] for j in range(3)) == old_prod[0] and
        tuple(mat0[12 + 8 + j] for j in range(3)) == old_prod[12] and
        tuple(mat0[blank + 8 + j] for j in range(3)) == cons_prod)
    rows = [list(r) for r in legacy_after.base.rows]
    rows[1][st.M:st.BORN] = mat0
    rows_t = tuple(tuple(r) for r in rows)
    legal = st.legal(rows_t, legacy_after.base.tick)
    post = None
    post_digest = None
    post_cp_sha = None
    if legal:
        post_base = st.World(legacy_after.base.profile, rows_t, legacy_after.base.tick,
                             legacy_after.base.tape, legacy_after.base.cursor,
                             legacy_after.base.credit)
        post = st.HistoryWorld(post_base, legacy_after.history)
        post_digest = post.digest()
        post_cp_sha = _sha(post.checkpoint())
    return {
        'status': 'P1_ONE_EDGE_COMPLETED' if (legal and feedback_ok) else 'P1_STOP_POSTFAIL',
        'runtime_R': list(R), 'runtime_info': Rinfo,
        'protected_offsets': sorted(protected),
        'old_material_writes': old_material_writes,
        'P_live': list(P_live), 'Q_live': list(Q_live), 'W': list(W),
        'oldP_product': list(old_prod[0]),
        'q_product': list(old_prod[12]),
        'consumer_product': list(cons_prod),
        'q_removed_W': list(P_live),
        'q_removed_consumer_product': list(q0_prod),
        'q_changes_consumer_product': q0_prod != cons_prod,
        'feedback_ok': feedback_ok,
        'recognized_final': [u['base'] for u in rec],
        'all_product_cells_non_HOLE': all(
            all(mat0[b + 8 + j] in (0, 1, 2) for j in range(3)) for b in (0, 12, blank)),
        'state_legal': legal,
        'post_digest': post_digest,
        'post_checkpoint_sha256': post_cp_sha,
        'candidate_write_assignments': len(planned_cells),
        'native_step_calls': 1,
    }
