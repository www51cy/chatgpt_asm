#!/usr/bin/env python3
"""P1-v3 narrow zero-native checker: exact frozen physical/reviewed identity
and exception/final-receipt fail-closed controls.

No native u1r.step call; only isolated non-physics stub/mock/fault injection.
No archive scan or O1/P1 algebra repetition.
"""
from __future__ import annotations
import base64, hashlib, json, socket, sys, tempfile
from pathlib import Path

sys.dont_writebytecode = True
ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
U1R_SRC = ROOT / 'bases/U1-R/src'
M8_DIR = ROOT / 'artifacts/M8_MINIMAL_UNIT_WHOLE_COMPOSITION'
P1V2_DIR = ROOT / 'artifacts/P1V2_SINGLE_LEGAL_EDGE_EXECUTOR_CORRECTION'
K1_DIR = ROOT / 'artifacts/K1_CONTRIBUTION_PRESERVING_RECOMBINATION'
for p in (str(HERE), str(U1R_SRC), str(M8_DIR), str(P1V2_DIR), str(K1_DIR)):
    if p not in sys.path:
        sys.path.insert(0, p)
from u1r import state as st
import u1r
import m8_candidate as m8
import k1_contribution_checker as k1
import p1v2_executor_core as core
import p1v3_executor as ex
import p1v3_test_harness as har

MANIFEST = HERE / 'p1v3_pin_manifest.json'
FROZEN_EXPECTED = HERE / 'p1v3_frozen_core_expected.json'
EXECUTOR = HERE / 'p1v3_executor.py'
HARNESS = HERE / 'p1v3_test_harness.py'
TEMPLATE = HERE / 'p1v3_claim_sentinel_template.json'
EXPECTED_MANIFEST_SHA = '14b968f73d2ce5c7580953d7464eca707f51bc8753a79d4ff79ad7a9c258c2a3'
EXPECTED_FROZEN_SHA = 'a90954b7cd3f06838200e73f04a6753ca4c70d981d69209f008d46ea4758ed86'
EXPECTED_EXECUTOR_SHA = '9bd6e35aeb1fbc9dd3cfe34ad41b25a4bcb6535a6a8b9a9d08c9c906f41a3b65'
EXPECTED_TEMPLATE_SHA = '4946afd10c39b266ef5a420288d48cf5d3ad6a4127efc593ec3179ffa18ddcc4'
EXPECTED_HARNESS_SHA = 'b1f5a46a47212f09e7803471a4c3fab42ada1f44678081ae944f0a67ea18cf27'


def sha(b):
    return hashlib.sha256(b).hexdigest()


def load_manifest_files():
    try:
        return k1.strict_json_loads(MANIFEST.read_text()).get('files', {})
    except Exception:
        return {}


MANIFEST_FILES = load_manifest_files()
PINS = {ROOT / rel: h for rel, h in MANIFEST_FILES.items()}
PINS[MANIFEST] = EXPECTED_MANIFEST_SHA
PINS[FROZEN_EXPECTED] = EXPECTED_FROZEN_SHA
PINS[EXECUTOR] = EXPECTED_EXECUTOR_SHA
PINS[TEMPLATE] = EXPECTED_TEMPLATE_SHA
PINS[HARNESS] = EXPECTED_HARNESS_SHA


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


def identity_gate_info():
    manifest = k1.strict_json_loads(MANIFEST.read_text())
    entries = manifest.get('files', {})
    frozen_rel = sorted(r for r in entries if r.startswith('bases/U1-R/src/u1r/'))
    micro_rel = sorted(r for r in entries if r.endswith('D04_MICROPROGRAM_CONTRACT.json') or
                       r.endswith('D04_SHA48_MICROPROGRAM.json'))
    exp = k1.strict_json_loads(FROZEN_EXPECTED.read_text())
    loaded = {name: h for name, h in u1r._LOADED_CORE_PINS}
    hw, pre_bytes, pinfo = ex.verify_pins_and_prestate_single_buffer()
    return {
        'manifest_entries': len(entries),
        'frozen_u1r_source_paths': len(frozen_rel),
        'frozen_microprogram_paths': len(micro_rel),
        'expected_all_frozen_files': len(exp['all_frozen_files']),
        'expected_loaded_core_pins': len(exp['u1r_loaded_core_pins']),
        'loaded_core_pins_equal_expected': loaded == exp['u1r_loaded_core_pins'],
        'single_buffer_verify_ok': pinfo.get('ok') is True,
        'pin_check': pinfo,
        'prestate_bytes_restored_same_buffer': hw is not None and pinfo.get('ok') is True,
    }


def run_controls():
    ctr = {}
    # 1. Normal positive mock + evidence + repeat
    with tempfile.TemporaryDirectory() as td:
        root = har.prepare_claim_root(Path(td) / 'claim')
        stub, calls = har.make_identity_stub()
        r1 = har.run_mock(root, stub)
        r2 = har.run_mock(root, stub)
        evdir = Path(r1.get('evidence_dir', ''))
        names = sorted((r1.get('evidence_files') or {}).keys())
        all_on_disk = all((evdir / n).is_file() for n in
                          ('prestate.checkpoint', 'legacy_after.checkpoint',
                           'legacy_obs.json', 'poststate.checkpoint', 'result.json'))
        restore_ok = False
        try:
            pre_b = (evdir / 'prestate.checkpoint').read_bytes()
            leg_b = (evdir / 'legacy_after.checkpoint').read_bytes()
            post_b = (evdir / 'poststate.checkpoint').read_bytes()
            restore_ok = (st.HistoryWorld.restore(pre_b).digest() == r1.get('pin_check', {}).get('prestate_digest') and
                          st.HistoryWorld.restore(leg_b) is not None and
                          st.HistoryWorld.restore(post_b).digest() == r1.get('post_digest'))
        except Exception:
            restore_ok = False
        stable_files = {k: v for k, v in (r1.get('evidence_files') or {}).items()
                        if k != 'result.json'}
        ctr['normal'] = {
            'first_status': r1.get('status'), 'second_status': r2.get('status'),
            'mode': r1.get('mode'), 'physics_execution': r1.get('physics_execution'),
            'step_function_attempts': r1.get('step_function_attempts'),
            'step_function_completions': r1.get('step_function_completions'),
            'stub_calls_total': calls['count'],
            'final_receipt_persisted': r1.get('final_receipt_persisted'),
            'result_evidence_persisted': r1.get('result_evidence_persisted'),
            'evidence_files_stable': stable_files,
            'evidence_names': names, 'all_evidence_on_disk': all_on_disk,
            'checkpoints_restorable': restore_ok,
            'state_legal': r1.get('state_legal'),
            'post_checkpoint_restore': r1.get('post_checkpoint_restore'),
            'old_accepted_fields_preserved': r1.get('old_accepted_fields_preserved'),
            'post_row_scope_ok': r1.get('post_row_scope_ok'),
            'protected_material_preserved': r1.get('protected_material_preserved'),
            'recognized_final': r1.get('recognized_final'),
            'q_changes_consumer_product': r1.get('q_changes_consumer_product'),
            'stage1_ledger_entries': len(r1.get('stage1_ledger', [])),
            'unique_material_cells': r1.get('unique_material_cells'),
            'explicit_assignment_count': r1.get('explicit_assignment_count'),
            'resource_cost': r1.get('resource_cost'),
            'mock_evidence_export_example': {
                'prestate_checkpoint_b64': base64.b64encode(pre_b).decode() if restore_ok else None,
                'legacy_after_checkpoint_b64': base64.b64encode(leg_b).decode() if restore_ok else None,
                'poststate_checkpoint_b64': base64.b64encode(post_b).decode() if restore_ok else None,
                'stage1_ledger': r1.get('stage1_ledger'),
                'stage2_ledger': r1.get('stage2_ledger'),
                'note': 'isolated non-physics mock control evidence only',
            },
        }
        # tamper consumed root controls
        (root / 'receipt_a.json').unlink(missing_ok=True)
        r_del_receipt = har.run_mock(root, stub)
        (root / 'sentinel.json').unlink(missing_ok=True)
        r_del_sentinel = har.run_mock(root, stub)
        (root / 'sentinel.json').write_text('{corrupt', encoding='utf-8')
        r_corrupt = har.run_mock(root, stub)
        ctr['post_consume_tamper'] = {
            'receipt_a_deleted_status': r_del_receipt.get('status'),
            'sentinel_deleted_status': r_del_sentinel.get('status'),
            'sentinel_deleted_error': r_del_sentinel.get('error'),
            'sentinel_corrupt_status': r_corrupt.get('status'),
            'stub_calls_total': calls['count'],
        }
    # 2. Forged receipt / identity sentinel fields violations
    with tempfile.TemporaryDirectory() as td:
        root = har.prepare_claim_root(Path(td) / 'claim')
        (root / 'receipt_a.json').write_text('{"forged":true}', encoding='utf-8')
        stub, calls = har.make_identity_stub()
        r = har.run_mock(root, stub)
        ctr['forged_receipt'] = {'status': r.get('status'), 'claim_error': r.get('claim_error'),
                                 'stub_calls': calls['count']}
    identity_violations = {}
    for name, kw in [
        ('wrong_commit', {'approved_commit': '0' * 40}),
        ('wrong_host', {'approved_host': 'wrong-host-not-current'}),
        ('placeholder_authority', {'approved_authority': 'PENDING_INDEPENDENT_USER_AUTHORITY'}),
        ('placeholder_commit', {'approved_commit': 'PENDING_D_ADMISSION_AND_USER_AUTHORIZATION'}),
    ]:
        with tempfile.TemporaryDirectory() as td:
            root = har.prepare_claim_root(Path(td) / 'claim', **kw)
            stub, calls = har.make_identity_stub()
            r = har.run_mock(root, stub)
            identity_violations[name] = {'status': r.get('status'),
                                         'error': r.get('error'),
                                         'stub_calls': calls['count']}
    # tamper frozen expected sha in sentinel
    with tempfile.TemporaryDirectory() as td:
        root = har.prepare_claim_root(Path(td) / 'claim')
        doc = json.loads((root / 'sentinel.json').read_text())
        doc['frozen_core_expected_sha256'] = 'f' * 64
        (root / 'sentinel.json').write_text(json.dumps(doc), encoding='utf-8')
        stub, calls = har.make_identity_stub()
        r = har.run_mock(root, stub)
        identity_violations['wrong_frozen_expected_sha'] = {
            'status': r.get('status'), 'error': r.get('error'), 'stub_calls': calls['count']}
    ctr['identity_violations'] = identity_violations
    # 3. Loaded u1r core pins tampered in-process (not files): must reject before step.
    orig_loaded = u1r._LOADED_CORE_PINS
    u1r._LOADED_CORE_PINS = ((orig_loaded[0][0], '0' * 64),) + tuple(orig_loaded[1:])
    try:
        with tempfile.TemporaryDirectory() as td:
            root = har.prepare_claim_root(Path(td) / 'claim')
            stub, calls = har.make_identity_stub()
            r = har.run_mock(root, stub)
            r2 = har.run_mock(root, stub)
            ctr['loaded_core_pin_mismatch'] = {
                'status': r.get('status'),
                'error': (r.get('pin_check') or {}).get('error'),
                'stub_calls': calls['count'],
                'second_status': r2.get('status'),
            }
    finally:
        u1r._LOADED_CORE_PINS = orig_loaded
    # 4. Step exception: attempted1/completed0, evidence kept, consumed.
    with tempfile.TemporaryDirectory() as td:
        root = har.prepare_claim_root(Path(td) / 'claim')
        stub, calls = har.make_exception_stub()
        r1 = har.run_mock(root, stub)
        r2 = har.run_mock(root, stub)
        ctr['step_exception'] = {
            'status': r1.get('status'),
            'attempts': r1.get('step_function_attempts'),
            'completions': r1.get('step_function_completions'),
            'evidence_names': sorted((r1.get('evidence_files') or {}).keys()),
            'final_receipt_persisted': r1.get('final_receipt_persisted'),
            'second_status': r2.get('status'), 'stub_calls': calls['count'],
        }
    # 5. Post-step overlay exception: keep pre/legacy/obs bytes evidence.
    orig_overlay = core.run_staged_overlay
    def bad_overlay(*a, **k):
        raise RuntimeError('mock_post_step_overlay_failure')
    core.run_staged_overlay = bad_overlay
    try:
        with tempfile.TemporaryDirectory() as td:
            root = har.prepare_claim_root(Path(td) / 'claim')
            stub, calls = har.make_identity_stub()
            r1 = har.run_mock(root, stub)
            r2 = har.run_mock(root, stub)
            evdir = Path(r1.get('evidence_dir', ''))
            names = sorted((r1.get('evidence_files') or {}).keys())
            ctr['post_step_overlay_exception'] = {
                'status': r1.get('status'),
                'attempts': r1.get('step_function_attempts'),
                'completions': r1.get('step_function_completions'),
                'evidence_names': names,
                'pre_legacy_obs_present': all((evdir / n).is_file() for n in
                                              ('prestate.checkpoint', 'legacy_after.checkpoint',
                                               'legacy_obs.json', 'result.json')),
                'final_receipt_persisted': r1.get('final_receipt_persisted'),
                'second_status': r2.get('status'), 'stub_calls': calls['count'],
            }
    finally:
        core.run_staged_overlay = orig_overlay
    # 6. Legacy checkpoint export failure: not swallowed; no COMPLETED.
    with tempfile.TemporaryDirectory() as td:
        root = har.prepare_claim_root(Path(td) / 'claim')
        stub, calls = har.make_legacy_checkpoint_fail_stub()
        r1 = har.run_mock(root, stub)
        r2 = har.run_mock(root, stub)
        ctr['legacy_checkpoint_export_fail'] = {
            'status': r1.get('status'),
            'export_errors': r1.get('evidence_export_errors'),
            'final_receipt_persisted': r1.get('final_receipt_persisted'),
            'evidence_names': sorted((r1.get('evidence_files') or {}).keys()),
            'second_status': r2.get('status'), 'stub_calls': calls['count'],
        }
    # 7. Final receipt append failure: fail-closed not COMPLETED; receipt_b one line.
    orig_append = ex._append_fsync
    def bad_append(*a, **k):
        raise OSError('mock_final_receipt_append_failure')
    ex._append_fsync = bad_append
    try:
        with tempfile.TemporaryDirectory() as td:
            root = har.prepare_claim_root(Path(td) / 'claim')
            stub, calls = har.make_identity_stub()
            r1 = har.run_mock(root, stub)
            r2 = har.run_mock(root, stub)
            rb = root / 'receipt_b.jsonl'
            lines = rb.read_text(encoding='utf-8').splitlines() if rb.is_file() else []
            ctr['final_receipt_append_failure'] = {
                'status': r1.get('status'),
                'final_receipt_persisted': r1.get('final_receipt_persisted'),
                'final_receipt_error': r1.get('final_receipt_error'),
                'receipt_b_lines': len(lines),
                'evidence_names': sorted((r1.get('evidence_files') or {}).keys()),
                'second_status': r2.get('status'), 'stub_calls': calls['count'],
            }
    finally:
        ex._append_fsync = orig_append
    # 8. Existing P1-v2 controls not regressed + protected conflict/blocked/mismatch/gate.
    with tempfile.TemporaryDirectory() as td:
        root = har.prepare_claim_root(Path(td) / 'claim')
        stub, calls = har.make_protected_conflict_stub()
        r1 = har.run_mock(root, stub)
        r2 = har.run_mock(root, stub)
        ctr['protected_conflict'] = {
            'status': r1.get('status'), 'conflict_cells': r1.get('protected_conflict_cells'),
            'second_status': r2.get('status'), 'stub_calls': calls['count'],
        }
    raw = har.prestate_bytes()
    hw = st.HistoryWorld.restore(raw)
    blocked = core.run_staged_overlay(hw, hw, {'accepted': []}, mode=ex.MOCK_MODE, block_q=True)
    mismatch = core.run_staged_overlay(hw, hw, {'accepted': []}, mode=ex.MOCK_MODE,
                                       force_material_mismatch=True)
    fake = {'status': 'P1V2_COMPLETED', 'state_legal': True, 'post_checkpoint_restore': True,
            'old_accepted_fields_preserved': True, 'post_row_scope_ok': True,
            'protected_material_preserved': True, 'q_changes_consumer_product': False,
            'archived_oldP_match': True, 'archived_q_match': True}
    gate = core.completion_gate(fake, mode=ex.MOCK_MODE)
    ctr['p1v2_controls'] = {
        'blocked_q_status': blocked.get('status'),
        'material_mismatch_status': mismatch.get('status'),
        'material_mismatch_error': (mismatch.get('read_error') or {}).get('error'),
        'insensitive_gate_status': gate.get('status'),
        'insensitive_gate_failed_check': gate.get('failed_check'),
    }
    # 9. Entry guards / template rejection / live sentinel absent.
    real_step_guard = None
    with tempfile.TemporaryDirectory() as td:
        root = har.prepare_claim_root(Path(td) / 'claim')
        try:
            ex.execute_edge_with_step(u1r.step, root, ex.AUTH_TOKEN, ex.MOCK_MODE)
            real_step_guard = 'accepted'
        except PermissionError:
            real_step_guard = 'PermissionError'
    wrong_auth = None
    try:
        ex.execute_one_shot('wrong-token')
        wrong_auth = 'accepted'
    except PermissionError:
        wrong_auth = 'PermissionError'
    templ_doc, templ_err = ex.read_sentinel(ex.SENTINEL_TEMPLATE_PATH)
    ctr['entry_guards'] = {
        'mock_refuses_real_u1r_step': real_step_guard,
        'production_wrong_auth': wrong_auth,
        'template_present': ex.SENTINEL_TEMPLATE_PATH.is_file(),
        'template_rejected_for_placeholders': templ_doc is None and 'placeholder' in (templ_err or ''),
        'template_error': templ_err,
        'live_sentinel_absent': not (ex.FIXED_CLAIM_ROOT / 'sentinel.json').exists(),
    }
    return ctr


def main():
    ev = evidence_check(ROOT)
    ident = identity_gate_info()
    # monkeypatch real u1r.step forbidden; zero native calls
    orig_step = getattr(u1r, 'step', None)
    forbidden_count = {'count': 0}
    def forbidden(*a, **k):
        forbidden_count['count'] += 1
        raise AssertionError('real u1r.step called in zero-native P1-v3 checker')
    u1r.step = forbidden
    try:
        ctr = run_controls()
    finally:
        if orig_step is not None:
            u1r.step = orig_step
    # narrow state controls (no archive scan repeat; minimal JSON/state check via k1 functions on nothing?)
    # We only verify fixed prestate restore/legality already in identity gate; avoid archive scan/O1 math.
    eng_ok = ev['ok'] and ident['single_buffer_verify_ok'] and ident['loaded_core_pins_equal_expected']
    n = ctr['normal']
    n_ok = (n['first_status'] == 'P1V3_COMPLETED' and
            n['second_status'] == 'P1V3_ALREADY_CONSUMED' and
            n['mode'] == ex.MOCK_MODE and n['physics_execution'] is False and
            n['step_function_attempts'] == 1 and n['step_function_completions'] == 1 and
            n['stub_calls_total'] == 1 and n['final_receipt_persisted'] is True and
            n['result_evidence_persisted'] is True and n['all_evidence_on_disk'] and
            n['checkpoints_restorable'] and n['state_legal'] and n['post_checkpoint_restore'] and
            n['old_accepted_fields_preserved'] and n['post_row_scope_ok'] and
            n['protected_material_preserved'] and n['recognized_final'] == [0, 12, 24] and
            n['q_changes_consumer_product'] is True and n['stage1_ledger_entries'] == 2 and
            n['unique_material_cells'] == 28 and n['explicit_assignment_count'] == 33 and
            n['resource_cost']['credit_after'] == 53215 and
            n['evidence_names'] == ['legacy_after.checkpoint', 'legacy_obs.json',
                                    'poststate.checkpoint', 'prestate.checkpoint', 'result.json'])
    t = ctr['post_consume_tamper']
    tamper_ok = (t['receipt_a_deleted_status'] == 'P1V3_ALREADY_CONSUMED' and
                 t['sentinel_deleted_status'] == 'P1V3_SENTINEL_INVALID_OR_MISSING' and
                 t['sentinel_deleted_error'] == 'sentinel_missing' and
                 t['sentinel_corrupt_status'] == 'P1V3_SENTINEL_INVALID_OR_MISSING' and
                 t['stub_calls_total'] == 1)
    idv = ctr['identity_violations']
    identity_violation_ok = all(v['status'] == 'P1V3_SENTINEL_INVALID_OR_MISSING' and v['stub_calls'] == 0
                                for v in idv.values())
    lci = ctr['loaded_core_pin_mismatch']
    lci_ok = (lci['status'] == 'P1V3_STOP_PIN_OR_PRESTATE_FAIL' and
              lci['error'] == 'u1r_loaded_core_pins_external_expected_mismatch' and
              lci['stub_calls'] == 0 and lci['second_status'] == 'P1V3_ALREADY_CONSUMED')
    se = ctr['step_exception']
    se_ok = (se['status'] == 'P1V3_STOP_LEGACY_EXCEPTION' and se['attempts'] == 1 and
             se['completions'] == 0 and se['evidence_names'] == ['prestate.checkpoint', 'result.json'] and
             se['final_receipt_persisted'] is True and se['second_status'] == 'P1V3_ALREADY_CONSUMED' and
             se['stub_calls'] == 1)
    pe = ctr['post_step_overlay_exception']
    pe_ok = (pe['status'] == 'P1V3_STOP_UNEXPECTED_EXCEPTION' and pe['attempts'] == 1 and
             pe['completions'] == 1 and pe['pre_legacy_obs_present'] is True and
             pe['final_receipt_persisted'] is True and pe['second_status'] == 'P1V3_ALREADY_CONSUMED' and
             pe['stub_calls'] == 1)
    lc = ctr['legacy_checkpoint_export_fail']
    lc_ok = (lc['status'] == 'P1V3_STOP_EVIDENCE_EXPORT_FAIL' and
             'legacy_after.checkpoint' in (lc['export_errors'] or {}) and
             lc['final_receipt_persisted'] is True and
             'poststate.checkpoint' in lc['evidence_names'] and
             lc['second_status'] == 'P1V3_ALREADY_CONSUMED' and lc['stub_calls'] == 1)
    fr = ctr['final_receipt_append_failure']
    fr_ok = (fr['status'] == 'P1V3_STOP_FINAL_RECEIPT_FAIL' and
             fr['final_receipt_persisted'] is False and
             'mock_final_receipt_append_failure' in (fr['final_receipt_error'] or '') and
             fr['receipt_b_lines'] == 1 and fr['second_status'] == 'P1V3_ALREADY_CONSUMED' and
             fr['stub_calls'] == 1 and 'result.json' in fr['evidence_names'])
    pc = ctr['protected_conflict']
    pc_ok = (pc['status'] == 'P1V3_STOP_PROTECTED_CONFLICT_ATOMIC' and
             pc['conflict_cells'] == [84] and pc['second_status'] == 'P1V3_ALREADY_CONSUMED' and
             pc['stub_calls'] == 1)
    p2 = ctr['p1v2_controls']
    p2_ok = (p2['blocked_q_status'] == 'P1V2_STOP_MISSING_Q_ACCEPTED_PRODUCTION' and
             p2['material_mismatch_status'] == 'P1V2_STOP_STAGE2_READ_OR_LEDGER' and
             p2['material_mismatch_error'] == 'stage2_material_ledger_mismatch' and
             p2['insensitive_gate_status'] == 'P1V2_STOP_NEGATIVE_COMPLETION_GATE_FAIL' and
             p2['insensitive_gate_failed_check'] == 'q_changes_consumer_product')
    eg = ctr['entry_guards']
    eg_ok = (eg['mock_refuses_real_u1r_step'] == 'PermissionError' and
             eg['production_wrong_auth'] == 'PermissionError' and
             eg['template_present'] is True and eg['template_rejected_for_placeholders'] is True and
             eg['live_sentinel_absent'] is True)
    forged = ctr['forged_receipt']
    forged_ok = forged['status'] == 'P1V3_CLAIM_FAIL_CLOSED' and forged['stub_calls'] == 0 and forged['claim_error'] == {'error': 'receipt_already_exists'}
    # identity_gate_info cleanup of odd expression? include explicit fields only
    ident_clean = {k: (v if k != 'prestate_bytes_restored_same_buffer' else ident['pin_check'].get('ok') is True)
                   for k, v in ident.items()}
    ctr_ok = (n_ok and tamper_ok and identity_violation_ok and lci_ok and forged_ok and
              se_ok and pe_ok and lc_ok and fr_ok and pc_ok and p2_ok and eg_ok and
              forbidden_count['count'] == 0)
    ok = eng_ok and ctr_ok
    return {
        'task': 'P1V3_EXACT_FROZEN_PHYSICAL_IDENTITY_AND_FAILURE_EVIDENCE_CLOSURE',
        'role': 'B/C/Codex',
        'deliverable_kind': 'zero-native narrow correction: exact frozen U1-R physical/reviewed identity binding and exception/final-receipt fail-closed; isolated mock fault injection only',
        'natural_run': False, 'ready_to_run': False,
        'native_step_calls': 0,
        'real_u1r_step_forbidden_calls': forbidden_count['count'],
        'physics_execution': False,
        'evidence_gate': {
            'pins': ev,
            'engineering_negative_controls': {},
            'ok': eng_ok,
        },
        'identity_binding': ident_clean,
        'mock_fault_and_regression_controls': ctr,
        'corrections': {
            'D_P1V2_01': 'P1-v3 manifest entries include frozen bases/U1-R/src/u1r source paths and D04 microprogram/SHA48 files and independent frozen expected pins; single-buffer verifier checks every pin and compares actual u1r._LOADED_CORE_PINS to externally expected map; sentinel binds manifest/frozen/prestate/executor SHA plus approved reviewed commit==current git HEAD, approved host==hostname, non-placeholder approved authority; placeholder template rejected, no live sentinel/claim created.',
            'D_P1V2_02': 'step attempts incremented before call; exception reports attempts1/completions0; post-step overlay exception preserves pre/legacy_after/legacy_obs evidence; legacy checkpoint export errors not swallowed and block COMPLETED; final receipt_b append failure returns STOP_FINAL_RECEIPT_FAIL not COMPLETED and persists result/failure evidence; normal path evidence/credit/completion gate preserved.',
        },
        'corrected_preregistration_package': {
            'package_id': ex.PACKAGE_ID,
            'status': 'P1V3_PREREGISTERED_PENDING_D_ADMISSION_REVIEW_AND_EXPLICIT_USER_AUTHORIZATION',
            'native_run_authorized': False,
            'fixed_live_claim_root': str(ex.FIXED_CLAIM_ROOT),
            'fixed_live_sentinel_path': str(ex.FIXED_SENTINEL_PATH),
            'live_sentinel_created': (ex.FIXED_CLAIM_ROOT / 'sentinel.json').exists(),
            'template_path': 'artifacts/P1V3_EXACT_FROZEN_IDENTITY_AND_FAILURE_EVIDENCE_CLOSURE/p1v3_claim_sentinel_template.json',
            'template_sha256': EXPECTED_TEMPLATE_SHA,
            'template_placeholders_rejected': True,
            'manifest_path': 'artifacts/P1V3_EXACT_FROZEN_IDENTITY_AND_FAILURE_EVIDENCE_CLOSURE/p1v3_pin_manifest.json',
            'manifest_sha256': EXPECTED_MANIFEST_SHA,
            'frozen_expected_path': 'artifacts/P1V3_EXACT_FROZEN_IDENTITY_AND_FAILURE_EVIDENCE_CLOSURE/p1v3_frozen_core_expected.json',
            'frozen_expected_sha256': EXPECTED_FROZEN_SHA,
            'executor_sha256': EXPECTED_EXECUTOR_SHA,
            'prestate_sha256': ex.EXPECTED_PRESTATE_SHA,
            'required_before_any_future_native_step': [
                'D independent admission re-review of exact P1-v3 commit/files',
                'User explicit new one-shot native test authorization',
                'A/user fills template approved_reviewed_commit (exact HEAD), approved_host, approved_authority and copies once to fixed live_claim_root/sentinel.json',
                'No placeholder/missing fields; no reset/retry/second edge; native budget only if separately authorized',
            ],
        },
        'boundary': {
            'zero_native_only': 'All control-flow/fault injection results are isolated non-physics mocks; no u1r.step called; no archive scan/O1/P1 math repeated; no new synthetic fixture; live sentinel absent.',
            'authority_boundary': 'Public template/fixed token are not independent user authorization; actual live sentinel must be filled by A/user after D admission; full storage rollback by privileged actor not preventable in local file code.',
            'real_capability': 'No machine/native capability or Stage progression claimed; only two narrow engineering hard constraints addressed.',
        },
        'status': ('P1V3_EXACT_IDENTITY_AND_FAILURE_EVIDENCE_CORRECTION_DELIVERED'
                   if ok else 'P1V3_CORRECTION_FAIL'),
    }


if __name__ == '__main__':
    out = main()
    print(json.dumps(out, indent=2, sort_keys=True, ensure_ascii=False, allow_nan=False))
    sys.exit(0 if out['status'] == 'P1V3_EXACT_IDENTITY_AND_FAILURE_EVIDENCE_CORRECTION_DELIVERED' else 2)
