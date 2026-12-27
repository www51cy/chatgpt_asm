#!/usr/bin/env python3
"""D independent zero-native review harness for UH2 long runner v5.

Runs only against an isolated checkout of the reviewed commit. It does not
call u1r.step / advance / evolve / physics phase primitives, does not execute
run_authorized for real admission, does not touch the real global claim. A
separate injected sitecustomize traps native entrypoints in this process and
all child subprocesses.
"""
from pathlib import Path
import argparse, errno, gzip, hashlib, importlib.util, json, os, shutil, subprocess, sys, tempfile, time, types

def sha(b): return hashlib.sha256(b).hexdigest()
def canon(x): return json.dumps(x, sort_keys=True, separators=(',', ':'), allow_nan=False).encode()
def sha_file(p): return sha(Path(p).read_bytes())

def run_cmd(argv, cwd=None, env=None, timeout=180):
    t0 = time.time()
    r = subprocess.run(argv, cwd=cwd, env=env, capture_output=True, text=True, timeout=timeout)
    return dict(argv=[str(x) for x in argv], cwd=str(cwd) if cwd else None, exit=r.returncode,
                stdout=r.stdout, stderr=r.stderr, elapsed_sec=round(time.time()-t0, 3))

def git(repo, *args):
    r = subprocess.run(['git', '-C', str(repo)] + list(args), capture_output=True, text=True)
    if r.returncode != 0:
        raise RuntimeError('git failed: ' + ' '.join(args) + ' :: ' + r.stderr)
    return r.stdout.strip()

def write_sitecustomize(trapdir):
    trapdir.mkdir(parents=True, exist_ok=True)
    (trapdir / 'sitecustomize.py').write_text('''import os, sys
LOG = os.environ.get("D_NATIVE_TRAP_LOG")
def _rec(s):
    if LOG:
        with open(LOG, "a") as f: f.write(s + "\\n")
_rec("ARMED pid=%d argv=%r" % (os.getpid(), sys.argv[:2]))
def _guard(frame, event, arg):
    if event != "call":
        return
    fn = frame.f_code.co_filename.replace("\\\\", "/")
    name = frame.f_code.co_name
    if "/bases/U1-R/src/u1r/" in fn and not name.startswith("<"):
        base = fn.rsplit("/", 1)[-1]
        native = name.startswith(("step", "advance", "evolve", "_evolve", "prepare", "_prepare"))
        if name in ("_successor", "physical", "_physical", "step_law", "_input_one", "input_one",
                    "age_one", "gate_one", "widened", "_decoded_expression", "_formation_permit",
                    "shared_prepare"):
            native = True
        if base == "unified_history_v2.py" and name in ("restore_uh2", "checkpoint_uh2", "__post_init__"):
            native = False
        if native:
            _rec("FORBIDDEN pid=%d fn=%s name=%s" % (os.getpid(), fn, name))
            raise RuntimeError("D_NATIVE_TRAP_FORBIDDEN %s:%s" % (base, name))
sys.setprofile(_guard)
''')

def parse_log(path):
    if not Path(path).exists(): return dict(armed=0, forbidden=[], raw=[])
    lines = Path(path).read_text().splitlines()
    return dict(armed=sum(1 for x in lines if x.startswith('ARMED')), forbidden=[x for x in lines if x.startswith('FORBIDDEN')], raw=lines)

def prepare_synth_repo(checkout, base):
    repo = base / 'synthetic_git_repo'; repo.mkdir()
    # Copy only frozen inputs needed by validate_authority/check_static.
    (repo / 'bases/U1-R/src').mkdir(parents=True)
    shutil.copytree(checkout / 'bases/U1-R/src/u1r', repo / 'bases/U1-R/src/u1r')
    (repo / 'artifacts/U1_R_UNIFIED/unified_history_v2').mkdir(parents=True)
    shutil.copy2(checkout / 'artifacts/U1_R_UNIFIED/unified_history_v2/uh2_origin200_root.json.gz',
                 repo / 'artifacts/U1_R_UNIFIED/unified_history_v2/uh2_origin200_root.json.gz')
    for rel in ('artifacts/D09_I08_ORIGIN144/unified/candidate/D04_MICROPROGRAM_CONTRACT.json',
                'design/D04_SHA48_MICROPROGRAM.json'):
        (repo / rel).parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(checkout / rel, repo / rel)
    (repo / 'science/Q-GAP13-5_UH2_CONTINUOUS').mkdir(parents=True)
    for nm in ('uh2_lifecycle_observer.py', 'uh2_segment_archive.py', 'uh2_origin200_long_runner.py'):
        shutil.copy2(checkout / 'science/Q-GAP13-5_UH2_CONTINUOUS' / nm,
                     repo / 'science/Q-GAP13-5_UH2_CONTINUOUS' / nm)
    git(repo, 'init', '-q'); git(repo, 'config', 'user.email', 'd-review-synthetic@invalid')
    git(repo, 'config', 'user.name', 'D synthetic review fixture')
    git(repo, 'add', '.'); git(repo, 'commit', '-q', '-m', 'synthetic baseline'); c0 = git(repo, 'rev-parse', 'HEAD')
    rel_audit = 'science/Q-GAP13-5_UH2_CONTINUOUS/D_SYNTHETIC_AUDIT.md'
    audit = repo / rel_audit
    audit.write_text('# Synthetic D review fixture only\nNot a real admission. No native execution.\n')
    git(repo, 'add', rel_audit); git(repo, 'commit', '-q', '-m', 'synthetic audit report'); c1 = git(repo, 'rev-parse', 'HEAD')
    # Host identity identical to runner actual_host_identity.
    import socket
    host = socket.gethostname()
    try:
        mid = Path('/etc/machine-id').read_text().strip()
        if mid: host = host + ':' + sha(mid.encode())[:16]
    except Exception:
        pass
    root_gz = repo / 'artifacts/U1_R_UNIFIED/unified_history_v2/uh2_origin200_root.json.gz'
    root_sha = sha(gzip.decompress(root_gz.read_bytes()))
    runner_p = repo / 'science/Q-GAP13-5_UH2_CONTINUOUS/uh2_origin200_long_runner.py'
    archive_p = repo / 'science/Q-GAP13-5_UH2_CONTINUOUS/uh2_segment_archive.py'
    paths = {k: str((repo / 'bound_paths' / k).resolve()) for k in
             ('archive_root','remote_archive_root','claim_file','remote_claim_file','result_file')}
    paths['global_claim_file'] = str(Path('/var/tmp/uh2_origin200_global_one_shot_claim.json').resolve())
    d = dict(schema='u1r-uh2-origin200-d-admission-v1', decision='ADMIT_UH2_ORIGIN200_LONG_68488',
             runner_sha256=sha(runner_p.read_bytes()), root_sha256=root_sha,
             archive_interface_sha256=sha(archive_p.read_bytes()),
             budget_transitions=68488, segment_size=128, reviewed_commit=c0, d_audit_commit=c1,
             d_audit_report_path=str(audit.resolve()), d_audit_report_sha256=sha(audit.read_bytes()),
             host_identity=host, run_id='uh2-d-synthetic-review-only-001',
             caps={'attempt':4096,'event':65536,'boundary':16384,'verified':4096},
             storage_bound_bytes=9546563584, one_shot=True, no_retry=True, paths=paths)
    rel_d = 'science/Q-GAP13-5_UH2_CONTINUOUS/D_SYNTHETIC_ADMISSION.json'
    dpath = repo / rel_d; dpath.write_bytes(canon(d)+b'\n')
    git(repo, 'add', rel_d); git(repo, 'commit', '-q', '-m', 'synthetic D admission fixture (never real)'); cd = git(repo, 'rev-parse', 'HEAD')
    u = dict(schema='u1r-uh2-origin200-user-authorization-v1', authorized=True,
             runner_sha256=d['runner_sha256'], root_sha256=root_sha, d_admission_sha256=sha(dpath.read_bytes()),
             budget_transitions=68488, host_identity=host, one_shot=True, no_retry=True,
             run_id=d['run_id'], paths=paths, scope='SYNTHETIC D REVIEW ONLY UH2 68488 NO EXECUTION')
    rel_u = 'science/Q-GAP13-5_UH2_CONTINUOUS/U_SYNTHETIC_AUTHORIZATION.json'
    upath = repo / rel_u; upath.write_bytes(canon(u)+b'\n')
    git(repo, 'add', rel_u); git(repo, 'commit', '-q', '-m', 'synthetic user authorization fixture (never real)'); cu = git(repo, 'rev-parse', 'HEAD')
    return dict(repo=repo, host=host, c0=c0, c1=c1, cd=cd, cu=cu, dpath=dpath, upath=upath, d=d, u=u,
                runner=runner_p, paths=paths, rel_d=rel_d, rel_u=rel_u, rel_audit=rel_audit)

def synth_validate(synth, trapdir, logpath, env_extra=None):
    env = os.environ.copy(); env['PYTHONPATH'] = str(trapdir) + os.pathsep + env.get('PYTHONPATH', '')
    env['D_NATIVE_TRAP_LOG'] = str(logpath)
    if env_extra: env.update(env_extra)
    argv = [sys.executable, '-B', str(synth['runner']), '--validate-authority-only',
            '--d-admission-file', str(synth['dpath']), '--user-authorization-file', str(synth['upath']),
            '--d-admission-commit', synth['cd'], '--user-authorization-commit', synth['cu'],
            '--host-identity', synth['host']]
    return run_cmd(argv, cwd=synth['repo'], env=env)

def synth_branch_validate(synth, trapdir, logpath, dpath, host=None, cd=None, cu=None, upath=None):
    env = os.environ.copy(); env['PYTHONPATH'] = str(trapdir) + os.pathsep + env.get('PYTHONPATH', '')
    env['D_NATIVE_TRAP_LOG'] = str(logpath)
    code = r'''import json,sys
from pathlib import Path
sys.path.insert(0, str(Path("science/Q-GAP13-5_UH2_CONTINUOUS").resolve()))
import uh2_origin200_long_runner as r
try:
    r.validate_authority(sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4], sys.argv[5])
    print("ACCEPTED")
except SystemExit as e:
    print("REFUSED:" + str(e))
except Exception as e:
    print("EXC:" + type(e).__name__ + ":" + str(e))
'''
    argv = [sys.executable, '-B', '-c', code, str(dpath), str(upath or synth['upath']),
            host or synth['host'], cu or synth['cu'], cd or synth['cd']]
    return run_cmd(argv, cwd=synth['repo'], env=env)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--checkout', required=True)
    ap.add_argument('--out', required=True)
    ap.add_argument('--trapdir', required=True)
    args = ap.parse_args()
    checkout = Path(args.checkout).resolve(); out = Path(args.out).resolve()
    trapdir = Path(args.trapdir).resolve()
    write_sitecustomize(trapdir)
    trap_sha = sha_file(trapdir / 'sitecustomize.py')
    root_tmp = Path(tempfile.mkdtemp(prefix='d_v5_review_', dir='/root/.claude/jobs/fd4bd25e/tmp'))
    result = dict(schema='d-uh2-v5-independent-review-raw/v1', reviewed_commit='168e44079c7ce222e77ec4c2b85edf683583f40d',
                  checkout=str(checkout), zero_native_claimed_only_after_trap_logs=True,
                  trap_sitecustomize_sha256=trap_sha, trap_sitecustomize_source=(trapdir/'sitecustomize.py').read_text(), phases={})
    # 0. checkout identity and declared hashes
    head = git(checkout, 'rev-parse', 'HEAD')
    hashes = {}
    for rel in ('science/Q-GAP13-5_UH2_CONTINUOUS/uh2_origin200_long_runner.py',
                'science/Q-GAP13-5_UH2_CONTINUOUS/verify_uh2_origin200_long_runner.py',
                'science/Q-GAP13-5_UH2_CONTINUOUS/uh2_origin200_long_runner_v5_preflight_result.json',
                'artifacts/U1_R_UNIFIED/unified_history_v2/uh2_origin200_root.json.gz',
                'science/Q-GAP13-5_UH2_CONTINUOUS/uh2_segment_archive.py',
                'science/Q-GAP13-5_UH2_CONTINUOUS/uh2_lifecycle_observer.py'):
        p = checkout / rel
        hashes[rel] = dict(sha256=sha_file(p), git_blob=git(checkout, 'hash-object', rel), bytes=p.stat().st_size)
    root_canonical = sha(gzip.decompress((checkout / 'artifacts/U1_R_UNIFIED/unified_history_v2/uh2_origin200_root.json.gz').read_bytes()))
    result['phases']['identity_hashes'] = dict(head=head, hashes=hashes, root_canonical_sha256=root_canonical,
        expected_runner='d62c778c564a2b2e363edcf77366e91689f38c85e29d8231c7c279797207ba68',
        expected_verifier='1822e58b2be1bebdddbf13e68c92b7acf74144c4d5f32f23637a23b747440573',
        expected_preflight='71791395990057b46f754450f62d1947d52082c2df4c4c5998ac4e0808fc2009',
        expected_root_gz='fecfe43a156bd41a37630eea64c791fb15fcaf2c9a334ff90fb0e7f60a179a5f',
        expected_root_canonical='e941beb38a11d2e982d01ee6ea7f766b7c52b25b011717a77772fbbd7309c75e',
        expected_archive='ee683b473fe8a5aea755364754f250daaee0272818c95a41e6f66e51b1b48a4e',
        expected_observer='4c5647f68bdf06acdac658c46fe32d6e919dd43b255083dd9c607b58bd506f9e')
    # 1. existing verifier twice under native trap
    global_claim = Path('/var/tmp/uh2_origin200_global_one_shot_claim.json')
    host_uncertain_before = sorted(p.name for p in Path('/var/tmp').glob('*.UH2_FAILURE_UNCERTAIN.json'))
    pre_before = (checkout / 'science/Q-GAP13-5_UH2_CONTINUOUS/uh2_origin200_long_runner_v5_preflight_result.json').read_bytes()
    v_runs = []
    for idx in (1, 2):
        log = root_tmp / f'trap_verifier_{idx}.log'
        env = os.environ.copy(); env['PYTHONPATH'] = str(trapdir) + os.pathsep + env.get('PYTHONPATH', '')
        env['D_NATIVE_TRAP_LOG'] = str(log)
        r = run_cmd([sys.executable, '-B', str(checkout / 'science/Q-GAP13-5_UH2_CONTINUOUS/verify_uh2_origin200_long_runner.py')],
                    cwd=checkout, env=env)
        pre_after = (checkout / 'science/Q-GAP13-5_UH2_CONTINUOUS/uh2_origin200_long_runner_v5_preflight_result.json').read_bytes()
        v_runs.append(dict(run=idx, result=r, trap=parse_log(log), preflight_sha256_after=sha(pre_after),
                           preflight_bytes_equal_before=pre_after == pre_before,
                           global_claim_exists_after=global_claim.exists()))
    result['phases']['verifier_twice'] = dict(runs=v_runs, initial_preflight_sha256=sha(pre_before),
        host_uncertain_before=host_uncertain_before,
        host_uncertain_after=sorted(p.name for p in Path('/var/tmp').glob('*.UH2_FAILURE_UNCERTAIN.json')),
        global_claim_exists_after=global_claim.exists())
    # 2. synthetic isolated Git D1 positive chain + branch-specific negative fixtures
    synth = prepare_synth_repo(checkout, root_tmp)
    log_pos = root_tmp / 'trap_synth_positive.log'
    pos = synth_validate(synth, trapdir, log_pos)
    result['phases']['d1_synthetic_positive'] = dict(
        synthetic_repo=str(synth['repo']), commits=dict(baseline=synth['c0'], audit=synth['c1'], admission_carrier=synth['cd'], user=synth['cu']),
        command=pos, trap=parse_log(log_pos), global_claim_exists=global_claim.exists(),
        bound_paths_exist={k: Path(v).exists() for k, v in synth['paths'].items()})
    # Branch-specific negatives: files inside isolated root so they cannot reject on outside-root path.
    branch_tests = []
    # outside-root path (documents earlier verifier rejection branch)
    outside_d = root_tmp / 'outside_D.json'; outside_d.write_bytes(synth['dpath'].read_bytes())
    outside_u = root_tmp / 'outside_U.json'; outside_u.write_bytes(synth['upath'].read_bytes())
    log_o = root_tmp / 'trap_synth_outside.log'
    ro = synth_branch_validate(synth, trapdir, log_o, outside_d)
    branch_tests.append(dict(test='outside_root_rejected_before_schema', result=ro, trap=parse_log(log_o)))
    # D inside root but user outside root: old verifier fixtures reject here before schema/commit checks
    log_ou = root_tmp / 'trap_synth_outside_user.log'
    rou = synth_branch_validate(synth, trapdir, log_ou, synth['dpath'], upath=outside_u)
    branch_tests.append(dict(test='outside_user_path_preempts_commit_branch', result=rou, trap=parse_log(log_ou)))
    # wrong schema inside root
    d_bad = dict(synth['d']); d_bad['schema'] = 'wrong'
    p_bad = synth['repo'] / 'science/Q-GAP13-5_UH2_CONTINUOUS/D_BAD_SCHEMA_UNCOMMITTED.json'
    p_bad.write_bytes(canon(d_bad)+b'\n')
    log_b = root_tmp / 'trap_synth_badschema.log'
    rb = synth_branch_validate(synth, trapdir, log_b, p_bad)
    branch_tests.append(dict(test='wrong_schema_reaches_schema_branch', expected='REFUSED:REFUSED: D schema/decision mismatch', result=rb, trap=parse_log(log_b)))
    # fake commits inside root
    d_fake = dict(synth['d']); d_fake['reviewed_commit'] = '0'*40; d_fake['d_audit_commit'] = '1'*40
    p_fake = synth['repo'] / 'science/Q-GAP13-5_UH2_CONTINUOUS/D_FAKE_COMMITS_UNCOMMITTED.json'
    p_fake.write_bytes(canon(d_fake)+b'\n')
    log_f = root_tmp / 'trap_synth_fakecommits.log'
    rf = synth_branch_validate(synth, trapdir, log_f, p_fake)
    branch_tests.append(dict(test='fake_commits_reach_commit_branch', expected='REFUSED:REFUSED: D/admission commit does not exist in repository', result=rf, trap=parse_log(log_f)))
    # D blob mismatch inside root: commit original bytes then alter working file (same rooted path)
    p_committed = synth['repo'] / 'science/Q-GAP13-5_UH2_CONTINUOUS/D_BLOB_MISMATCH_COMMITTED.json'
    p_committed.write_bytes(synth['dpath'].read_bytes())
    git(synth['repo'], 'add', str(p_committed.relative_to(synth['repo'])))
    git(synth['repo'], 'commit', '-q', '-m', 'synthetic D blob mismatch base fixture (never real)'); c_m = git(synth['repo'], 'rev-parse', 'HEAD')
    d_mod = dict(synth['d']); d_mod['run_id'] = 'uh2-d-synthetic-review-only-002'
    p_committed.write_bytes(canon(d_mod)+b'\n')
    log_m = root_tmp / 'trap_synth_dbllob.log'
    rm = synth_branch_validate(synth, trapdir, log_m, p_committed, cd=c_m)
    branch_tests.append(dict(test='d_blob_mismatch_reaches_blob_branch', expected='REFUSED:REFUSED: D admission file not identical to committed blob at d_admission_commit', result=rm, trap=parse_log(log_m)))
    # Carrier commit does not contain that path: git_blob_at raises uncaught ValueError (fail-closed but non-REFUSED)
    p_absent = synth['repo'] / 'science/Q-GAP13-5_UH2_CONTINUOUS/D_PATH_ABSENT_UNCOMMITTED.json'
    p_absent.write_bytes(canon(synth['d'])+b'\n')
    log_abs = root_tmp / 'trap_synth_absentpath.log'
    rabs = synth_branch_validate(synth, trapdir, log_abs, p_absent)
    branch_tests.append(dict(test='d_path_absent_from_carrier_commit_uncaught_valueerror', expected='EXC:ValueError:git check failed: show', result=rabs, trap=parse_log(log_abs)))
    # Audit report hash mismatch committed at new carrier commit
    d_rep = dict(synth['d']); d_rep['d_audit_report_sha256'] = '0'*64
    p_rep = synth['repo'] / 'science/Q-GAP13-5_UH2_CONTINUOUS/D_BAD_REPORT_COMMITTED.json'
    p_rep.write_bytes(canon(d_rep)+b'\n')
    git(synth['repo'], 'add', str(p_rep.relative_to(synth['repo'])), '-f')
    git(synth['repo'], 'commit', '-q', '-m', 'synthetic bad report hash fixture (never real)'); cd_bad = git(synth['repo'], 'rev-parse', 'HEAD')
    log_r = root_tmp / 'trap_synth_report.log'
    rr = synth_branch_validate(synth, trapdir, log_r, p_rep, cd=cd_bad)
    branch_tests.append(dict(test='bad_report_hash_reaches_report_branch', expected='REFUSED:REFUSED: D audit report blob/hash mismatch at d_audit_commit', result=rr, trap=parse_log(log_r)))
    result['phases']['d1_branch_fixtures'] = branch_tests
    # 3. import exact runner and archive from isolated checkout for D3/D4 tests
    sys.path.insert(0, str(checkout / 'science/Q-GAP13-5_UH2_CONTINUOUS'))
    sys.path.insert(0, str(checkout / 'bases/U1-R/src'))
    import uh2_origin200_long_runner as runner
    import uh2_segment_archive as arch
    assert Path(runner.__file__).resolve() == (checkout / 'science/Q-GAP13-5_UH2_CONTINUOUS/uh2_origin200_long_runner.py').resolve()
    d3 = {}
    t3 = root_tmp / 'd3'; t3.mkdir()
    # short write
    p_short = t3 / 'short_claim.json'; payload = b'0123456789abcdefghijklmnopqrstuvwxyz'
    real_write = runner.os.write
    def short_write(fd, data):
        n = real_write(fd, bytes(data)[:5]); return n
    runner.os.write = short_write
    try:
        try:
            ret = runner.create_claim(p_short, payload); raised = None
        except Exception as exc:
            ret = None; raised = type(exc).__name__ + ':' + str(exc)
        content = p_short.read_bytes() if p_short.exists() else b''
        d3['short_write'] = dict(payload_len=len(payload), file_len=len(content), file_bytes_hex=content.hex(),
            raised=raised, returned_sha=ret, sha_partial=sha(content), sha_full=sha(payload),
            returned_equals_partial=(ret == sha(content)), returned_equals_full=(ret == sha(payload)),
            short_write_rejected=raised is not None)
    finally:
        runner.os.write = real_write
    # fsync failure direct create_claim
    p_fs = t3 / 'fsync_claim.json'; real_fsync = runner.os.fsync
    def fail_fsync(fd): raise OSError(errno.EIO, 'injected fsync failure')
    runner.os.fsync = fail_fsync
    try:
        try:
            runner.create_claim(p_fs, payload); raised_fs = None
        except Exception as exc:
            raised_fs = type(exc).__name__ + ':' + str(exc)
        fs_exists = p_fs.exists(); fs_bytes = p_fs.read_bytes() if fs_exists else b''
        d3['fsync_failure_direct'] = dict(raised=raised_fs, file_exists_after=fs_exists,
            file_len=len(fs_bytes), file_equals_payload=(fs_bytes == payload))
    finally:
        runner.os.fsync = real_fsync
    # host fallback (actual /var/tmp fallback path, unique disposable file, cleaned)
    blocker = t3 / 'blocker_file'; blocker.write_text('x')
    uniq = f'd_v5_review_host_fallback_{os.getpid()}_{int(time.time())}.json'
    res_blocked = blocker / uniq
    host_fb = Path('/var/tmp') / (uniq + '.UH2_FAILURE_UNCERTAIN.json')
    assert not host_fb.exists()
    fb_path, fb_errors = runner.persist_failure_receipt(res_blocked, {'state':'FAILED','test':'host_fallback_only'})
    fb_obj = json.loads(Path(fb_path).read_bytes())
    fb_sha = sha_file(fb_path)
    host_fb.unlink()
    d3['host_fallback'] = dict(returned_path=fb_path, expected_path=str(host_fb), errors=fb_errors,
        parsed_state=fb_obj.get('state'), bytes_read=fb_obj, sha256=fb_sha, cleaned_up=not host_fb.exists(),
        global_claim_exists=global_claim.exists())
    # all fallbacks fail helper
    orig_cc = runner.create_claim
    runner.create_claim = lambda *a, **k: (_ for _ in ()).throw(OSError(errno.ENOSPC, 'all storage blocked'))
    try:
        try:
            runner.persist_failure_receipt(t3/'allfail_result.json', {'state':'FAILED'}); all_raised = None
        except Exception as exc:
            all_raised = type(exc).__name__ + ':' + str(exc)
        all_files = {nm: (t3/nm).exists() for nm in ('allfail_result.json','allfail_result.json.FAILURE_FALLBACK.json')}
        d3['all_fallbacks_fail'] = dict(raised=all_raised, files_exist=all_files,
            target_mentions=all_raised.count('"target"') if all_raised else None,
            contains_persist_error=('failure receipt could not be persisted' in (all_raised or '')))
    finally:
        runner.create_claim = orig_cc
    # all-fallback integration through run_authorized with fake authority and no native/call
    def fake_args(tag):
        ar=t3/(tag+'_archive'); rr=t3/(tag+'_remote_parent'); rr.mkdir(exist_ok=True)
        return types.SimpleNamespace(d_admission_file=str(synth['dpath']), user_authorization_file=str(synth['upath']),
            d_admission_commit=synth['cd'], user_authorization_commit=synth['cu'],
            archive_root=str(ar), remote_archive_root=str(rr/'archive'),
            claim_file=str(t3/(tag+'_cl.json')), remote_claim_file=str(t3/(tag+'_cr.json')),
            result_file=str(t3/(tag+'_out.json')), host_identity=synth['host'])
    orig_validate, orig_bound, orig_global, orig_disk = runner.validate_authority, runner.check_bound_paths, runner.GLOBAL_CLAIM_PATH, runner.shutil.disk_usage
    try:
        runner.validate_authority = lambda *a: ({'run_id':'uh2-synthetic-review-only-001','paths':{}}, {}, 'd'*64, 'u'*64, 'r'*64)
        runner.check_bound_paths = lambda d, a: {}
        runner.GLOBAL_CLAIM_PATH = t3 / 'global_integration_allfail.json'
        runner.shutil.disk_usage = lambda p: types.SimpleNamespace(free=64*(1<<30), total=128*(1<<30), used=64*(1<<30))
        runner.create_claim = lambda *a, **k: (_ for _ in ()).throw(OSError(errno.ENOSPC, 'all storage blocked'))
        ai = fake_args('allfail_integration'); calls = []
        try:
            runner.run_authorized(ai, step_fn=lambda w: calls.append(1)); int_raised = None
        except BaseException as exc:
            int_raised = type(exc).__name__ + ':' + str(exc)
        d3['all_fallbacks_fail_integration'] = dict(raised=int_raised, fake_step_calls=len(calls),
            global_claim_exists=runner.GLOBAL_CLAIM_PATH.exists(), result_exists=Path(ai.result_file).exists(),
            local_exists=Path(ai.claim_file).exists(), remote_exists=Path(ai.remote_claim_file).exists(),
            note='run_authorized creates none because first create_claim raises before file creation')
    finally:
        runner.validate_authority, runner.check_bound_paths, runner.GLOBAL_CLAIM_PATH, runner.shutil.disk_usage, runner.create_claim = orig_validate, orig_bound, orig_global, orig_disk, orig_cc
    # D3b controlled-disk result-write fallback (fixes real-free-disk dependency)
    try:
        runner.validate_authority = lambda *a: ({'run_id':'uh2-synthetic-review-only-001','paths':{}}, {}, 'd'*64, 'u'*64, 'r'*64)
        runner.check_bound_paths = lambda d, a: {}
        runner.GLOBAL_CLAIM_PATH = t3 / 'global_integration_d3b.json'
        runner.shutil.disk_usage = lambda p: types.SimpleNamespace(free=64*(1<<30), total=128*(1<<30), used=64*(1<<30))
        ab = fake_args('d3b_controlled_disk'); calls_b = []
        def cc_wrapper(path, data):
            if str(path) == ab.result_file: raise OSError(errno.EIO, 'injected primary result write failure')
            return orig_cc(path, data)
        runner.create_claim = cc_wrapper
        def fake_step_b(w): calls_b.append(1); raise RuntimeError('FAKE_STEP_NO_NATIVE_D3B')
        try:
            runner.run_authorized(ab, step_fn=fake_step_b); b_exit = None
        except SystemExit as exc:
            b_exit = exc.code
        fb_b = Path(ab.result_file + '.FAILURE_FALLBACK.json')
        b_obj = json.loads(fb_b.read_bytes()) if fb_b.exists() else None
        d3['d3b_controlled_disk_fixture'] = dict(system_exit_code=b_exit, fake_step_calls=len(calls_b),
            sibling_fallback_exists=fb_b.exists(), fallback_state=b_obj.get('state') if b_obj else None,
            fallback_error=b_obj.get('error') if b_obj else None,
            primary_result_exists=Path(ab.result_file).exists(),
            disk_usage_mocked=True)
    finally:
        runner.validate_authority, runner.check_bound_paths, runner.GLOBAL_CLAIM_PATH, runner.shutil.disk_usage, runner.create_claim = orig_validate, orig_bound, orig_global, orig_disk, orig_cc
    # fsync failure during first global claim in run_authorized: uncertain claim remains, failure receipt written
    try:
        runner.validate_authority = lambda *a: ({'run_id':'uh2-synthetic-review-only-001','paths':{}}, {}, 'd'*64, 'u'*64, 'r'*64)
        runner.check_bound_paths = lambda d, a: {}
        runner.GLOBAL_CLAIM_PATH = t3 / 'global_fsync_fail.json'
        runner.shutil.disk_usage = lambda p: types.SimpleNamespace(free=64*(1<<30), total=128*(1<<30), used=64*(1<<30))
        # ensure original create_claim restored
        runner.create_claim = orig_cc
        afs = fake_args('fsync_integration'); calls_fs = []
        fs_count = {'n': 0}
        def once_fsync(fd):
            fs_count['n'] += 1
            if fs_count['n'] == 1: raise OSError(errno.EIO, 'injected first fsync failure')
            return real_fsync(fd)
        runner.os.fsync = once_fsync
        try:
            runner.run_authorized(afs, step_fn=lambda w: calls_fs.append(1)); fs_exit = None
        except SystemExit as exc:
            fs_exit = exc.code
        fs_res = json.loads(Path(afs.result_file).read_bytes()) if Path(afs.result_file).exists() else None
        d3['fsync_first_claim_integration'] = dict(system_exit_code=fs_exit, fake_step_calls=len(calls_fs),
            global_claim_exists=runner.GLOBAL_CLAIM_PATH.exists(),
            global_claim_bytes=runner.GLOBAL_CLAIM_PATH.stat().st_size if runner.GLOBAL_CLAIM_PATH.exists() else None,
            local_claim_exists=Path(afs.claim_file).exists(), remote_claim_exists=Path(afs.remote_claim_file).exists(),
            result_state=fs_res.get('state') if fs_res else None,
            result_attempt_count=fs_res.get('attempt_count') if fs_res else None,
            result_error=fs_res.get('error') if fs_res else None)
    finally:
        runner.os.fsync = real_fsync
        runner.validate_authority, runner.check_bound_paths, runner.GLOBAL_CLAIM_PATH, runner.shutil.disk_usage, runner.create_claim = orig_validate, orig_bound, orig_global, orig_disk, orig_cc
    result['phases']['d3'] = d3
    # 4. D4 accounting and storage failure boundaries (disposable paths, no real remote)
    d4 = {}
    t4 = root_tmp / 'd4'; t4.mkdir()
    rd = (checkout / 'artifacts/U1_R_UNIFIED/unified_history_v2/uh2_origin200_root.json.gz').read_bytes()
    lp = t4 / 'local_parent'; rp = t4 / 'remote_parent'; lp.mkdir(); rp.mkdir()
    local = lp / 'local'; remote = rp / 'remote'
    w1, h1 = arch.begin(local, rd, runner.ROOT_SHA, 128)
    w2, h2 = arch.begin(remote, rd, runner.ROOT_SHA, 128)
    begin_local = [local/'boundary_00000.json.gz', local/'identity.json']
    begin_remote = [remote/'boundary_00000.json.gz', remote/'identity.json']
    logical_local_begin = sum(p.stat().st_size for p in begin_local)
    logical_remote_begin = sum(p.stat().st_size for p in begin_remote)
    allocated_begin = runner.allocated_tree_bytes([local, remote])
    d4['begin_metadata_accounting'] = dict(heads_equal=h1 == h2, head=h1,
        local_begin_files={p.name: p.stat().st_size for p in begin_local},
        remote_begin_files={p.name: p.stat().st_size for p in begin_remote},
        logical_local_begin_bytes=logical_local_begin, logical_remote_begin_bytes=logical_remote_begin,
        logical_both_begin_bytes=logical_local_begin + logical_remote_begin,
        allocated_both_roots_bytes=allocated_begin,
        runner_local_bytes_at_start=0, runner_total_bytes_at_start=0,
        logical_undercount_if_begin_unaccounted=logical_local_begin + logical_remote_begin,
        allocated_begin_in_allocated_tree=True)
    # quarantine outside local/remote: logical returned vs allocated_tree exclusion
    qdir = t4 / 'QUARANTINE'; qdir.mkdir()
    qb, qmeta = runner.persist_oversize_quarantine(qdir, 'event_00001', b'Q' * 10000, arch)
    alloc_without_q = runner.allocated_tree_bytes([local, remote])
    alloc_with_q = runner.allocated_tree_bytes([local, remote, qdir])
    q_files = sorted(qdir.iterdir())
    q_logical_files = sum(p.stat().st_size for p in q_files)
    q_alloc = sum(p.stat().st_blocks * 512 for p in q_files)
    claim_f = t4 / 'claim_outside.json'; claim_f.write_bytes(canon({'x': 1}) + b'\n')
    alloc_after_claim = runner.allocated_tree_bytes([local, remote])
    d4['quarantine_and_external_files'] = dict(quarantine_returned_bytes=qb, quarantine_files_logical=q_logical_files,
        quarantine_allocated_bytes=q_alloc, allocated_without_quarantine=alloc_without_q,
        allocated_with_quarantine_added=alloc_with_q, quarantine_excluded_from_runner_allocated_check=(alloc_with_q > alloc_without_q),
        claim_file_logical=claim_f.stat().st_size, claim_file_blocks=claim_f.stat().st_blocks*512,
        allocated_roots_unchanged_by_claim=alloc_after_claim == alloc_without_q)
    # block vs logical for many small files
    small = t4 / 'small_files'; small.mkdir()
    for i in range(256): (small / f'f{i:04d}.bin').write_bytes(b'x')
    small_logical = sum(p.stat().st_size for p in small.iterdir())
    small_alloc = sum(p.stat().st_blocks * 512 for p in small.iterdir())
    d4['block_vs_logical_small_files'] = dict(files=256, logical_bytes=small_logical, allocated_bytes=small_alloc,
        ratio=round(small_alloc / small_logical, 2) if small_logical else None)
    # mirror_segment ENOSPC mid-mirror (host-injected, not real remote)
    l2 = t4 / 'mirror_local'; r2 = t4 / 'mirror_remote'
    arch.mkdir(l2); arch.mkdir(r2); seg = arch.segpath(l2, 1); arch.mkdir(seg)
    arch.persist(seg / 'a.bin', b'A' * 100); arch.persist(seg / 'b.bin', b'B' * 100)
    orig_persist = arch.persist; pcount = {'n': 0}
    def persist_enospc_second(p, b, partial_exit=False):
        pcount['n'] += 1
        if pcount['n'] == 2: raise OSError(errno.ENOSPC, 'injected remote ENOSPC on second file')
        return orig_persist(p, b, partial_exit=partial_exit)
    arch.persist = persist_enospc_second
    try:
        try:
            runner.mirror_segment(l2, r2, 1, arch); m_raised = None
        except Exception as exc:
            m_raised = type(exc).__name__ + ':' + str(exc)
        dst = arch.segpath(r2, 1)
        dst_files = sorted(p.name for p in dst.iterdir()) if dst.exists() else []
        d4['mirror_enospc_midway'] = dict(raised=m_raised, persist_calls=pcount['n'],
            remote_segment_exists=dst.exists(), remote_segment_files=dst_files,
            partial_remote_remains=(dst_files == ['a.bin']),
            note='host-injected monkeypatch only; not real remote storage')
    finally:
        arch.persist = orig_persist
    # check_resources remote low / local low / same filesystem accepted
    orig_disk = runner.shutil.disk_usage
    try:
        def disk_sim(free_local, free_remote):
            def f(p):
                free = free_remote if Path(p).resolve() == (remote.parent).resolve() else free_local
                return types.SimpleNamespace(free=free, total=100*(1<<30), used=1*(1<<30))
            return f
        runner.shutil.disk_usage = disk_sim(64*(1<<30), 1*(1<<30))
        try:
            runner.check_resources(local, remote, 0); rem_raised = None
        except Exception as exc:
            rem_raised = type(exc).__name__ + ':' + str(exc)
        runner.shutil.disk_usage = disk_sim(1*(1<<30), 64*(1<<30))
        try:
            runner.check_resources(local, remote, 0); loc_raised = None
        except Exception as exc:
            loc_raised = type(exc).__name__ + ':' + str(exc)
        runner.shutil.disk_usage = orig_disk
        same_dev = os.stat(local.parent).st_dev == os.stat(remote.parent).st_dev
        try:
            runner.check_resources(local, remote, 0); same_dev_raised = None
        except Exception as exc:
            same_dev_raised = type(exc).__name__ + ':' + str(exc)
        d4['check_resources_fault_boundary'] = dict(remote_low_raised=rem_raised, local_low_raised=loc_raised,
            local_remote_same_st_dev=same_dev, same_dev_remote_accepted=(same_dev_raised is None),
            note='simulated disk_usage values; no real remote mount tested; same-device local path accepted as remote')
    finally:
        runner.shutil.disk_usage = orig_disk
    result['phases']['d4'] = d4
    # 5. trap logs from harness process/child synth
    result['phases']['trap_harness_log'] = parse_log(os.environ.get('D_NATIVE_TRAP_LOG', ''))
    result['global_claim_exists_end'] = global_claim.exists()
    result['host_uncertain_after_all'] = sorted(p.name for p in Path('/var/tmp').glob('*.UH2_FAILURE_UNCERTAIN.json'))
    out.write_bytes(canon(result) + b'\n')
    print(json.dumps({'out': str(out), 'sha256': sha_file(out),
                      'verifier_exits': [x['result']['exit'] for x in v_runs],
                      'verifier_negatives': [json.loads(x['result']['stdout'].split('negatives ')[1].split(' ')[0]) if 'negatives ' in x['result']['stdout'] else None for x in v_runs],
                      'synthetic_positive_exit': pos['exit'],
                      'global_claim_exists_end': global_claim.exists()}, sort_keys=True))
    # cleanup disposable temp root only; raw result already saved outside it
    shutil.rmtree(root_tmp, ignore_errors=True)

if __name__ == '__main__':
    main()
