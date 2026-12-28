#!/usr/bin/env python3
"""Independent D v18 targeted tests: fast persist, syncfs, resume loss, proof boundary.

Zero native calls. All references/claims are disposable file:// fixtures under
/root/d_v18_audit/work/targeted; no real claim/ref/remote is created.
"""
import ctypes, errno, gzip, hashlib, io, json, os, shutil, stat, subprocess, sys, time, types, zlib
from contextlib import contextmanager, redirect_stdout
from pathlib import Path
from unittest.mock import patch

CODE = Path('/root/d_v18_isolated/science/Q-GAP13-5_UH2_CONTINUOUS')
WORK = Path('/root/d_v18_audit/work/targeted')
if WORK.exists():
    shutil.rmtree(WORK)
WORK.mkdir(parents=True)

os.environ['GIT_ALLOW_PROTOCOL'] = 'file'
os.environ['GIT_CONFIG_COUNT'] = '2'
os.environ['GIT_CONFIG_KEY_0'] = 'core.fsync'
os.environ['GIT_CONFIG_VALUE_0'] = 'none'
os.environ['GIT_CONFIG_KEY_1'] = 'core.fsyncMethod'
os.environ['GIT_CONFIG_VALUE_1'] = 'writeout-only'
sys.path.insert(0, str(CODE))

forbidden = []
guard_seen = 0

def guard(frame, event, arg):
    global guard_seen
    if event == 'call' and '/u1r/' in frame.f_code.co_filename.replace('\\', '/'):
        n = frame.f_code.co_name
        if n.startswith(('step', 'advance', 'evolve', '_evolve', 'prepare')) or n in (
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
    'uh2_origin200_long_runner.py': 'e8f3c71d3bc4f5a5b7e9bdc782e9a9fb16048dfd107b7e2414eb4dcf54b8dd03',
    'uh2_i08_segment_publication.py': 'ef7993311a8fab8d04dcca28ba8152611792381649508d01317c12ac28a54db5',
    'verify_uh2_origin200_long_runner.py': '421a3c2424569407d9911796a24ee57243d725d547040206fe1218d5d78c37f0',
}
for name, expected in EXPECTED.items():
    got = hashlib.sha256((CODE / name).read_bytes()).hexdigest()
    assert got == expected, (name, got, expected)
REAL_GLOBAL = r.GLOBAL_CLAIM_PATH
assert not os.path.lexists(REAL_GLOBAL), 'real v18 global claim exists before tests'
OLD_V12_CLAIM = Path('/var/tmp/uh2_origin200_global_one_shot_claim.json')
OLD_V16_CLAIM = Path('/var/tmp/uh2_origin200_global_one_shot_claim_v13.json')
OLD_V12_SHA_BEFORE = hashlib.sha256(OLD_V12_CLAIM.read_bytes()).hexdigest() if OLD_V12_CLAIM.exists() else None
OLD_V16_SHA_BEFORE = hashlib.sha256(OLD_V16_CLAIM.read_bytes()).hexdigest() if OLD_V16_CLAIM.exists() else None

RZ, UNITS = read_source()
ROOT_H = arc.sha(arc.raw(RZ))
RUNNER_SHA = hashlib.sha256(Path(r.__file__).read_bytes()).hexdigest()

def sha(b):
    return hashlib.sha256(b).hexdigest()

def git(cwd, *args, check=True):
    p = subprocess.run(['git', '-C', str(cwd), *args], capture_output=True, text=True)
    if check and p.returncode != 0:
        raise RuntimeError('git %r failed: %s %s' % (args, p.returncode, p.stderr))
    return p.stdout.strip() if check else p

def snapshot_tree(base):
    base = Path(base)
    out = {}
    if not base.exists():
        return out
    for p in sorted(base.rglob('*')):
        if p.is_file() and not p.is_symlink():
            out[str(p.relative_to(base))] = sha(p.read_bytes())
    return out

results = {}
def ok(name, **data):
    assert name not in results
    results[name] = data or {'pass': True}

# ---------------------------------------------------------------------------
# 1. fast_persist_bytes / fast_mkdir_path / fast_archive_context semantics.
# ---------------------------------------------------------------------------
base = WORK / 'fast_persist'; base.mkdir()
orig_p, orig_m = arc.persist, arc.mkdir
data = b'fast-persist-data-' + bytes(range(256)) * 40
with patch.object(r.os, 'fsync', side_effect=AssertionError('fast persist called fsync')), \
     patch.object(r.os, 'fdatasync', side_effect=AssertionError('fast persist called fdatasync')):
    with r.fast_archive_context(arc):
        assert arc.persist is r.fast_persist_bytes and arc.mkdir is r.fast_mkdir_path
        sub = base / 'sub'
        arc.mkdir(sub)
        p = sub / 'file.bin'
        arc.persist(p, data)
        assert p.read_bytes() == data and (p.stat().st_mode & 0o777) == 0o600
        assert not (sub / '.file.bin.partial').exists()
        assert stat.S_ISREG(p.lstat().st_mode)
assert arc.persist is orig_p and arc.mkdir is orig_m
try:
    with r.fast_archive_context(arc):
        raise RuntimeError('fixture context exception')
except RuntimeError:
    pass
assert arc.persist is orig_p and arc.mkdir is orig_m
ok('fast_persist_zero_fsync_restore', payload_bytes=len(data))

# create-only refusal: existing final untouched, partial remains with new bytes.
existing = base / 'existing.bin'; existing.write_bytes(b'ORIGINAL')
try:
    with r.fast_archive_context(arc):
        arc.persist(existing, b'REPLACEMENT')
    raise AssertionError('fast persist replaced existing file')
except FileExistsError:
    pass
assert existing.read_bytes() == b'ORIGINAL'
partial = base / '.existing.bin.partial'
assert partial.read_bytes() == b'REPLACEMENT'
partial.unlink()
# symlink final target and symlink partial path are not followed.
victim = base / 'victim.bin'; victim.write_bytes(b'VICTIM')
symfinal = base / 'symfinal.bin'; os.symlink(victim, symfinal)
try:
    with r.fast_archive_context(arc):
        arc.persist(symfinal, b'NEW')
    raise AssertionError('symlink final accepted')
except FileExistsError:
    pass
assert victim.read_bytes() == b'VICTIM' and symfinal.is_symlink()
(base / '.symfinal.bin.partial').unlink()
victim2 = base / 'victim2.bin'; victim2.write_bytes(b'VICTIM2')
sympartial = base / '.sympartial.bin.partial'; os.symlink(victim2, sympartial)
try:
    with r.fast_archive_context(arc):
        arc.persist(base / 'sympartial.bin', b'NEW2')
    raise AssertionError('symlink partial accepted')
except FileExistsError:
    pass
assert victim2.read_bytes() == b'VICTIM2' and sympartial.is_symlink()
sympartial.unlink()
# size cap (4 MiB + 1) rejects before creating either file.
capfile = base / 'too_big.bin'
try:
    with r.fast_archive_context(arc):
        arc.persist(capfile, b'x' * (4 * 1024 * 1024 + 1))
    raise AssertionError('oversize fast persist accepted')
except ValueError:
    pass
assert not capfile.exists() and not (base / '.too_big.bin.partial').exists()
# short write/ENOSPC: partial remains, final absent.
real_write = os.write
partial_write_calls = []
class ShortThenEnospcOS:
    def __getattr__(self, name):
        return getattr(os, name)
    def write(self, fd, b):
        partial_write_calls.append(len(bytes(b)))
        if len(partial_write_calls) == 1:
            return real_write(fd, bytes(b[:37]))
        raise OSError(errno.ENOSPC, 'injected ENOSPC')
errfile = base / 'err.bin'
with patch.object(r, 'os', ShortThenEnospcOS()):
    try:
        with r.fast_archive_context(arc):
            arc.persist(errfile, b'Z' * 100)
        raise AssertionError('ENOSPC accepted')
    except OSError as exc:
        assert exc.errno == errno.ENOSPC
assert not errfile.exists()
assert (base / '.err.bin.partial').read_bytes() == b'Z' * 37
assert partial_write_calls == [100, 63], partial_write_calls
# fast_mkdir: creates mode 700, refuses existing path without fsync.
mdir = base / 'newdir'
with patch.object(r.os, 'fsync', side_effect=AssertionError('fast mkdir called fsync')):
    with r.fast_archive_context(arc):
        arc.mkdir(mdir)
        assert (mdir.stat().st_mode & 0o777) == 0o700
        try:
            arc.mkdir(mdir); raise AssertionError('duplicate fast mkdir accepted')
        except FileExistsError:
            pass
ok('fast_persist_create_only_cap_partial_mkdir',
   existing_partial_bytes=5, partial_write_bytes=37)

# storage wrapper accounting/readback with fast persist.
ledger = r.RunStorage()
sp = WORK / 'fast_storage'; sp.mkdir()
with patch.object(r.os, 'fsync', side_effect=AssertionError('storage fast persist called fsync')):
    with r.fast_archive_context(arc), ledger.archive_writes(arc):
        arc.mkdir(sp / 'd')
        arc.persist(sp / 'd' / 'a.bin', b'A' * 9000)
        arc.persist(sp / 'd' / 'b.bin', b'B' * 3000)
snap1 = ledger.snapshot()
assert snap1['logical_bytes'] == 12000 and snap1['accounting_uncertain'] is False
assert not list((sp / 'd').glob('*.partial'))
# wrapper refusal: old remains, partial counted and preserved.
old = sp / 'd' / 'a.bin'
with r.fast_archive_context(arc), ledger.archive_writes(arc):
    try:
        arc.persist(old, b'C' * 500)
        raise AssertionError('wrapper overwrite accepted')
    except FileExistsError:
        pass
snap2 = ledger.snapshot()
assert old.read_bytes() == b'A' * 9000
assert (sp / 'd' / '.a.bin.partial').read_bytes() == b'C' * 500
assert snap2['logical_bytes'] >= 12500 and not snap2['accounting_uncertain']
# storage wrapper with write failure leaves partial accounted.
ledger2 = r.RunStorage(); sp2 = WORK / 'fast_storage_err'; sp2.mkdir()
class FailAfterWriteOS:
    def __getattr__(self, name):
        return getattr(os, name)
    def write(self, fd, b):
        real_write(fd, bytes(b[:11])); raise OSError(errno.EIO, 'injected mid-write')
with patch.object(r, 'os', FailAfterWriteOS()):
    with r.fast_archive_context(arc), ledger2.archive_writes(arc):
        try:
            arc.persist(sp2 / 'x.bin', b'X' * 50)
            raise AssertionError('mid-write accepted')
        except OSError as exc:
            assert exc.errno == errno.EIO
snap_err = ledger2.snapshot()
assert (sp2 / '.x.bin.partial').read_bytes() == b'X' * 11
assert not (sp2 / 'x.bin').exists()
assert snap_err['logical_bytes'] >= 11 and not snap_err['accounting_uncertain']
ok('storage_fast_readback_accounting',
   logical_first=snap1['logical_bytes'], logical_overwrite=snap2['logical_bytes'],
   logical_partial_failure=snap_err['logical_bytes'])

# ---------------------------------------------------------------------------
# 2. syncfs_path / Publisher._syncfs actual and failure paths.
# ---------------------------------------------------------------------------
sf = WORK / 'syncfs'; sf.mkdir()
assert r.syncfs_path(sf) is None
assert pub.Publisher._syncfs(sf) is None
try:
    r.syncfs_path(sf / 'missing'); raise AssertionError('syncfs missing path accepted')
except FileNotFoundError:
    pass
freg = sf / 'file'; freg.write_bytes(b'x')
try:
    r.syncfs_path(freg); raise AssertionError('syncfs regular file accepted')
except NotADirectoryError:
    pass

class FakeFailedLibc:
    calls = []
    def __init__(self, *a, **k):
        self.calls = FakeFailedLibc.calls
    def syncfs(self, fd):
        self.calls.append(fd)
        ctypes.set_errno(errno.EIO)
        return -1

closed_fds = []
orig_close = os.close
def close_spy(fd):
    closed_fds.append(fd)
    return orig_close(fd)
with patch.object(ctypes, 'CDLL', lambda *a, **k: FakeFailedLibc()), \
     patch.object(os, 'close', close_spy):
    try:
        r.syncfs_path(sf); raise AssertionError('fake syncfs failure accepted')
    except OSError as exc:
        assert exc.errno == errno.EIO and 'syncfs failed' in str(exc)
assert len(FakeFailedLibc.calls) == 1 and len(closed_fds) == 1
closed_fds.clear()
class FakeOkLibc:
    calls = []
    def __init__(self, *a, **k):
        self.calls = FakeOkLibc.calls
    def syncfs(self, fd):
        self.calls.append(fd); return 0
with patch.object(ctypes, 'CDLL', lambda *a, **k: FakeOkLibc()), \
     patch.object(os, 'close', close_spy):
    assert r.syncfs_path(sf) is None
    assert pub.Publisher._syncfs(sf) is None
assert len(FakeOkLibc.calls) == 2 and len(closed_fds) == 2
ok('syncfs_actual_fake_failure_fd_close',
   failed_errno=errno.EIO, fake_ok_calls=len(FakeOkLibc.calls))

# ---------------------------------------------------------------------------
# 3. Runner fixtures with real file:// Publisher and real syncfs.
# ---------------------------------------------------------------------------
def make_fixture(tag, budget, size, with_claims=False):
    b = WORK / tag; b.mkdir(parents=True)
    runid = 'fixture-v18-' + tag
    branch = 'test/uh2-i08-v18-' + tag
    bare = b / 'bare.git'; bare.mkdir()
    git(bare, 'init', '--bare', '-q')
    for k, v in (('uploadpack.allowFilter', 'true'), ('uploadpack.allowAnySHA1InWant', 'true'),
                 ('receive.unpackLimit', '1000000')):
        git(bare, 'config', k, v)
    url = bare.as_uri()
    ident = arc.canon(dict(schema=arc.SCHEMA, root_sha256=ROOT_H,
                           root_gzip_sha256=sha(RZ), segment_size=size))
    seed = b / 'seed'; seed.mkdir()
    git(seed, 'init', '-q')
    git(seed, 'config', 'user.name', 'fixture')
    git(seed, 'config', 'user.email', 'fixture@example.invalid')
    (seed / 'data').mkdir()
    (seed / 'data/STATE.json').write_bytes(arc.canon(dict(
        schema=pub.SCHEMA, run_id=runid, root=ROOT_H, phase='UNARMED',
        seq=0, count=0, head=sha(ident))))
    git(seed, 'add', '.')
    git(seed, 'commit', '-qm', 'fixture seed')
    expected = git(seed, 'rev-parse', 'HEAD')
    git(seed, 'remote', 'add', 'origin', url)
    git(seed, 'push', '-q', 'origin', 'HEAD:refs/heads/' + branch)
    rootgz = b / 'root.gz'; rootgz.write_bytes(RZ)
    local = (b / 'archive').resolve(); cold = (b / 'cold_archive').resolve()
    result = (b / 'result.json').resolve()
    claim_l = (b / 'claim_local.json').resolve(); claim_r = (b / 'claim_remote.json').resolve()
    global_claim = (b / 'global_claim.json').resolve()
    paths = dict(archive_root=str(local), remote_archive_root=str(cold),
                 claim_file=str(claim_l), remote_claim_file=str(claim_r),
                 result_file=str(result), global_claim_file=str(global_claim))
    args = types.SimpleNamespace(
        d_admission_file='not-real-D', user_authorization_file='not-real-U',
        d_admission_commit='not-real-DC', user_authorization_commit='not-real-UC',
        host_identity='fixture-host', archive_root=str(local),
        remote_archive_root=str(cold), claim_file=str(claim_l),
        remote_claim_file=str(claim_r), result_file=str(result))
    d = dict(run_id=runid, paths=paths)
    return dict(tag=tag, base=b, bare=bare, url=url, branch=branch, runid=runid,
                expected=expected, rootgz=rootgz, local=local, cold=cold, result=result,
                receipts=result.with_name(result.name + '.SEGMENT_RECEIPTS'),
                claim_l=claim_l, claim_r=claim_r, global_claim=global_claim,
                host_fallback=b / 'host_fallback.json', paths=paths, args=args, d=d,
                budget=budget, size=size, dsha='fixture-D', usha='fixture-U',
                scratch=result.with_name(result.name + '.PUBLISH_SCRATCH'))

@contextmanager
def runner_env(fx, publisher_expected=None):
    old = {k: getattr(r, k) for k in ('BUDGET', 'SEGMENT_SIZE', 'ROOT_SHA', 'ROOT_GZ', 'GLOBAL_CLAIM_PATH')}
    old_validate, old_receipts = r.validate_authority, r.receipt_paths
    try:
        r.BUDGET = fx['budget']; r.SEGMENT_SIZE = fx['size']
        r.ROOT_SHA = ROOT_H; r.ROOT_GZ = fx['rootgz']
        r.GLOBAL_CLAIM_PATH = fx['global_claim']
        d = fx['d']
        r.validate_authority = lambda *a, _d=d: (_d, {}, fx['dsha'], fx['usha'], RUNNER_SHA)
        r.receipt_paths = lambda p, _fx=fx: [p, p.with_name(p.name + '.FAILURE_FALLBACK.json'), _fx['host_fallback']]
        yield
    finally:
        r.validate_authority = old_validate
        r.receipt_paths = old_receipts
        for k, v in old.items():
            setattr(r, k, v)

def replay_step(log):
    def step(w):
        i = w.base.cursor + 1
        log.append(i)
        assert arc.decode(UNITS[i - 1]['attempt'])['before'] == w.digest()
        return arc.uh.restore_uh2(arc.raw(UNITS[i - 1]['boundary'])), arc.decode(arc.raw(UNITS[i - 1]['event']))
    return step

# 3a. Normal run: two segments, real Publisher, actual syncfs order, no frozen fsync.
fx = make_fixture('run_normal', budget=4, size=2)
events = []; pubs = []
orig_r_sync = r.syncfs_path
orig_p_sync = pub.Publisher._syncfs
orig_fsync_dir = arc.fsync_dir
def local_sync_spy(path):
    path = Path(path)
    segs = sorted(path.glob('segment_*'))
    info = dict(path=str(path), seg_count=len(segs),
                last_has_close=bool(segs and (segs[-1] / 'CLOSE.json').is_file()),
                partials=sum(1 for p in path.rglob('*.partial')))
    assert info['last_has_close'] and info['partials'] == 0, info
    val = orig_r_sync(path)
    events.append(('local_sync', info))
    return val
def cold_sync_spy(path):
    path = Path(path)
    segs = sorted(path.glob('segment_*'))
    info = dict(path=str(path), seg_count=len(segs),
                last_has_close=bool(segs and (segs[-1] / 'CLOSE.json').is_file()),
                partials=sum(1 for p in path.rglob('*.partial')))
    assert info['last_has_close'] and info['partials'] == 0, info
    val = orig_p_sync(path)
    events.append(('cold_sync', info))
    return val
def frozen_dir_forbidden(path):
    raise AssertionError('frozen archive fsync_dir called inside v18 fast context: ' + str(path))
run_steps = []
fast_calls = [0]
def fast_spy(p, b):
    fast_calls[0] += 1
    return orig_fast(p, b)
orig_fast = r.fast_persist_bytes
r.syncfs_path = local_sync_spy
pub.Publisher._syncfs = staticmethod(cold_sync_spy)
arc.fsync_dir = frozen_dir_forbidden
r.fast_persist_bytes = fast_spy
try:
    with runner_env(fx):
        def factory(local, cold, storage):
            p = pub.Publisher(fx['url'], fx['branch'], fx['expected'], fx['scratch'],
                              storage, ROOT_H, fx['size'], fx['runid'], receipt_dir=fx['receipts'])
            orig_pub = p.publish
            def pub_spy(*a, **k):
                events.append(('publish_start', a[2]))
                try:
                    return orig_pub(*a, **k)
                finally:
                    events.append(('publish_end', a[2]))
            p.publish = pub_spy
            pubs.append(p)
            return p
        with redirect_stdout(io.StringIO()):
            r.run_authorized(fx['args'], step_fn=replay_step(run_steps),
                             publisher_factory=factory, production=False, resume=False)
finally:
    r.syncfs_path = orig_r_sync
    pub.Publisher._syncfs = staticmethod(orig_p_sync)
    arc.fsync_dir = orig_fsync_dir
    r.fast_persist_bytes = orig_fast
res = json.loads(fx['result'].read_bytes())
assert res['state'] == 'PASS_FIXTURE_REPLAY_ONLY_NOT_ADMITTED'
assert res['completed'] == 4 and res['attempt_count'] == 4 and run_steps == [1, 2, 3, 4]
assert res['publication_terminal']['terminal_complete'] is True
assert fast_calls[0] > 0
assert [e[0] for e in events] == ['local_sync', 'publish_start', 'cold_sync', 'publish_end',
                                 'local_sync', 'publish_start', 'cold_sync', 'publish_end'], events
assert [e[1] for e in events if e[0] == 'publish_start'] == [1, 2]
assert [e[1]['seg_count'] for e in events if e[0] == 'local_sync'] == [1, 2]
assert all(e[1]['last_has_close'] and e[1]['partials'] == 0 for e in events if isinstance(e[1], dict))
# receipt chain and remote published state.
assert len(list(fx['receipts'].iterdir())) == 2
tip = git(fx['bare'], 'rev-parse', 'refs/heads/' + fx['branch'])
st = json.loads(git(fx['bare'], 'show', tip + ':' + pub.STATE))
assert st['phase'] == 'PUBLISHED' and st['seq'] == 2 and st['count'] == 4
assert snapshot_tree(fx['local']) == snapshot_tree(fx['cold'])
assert not list(fx['local'].rglob('*.partial')) and not list(fx['cold'].rglob('*.partial'))
ok('runner_fast_syncfs_order_and_identity',
   events=[(e[0], e[1] if not isinstance(e[1], dict) else e[1]['seg_count']) for e in events],
   fast_persist_calls=fast_calls[0], receipts=2, completed=4)

# 3b. Local syncfs failure: stop before publish, durable FAILED receipt, remote unchanged.
fx2 = make_fixture('syncfs_local_failure', budget=2, size=2)
pubs2 = []
def fail_local(path):
    raise OSError(errno.EIO, 'injected local syncfs failure')
r.syncfs_path = fail_local
try:
    with runner_env(fx2):
        def factory2(local, cold, storage):
            p = pub.Publisher(fx2['url'], fx2['branch'], fx2['expected'], fx2['scratch'],
                              storage, ROOT_H, fx2['size'], fx2['runid'], receipt_dir=fx2['receipts'])
            pubs2.append(p); return p
        try:
            with redirect_stdout(io.StringIO()):
                r.run_authorized(fx2['args'], step_fn=replay_step([]),
                                 publisher_factory=factory2, production=False, resume=False)
            raise AssertionError('local syncfs failure accepted')
        except SystemExit as exc:
            assert exc.code == 2
finally:
    r.syncfs_path = orig_r_sync
res2 = json.loads(fx2['result'].read_bytes())
assert res2['state'] == 'FAILED' and 'injected local syncfs failure' in res2['error']
assert res2['attempt_count'] == 2 and res2['completed'] == 2
assert len(pubs2) == 1 and pubs2[0].seq == 0 and not fx2['receipts'].exists()
assert git(fx2['bare'], 'rev-parse', 'refs/heads/' + fx2['branch']) == fx2['expected']
# local segment 1 is CLOSEd (synced boundary reached) but not accepted/published.
seg1 = fx2['local'] / 'segment_00001'
assert (seg1 / 'CLOSE.json').is_file() and (seg1 / 'verified_00002.json').is_file()
assert not list(fx2['local'].rglob('*.partial'))
assert fx2['global_claim'].is_file() and fx2['claim_l'].is_file() and fx2['claim_r'].is_file()
ok('local_syncfs_failure_stops_before_publish',
   error=res2['error'][:120], remote_tip_unchanged=True, receipt_absent=True,
   claim_present=True)

# 3c. Publisher cold syncfs failure after STAGED: remote STAGED, uncertain, no receipt.
fx3 = make_fixture('syncfs_cold_failure', budget=2, size=2)
cold_calls = []
def fail_cold(path):
    cold_calls.append(str(path))
    raise OSError(errno.EIO, 'injected cold syncfs failure')
pub.Publisher._syncfs = staticmethod(fail_cold)
try:
    with runner_env(fx3):
        def factory3(local, cold, storage):
            return pub.Publisher(fx3['url'], fx3['branch'], fx3['expected'], fx3['scratch'],
                                 storage, ROOT_H, fx3['size'], fx3['runid'], receipt_dir=fx3['receipts'])
        try:
            with redirect_stdout(io.StringIO()):
                r.run_authorized(fx3['args'], step_fn=replay_step([]),
                                 publisher_factory=factory3, production=False, resume=False)
            raise AssertionError('cold syncfs failure accepted')
        except SystemExit as exc:
            assert exc.code == 2
finally:
    pub.Publisher._syncfs = staticmethod(orig_p_sync)
res3 = json.loads(fx3['result'].read_bytes())
assert res3['state'] == 'FAILED' and 'injected cold syncfs failure' in res3['error']
assert res3['publication_uncertain'] is True and len(cold_calls) == 1
assert not fx3['receipts'].exists()
tip3 = git(fx3['bare'], 'rev-parse', 'refs/heads/' + fx3['branch'])
st3 = json.loads(git(fx3['bare'], 'show', tip3 + ':' + pub.STATE))
assert st3['phase'] == 'STAGED' and st3['seq'] == 1
assert git(fx3['bare'], 'rev-parse', tip3 + '^') == fx3['expected']
ok('cold_syncfs_failure_after_staged_no_publish',
   error=res3['error'][:120], remote_phase=st3['phase'], receipt_absent=True,
   publication_uncertain=res3['publication_uncertain'])

# ---------------------------------------------------------------------------
# 4. Resume after unsealed segment residual / simulated page-cache loss.
# ---------------------------------------------------------------------------
def make_resume_fixture(tag, budget=6, size=4):
    fxr = make_fixture(tag, budget=budget, size=size)
    # Build a real published prefix K=1, count=size, plus claims matching runner config.
    with runner_env(fxr):
        # claims for resume (runner run_id, paths, current patched BUDGET/SIZE/ROOT)
        claims = dict(r.claim_core(fxr['d'], {}, fxr['dsha'], fxr['usha'], RUNNER_SHA),
                      timestamp_unix=1234567890)
        raw = arc.canon(claims) + b'\n'
        for p in (fxr['global_claim'], fxr['claim_l'], fxr['claim_r']):
            r.create_claim(p, raw)
        st = r.RunStorage()
        with r.fast_archive_context(arc), st.archive_writes(arc):
            arc.ingest(fxr['local'], RZ, ROOT_H, UNITS[:size], size)
            arc.begin(fxr['cold'], RZ, ROOT_H, size)
            pp = pub.Publisher(fxr['url'], fxr['branch'], fxr['expected'], fxr['base'] / 'initial_work',
                               st, ROOT_H, size, fxr['runid'], receipt_dir=fxr['receipts'])
            pp.publish(fxr['local'], fxr['cold'], 1, arc, st)
    last = json.loads((fxr['receipts'] / 'segment_00001.json').read_bytes())
    assert last['count'] == size and last['segment'] == 1
    fxr['last_receipt'] = last
    return fxr

def resume_factory(fxr):
    pubs = []
    work = fxr['result'].with_name(fxr['result'].name + '.PUBLISH_SCRATCH_RESUME_0001') / 'work'
    def factory(local, cold, storage):
        p = pub.Publisher(fxr['url'], fxr['branch'], fxr['last_receipt']['published'], work,
                          storage, ROOT_H, fxr['size'], fxr['runid'],
                          receipt_dir=fxr['receipts'], resume_mode=True)
        pubs.append(p); return p
    return factory, pubs

# 4a. Residual partial local+cold segment >K: quarantine, restore prefix, replay remaining.
fxr = make_resume_fixture('resume_partial_residual')
# local segment2 with attempt + .partial; cold segment2 with truncated attempt.
(fxr['local'] / 'segment_00002').mkdir()
(fxr['local'] / 'segment_00002' / 'attempt_00005.json').write_bytes(b'{"partial":"residual"}')
(fxr['local'] / 'segment_00002' / '.event_00005.json.gz.partial').write_bytes(b'PART')
(fxr['cold'] / 'segment_00002').mkdir()
(fxr['cold'] / 'segment_00002' / 'attempt_00005.json').write_bytes(b'{"trunc"')
# instrument actual local/cold syncfs order and replay
r_events = []
def lsync(path):
    r_events.append(('local_sync', sorted(p.name for p in Path(path).glob('segment_*'))))
    return orig_r_sync(path)
def csync(path):
    r_events.append(('cold_sync', sorted(p.name for p in Path(path).glob('segment_*'))))
    return orig_p_sync(path)
r.syncfs_path = lsync
pub.Publisher._syncfs = staticmethod(csync)
calls_r = []
try:
    with runner_env(fxr):
        factory_r, pubs_r = resume_factory(fxr)
        with redirect_stdout(io.StringIO()):
            r.run_authorized(fxr['args'], step_fn=replay_step(calls_r),
                             publisher_factory=factory_r, production=False, resume=True)
finally:
    r.syncfs_path = orig_r_sync
    pub.Publisher._syncfs = staticmethod(orig_p_sync)
resr = json.loads(fxr['result'].read_bytes())
assert resr['state'] == 'PASS_FIXTURE_REPLAY_ONLY_NOT_ADMITTED', resr.get('error')
assert resr['resumed_from_segment'] == 1 and resr['resumed_from_count'] == 4
assert resr['completed'] == 6 and resr['attempt_count'] == 6 and calls_r == [5, 6]
assert resr['publication_terminal']['terminal_complete'] is True
assert len(list(fxr['receipts'].iterdir())) == 2
pq = Path(resr['resume_quarantine'])
assert (pq / 'archive' / 'segment_00002' / 'attempt_00005.json').read_bytes() == b'{"partial":"residual"}'
assert (pq / 'archive' / 'segment_00002' / '.event_00005.json.gz.partial').read_bytes() == b'PART'
assert (pq / 'cold_archive' / 'segment_00002' / 'attempt_00005.json').read_bytes() == b'{"trunc"'
assert Path(resr['resume_journal_path']).is_file()
assert Path(resr['resume_journal_path']).read_bytes()
assert [e[0] for e in r_events] == ['local_sync', 'cold_sync']
assert all(e[1] == ['segment_00001', 'segment_00002'] for e in r_events)
assert snapshot_tree(fxr['local']) == snapshot_tree(fxr['cold'])
assert not list(fxr['local'].rglob('*.partial'))
ok('resume_quarantines_partial_unsealed_and_completes',
   replayed=calls_r, quarantined=len(resr['resume_moved_paths']),
   receipts=2, resume_events=r_events)

# 4b. Durable unsealed segment (fast-written + syncfs) but no PUBLISHED receipt:
#     resume must quarantine it and not treat it as accepted prefix; also test
#     complete loss of unsealed page-cache data (absent segment dirs) separately.
fxr2 = make_resume_fixture('resume_durable_unsealed')
# Create a full unsealed segment_00002 file tree in local and syncfs; no cold segment.
with r.fast_archive_context(arc):
    arc.mkdir(fxr2['local'] / 'segment_00002')
    arc.persist(fxr2['local'] / 'segment_00002' / 'attempt_00005.json', b'{"durable":"unsealed"}')
    arc.persist(fxr2['local'] / 'segment_00002' / 'event_00005.json.gz', gzip.compress(b'{"e":1}', mtime=0))
assert r.syncfs_path(fxr2['local']) is None
res_durable_before = snapshot_tree(fxr2['local'] / 'segment_00002')
calls_r2 = []
try:
    with runner_env(fxr2):
        factory_r2, pubs_r2 = resume_factory(fxr2)
        with redirect_stdout(io.StringIO()):
            r.run_authorized(fxr2['args'], step_fn=replay_step(calls_r2),
                             publisher_factory=factory_r2, production=False, resume=True)
finally:
    pass
resr2 = json.loads(fxr2['result'].read_bytes())
assert resr2['state'] == 'PASS_FIXTURE_REPLAY_ONLY_NOT_ADMITTED', resr2.get('error')
assert resr2['resumed_from_segment'] == 1 and calls_r2 == [5, 6]
q2 = Path(resr2['resume_quarantine'])
assert (q2 / 'archive' / 'segment_00002' / 'attempt_00005.json').read_bytes() == b'{"durable":"unsealed"}'
assert (q2 / 'archive' / 'segment_00002' / 'event_00005.json.gz').is_file()
assert res_durable_before != snapshot_tree(fxr2['local'] / 'segment_00002')
assert len(list(fxr2['receipts'].iterdir())) == 2
ok('resume_quarantines_durable_but_unpublished_segment',
   replayed=calls_r2, quarantined=len(resr2['resume_moved_paths']))

# 4c. Simulated page-cache loss: remove all unsealed segment2 local/cold dirs before resume.
fxr3 = make_resume_fixture('resume_lost_unsealed')
# No residual at all (as if unsealed page cache was lost on power failure).
# Resume should use only receipt prefix K=1 and regenerate steps 5..6.
calls_r3 = []
try:
    with runner_env(fxr3):
        factory_r3, pubs_r3 = resume_factory(fxr3)
        with redirect_stdout(io.StringIO()):
            r.run_authorized(fxr3['args'], step_fn=replay_step(calls_r3),
                             publisher_factory=factory_r3, production=False, resume=True)
finally:
    pass
resr3 = json.loads(fxr3['result'].read_bytes())
assert resr3['state'] == 'PASS_FIXTURE_REPLAY_ONLY_NOT_ADMITTED', resr3.get('error')
assert resr3['resumed_from_segment'] == 1 and calls_r3 == [5, 6]
assert resr3['resume_moved_paths'] == []
assert resr3['publication_terminal']['terminal_complete'] is True
assert len(list(fxr3['receipts'].iterdir())) == 2
ok('resume_from_receipt_boundary_after_lost_unsealed',
   replayed=calls_r3, moved=resr3['resume_moved_paths'], receipts=2)

# 4d. Crash window after remote PUBLISHED but before local receipt:
#     remote tip is segment2 PUBLISHED, local receipt only segment1 -> resume rejects.
#     Construct by running a fresh fixture and manually publishing segment2 via a
#     builder copying local/cold prefix + provenance, without writing receipt.
fxr4 = make_resume_fixture('resume_remote_ahead_of_receipt')
# Add full segment2 locally by replaying remaining 2 steps into a temporary copy,
# then publish segment2 to remote with a Publisher whose receipt_dir is separate
# (so result receipt directory remains at K=1). This models crash after push.
work_ahead = fxr4['base'] / 'ahead_build'
shutil.copytree(fxr4['local'], work_ahead / 'late_local')
# use a dummy progress: build from fixture local using archive operations? Easier:
# create second Publisher and replay steps 5..6 by leveraging a copy of runner local.
# Instead copy initial fixture into a separate complete fixture and publish segment2
# from its existing receipts? We need the same branch/remote; build segment2 directly
# by letting a Publisher with receipt_dir=None publish after we populate local.
# Populate local segment2 via archive check_unit + close using replay from prefix world.
shutil.copytree(fxr4['local'], fxr4['base'] / 'copy_local_before')
# Use runner's own machinery? Simple manual archive extension of local only:
# (cold prefix is enough; Publisher reads local payload bytes and restores cold.)
# Build local segment2 from units 5..6 matching prefix world.
def extend_local_one(fxr, nseg_start, count_before, end_count):
    from uh2_lifecycle_observer import Lifecycle
    # local already contains prefix; audit to get w/head
    audit = arc.audit(fxr['local'], ROOT_H, count_before, fxr4['last_receipt']['head'])
    cp = arc.raw(arc.read(arc.segpath(fxr['local'], 1) / arc.name('boundary', count_before)))
    w = arc.uh.restore_uh2(cp)
    tracker = Lifecycle('AHEAD_BUILD', w.base.rows)
    head = audit['head']
    # create new segment dir (use frozen persistence for setup; this only creates
    # a synthetic unpublished segment in a disposable fixture)
    d = arc.segpath(fxr['local'], nseg_start); arc.mkdir(d)
    first = sha(w.checkpoint()); entries = {}
    for i in range(count_before + 1, end_count + 1):
        assert arc.decode(UNITS[i - 1]['attempt'])['before'] == w.digest()
        after = arc.uh.restore_uh2(arc.raw(UNITS[i - 1]['boundary']))
        event = arc.decode(arc.raw(UNITS[i - 1]['event']))
        event_raw = arc.canon(event); boundary_raw = after.checkpoint()
        ab = arc.canon(dict(before=w.digest(), before_checkpoint_sha256=sha(w.checkpoint()), state='ABOUT_TO_CALL_NO_RETRY', step=i))
        event_file = gzip.compress(event_raw, compresslevel=6, mtime=0)
        boundary_file = gzip.compress(boundary_raw, compresslevel=6, mtime=0)
        verified = arc.canon(dict(checkpoint_sha256=sha(boundary_raw), event_sha256=sha(event_raw), step=i, world_digest=after.digest()))
        unit = {'attempt': ab, 'event': event_file, 'boundary': boundary_file, 'verified': verified}
        arc.persist(d / arc.name('attempt', i), ab)
        arc.persist(d / arc.name('event', i), event_file)
        arc.persist(d / arc.name('boundary', i), boundary_file)
        aw, _ = arc.check_unit(w, i, unit, tracker)
        assert aw.checkpoint() == after.checkpoint()
        arc.persist(d / arc.name('verified', i), verified)
        for k in arc.KINDS: entries[arc.name(k, i)] = arc.info(unit[k], k)
        w = after
    image = arc.close_image(nseg_start, count_before + 1, end_count, head, ROOT_H, first, sha(w.checkpoint()), entries)
    cb = arc.canon(image); arc.persist(d / 'CLOSE.json', cb)
    return arc.sha(cb)
# Use fast context to emulate runner writes but setup failure okay; write local seg2.
with r.fast_archive_context(arc), redirect_stdout(io.StringIO()):
    # storage not needed for this small disposable fixture build
    extend_local_one(fxr4, 2, 4, 6)
# Attach a Publisher at prefix K=1, then publish segment2 without a receipt
# directory so only the remote branch advances (modeling crash before receipt).
st_ahead = r.RunStorage()
pp_ahead = pub.Publisher(fxr4['url'], fxr4['branch'], fxr4['last_receipt']['published'],
                         fxr4['base'] / 'ahead_scratch', st_ahead, ROOT_H, 4, fxr4['runid'],
                         receipt_dir=fxr4['receipts'], resume_mode=True)
close1 = json.loads((fxr4['local'] / 'segment_00001' / 'CLOSE.json').read_bytes())
receipt1_raw = (fxr4['receipts'] / 'segment_00001.json').read_bytes()
pp_ahead.attach_resume(
    fxr4['local'], fxr4['last_receipt']['published'], 1, 4, fxr4['last_receipt']['head'],
    close1['after_checkpoint_sha256'], fxr4['last_receipt']['previous_published_commit'],
    sha(receipt1_raw), fxr4['last_receipt'])
pp_ahead.receipt_dir = None
with r.fast_archive_context(arc), st_ahead.archive_writes(arc):
    pp_ahead.publish(fxr4['local'], fxr4['cold'], 2, arc, st_ahead)
tip_ahead = git(fxr4['bare'], 'rev-parse', 'refs/heads/' + fxr4['branch'])
st_ahead_obj = json.loads(git(fxr4['bare'], 'show', tip_ahead + ':' + pub.STATE))
assert st_ahead_obj['phase'] == 'PUBLISHED' and st_ahead_obj['seq'] == 2
# Now local receipt dir still has segment_00001 only; remote ahead by PUBLISHED seg2.
assert len(list(fxr4['receipts'].iterdir())) == 1
# Reset local/cold segment2? real crash happened after remote publish; local has seg2.
# Run resume; expect refusal before quarantine (not silently accept or mutate).
calls_ahead = []
try:
    with runner_env(fxr4):
        factory_a, pubs_a = resume_factory(fxr4)
        # factory expects expected rlast published; attach_resume verify_resume_history
        # should fail because remote HEAD != receipt published.
        try:
            with redirect_stdout(io.StringIO()):
                r.run_authorized(fxr4['args'], step_fn=replay_step(calls_ahead),
                                 publisher_factory=factory_a, production=False, resume=True)
            raise AssertionError('resume accepted remote PUBLISHED ahead of receipt')
        except SystemExit as exc:
            assert exc.code == 2
finally:
    pass
resr4 = json.loads(fxr4['result'].read_bytes())
assert resr4['state'] == 'FAILED' and calls_ahead == []
assert 'history HEAD mismatch' in resr4.get('error', '')
assert not Path(fxr4['result']).with_name(fxr4['result'].name + '.RESUME_QUARANTINE').exists()
assert git(fxr4['bare'], 'rev-parse', 'refs/heads/' + fxr4['branch']) == tip_ahead
# local and cold seg2 unchanged/not quarantined
assert (fxr4['local'] / 'segment_00002').is_dir() and (fxr4['cold'] / 'segment_00002').is_dir()
ok('remote_published_ahead_of_receipt_refused',
   error=resr4['error'][:160], remote_tip=tip_ahead, calls=calls_ahead,
   quarantine_absent=True)

# ---------------------------------------------------------------------------
# 5. Publisher STAGED/PUBLISHED proof and adversarial final-tree corruption.
# ---------------------------------------------------------------------------
def make_pub_fixture(tag, size=2, steps=2):
    b = WORK / tag; b.mkdir(parents=True)
    runid = 'fixture-v18-pub-' + tag
    branch = 'test/uh2-i08-v18pub-' + tag
    bare = b / 'bare.git'; bare.mkdir(); git(bare, 'init', '--bare', '-q')
    for k, v in (('uploadpack.allowFilter', 'true'), ('uploadpack.allowAnySHA1InWant', 'true'),
                 ('receive.unpackLimit', '1000000')):
        git(bare, 'config', k, v)
    url = bare.as_uri()
    ident = arc.canon(dict(schema=arc.SCHEMA, root_sha256=ROOT_H, root_gzip_sha256=sha(RZ), segment_size=size))
    seed = b / 'seed'; seed.mkdir(); git(seed, 'init', '-q')
    git(seed, 'config', 'user.name', 'fixture'); git(seed, 'config', 'user.email', 'fixture@invalid')
    (seed / 'data').mkdir()
    (seed / 'data/STATE.json').write_bytes(arc.canon(dict(schema=pub.SCHEMA, run_id=runid, root=ROOT_H,
                                                          phase='UNARMED', seq=0, count=0, head=sha(ident))))
    git(seed, 'add', '.'); git(seed, 'commit', '-qm', 'fixture'); expected = git(seed, 'rev-parse', 'HEAD')
    git(seed, 'remote', 'add', 'origin', url); git(seed, 'push', '-q', 'origin', 'HEAD:refs/heads/' + branch)
    local = b / 'local'; cold = b / 'cold'; st = r.RunStorage()
    with r.fast_archive_context(arc), st.archive_writes(arc):
        arc.ingest(local, RZ, ROOT_H, UNITS[:steps], size)
        arc.begin(cold, RZ, ROOT_H, size)
    p = pub.Publisher(url, branch, expected, b / 'scratch', st, ROOT_H, size, runid,
                      receipt_dir=b / 'receipts')
    return dict(base=b, bare=bare, url=url, branch=branch, runid=runid, expected=expected,
                local=local, cold=cold, st=st, p=p, size=size, steps=steps)

# 5a. v18 positive proof: writer, STAGED cold, and final PUBLISHED cold clones
#     are independent full segment readbacks; final cold clone contains STATE
#     and every segment payload file/blob, and _verify_tree verifies it against
#     STAGED cold objects and local originals before receipt/state advancement.
pf = make_pub_fixture('pub_positive')
p = pf['p']
calls = dict(fresh=[], verify=[])
orig_fresh = p.fresh; orig_verify = p._verify_tree
final_clone_info = {}
def fresh_spy(d, expected, seg):
    calls['fresh'].append((Path(d).name, expected, seg))
    val = orig_fresh(d, expected, seg)
    if Path(d).name == 'final':
        # inspect final full cold clone contents/object database before cleanup
        d = Path(d)
        files = sorted(str(q.relative_to(d)) for q in d.rglob('*') if q.is_file() and '.git' not in q.parts)
        obj_list = subprocess.run(['git', '-C', str(d), 'cat-file', '--batch-check=%(objectname)', '--batch-all-objects'],
                                  capture_output=True, text=True)
        present = set()
        if obj_list.returncode == 0:
            present = {line.strip() for line in obj_list.stdout.splitlines() if line.strip()}
        final_clone_info.update(files=files, present_objects=sorted(present),
                                state_present=('data/STATE.json' in files),
                                seg_payload_present=any(x.startswith('data/segment_') for x in files),
                                expected=expected)
    return val
def verify_spy(root, seg, m, mb, mh, local, cold, cb, ns, state_expected=None, staged_pkt=None):
    calls['verify'].append(dict(root=Path(root).name,
                                state_phase=(state_expected or {}).get('phase'),
                                has_staged_pkt=staged_pkt is not None))
    return orig_verify(root, seg, m, mb, mh, local, cold, cb, ns,
                       state_expected=state_expected, staged_pkt=staged_pkt)
p.fresh = fresh_spy; p._verify_tree = verify_spy
restored = p.publish(pf['local'], pf['cold'], 1, arc, pf['st'])
assert restored > 0 and not p.failed
rec = json.loads((pf['base'] / 'receipts' / 'segment_00001.json').read_bytes())
staged, pubc = rec['staged'], rec['published']
assert [x[0] for x in calls['fresh']] == ['writer', 'cold', 'final']
assert calls['fresh'][-1][1] == pubc
# final full cold verification invoked on FINAL tree with PUBLISHED state and staged package.
assert calls['verify'][-1] == dict(root='final', state_phase='PUBLISHED', has_staged_pkt=True)
assert any(x == dict(root='writer', state_phase='STAGED', has_staged_pkt=True) for x in calls['verify'])
assert sum(x['root'] == 'writer' for x in calls['verify']) >= 2
# compute payload blob oids and all segment paths from STAGED tree
payload_oids = set()
lsraw = subprocess.run(['git', '-C', str(pf['bare']), 'ls-tree', '-r', '-z', staged, '--', 'data/segment_00001/objects'],
                       capture_output=True, check=True).stdout
for rec in lsraw.split(b'\0'):
    if rec:
        meta, _path = rec.split(b'\t', 1)
        payload_oids.add(meta.split()[2].decode())
assert payload_oids, 'no payload objects in staged tree'
seg_paths = set(subprocess.run(['git', '-C', str(pf['bare']), 'ls-tree', '-r', '-z', '--name-only',
                                staged, '--', 'data/segment_00001'], capture_output=True, check=True).stdout.decode().split('\0')) - {''}
assert seg_paths, 'no segment payload tree paths in staged tree'
assert payload_oids <= set(final_clone_info['present_objects']), 'final cold clone missing payload blobs'
assert seg_paths <= set(final_clone_info['files']), (sorted(seg_paths - set(final_clone_info['files'])))
assert final_clone_info['state_present'] and final_clone_info['seg_payload_present']
assert final_clone_info['expected'] == pubc
state_oid = git(pf['bare'], 'rev-parse', pubc + ':data/STATE.json')
assert state_oid in set(final_clone_info['present_objects']), (state_oid, final_clone_info['present_objects'])
assert git(pf['bare'], 'rev-parse', pubc + '^') == staged
assert git(pf['bare'], 'diff', '--name-only', staged, pubc).splitlines() == [pub.STATE]
assert git(pf['bare'], 'rev-parse', staged + ':data/segment_00001') == git(pf['bare'], 'rev-parse', pubc + ':data/segment_00001')
assert git(pf['bare'], 'rev-parse', staged + ':data/STATE.json') != git(pf['bare'], 'rev-parse', pubc + ':data/STATE.json')
st_pub = json.loads(git(pf['bare'], 'show', pubc + ':' + pub.STATE))
assert st_pub['phase'] == 'PUBLISHED' and st_pub['seq'] == 1 and st_pub['count'] == 2
assert snapshot_tree(pf['local']) == snapshot_tree(pf['cold'])
assert not (pf['base'] / 'scratch' / 'segment_00001').exists()
# final chain readback agreement
term = p.verify_terminal(pf['local'], 1)
assert term['terminal_complete'] is True and term['chain_valid'] is True
ok('publisher_positive_full_published_cold_proof',
   fresh_calls=[x[0] for x in calls['fresh']], verify_calls=calls['verify'],
   final_files=len(final_clone_info['files']),
   payload_blobs_in_final=len(payload_oids & set(final_clone_info['present_objects'])),
   final_has_state=final_clone_info['state_present'],
   final_has_segment_payload=final_clone_info['seg_payload_present'],
   staged_tree_equals_published=True, diff=[pub.STATE])

# 5b. Corrupt writer payload just before PUBLISHED transition -> must reject before push.
pf2 = make_pub_fixture('pub_corrupt_writer_prepublished')
p2 = pf2['p']; orig_t2 = p2.transition; inj2 = {}
def trans_corrupt_writer(state, extra, label):
    if state.get('phase') == 'PUBLISHED':
        target = next(iter(sorted((p2.writer / 'data/segment_00001/objects').iterdir())))
        raw = target.read_bytes(); target.write_bytes(bytes([raw[0] ^ 1]) + raw[1:])
        inj2.update(path=str(target), original_sha=sha(raw), changed_sha=sha(target.read_bytes()))
    return orig_t2(state, extra, label)
p2.transition = trans_corrupt_writer
try:
    p2.publish(pf2['local'], pf2['cold'], 1, arc, pf2['st'])
    raise AssertionError('writer corruption accepted')
except RuntimeError as exc:
    err2 = str(exc)
assert 'writer not clean' in err2 or 'tree object hash' in err2 or 'tree bytes' in err2, err2
tip2 = git(pf2['bare'], 'rev-parse', 'refs/heads/' + pf2['branch'])
state2 = json.loads(git(pf2['bare'], 'show', tip2 + ':' + pub.STATE))
assert state2['phase'] == 'STAGED' and p2.failed and not (pf2['base'] / 'receipts').exists()
assert not (pf2['base'] / 'receipts' / 'segment_00001.json').exists()
ok('publisher_writer_corruption_before_published_rejected',
   error=err2[:140], remote_phase=state2['phase'], injected=bool(inj2))

# 5c. v17 counterexample 1: replace a remote payload loose blob AFTER the
#     PUBLISHED transition push, before final verification. v18 must independently
#     cold-clone PUBLISHED, download the payload and reject; no receipt, no
#     terminal_complete, and no publisher seq/count progress.
pf3 = make_pub_fixture('pub_corrupt_remote_postpush')
p3 = pf3['p']; orig_t3 = p3.transition; inj3 = {}
def corrupt_remote_blob():
    tip = git(pf3['bare'], 'rev-parse', 'refs/heads/' + pf3['branch'])
    state = json.loads(git(pf3['bare'], 'show', tip + ':' + pub.STATE))
    # locate one payload object blob in the final published tree
    outs = subprocess.run(['git', '-C', str(pf3['bare']), 'ls-tree', '-r', '-z', tip, '--',
                           'data/segment_00001/objects'], capture_output=True, check=True).stdout
    rec = outs.split(b'\0')[0]
    meta, path_b = rec.split(b'\t', 1)
    oid = meta.split()[2].decode(); path = path_b.decode()
    loose = pf3['bare'] / 'objects' / oid[:2] / oid[2:]
    assert loose.is_file(), 'expected loose blob for fixture: ' + str(loose)
    raw = loose.read_bytes()
    # replace with a valid compressed Git blob of different content, at same path
    bad_content = b'CORRUPTED_REMOTE_PAYLOAD'
    bad_obj = b'blob ' + str(len(bad_content)).encode() + b'\0' + bad_content
    bad = zlib.compress(bad_obj)
    loose.write_bytes(bad)
    inj3.update(oid=oid, path=path, loose=str(loose), original_sha=sha(raw),
                corrupt_sha=sha(bad), original_len=len(raw), corrupt_len=len(bad))
def trans_corrupt_remote(state, extra, label):
    target = orig_t3(state, extra, label)
    if state.get('phase') == 'PUBLISHED':
        corrupt_remote_blob()
    return target
p3.transition = trans_corrupt_remote
accepted3 = False
err3 = None
try:
    p3.publish(pf3['local'], pf3['cold'], 1, arc, pf3['st'])
    accepted3 = True
except Exception as exc:
    err3 = type(exc).__name__ + ': ' + str(exc)
assert inj3, 'remote corruption hook did not run'
assert not accepted3, 'v18 accepted post-push remote payload corruption: ' + str(err3)
assert p3.failed is True
assert p3.seq == 0 and p3.count == 0 and p3.receipts == []
assert not (pf3['base'] / 'receipts' / 'segment_00001.json').exists()
# verify the remote object is actually corrupt with respect to its Git object id:
raw_bad = (pf3['bare'] / 'objects' / inj3['oid'][:2] / inj3['oid'][2:]).read_bytes()
z = zlib.decompress(raw_bad)
body = z.split(b'\0', 1)[1]
actual_oid = hashlib.sha1(b'blob ' + str(len(body)).encode() + b'\0' + body).hexdigest()
assert actual_oid != inj3['oid']
tip3 = git(pf3['bare'], 'rev-parse', 'refs/heads/' + pf3['branch'])
state3 = json.loads(git(pf3['bare'], 'show', tip3 + ':' + pub.STATE))
term3 = p3.verify_terminal(pf3['local'], 1)
assert term3['terminal_complete'] is False and term3['complete'] is False
fsck3 = subprocess.run(['git', '-C', str(pf3['bare']), 'fsck', '--full', '--strict'], capture_output=True)
ok('remote_postpublished_payload_corruption_rejected',
   accepted=accepted3, rejected=True, error=err3, injected=inj3,
   actual_object_sha1=actual_oid, expected_object_id=inj3['oid'],
   publisher_failed=p3.failed, publisher_seq=p3.seq, publisher_count=p3.count,
   receipt_written=False, terminal_complete=term3['terminal_complete'],
   remote_phase=state3['phase'], remote_tip=tip3, fsck_rc=fsck3.returncode)

# 5d. v17 counterexample 2: replace a remote payload loose blob BEFORE the
#     PUBLISHED transition push (after STAGED cold verification). v18 must reject
#     at final PUBLISHED full cold verification; no receipt/terminal_complete or
#     publisher seq/count progress.
pf4 = make_pub_fixture('pub_corrupt_remote_prepublished')
p4 = pf4['p']; orig_t4 = p4.transition; inj4 = {}
def trans_corrupt_remote_pre(state, extra, label):
    if state.get('phase') == 'PUBLISHED':
        tip = git(pf4['bare'], 'rev-parse', 'refs/heads/' + pf4['branch'])
        outs = subprocess.run(['git', '-C', str(pf4['bare']), 'ls-tree', '-r', '-z', tip, '--',
                               'data/segment_00001/objects'], capture_output=True, check=True).stdout
        rec = outs.split(b'\0')[0]
        meta, path_b = rec.split(b'\t', 1)
        oid = meta.split()[2].decode(); path = path_b.decode()
        loose = pf4['bare'] / 'objects' / oid[:2] / oid[2:]
        raw = loose.read_bytes()
        bad_content = b'CORRUPTED_PREPUBLISH'
        bad = zlib.compress(b'blob ' + str(len(bad_content)).encode() + b'\0' + bad_content)
        loose.write_bytes(bad)
        inj4.update(oid=oid, path=path, loose=str(loose), original_sha=sha(raw), corrupt_sha=sha(bad))
    return orig_t4(state, extra, label)
p4.transition = trans_corrupt_remote_pre
accepted4 = False; err4 = None
try:
    p4.publish(pf4['local'], pf4['cold'], 1, arc, pf4['st'])
    accepted4 = True
except Exception as exc:
    err4 = type(exc).__name__ + ': ' + str(exc)
assert inj4
assert not accepted4, 'v18 accepted pre-push remote payload corruption: ' + str(err4)
assert p4.failed is True
assert p4.seq == 0 and p4.count == 0 and p4.receipts == []
assert not (pf4['base'] / 'receipts' / 'segment_00001.json').exists()
tip4 = git(pf4['bare'], 'rev-parse', 'refs/heads/' + pf4['branch'])
state4 = json.loads(git(pf4['bare'], 'show', tip4 + ':' + pub.STATE))
term4 = p4.verify_terminal(pf4['local'], 1)
assert term4['terminal_complete'] is False and term4['complete'] is False
fsck4 = subprocess.run(['git', '-C', str(pf4['bare']), 'fsck', '--full', '--strict'], capture_output=True)
ok('remote_prepublished_payload_corruption_rejected',
   accepted=accepted4, rejected=True, error=err4, injected=inj4,
   publisher_failed=p4.failed, publisher_seq=p4.seq, publisher_count=p4.count,
   receipt_written=False, terminal_complete=term4['terminal_complete'],
   remote_phase=state4['phase'], remote_tip=tip4, fsck_rc=fsck4.returncode)

# 5e. CAS: remote branch moved after STAGED before PUBLISHED -> reject without receipt.
pf5 = make_pub_fixture('pub_remote_tip_race')
p5 = pf5['p']; orig_t5 = p5.transition; race5 = {}
def trans_race(state, extra, label):
    if state.get('phase') == 'PUBLISHED':
        # Create an unrelated commit on branch from initial seed via a temp clone/worktree
        tmp = pf5['base'] / 'race_work'; tmp.mkdir()
        git(tmp, 'init', '-q'); git(tmp, 'config', 'user.name', 'fixture'); git(tmp, 'config', 'user.email', 'fixture@invalid')
        git(tmp, 'remote', 'add', 'origin', pf5['url'])
        git(tmp, 'fetch', '--depth=1', 'origin', pf5['branch'])
        # create a commit based on current tail (non-descendant? use initial expected)
        # easiest: force-update branch to an orphan commit via commit-tree.
        blob = subprocess.run(['git', '-C', str(tmp), 'hash-object', '-w', '--stdin'], input=b'race', capture_output=True, check=True).stdout.decode().strip()
        tree = subprocess.run(['git', '-C', str(tmp), 'mktree'], input=('100644 blob %s\trace.txt\n' % blob).encode(), capture_output=True, check=True).stdout.decode().strip()
        c = subprocess.run(['git', '-C', str(tmp), 'commit-tree', tree, '-m', 'race'], capture_output=True, check=True, env=dict(os.environ, GIT_AUTHOR_NAME='fixture', GIT_AUTHOR_EMAIL='fixture@invalid', GIT_COMMITTER_NAME='fixture', GIT_COMMITTER_EMAIL='fixture@invalid')).stdout.decode().strip()
        # push --force to a file:// bare fixture branch (test-only)
        subprocess.run(['git', '-C', str(tmp), 'push', '--force', 'origin', c + ':refs/heads/' + pf5['branch']], capture_output=True, check=True)
        race5.update(new_tip=c)
    return orig_t5(state, extra, label)
p5.transition = trans_race
err5 = None
try:
    p5.publish(pf5['local'], pf5['cold'], 1, arc, pf5['st'])
    raise AssertionError('remote tip race accepted')
except RuntimeError as exc:
    err5 = str(exc)
assert race5 and 'stale remote head' in err5
assert git(pf5['bare'], 'rev-parse', 'refs/heads/' + pf5['branch']) == race5['new_tip']
assert not (pf5['base'] / 'receipts' / 'segment_00001.json').exists()
ok('remote_tip_race_after_staged_rejected', error=err5, new_tip=race5['new_tip'], receipt_absent=True)

# ---------------------------------------------------------------------------
# 6. Old evidence preservation + real claim/ref noncreation.
# ---------------------------------------------------------------------------
assert not os.path.lexists(REAL_GLOBAL), 'real v18 global claim created!'
assert (hashlib.sha256(OLD_V12_CLAIM.read_bytes()).hexdigest() if OLD_V12_CLAIM.exists() else None) == OLD_V12_SHA_BEFORE
assert (hashlib.sha256(OLD_V16_CLAIM.read_bytes()).hexdigest() if OLD_V16_CLAIM.exists() else None) == OLD_V16_SHA_BEFORE
ok('old_claims_untouched_and_real_v18_claim_absent',
   v18_claim_absent=not os.path.lexists(REAL_GLOBAL),
   old_v12_sha=OLD_V12_SHA_BEFORE, old_v16_sha=OLD_V16_SHA_BEFORE)

sys.setprofile(None)
assert not forbidden, forbidden
out = dict(schema='D_UH2_V18_TARGETED_INDEPENDENT_TESTS_1',
           reviewed_commit='650ebd5d8682bf3f1a8236ba91ce25fa1e1301b9',
           reviewed_hashes=EXPECTED,
           native_calls=len(forbidden), guard_u1r_calls=guard_seen,
           real_global_claim_created=os.path.lexists(REAL_GLOBAL),
           production_ref_created=False, real_remote_contact=False,
           results=results)
print(json.dumps(out, sort_keys=True, indent=2))
