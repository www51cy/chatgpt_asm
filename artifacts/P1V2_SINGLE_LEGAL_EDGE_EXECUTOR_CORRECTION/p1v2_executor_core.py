#!/usr/bin/env python3
"""P1-v2 staged production/consumer correction core (no native step import/call).

Stages:
  Stage1: qualified current-edge production writes actual source product material
          and records accepted-production ledger with material readback.
  Stage2: joint consumer reads Stage1 actual product material (verified against
          ledger), computes explicit product-type relation V = X_actual + 2*Y_actual
          (not the old coefficient W=P+2Q), writes signed consumer unit and
          consumer product material, and records read/consumer ledger.
All planned candidate writes are checked against real legacy accepted footprint
before application (atomic STOP on protected conflict); credit is explicitly
debited; full evidence bytes are returned for durable export.
"""
from __future__ import annotations
import base64, hashlib, json, sys
from pathlib import Path

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[2]
U1R_SRC = ROOT / 'bases/U1-R/src'
M8_DIR = ROOT / 'artifacts/M8_MINIMAL_UNIT_WHOLE_COMPOSITION'
for p in (str(U1R_SRC), str(M8_DIR)):
    if p not in sys.path:
        sys.path.insert(0, p)
from u1r import state as st
import m8_candidate as m8

P = (0, 2, 2)
Q = (1, 1, 0)
SIDE_MARKERS = tuple(range(84, 90))
CANDIDATE_CREDIT_PER_ASSIGNMENT = 1
MOCK_STUB_NOT_PHYSICS = 'MOCK_STUB_NOT_PHYSICS_CONTROL_ONLY'
ARCHIVED_OLD_P = {(2, 1, 1): [1, 0, 2], (2, 2, 2): [2, 0, 2], (2, 1, 0): [2, 0, 2]}
ARCHIVED_Q = {(2, 1, 1): [0, 0, 1], (2, 2, 2): [1, 2, 1], (2, 1, 0): [0, 2, 2]}


def sha(b):
    return hashlib.sha256(b).hexdigest()


def _mat(hw):
    return list(hw.base.rows[1][st.M:st.BORN])


def _units(mat):
    return sorted(m8.recognize_units(tuple(mat)), key=lambda u: u['base'])


def stage2_read_actual(material, stage1_ledger):
    """Read actual material product cells and bind to Stage1 accepted ledger."""
    mat = tuple(material)
    reads = []
    vals = {}
    for entry in stage1_ledger:
        if not entry.get('accepted'):
            continue
        base = entry['base']
        cells = [base + 8, base + 9, base + 10]
        vals_read = list(mat[c] for c in cells)
        reads.append({'base': base, 'source': entry['source'],
                      'cells': cells, 'values': vals_read,
                      'ledger_values': entry['material_readback']})
        if vals_read != entry['material_readback']:
            return {'ok': False, 'error': 'stage2_material_ledger_mismatch',
                    'reads': reads}
        vals[entry['source']] = tuple(vals_read)
    if 'oldP' not in vals or 'q' not in vals:
        return {'ok': False, 'error': 'stage2_missing_required_accepted_product',
                'reads': reads, 'sources_present': sorted(vals)}
    X, Y = vals['oldP'], vals['q']
    V = tuple((X[i] + 2 * Y[i]) % 3 for i in range(3))
    V_q0 = tuple(X)  # q contribution zero / removed
    return {'ok': True, 'reads': reads, 'X': X, 'Y': Y, 'V': V,
            'V_q0': V_q0, 'relation': 'V = X_actual + 2*Y_actual (product-type; not O1 coefficient W=P+2Q)'}


def run_staged_overlay(state0, legacy_after, legacy_obs, *, mode, block_q=False,
                       force_material_mismatch=False):
    """Plan/validate/apply candidate staged overlay. No u1r.step call here."""
    protected, old_fields, old_material_writes, old_writers = m8._old_footprint(
        state0, legacy_after, legacy_obs)
    R, Rinfo = m8.runtime_operand(state0, legacy_after)
    base_mat = _mat(legacy_after)
    units0 = _units(base_mat)
    stop_base = {
        'mode': mode, 'runtime_R': list(R), 'runtime_info': Rinfo,
        'protected_offsets': sorted(protected),
        'old_material_writes': old_material_writes,
        'physics_execution': mode != MOCK_STUB_NOT_PHYSICS,
    }
    if [u['base'] for u in units0] != [0, 12]:
        return {**stop_base, 'status': 'P1V2_STOP_UNITS_NOT_0_12',
                'recognized': [u['base'] for u in units0]}
    if any(u['p'][0] != 1 for u in units0):
        return {**stop_base, 'status': 'P1V2_STOP_UNIT_NOT_READY'}
    P_live = tuple(units0[0]['p'][1:4])
    Q_live = tuple(units0[1]['p'][1:4])
    if P_live != P or Q_live != Q:
        return {**stop_base, 'status': 'P1V2_STOP_RULE_COEFFS_CHANGED',
                'P_live': list(P_live), 'Q_live': list(Q_live)}
    blank = m8.find_blank_span(tuple(base_mat), units0)
    if blank is None:
        return {**stop_base, 'status': 'P1V2_STOP_NO_BLANK_SPAN'}
    scratch = list(base_mat)
    assignments = []  # (cell, value, stage, unit/source, note)
    stage1_ledger = []
    X = tuple(m8.eval_rule((1,) + P_live, R))
    Y = tuple(m8.eval_rule((1,) + Q_live, R))
    for base, source, rule, expected in ((0, 'oldP', P_live, X), (12, 'q', Q_live, Y)):
        if block_q and source == 'q':
            stage1_ledger.append({'base': base, 'source': source, 'accepted': False,
                                  'reason': 'mock_blocked_q_production'})
            continue
        # production writes product cells + token=0 (4 assignments)
        prod_assign = []
        for j in range(3):
            cell = base + 8 + j
            scratch[cell] = expected[j]
            prog = (cell, expected[j], 'stage1_production', source, 'product')
            assignments.append(prog)
            prod_assign.append(prog)
        scratch[base] = 0
        assignments.append((base, 0, 'stage1_production_token', source, 'token0'))
        readback = tuple(scratch[base + 8 + j] for j in range(3))
        if readback != expected:
            return {**stop_base, 'status': 'P1V2_STOP_PRODUCTION_READBACK_MISMATCH'}
        # feedback: independent expected from actual rule material/R, compares actual readback
        rule_now = tuple(scratch[base + 1:base + 4])
        f_now = tuple(scratch[base + 4:base + 8])
        expected_fb = m8.eval_rule((1,) + rule_now, R)
        if expected_fb != readback or not m8._unit_signed((0,) + rule_now, f_now):
            return {**stop_base, 'status': 'P1V2_STOP_FEEDBACK_MISMATCH',
                    'source': source, 'expected': list(expected_fb), 'actual': list(readback)}
        scratch[base] = 1
        scratch[base + 5] = (f_now[1] + 1) % 3
        assignments.append((base, 1, 'stage1_feedback', source, 'token1'))
        assignments.append((base + 5, scratch[base + 5], 'stage1_feedback', source, 'ack'))
        stage1_ledger.append({
            'base': base, 'source': source, 'accepted': True,
            'rule_coeffs': list(rule_now), 'input_R': list(R),
            'read_window': 'row1_material_product_cells',
            'product_cells': [base + 8, base + 9, base + 10],
            'material_readback': list(readback),
            'writes': [[cell, val] for cell, val, *_ in prod_assign] +
                      [[base, 0], [base, 1], [base + 5, scratch[base + 5]]],
            'material_digest_after': sha(bytes(str(scratch).encode())),
        })
    if block_q:
        return {**stop_base, 'status': 'P1V2_STOP_MISSING_Q_ACCEPTED_PRODUCTION',
                'stage1_ledger': stage1_ledger}
    if force_material_mismatch:
        # mock control only: corrupt actual q product material after Stage1
        scratch[20] = (scratch[20] + 1) % 3
    s2read = stage2_read_actual(scratch, stage1_ledger)
    if not s2read['ok']:
        return {**stop_base, 'status': 'P1V2_STOP_STAGE2_READ_OR_LEDGER',
                'read_error': s2read, 'stage1_ledger': stage1_ledger}
    V = s2read['V']
    V_q0 = s2read['V_q0']
    cp = (1,) + V
    cf = (1, 0, m8.sig_a(cp), m8.sig_b(cp))
    cchk = m8.unit_check(cp, cf, blank)
    stable = [(u['base'], tuple(u['p']), tuple(u['f'])) for u in units0] + [(blank, cp, cf)]
    marks = m8.org_markers(stable)
    consumer_assign = []
    scratch[blank:blank + 4] = cp
    for i in range(4):
        assignments.append((blank + i, cp[i], 'stage2_consumer_form', 'consumer', 'p'))
    for i in range(4):
        scratch[blank + 4 + i] = cf[i]
        assignments.append((blank + 4 + i, cf[i], 'stage2_consumer_form', 'consumer', 'f'))
    scratch[blank + 11] = cchk
    assignments.append((blank + 11, cchk, 'stage2_consumer_form', 'consumer', 'check'))
    for cell, val in zip(SIDE_MARKERS, marks):
        scratch[cell] = val
        assignments.append((cell, val, 'stage2_consumer_form', 'consumer', 'marker'))
    rec_form = [u['base'] for u in _units(scratch)]
    if rec_form != [0, 12, blank]:
        return {**stop_base, 'status': 'P1V2_STOP_CONSUMER_NOT_RECOGNIZED',
                'recognized': rec_form, 'stage1_ledger': stage1_ledger}
    cons_prod = m8.eval_rule(cp, R)
    q0_prod = m8.eval_rule((1,) + V_q0, R)
    q_sensitive = cons_prod != q0_prod
    if not q_sensitive:
        return {**stop_base, 'status': 'P1V2_STOP_NEGATIVE_Q_INSENSITIVE',
                'stage1_ledger': stage1_ledger, 'V': list(V),
                'consumer_product': list(cons_prod), 'q_removed_product': list(q0_prod),
                'q_changes_consumer_product': False}
    # consumer production product + token0
    for j in range(3):
        scratch[blank + 8 + j] = cons_prod[j]
        assignments.append((blank + 8 + j, cons_prod[j], 'stage2_consumer_production', 'consumer', 'product'))
    scratch[blank] = 0
    assignments.append((blank, 0, 'stage2_consumer_production', 'consumer', 'token0'))
    actual_cons = tuple(scratch[blank + 8 + j] for j in range(3))
    if actual_cons != cons_prod:
        return {**stop_base, 'status': 'P1V2_STOP_CONSUMER_PRODUCTION_READBACK'}
    # consumer feedback independent material expected + token/ack
    rule_now = tuple(scratch[blank + 1:blank + 4])
    f_now = tuple(scratch[blank + 4:blank + 8])
    expected_fb = m8.eval_rule((1,) + rule_now, R)
    if expected_fb != actual_cons or not m8._unit_signed((0,) + rule_now, f_now):
        return {**stop_base, 'status': 'P1V2_STOP_CONSUMER_FEEDBACK_MISMATCH'}
    scratch[blank] = 1
    scratch[blank + 5] = (f_now[1] + 1) % 3
    assignments.append((blank, 1, 'stage2_consumer_feedback', 'consumer', 'token1'))
    assignments.append((blank + 5, scratch[blank + 5], 'stage2_consumer_feedback', 'consumer', 'ack'))
    stage2_ledger = {
        'reads': s2read['reads'], 'source_binding': 'Stage1 accepted production material readback',
        'X': list(s2read['X']), 'Y': list(s2read['Y']),
        'relation': s2read['relation'], 'V': list(V), 'V_q0': list(V_q0),
        'consumer_base': blank, 'consumer_p': list(cp), 'consumer_f': list(cf),
        'setup_cells': [blank + i for i in range(8)] + [blank + 11, *SIDE_MARKERS],
        'consumer_product': list(cons_prod), 'q_removed_product': list(q0_prod),
        'q_changes_consumer_product': q_sensitive,
        'writes': [[c, v] for c, v, stage, src, note in assignments if stage.startswith('stage2')],
    }
    planned_cells = sorted({c for c, *_ in assignments})
    conflicts = sorted(set(planned_cells) & protected)
    if conflicts:
        return {**stop_base, 'status': 'P1V2_STOP_PROTECTED_CONFLICT_ATOMIC',
                'protected_conflict_cells': conflicts,
                'planned_cells': planned_cells, 'planned_assignments': len(assignments),
                'stage1_ledger': stage1_ledger, 'stage2_ledger': stage2_ledger}
    legacy_credit = int(legacy_after.base.credit)
    cost = len(assignments) * CANDIDATE_CREDIT_PER_ASSIGNMENT
    if legacy_credit < cost:
        return {**stop_base, 'status': 'P1V2_STOP_INSUFFICIENT_CREDIT',
                'legacy_credit': legacy_credit, 'candidate_cost': cost,
                'planned_assignments': len(assignments), 'unique_cells': len(planned_cells)}
    credit_after = legacy_credit - cost
    rows = [list(r) for r in legacy_after.base.rows]
    rows[1][st.M:st.BORN] = scratch
    rows_t = tuple(tuple(r) for r in rows)
    legal = st.legal(rows_t, legacy_after.base.tick)
    if not legal:
        return {**stop_base, 'status': 'P1V2_STOP_POST_ILLEGAL'}
    post_base = st.World(legacy_after.base.profile, rows_t, legacy_after.base.tick,
                         legacy_after.base.tape, legacy_after.base.cursor, credit_after)
    post = st.HistoryWorld(post_base, legacy_after.history)
    post_cp = post.checkpoint()
    restored = st.HistoryWorld.restore(post_cp)
    if restored.digest() != post.digest():
        return {**stop_base, 'status': 'P1V2_STOP_CHECKPOINT_RESTORE_FAIL'}
    rec_final = [u['base'] for u in _units(scratch)]
    if rec_final != [0, 12, blank]:
        return {**stop_base, 'status': 'P1V2_STOP_FINAL_RECOGNITION',
                'recognized_final': rec_final}
    # old accepted fields preservation from _old_footprint: final values equal legacy_after values
    old_fields_ok = True
    for f in old_fields:
        j, col = int(f['field'][0]), int(f['field'][1])
        if rows_t[j][col] != legacy_after.base.rows[j][col]:
            old_fields_ok = False
            break
    # post row scope / old footprint material offsets preserved
    rows_scope_ok = (rows_t[0] == legacy_after.base.rows[0] and
                     rows_t[2] == legacy_after.base.rows[2])
    protected_preserved = all(scratch[o] == base_mat[o] for o in protected)
    archived_applicable = R in ARCHIVED_OLD_P
    oldP_arch_ok = (not archived_applicable) or (list(X) == ARCHIVED_OLD_P[R])
    q_arch_ok = (not archived_applicable) or (list(Y) == ARCHIVED_Q[R])
    completed = (legal and old_fields_ok and rows_scope_ok and protected_preserved and
                 restored.digest() == post.digest() and q_sensitive and
                 oldP_arch_ok and q_arch_ok and credit_after >= 0)
    result = {
        'status': 'P1V2_COMPLETED' if completed else 'P1V2_STOP_POST_CHECK_FAIL',
        'mode': mode,
        'physics_execution': mode != MOCK_STUB_NOT_PHYSICS,
        'runtime_R': list(R), 'runtime_info': Rinfo,
        'protected_offsets': sorted(protected),
        'old_material_writes': old_material_writes,
        'old_accepted_fields_preserved': old_fields_ok,
        'post_row_scope_ok': rows_scope_ok,
        'protected_material_preserved': protected_preserved,
        'state_legal': legal,
        'post_checkpoint_restore': restored.digest() == post.digest(),
        'recognized_final': rec_final,
        'P_live': list(P_live), 'Q_live': list(Q_live),
        'stage1_ledger': stage1_ledger,
        'stage2_ledger': stage2_ledger,
        'oldP_product': list(X), 'q_product': list(Y),
        'V_product_relation': list(V), 'V_q0': list(V_q0),
        'consumer_product': list(cons_prod), 'q_removed_product': list(q0_prod),
        'q_changes_consumer_product': q_sensitive,
        'archived_R_applicable': archived_applicable,
        'archived_oldP_match': oldP_arch_ok, 'archived_q_match': q_arch_ok,
        'planned_cells': planned_cells,
        'unique_material_cells': len(planned_cells),
        'explicit_assignment_count': len(assignments),
        'assignments': [[c, v, stg, src, note] for c, v, stg, src, note in assignments],
        'resource_cost': {
            'legacy_credit': legacy_credit,
            'candidate_credit_per_assignment': CANDIDATE_CREDIT_PER_ASSIGNMENT,
            'candidate_cost': cost,
            'credit_after': credit_after,
            'GRANT': st.GRANT,
            'd04_closed': False,
            'note': 'explicit abstract credit debit per assignment; unique cells=%d, explicit assignments=%d; not D04 proof' % (len(planned_cells), len(assignments)),
        },
        'post_digest': post.digest(),
        'post_checkpoint_sha256': sha(post_cp),
        'post_checkpoint_bytes_b64': base64.b64encode(post_cp).decode(),
        'post_material': scratch,
    }
    return result


def completion_gate(result, *, mode):
    """Fail-closed COMPLETED gate used on any result; rejects insensitive q etc."""
    required_true = [
        'state_legal', 'post_checkpoint_restore', 'old_accepted_fields_preserved',
        'post_row_scope_ok', 'protected_material_preserved', 'q_changes_consumer_product',
        'archived_oldP_match', 'archived_q_match',
    ]
    if result.get('status') not in ('P1V2_COMPLETED',):
        return result
    for k in required_true:
        if result.get(k) is not True:
            out = dict(result)
            out['status'] = 'P1V2_STOP_NEGATIVE_COMPLETION_GATE_FAIL'
            out['failed_check'] = k
            return out
    return result
