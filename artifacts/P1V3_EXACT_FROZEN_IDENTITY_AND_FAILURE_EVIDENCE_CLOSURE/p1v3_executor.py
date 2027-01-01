#!/usr/bin/env python3
"""P1-v3 narrow correction: exact frozen physical/reviewed identity binding and
fail-closed exception/final-receipt evidence.

No native transition is executed without a valid independently-approved live
sentinel at the fixed P1-v3 live root and the exact authorization token. The
P1-v3 checker only runs isolated non-physics stub/mock fault injection.
"""
from __future__ import annotations
import base64, datetime, hashlib, json, os, socket, subprocess, sys, uuid
from pathlib import Path

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
U1R_SRC = ROOT / 'bases/U1-R/src'
M8_DIR = ROOT / 'artifacts/M8_MINIMAL_UNIT_WHOLE_COMPOSITION'
P1V2_DIR = ROOT / 'artifacts/P1V2_SINGLE_LEGAL_EDGE_EXECUTOR_CORRECTION'
for p in (str(U1R_SRC), str(M8_DIR), str(HERE), str(P1V2_DIR)):
    if p not in sys.path:
        sys.path.insert(0, p)
from u1r import state as st
import u1r
import m8_candidate as m8
import p1v2_executor_core as core

PIN_MANIFEST_PATH = HERE / 'p1v3_pin_manifest.json'
EXPECTED_PIN_MANIFEST_SHA = '14b968f73d2ce5c7580953d7464eca707f51bc8753a79d4ff79ad7a9c258c2a3'
FROZEN_EXPECTED_PATH = HERE / 'p1v3_frozen_core_expected.json'
EXPECTED_FROZEN_SHA = 'a90954b7cd3f06838200e73f04a6753ca4c70d981d69209f008d46ea4758ed86'
PRESTATE_REL = 'artifacts/P1_SINGLE_LEGAL_EDGE_JOINT_W_CONSUMER/p1_prestate_checkpoint.json'
EXPECTED_PRESTATE_SHA = '7bc61ec7a4ba94d20bdde912fe49592ea53d2b296061c64cc939e62bf8c7179a'
SENTINEL_TEMPLATE_PATH = HERE / 'p1v3_claim_sentinel_template.json'
FIXED_CLAIM_ROOT = HERE / 'live_claim_root'
FIXED_SENTINEL_PATH = FIXED_CLAIM_ROOT / 'sentinel.json'
AUTH_TOKEN = 'A_USER_ONE_SHOT_P1V3_EDGE_AUTHORIZATION_REQUIRED'
PACKAGE_ID = 'P1V3_ONE_SHOT_SINGLE_LEGAL_EDGE_V1'
MOCK_MODE = core.MOCK_STUB_NOT_PHYSICS
PLACEHOLDER_PREFIX = 'PENDING_'


def sha(b):
    return hashlib.sha256(b).hexdigest()


def _strict_loads(s):
    def hook(pairs):
        d = {}
        for k, v in pairs:
            if k in d:
                raise ValueError('duplicate JSON key: ' + str(k))
            d[k] = v
        return d
    def bad(x):
        raise ValueError('nonfinite JSON: ' + str(x))
    return json.loads(s, object_pairs_hook=hook, parse_constant=bad)


def _own_source_sha():
    return sha(Path(__file__).read_bytes())


def current_git_head():
    try:
        out = subprocess.check_output(['git', '-C', str(ROOT), 'rev-parse', 'HEAD'],
                                      stderr=subprocess.DEVNULL)
        s = out.decode().strip()
        return s if len(s) == 40 else None
    except Exception:
        return None


def _sentinel_expected_fields():
    return {
        'schema': 'P1V3-CLAIM-SENTINEL-v1',
        'package_id': PACKAGE_ID,
        'candidate_executor_sha256': _own_source_sha(),
        'pin_manifest_sha256': EXPECTED_PIN_MANIFEST_SHA,
        'frozen_core_expected_sha256': EXPECTED_FROZEN_SHA,
        'prestate_sha256': EXPECTED_PRESTATE_SHA,
    }


def _approved_value_ok(v):
    return isinstance(v, str) and len(v) > 0 and not v.startswith(PLACEHOLDER_PREFIX)


def read_sentinel(path):
    p = Path(path)
    if not p.is_file():
        return None, 'sentinel_missing'
    try:
        doc = _strict_loads(p.read_bytes().decode('utf-8'))
    except Exception as e:
        return None, 'sentinel_corrupt:' + type(e).__name__
    exp = _sentinel_expected_fields()
    for k, v in exp.items():
        if doc.get(k) != v:
            return None, 'sentinel_field_mismatch:' + k
    if not isinstance(doc.get('sentinel_id'), str) or not doc['sentinel_id']:
        return None, 'sentinel_id_invalid'
    if doc.get('state') not in ('UNCONSUMED', 'CONSUMED'):
        return None, 'sentinel_state_invalid'
    for k in ('approved_reviewed_commit', 'approved_host', 'approved_authority'):
        if not _approved_value_ok(doc.get(k)):
            return None, 'sentinel_missing_or_placeholder:' + k
    head = current_git_head()
    if head is None or doc['approved_reviewed_commit'] != head:
        return None, 'sentinel_approved_commit_mismatch_head'
    if doc['approved_host'] != socket.gethostname():
        return None, 'sentinel_approved_host_mismatch'
    return doc, None


def _write_sentinel_atomic(path, doc):
    path = Path(path)
    tmp = path.with_name(path.name + '.tmp.' + uuid.uuid4().hex)
    data = (json.dumps(doc, sort_keys=True, ensure_ascii=False) + '\n').encode('utf-8')
    fd = os.open(str(tmp), os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o644)
    try:
        os.write(fd, data)
        os.fsync(fd)
    finally:
        os.close(fd)
    os.replace(tmp, path)
    try:
        dfd = os.open(str(path.parent), os.O_RDONLY)
        try:
            os.fsync(dfd)
        finally:
            os.close(dfd)
    except Exception:
        pass


def _create_exclusive(path, data_bytes):
    fd = os.open(str(path), os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o644)
    try:
        os.write(fd, data_bytes)
        os.fsync(fd)
    finally:
        os.close(fd)


def _append_fsync(path, data_bytes):
    fd = os.open(str(path), os.O_WRONLY | os.O_APPEND | os.O_CREAT, 0o644)
    try:
        os.write(fd, data_bytes)
        os.fsync(fd)
    finally:
        os.close(fd)


def verify_pins_and_prestate_single_buffer():
    """Single-buffer verification of all manifest pins, frozen U1-R actual
    loaded core pins vs externally pre-registered expected values, and prestate."""
    try:
        man_raw = PIN_MANIFEST_PATH.read_bytes()
    except Exception as e:
        return None, None, {'ok': False, 'error': 'pin_manifest_read:' + type(e).__name__}
    if sha(man_raw) != EXPECTED_PIN_MANIFEST_SHA:
        return None, None, {'ok': False, 'error': 'pin_manifest_sha_mismatch'}
    try:
        man = _strict_loads(man_raw.decode('utf-8'))
    except Exception as e:
        return None, None, {'ok': False, 'error': 'pin_manifest_parse:' + type(e).__name__}
    files = man.get('files')
    if not isinstance(files, dict) or not files:
        return None, None, {'ok': False, 'error': 'pin_manifest_files_invalid'}
    if PRESTATE_REL not in files or str(FROZEN_EXPECTED_PATH.relative_to(ROOT)) not in files:
        return None, None, {'ok': False, 'error': 'pin_manifest_missing_required_entries'}
    pre_bytes = None
    expected_bytes = None
    frozen_paths = [r for r in files if r.startswith('bases/U1-R/src/u1r/')]
    if not frozen_paths:
        return None, None, {'ok': False, 'error': 'pin_manifest_no_frozen_u1r_paths'}
    for rel, expected in sorted(files.items()):
        p = ROOT / rel
        try:
            data = p.read_bytes()
        except Exception as e:
            return None, None, {'ok': False, 'error': 'pin_missing:' + rel + ':' + type(e).__name__}
        if sha(data) != expected:
            return None, None, {'ok': False, 'error': 'pin_sha_mismatch:' + rel}
        if rel == PRESTATE_REL:
            pre_bytes = data
        if rel == str(FROZEN_EXPECTED_PATH.relative_to(ROOT)):
            expected_bytes = data
    if pre_bytes is None or sha(pre_bytes) != EXPECTED_PRESTATE_SHA:
        return None, None, {'ok': False, 'error': 'prestate_bytes_missing_or_sha_mismatch'}
    if expected_bytes is None or sha(expected_bytes) != EXPECTED_FROZEN_SHA:
        return None, None, {'ok': False, 'error': 'frozen_expected_bytes_missing_or_sha_mismatch'}
    try:
        exp_doc = _strict_loads(expected_bytes.decode('utf-8'))
        exp_loaded = exp_doc['u1r_loaded_core_pins']
        exp_all = exp_doc['all_frozen_files']
    except Exception as e:
        return None, None, {'ok': False, 'error': 'frozen_expected_parse:' + type(e).__name__}
    # Every expected frozen file must be in manifest with equal expected hash.
    for rel, h in exp_all.items():
        if files.get(rel) != h:
            return None, None, {'ok': False, 'error': 'frozen_expected_not_bound_in_manifest:' + rel}
    # Actual imported frozen core pins must equal externally expected values.
    loaded_actual = {name: h for name, h in getattr(u1r, '_LOADED_CORE_PINS', ())}
    if loaded_actual != exp_loaded:
        return None, None, {'ok': False, 'error': 'u1r_loaded_core_pins_external_expected_mismatch',
                            'actual': loaded_actual, 'expected': exp_loaded}
    try:
        hw = st.HistoryWorld.restore(pre_bytes)
    except Exception as e:
        return None, None, {'ok': False, 'error': 'prestate_restore:' + type(e).__name__}
    return hw, pre_bytes, {'ok': True, 'pin_count': len(files),
                           'frozen_u1r_manifest_paths': len(frozen_paths),
                           'frozen_expected_files': len(exp_all),
                           'u1r_loaded_core_pins_external_match': True,
                           'manifest_sha256': EXPECTED_PIN_MANIFEST_SHA,
                           'frozen_expected_sha256': EXPECTED_FROZEN_SHA,
                           'prestate_sha256': EXPECTED_PRESTATE_SHA,
                           'prestate_digest': hw.digest()}


def _claim_before_step(claim_root, sentinel_path, sentinel_doc):
    root = Path(claim_root)
    if not root.is_dir():
        return None, {'error': 'claim_root_missing'}
    ra = root / 'receipt_a.json'
    rb = root / 'receipt_b.jsonl'
    if ra.exists() or rb.exists():
        return None, {'error': 'receipt_already_exists'}
    run_id = uuid.uuid4().hex
    now = datetime.datetime.now(datetime.timezone.utc).isoformat()
    base = {
        'schema': 'P1V3-CLAIM-RECEIPT-v1', 'package_id': PACKAGE_ID,
        'run_id': run_id, 'sentinel_id': sentinel_doc['sentinel_id'],
        'candidate_executor_sha256': _own_source_sha(),
        'pin_manifest_sha256': EXPECTED_PIN_MANIFEST_SHA,
        'frozen_core_expected_sha256': EXPECTED_FROZEN_SHA,
        'prestate_sha256': EXPECTED_PRESTATE_SHA,
        'approved_reviewed_commit': sentinel_doc['approved_reviewed_commit'],
        'approved_host': sentinel_doc['approved_host'],
        'approved_authority': sentinel_doc['approved_authority'],
        'host': socket.gethostname(), 'pid': os.getpid(),
        'claimed_at_utc': now, 'status': 'CLAIMED_BEFORE_STEP',
    }
    try:
        _create_exclusive(ra, (json.dumps(base, sort_keys=True) + '\n').encode())
        _create_exclusive(rb, (json.dumps(base, sort_keys=True) + '\n').encode())
    except FileExistsError:
        return None, {'error': 'receipt_race_or_preexisting'}
    except Exception as e:
        return None, {'error': 'receipt_create_failed:' + type(e).__name__}
    consumed_doc = dict(sentinel_doc)
    consumed_doc['state'] = 'CONSUMED'
    consumed_doc['consumed_at_utc'] = now
    consumed_doc['consumed_run_id'] = run_id
    consumed_doc['receipt_a_sha256'] = sha(ra.read_bytes())
    consumed_doc['receipt_b_initial_sha256'] = sha(rb.read_bytes())
    try:
        _write_sentinel_atomic(sentinel_path, consumed_doc)
    except Exception as e:
        return None, {'error': 'sentinel_consume_failed:' + type(e).__name__,
                      'run_id': run_id, 'receipt_a_exists': ra.exists(),
                      'receipt_b_exists': rb.exists()}
    return {'run_id': run_id, 'receipt_a': str(ra), 'receipt_b': str(rb),
            'sentinel_path': str(sentinel_path), 'claimed_at': now}, None


def _write_file_fsync(path, data):
    p = Path(path)
    if isinstance(data, str):
        data = data.encode('utf-8')
    p.write_bytes(data)
    with open(p, 'rb') as f:
        os.fsync(f.fileno())
    return {'bytes': len(data), 'sha256': sha(data)}


def _finalize_claim_and_evidence(claim_root, claim, res, pre_bytes, legacy_after, legacy_obs):
    res = dict(res)
    res.pop('_pre_bytes', None)
    run_id = claim['run_id']
    evdir = Path(claim_root) / 'evidence' / run_id
    evdir.mkdir(parents=True, exist_ok=True)
    files = {}
    export_errors = {}

    def record_write(name, data):
        try:
            info = _write_file_fsync(evdir / name, data)
            files[name] = info
        except Exception as e:
            export_errors[name] = type(e).__name__ + ': ' + str(e)

    if pre_bytes is not None:
        record_write('prestate.checkpoint', pre_bytes)
    if legacy_after is not None:
        try:
            legacy_cp = legacy_after.checkpoint()
        except Exception as e:
            export_errors['legacy_after.checkpoint'] = type(e).__name__ + ': ' + str(e)
        else:
            record_write('legacy_after.checkpoint', legacy_cp)
    if legacy_obs is not None:
        record_write('legacy_obs.json', json.dumps(legacy_obs, sort_keys=True, ensure_ascii=False))
    if res.get('post_checkpoint_bytes_b64'):
        try:
            record_write('poststate.checkpoint', base64.b64decode(res['post_checkpoint_bytes_b64']))
        except Exception as e:
            export_errors['poststate.checkpoint'] = type(e).__name__ + ': ' + str(e)
    if export_errors:
        res['evidence_export_errors'] = export_errors
        if res.get('status') == 'P1V3_COMPLETED':
            res['status'] = 'P1V3_STOP_EVIDENCE_EXPORT_FAIL'
    res['receipt'] = {
        'run_id': run_id, 'receipt_a': claim['receipt_a'], 'receipt_b': claim['receipt_b'],
        'sentinel_path': claim['sentinel_path'], 'claim_state': 'CONSUMED_BEFORE_STEP',
    }
    # Append final receipt; failure is fail-closed and cannot return COMPLETED.
    final_record = {
        'schema': 'P1V3-FINAL-RECEIPT-v1', 'run_id': run_id,
        'sentinel_id': res.get('sentinel_id'),
        'status': res.get('status'), 'mode': res.get('mode'),
        'physics_execution': res.get('physics_execution'),
        'step_function_attempts': res.get('step_function_attempts', res.get('step_function_calls', 0)),
        'step_function_completions': res.get('step_function_completions', 0),
        'evidence_files': files,
        'evidence_export_errors': export_errors,
    }
    try:
        _append_fsync(claim['receipt_b'],
                      (json.dumps(final_record, sort_keys=True, ensure_ascii=False) + '\n').encode())
        res['final_receipt_persisted'] = True
    except Exception as e:
        res['final_receipt_persisted'] = False
        res['final_receipt_error'] = type(e).__name__ + ': ' + str(e)
        res['status'] = 'P1V3_STOP_FINAL_RECEIPT_FAIL'
    # Write result evidence after final receipt decision so result never claims
    # COMPLETED if durable finalization failed.
    try:
        record_write('result.json', json.dumps(res, sort_keys=True, ensure_ascii=False, allow_nan=False))
        if 'result.json' in files:
            res['result_evidence_persisted'] = True
    except Exception as e:
        res['result_evidence_persisted'] = False
        res['result_evidence_error'] = type(e).__name__ + ': ' + str(e)
        res['status'] = 'P1V3_STOP_RESULT_EVIDENCE_FAIL'
        # Best-effort rewrite of result file with failure status if possible.
        try:
            _write_file_fsync(evdir / 'result.json',
                              json.dumps(res, sort_keys=True, ensure_ascii=False, allow_nan=False))
            files['result.json'] = {'bytes': (evdir / 'result.json').stat().st_size,
                                    'sha256': sha((evdir / 'result.json').read_bytes())}
        except Exception:
            pass
    res['evidence_dir'] = str(evdir)
    res['evidence_files'] = files
    return res


def execute_edge_with_step(step_fn, claim_root, auth_token, mode):
    if auth_token != AUTH_TOKEN:
        raise PermissionError('exact separate A/user P1-v3 authorization token required')
    if step_fn is None:
        raise ValueError('step function required')
    if mode == MOCK_MODE and step_fn is getattr(u1r, 'step', None):
        raise PermissionError('mock mode cannot use real u1r.step')
    if mode != MOCK_MODE and mode != 'AUTHORIZED_NATIVE':
        raise ValueError('invalid mode')
    sentinel_path = Path(claim_root) / 'sentinel.json'
    sentinel_doc, err = read_sentinel(sentinel_path)
    if sentinel_doc is None:
        return {'status': 'P1V3_SENTINEL_INVALID_OR_MISSING', 'error': err,
                'mode': mode, 'physics_execution': mode != MOCK_MODE,
                'step_function_attempts': 0, 'step_function_completions': 0,
                'native_step_calls': 0}
    if sentinel_doc['state'] == 'CONSUMED':
        return {'status': 'P1V3_ALREADY_CONSUMED', 'sentinel_id': sentinel_doc['sentinel_id'],
                'consumed_run_id': sentinel_doc.get('consumed_run_id'),
                'mode': mode, 'physics_execution': mode != MOCK_MODE,
                'step_function_attempts': 0, 'step_function_completions': 0,
                'native_step_calls': 0}
    claim, cerr = _claim_before_step(claim_root, sentinel_path, sentinel_doc)
    if claim is None:
        return {'status': 'P1V3_CLAIM_FAIL_CLOSED', 'claim_error': cerr,
                'mode': mode, 'physics_execution': mode != MOCK_MODE,
                'step_function_attempts': 0, 'step_function_completions': 0,
                'native_step_calls': 0}
    run_id = claim['run_id']
    out = {'run_id': run_id, 'claim_receipt': claim, 'mode': mode,
           'physics_execution': mode != MOCK_MODE, 'step_function_attempts': 0,
           'step_function_completions': 0, 'native_step_calls': 0,
           'sentinel_id': sentinel_doc['sentinel_id']}
    pre_bytes = None
    legacy_after = None
    legacy_obs = None
    try:
        state0, pre_bytes, pinfo = verify_pins_and_prestate_single_buffer()
        if state0 is None:
            res = {**out, 'status': 'P1V3_STOP_PIN_OR_PRESTATE_FAIL', 'pin_check': pinfo}
            return _finalize_claim_and_evidence(claim_root, claim, res, pre_bytes, None, None)
        out['pin_check'] = pinfo
        out['step_function_attempts'] = 1
        try:
            legacy_after, legacy_obs = step_fn(state0)
        except Exception as e:
            res = {**out, 'status': 'P1V3_STOP_LEGACY_EXCEPTION',
                   'step_function_attempts': 1, 'step_function_completions': 0,
                   'error': type(e).__name__ + ': ' + str(e)}
            return _finalize_claim_and_evidence(claim_root, claim, res, pre_bytes, None, None)
        out['step_function_completions'] = 1
        out['native_step_calls'] = 1 if mode == 'AUTHORIZED_NATIVE' else 0
        try:
            overlay = core.run_staged_overlay(state0, legacy_after, legacy_obs, mode=mode)
        except Exception as e:
            res = {**out, 'status': 'P1V3_STOP_UNEXPECTED_EXCEPTION',
                   'error': type(e).__name__ + ': ' + str(e)}
            return _finalize_claim_and_evidence(claim_root, claim, res, pre_bytes, legacy_after, legacy_obs)
        res = {**out, **overlay}
        res['step_function_attempts'] = 1
        res['step_function_completions'] = 1
        res['native_step_calls'] = 1 if mode == 'AUTHORIZED_NATIVE' else 0
        res = core.completion_gate(res, mode=mode)
        if res.get('status') == 'P1V2_COMPLETED':
            res['status'] = 'P1V3_COMPLETED'
        elif isinstance(res.get('status'), str) and res['status'].startswith('P1V2_STOP'):
            res['status'] = res['status'].replace('P1V2_STOP', 'P1V3_STOP', 1)
        return _finalize_claim_and_evidence(claim_root, claim, res, pre_bytes, legacy_after, legacy_obs)
    except Exception as e:
        res = {**out, 'status': 'P1V3_STOP_UNEXPECTED_EXCEPTION',
               'error': type(e).__name__ + ': ' + str(e)}
        return _finalize_claim_and_evidence(claim_root, claim, res, pre_bytes, legacy_after, legacy_obs)


def execute_one_shot(auth_token):
    if auth_token != AUTH_TOKEN:
        raise PermissionError('exact separate A/user P1-v3 authorization token required')
    return execute_edge_with_step(u1r.step, FIXED_CLAIM_ROOT, auth_token, 'AUTHORIZED_NATIVE')
