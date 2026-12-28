#!/usr/bin/env python3
"""Independent D audit tests for UH2 v16 controlled concurrency.

Zero native calls. file:// / local tmpfs only; no real claim or remote.
Exercises actual production run_authorized path with fake step/publisher,
proves compression runs on two worker threads in parallel while state
steps stay sequential, compares exact archive bytes against sequential
baseline, and injects worker exceptions for event/boundary gzip.
"""
import hashlib, io, json, os, shutil, subprocess, sys, tempfile, threading, time, types
from contextlib import contextmanager, redirect_stdout
from pathlib import Path
from unittest.mock import patch

BASE = Path('/root/uh2_v16_isolated')
CODE = BASE / 'science/Q-GAP13-5_UH2_CONTINUOUS'
WORK = Path('/root/d_v16_audit/work/concurrency')
WORK.mkdir(parents=True, exist_ok=True)
sys.path.insert(0, str(CODE))
os.environ['GIT_ALLOW_PROTOCOL'] = 'file'
os.environ['GIT_CONFIG_COUNT'] = '2'
os.environ['GIT_CONFIG_KEY_0'] = 'core.fsync'
os.environ['GIT_CONFIG_VALUE_0'] = 'none'
os.environ['GIT_CONFIG_KEY_1'] = 'core.fsyncMethod'
os.environ['GIT_CONFIG_VALUE_1'] = 'writeout-only'

forbidden = []
guard_seen = 0

def guard(frame, event, arg):
    global guard_seen
    if event == 'call' and '/u1r/' in frame.f_code.co_filename.replace('\\', '/'):
        n = frame.f_code.co_name
        if n.startswith(('step', 'advance', 'evolve', '_evolve', 'prepare', '_prepare')) or n in (
                '_successor', 'physical', '_physical', 'step_law', 'shared_prepare'):
            forbidden.append(n)
            print('NATIVE FORBIDDEN', n, file=sys.stderr)
            os._exit(97)
        guard_seen += 1

sys.setprofile(guard)

import uh2_origin200_long_runner as r
import uh2_segment_archive as arc
import uh2_i08_segment_publication as pub
from verify_uh2_segment_archive import read_source

EXPECTED = {
    'uh2_origin200_long_runner.py': '552693b1289a24f2d2d5a32013902e302cfbac67c14eb3d2057df4415f213eae',
    'uh2_i08_segment_publication.py': '012c1e2578d1e6f610177091a0dbf2a766531af18c488c14810ae8324811ffbf',
    'verify_uh2_origin200_long_runner.py': '1576f7ea12f7e9710344f81983a042829e34a1620379ebe4d84b8399fada3e3f',
}
for name, expected in EXPECTED.items():
    got = hashlib.sha256((CODE / name).read_bytes()).hexdigest()
    assert got == expected, (name, got, expected)
assert not os.path.lexists(r.GLOBAL_CLAIM_PATH), 'real v16 global claim exists'
REAL_GLOBAL = r.GLOBAL_CLAIM_PATH
RUNNER_SHA = hashlib.sha256(Path(r.__file__).read_bytes()).hexdigest()
RZ, UNITS = read_source()
ROOT = arc.sha(arc.raw(RZ))


def sha(b):
    return hashlib.sha256(b).hexdigest()


def canon(x):
    return arc.canon(x)


def snapshot_tree(base):
    base = Path(base)
    out = {}
    if not base.exists():
        return out
    for p in sorted(base.rglob('*')):
        if p.is_file() and not p.is_symlink():
            out[str(p.relative_to(base))] = sha(p.read_bytes())
    return out


def mount_unmount(path):
    mp = Path(path)
    if os.path.ismount(mp):
        subprocess.run(['umount', str(mp)], check=True)
    return not os.path.ismount(mp)


class FakePublisher:
    def __init__(self, record):
        self.record = record
        self.failed = False
        self.seq = 0
        self.count = 0
        self.receipts = []
    def initialize(self):
        self.record.append(('initialize', threading.get_ident(), threading.current_thread().name))
        self.failed = False
        return 'fake-init-commit'
    def publish(self, local, remote, n, archive_mod, storage):
        self.record.append(('publish', n, threading.get_ident(), threading.current_thread().name))
        total = r.mirror_segment(local, remote, n, archive_mod)
        self.seq = n
        c = json.loads((Path(local) / f'segment_{n:05d}' / 'CLOSE.json').read_bytes())
        self.count = c['end']
        return total
    def verify_terminal(self, local, expected_segments):
        self.record.append(('verify_terminal', expected_segments, threading.get_ident()))
        return dict(terminal_complete=True, complete=True, present_count=expected_segments,
                    expected_count=expected_segments, remote_matches_expected=True,
                    chain_valid=True, missing_count=0)
    def summary(self, local=None, expected_segments=None):
        return dict(schema='FAKE_CONCURRENCY_SUMMARY', segment_count=self.seq,
                    receipt_count=self.seq, publisher_failed=self.failed,
                    expected_segments=expected_segments)


def make_fixture(tag, budget=4, size=4):
    base = Path(tempfile.mkdtemp(prefix='v13-conc-' + tag + '-', dir=WORK))
    local, remote = base / 'archive', base / 'cold_archive'
    result = base / 'result.json'
    root_gz = base / 'root.gz'
    root_gz.write_bytes(RZ)
    run_id = 'fixture-v13-prod-' + tag
    paths = dict(
        archive_root=str(local.resolve()),
        remote_archive_root=str(remote.resolve()),
        claim_file=str((base / 'claim_local.json').resolve()),
        remote_claim_file=str((base / 'claim_remote.json').resolve()),
        result_file=str(result.resolve()),
        global_claim_file=str((base / 'global_claim.json').resolve()),
    )
    d = dict(run_id=run_id, paths=paths, production_scope=r.PRODUCTION_SCOPE,
             publication_url=r.PUBLICATION_URL,
             publication_branch=r.PUBLICATION_BRANCH_PREFIX + run_id,
             publication_mode=r.PUBLICATION_MODE, capacity_policy=r.CAPACITY_POLICY,
             resume_policy=r.RESUME_POLICY)
    u = dict(production_scope=r.PRODUCTION_SCOPE, publication_url=r.PUBLICATION_URL,
             publication_branch=d['publication_branch'], publication_mode=r.PUBLICATION_MODE,
             capacity_policy=r.CAPACITY_POLICY, resume_policy=r.RESUME_POLICY)
    args = types.SimpleNamespace(
        d_admission_file='not-real-D', user_authorization_file='not-real-U',
        d_admission_commit='not-real-D-commit', user_authorization_commit='not-real-U-commit',
        host_identity='fixture-host', archive_root=paths['archive_root'],
        remote_archive_root=paths['remote_archive_root'], claim_file=paths['claim_file'],
        remote_claim_file=paths['remote_claim_file'], result_file=paths['result_file'])
    return dict(base=base, local=local, remote=remote, result=result, root_gz=root_gz,
                run_id=run_id, paths=paths, d=d, u=u, args=args, budget=budget, size=size,
                global_claim=Path(paths['global_claim_file']),
                host_fallback=base / 'host_fallback.json',
                scratch=result.with_name(result.name + '.PUBLISH_SCRATCH'))


@contextmanager
def prod_env(fx):
    old = {k: getattr(r, k) for k in ('BUDGET', 'SEGMENT_SIZE', 'ROOT_SHA', 'ROOT_GZ', 'GLOBAL_CLAIM_PATH')}
    old_validate = r.validate_authority
    old_receipts = r.receipt_paths
    try:
        r.BUDGET = fx['budget']
        r.SEGMENT_SIZE = fx['size']
        r.ROOT_SHA = ROOT
        r.ROOT_GZ = fx['root_gz']
        r.GLOBAL_CLAIM_PATH = fx['global_claim']
        d, u = fx['d'], fx['u']
        r.validate_authority = lambda *a, _d=d, _u=u: (_d, _u, sha(canon(_d)), sha(canon(_u)), RUNNER_SHA)
        r.receipt_paths = lambda p, _fx=fx: [p, p.with_name(p.name + '.FAILURE_FALLBACK.json'), _fx['host_fallback']]
        yield
    finally:
        if os.path.ismount(fx['scratch']):
            subprocess.run(['umount', str(fx['scratch'])], check=True)
        r.validate_authority = old_validate
        r.receipt_paths = old_receipts
        for k, v in old.items():
            setattr(r, k, v)


def make_step(log, active_ref=None):
    def step(w):
        i = w.base.cursor + 1
        log.append(dict(step=i, thread_id=threading.get_ident(),
                        thread_name=threading.current_thread().name,
                        is_main=(threading.current_thread() is threading.main_thread())))
        if active_ref is not None:
            if active_ref['active']:
                active_ref['overlap'] = True
            active_ref['active'] = True
            time.sleep(0.002)
            active_ref['active'] = False
        u = UNITS[i - 1]
        return arc.uh.restore_uh2(arc.raw(u['boundary'])), arc.decode(arc.raw(u['event']))
    return step


def run_production(tag, gz_wrapper=None, budget=4, production=True):
    fx = make_fixture(tag, budget=budget)
    step_log = []
    pub_log = []
    active_ref = {'active': False, 'overlap': False}
    pubs = []
    def factory(local, remote, storage):
        p = FakePublisher(pub_log)
        pubs.append(p)
        return p
    out = dict(step_log=step_log, pub_log=pub_log, active_ref=active_ref,
               result=None, result_exists=False, stdout='', exception=None, system_exit=None,
               mount_was_mounted=None, mount_left=False, scratch= str(fx['scratch']))
    old_gz = r.gz
    if gz_wrapper is not None:
        r.gz = gz_wrapper
    try:
        with prod_env(fx):
            buf = io.StringIO()
            try:
                with redirect_stdout(buf):
                    r.run_authorized(fx['args'], step_fn=make_step(step_log, active_ref),
                                     publisher_factory=factory, production=production, resume=False)
                out['returned'] = True
            except SystemExit as exc:
                out['system_exit'] = str(exc.code)
            except Exception as exc:
                out['exception'] = type(exc).__name__ + ': ' + str(exc)
            out['stdout'] = buf.getvalue()
            out['mount_was_mounted'] = os.path.ismount(fx['scratch'])
            if fx['result'].exists():
                out['result_exists'] = True
                out['result'] = json.loads(fx['result'].read_bytes())
            # Publisher summary in result should include fake; record publisher state.
            out['publisher_seq'] = pubs[0].seq if pubs else None
            out['publisher_failed'] = pubs[0].failed if pubs else None
            # capture local archive snapshot before unmount (archive is outside tmpfs)
            out['local_snapshot'] = snapshot_tree(fx['local'])
            out['remote_snapshot'] = snapshot_tree(fx['remote'])
            # Check active worker threads at the point after run_authorized returned/raised.
            out['active_threads_after'] = sorted(
                t.name for t in threading.enumerate() if 'ThreadPoolExecutor' in t.name)
    finally:
        r.gz = old_gz
        # prod_env finally already unmounted scratch; double-check.
        if os.path.ismount(fx['scratch']):
            subprocess.run(['umount', str(fx['scratch'])], check=True)
        out['mount_left'] = os.path.ismount(fx['scratch'])
    out['fx'] = fx
    return out


# ---------------------------------------------------------------------------
# 1. Production concurrent happy path: 4 steps, one segment.
# ---------------------------------------------------------------------------
real_gz = r.gz
gz_records = []
gz_lock = threading.Lock()
active_gz = {'n': 0, 'max': 0}
barrier = threading.Barrier(2, timeout=15)

def parallel_gz(raw):
    with gz_lock:
        active_gz['n'] += 1
        active_gz['max'] = max(active_gz['max'], active_gz['n'])
        rec = dict(thread_id=threading.get_ident(), thread_name=threading.current_thread().name,
                   input_len=len(raw), input_sha=sha(raw), is_main=(threading.current_thread() is threading.main_thread()))
    try:
        barrier.wait()
    finally:
        pass
    out = real_gz(raw)
    gate = real_gz(raw)  # deterministic comparison
    assert out == gate, 'concurrent gz output differs from sequential gz'
    assert __import__('gzip').decompress(out) == raw
    with gz_lock:
        rec.update(output_len=len(out), output_sha=sha(out),
                   bytes_equal_to_sequential=(out == gate))
        gz_records.append(rec)
        active_gz['n'] -= 1
    return out

happy = run_production('happy', gz_wrapper=parallel_gz, budget=4, production=True)
happy_res = happy['result'] or {}
assert happy.get('returned') and happy_res.get('state') == 'PASS_PRODUCTION_MECHANICS_FIXTURE_NOT_ADMITTED', (happy['exception'], happy['system_exit'], happy_res.get('error'))
assert [s['step'] for s in happy['step_log']] == [1, 2, 3, 4]
assert all(s['is_main'] and s['thread_name'] == 'MainThread' for s in happy['step_log'])
assert not happy['active_ref']['overlap'], 'fake step overlapped across threads'
assert len(gz_records) == 8, len(gz_records)
assert all(not r['is_main'] for r in gz_records)
worker_ids = sorted(set(r['thread_id'] for r in gz_records))
css_worker_names = sorted(set(r['thread_name'] for r in gz_records))
assert len(worker_ids) >= 2, ('only one compression thread', worker_ids)
assert active_gz['max'] == 2, active_gz
assert all(r['bytes_equal_to_sequential'] for r in gz_records)
assert happy_res['completed'] == 4 and happy_res['attempt_count'] == 4
assert happy_res['executed'] is False
assert happy_res['state'] == 'PASS_PRODUCTION_MECHANICS_FIXTURE_NOT_ADMITTED'
assert happy_res['bounded_git_scratch']['mounted_by_runner'] is True
assert happy_res['bounded_git_scratch']['path'] == str(happy['fx']['scratch'])
assert happy['mount_left'] is False and happy['mount_was_mounted'] is True
assert happy['publisher_failed'] is False and happy['publisher_seq'] == 1
assert [x[0] for x in happy['pub_log']] == ['initialize', 'publish', 'verify_terminal']
assert all(x[1] == 1 for x in happy['pub_log'] if x[0] == 'publish')
assert happy['pub_log'][0][1] == threading.get_ident()
# Evidence files expected: 4 steps x 4 + CLOSE + identity + boundary root.
assert len(happy['local_snapshot']) == 4 * 4 + 1 + 1 + 1
assert len(happy['remote_snapshot']) == len(happy['local_snapshot'])
assert happy['local_snapshot'] == happy['remote_snapshot']
assert not happy['active_threads_after'], happy['active_threads_after']

# ---------------------------------------------------------------------------
# 2. Sequential baseline non-production (compression_pool is None) for exact
#    evidence byte/order comparison against concurrent production fixture.
# ---------------------------------------------------------------------------
seq = run_production('seqbase', gz_wrapper=None, budget=4, production=False)
seq_res = seq['result'] or {}
assert seq.get('returned') and seq_res.get('state') == 'PASS_FIXTURE_REPLAY_ONLY_NOT_ADMITTED', (seq['exception'], seq['system_exit'], seq_res.get('error'))
assert [s['step'] for s in seq['step_log']] == [1, 2, 3, 4]
assert seq_res['completed'] == 4 and seq_res['attempt_count'] == 4
assert seq['local_snapshot'] == happy['local_snapshot'], 'concurrent vs sequential archive local bytes differ'
assert seq['remote_snapshot'] == happy['remote_snapshot'], 'concurrent vs sequential archive remote bytes differ'
assert seq['local_snapshot'] == seq['remote_snapshot']
assert seq['mount_was_mounted'] is False and seq['mount_left'] is False

# ---------------------------------------------------------------------------
# 3. Worker exception on event gzip at step 2 (production concurrent path).
#    Attempt for step 2 persisted; event/boundary absent; no step 3; no retry;
#    failure receipt with storage snapshot; worker pool shut down.
# ---------------------------------------------------------------------------
ev_target = arc.raw(UNITS[1]['event'])
event_errors = []
def fail_event_gz(raw):
    if raw == ev_target:
        with gz_lock:
            event_errors.append(dict(thread_id=threading.get_ident(), input_sha=sha(raw)))
        raise RuntimeError('INJECTED_GZIP_EVENT_FAILURE_STEP2')
    return real_gz(raw)
err_ev = run_production('err_event', gz_wrapper=fail_event_gz, budget=4, production=True)
err_ev_res = err_ev['result'] or {}
assert err_ev['exception'] is None and err_ev['system_exit'] == '2', (err_ev['exception'], err_ev['system_exit'])
assert err_ev_res.get('state') == 'FAILED'
assert 'INJECTED_GZIP_EVENT_FAILURE_STEP2' in (err_ev_res.get('error') or '')
assert [s['step'] for s in err_ev['step_log']] == [1, 2], err_ev['step_log']
assert err_ev_res['attempt_count'] == 2 and err_ev_res['completed'] == 1
assert err_ev_res['executed'] is False
assert err_ev['publisher_seq'] in (0, None)
# local segment 1 has completed step 1 files, attempt_00002, no event/boundary step2
fx_ev = err_ev['fx']
seg = fx_ev['local'] / 'segment_00001'
assert (seg / 'attempt_00002.json').exists()
assert not (seg / 'event_00002.json.gz').exists() and not (seg / 'boundary_00002.json.gz').exists()
assert not (seg / 'attempt_00003.json').exists()
assert (seg / 'verified_00001.json').exists() and (seg / 'event_00001.json.gz').exists()
assert len(event_errors) == 1
assert err_ev['active_ref']['overlap'] is False
assert err_ev['mount_left'] is False
assert not err_ev['active_threads_after'], err_ev['active_threads_after']
snap = err_ev_res['storage_before_receipt']
assert snap['logical_bytes'] > 0 and snap['allocated_bytes'] > 0
assert snap['accounting_uncertain'] is False
assert (fx_ev['base'] / 'host_fallback.json').exists() is False  # primary result wrote
assert err_ev['result_exists'] is True

# ---------------------------------------------------------------------------
# 4. Worker exception on boundary gzip at step 1 (production concurrent path).
#    Attempt 1 persisted; no files after attempt; no step 2; failure receipt.
# ---------------------------------------------------------------------------
bd_target = arc.raw(UNITS[0]['boundary'])
boundary_errors = []
def fail_boundary_gz(raw):
    if raw == bd_target:
        with gz_lock:
            boundary_errors.append(dict(thread_id=threading.get_ident(), input_sha=sha(raw)))
        raise RuntimeError('INJECTED_GZIP_BOUNDARY_FAILURE_STEP1')
    return real_gz(raw)
err_bd = run_production('err_boundary', gz_wrapper=fail_boundary_gz, budget=4, production=True)
err_bd_res = err_bd['result'] or {}
assert err_bd['exception'] is None and err_bd['system_exit'] == '2', (err_bd['exception'], err_bd['system_exit'])
assert err_bd_res.get('state') == 'FAILED'
assert 'INJECTED_GZIP_BOUNDARY_FAILURE_STEP1' in (err_bd_res.get('error') or '')
assert [s['step'] for s in err_bd['step_log']] == [1], err_bd['step_log']
assert err_bd_res['attempt_count'] == 1 and err_bd_res['completed'] == 0
assert len(boundary_errors) == 1
seg = err_bd['fx']['local'] / 'segment_00001'
assert (seg / 'attempt_00001.json').exists()
assert not (seg / 'event_00001.json.gz').exists() and not (seg / 'boundary_00001.json.gz').exists()
assert not (seg / 'attempt_00002.json').exists()
assert err_bd['mount_left'] is False
assert not err_bd['active_threads_after'], err_bd['active_threads_after']
assert err_bd_res['storage_before_receipt']['logical_bytes'] > 0

# ---------------------------------------------------------------------------
# 5. Static/policy checks.
# ---------------------------------------------------------------------------
assert r.IO_COMPRESSION_WORKERS == 2
assert r.CONCURRENCY_POLICY == 'NATIVE_SEQUENTIAL_IO_COMPRESSION_THREADS_2'
assert r.RESUME_POLICY == 'LAST_PUBLISHED_SEGMENT_BOUNDARY_V1'
assert len(r.PRODUCTION_FIELDS) == 6 and 'resume_policy' in r.PRODUCTION_FIELDS
assert not os.path.lexists(REAL_GLOBAL)

sys.setprofile(None)
assert not forbidden, forbidden
out = dict(
    schema='D_UH2_V16_CONCURRENCY_INDEPENDENT_TESTS_1',
    reviewed_commit='acaf897858ca97b9e10deaf4b86285fa2992f4bd',
    reviewed_hashes=EXPECTED,
    native_calls=len(forbidden),
    guard_u1r_calls=guard_seen,
    real_global_claim_created=os.path.lexists(REAL_GLOBAL),
    production_ref_created=False,
    real_remote_contact=False,
    results=dict(
        happy_production=dict(
            state=happy_res.get('state'), completed=happy_res.get('completed'),
            attempt_count=happy_res.get('attempt_count'), executed=happy_res.get('executed'),
            step_threads=happy['step_log'], gzip_workers=8,
            compression_thread_ids=worker_ids, compression_thread_names=css_worker_names,
            max_concurrent_gzip=active_gz['max'], gz_records=gz_records,
            publisher_events=happy['pub_log'], archive_local_files=len(happy['local_snapshot']),
            archive_remote_files=len(happy['remote_snapshot']),
            archive_local_equals_remote=(happy['local_snapshot'] == happy['remote_snapshot']),
            mount_mounted=happy['mount_was_mounted'], mount_left=happy['mount_left'],
            active_threads_after=happy['active_threads_after'],
            bounded_scratch=happy_res.get('bounded_git_scratch'),
            storage_before_receipt=happy_res.get('storage_before_receipt'),
        ),
        sequential_baseline=dict(
            state=seq_res.get('state'), completed=seq_res.get('completed'),
            attempt_count=seq_res.get('attempt_count'), executed=seq_res.get('executed'),
            step_threads=seq['step_log'],
            archive_local_equals_concurrent=(seq['local_snapshot'] == happy['local_snapshot']),
            archive_remote_equals_concurrent=(seq['remote_snapshot'] == happy['remote_snapshot']),
            mount_mounted=seq['mount_was_mounted'], mount_left=seq['mount_left'],
        ),
        gzip_event_failure=dict(
            state=err_ev_res.get('state'), error=err_ev_res.get('error'),
            attempt_count=err_ev_res.get('attempt_count'), completed=err_ev_res.get('completed'),
            steps=[s['step'] for s in err_ev['step_log']],
            injected_gz=event_errors, mount_left=err_ev['mount_left'],
            active_threads_after=err_ev['active_threads_after'],
            attempt_file_exists=(fx_ev['local'] / 'segment_00001' / 'attempt_00002.json').exists(),
            event_02_exists=(fx_ev['local'] / 'segment_00001' / 'event_00002.json.gz').exists(),
            boundary_02_exists=(fx_ev['local'] / 'segment_00001' / 'boundary_00002.json.gz').exists(),
            step3_absent=not (fx_ev['local'] / 'segment_00001' / 'attempt_00003.json').exists(),
            storage_before_receipt=err_ev_res.get('storage_before_receipt'),
            publication_uncertain=err_ev_res.get('publication_uncertain'),
            failure_result_exists=err_ev['result_exists'],
        ),
        gzip_boundary_failure=dict(
            state=err_bd_res.get('state'), error=err_bd_res.get('error'),
            attempt_count=err_bd_res.get('attempt_count'), completed=err_bd_res.get('completed'),
            steps=[s['step'] for s in err_bd['step_log']],
            injected_gz=boundary_errors, mount_left=err_bd['mount_left'],
            active_threads_after=err_bd['active_threads_after'],
            attempt_file_exists=(err_bd['fx']['local'] / 'segment_00001' / 'attempt_00001.json').exists(),
            event_01_exists=(err_bd['fx']['local'] / 'segment_00001' / 'event_00001.json.gz').exists(),
            boundary_01_exists=(err_bd['fx']['local'] / 'segment_00001' / 'boundary_00001.json.gz').exists(),
            step2_absent=not (err_bd['fx']['local'] / 'segment_00001' / 'attempt_00002.json').exists(),
            storage_before_receipt=err_bd_res.get('storage_before_receipt'),
            publication_uncertain=err_bd_res.get('publication_uncertain'),
            failure_result_exists=err_bd['result_exists'],
        ),
        policy=dict(workers=r.IO_COMPRESSION_WORKERS, concurrency_policy=r.CONCURRENCY_POLICY,
                    resume_policy=r.RESUME_POLICY, production_fields=list(r.PRODUCTION_FIELDS)),
    ),
)
print(json.dumps(out, sort_keys=True, indent=2))
