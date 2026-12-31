#!/usr/bin/env python3
"""P1-v2 corrected one-shot executor with durable consumed-before-step claim,
single-buffer pin/prestate verification and full evidence export.

Public execute_one_shot(auth_token) always uses the fixed live claim root and
the real frozen u1r.step; no native execution is performed without an explicit
A/user-created sentinel at the fixed live root plus the authorization token.
Zero-native control-flow tests call the internal function through the separate
test harness with a non-physics stub step and are explicitly labelled mock.
"""
from __future__ import annotations
import base64, datetime, hashlib, json, os, socket, sys, uuid
from pathlib import Path

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
U1R_SRC = ROOT / 'bases/U1-R/src'
M8_DIR = ROOT / 'artifacts/M8_MINIMAL_UNIT_WHOLE_COMPOSITION'
for p in (str(U1R_SRC), str(M8_DIR), str(HERE)):
    if p not in sys.path:
        sys.path.insert(0, p)
from u1r import state as st
import u1r
import m8_candidate as m8
import p1v2_executor_core as core

PIN_MANIFEST_PATH = HERE / 'p1v2_pin_manifest.json'
EXPECTED_PIN_MANIFEST_SHA = 'ed6483244d24c5a69997a1c0b6a072e8870e37a3680ee3f981ed8c2bc88daacc'
PRESTATE_REL = 'artifacts/P1_SINGLE_LEGAL_EDGE_JOINT_W_CONSUMER/p1_prestate_checkpoint.json'
EXPECTED_PRESTATE_SHA = '7bc61ec7a4ba94d20bdde912fe49592ea53d2b296061c64cc939e62bf8c7179a'
SENTINEL_TEMPLATE_PATH = HERE / 'p1v2_claim_sentinel_template.json'
FIXED_CLAIM_ROOT = HERE / 'live_claim_root'
FIXED_SENTINEL_PATH = FIXED_CLAIM_ROOT / 'sentinel.json'
AUTH_TOKEN = 'A_USER_ONE_SHOT_P1V2_EDGE_AUTHORIZATION_REQUIRED'
PACKAGE_ID = 'P1V2_ONE_SHOT_SINGLE_LEGAL_EDGE_V1'
MOCK_MODE = core.MOCK_STUB_NOT_PHYSICS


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


def _sentinel_expected_fields():
    return {
        'schema': 'P1V2-CLAIM-SENTINEL-v1',
        'package_id': PACKAGE_ID,
        'candidate_executor_sha256': _own_source_sha(),
        'pin_manifest_sha256': EXPECTED_PIN_MANIFEST_SHA,
        'prestate_sha256': EXPECTED_PRESTATE_SHA,
    }


def read_sentinel(path):
    p = Path(path)
    if not p.is_file():
        return None, 'sentinel_missing'
    try:
        raw = p.read_bytes()
        doc = _strict_loads(raw.decode('utf-8'))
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
    """Verify pin manifest and every pinned file, reading prestate bytes once
    and restoring from the same bytes (no re-read / TOCTOU)."""
    man_raw = PIN_MANIFEST_PATH.read_bytes()
    if sha(man_raw) != EXPECTED_PIN_MANIFEST_SHA:
        return None, None, {'ok': False, 'error': 'pin_manifest_sha_mismatch'}
    try:
        man = _strict_loads(man_raw.decode('utf-8'))
    except Exception as e:
        return None, None, {'ok': False, 'error': 'pin_manifest_parse:' + type(e).__name__}
    files = man.get('files')
    if not isinstance(files, dict) or not files:
        return None, None, {'ok': False, 'error': 'pin_manifest_files_invalid'}
    pre_bytes = None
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
    if pre_bytes is None or sha(pre_bytes) != EXPECTED_PRESTATE_SHA:
        return None, None, {'ok': False, 'error': 'prestate_bytes_missing_or_sha_mismatch'}
    try:
        hw = st.HistoryWorld.restore(pre_bytes)
    except Exception as e:
        return None, None, {'ok': False, 'error': 'prestate_restore:' + type(e).__name__}
    return hw, pre_bytes, {'ok': True, 'pin_count': len(files),
                           'manifest_sha256': EXPECTED_PIN_MANIFEST_SHA,
                           'prestate_sha256': EXPECTED_PRESTATE_SHA,
                           'prestate_digest': hw.digest()}


def _claim_before_step(claim_root, sentinel_path, sentinel_doc):
    """Atomically mark consumed before any validation/step. Returns receipt info
    or structured failure; never overwrites an existing receipt."""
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
        'schema': 'P1V2-CLAIM-RECEIPT-v1', 'package_id': PACKAGE_ID,
        'run_id': run_id, 'sentinel_id': sentinel_doc['sentinel_id'],
        'candidate_executor_sha256': _own_source_sha(),
        'pin_manifest_sha256': EXPECTED_PIN_MANIFEST_SHA,
        'prestate_sha256': EXPECTED_PRESTATE_SHA,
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


def _write_evidence(claim_root, run_id, result, pre_bytes=None, legacy_after=None, legacy_obs=None):
    evdir = Path(claim_root) / 'evidence' / run_id
    evdir.mkdir(parents=True, exist_ok=True)
    files = {}
    def w(name, data):
        p = evdir / name
        if isinstance(data, str):
            data = data.encode('utf-8')
        p.write_bytes(data)
        with open(p, 'rb') as f:
            os.fsync(f.fileno())
        files[name] = {'bytes': len(data), 'sha256': sha(data)}
    if pre_bytes is not None:
        w('prestate.checkpoint', pre_bytes)
    if legacy_after is not None:
        try:
            w('legacy_after.checkpoint', legacy_after.checkpoint())
        except Exception:
            pass
    if legacy_obs is not None:
        w('legacy_obs.json', json.dumps(legacy_obs, sort_keys=True, ensure_ascii=False))
    if result.get('post_checkpoint_bytes_b64'):
        w('poststate.checkpoint', base64.b64decode(result['post_checkpoint_bytes_b64']))
    # Avoid duplicate huge post bytes in result JSON summary? Keep in result full for mock export.
    w('result.json', json.dumps(result, sort_keys=True, ensure_ascii=False, allow_nan=False))
    return str(evdir), files


def execute_edge_with_step(step_fn, claim_root, auth_token, mode):
    """Internal core; public entry fixes step_fn=u1r.step and live root.
    Tests/harness call only with a non-physics stub and mode MOCK."""
    if auth_token != AUTH_TOKEN:
        raise PermissionError('exact separate A/user P1-v2 authorization token required')
    if step_fn is None:
        raise ValueError('step function required')
    if mode == MOCK_MODE and step_fn is getattr(u1r, 'step', None):
        raise PermissionError('mock mode cannot use real u1r.step')
    if mode != MOCK_MODE and mode != 'AUTHORIZED_NATIVE':
        raise ValueError('invalid mode')
    sentinel_path = Path(claim_root) / 'sentinel.json'
    sentinel_doc, err = read_sentinel(sentinel_path)
    if sentinel_doc is None:
        return {'status': 'P1V2_SENTINEL_INVALID_OR_MISSING', 'error': err,
                'mode': mode, 'physics_execution': mode != MOCK_MODE,
                'step_function_calls': 0, 'native_step_calls': 0}
    if sentinel_doc['state'] == 'CONSUMED':
        return {'status': 'P1V2_ALREADY_CONSUMED', 'sentinel_id': sentinel_doc['sentinel_id'],
                'consumed_run_id': sentinel_doc.get('consumed_run_id'),
                'mode': mode, 'physics_execution': mode != MOCK_MODE,
                'step_function_calls': 0, 'native_step_calls': 0}
    claim, cerr = _claim_before_step(claim_root, sentinel_path, sentinel_doc)
    if claim is None:
        return {'status': 'P1V2_CLAIM_FAIL_CLOSED', 'claim_error': cerr,
                'mode': mode, 'physics_execution': mode != MOCK_MODE,
                'step_function_calls': 0, 'native_step_calls': 0}
    run_id = claim['run_id']
    out = {'run_id': run_id, 'claim_receipt': claim, 'mode': mode,
           'physics_execution': mode != MOCK_MODE, 'step_function_calls': 0,
           'native_step_calls': 0}
    try:
        state0, pre_bytes, pinfo = verify_pins_and_prestate_single_buffer()
        if state0 is None:
            res = {**out, 'status': 'P1V2_STOP_PIN_OR_PRESTATE_FAIL', 'pin_check': pinfo}
        else:
            out['pin_check'] = pinfo
            try:
                legacy_after, legacy_obs = step_fn(state0)
                out['step_function_calls'] = 1
                out['native_step_calls'] = 1 if mode == 'AUTHORIZED_NATIVE' else 0
            except Exception as e:
                res = {**out, 'status': 'P1V2_STOP_LEGACY_EXCEPTION',
                       'error': type(e).__name__ + ': ' + str(e)}
                res['_pre_bytes'] = pre_bytes
                return _finalize_claim_and_evidence(claim_root, claim, res, pre_bytes,
                                                    None, None)
            res = core.run_staged_overlay(state0, legacy_after, legacy_obs, mode=mode)
            res = {**out, **res}
            res.setdefault('step_function_calls', 1)
            res.setdefault('native_step_calls', 1 if mode == 'AUTHORIZED_NATIVE' else 0)
            res = core.completion_gate(res, mode=mode)
            return _finalize_claim_and_evidence(claim_root, claim, res, pre_bytes,
                                                legacy_after, legacy_obs)
        return _finalize_claim_and_evidence(claim_root, claim, res, None, None, None)
    except Exception as e:
        res = {**out, 'status': 'P1V2_STOP_UNEXPECTED_EXCEPTION',
               'error': type(e).__name__ + ': ' + str(e)}
        return _finalize_claim_and_evidence(claim_root, claim, res, None, None, None)


def _finalize_claim_and_evidence(claim_root, claim, res, pre_bytes, legacy_after, legacy_obs):
    res = dict(res)
    res.pop('_pre_bytes', None)
    res['receipt'] = {
        'run_id': claim['run_id'], 'receipt_a': claim['receipt_a'],
        'receipt_b': claim['receipt_b'], 'sentinel_path': claim['sentinel_path'],
        'claim_state': 'CONSUMED_BEFORE_STEP',
    }
    evdir, files = _write_evidence(claim_root, claim['run_id'], res,
                                   pre_bytes, legacy_after, legacy_obs)
    res['evidence_dir'] = evdir
    res['evidence_files'] = files
    try:
        final = {'schema': 'P1V2-FINAL-RECEIPT-v1', 'run_id': claim['run_id'],
                 'sentinel_id': res.get('sentinel_id'),
                 'status': res.get('status'), 'mode': res.get('mode'),
                 'physics_execution': res.get('physics_execution'),
                 'step_function_calls': res.get('step_function_calls'),
                 'evidence_files': files}
        _append_fsync(claim['receipt_b'], (json.dumps(final, sort_keys=True) + '\n').encode())
    except Exception:
        pass
    return res


def execute_one_shot(auth_token):
    """Production entry: fixed live claim root, real frozen u1r.step only after
    exact authorization + valid UNCONSUMED sentinel + durable claim."""
    if auth_token != AUTH_TOKEN:
        raise PermissionError('exact separate A/user P1-v2 authorization token required')
    return execute_edge_with_step(u1r.step, FIXED_CLAIM_ROOT, auth_token, 'AUTHORIZED_NATIVE')
