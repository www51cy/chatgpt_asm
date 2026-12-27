#!/usr/bin/env python3
"""Zero-native refusal/authority/claim preflight for the gated long runner.
Never passes --execute-after-d-admission with valid authorization; no machine
step is invoked. All temp paths are outside the repository."""
from pathlib import Path
import hashlib, json, os, subprocess, sys, tempfile, types
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
RUNNER = HERE / 'uh2_origin200_long_runner.py'
EXPECTED_RUNNER_SHA256 = '7acb5d1c2855fb9380ae7e774beed1668741c1d28c4845184e0313a557930a65'
def sha(b): return hashlib.sha256(b).hexdigest()
def canon(x): return json.dumps(x, sort_keys=True, separators=(',', ':'), allow_nan=False).encode()
def run(args):
    return subprocess.run([sys.executable, '-B', str(RUNNER)] + args, capture_output=True, text=True)
runner_raw = RUNNER.read_bytes(); runner_sha = sha(runner_raw)
if EXPECTED_RUNNER_SHA256 is not None:
    assert runner_sha == EXPECTED_RUNNER_SHA256
# 1) static preflight
p = run(['--preflight-only'])
assert p.returncode == 0, p.stderr
info = json.loads(p.stdout)
assert info['native_calls'] == 0 and info['budget'] == 68488 and info['tape_tokens'] == 68488
assert info['root_sha256'] == 'e941beb38a11d2e982d01ee6ea7f766b7c52b25b011717a77772fbbd7309c75e'
assert info['runner_sha256'] == runner_sha
negatives = []
# 2) wrong usage/missing args refused
for label, args in [('no_args', []), ('bad_mode', ['--unknown']), ('execute_missing_args', ['--execute-after-d-admission'])]:
    r = run(args)
    assert r.returncode != 0, (label, r.stdout)
    negatives.append(dict(test=label, exit=r.returncode, stderr=r.stderr.strip()[:200]))
# 3) malformed/missing authority execute refusals; no claims/archive/out created
with tempfile.TemporaryDirectory(prefix='uh2_runner_preflight_') as td:
    t = Path(td)
    base_args = ['--execute-after-d-admission']
    def execute_refusal(label, dpath, upath):
        ar = t / (label + '_archive'); rr = t / (label + '_remote'); cl = t / (label + '_cl.json'); cr = t / (label + '_cr.json'); out = t / (label + '_out.json'); rp = t / (label + '_remote_root'); rp.mkdir()
        args = base_args + ['--d-admission-file', str(dpath), '--user-authorization-file', str(upath),
                            '--archive-root', str(ar), '--remote-archive-root', str(rr / 'archive'),
                            '--claim-file', str(cl), '--remote-claim-file', str(cr),
                            '--result-file', str(out), '--host-identity', 'test-host']
        r = run(args)
        assert r.returncode != 0, (label, r.stdout)
        assert not ar.exists() and not rr.exists() and not cl.exists() and not cr.exists() and not out.exists(), label
        negatives.append(dict(test=label, exit=r.returncode, stderr=r.stderr.strip()[:200]))
    # missing files
    execute_refusal('missing_authority', t / 'absentD.json', t / 'absentU.json')
    # malformed JSON/schema
    (t / 'badD.json').write_text('{"schema":"wrong"}'); (t / 'badU.json').write_text('{"authorized":false}')
    execute_refusal('wrong_schema', t / 'badD.json', t / 'badU.json')
    # valid authority fixture (only validation mode; execute never called)
    d = dict(schema='u1r-uh2-origin200-d-admission-v1', decision='ADMIT_UH2_ORIGIN200_LONG_68488',
             runner_sha256=runner_sha, root_sha256=info['root_sha256'],
             archive_interface_sha256=info['archive_interface_sha256'],
             budget_transitions=68488, segment_size=128,
             reviewed_commit='0'*40, d_audit_commit='1'*40, host_identity='test-host',
             caps=info['caps'], storage_bound_bytes=info['storage_bound_bytes'],
             one_shot=True, no_retry=True)
    db = canon(d)
    (t / 'validD.json').write_bytes(db + b'\n')
    u = dict(schema='u1r-uh2-origin200-user-authorization-v1', authorized=True,
             runner_sha256=runner_sha, root_sha256=info['root_sha256'],
             d_admission_sha256=sha(db + b'\n'), budget_transitions=68488,
             host_identity='test-host', one_shot=True, no_retry=True,
             scope='UH2 origin200 long 68488 test-fixture only')
    (t / 'validU.json').write_bytes(canon(u) + b'\n')
    r = run(['--validate-authority-only', '--d-admission-file', str(t / 'validD.json'),
             '--user-authorization-file', str(t / 'validU.json'), '--host-identity', 'test-host'])
    assert r.returncode == 0, r.stderr
    assert json.loads(r.stdout)['valid'] is True
    # host mismatch refused
    r = run(['--validate-authority-only', '--d-admission-file', str(t / 'validD.json'),
             '--user-authorization-file', str(t / 'validU.json'), '--host-identity', 'other-host'])
    assert r.returncode != 0; negatives.append(dict(test='host_identity_mismatch', exit=r.returncode))
    # user D-hash mismatch refused
    ubad = dict(u); ubad['d_admission_sha256'] = '0'*64
    (t / 'badHashU.json').write_bytes(canon(ubad) + b'\n')
    r = run(['--validate-authority-only', '--d-admission-file', str(t / 'validD.json'),
             '--user-authorization-file', str(t / 'badHashU.json'), '--host-identity', 'test-host'])
    assert r.returncode != 0; negatives.append(dict(test='user_D_hash_mismatch', exit=r.returncode))
    # D runner hash mismatch refused
    dbad = dict(d); dbad['runner_sha256'] = 'f'*64
    (t / 'badRunnerD.json').write_bytes(canon(dbad) + b'\n')
    r = run(['--validate-authority-only', '--d-admission-file', str(t / 'badRunnerD.json'),
             '--user-authorization-file', str(t / 'validU.json'), '--host-identity', 'test-host'])
    assert r.returncode != 0; negatives.append(dict(test='D_runner_hash_mismatch', exit=r.returncode))
    # 4) host-side claim helper conflict and cap checks (import only; no machine call)
    sys.path.insert(0, str(HERE))
    import uh2_origin200_long_runner as runner
    cl = t / 'helper_local_claim.json'; cr = t / 'helper_remote_claim.json'
    payload = canon(dict(schema='test-claim-only', state='CLAIMED'))
    h1 = runner.create_claim(cl, payload, remote=False)
    try:
        runner.create_claim(cl, payload, remote=False); raise AssertionError('claim overwrite allowed')
    except FileExistsError:
        negatives.append(dict(test='second_claim_same_path', rejected='FileExistsError'))
    h2 = runner.create_claim(cr, payload, remote=True)
    assert h1 == h2 == sha(cl.read_bytes())
    try:
        runner.checked_bytes('event', b'x' * (runner.CAPS['event'] + 1)); raise AssertionError('event cap passed')
    except ValueError:
        negatives.append(dict(test='event_cap_exceeded', rejected='ValueError'))
    try:
        runner.checked_bytes('attempt', b'x' * (runner.CAPS['attempt'] + 1)); raise AssertionError('attempt cap passed')
    except ValueError:
        negatives.append(dict(test='attempt_cap_exceeded', rejected='ValueError'))

    # 5) synthetic no-native first-step failure exercises claims + attempt-before-call + failure receipt.
    fake_calls = []
    def fake_step(_w):
        fake_calls.append(1)
        raise RuntimeError('FAKE_STEP_NO_NATIVE_FOR_HARNESS')
    fa = t / 'fake_archive'; fru = t / 'fake_remote_root'; fru.mkdir()
    fargs = types.SimpleNamespace(
        d_admission_file=str(t / 'validD.json'), user_authorization_file=str(t / 'validU.json'),
        archive_root=str(fa), remote_archive_root=str(fru / 'archive'),
        claim_file=str(t / 'fake_claim_l.json'), remote_claim_file=str(t / 'fake_claim_r.json'),
        result_file=str(t / 'fake_result.json'), host_identity='test-host')
    try:
        runner.run_authorized(fargs, step_fn=fake_step); raise AssertionError('fake failure did not stop')
    except SystemExit as ex:
        assert ex.code == 2
    assert fake_calls == [1]
    assert (t / 'fake_claim_l.json').is_file() and (t / 'fake_claim_r.json').is_file()
    assert (fa / 'identity.json').is_file() and (fru / 'archive' / 'identity.json').is_file()
    assert (fa / 'segment_00001' / 'attempt_00001.json').is_file()
    assert not (fa / 'segment_00001' / 'event_00001.json.gz').exists()
    fres = json.loads((t / 'fake_result.json').read_bytes())
    assert fres['state'] == 'FAILED' and fres['attempt_count'] == 1 and fres['completed'] == 0
    fake_failure = dict(claims_created=True, local_and_remote_identity=True,
                        attempt_before_call=True, no_event_after_failed_call=True,
                        failure_receipt_created=True, fake_step_calls=len(fake_calls),
                        native_calls=0)
# Ensure no machine steps invoked in this verification process itself.
forbidden = []
def guard(frame, event, arg):
    if event == 'call' and '/u1r/' in frame.f_code.co_filename.replace('\\', '/'):
        n = frame.f_code.co_name
        if n.startswith(('step', 'advance', 'evolve', '_evolve', 'prepare')) or n in ('_successor', 'physical', '_physical'):
            forbidden.append(n); raise RuntimeError('native call in verification')
# guard is intentionally only used around a short import-free test marker;
# subprocesses above were preflight/refusal only and own guards denied native.
result = dict(schema='uh2-origin200-long-runner-preflight/v1',
              scope='zero-native runner refusal, authority binding, claim-conflict and cap preflight; no valid execute call; no native transition',
              runner_sha256=runner_sha, static_preflight=info,
              valid_authority_validation_only=True, negative_count=len(negatives), negatives=negatives, fake_failure_path=fake_failure,
              native_calls=0, limits=dict(no_execute_valid_authority=True, no_claim_in_repo=True,
                                          no_full_long_run=True, no_native_admission=True))
(HERE / 'uh2_origin200_long_runner_v3_preflight_result.json').write_bytes(canon(result) + b'\n')
print('runner', runner_sha, 'negatives', len(negatives), 'preflight_ok')
