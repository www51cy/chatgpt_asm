#!/usr/bin/env python3
"""Zero-native refusal/trust/resource/claim preflight for long runner v5.
Never calls a native machine entry; temporary fake-step tests are host-only."""
from pathlib import Path
import hashlib, json, os, subprocess, sys, tempfile, types
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
RUNNER = HERE / 'uh2_origin200_long_runner.py'
EXPECTED_RUNNER_SHA256 = None  # filled after final runner hash
def sha(b): return hashlib.sha256(b).hexdigest()
def canon(x): return json.dumps(x, sort_keys=True, separators=(',', ':'), allow_nan=False).encode()
def run(args):
    return subprocess.run([sys.executable, '-B', str(RUNNER)] + args, capture_output=True, text=True)
runner_raw = RUNNER.read_bytes(); runner_sha = sha(runner_raw)
if EXPECTED_RUNNER_SHA256 is not None:
    assert runner_sha == EXPECTED_RUNNER_SHA256
p = run(['--preflight-only']); assert p.returncode == 0, p.stderr
info = json.loads(p.stdout)
assert info['native_calls'] == 0 and info['budget'] == 68488 and info['tape_tokens'] == 68488
assert info['root_sha256'] == 'e941beb38a11d2e982d01ee6ea7f766b7c52b25b011717a77772fbbd7309c75e'
assert info['runner_sha256'] == runner_sha
host = info['host_identity']
negatives = []
for label, args in [('no_args', []), ('bad_mode', ['--unknown']), ('execute_missing_args', ['--execute-after-d-admission'])]:
    r = run(args); assert r.returncode != 0, (label, r.stdout)
    negatives.append(dict(test=label, exit=r.returncode))
sys.path.insert(0, str(HERE))
import uh2_origin200_long_runner as runner
# Positive-path fake-step and failure mechanics use monkeypatched authority only in-process;
# public CLI valid-authority path remains git-commit/host-anchored and untested without real D/user.
with tempfile.TemporaryDirectory(prefix='uh2_runner_preflight_') as td:
    t = Path(td)
    base_args = ['--execute-after-d-admission']
    def execute_refusal(label, dpath, upath, ucommit='0'*40):
        ar = t / (label + '_archive'); rr = t / (label + '_remote'); cl = t / (label + '_cl.json'); cr = t / (label + '_cr.json'); out = t / (label + '_out.json'); rp = t / (label + '_remote_root'); rp.mkdir()
        args = base_args + ['--d-admission-file', str(dpath), '--user-authorization-file', str(upath),
                            '--user-authorization-commit', ucommit,
                            '--d-admission-commit', '3'*40, '--archive-root', str(ar), '--remote-archive-root', str(rr / 'archive'),
                            '--claim-file', str(cl), '--remote-claim-file', str(cr),
                            '--result-file', str(out), '--host-identity', host]
        r = run(args); assert r.returncode != 0, (label, r.stdout)
        assert not ar.exists() and not rr.exists() and not cl.exists() and not cr.exists() and not out.exists(), label
        negatives.append(dict(test=label, exit=r.returncode))
    execute_refusal('missing_authority', t / 'absentD.json', t / 'absentU.json')
    (t / 'badD.json').write_text('{"schema":"wrong"}'); (t / 'badU.json').write_text('{"authorized":false}')
    execute_refusal('wrong_schema', t / 'badD.json', t / 'badU.json')
    # D1: self-created valid-shaped file with all-zero reviewed/audit commits outside repo must refuse
    d = dict(schema='u1r-uh2-origin200-d-admission-v1', decision='ADMIT_UH2_ORIGIN200_LONG_68488',
             runner_sha256=runner_sha, root_sha256=info['root_sha256'],
             archive_interface_sha256=info['archive_interface_sha256'],
             budget_transitions=68488, segment_size=128,
             reviewed_commit='0'*40, d_audit_commit='1'*40, host_identity=host,
             run_id='uh2-test-fixture-0001', caps=info['caps'],
             storage_bound_bytes=info['storage_bound_bytes'], one_shot=True, no_retry=True,
             paths={k: str(t / ('bound_' + k)) for k in runner.PATH_KEYS})
    (t / 'selfD.json').write_bytes(canon(d)+b'\n')
    u = dict(schema='u1r-uh2-origin200-user-authorization-v1', authorized=True,
             runner_sha256=runner_sha, root_sha256=info['root_sha256'],
             d_admission_sha256=sha((t / 'selfD.json').read_bytes()), budget_transitions=68488,
             host_identity=host, one_shot=True, no_retry=True, run_id=d['run_id'], paths=d['paths'],
             scope='UH2 origin200 long 68488 forged fixture')
    (t / 'selfU.json').write_bytes(canon(u)+b'\n')
    execute_refusal('self_created_untrusted_authority', t / 'selfD.json', t / 'selfU.json', '2'*40)
    # D1b: authority file placed under repo path but with nonexistent fake commits still refuses
    tmpD = ROOT / '.uh2_runner_forged_AUDIT_TEST.json'
    try:
        tmpD.write_bytes(canon(d)+b'\n')
        r = run(['--validate-authority-only', '--d-admission-file', str(tmpD),
                 '--user-authorization-file', str(t / 'selfU.json'), '--user-authorization-commit', '2'*40, '--d-admission-commit', '3'*40,
                 '--host-identity', host])
        assert r.returncode != 0
        negatives.append(dict(test='fake_commit_under_repo_refused', exit=r.returncode))
    finally:
        tmpD.unlink(missing_ok=True)
    # Helper-level D2 path binding rejection
    good_args = types.SimpleNamespace(
        archive_root=str(t/'b_archive'), remote_archive_root=str(t/'b_remote/archive'),
        claim_file=str(t/'b_cl.json'), remote_claim_file=str(t/'b_cr.json'),
        result_file=str(t/'b_out.json'))
    paths = {k: str(Path(getattr(good_args, k)).resolve()) for k in ('archive_root','remote_archive_root','claim_file','remote_claim_file','result_file')}
    paths['global_claim_file'] = str(Path(runner.GLOBAL_CLAIM_PATH).resolve())
    d2 = dict(d); d2['paths'] = paths
    runner.check_bound_paths(d2, good_args)
    changed = types.SimpleNamespace(**vars(good_args)); changed.claim_file = str(t/'other_claim.json')
    try:
        runner.check_bound_paths(d2, changed); raise AssertionError('D2 changed path accepted')
    except ValueError:
        negatives.append(dict(test='D2_changed_bound_path_refused', rejected='ValueError'))
    # Fake mechanics harness: monkeypatch in-process authority and global claim path to temp only.
    orig_validate = runner.validate_authority; orig_global = runner.GLOBAL_CLAIM_PATH
    try:
        def fake_validate(*args):
            return d2, u, sha(canon(d2)+b'\n'), sha(canon(u)+b'\n'), runner_sha
        runner.validate_authority = fake_validate
        # D4 low-disk refusal: free 3GiB > reserve 2GiB but < storage_bound 9.546GB
        runner.GLOBAL_CLAIM_PATH = t / 'fake_global_claim.json'
        d4 = dict(d2); d4['paths'] = dict(paths)
        d4['paths']['global_claim_file'] = str(runner.GLOBAL_CLAIM_PATH.resolve())
        # paths in d must match args incl global claim path; rebuild helper for each
        def fake_args(tag):
            ar=t/(tag+'_archive'); rr=t/(tag+'_remote_root'); rr.mkdir(exist_ok=True)
            a=types.SimpleNamespace(d_admission_file=str(t/'selfD.json'), user_authorization_file=str(t/'selfU.json'),
                user_authorization_commit='2'*40, d_admission_commit='3'*40, archive_root=str(ar), remote_archive_root=str(rr/'archive'),
                claim_file=str(t/(tag+'_cl.json')), remote_claim_file=str(t/(tag+'_cr.json')),
                result_file=str(t/(tag+'_out.json')), host_identity=host)
            return a
        a4 = fake_args('lowdisk')
        dd4 = dict(d2); dd4['paths'] = {k: str(Path(getattr(a4, k)).resolve()) for k in ('archive_root','remote_archive_root','claim_file','remote_claim_file','result_file')}; dd4['paths']['global_claim_file'] = str(runner.GLOBAL_CLAIM_PATH.resolve())
        def fake_disk(path):
            return types.SimpleNamespace(free=3*(1<<30), total=4*(1<<30), used=1*(1<<30))
        orig_disk = runner.shutil.disk_usage; runner.shutil.disk_usage = fake_disk
        try:
            d4_tuple=(dd4,u,sha(canon(dd4)+b'\n'),sha(canon(u)+b'\n'),runner_sha)
            runner.validate_authority=lambda *args: d4_tuple
            calls=[]; runner.run_authorized(a4, step_fn=lambda w:(calls.append(1),(_ for _ in ()).throw(RuntimeError('should not call')))[1])
            raise AssertionError('D4 low disk entered call')
        except SystemExit:
            assert calls==[] and not Path(a4.claim_file).exists() and not Path(a4.remote_claim_file).exists()
            assert not runner.GLOBAL_CLAIM_PATH.exists() and not Path(a4.result_file).exists()
            negatives.append(dict(test='D4_low_disk_refused_before_claims', rejected='SystemExit'))
        finally:
            runner.shutil.disk_usage = orig_disk
        # D3 remote claim failure must create failure receipt while local/global claims remain consumed.
        # Set remote claim parent to a regular file to force create_claim failure.
        a3 = fake_args('remoteclaimfail')
        blocker = t/'remote_claim_parent_file'; blocker.write_text('x')
        a3.remote_claim_file = str(blocker / 'claim.json')
        dd3 = dict(d2); dd3['paths'] = {k: str(Path(getattr(a3, k)).resolve()) for k in ('archive_root','remote_archive_root','claim_file','remote_claim_file','result_file')}; dd3['paths']['global_claim_file'] = str(runner.GLOBAL_CLAIM_PATH.resolve())
        # a3.remote_archive_root parent exists? rr path from fake_args exists; fine
        d3_tuple=(dd3,u,sha(canon(dd3)+b'\n'),sha(canon(u)+b'\n'),runner_sha)
        runner.validate_authority=lambda *args: d3_tuple
        runner.GLOBAL_CLAIM_PATH = t/'fake_global_claim3.json'; dd3['paths']['global_claim_file']=str(runner.GLOBAL_CLAIM_PATH.resolve())
        calls3=[]
        try:
            runner.run_authorized(a3, step_fn=lambda w:(calls3.append(1),(_ for _ in ()).throw(RuntimeError('no call')))[1])
            raise AssertionError('D3 remote claim failure did not stop')
        except SystemExit as ex:
            assert ex.code==2 and calls3==[]
            fres=json.loads(Path(a3.result_file).read_bytes())
            assert fres['state']=='FAILED' and fres['attempt_count']==0 and fres['completed']==0
            assert fres['claim_global_sha256'] and fres['claim_local_sha256'] and fres['claim_remote_sha256'] is None
            assert Path(a3.claim_file).exists() and runner.GLOBAL_CLAIM_PATH.exists()
            negatives.append(dict(test='D3_remote_claim_failure_receipt', exit=ex.code))
        # D3b: primary result receipt creation fails; fallback receipt must persist (no swallowed state).
        a6 = fake_args('resultwritefail'); runner.GLOBAL_CLAIM_PATH = t/'fake_global_claim6.json'
        dd6 = dict(d2); dd6['paths'] = {k: str(Path(getattr(a6, k)).resolve()) for k in ('archive_root','remote_archive_root','claim_file','remote_claim_file','result_file')}; dd6['paths']['global_claim_file']=str(runner.GLOBAL_CLAIM_PATH.resolve())
        runner.validate_authority=lambda *args: (dd6,u,sha(canon(dd6)+b'\n'),sha(canon(u)+b'\n'),runner_sha)
        orig_cc = runner.create_claim
        def cc_fail_result(path, data):
            if str(path) == a6.result_file: raise OSError('injected primary result write failure')
            return orig_cc(path, data)
        runner.create_claim = cc_fail_result
        try:
            def fake_step6(w): raise RuntimeError('FAKE_STEP_RESULT_WRITE_FAIL')
            try:
                runner.run_authorized(a6, step_fn=fake_step6); raise AssertionError('D3b did not stop')
            except SystemExit as ex:
                assert ex.code==2
                fb = Path(a6.result_file + '.FAILURE_FALLBACK.json')
                assert fb.exists(), 'fallback failure receipt missing'
                fres6 = json.loads(fb.read_bytes())
                assert fres6['state']=='FAILED' and fres6['error']=='FAKE_STEP_RESULT_WRITE_FAIL'
                assert fres6['receipt_write_errors'][0]['error']=='OSError'
                negatives.append(dict(test='D3_result_receipt_fallback', exit=ex.code))
        finally:
            runner.create_claim = orig_cc
        # Fake first-step failure after authorized claims (D1 mechanics only; no native).
        a5 = fake_args('fakestep');
        dd5 = dict(d2); dd5['paths'] = {k: str(Path(getattr(a5, k)).resolve()) for k in ('archive_root','remote_archive_root','claim_file','remote_claim_file','result_file')}; runner.GLOBAL_CLAIM_PATH = t/'fake_global_claim5.json'; dd5['paths']['global_claim_file']=str(runner.GLOBAL_CLAIM_PATH.resolve())
        d5_tuple=(dd5,u,sha(canon(dd5)+b'\n'),sha(canon(u)+b'\n'),runner_sha)
        runner.validate_authority=lambda *args: d5_tuple
        fake_calls=[]; orig_disk=runner.shutil.disk_usage; runner.shutil.disk_usage=lambda p: types.SimpleNamespace(free=64*(1<<30), total=100*(1<<30), used=36*(1<<30))
        try:
            def fake_step(w): fake_calls.append(1); raise RuntimeError('FAKE_STEP_NO_NATIVE')
            try:
                runner.run_authorized(a5, step_fn=fake_step); raise AssertionError('fake fail did not stop')
            except SystemExit as ex:
                assert ex.code==2 and fake_calls==[1]
                fres=json.loads(Path(a5.result_file).read_bytes())
                assert fres['state']=='FAILED' and fres['attempt_count']==1 and fres['completed']==0
                assert Path(a5.claim_file).exists() and Path(a5.remote_claim_file).exists() and runner.GLOBAL_CLAIM_PATH.exists()
                assert not (Path(a5.archive_root)/'segment_00001'/'event_00001.json.gz').exists()
                fake_failure=dict(claims_created=True, attempt_before_call=True, no_event=True,
                                  failure_receipt=True, fake_calls=1, native_calls=0)
        finally:
            runner.shutil.disk_usage = orig_disk
    finally:
        runner.validate_authority = orig_validate; runner.GLOBAL_CLAIM_PATH = orig_global
result = dict(schema='uh2-origin200-long-runner-v5-preflight/v1',
              scope='zero-native runner trust/refusal/path/resource/claim-failure preflight; no native execute; fake-step harness in temp only',
              runner_sha256=runner_sha, static_preflight=info, negative_count=len(negatives), negatives=negatives,
              fake_failure_path=fake_failure, native_calls=0,
              limits=dict(no_real_authority_acceptance=True, no_repo_claim=True, no_native_admission=True,
                          no_full_long_run=True, fake_mechanism_test_only=True))
(HERE / 'uh2_origin200_long_runner_v5_preflight_result.json').write_bytes(canon(result) + b'\n')
print('runner', runner_sha, 'negatives', len(negatives), 'preflight_ok')
