#!/usr/bin/env python3
"""Independent D runner recovery tests for v19 candidate. Fixture-only, no native steps, no real GitHub."""
import contextlib, copy, hashlib, io, json, os, shutil, subprocess, sys, traceback, types, zlib
from pathlib import Path

sys.path.insert(0, '/root/d_v19_audit/v19fix/scripts')
import d19_helpers as H
from d19_helpers import archive, pub, r, sha, canon

BASE = Path('/root/d_v19_audit/v19fix/runner_work')
if BASE.exists():
    shutil.rmtree(BASE)
BASE.mkdir(parents=True)

# Patch runner constants before fixtures/tests for a 10-transition, 4-per-segment synthetic run.
RZ, UNITS = H.read_source_units()
SYN_ROOT = sha(archive.raw(RZ))
r.BUDGET = 10
r.SEGMENT_SIZE = 4
r.ROOT_SHA = SYN_ROOT
r.GIT_SCRATCH_FS_BYTES = 64 << 20
r.STORAGE_BOUND = 64 << 20
r.RESERVE = 1 << 20

guard_events = []
def guard(frame, event, arg):
    if event == 'call' and '/u1r/' in frame.f_code.co_filename.replace('\\', '/'):
        n = frame.f_code.co_name
        if n.startswith(('step', 'advance', 'evolve', '_evolve', 'prepare', '_prepare')) or n in ('_successor', 'physical', '_physical', 'step_law', 'shared_prepare'):
            guard_events.append(n)
            raise RuntimeError('native entry denied ' + n)
sys.setprofile(guard)

results = {}
errors = {}

def run_test(name, fn):
    try:
        res = fn()
        results[name] = res
        print('PASS', name, json.dumps(res, sort_keys=True)[:700], flush=True)
    except Exception as e:
        errors[name] = {'error': repr(e), 'traceback': traceback.format_exc()}
        print('FAIL', name, repr(e), flush=True)

def build_v18_fixture(tag, loose=False):
    fx = H.cache_fixture(BASE, tag, n_units=8, size=4, loose=loose)
    b = fx['base']
    pr = fx['make_pub'](fx['scratch'], fx['storage'], fx['receipts'])
    pr.initialize()
    pr.publish(fx['local'], fx['cold'], 1, archive, fx['storage'])
    H.inject_final_failure(pr)
    err = None
    try:
        pr.publish(fx['local'], fx['cold'], 2, archive, fx['storage'])
        raise AssertionError('injected final fetch failure not triggered')
    except RuntimeError as e:
        err = str(e)
    assert 'fetch exit=128' in err and pr.failed and pr.seq == 1 and pr.count == 4
    r1p = fx['receipts'] / 'segment_00001.json'
    r1 = json.loads(r1p.read_bytes())
    chain1 = sha(r1p.read_bytes())
    derived = H.derive_remote_expectation(fx, r1p)
    assert derived['chain1'] == chain1 and derived['r1'] == r1
    assert derived['st']['phase'] == 'PUBLISHED' and derived['st']['seq'] == 2 and derived['st']['count'] == 8
    summ = pr.summary(fx['local'], 1)
    host = r.actual_host_identity()
    v18_runner, v18_d, v18_u = '1' * 64, '2' * 64, '3' * 64
    olddir = b / 'v18'
    olddir.mkdir()
    old_result_file = olddir / 'result.json'
    old_claims = {'global': str(olddir / 'claim_global.json'), 'local': str(olddir / 'claim_local.json'),
                  'remote': str(olddir / 'claim_remote.json')}
    old_bound = dict(archive_root=str(fx['local'].resolve()), remote_archive_root=str(fx['cold'].resolve()),
                     claim_file=old_claims['local'], remote_claim_file=old_claims['remote'],
                     result_file=str(old_result_file.resolve()), global_claim_file=old_claims['global'])
    old_claim = dict(schema='u1r-uh2-origin200-long-claim-v1', state='DURABLY_CLAIMED_BEFORE_FIRST_CALL',
                     runner_sha256=v18_runner, d_admission_sha256=v18_d, user_authorization_sha256=v18_u,
                     root_sha256=r.ROOT_SHA, budget_transitions=r.BUDGET, host_identity=host,
                     run_id=fx['runid'], bound_paths=old_bound, one_shot_consumed=True,
                     no_retry_after_interruption=True, timestamp_unix=1234567890.0)
    old_claim_raw = canon(old_claim) + b'\n'
    for p in old_claims.values():
        Path(p).write_bytes(old_claim_raw)
    old_claim_sha = sha(old_claim_raw)
    old_result = dict(schema='u1r-uh2-origin200-long-result-v1', state='FAILED', executed=False,
                      error='Git operation failed: fetch exit=128', error_type='RuntimeError',
                      completed=8, attempt_count=8,
                      runner_sha256=v18_runner, d_admission_sha256=v18_d, user_authorization_sha256=v18_u,
                      run_id=fx['runid'], budget_transitions=r.BUDGET, host_identity=host,
                      production_mode=True, production_scope=r.PRODUCTION_SCOPE,
                      publication_url=r.PUBLICATION_URL, publication_branch=fx['branch'],
                      publication_mode=r.PUBLICATION_MODE, capacity_policy=r.CAPACITY_POLICY,
                      resume_policy=r.RESUME_POLICY, publication_uncertain=True,
                      claim_global_sha256=old_claim_sha, claim_local_sha256=old_claim_sha,
                      claim_remote_sha256=old_claim_sha, publication_summary=summ,
                      segment_payload_local_bytes=5000, segment_payload_mirror_bytes=4000,
                      storage_before_receipt={})
    old_result_raw = canon(old_result) + b'\n'
    old_result_file.write_bytes(old_result_raw)
    rd = dict(schema=r.RECOVERY_SCHEMA,
              v18_result_file=str(old_result_file.resolve()),
              v18_result_sha256=sha(old_result_raw),
              v18_claim_files=old_claims,
              v18_claim_sha256=old_claim_sha,
              v18_receipts_dir=str(fx['receipts'].resolve()),
              v18_receipt_count=1,
              v18_receipt_chain_head=chain1,
              v18_last_receipt_sha256=chain1,
              v18_runner_sha256=v18_runner,
              v18_d_admission_sha256=v18_d,
              v18_user_authorization_sha256=v18_u,
              failed_segment=2, failed_count=8, failed_attempt_count=8,
              remote_published_commit=derived['tip'],
              remote_staged_commit=derived['staged'],
              remote_previous_published_commit=derived['prev'],
              remote_state=derived['st'])
    return dict(fx=fx, pr=pr, r1p=r1p, r1=r1, chain1=chain1, derived=derived, rd=rd,
                old_result_file=old_result_file, old_result_obj=old_result, old_result_raw=old_result_raw,
                old_claims=old_claims, old_claim_obj=old_claim, old_claim_raw=old_claim_raw,
                old_claim_sha=old_claim_sha, old_summary=summ,
                snapshots=dict(result=old_result_raw, claim_global=Path(old_claims['global']).read_bytes(),
                               claim_local=Path(old_claims['local']).read_bytes(),
                               claim_remote=Path(old_claims['remote']).read_bytes(),
                               receipt=r1p.read_bytes(),
                               local=H.snapshot_tree(fx['local']), cold=H.snapshot_tree(fx['cold']),
                               receipts=H.snapshot_tree(fx['receipts'])))

def make_attempt(fx, rd, tag):
    run_dir = fx['base'] / 'attempts' / tag
    run_dir.mkdir(parents=True)
    result = (run_dir / 'result_v19.json').resolve()
    claim_l = (run_dir / 'claim_v19_local.json').resolve()
    claim_r = (run_dir / 'claim_v19_remote.json').resolve()
    global_new = (run_dir / 'global_claim_v19.json').resolve()
    paths = dict(archive_root=str(fx['local'].resolve()),
                 remote_archive_root=str(fx['cold'].resolve()),
                 claim_file=str(claim_l), remote_claim_file=str(claim_r),
                 result_file=str(result), global_claim_file=str(global_new))
    fields = dict(run_id=fx['runid'], paths=paths, production_scope=r.PRODUCTION_SCOPE,
                  publication_url=r.PUBLICATION_URL, publication_branch=fx['branch'],
                  publication_mode=r.PUBLICATION_MODE, capacity_policy=r.CAPACITY_POLICY,
                  resume_policy=r.RESUME_POLICY, host_identity=r.actual_host_identity())
    d = dict(schema=r.D_SCHEMA, decision=r.D_DECISION, **fields)
    d['recovery'] = rd
    u = dict(schema=r.U_SCHEMA, authorized=True, **fields)
    u['recovery'] = rd
    dpath = run_dir / 'd.json'; upath = run_dir / 'u.json'
    db = canon(d) + b'\n'; ub = canon(u) + b'\n'
    dpath.write_bytes(db); upath.write_bytes(ub)
    args = types.SimpleNamespace(
        d_admission_file=str(dpath), user_authorization_file=str(upath),
        d_admission_commit='0' * 40, user_authorization_commit='1' * 40,
        host_identity=r.actual_host_identity(),
        archive_root=str(fx['local'].resolve()), remote_archive_root=str(fx['cold'].resolve()),
        claim_file=str(claim_l), remote_claim_file=str(claim_r), result_file=str(result))
    runner_sha = sha(Path(r.__file__).read_bytes())
    def factory(local_arg, remote_arg, st):
        scratch = result.with_name(result.name + '.PUBLISH_SCRATCH')
        recdir = result.with_name(result.name + '.SEGMENT_RECEIPTS')
        return fx['make_pub'](scratch, st, recdir)
    return dict(run_dir=run_dir, result=result, claim_l=claim_l, claim_r=claim_r, global_new=global_new,
                paths=paths, d=d, u=u, dsha=sha(db), usha=sha(ub), dpath=dpath, upath=upath,
                args=args, runner_sha=runner_sha, factory=factory)

def execute_recovery(bundle, step_fn=None, inspect=None):
    old = (r.GLOBAL_CLAIM_PATH, r.HOST_RECEIPT_DIR, r.validate_authority)
    scratch = bundle['result'].with_name(bundle['result'].name + '.PUBLISH_SCRATCH')
    r.GLOBAL_CLAIM_PATH = bundle['global_new']
    r.HOST_RECEIPT_DIR = bundle['run_dir']
    r.validate_authority = lambda *a: (bundle['d'], bundle['u'], bundle['dsha'], bundle['usha'], bundle['runner_sha'])
    exc = None; code = None; out = ''
    try:
        buf = io.StringIO()
        try:
            with contextlib.redirect_stdout(buf):
                r.run_authorized(bundle['args'], step_fn=step_fn, publisher_factory=bundle['factory'],
                                 production=True, recovery=True)
        except SystemExit as e:
            code = e.code if isinstance(e.code, int) else None
            exc = 'SystemExit: ' + str(e)
        except BaseException as e:
            code = -1
            exc = traceback.format_exc()
        out = buf.getvalue()
        info = dict(exc=exc, code=code, stdout=out, scratch_was_mounted=os.path.ismount(scratch))
        result = Path(bundle['result'])
        info['result_exists'] = result.is_file()
        info['result_obj'] = json.loads(result.read_bytes()) if result.is_file() else None
        info['claims_exist'] = {k: Path(bundle[k]).is_file() for k in ('claim_l', 'claim_r', 'global_new')}
        info['claim_bytes_equal'] = (Path(bundle['claim_l']).is_file() and Path(bundle['claim_r']).is_file()
                                     and Path(bundle['global_new']).is_file()
                                     and Path(bundle['claim_l']).read_bytes() == Path(bundle['claim_r']).read_bytes() == Path(bundle['global_new']).read_bytes())
        info['receipts_dir_exists'] = Path(str(bundle['result']) + '.SEGMENT_RECEIPTS').exists()
        info['receipts_dir'] = Path(str(bundle['result']) + '.SEGMENT_RECEIPTS')
        info['journal_exists'] = Path(str(bundle['result']) + '.RECOVERY_JOURNAL.json').exists()
        info['journal_path'] = Path(str(bundle['result']) + '.RECOVERY_JOURNAL.json')
        info['fallback_exists'] = Path(str(bundle['result']) + '.FAILURE_FALLBACK.json').exists()
        if inspect is not None:
            try:
                info['inspect'] = inspect(scratch)
            except Exception:
                info['inspect_error'] = traceback.format_exc()
    finally:
        if os.path.ismount(scratch):
            subprocess.run(['umount', str(scratch)], check=True)
        if scratch.exists():
            try: scratch.rmdir()
            except OSError: pass
        r.GLOBAL_CLAIM_PATH, r.HOST_RECEIPT_DIR, r.validate_authority = old
    return info

# ---------------- test: scope validation mutation matrix ----------------
def test_scope_matrix():
    fx = build_v18_fixture('scope-base', loose=False)
    bundle = make_attempt(fx['fx'], fx['rd'], 'scope')
    d0, u0 = bundle['d'], bundle['u']
    rd0 = fx['rd']
    assert r.validate_recovery_scope(d0, u0) == rd0
    # absent both returns None
    d_abs = copy.deepcopy(d0); u_abs = copy.deepcopy(u0)
    d_abs.pop('recovery'); u_abs.pop('recovery')
    assert r.validate_recovery_scope(d_abs, u_abs) is None
    accepted = []
    rejected = []
    def expect_reject(name, d, u):
        try:
            r.validate_recovery_scope(d, u)
        except SystemExit as e:
            if str(e).startswith('REFUSED: '):
                rejected.append((name, str(e)[:90]))
                return
            raise AssertionError((name, 'non-refusal exit', str(e)))
        except Exception as e:
            raise AssertionError((name, 'wrong exception', repr(e)))
        accepted.append(name)
    def mut_rd(name, fn, same=True):
        d = copy.deepcopy(d0); u = copy.deepcopy(u0)
        d['recovery'] = copy.deepcopy(rd0)
        fn(d['recovery'])
        u['recovery'] = copy.deepcopy(d['recovery']) if same else copy.deepcopy(rd0)
        expect_reject(name, d, u)
    # one missing/mismatch
    d1 = copy.deepcopy(d0); u1 = copy.deepcopy(u0); d1.pop('recovery')
    expect_reject('one_side_missing', d1, u1)
    expect_reject('binding_mismatch', d0, u_abs)
    # each key removed, each key extra
    for k in r.RECOVERY_KEYS:
        mut_rd('missing_' + k, lambda rd, k=k: rd.pop(k))
    mut_rd('extra_key', lambda rd: rd.update(extra=1))
    # schema
    mut_rd('bad_schema', lambda rd: rd.update(schema='X'))
    # hashes and commits
    for k in ('v18_result_sha256', 'v18_claim_sha256', 'v18_receipt_chain_head', 'v18_last_receipt_sha256',
              'v18_runner_sha256', 'v18_d_admission_sha256', 'v18_user_authorization_sha256'):
        mut_rd('hash_bad_' + k, lambda rd, k=k: rd.update({k: 'z' * 64}))
        mut_rd('hash_short_' + k, lambda rd, k=k: rd.update({k: 'a' * 63}))
    for k in ('remote_published_commit', 'remote_staged_commit', 'remote_previous_published_commit'):
        mut_rd('commit_bad_' + k, lambda rd, k=k: rd.update({k: 'g' * 40}))
    # paths
    for k in ('v18_result_file', 'v18_receipts_dir'):
        mut_rd('path_relative_' + k, lambda rd, k=k: rd.update({k: 'relative/path'}))
        mut_rd('path_empty_' + k, lambda rd, k=k: rd.update({k: ''}))
    mut_rd('claim_files_list', lambda rd: rd.update(v18_claim_files=['x']))
    mut_rd('claim_files_extra', lambda rd: rd['v18_claim_files'].update(extra='/tmp/x'))
    for k in ('global', 'local', 'remote'):
        mut_rd('claim_file_missing_' + k, lambda rd, k=k: rd['v18_claim_files'].pop(k))
        mut_rd('claim_file_relative_' + k, lambda rd, k=k: rd['v18_claim_files'].update({k: 'rel'}))
    # ints and relations
    for k in ('v18_receipt_count', 'failed_segment', 'failed_count', 'failed_attempt_count'):
        for bad in (0, -1, '1', 1.5, True):
            mut_rd('int_bad_%s_%r' % (k, bad), lambda rd, k=k, bad=bad: rd.update({k: bad}))
    mut_rd('seg_relation', lambda rd: rd.update(failed_segment=3, failed_count=8))
    mut_rd('count_relation', lambda rd: rd.update(failed_count=9))
    mut_rd('attempt_relation', lambda rd: rd.update(failed_attempt_count=7))
    mut_rd('seg_range_high', lambda rd: rd.update(v18_receipt_count=3, failed_segment=4, failed_count=16))
    # remote_state schema and fields
    mut_rd('remote_state_list', lambda rd: rd.update(remote_state=[]))
    for k in list(r.RECOVERY_KEYS and ('schema', 'run_id', 'root', 'phase', 'seq', 'count', 'head', 'manifest_sha256', 'staged_commit')):
        mut_rd('state_missing_' + k, lambda rd, k=k: rd['remote_state'].pop(k))
    mut_rd('state_extra', lambda rd: rd['remote_state'].update(extra=1))
    mut_rd('state_schema', lambda rd: rd['remote_state'].update(schema='X'))
    mut_rd('state_phase', lambda rd: rd['remote_state'].update(phase='STAGED'))
    mut_rd('state_root', lambda rd: rd['remote_state'].update(root='0' * 64))
    mut_rd('state_runid', lambda rd: rd['remote_state'].update(run_id='other'))
    mut_rd('state_seq', lambda rd: rd['remote_state'].update(seq=1))
    mut_rd('state_count', lambda rd: rd['remote_state'].update(count=4))
    mut_rd('state_staged', lambda rd: rd['remote_state'].update(staged_commit='0' * 40))
    mut_rd('state_head_bad', lambda rd: rd['remote_state'].update(head='z' * 64))
    mut_rd('state_manifest_bad', lambda rd: rd['remote_state'].update(manifest_sha256='z' * 64))
    assert not accepted, ('scope accepted mutations', accepted)
    return dict(accepted=accepted, rejected_count=len(rejected), sample=rejected[:5])

# ---------------- test: runtime validation tamper matrix ----------------
def test_runtime_matrix():
    built = build_v18_fixture('runtime-base', loose=False)
    fx = built['fx']; rd0 = built['rd']
    bundle = make_attempt(fx, rd0, 'runtime-matrix')
    d0 = bundle['d']; args = bundle['args']; result = bundle['result']
    base = r.validate_recovery_runtime(rd0, d0, args, result, archive)
    assert base['v18_result']['completed'] == 8 and base['chain_head'] == built['chain1']
    tmp = fx['base'] / 'runtime_tmp'; tmp.mkdir()
    rejected = []
    def expect_runtime_reject(name, rd, d=d0, result_path=result):
        try:
            r.validate_recovery_runtime(rd, d, args, result_path, archive)
        except RuntimeError as e:
            rejected.append((name, str(e)[:120]))
            return
        except Exception as e:
            raise AssertionError((name, 'wrong exception', repr(e)))
        raise AssertionError('runtime accepted mutation ' + name)
    def result_variant(name, mut_obj=None, raw=None, drop_rd_hash=False):
        if raw is None:
            obj = copy.deepcopy(built['old_result_obj'])
            if mut_obj: mut_obj(obj)
            rawb = canon(obj) + b'\n'
        else:
            rawb = raw
        p = tmp / ('result_' + name + '.json'); p.write_bytes(rawb)
        rd = copy.deepcopy(rd0)
        rd['v18_result_file'] = str(p)
        if not drop_rd_hash:
            rd['v18_result_sha256'] = sha(rawb)
        expect_runtime_reject(name, rd)
    expect_runtime_reject('result_hash_unchanged_mismatch', dict(rd0, v18_result_sha256='0' * 64))
    result_variant('noncanonical', raw=built['old_result_raw'] + b' ')
    for name, fn in [
        ('state', lambda o: o.update(state='PASS_UH2_ORIGIN200_LONG_68488')),
        ('executed_true', lambda o: o.update(executed=True)),
        ('error_wrong', lambda o: o.update(error='Git operation failed: push exit=128')),
        ('error_type_wrong', lambda o: o.update(error_type='ValueError')),
        ('completed_wrong', lambda o: o.update(completed=7)),
        ('attempt_wrong', lambda o: o.update(attempt_count=7)),
        ('runner_sha', lambda o: o.update(runner_sha256='4' * 64)),
        ('d_sha', lambda o: o.update(d_admission_sha256='4' * 64)),
        ('u_sha', lambda o: o.update(user_authorization_sha256='4' * 64)),
        ('run_id', lambda o: o.update(run_id='other-run-id')),
        ('budget', lambda o: o.update(budget_transitions=11)),
        ('host', lambda o: o.update(host_identity='other-host')),
        ('production_scope', lambda o: o.update(production_scope='X')),
        ('publication_url', lambda o: o.update(publication_url='https://example.invalid/x')),
        ('publication_branch', lambda o: o.update(publication_branch='run/uh2-origin200-other')),
        ('publication_mode', lambda o: o.update(publication_mode='X')),
        ('capacity_policy', lambda o: o.update(capacity_policy='X')),
        ('resume_policy', lambda o: o.update(resume_policy='X')),
        ('publication_uncertain_false', lambda o: o.update(publication_uncertain=False)),
        ('publication_uncertain_missing', lambda o: o.pop('publication_uncertain')),
        ('claim_global_sha', lambda o: o.update(claim_global_sha256='0' * 64)),
        ('claim_local_sha', lambda o: o.update(claim_local_sha256='0' * 64)),
        ('claim_remote_sha', lambda o: o.update(claim_remote_sha256='0' * 64)),
    ]:
        result_variant(name, fn)
    # summary variants (mutate old result summary) with matching result hash
    def summ_var(name, path, val):
        def mut(o):
            cur = o['publication_summary']
            keys = path.split('.')
            for k in keys[:-1]: cur = cur[k]
            if val is ...: cur.pop(keys[-1])
            else: cur[keys[-1]] = val
        result_variant(name, mut)
    summ_var('summary_last_segment', 'last_segment', 2)
    summ_var('summary_receipt_count', 'receipt_count', 2)
    summ_var('summary_chain_head', 'chain_head', '0' * 64)
    summ_var('summary_last_published_commit', 'last_published_commit', '0' * 40)
    summ_var('summary_last_head', 'last_head', '0' * 64)
    summ_var('summary_last_manifest', 'last_manifest_sha256', '0' * 64)
    summ_var('summary_last_count', 'last_published_count', 8)
    summ_var('summary_chain_complete', 'receipt_chain.complete', False)
    summ_var('summary_chain_last_segment', 'receipt_chain.last_segment', 2)
    summ_var('summary_chain_head', 'receipt_chain.chain_head', '0' * 64)
    # claim variants: mutate all three claim copies in temp, recompute old result claim hashes + result hash
    def claim_variant(name, mut, raw_override=None, one_file_diff=True):
        cdir = tmp / ('claims_' + name); cdir.mkdir()
        paths = {k: str(cdir / ('claim_' + k + '.json')) for k in ('global', 'local', 'remote')}
        obj = copy.deepcopy(built['old_claim_obj']); mut(obj)
        rawb = raw_override if raw_override is not None else canon(obj) + b'\n'
        for k, p in paths.items():
            Path(p).write_bytes(rawb)
        if one_file_diff:
            Path(paths['remote']).write_bytes(rawb + b'x') if raw_override is None else None
        csha = sha(rawb)
        rold = copy.deepcopy(built['old_result_obj'])
        rold['claim_global_sha256'] = rold['claim_local_sha256'] = rold['claim_remote_sha256'] = csha
        rraw = canon(rold) + b'\n'
        rp = tmp / ('result_for_claim_' + name + '.json'); rp.write_bytes(rraw)
        rd = copy.deepcopy(rd0)
        rd['v18_claim_files'] = paths
        rd['v18_claim_sha256'] = csha
        rd['v18_result_file'] = str(rp)
        rd['v18_result_sha256'] = sha(rraw)
        expect_runtime_reject('claim_' + name, rd)
    claim_variant('bytes_differ', lambda c: None, one_file_diff=True)
    claim_variant('noncanonical', lambda c: None, raw_override=built['old_claim_raw'] + b' ', one_file_diff=False)
    for name, fn in [
        ('schema', lambda c: c.update(schema='X')),
        ('state', lambda c: c.update(state='X')),
        ('runner_sha', lambda c: c.update(runner_sha256='4' * 64)),
        ('d_sha', lambda c: c.update(d_admission_sha256='4' * 64)),
        ('u_sha', lambda c: c.update(user_authorization_sha256='4' * 64)),
        ('root', lambda c: c.update(root_sha256='0' * 64)),
        ('budget', lambda c: c.update(budget_transitions=11)),
        ('host', lambda c: c.update(host_identity='x')),
        ('run_id', lambda c: c.update(run_id='x')),
        ('one_shot', lambda c: c.update(one_shot_consumed=False)),
        ('no_retry', lambda c: c.update(no_retry_after_interruption=False)),
        ('bound_result', lambda c: c['bound_paths'].update(result_file='/tmp/wrong')),
        ('bound_claim', lambda c: c['bound_paths'].update(claim_file='/tmp/wrong')),
        ('bound_remote', lambda c: c['bound_paths'].update(remote_claim_file='/tmp/wrong')),
        ('bound_global', lambda c: c['bound_paths'].update(global_claim_file='/tmp/wrong')),
        ('bound_archive', lambda c: c['bound_paths'].update(archive_root='/tmp/wrong')),
        ('bound_remote_archive', lambda c: c['bound_paths'].update(remote_archive_root='/tmp/wrong')),
    ]:
        claim_variant(name, fn, one_file_diff=False)
    # claim missing file
    cdir_m = tmp / 'claims_missing'; shutil.copytree(tmp / 'claims_schema', cdir_m)
    Path(cdir_m / 'claim_remote.json').unlink()
    rold = copy.deepcopy(built['old_result_obj'])
    csha = sha(Path(cdir_m / 'claim_global.json').read_bytes())
    rold['claim_global_sha256'] = rold['claim_local_sha256'] = rold['claim_remote_sha256'] = csha
    rraw = canon(rold) + b'\n'; rp = tmp / 'result_claim_missing.json'; rp.write_bytes(rraw)
    rd_m = copy.deepcopy(rd0)
    rd_m['v18_claim_files'] = {k: str(cdir_m / ('claim_' + k + '.json')) for k in ('global', 'local', 'remote')}
    rd_m['v18_claim_sha256'] = csha; rd_m['v18_result_file'] = str(rp); rd_m['v18_result_sha256'] = sha(rraw)
    expect_runtime_reject('claim_file_missing', rd_m)
    # receipt variants use a copied receipts dir
    def receipt_variant(name, fn):
        rdir = tmp / ('receipts_' + name); shutil.copytree(fx['receipts'], rdir)
        fn(rdir)
        rd = copy.deepcopy(rd0); rd['v18_receipts_dir'] = str(rdir)
        expect_runtime_reject('receipt_' + name, rd)
    receipt_variant('blocked_extra', lambda rdir: (rdir / 'segment_00002.json').write_bytes(b'{}'))
    def rm_one(rdir): (rdir / 'segment_00001.json').unlink()
    receipt_variant('missing', rm_one)
    def tamper_receipt(rdir):
        p = rdir / 'segment_00001.json'; b = p.read_bytes(); p.write_bytes(b[:-1] + bytes([b[-1] ^ 1]))
    receipt_variant('tampered', tamper_receipt)
    rd_bind = copy.deepcopy(rd0); rd_bind['v18_last_receipt_sha256'] = '0' * 64
    rd_bind['v18_result_file'] = str(tmp / 'result_schema_budget.json') if False else rd_bind['v18_result_file']
    expect_runtime_reject('last_receipt_binding', dict(rd0, v18_last_receipt_sha256='0' * 64))
    # local archive CLOSE mismatch via copied local root
    lcopy = tmp / 'local_copy'; shutil.copytree(fx['local'], lcopy)
    p = lcopy / 'segment_00001' / 'CLOSE.json'; raw = p.read_bytes(); p.write_bytes(raw[:-1] + bytes([raw[-1] ^ 1]))
    dcopy = copy.deepcopy(d0); dcopy['paths'] = dict(d0['paths'], archive_root=str(lcopy.resolve()))
    expect_runtime_reject('local_close_mismatch', rd0, d=dcopy)
    # rd result path equals new result path
    expect_runtime_reject('result_equals_new', dict(rd0, v18_result_file=str(result)),
                          result_path=result)
    return dict(rejected_count=len(rejected), sample=rejected[:8])

# ---------------- test: runner negative recovery cases ----------------
def test_runner_negative_cases():
    built = build_v18_fixture('runner-neg', loose=True)
    fx = built['fx']
    snap = built['snapshots']
    def check_old_unchanged(tag):
        assert built['old_result_file'].read_bytes() == snap['result'], tag + ' old result changed'
        for k in ('global', 'local', 'remote'):
            assert Path(built['old_claims'][k]).read_bytes() == snap['claim_' + k], (tag, 'old claim changed', k)
        assert H.snapshot_tree(fx['receipts']) == snap['receipts'], tag + ' old receipts changed'
        assert H.snapshot_tree(fx['local']) == snap['local'], tag + ' local archive changed'
        assert H.snapshot_tree(fx['cold']) == snap['cold'], tag + ' cold archive changed'
    out = {}
    # 1) wrong remote published commit: fails in read-only remote validation BEFORE new claims
    rd1 = copy.deepcopy(built['rd']); rd1['remote_published_commit'] = '0' * 40
    b1 = make_attempt(fx, rd1, 'wrong_remote_commit')
    inf = execute_recovery(b1)
    assert inf['code'] == 2 and inf['result_obj']['state'] == 'FAILED'
    assert 'recovery remote tip mismatch' in inf['result_obj']['error']
    assert not any(inf['claims_exist'].values()), inf['claims_exist']
    assert inf['result_obj']['claim_status'] == {'global':'NOT_ATTEMPTED','local':'NOT_ATTEMPTED','remote':'NOT_ATTEMPTED'}
    assert inf['result_obj'].get('claim_global_sha256') is None
    assert not inf['receipts_dir_exists'] and not inf['journal_exists']
    assert inf['result_obj']['completed'] == 8 and inf['result_obj']['attempt_count'] == 8
    assert inf['result_obj']['segment_payload_local_bytes'] == 5000
    assert inf['result_obj']['segment_payload_mirror_bytes'] == 4000
    assert inf['result_obj']['recovered_segment'] == 2 and inf['result_obj']['recovered_count'] == 8
    assert inf['result_obj']['publication_uncertain'] is True
    check_old_unchanged('wrong_remote_commit')
    out['wrong_remote_commit'] = dict(error=inf['result_obj']['error'],
        completed_accounting=inf['result_obj']['completed'], attempt_accounting=inf['result_obj']['attempt_count'],
        local_bytes_accounting=inf['result_obj']['segment_payload_local_bytes'],
        mirror_bytes_accounting=inf['result_obj']['segment_payload_mirror_bytes'],
        recovered_segment=inf['result_obj'].get('recovered_segment'),
        recovered_count=inf['result_obj'].get('recovered_count'),
        old_result_completed=built['old_result_obj']['completed'],
        claims_exist=inf['claims_exist'], receipts_dir_exists=inf['receipts_dir_exists'])
    # 2) wrong expected remote state head (fails archive audit before old accounting init or claims)
    rd2 = copy.deepcopy(built['rd']); rd2['remote_state']['head'] = '0' * 64
    b2 = make_attempt(fx, rd2, 'wrong_state_head')
    inf2 = execute_recovery(b2)
    assert inf2['code'] == 2 and inf2['result_obj']['state'] == 'FAILED'
    assert not any(inf2['claims_exist'].values()), inf2['claims_exist']
    assert not inf2['receipts_dir_exists'] and not inf2['journal_exists']
    assert inf2['result_obj']['completed'] == 0 and inf2['result_obj']['attempt_count'] == 0
    assert inf2['result_obj'].get('recovered_segment') is None
    assert inf2['result_obj'].get('recovered_count') is None
    assert inf2['result_obj'].get('v18_result_file') is None
    assert inf2['result_obj']['publication_uncertain'] is True
    check_old_unchanged('wrong_state_head')
    out['wrong_state_head'] = dict(error=inf2['result_obj']['error'],
        claims_exist=inf2['claims_exist'], completed_accounting=inf2['result_obj']['completed'],
        recovered_segment=inf2['result_obj'].get('recovered_segment'),
        publication_uncertain=inf2['result_obj']['publication_uncertain'])
    # 3) corrupt remote PUBLISHED payload: validated old-prefix accounting retained, no new claims
    raw = H.git(['ls-tree', '-r', '-z', built['derived']['tip'], '--', 'data/segment_00002/objects'], fx['bare']).stdout
    recs = [x for x in raw.split(b'\0') if x]
    meta, _, pathx = recs[0].partition(b'\t')
    oid = meta.split()[2].decode()
    obj = fx['bare'] / 'objects' / oid[:2] / oid[2:]
    assert obj.is_file(), ('expected loose object', oid)
    old_bytes = obj.read_bytes(); old_mode = obj.stat().st_mode
    try:
        obj.chmod(0o644); obj.write_bytes(zlib.compress(b'blob 1\0X'))
        b3 = make_attempt(fx, built['rd'], 'corrupt_remote_payload')
        inf3 = execute_recovery(b3)
        assert inf3['code'] == 2 and inf3['result_obj']['state'] == 'FAILED'
        assert 'checkout exit=128' in inf3['result_obj']['error'] or 'recovery' in inf3['result_obj']['error'], inf3['result_obj']['error']
        assert not any(inf3['claims_exist'].values()), inf3['claims_exist']
        assert inf3['result_obj']['claim_status'] == {'global':'NOT_ATTEMPTED','local':'NOT_ATTEMPTED','remote':'NOT_ATTEMPTED'}
        assert not inf3['receipts_dir_exists'] and not inf3['journal_exists']
        assert inf3['result_obj']['completed'] == 8 and inf3['result_obj']['attempt_count'] == 8
        assert inf3['result_obj']['segment_payload_local_bytes'] == 5000
        assert inf3['result_obj']['segment_payload_mirror_bytes'] == 4000
        assert inf3['result_obj']['recovered_segment'] == 2 and inf3['result_obj']['recovered_count'] == 8
        assert inf3['result_obj']['publication_uncertain'] is True
        check_old_unchanged('corrupt_remote_payload')
        out['corrupt_remote_payload'] = dict(error=inf3['result_obj']['error'][:180], oid=oid, path=pathx.decode(),
            claims_exist=inf3['claims_exist'], completed_accounting=inf3['result_obj']['completed'],
            attempt_accounting=inf3['result_obj']['attempt_count'],
            local_bytes_accounting=inf3['result_obj']['segment_payload_local_bytes'],
            mirror_bytes_accounting=inf3['result_obj']['segment_payload_mirror_bytes'],
            old_result_completed=built['old_result_obj']['completed'],
            old_result_local_bytes=built['old_result_obj']['segment_payload_local_bytes'],
            recovered_count=inf3['result_obj'].get('recovered_count'),
            publication_uncertain=inf3['result_obj']['publication_uncertain'])
    finally:
        obj.write_bytes(old_bytes); obj.chmod(old_mode)
    # 4) tampered old v18 result file (must reject before claims/accounting init)
    try:
        built['old_result_file'].write_bytes(b'{"state":"FAILED"}')
        b4 = make_attempt(fx, built['rd'], 'tampered_old_result')
        inf4 = execute_recovery(b4)
        assert inf4['code'] == 2 and inf4['result_obj']['state'] == 'FAILED'
        assert 'hash mismatch' in inf4['result_obj']['error']
        assert not any(inf4['claims_exist'].values())
        assert inf4['result_obj']['completed'] == 0
        assert inf4['result_obj'].get('recovered_segment') is None
        assert inf4['result_obj']['publication_uncertain'] is True
        assert built['old_result_file'].read_bytes() == b'{"state":"FAILED"}'
        out['tampered_old_result'] = dict(error=inf4['result_obj']['error'], claims_exist=inf4['claims_exist'],
            recovered_segment=inf4['result_obj'].get('recovered_segment'),
            publication_uncertain=inf4['result_obj']['publication_uncertain'])
    finally:
        built['old_result_file'].write_bytes(snap['result'])
    check_old_unchanged('restored_old_result')
    # 5) tampered old receipt file (must reject before claims/accounting init)
    rp = fx['receipts'] / 'segment_00001.json'
    try:
        orig = rp.read_bytes(); rp.write_bytes(orig[:-1] + bytes([orig[-1] ^ 1]))
        b5 = make_attempt(fx, built['rd'], 'tampered_old_receipt')
        inf5 = execute_recovery(b5)
        assert inf5['code'] == 2 and inf5['result_obj']['state'] == 'FAILED'
        assert 'last receipt hash mismatch' in inf5['result_obj']['error'] or 'receipt' in inf5['result_obj']['error']
        assert not any(inf5['claims_exist'].values())
        assert inf5['result_obj']['completed'] == 0
        assert inf5['result_obj'].get('recovered_segment') is None
        assert inf5['result_obj']['publication_uncertain'] is True
        out['tampered_old_receipt'] = dict(error=inf5['result_obj']['error'], claims_exist=inf5['claims_exist'],
            recovered_segment=inf5['result_obj'].get('recovered_segment'),
            publication_uncertain=inf5['result_obj']['publication_uncertain'])
    finally:
        rp.write_bytes(snap['receipt'])
    check_old_unchanged('restored_old_receipt')
    # 6) tampered local archive event (passes receipt check; audit fails before claims/accounting init)
    lp = fx['local'] / 'segment_00001' / 'event_00001.json.gz'
    orig = lp.read_bytes()
    try:
        lp.write_bytes(orig[:-1] + bytes([orig[-1] ^ 1]))
        b6 = make_attempt(fx, built['rd'], 'tampered_local_archive')
        inf6 = execute_recovery(b6)
        assert inf6['code'] == 2 and inf6['result_obj']['state'] == 'FAILED'
        assert not any(inf6['claims_exist'].values())
        assert inf6['result_obj']['completed'] == 0
        assert inf6['result_obj'].get('recovered_segment') is None
        assert inf6['result_obj']['publication_uncertain'] is True
        out['tampered_local_archive'] = dict(error=inf6['result_obj']['error'][:180], claims_exist=inf6['claims_exist'],
            completed_accounting=inf6['result_obj']['completed'],
            recovered_segment=inf6['result_obj'].get('recovered_segment'),
            publication_uncertain=inf6['result_obj']['publication_uncertain'])
    finally:
        lp.write_bytes(orig)
    check_old_unchanged('restored_local_archive')
    return out

# ---------------- test: runner success end-to-end recovery + continuation ----------------
def make_step_fn(start_index=8):
    counter = [start_index]
    def step_fn(before_w):
        i = counter[0] + 1
        assert i == before_w.base.cursor + 1, (i, before_w.base.cursor)
        u = UNITS[i - 1]
        att = archive.decode(u['attempt'])
        assert att['before'] == before_w.digest(), ('before mismatch', i)
        after = archive.uh.restore_uh2(archive.raw(u['boundary']))
        event = archive.decode(archive.raw(u['event']))
        counter[0] += 1
        return after, event
    return step_fn

def test_runner_success():
    built = build_v18_fixture('runner-pos', loose=False)
    fx = built['fx']; snap = built['snapshots']
    b = fx['base']
    # corrupt? no; valid recovery + continuation steps 9,10
    bundle = make_attempt(fx, built['rd'], 'success')
    def inspect(scratch):
        cache = scratch / 'work' / '_tree_cache.git'
        inv = H.own_objects(cache)
        counts = {}
        for t in inv.values(): counts[t] = counts.get(t, 0) + 1
        blobs = []
        for oid, t in sorted(inv.items()):
            if t == 'blob':
                rawb = H.git(['cat-file', '-p', oid], cache).stdout
                try: obj = json.loads(rawb)
                except Exception: obj = None
                blobs.append(dict(oid=oid, bytes=len(rawb),
                                  phase=(obj.get('phase') if isinstance(obj, dict) else None),
                                  seq=(obj.get('seq') if isinstance(obj, dict) else None)))
        # Payload chunk git blob OIDs for segments 2 and 3 from the remote tree.
        tip_final = H.git_out(fx['bare'], 'rev-parse', 'refs/heads/' + fx['branch'])
        payload_oids = {}
        for seg in ('segment_00002', 'segment_00003'):
            raw = H.git(['ls-tree', '-r', '-z', tip_final, '--', f'data/{seg}/objects'], fx['bare']).stdout
            oids = set()
            for rec in raw.split(b'\0'):
                if rec:
                    meta, _, pth = rec.partition(b'\t')
                    oids.add(meta.split()[2].decode())
            payload_oids[seg] = oids
        cache_blob_set = {x['oid'] for x in blobs}
        overlap = {seg: sorted(cache_blob_set & oids) for seg, oids in payload_oids.items()}
        work_entries = sorted(p.name for p in (scratch / 'work').iterdir()) if (scratch / 'work').exists() else []
        return dict(cache_object_counts=counts, cache_blobs=blobs, payload_blob_overlap=overlap,
                    cache_total_files=sum(1 for p in cache.rglob('*') if p.is_file()),
                    cache_total_bytes=sum(p.stat().st_size for p in cache.rglob('*') if p.is_file()),
                    work_entries=work_entries)
    inf = execute_recovery(bundle, step_fn=make_step_fn(), inspect=inspect)
    assert inf['exc'] is None and inf['code'] is None, (inf['exc'], inf['result_obj'])
    res = inf['result_obj']
    assert res['state'] == 'PASS_PRODUCTION_MECHANICS_FIXTURE_NOT_ADMITTED' and res['executed'] is False
    assert res['completed'] == 10 and res['attempt_count'] == 10
    assert res['budget_exhausted'] is True and res['fixture_budget_exhausted'] is False
    assert res['production_mode'] is True and res['recovery_mode'] is True
    assert res['recovered_segment'] == 2 and res['recovered_count'] == 8
    assert res['recovered_from_v18_result_sha256'] == built['rd']['v18_result_sha256']
    assert res['segment_payload_local_bytes'] > 5000 and res['segment_payload_mirror_bytes'] > 4000
    assert res['claim_global_sha256'] == res['claim_local_sha256'] == res['claim_remote_sha256']
    assert res['claim_status'] == {'global': 'DURABLE_VERIFIED', 'local': 'DURABLE_VERIFIED', 'remote': 'DURABLE_VERIFIED'}
    assert all(inf['claims_exist'].values()) and inf['claim_bytes_equal']
    claim = json.loads(Path(bundle['claim_l']).read_bytes())
    assert sha(canon(claim) + b'\n') == res['claim_global_sha256'] and sha(Path(bundle['claim_l']).read_bytes()) == res['claim_global_sha256']
    assert claim['run_id'] == fx['runid'] and claim['root_sha256'] == r.ROOT_SHA
    assert claim['budget_transitions'] == r.BUDGET and claim['host_identity'] == r.actual_host_identity()
    assert claim['runner_sha256'] == bundle['runner_sha']
    assert claim['d_admission_sha256'] == bundle['dsha'] and claim['user_authorization_sha256'] == bundle['usha']
    assert claim['bound_paths'] == bundle['paths']
    assert claim['one_shot_consumed'] is True and claim['no_retry_after_interruption'] is True
    assert inf['receipts_dir_exists'] and inf['journal_exists']
    receipts_dir = inf['receipts_dir']
    rnames = sorted(p.name for p in receipts_dir.iterdir() if p.is_file())
    assert rnames == ['segment_00001.json', 'segment_00002.json', 'segment_00003.json'], rnames
    assert (receipts_dir / 'segment_00001.json').read_bytes() == snap['receipt']
    r2 = json.loads((receipts_dir / 'segment_00002.json').read_bytes())
    r3 = json.loads((receipts_dir / 'segment_00003.json').read_bytes())
    assert r2['segment'] == 2 and r2['count'] == 8 and r2['head'] == built['derived']['st']['head']
    assert r2['staged'] == built['derived']['staged'] and r2['published'] == built['derived']['tip']
    assert r2['previous_published_commit'] == built['derived']['prev']
    assert r2['previous_receipt_sha256'] == built['chain1']
    rv = r2['recovery']
    assert rv['schema'] == r.RECOVERY_RECEIPT_SCHEMA
    assert rv['v18_result_sha256'] == built['rd']['v18_result_sha256']
    assert rv['v18_runner_sha256'] == built['rd']['v18_runner_sha256']
    assert rv['v18_receipt_chain_head'] == built['chain1']
    assert rv['v18_last_receipt_sha256'] == built['chain1']
    assert rv['remote_published_commit'] == built['derived']['tip']
    assert rv['remote_staged_commit'] == built['derived']['staged']
    assert rv['remote_previous_published_commit'] == built['derived']['prev']
    assert rv['fresh_remote_published_readback'] is True
    assert rv['historical_storage_metrics_available'] is False
    assert rv['recovery_runner_sha256'] == bundle['runner_sha']
    assert rv['d_admission_sha256'] == bundle['dsha'] and rv['user_authorization_sha256'] == bundle['usha']
    assert r3['segment'] == 3 and r3['previous_receipt_sha256'] == res['recovery_chain_head']
    assert res['recovery_receipt_path'] == str(receipts_dir / 'segment_00002.json')
    vr = pub.verify_receipt_files(receipts_dir, fx['local'], 3, 4, built['r1']['previous_published_commit'],
                                  res['publication_summary']['chain_head'])
    assert vr['complete'] and vr['last_segment'] == 3 and vr['last_count'] == 10
    assert res['publication_summary']['segment_count'] == 3 and res['publication_summary']['receipt_count'] == 3
    assert res['publication_terminal']['terminal_complete'] is True
    assert res['publication_terminal']['remote_matches_expected'] is True
    assert res['audits_equal'] is True and res['local_audit_attachment']['verified'] == 10
    assert res['remote_audit_attachment']['verified'] == 10
    assert not inf['fallback_exists']
    journal = json.loads(inf['journal_path'].read_bytes())
    assert journal['schema'] == 'UH2_V19_RECOVERY_JOURNAL_V1'
    assert journal['v18_result_sha256'] == built['rd']['v18_result_sha256']
    assert journal['v18_receipt_chain_head'] == built['chain1']
    assert journal['recovered_segment'] == 2 and journal['recovered_count'] == 8
    assert journal['recovered_head'] == built['derived']['st']['head']
    assert journal['recovered_manifest_sha256'] == built['derived']['st']['manifest_sha256']
    assert journal['staged_commit'] == built['derived']['staged'] and journal['published_commit'] == built['derived']['tip']
    assert journal['previous_published_commit'] == built['derived']['prev']
    assert journal['receipt_sha256'] == res['recovery_chain_head']
    assert journal['receipt_path'] == str(receipts_dir / 'segment_00002.json')
    assert journal['recovery_runner_sha256'] if 'recovery_runner_sha256' in journal else True
    # old evidence unchanged; old archive prefix files unchanged, segment3 added
    assert built['old_result_file'].read_bytes() == snap['result']
    for k in ('global', 'local', 'remote'):
        assert Path(built['old_claims'][k]).read_bytes() == snap['claim_' + k]
    assert all(sha((fx['receipts'] / n).read_bytes()) == snap['receipts'][n] for n in snap['receipts'])
    la = archive.audit(fx['local'], r.ROOT_SHA, 10, res['close_head'])
    ra = archive.audit(fx['cold'], r.ROOT_SHA, 10, res['close_head'])
    assert la == ra and la['verified'] == 10 and la['closed'] == 10 and la['tail'] is None
    for root_name in ('local', 'cold'):
        for rel, h in snap[root_name].items():
            assert sha((fx[root_name] / rel).read_bytes()) == h, ('old archive prefix mutated', root_name, rel)
    assert (fx['local'] / 'segment_00003' / 'CLOSE.json').is_file()
    insp = inf['inspect']
    assert insp['payload_blob_overlap'] == {'segment_00002': [], 'segment_00003': []}
    return dict(state=res['state'], completed=res['completed'], attempt_count=res['attempt_count'],
                local_bytes=res['segment_payload_local_bytes'], mirror_bytes=res['segment_payload_mirror_bytes'],
                claims_bind=dict(runner_sha=claim['runner_sha256'], d=bundle['dsha'], u=bundle['usha'],
                                 root=claim['root_sha256'], budget=claim['budget_transitions']),
                receipts=rnames, receipt2_recovery_schema=rv['schema'], journal_schema=journal['schema'],
                terminal=res['publication_terminal']['terminal_complete'],
                cache_object_counts=insp['cache_object_counts'], cache_blobs=insp['cache_blobs'],
                payload_blob_overlap=insp['payload_blob_overlap'],
                cache_total_files=insp['cache_total_files'], cache_total_bytes=insp['cache_total_bytes'],
                work_entries=insp['work_entries'], old_evidence_preserved=True)

# ---------------- test: main flag gating ----------------
def test_main_flags():
    orig = r.run_authorized
    called = []
    r.run_authorized = lambda args, **kw: called.append((args, kw))
    try:
        cases = []
        def refusal(name, argv):
            called.clear()
            try:
                r.main(argv)
            except SystemExit as e:
                cases.append((name, str(e)[:120], len(called)))
                assert str(e).startswith('REFUSED:') and not called, (name, str(e), called)
                return
            raise AssertionError('accepted ' + name)
        refusal('recover_without_execute', ['--recover-v18-published-unreceipted'])
        refusal('resume_without_execute', ['--resume-after-interruption'])
        refusal('recover_resume_conflict', ['--execute-after-d-admission', '--recover-v18-published-unreceipted',
                                            '--resume-after-interruption', '--d-admission-file', 'a', '--user-authorization-file', 'b',
                                            '--d-admission-commit', 'c', '--user-authorization-commit', 'd', '--archive-root', 'e',
                                            '--remote-archive-root', 'f', '--claim-file', 'g', '--remote-claim-file', 'h',
                                            '--result-file', 'i', '--host-identity', 'j'])
        refusal('missing_binding', ['--execute-after-d-admission', '--recover-v18-published-unreceipted'])
        called.clear()
        r.main(['--execute-after-d-admission', '--recover-v18-published-unreceipted', '--d-admission-file', 'a',
                '--user-authorization-file', 'b', '--d-admission-commit', 'c', '--user-authorization-commit', 'd',
                '--archive-root', 'e', '--remote-archive-root', 'f', '--claim-file', 'g', '--remote-claim-file', 'h',
                '--result-file', 'i', '--host-identity', 'j'])
        assert len(called) == 1 and called[0][1]['recovery'] is True and called[0][1]['production'] is True
        assert called[0][1]['resume'] is False
        return dict(refusals=cases, valid_call_kwargs={k: v for k, v in called[0][1].items()})
    finally:
        r.run_authorized = orig

run_test('v19_runner_scope_matrix', test_scope_matrix)
run_test('v19_runner_runtime_matrix', test_runtime_matrix)
run_test('v19_runner_negative_cases', test_runner_negative_cases)
run_test('v19_runner_success', test_runner_success)
run_test('v19_runner_main_flags', test_main_flags)

sys.setprofile(None)
output = dict(results=results, errors=errors, guard_events=guard_events,
              tests_run=len(results) + len(errors), passed=len(results), failed=len(errors))
dest = Path('/root/d_v19_audit/v19fix/runner_results_raw.json')
dest.write_text(json.dumps(output, sort_keys=True, indent=2) + '\n')
print('SUMMARY passed', output['passed'], 'failed', output['failed'], 'guard_events', guard_events, flush=True)
sys.exit(1 if errors else 0)
