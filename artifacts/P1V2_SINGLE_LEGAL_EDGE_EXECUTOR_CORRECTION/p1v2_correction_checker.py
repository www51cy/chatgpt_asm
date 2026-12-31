#!/usr/bin/env python3
"""P1-v2 zero-native correction checker: one-shot receipt, staged production
consumption, full evidence/resource closure, single-buffer archive gate.

Only isolated non-physics stub/mock calls are used for control flow; u1r.step
is monkeypatched to a forbidden function and must remain uncalled.
"""
from __future__ import annotations
import base64, gzip, hashlib, json, os, shutil, sys, tempfile
from pathlib import Path

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
U1R_SRC = ROOT / 'bases/U1-R/src'
M8_DIR = ROOT / 'artifacts/M8_MINIMAL_UNIT_WHOLE_COMPOSITION'
K1_DIR = ROOT / 'artifacts/K1_CONTRIBUTION_PRESERVING_RECOMBINATION'
for p in (str(HERE), str(U1R_SRC), str(M8_DIR), str(K1_DIR)):
    if p not in sys.path:
        sys.path.insert(0, p)
from u1r import state as st
import u1r
import m8_candidate as m8
import k1_contribution_checker as k1
import p1v2_executor as ex
import p1v2_executor_core as core
import p1v2_test_harness as har

ARCHIVE = ROOT / 'artifacts/U1_R_G1/world.jsonl.gz'
MANIFEST = HERE / 'p1v2_pin_manifest.json'
EXECUTOR = HERE / 'p1v2_executor.py'
HARNESS = HERE / 'p1v2_test_harness.py'
TEMPLATE = HERE / 'p1v2_claim_sentinel_template.json'
EXPECTED_MANIFEST_SHA = 'ed6483244d24c5a69997a1c0b6a072e8870e37a3680ee3f981ed8c2bc88daacc'
EXPECTED_EXECUTOR_SHA = '8d585dfb9bed9ab288275969af49f223e36c81aa4c1fa6f714c181f892215286'
EXPECTED_TEMPLATE_SHA = '1a03a6f524c0423d9aed443686bded8ef7ea7739e7def60d6b01caadf3546136'
EXPECTED_HARNESS_SHA = hashlib.sha256((HERE / 'p1v2_test_harness.py').read_bytes()).hexdigest()


def sha(b):
    return hashlib.sha256(b).hexdigest()


def load_pins():
    try:
        man = k1.strict_json_loads(MANIFEST.read_text())
    except Exception:
        return None
    return man.get('files', {})


MANIFEST_FILES = load_pins() or {}
PINS = {ROOT / rel: h for rel, h in MANIFEST_FILES.items()}
PINS[MANIFEST] = EXPECTED_MANIFEST_SHA
PINS[EXECUTOR] = EXPECTED_EXECUTOR_SHA
PINS[HARNESS] = EXPECTED_HARNESS_SHA
PINS[TEMPLATE] = EXPECTED_TEMPLATE_SHA


def evidence_check(root):
    root = Path(root)
    files = {}
    for p, pin in PINS.items():
        rel = str(p.relative_to(ROOT))
        target = root / rel
        exists = target.is_file()
        size = target.stat().st_size if exists else 0
        h = sha(target.read_bytes()) if exists else None
        files[rel] = {'exists_nonempty': bool(exists and size > 0),
                      'sha_ok': h == pin,
                      'ok': bool(exists and size > 0 and h == pin)}
    return {'ok': all(v['ok'] for v in files.values()),
            'file_count': len(files), 'files': files}


def strict_archive_load_single_buffer(path):
    """Single-read verified archive loader (no TOCTOU re-read)."""
    try:
        p = Path(path)
        if not p.is_file():
            return None, {'ok': False, 'error': 'archive_missing'}
        raw = p.read_bytes()
        if len(raw) == 0:
            return None, {'ok': False, 'error': 'archive_empty'}
        if sha(raw) != k1.ARCHIVE_GZ:
            return None, {'ok': False, 'error': 'archive_gzip_sha_mismatch'}
        logical = gzip.decompress(raw)
        if sha(logical) != k1.ARCHIVE_LOG:
            return None, {'ok': False, 'error': 'archive_logical_sha_mismatch'}
        rows = [k1.strict_json_loads(l) for l in logical.decode('utf-8').splitlines()]
        keys = {(r['tick'], r['before'], r['after']) for r in rows}
        if len(rows) != 320 or len(keys) != 320:
            return None, {'ok': False, 'error': 'archive_row_keys'}
        return rows, {'ok': True, 'bytes_read_once': len(raw),
                      'gzip_sha256': sha(raw), 'logical_sha256': sha(logical),
                      'rows': len(rows), 'unique_keys': len(keys)}
    except Exception as e:
        return None, {'ok': False, 'error': type(e).__name__ + ': ' + str(e)}


def test_llm_mock_controls():
    results = {}
    # 1. Positive mock control + durable one-shot repeat + evidence export.
    with tempfile.TemporaryDirectory() as td:
        root = har.prepare_claim_root(Path(td) / 'claim')
        stub, calls = har.make_identity_stub()
        r1 = har.run_mock(root, stub)
        r2 = har.run_mock(root, stub)
        ev_files = r1.get('evidence_files', {})
        stable_ev_files = {k: v for k, v in ev_files.items() if k != 'result.json'}
        stable_ev_files['result.json_present_on_disk'] = 'result.json' in ev_files
        evdir = Path(r1.get('evidence_dir', ''))
        evidence_on_disk = all((evdir / n).is_file() for n in
                               ('prestate.checkpoint', 'legacy_after.checkpoint',
                                'legacy_obs.json', 'poststate.checkpoint', 'result.json'))
        pre_cp = (evdir / 'prestate.checkpoint').read_bytes() if evidence_on_disk else b''
        legacy_cp = (evdir / 'legacy_after.checkpoint').read_bytes() if evidence_on_disk else b''
        post_cp = (evdir / 'poststate.checkpoint').read_bytes() if evidence_on_disk else b''
        cp_restore_ok = False
        try:
            cp_restore_ok = (st.HistoryWorld.restore(pre_cp).digest() == r1.get('pin_check', {}).get('prestate_digest') and
                             st.HistoryWorld.restore(legacy_cp) is not None and
                             st.HistoryWorld.restore(post_cp).digest() == r1.get('post_digest'))
        except Exception:
            cp_restore_ok = False
        # delete receipt_a/delete sentinel/corrupt controls on this consumed root
        (root / 'receipt_a.json').unlink(missing_ok=True)
        r_del_receipt = har.run_mock(root, stub)
        sent_path = root / 'sentinel.json'
        sent_bytes = sent_path.read_bytes()
        sent_path.unlink(missing_ok=True)
        r_del_sentinel = har.run_mock(root, stub)
        sent_path.write_text('{corrupt', encoding='utf-8')
        r_corrupt = har.run_mock(root, stub)
        results['positive_and_durability'] = {
            'first_status': r1.get('status'), 'second_status': r2.get('status'),
            'mode': r1.get('mode'), 'physics_execution': r1.get('physics_execution'),
            'step_function_calls': calls['count'], 'native_step_calls': r1.get('native_step_calls'),
            'stage1_ledger_entries': len(r1.get('stage1_ledger', [])),
            'stage1_all_accepted': all(e.get('accepted') for e in r1.get('stage1_ledger', [])),
            'stage2_reads': r1.get('stage2_ledger', {}).get('reads'),
            'stage2_relation': r1.get('stage2_ledger', {}).get('relation'),
            'X': r1.get('oldP_product'), 'Y': r1.get('q_product'),
            'V': r1.get('V_product_relation'), 'consumer_product': r1.get('consumer_product'),
            'q_removed_product': r1.get('q_removed_product'),
            'q_changes_consumer_product': r1.get('q_changes_consumer_product'),
            'state_legal': r1.get('state_legal'), 'post_checkpoint_restore': r1.get('post_checkpoint_restore'),
            'old_accepted_fields_preserved': r1.get('old_accepted_fields_preserved'),
            'post_row_scope_ok': r1.get('post_row_scope_ok'),
            'protected_material_preserved': r1.get('protected_material_preserved'),
            'recognized_final': r1.get('recognized_final'),
            'resource_cost': r1.get('resource_cost'),
            'unique_material_cells': r1.get('unique_material_cells'),
            'explicit_assignment_count': r1.get('explicit_assignment_count'),
            'evidence_files': stable_ev_files, 'evidence_on_disk': evidence_on_disk,
            'checkpoints_restorable': cp_restore_ok,
            'receipt_a_deleted_status': r_del_receipt.get('status'),
            'sentinel_deleted_status': r_del_sentinel.get('status'),
            'sentinel_deleted_error': r_del_sentinel.get('error'),
            'sentinel_corrupted_status': r_corrupt.get('status'),
            'no_additional_stub_calls_after_tamper': calls['count'] == 1,
            'mock_evidence_export_example': {
                'prestate_checkpoint_b64': base64.b64encode(pre_cp).decode() if pre_cp else None,
                'legacy_after_checkpoint_b64': base64.b64encode(legacy_cp).decode() if legacy_cp else None,
                'poststate_checkpoint_b64': base64.b64encode(post_cp).decode() if post_cp else None,
                'legacy_obs': {'accepted': []},
                'stage1_ledger': r1.get('stage1_ledger'),
                'stage2_ledger': r1.get('stage2_ledger'),
                'note': 'mock control evidence only; NOT physics/native result',
            },
        }
    # 2. Forged receipt pre-existing before first call.
    with tempfile.TemporaryDirectory() as td:
        root = har.prepare_claim_root(Path(td) / 'claim')
        (root / 'receipt_a.json').write_text('{"forged":true}', encoding='utf-8')
        stub, calls = har.make_identity_stub()
        r = har.run_mock(root, stub)
        results['forged_receipt'] = {'status': r.get('status'),
                                     'claim_error': r.get('claim_error'),
                                     'stub_calls': calls['count']}
    # 3. Forged sentinel candidate hash / wrong authorization.
    with tempfile.TemporaryDirectory() as td:
        root = har.prepare_claim_root(Path(td) / 'claim')
        doc = json.loads((root / 'sentinel.json').read_text())
        doc['candidate_executor_sha256'] = '0' * 64
        (root / 'sentinel.json').write_text(json.dumps(doc), encoding='utf-8')
        stub, calls = har.make_identity_stub()
        r = har.run_mock(root, stub)
        wrong_auth = None
        try:
            ex.execute_edge_with_step(stub, root, 'wrong-token', ex.MOCK_MODE)
            wrong_auth = 'accepted'
        except PermissionError:
            wrong_auth = 'PermissionError'
        results['forged_sentinel_auth'] = {
            'tampered_sentinel_status': r.get('status'),
            'tampered_sentinel_error': r.get('error'),
            'wrong_auth_exception': wrong_auth,
            'stub_calls': calls['count'],
        }
    # 4. Exception after step must consume and leave evidence; repeat rejected.
    with tempfile.TemporaryDirectory() as td:
        root = har.prepare_claim_root(Path(td) / 'claim')
        stub, calls = har.make_exception_stub()
        r1 = har.run_mock(root, stub)
        r2 = har.run_mock(root, stub)
        results['exception_consumes'] = {
            'first_status': r1.get('status'), 'second_status': r2.get('status'),
            'stub_calls': calls['count'],
            'evidence_present': bool(r1.get('evidence_files')) and
                                Path(r1.get('evidence_dir', '')).is_dir(),
        }
    # 5. Protected-footprint conflict atomic STOP and consumed.
    with tempfile.TemporaryDirectory() as td:
        root = har.prepare_claim_root(Path(td) / 'claim')
        stub, calls = har.make_protected_conflict_stub()
        r1 = har.run_mock(root, stub)
        r2 = har.run_mock(root, stub)
        results['protected_conflict'] = {
            'first_status': r1.get('status'),
            'conflict_cells': r1.get('protected_conflict_cells'),
            'stage1_ledger_present': len(r1.get('stage1_ledger', [])) == 2,
            'second_status': r2.get('status'), 'stub_calls': calls['count'],
        }
    # 6. Staged production controls directly on fixed prestate (mock, no step).
    raw = har.prestate_bytes()
    hw = st.HistoryWorld.restore(raw)
    R, _ = m8.runtime_operand(hw, hw)
    blocked = core.run_staged_overlay(hw, hw, {'accepted': []},
                                      mode=ex.MOCK_MODE, block_q=True)
    mismatch = core.run_staged_overlay(hw, hw, {'accepted': []},
                                       mode=ex.MOCK_MODE, force_material_mismatch=True)
    # completion gate insensitive control on positive mock result shape
    fake_result = {
        'status': 'P1V2_COMPLETED', 'state_legal': True, 'post_checkpoint_restore': True,
        'old_accepted_fields_preserved': True, 'post_row_scope_ok': True,
        'protected_material_preserved': True, 'q_changes_consumer_product': False,
        'archived_oldP_match': True, 'archived_q_match': True,
    }
    gate = core.completion_gate(fake_result, mode=ex.MOCK_MODE)
    results['staged_controls'] = {
        'blocked_q_status': blocked.get('status'),
        'blocked_q_has_no_q_accepted': all(not e.get('accepted') for e in
                                           blocked.get('stage1_ledger', []) if e.get('source') == 'q'),
        'material_mismatch_status': mismatch.get('status'),
        'material_mismatch_error': (mismatch.get('read_error') or {}).get('error'),
        'insensitive_completion_gate_status': gate.get('status'),
        'insensitive_completion_failed_check': gate.get('failed_check'),
    }
    # 7. Mock mode refuses real u1r.step; production wrong auth refused.
    real_step_guard = None
    with tempfile.TemporaryDirectory() as td:
        root = har.prepare_claim_root(Path(td) / 'claim')
        try:
            ex.execute_edge_with_step(u1r.step, root, ex.AUTH_TOKEN, ex.MOCK_MODE)
            real_step_guard = 'accepted'
        except PermissionError:
            real_step_guard = 'PermissionError'
    wrong_prod = None
    try:
        ex.execute_one_shot('wrong-token')
        wrong_prod = 'accepted'
    except PermissionError:
        wrong_prod = 'PermissionError'
    results['entry_guards'] = {
        'mock_mode_refuses_real_u1r_step': real_step_guard,
        'production_wrong_auth': wrong_prod,
        'live_sentinel_absent': not (ex.FIXED_CLAIM_ROOT / 'sentinel.json').exists(),
        'template_present': ex.SENTINEL_TEMPLATE_PATH.is_file(),
    }
    return results


def main_with_archive(path):
    rows, gate = strict_archive_load_single_buffer(path)
    if rows is None:
        return {'task': 'P1V2_SINGLE_LEGAL_EDGE_ONE_SHOT_EXECUTOR_AND_ACCEPTED_PRODUCTION_CONSUMER_CORRECTION',
                'role': 'B/C/Codex', 'natural_run': False, 'ready_to_run': False,
                'native_step_calls': 0, 'archive_gate': gate,
                'status': 'P1V2_ARCHIVE_GATE_FAIL'}
    return core_main(rows, gate)


def core_main(rows, arch_gate):
    ev = evidence_check(ROOT)
    dom = k1.strict_domain_controls(rows[0]['image'])
    # monkeypatch real u1r.step to forbidden during all mock tests
    orig_step = getattr(u1r, 'step', None)
    forbidden_calls = {'count': 0}
    def forbidden(*a, **k):
        forbidden_calls['count'] += 1
        raise AssertionError('real u1r.step called during zero-native P1-v2 checker')
    u1r.step = forbidden
    try:
        ctr = test_llm_mock_controls()
    finally:
        if orig_step is not None:
            u1r.step = orig_step
    with tempfile.TemporaryDirectory() as td:
        td = Path(td)
        miss = strict_archive_load_single_buffer(td / 'missing.gz')
        first = td / 'first.jsonl.gz'
        with gzip.open(ARCHIVE, 'rt') as f:
            line = f.readline()
        with gzip.open(first, 'wt', encoding='utf-8') as f:
            f.write(line)
        first_res = strict_archive_load_single_buffer(first)
        empty = td / 'empty.gz'; empty.write_bytes(b'')
        empty_res = strict_archive_load_single_buffer(empty)
        unrelated = td / 'unrelated.gz'; unrelated.write_text('unrelated')
        unrel_res = strict_archive_load_single_buffer(unrelated)
        ev_empty = evidence_check(td / 'empty_root')
        neg = {
            'actual_archive_gate_ok': arch_gate.get('ok') is True and arch_gate.get('rows') == 320,
            'missing_archive_structured_fail': miss[1].get('error') == 'archive_missing',
            'first_row_only_archive_structured_fail': first_res[1].get('ok') is False,
            'empty_archive_structured_fail': empty_res[1].get('error') == 'archive_empty',
            'unrelated_archive_structured_fail': unrel_res[1].get('ok') is False,
            'empty_evidence_root_rejected': ev_empty['ok'] is False,
        }
    pos = ctr.get('positive_and_durability', {})
    entry = ctr.get('entry_guards', {})
    staged = ctr.get('staged_controls', {})
    ctr_ok = (
        pos.get('first_status') == 'P1V2_COMPLETED' and
        pos.get('second_status') == 'P1V2_ALREADY_CONSUMED' and
        pos.get('mode') == ex.MOCK_MODE and pos.get('physics_execution') is False and
        pos.get('step_function_calls') == 1 and pos.get('native_step_calls') == 0 and
        pos.get('stage1_ledger_entries') == 2 and pos.get('stage1_all_accepted') is True and
        pos.get('q_changes_consumer_product') is True and
        pos.get('state_legal') and pos.get('post_checkpoint_restore') and
        pos.get('old_accepted_fields_preserved') and pos.get('post_row_scope_ok') and
        pos.get('protected_material_preserved') and
        pos.get('recognized_final') == [0, 12, 24] and
        pos.get('evidence_on_disk') and pos.get('checkpoints_restorable') and
        pos.get('receipt_a_deleted_status') == 'P1V2_ALREADY_CONSUMED' and
        pos.get('sentinel_deleted_status') == 'P1V2_SENTINEL_INVALID_OR_MISSING' and
        pos.get('sentinel_deleted_error') == 'sentinel_missing' and
        pos.get('sentinel_corrupted_status') == 'P1V2_SENTINEL_INVALID_OR_MISSING' and
        pos.get('no_additional_stub_calls_after_tamper') is True and
        pos.get('resource_cost', {}).get('candidate_cost') == 33 and
        pos.get('resource_cost', {}).get('credit_after') == 53248 - 33)
    ctr_ok = ctr_ok and pos.get('unique_material_cells') == 28 and pos.get('explicit_assignment_count') == 33
    forged = ctr.get('forged_receipt', {})
    fsent = ctr.get('forged_sentinel_auth', {})
    exc = ctr.get('exception_consumes', {})
    prot = ctr.get('protected_conflict', {})
    ctr_ok = ctr_ok and (
        forged.get('status') == 'P1V2_CLAIM_FAIL_CLOSED' and forged.get('stub_calls') == 0 and
        fsent.get('tampered_sentinel_status') == 'P1V2_SENTINEL_INVALID_OR_MISSING' and
        fsent.get('wrong_auth_exception') == 'PermissionError' and fsent.get('stub_calls') == 0 and
        exc.get('first_status') == 'P1V2_STOP_LEGACY_EXCEPTION' and
        exc.get('second_status') == 'P1V2_ALREADY_CONSUMED' and exc.get('stub_calls') == 1 and
        exc.get('evidence_present') is True and
        prot.get('first_status') == 'P1V2_STOP_PROTECTED_CONFLICT_ATOMIC' and
        prot.get('conflict_cells') == [84] and prot.get('second_status') == 'P1V2_ALREADY_CONSUMED' and
        prot.get('stub_calls') == 1 and
        staged.get('blocked_q_status') == 'P1V2_STOP_MISSING_Q_ACCEPTED_PRODUCTION' and
        staged.get('blocked_q_has_no_q_accepted') is True and
        staged.get('material_mismatch_status') == 'P1V2_STOP_STAGE2_READ_OR_LEDGER' and
        staged.get('material_mismatch_error') == 'stage2_material_ledger_mismatch' and
        staged.get('insensitive_completion_gate_status') == 'P1V2_STOP_NEGATIVE_COMPLETION_GATE_FAIL' and
        staged.get('insensitive_completion_failed_check') == 'q_changes_consumer_product' and
        entry.get('mock_mode_refuses_real_u1r_step') == 'PermissionError' and
        entry.get('production_wrong_auth') == 'PermissionError' and
        entry.get('live_sentinel_absent') is True and entry.get('template_present') is True and
        forbidden_calls['count'] == 0)
    eng_ok = (ev['ok'] and all(neg.values()) and
              dom['all_d_h1_11_rejected'] and dom['all_extra_type_negatives_rejected'] and
              dom['all_nonfinite_rejected'] and dom['duplicate_key_rejected'] and
              dom['frozen_historyworld_restore_legal'])
    ok = eng_ok and ctr_ok
    manifest_pins = {str((ROOT / rel).relative_to(ROOT)): h for rel, h in MANIFEST_FILES.items()}
    return {
        'task': 'P1V2_SINGLE_LEGAL_EDGE_ONE_SHOT_EXECUTOR_AND_ACCEPTED_PRODUCTION_CONSUMER_CORRECTION',
        'role': 'B/C/Codex',
        'deliverable_kind': 'zero-native P1-v2 corrected executor: durable consumed-before-step claim, staged accepted-production consumer, full evidence/credit closure, single-buffer archive gate; isolated non-physics mock tests only',
        'natural_run': False, 'ready_to_run': False,
        'native_step_calls': 0, 'real_u1r_step_forbidden_calls': forbidden_calls['count'],
        'physics_execution': False,
        'evidence_gate': {
            'pins': ev, 'archive_gate': arch_gate,
            'engineering_negative_controls': neg,
            'strict_state_controls': dom,
            'manifest_pin_count': len(MANIFEST_FILES),
            'ok': eng_ok,
        },
        'mock_control_tests': ctr,
        'correction_summary': {
            'D_P1_01': 'Durable sentinel+dual receipts created/fsynced and sentinel rewritten CONSUMED before any pin/prestate/step; missing/corrupt/forged/already/receipt-present fail before step; repeat/tamper/exception consume and never second call; candidate entry verifies pin manifest+all pins and single prestate byte buffer reused.',
            'D_P1_02': 'Explicit Stage1 writes actual source product material and records accepted-production ledger/material readback; Stage2 reads actual Stage1 product material (ledger mismatch rejected), defines explicit product-type relation V=X_actual+2*Y_actual (not old coefficient W=P+2Q), writes signed consumer unit and consumer product material; blocked q production and altered material controls reject; q-removed sensitivity required for COMPLETED.',
            'D_P1_03': 'COMPLETED gate checks legal/post checkpoint restore/old accepted preservation/row scope/protected preservation/final recognition/q sensitivity/archived match; evidence export writes full prestate/legacy-after/post checkpoint bytes, legacy obs, ledgers, result; failures/exception/STOP also export evidence and consume; candidate credit=33 explicit assignments, unique cells28, credit debited (53248->53215 in mock), GRANT check; D04 not passed; archive loader single verified buffer no re-read.',
        },
        'corrected_preregistration_package': {
            'package_id': 'P1V2_ONE_SHOT_SINGLE_LEGAL_EDGE_V1',
            'status': 'PREREGISTERED_CORRECTED_VERSION_PENDING_D_ADMISSION_AND_SEPARATE_A_USER_AUTHORIZATION',
            'native_run_authorized': False,
            'fixed_prestate_path': 'artifacts/P1_SINGLE_LEGAL_EDGE_JOINT_W_CONSUMER/p1_prestate_checkpoint.json',
            'fixed_prestate_sha256': '7bc61ec7a4ba94d20bdde912fe49592ea53d2b296061c64cc939e62bf8c7179a',
            'pin_manifest_path': 'artifacts/P1V2_SINGLE_LEGAL_EDGE_EXECUTOR_CORRECTION/p1v2_pin_manifest.json',
            'pin_manifest_sha256': EXPECTED_MANIFEST_SHA,
            'executor_path': 'artifacts/P1V2_SINGLE_LEGAL_EDGE_EXECUTOR_CORRECTION/p1v2_executor.py',
            'executor_sha256': EXPECTED_EXECUTOR_SHA,
            'core_path': 'artifacts/P1V2_SINGLE_LEGAL_EDGE_EXECUTOR_CORRECTION/p1v2_executor_core.py',
            'core_sha256': MANIFEST_FILES.get('artifacts/P1V2_SINGLE_LEGAL_EDGE_EXECUTOR_CORRECTION/p1v2_executor_core.py'),
            'sentinel_template_path': 'artifacts/P1V2_SINGLE_LEGAL_EDGE_EXECUTOR_CORRECTION/p1v2_claim_sentinel_template.json',
            'sentinel_template_sha256': EXPECTED_TEMPLATE_SHA,
            'fixed_live_claim_root': str(ex.FIXED_CLAIM_ROOT),
            'fixed_live_sentinel_path': str(ex.FIXED_SENTINEL_PATH),
            'live_sentinel_prepared': (ex.FIXED_CLAIM_ROOT / 'sentinel.json').exists(),
            'explicit_relation_change_declared': 'Old O1 coefficient-type W=P+2Q is replaced in corrected staged executor by product-type V=X_actual+2*Y_actual where X_actual,Y_actual are actual Stage1 accepted production material readbacks; oldP unit product/function X is unchanged; new q contribution is actual q product Y consumed by Stage2.',
            'budget': {
                'max_native_legacy_steps': 1,
                'max_candidate_overlay_edges': 1,
                'max_total_native_steps': 1,
                'no_retry': True,
                'prestate_reset_forbidden': True,
                'reuse_old_68488_budget': False,
                'natural_claim': False,
                'unique_material_cells': 28,
                'explicit_assignments': 33,
                'candidate_credit_debit': 33,
                'legacy_credit_observed_only_on_authorized_run': True,
                'd04_closed': False,
            },
            'stop_conditions': [
                'sentinel missing/corrupt/forged/already consumed/receipt preexisting -> fail before step',
                'pin manifest/source/prestate mismatch or restore failure -> stop after consumed claim',
                'legacy u1r.step exception/interrupt -> stop/exception consumed, no retry',
                'post-legacy recognized units not [0,12], not ready, or P/Q changed',
                'no blank span; any planned cell protected conflict -> atomic STOP no protected overwrite',
                'production/feedback readback or Stage1/Stage2 ledger mismatch',
                'q-removed consumer product equals actual consumer product -> STOP_NEGATIVE_Q_INSENSITIVE / completion gate fail',
                'final legal/checkpoint restore/recognition/row-scope/old-accepted/protected failure or insufficient credit',
                'any unexpected exception -> consumed stop, no retry',
            ],
            'acceptance_criteria': [
                'durable consumed-before-step sentinel+dual receipt created/fsynced before verification/step; repeat/tampered returns ALREADY_CONSUMED/INVALID/CLAIM_FAIL without step',
                'full 84-entry manifest+pins verified and prestate read once/restored from same bytes',
                'Stage1 qualified ready oldP/q current-edge production writes actual product material with accepted ledger/readback',
                'Stage2 reads actual Stage1 product material via ledger+readback, computes declared product-type V=X_actual+2*Y_actual, writes signed consumer unit+product material, q-removed output differs',
                'complete legal post checkpoint/restore/recognition/row scope/old accepted preservation/protected preservation, full evidence files written, candidate credit debited33 and GRANT checked; archived oldP/q outputs if actual R in archived set',
                'one authorized native execution only after D admission re-review and separate exact A/user authorization; zero-native mock tests are not physics evidence',
            ],
        },
        'status': ('P1V2_EXECUTOR_CORRECTION_AND_MOCK_CONTROL_FLOW_DELIVERED'
                   if ok else 'P1V2_CORRECTION_FAIL'),
    }


def main():
    return main_with_archive(ARCHIVE)


if __name__ == '__main__':
    out = main()
    print(json.dumps(out, indent=2, sort_keys=True, ensure_ascii=False, allow_nan=False))
    sys.exit(0 if out['status'] == 'P1V2_EXECUTOR_CORRECTION_AND_MOCK_CONTROL_FLOW_DELIVERED' else 2)
