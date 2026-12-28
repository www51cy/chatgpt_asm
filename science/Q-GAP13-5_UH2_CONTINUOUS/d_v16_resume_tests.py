#!/usr/bin/env python3
"""Independent D audit tests for UH2 v16 exact commit acaf8978.

Zero native calls. file:// disposable Git repos only. No real claim,
no production ref, no real D/user credential, no real GitHub contact.
Tests resume semantics, quarantine, claims, remote PUBLISHED checks,
v14 remote history verification attacks, pre-quarantine validation,
identity mismatch, repeated interruption, and the 536-segment terminal check.
"""
import gzip, hashlib, io, json, os, shutil, subprocess, sys, tempfile, threading, types
from contextlib import contextmanager, redirect_stdout
from pathlib import Path

BASE = Path('/root/uh2_v16_isolated')
CODE = BASE / 'science/Q-GAP13-5_UH2_CONTINUOUS'
WORK = Path('/root/d_v16_audit/work/resume')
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
# Audit semantic tests only: neutralize fsync in the test process to avoid shared-
# volume jbd2 stalls. Fixture durability is not under test; no runner source file changed.
_real_fsync = os.fsync
os.fsync = lambda fd: None

import uh2_origin200_long_runner as r
import uh2_segment_archive as arc
import uh2_i08_segment_publication as pub
from uh2_i08_segment_publication import Publisher, SCHEMA, STATE
from verify_uh2_segment_archive import read_source

EXPECTED = {
    'uh2_origin200_long_runner.py': '552693b1289a24f2d2d5a32013902e302cfbac67c14eb3d2057df4415f213eae',
    'uh2_i08_segment_publication.py': '012c1e2578d1e6f610177091a0dbf2a766531af18c488c14810ae8324811ffbf',
    'verify_uh2_origin200_long_runner.py': '1576f7ea12f7e9710344f81983a042829e34a1620379ebe4d84b8399fada3e3f',
}
for name, expected in EXPECTED.items():
    got = hashlib.sha256((CODE / name).read_bytes()).hexdigest()
    assert got == expected, (name, got, expected)
assert hashlib.sha256(Path('/root/chatgpt_asm/science/Q-GAP13-5_UH2_CONTINUOUS/uh2_origin200_long_runner.py').read_bytes()).hexdigest() == EXPECTED['uh2_origin200_long_runner.py']
assert hashlib.sha256(Path('/root/chatgpt_asm/science/Q-GAP13-5_UH2_CONTINUOUS/uh2_i08_segment_publication.py').read_bytes()).hexdigest() == EXPECTED['uh2_i08_segment_publication.py']
assert not os.path.lexists(r.GLOBAL_CLAIM_PATH), 'real v13-v16 global claim already exists'
REAL_GLOBAL = r.GLOBAL_CLAIM_PATH
REAL_RUNNER_SHA = hashlib.sha256(Path(r.__file__).read_bytes()).hexdigest()

RZ, UNITS = read_source()
ROOT = arc.sha(arc.raw(RZ))
RUNNER_SHA = REAL_RUNNER_SHA


def sha(b):
    return hashlib.sha256(b).hexdigest()


def canon(x):
    return arc.canon(x)


def git(cwd, *args, raw=False, timeout=120, check=True):
    env = dict(os.environ, GIT_TERMINAL_PROMPT='0', GIT_ALLOW_PROTOCOL='file')
    p = subprocess.run(['git', '-c', 'gc.auto=0', '-C', str(cwd), *args],
                       capture_output=True, timeout=timeout, env=env)
    if check and p.returncode:
        raise RuntimeError(str(args[:3]) + ': ' + p.stderr.decode(errors='replace')[:800])
    return (p.returncode, p.stdout if raw else p.stdout.decode().strip())


def remote_tip(fx):
    return git(fx['bare'], 'rev-parse', fx['ref'])[1]


def remote_count(fx):
    return int(git(fx['bare'], 'rev-list', '--count', fx['ref'])[1])


def snapshot_tree(base, include=None):
    base = Path(base)
    out = {}
    if not base.exists():
        return out
    for p in sorted(base.rglob('*')):
        if p.is_file() or p.is_symlink():
            out[str(p.relative_to(base))] = sha(p.read_bytes()) if p.is_file() and not p.is_symlink() else 'symlink'
    return out


def _build_fixture_uncached(tag, K=1, size=4, budget=10, partial_local=True, partial_remote=True,
                  claims=False, extra_claim_mutation=None):
    base = Path(tempfile.mkdtemp(prefix='v13-' + tag + '-', dir=WORK))
    bare = base / 'bare.git'
    bare.mkdir()
    git(bare, 'init', '--bare', '-q')
    git(bare, 'config', 'uploadpack.allowFilter', 'true')
    git(bare, 'config', 'uploadpack.allowAnySHA1InWant', 'true')
    seed = base / 'seed'
    seed.mkdir()
    git(seed, 'init', '-q')
    git(seed, 'config', 'user.name', 'D v13 fixture only')
    git(seed, 'config', 'user.email', 'fixture@example.invalid')
    runid = 'fixture-v13-' + tag
    ident = canon(dict(schema=arc.SCHEMA, root_sha256=ROOT, root_gzip_sha256=sha(RZ), segment_size=size))
    (seed / 'data').mkdir()
    (seed / STATE).write_bytes(canon(dict(schema=SCHEMA, run_id=runid, root=ROOT,
                                          phase='UNARMED', seq=0, count=0, head=sha(ident))))
    git(seed, 'add', '.')
    git(seed, 'commit', '-qm', 'D v13 fixture')
    expected = git(seed, 'rev-parse', 'HEAD')[1]
    branch = 'test/uh2-i08-' + tag
    ref = 'refs/heads/' + branch
    git(seed, 'remote', 'add', 'origin', bare.as_uri())
    git(seed, 'push', '-q', 'origin', 'HEAD:' + ref)
    local, cold = base / 'archive', base / 'cold_archive'
    result = base / 'result.json'
    receipts = base / 'result.json.SEGMENT_RECEIPTS'
    alloc = r.RunStorage()
    with alloc.archive_writes(arc):
        arc.ingest(local, RZ, ROOT, UNITS[:K * size], size)
        arc.begin(cold, RZ, ROOT, size)
    p = Publisher(bare.as_uri(), branch, expected, base / 'initial_scratch', alloc, ROOT, size, runid,
                  receipt_dir=receipts)
    for n in range(1, K + 1):
        p.publish(local, cold, n, arc, alloc)
    last_receipt_bytes = (receipts / f'segment_{K:05d}.json').read_bytes()
    last_receipt = json.loads(last_receipt_bytes)
    if partial_local:
        d = local / f'segment_{K+1:05d}'
        d.mkdir()
        (d / 'partial_tail.bin').write_bytes(b'LOCAL-UNPUBLISHED-' + tag.encode())
        (d / '.event_00005.json.gz.partial').write_bytes(b'local-partial-bytes')
        (d / 'attempt_00005.json').write_bytes(b'{"local":"unpublished"}')
    if partial_remote:
        d = cold / f'segment_{K+1:05d}'
        d.mkdir()
        (d / 'partial_tail.bin').write_bytes(b'COLD-UNPUBLISHED-' + tag.encode())
        (d / '.event_00005.json.gz.partial').write_bytes(b'cold-partial-bytes')
    root_gz_path = base / 'root.gz'
    root_gz_path.write_bytes(RZ)
    global_claim = base / 'global_claim.json'
    claim_l = base / 'claim_local.json'
    claim_r = base / 'claim_remote.json'
    args = types.SimpleNamespace(
        d_admission_file='not-real-D', user_authorization_file='not-real-U',
        d_admission_commit='not-real-D-commit', user_authorization_commit='not-real-U-commit',
        host_identity='fixture-host',
        archive_root=str(local), remote_archive_root=str(cold),
        claim_file=str(claim_l), remote_claim_file=str(claim_r),
        result_file=str(result))
    paths = {k: str(Path(getattr(args, k)).resolve()) for k in r.PATH_KEYS if k != 'global_claim_file'}
    paths['global_claim_file'] = str(global_claim.resolve())
    rd = dict(run_id=runid, paths=paths)
    ru = {}
    rdsha = 'fixture-D-sha-v13'
    rusha = 'fixture-U-sha-v13'
    fx = dict(base=base, bare=bare, url=bare.as_uri(), branch=branch, ref=ref, seed=seed,
              expected=expected, local=local, cold=cold, alloc=alloc, publisher=p,
              size=size, budget=budget, K=K, result=result, receipts=receipts,
              runid=runid, root=ROOT, root_gz=root_gz_path,
              global_claim=global_claim, claim_l=claim_l, claim_r=claim_r,
              args=args, paths=paths, rd=rd, ru=ru, rdsha=rdsha, rusha=rusha,
              last_receipt=last_receipt, last_receipt_bytes=last_receipt_bytes,
              initial_head=expected, host_fallback=base / 'host_fallback.json')
    if claims:
        old = {k: getattr(r, k) for k in ('BUDGET', 'SEGMENT_SIZE', 'ROOT_SHA', 'ROOT_GZ', 'GLOBAL_CLAIM_PATH')}
        try:
            r.BUDGET = budget
            r.SEGMENT_SIZE = size
            r.ROOT_SHA = ROOT
            r.ROOT_GZ = root_gz_path
            r.GLOBAL_CLAIM_PATH = global_claim
            payload = canon(dict(r.claim_core(rd, ru, rdsha, rusha, RUNNER_SHA), timestamp_unix=1234567890)) + b'\n'
        finally:
            for k, v in old.items():
                setattr(r, k, v)
        for cp in (global_claim, claim_l, claim_r):
            r.create_claim(cp, payload)
        fx['claim_payload'] = payload
    return fx


_TEMPLATE_CACHE = {}


def build_fixture(tag, K=1, size=4, budget=10, partial_local=True, partial_remote=True,
                  claims=True, extra_claim_mutation=None):
    key = (K, size, budget, partial_local, partial_remote)
    tfx = _TEMPLATE_CACHE.get(key)
    if tfx is None:
        tfx = _build_fixture_uncached('template_K%d_size%d_b%d' % (K, size, budget),
                                      K=K, size=size, budget=budget,
                                      partial_local=partial_local, partial_remote=partial_remote,
                                      claims=False)
        _TEMPLATE_CACHE[key] = tfx
    base = Path(tempfile.mkdtemp(prefix='v13-' + tag + '-', dir=WORK))
    base.rmdir()
    shutil.copytree(tfx['base'], base, symlinks=True)
    oldbase = tfx['base']

    def reb(p):
        p = Path(p)
        return base / p.relative_to(oldbase) if p.is_relative_to(oldbase) else p

    fx = dict(tfx)
    for k in ('base', 'bare', 'seed', 'local', 'cold', 'result', 'receipts',
              'root_gz', 'global_claim', 'claim_l', 'claim_r'):
        fx[k] = reb(tfx[k])
    fx['url'] = fx['bare'].as_uri()
    fx['host_fallback'] = base / 'host_fallback.json'
    args = types.SimpleNamespace(**vars(tfx['args']))
    args.archive_root = str(fx['local'])
    args.remote_archive_root = str(fx['cold'])
    args.claim_file = str(fx['claim_l'])
    args.remote_claim_file = str(fx['claim_r'])
    args.result_file = str(fx['result'])
    fx['args'] = args
    paths = {k: str(Path(getattr(args, k)).resolve()) for k in r.PATH_KEYS if k != 'global_claim_file'}
    paths['global_claim_file'] = str(fx['global_claim'].resolve())
    fx['paths'] = paths
    fx['rd'] = dict(run_id=fx['runid'], paths=paths)
    if partial_local:
        d = fx['local'] / f'segment_{K+1:05d}'
        (d / 'partial_tail.bin').write_bytes(b'LOCAL-UNPUBLISHED-' + tag.encode())
    if partial_remote:
        d = fx['cold'] / f'segment_{K+1:05d}'
        (d / 'partial_tail.bin').write_bytes(b'COLD-UNPUBLISHED-' + tag.encode())
    if claims:
        old = {k: getattr(r, k) for k in ('BUDGET', 'SEGMENT_SIZE', 'ROOT_SHA', 'ROOT_GZ', 'GLOBAL_CLAIM_PATH')}
        try:
            r.BUDGET = budget
            r.SEGMENT_SIZE = size
            r.ROOT_SHA = ROOT
            r.ROOT_GZ = fx['root_gz']
            r.GLOBAL_CLAIM_PATH = fx['global_claim']
            payload = canon(dict(r.claim_core(fx['rd'], fx['ru'], fx['rdsha'], fx['rusha'], RUNNER_SHA),
                                 timestamp_unix=1234567890)) + b'\n'
        finally:
            for k, v in old.items():
                setattr(r, k, v)
        for cp in (fx['global_claim'], fx['claim_l'], fx['claim_r']):
            cp.write_bytes(payload)
        fx['claim_payload'] = payload
    return fx


@contextmanager
def fixture_env(fx):
    old = {k: getattr(r, k) for k in ('BUDGET', 'SEGMENT_SIZE', 'ROOT_SHA', 'ROOT_GZ', 'GLOBAL_CLAIM_PATH')}
    old_validate = r.validate_authority
    old_receipts = r.receipt_paths
    old_scope = r.validate_production_scope
    old_scratch = r.ensure_bounded_git_scratch
    try:
        r.BUDGET = fx['budget']
        r.SEGMENT_SIZE = fx['size']
        r.ROOT_SHA = fx['root']
        r.ROOT_GZ = fx['root_gz']
        r.GLOBAL_CLAIM_PATH = fx['global_claim']
        r.validate_authority = lambda *a, _fx=fx: (_fx['rd'], _fx['ru'], _fx['rdsha'], _fx['rusha'], RUNNER_SHA)
        r.receipt_paths = lambda p, _fx=fx: [p, p.with_name(p.name + '.FAILURE_FALLBACK.json'), _fx['host_fallback']]
        r.validate_production_scope = lambda *a: True
        # Unit-only stand-in for the 512 MiB tmpfs mount: never mounts fs.
        def fake_scratch(path, other_paths, size):
            fx.setdefault('scratch_calls', []).append(dict(path=str(path), size=size))
            Path(path).mkdir(mode=0o700)
            return dict(path=str(path), size_bytes=size, total_bytes=size, free_bytes=size,
                        mounted_by_runner=False, fixture_no_mount=True)
        r.ensure_bounded_git_scratch = fake_scratch
        yield
    finally:
        r.validate_authority = old_validate
        r.receipt_paths = old_receipts
        r.validate_production_scope = old_scope
        r.ensure_bounded_git_scratch = old_scratch
        for k, v in old.items():
            setattr(r, k, v)


def replay_step(start, log=None):
    def step(w):
        i = w.base.cursor + 1
        if log is not None:
            log.append((i, w.base.tick, threading.get_ident()))
        assert i == w.base.cursor + 1
        u = UNITS[i - 1]
        return arc.uh.restore_uh2(arc.raw(u['boundary'])), arc.decode(arc.raw(u['event']))
    return step


def make_resume_factory(fx, capture=None):
    created = []

    def factory(local, cold, storage):
        # Match production_factory use of the latest on-disk receipt fields.
        files = sorted(fx['receipts'].glob('segment_*.json'))
        last = json.loads(files[-1].read_bytes()) if files else fx['last_receipt']
        scratches = sorted(fx['base'].glob('result.json.PUBLISH_SCRATCH_RESUME_*'))
        scratch = scratches[-1] if scratches else fx['result'].with_name(fx['result'].name + '.PUBLISH_SCRATCH_RESUME_0001')
        p = Publisher(fx['url'], fx['branch'], last['published'], scratch / 'work',
                      storage, fx['root'], fx['size'], fx['runid'],
                      receipt_dir=fx['receipts'], resume_mode=True)
        if capture is not None:
            capture['publisher'] = p
        created.append(p)
        return p

    return factory, created


def run_resume(fx, step_fn, factory, production=False):
    out = dict(stdout='', system_exit=None, exception=None, result=None,
               failure_fallback=None, host_fallback=None, result_exists=False,
               fallback_exists=False, host_fallback_exists=False)
    with fixture_env(fx):
        try:
            buf = io.StringIO()
            with redirect_stdout(buf):
                r.run_authorized(fx['args'], step_fn=step_fn, publisher_factory=factory,
                                 production=production, resume=True)
            out['stdout'] = buf.getvalue()
            out['returned'] = True
        except SystemExit as exc:
            out['system_exit'] = str(exc.code)
        except Exception as exc:
            out['exception'] = type(exc).__name__ + ': ' + str(exc)
    out['result_exists'] = fx['result'].exists()
    out['fallback_exists'] = fx['result'].with_name(fx['result'].name + '.FAILURE_FALLBACK.json').exists()
    out['host_fallback_exists'] = fx['host_fallback'].exists()
    for key, path in (('result', fx['result']),
                      ('failure_fallback', fx['result'].with_name(fx['result'].name + '.FAILURE_FALLBACK.json')),
                      ('host_fallback', fx['host_fallback'])):
        if path.exists():
            out[key] = json.loads(path.read_bytes())
    return out


def summary_result(fx, runout):
    """Compact non-huge record of a test run."""
    res = runout['result'] or {}
    quars = sorted(str(p.relative_to(fx['base'])) for p in fx['base'].glob('result.json.RESUME_QUARANTINE/*'))
    journals = sorted(str(p.relative_to(fx['base'])) for p in fx['base'].glob('result.json.RESUME_*.json'))
    scratches = sorted(str(p.relative_to(fx['base'])) for p in fx['base'].glob('result.json.PUBLISH_SCRATCH_RESUME_*'))
    return dict(
        returned=runout.get('returned', False), system_exit=runout['system_exit'],
        exception=runout['exception'], result_exists=runout['result_exists'],
        fallback_exists=runout['fallback_exists'], host_fallback_exists=runout['host_fallback_exists'],
        state=res.get('state'), completed=res.get('completed'), attempt_count=res.get('attempt_count'),
        resumed_from_segment=res.get('resumed_from_segment'),
        resumed_from_count=res.get('resumed_from_count'),
        resume_index=res.get('resume_index'), resume_moved=res.get('resume_moved_paths'),
        resume_journal_path=res.get('resume_journal_path'),
        error=res.get('error') or runout['system_exit'],
        publication_uncertain=res.get('publication_uncertain'),
        publication_summary=(res.get('publication_summary') or {}).get('segment_count'),
        terminal=(res.get('publication_terminal') or {}).get('terminal_complete'),
        quarantine_dirs=quars, journal_files=journals, scratch_dirs=scratches,
        remote_tip=remote_tip(fx), remote_commit_count=remote_count(fx),
        receipt_count=len(list(fx['receipts'].glob('segment_*.json'))) if fx['receipts'].exists() else 0,
    )


results = {}

# ---------------------------------------------------------------------------
# 0. Happy path K=1 (single published segment prefix), full attach_resume +
#    terminal full chain; validate world/alive bytes, quarantine, journal,
#    claims, result accounting, and evidence order.
# ---------------------------------------------------------------------------
fx = build_fixture('happy1', K=1)
calls = []
cap = {}
factory, created = make_resume_factory(fx, cap)
pre_tip = remote_tip(fx)
pre_local = snapshot_tree(fx['local'])
pre_cold = snapshot_tree(fx['cold'])
pre_claims = {p.name: p.read_bytes() for p in (fx['global_claim'], fx['claim_l'], fx['claim_r'])}
rout = run_resume(fx, replay_step(4, calls), factory)
res = rout['result'] or {}
assert rout.get('returned') and res.get('state') == 'PASS_FIXTURE_REPLAY_ONLY_NOT_ADMITTED', (rout['exception'], rout['system_exit'], res.get('error'))
assert calls == [(i, i - 1, threading.get_ident()) for i in range(5, 11)], calls
assert len(created) == 1 and created[0].initialized and created[0].seq == 3 and created[0].count == 10
assert res['completed'] == 10 and res['attempt_count'] == 10 and res['executed'] is False
assert res['resumed_from_segment'] == 1 and res['resumed_from_count'] == 4 and res['resume_index'] == 1
assert res['publication_terminal']['terminal_complete'] is True
assert res['publication_terminal']['complete'] is True and res['publication_terminal']['present_count'] == 3
assert res['publication_summary']['segment_count'] == 3 and res['publication_summary']['receipt_count'] == 3
assert len(list(fx['receipts'].iterdir())) == 3
q = Path(res['resume_quarantine'])
assert (q / 'archive' / 'segment_00002' / 'partial_tail.bin').read_bytes() == b'LOCAL-UNPUBLISHED-happy1'
assert (q / 'cold_archive' / 'segment_00002' / 'partial_tail.bin').read_bytes() == b'COLD-UNPUBLISHED-happy1'
assert (q / 'archive' / 'segment_00002' / 'attempt_00005.json').read_bytes() == b'{"local":"unpublished"}'
assert (q / 'cold_archive' / 'segment_00002' / '.event_00005.json.gz.partial').read_bytes() == b'cold-partial-bytes'
assert len(res['resume_moved_paths']) == 2
assert not (fx['local'] / 'segment_00002' / 'partial_tail.bin').exists()
# New segment 2/3 created by resumed run after quarantine.
assert (fx['local'] / 'segment_00002' / 'CLOSE.json').exists() and (fx['local'] / 'segment_00003' / 'CLOSE.json').exists()
jp = Path(res['resume_journal_path'])
j = json.loads(jp.read_bytes())
assert j['schema'] == 'UH2_RESUME_JOURNAL_V1' and j['last_published_segment'] == 1
assert j['last_published_count'] == 4 and j['receipt_chain_head'] == sha(fx['last_receipt_bytes'])
assert j['run_id'] == fx['runid'] and j['moved'] == res['resume_moved_paths']
assert res['claim_global_sha256'] == res['claim_local_sha256'] == res['claim_remote_sha256'] == sha(fx['claim_payload'])
assert all(p.read_bytes() == fx['claim_payload'] for p in (fx['global_claim'], fx['claim_l'], fx['claim_r']))
assert remote_tip(fx) == res['publication_terminal']['remote_tip']
assert remote_count(fx) == 1 + 2 * 3  # initial UNARMED + 3*(STAGED,PUBLISHED)
# Seq of steps in evidence attempt files and verified step numbers is exact.
ver = [json.loads((fx['local'] / f'segment_{n:05d}' / f'verified_{i:05d}.json').read_bytes())['step']
       for n in (1, 2, 3) for i in range((n - 1) * 4 + 1, min(n * 4, 10) + 1)]
assert ver == list(range(1, 11)), ver
# Prefix payload files remained byte-identical after resume (segments 1..1 + root).
assert (fx['local'] / 'segment_00001' / 'CLOSE.json').read_bytes() == arc.read(fx['local'] / 'segment_00001' / 'CLOSE.json')
results['happy_k1_attach_and_terminal'] = summary_result(fx, rout) | dict(
    calls=calls,
    publisher_initialized=created[0].initialized, publisher_seq=created[0].seq,
    publisher_count=created[0].count, publisher_initial_head=created[0].initial_head,
    journal=dict(last_published_segment=j['last_published_segment'], last_count=j['last_published_count'],
                 chain_head_matches=(j['receipt_chain_head'] == sha(fx['last_receipt_bytes']))),
    quarantined_files_ok=True, final_verified_steps=ver,
    post_resume_segment_payload_local_bytes=res.get('segment_payload_local_bytes'),
    post_resume_segment_payload_mirror_bytes=res.get('segment_payload_mirror_bytes'),
    storage_before_receipt=res.get('storage_before_receipt'),
    old_prefix_unchanged=(pre_local.get('segment_00001/CLOSE.json') == snapshot_tree(fx['local']).get('segment_00001/CLOSE.json')),
)

# ---------------------------------------------------------------------------
# 1. Happy path K=2 (two-receipt chain prefix), replay only steps 9..10.
# ---------------------------------------------------------------------------
fx2 = build_fixture('happy2', K=2)
calls2 = []
factory2, created2 = make_resume_factory(fx2)
rout2 = run_resume(fx2, replay_step(8, calls2), factory2)
res2 = rout2['result'] or {}
assert rout2.get('returned') and res2.get('state') == 'PASS_FIXTURE_REPLAY_ONLY_NOT_ADMITTED', (rout2['exception'], rout2['system_exit'], res2.get('error'))
assert calls2[0][0] == 9 and calls2[1][0] == 10 and len(calls2) == 2
assert res2['resumed_from_segment'] == 2 and res2['resumed_from_count'] == 8
assert res2['completed'] == 10 and res2['attempt_count'] == 10
assert res2['publication_terminal']['terminal_complete'] is True and res2['publication_terminal']['present_count'] == 3
assert len(res2['resume_moved_paths']) == 2
assert created2[0].seq == 3 and created2[0].count == 10
assert json.loads((fx2['receipts'] / 'segment_00003.json').read_bytes())['previous_published_commit'] == json.loads((fx2['receipts'] / 'segment_00002.json').read_bytes())['published']
results['happy_k2_two_receipt_prefix'] = summary_result(fx2, rout2) | dict(
    calls=[c[0] for c in calls2], publisher_seq=created2[0].seq,
    quarantined_seg=(sorted(str(p.relative_to(fx2['base'])) for p in Path(res2['resume_quarantine']).rglob('*'))),
)

# ---------------------------------------------------------------------------
# Attack B1: forge/tamper first receipt previous_published_commit (K=1).
# There is no external anchor for initial_head; verify_receipt_files checks
# receipt1 against initial_head derived from receipt1 itself. Resume must
# not accept an unanchored initial_head; record actual behavior.
# ---------------------------------------------------------------------------
fx_init = build_fixture('forge_initial', K=1)
fake_init = 'f' * 40
rp = fx_init['receipts'] / 'segment_00001.json'
obj = json.loads(rp.read_bytes())
assert obj['previous_published_commit'] == fx_init['initial_head'] and obj['previous_published_commit'] != fake_init
obj['previous_published_commit'] = fake_init
rp.write_bytes(canon(obj) + b'\n')
calls_i = []
factory_i, created_i = make_resume_factory(fx_init)
rout_i = run_resume(fx_init, replay_step(4, calls_i), factory_i)
res_i = rout_i['result'] or {}
ok_i = bool(rout_i.get('returned') and res_i.get('state') == 'PASS_FIXTURE_REPLAY_ONLY_NOT_ADMITTED')
term_i = res_i.get('publication_terminal') or {}
reachable_i = git(fx_init['bare'], 'cat-file', '-e', fake_init, check=False)[0] == 0
results['attack_forge_receipt1_initial_head_k1'] = summary_result(fx_init, rout_i) | dict(
    forged_initial_head=fake_init, forged_commit_exists_in_remote=reachable_i,
    accepted_full_resume=ok_i, terminal_complete=term_i.get('terminal_complete'),
    publisher_initial_head=(created_i[0].initial_head if created_i else None),
    journal_exists=any(fx_init['base'].glob('result.json.RESUME_*.json')),
    calls=[c[0] for c in calls_i],
)

# ---------------------------------------------------------------------------
# Attack B2: forge intermediate receipt fields in K=2 (receipt1 published,
# staged, manifest, previous_published_commit) and rehash receipt2's
# previous_receipt_sha256 link. Last receipt fields remain anchored.
# ---------------------------------------------------------------------------
fx_mid = build_fixture('forge_intermediate', K=2)
r1 = fx_mid['receipts'] / 'segment_00001.json'
r2 = fx_mid['receipts'] / 'segment_00002.json'
o1 = json.loads(r1.read_bytes()); o2 = json.loads(r2.read_bytes())
fake_pub1 = 'a' * 40; fake_stage = 'b' * 40; fake_manifest = 'c' * 64; fake_prevpub = 'd' * 40
o1['previous_published_commit'] = fake_prevpub
o1['published'] = fake_pub1
o1['staged'] = fake_stage
o1['manifest_sha256'] = fake_manifest
r1.write_bytes(canon(o1) + b'\n')
o2['previous_receipt_sha256'] = sha(canon(o1) + b'\n')
o2['previous_published_commit'] = fake_pub1
r2.write_bytes(canon(o2) + b'\n')
calls_m = []
factory_m, created_m = make_resume_factory(fx_mid)
rout_m = run_resume(fx_mid, replay_step(8, calls_m), factory_m)
res_m = rout_m['result'] or {}
ok_m = bool(rout_m.get('returned') and res_m.get('state') == 'PASS_FIXTURE_REPLAY_ONLY_NOT_ADMITTED')
results['attack_forge_intermediate_receipts_k2'] = summary_result(fx_mid, rout_m) | dict(
    forged_fields=dict(previous_published_commit=fake_prevpub, published=fake_pub1,
                       staged=fake_stage, manifest_sha256=fake_manifest),
    forged_commits_exist={x: (git(fx_mid['bare'], 'cat-file', '-e', x, check=False)[0] == 0)
                          for x in (fake_prevpub, fake_pub1, fake_stage)},
    accepted_full_resume=ok_m,
    terminal_complete=(res_m.get('publication_terminal') or {}).get('terminal_complete'),
    publisher_initial_head=(created_m[0].initial_head if created_m else None),
    calls=[c[0] for c in calls_m],
)

# ---------------------------------------------------------------------------
# Attack B3: tamper last receipt staged field -> attach_resume remote state
# mismatch must reject (last fields anchored to remote PUBLISHED state).
# ---------------------------------------------------------------------------
fx_st = build_fixture('bad_last_staged', K=1)
rp = fx_st['receipts'] / 'segment_00001.json'
o = json.loads(rp.read_bytes()); o['staged'] = '9' * 40; rp.write_bytes(canon(o) + b'\n')
calls_s = []
factory_s, created_s = make_resume_factory(fx_st)
rout_s = run_resume(fx_st, replay_step(4, calls_s), factory_s)
results['attack_last_receipt_staged_tamper'] = summary_result(fx_st, rout_s) | dict(
    calls=[c[0] for c in calls_s],
    rejected=not bool(rout_s.get('returned')),
    error_hint=(rout_s['result'] or {}).get('error') or rout_s['system_exit'],
    journal_exists=any(fx_st['base'].glob('result.json.RESUME_*.json')),
    quarantined_marker=(Path((rout_s['result'] or {}).get('resume_quarantine') or '/nonexistent') / 'archive' / 'segment_00002' / 'partial_tail.bin').exists() if rout_s['result'] else None,
)

# ---------------------------------------------------------------------------
# Attack B4: remote tip moved back to earlier commit (not last PUBLISHED).
# attach_resume fresh/status must reject; no new segment published.
# ---------------------------------------------------------------------------
fx_tip = build_fixture('bad_remote_tip', K=1)
# Move branch back one commit (last STAGED, not PUBLISHED).
tip_now = remote_tip(fx_tip)
staged_prev = git(fx_tip['bare'], 'rev-parse', tip_now + '^')[1]
git(fx_tip['bare'], 'update-ref', fx_tip['ref'], staged_prev)
calls_t = []
factory_t, _ = make_resume_factory(fx_tip)
rout_t = run_resume(fx_tip, replay_step(4, calls_t), factory_t)
res_t = rout_t['result'] or {}
results['attack_remote_tip_staged_not_published'] = summary_result(fx_tip, rout_t) | dict(
    calls=[c[0] for c in calls_t],
    rejected=(res_t.get('state') == 'FAILED' or rout_t.get('system_exit')),
    error=res_t.get('error') or rout_t.get('system_exit'),
    remote_tip_is_staged=(remote_tip(fx_tip) == staged_prev),
    journal_exists=any(fx_tip['base'].glob('result.json.RESUME_*.json')),
)

# ---------------------------------------------------------------------------
# Attack B5: remote PUBLISHED commit state mismatch (seq/count/head) with
# remote tip matching last receipt published. Build a fake commit on bare
# branch whose STATE has wrong count, rewrite last receipt published to it
# and rehash chain (so resume_prefix's receipt checks pass), then expect
# attach_resume's read_state exact comparison to reject.
# ---------------------------------------------------------------------------
fx_rs = build_fixture('bad_remote_state', K=1)
# Create a fake PUBLISHED commit on a tmp branch derived from current remote tip
# STATE with count wrong; update real ref and point last receipt at it.
work = fx_rs['base'] / 'fake_state_work'
work.mkdir()
git(work, 'init', '-q'); git(work, 'config', 'user.name', 'D'); git(work, 'config', 'user.email', 'd@example.invalid')
(work / 'data').mkdir()
bad_state = dict(schema=SCHEMA, run_id=fx_rs['runid'], root=ROOT, phase='PUBLISHED',
                 seq=1, count=999, head=fx_rs['last_receipt']['head'],
                 manifest_sha256=fx_rs['last_receipt']['manifest_sha256'],
                 staged_commit=fx_rs['last_receipt']['staged'])
(work / STATE).write_bytes(canon(bad_state))
git(work, 'add', '.'); git(work, 'commit', '-qm', 'fake wrong PUBLISHED')
fake_tip = git(work, 'rev-parse', 'HEAD')[1]
git(work, 'remote', 'add', 'origin', fx_rs['bare'].as_uri())
git(work, 'push', '-q', '-f', 'origin', 'HEAD:' + fx_rs['ref'])
# Rewrite last receipt published to fake_tip (and canonical); last other fields stay.
rp = fx_rs['receipts'] / 'segment_00001.json'
o = json.loads(rp.read_bytes()); o['published'] = fake_tip; rp.write_bytes(canon(o) + b'\n')
calls_rs = []
factory_rs, _ = make_resume_factory(fx_rs)
rout_rs = run_resume(fx_rs, replay_step(4, calls_rs), factory_rs)
res_rs = rout_rs['result'] or {}
results['attack_remote_state_mismatch'] = summary_result(fx_rs, rout_rs) | dict(
    fake_tip=fake_tip, calls=[c[0] for c in calls_rs],
    rejected=(res_rs.get('state') == 'FAILED' or rout_rs.get('system_exit')),
    error=res_rs.get('error') or rout_rs.get('system_exit'),
    terminal=(res_rs.get('publication_terminal') or {}).get('terminal_complete'),
)

# ---------------------------------------------------------------------------
# Attack B6: cold/local prefix mismatch (one byte changed in cold segment 1).
# ---------------------------------------------------------------------------
fx_cm = build_fixture('cold_mismatch', K=1)
target = fx_cm['cold'] / 'segment_00001' / 'verified_00001.json'
raw = target.read_bytes(); target.write_bytes(raw + b' ')
calls_cm = []
factory_cm, _ = make_resume_factory(fx_cm)
rout_cm = run_resume(fx_cm, replay_step(4, calls_cm), factory_cm)
res_cm = rout_cm['result'] or {}
results['attack_cold_local_mismatch'] = summary_result(fx_cm, rout_cm) | dict(
    calls=[c[0] for c in calls_cm], rejected=(res_cm.get('state') == 'FAILED' or rout_cm.get('system_exit')),
    error=res_cm.get('error') or rout_cm.get('system_exit'),
    quarantined_preserved=(Path((res_cm or {}).get('resume_quarantine') or '/nonexistent') / 'archive' / 'segment_00002' / 'partial_tail.bin').exists() if res_cm else None,
    quarantine_dirs=summary_result(fx_cm, rout_cm)['quarantine_dirs'],
    result_exists=rout_cm['result_exists'],
)

# ---------------------------------------------------------------------------
# Attack B7: missing receipt / gap / message receipt corruption / extra file.
# ---------------------------------------------------------------------------
receipt_attacks = {}
for name, mutate in [
    ('missing_receipt', lambda fx: (fx['receipts'] / 'segment_00001.json').unlink()),
    ('noncanonical_last_receipt', lambda fx: (fx['receipts'] / 'segment_00001.json').write_bytes((fx['receipts'] / 'segment_00001.json').read_bytes() + b' ')),
    ('wrong_last_count', lambda fx: (lambda p: p.write_bytes(canon(dict(json.loads(p.read_bytes()), count=3)) + b'\n'))(fx['receipts'] / 'segment_00001.json')),
    ('unexpected_receipt_file', lambda fx: (fx['receipts'] / 'segment_00001.json').with_name('extra.txt').write_bytes(b'extra')),
    ('extra_segment_shape_receipt', lambda fx: (fx['receipts'] / 'segment_00002.json').write_bytes(b'{}\n')),
]:
    fx_a = build_fixture('ra_' + name, K=1)
    mutate(fx_a)
    calls_a = []
    factory_a, _ = make_resume_factory(fx_a)
    rout_a = run_resume(fx_a, replay_step(4, calls_a), factory_a)
    res_a = rout_a['result'] or {}
    receipt_attacks[name] = summary_result(fx_a, rout_a) | dict(
        calls=[c[0] for c in calls_a], rejected=not bool(rout_a.get('returned')),
        error=res_a.get('error') or rout_a.get('system_exit'),
        quarantine_marker_moved=any(Path(p['destination']).exists() for p in []) if False else None,
    )
# Gap case with K=2 fixture, delete receipt1 while receipt2 remains.
fx_gap = build_fixture('receipt_gap', K=2)
(fx_gap['receipts'] / 'segment_00001.json').unlink()
calls_g = []
factory_g, _ = make_resume_factory(fx_gap)
rout_g = run_resume(fx_gap, replay_step(8, calls_g), factory_g)
receipt_attacks['gap_missing_first_of_two'] = summary_result(fx_gap, rout_g) | dict(
    calls=[c[0] for c in calls_g], rejected=not bool(rout_g.get('returned')),
    error=(rout_g['result'] or {}).get('error') or rout_g['system_exit'],
)
# Chain-link mismatch with K=2: tamper receipt1 bytes without updating receipt2 hash.
fx_chain = build_fixture('receipt_chain_mismatch', K=2)
p1 = fx_chain['receipts'] / 'segment_00001.json'
o = json.loads(p1.read_bytes()); o['manifest_sha256'] = '#' * 64  # malformed/nonmatching
p1.write_bytes(canon(o) + b'\n')
calls_ch = []
factory_ch, _ = make_resume_factory(fx_chain)
rout_ch = run_resume(fx_chain, replay_step(8, calls_ch), factory_ch)
receipt_attacks['chain_hash_mismatch_with_quarantine_side_effect'] = summary_result(fx_chain, rout_ch) | dict(
    calls=[c[0] for c in calls_ch], rejected=not bool(rout_ch.get('returned')),
    error=(rout_ch['result'] or {}).get('error') or rout_ch['system_exit'],
    quarantine_dirs=summary_result(fx_chain, rout_ch)['quarantine_dirs'],
)
results['receipt_attacks'] = receipt_attacks

# ---------------------------------------------------------------------------
# Attack B8: claim defects and ordering: resume_prefix runs BEFORE
# verify_existing_claims, so even a missing/tampered claim mutates local/cold
# archives by quarantining >K segments before refusing. Record exact state.
# ---------------------------------------------------------------------------
claim_attacks = {}
old_v12_claim_bytes = Path('/var/tmp/uh2_origin200_global_one_shot_claim.json').read_bytes()

def mutate_claim_one(fx, which, mutation):
    p = dict(global_claim=fx['global_claim'], claim_l=fx['claim_l'], claim_r=fx['claim_r'])[which]
    raw = p.read_bytes()
    obj = json.loads(raw)
    if mutation == 'delete':
        p.unlink(); return
    if mutation == 'noncanonical':
        p.write_bytes(raw + b' '); return
    if mutation == 'timestamp_missing':
        obj.pop('timestamp_unix', None)
    elif mutation == 'timestamp_bool':
        obj['timestamp_unix'] = True
    elif mutation == 'wrong_runner':
        obj['runner_sha256'] = '0' * 64
    elif mutation == 'wrong_dsha':
        obj['d_admission_sha256'] = '1' * 64
    elif mutation == 'wrong_usha':
        obj['user_authorization_sha256'] = '2' * 64
    elif mutation == 'wrong_run_id':
        obj['run_id'] = 'different-run-id'
    elif mutation == 'wrong_root':
        obj['root_sha256'] = '3' * 64
    elif mutation == 'wrong_host':
        obj['host_identity'] = 'wrong-host'
    elif mutation == 'wrong_paths':
        obj['bound_paths'] = dict(obj['bound_paths'], archive_root='/wrong/archive')
    elif mutation == 'wrong_schema':
        obj['schema'] = 'wrong'
    elif mutation == 'wrong_state':
        obj['state'] = 'WRONG'
    elif mutation == 'one_shot_false':
        obj['one_shot_consumed'] = False
    elif mutation == 'no_retry_false':
        obj['no_retry_after_interruption'] = False
    elif mutation == 'wrong_budget':
        obj['budget_transitions'] = fx['budget'] + 1
    elif mutation == 'diff_bytes':
        obj['timestamp_unix'] = 1234567891
    else:
        raise AssertionError('unknown mutation')
    p.write_bytes(canon(obj) + b'\n')

claim_cases = [
    ('missing_global', 'global_claim', 'delete'),
    ('missing_local', 'claim_l', 'delete'),
    ('missing_remote', 'claim_r', 'delete'),
    ('bytes_differ_global', 'global_claim', 'diff_bytes'),
    ('bytes_differ_local', 'claim_l', 'diff_bytes'),
    ('noncanonical', 'claim_l', 'noncanonical'),
    ('timestamp_missing', 'claim_l', 'timestamp_missing'),
    ('timestamp_bool', 'claim_l', 'timestamp_bool'),
    ('wrong_runner', 'claim_l', 'wrong_runner'),
    ('wrong_dsha', 'claim_l', 'wrong_dsha'),
    ('wrong_usha', 'claim_l', 'wrong_usha'),
    ('wrong_run_id', 'claim_l', 'wrong_run_id'),
    ('wrong_root', 'claim_l', 'wrong_root'),
    ('wrong_host', 'claim_l', 'wrong_host'),
    ('wrong_paths', 'claim_l', 'wrong_paths'),
    ('wrong_schema', 'claim_l', 'wrong_schema'),
    ('wrong_state', 'claim_l', 'wrong_state'),
    ('one_shot_false', 'claim_l', 'one_shot_false'),
    ('no_retry_false', 'claim_l', 'no_retry_false'),
    ('wrong_budget', 'claim_l', 'wrong_budget'),
]
for tag, which, mut in claim_cases:
    fxc = build_fixture('claim_' + tag, K=1)
    before = snapshot_tree(fxc['local'])
    mutate_claim_one(fxc, which, mut)
    calls_c = []
    factory_c, _ = make_resume_factory(fxc)
    rout_c = run_resume(fxc, replay_step(4, calls_c), factory_c)
    after = snapshot_tree(fxc['local'])
    moved = (fxc['local'] / 'segment_00002').exists() is False and (fxc['base'] / 'result.json.RESUME_QUARANTINE' / 'resume_0001' / 'archive' / 'segment_00002' / 'partial_tail.bin').exists()
    claim_attacks[tag] = dict(
        rejected=not bool(rout_c.get('returned')), calls=[c[0] for c in calls_c],
        error=(rout_c['result'] or {}).get('error') or rout_c['system_exit'] or rout_c['exception'],
        system_exit=rout_c['system_exit'], exception=rout_c['exception'],
        result_exists=rout_c['result_exists'], journal_exists=any(fxc['base'].glob('result.json.RESUME_*.json')),
        local_segment2_before_exists=('segment_00002/partial_tail.bin' in before),
        local_segment2_after_exists=(fxc['local'] / 'segment_00002' / 'partial_tail.bin').exists(),
        quarantine_marker_exists=(fxc['base'] / 'result.json.RESUME_QUARANTINE' / 'resume_0001' / 'archive' / 'segment_00002' / 'partial_tail.bin').exists(),
        local_tree_changed=(before != after), calls_len=len(calls_c),
    )
# Same field mutations applied identically to all three claims, so bytes equality
# holds and field-by-field binding (runner/D/user/run_id/root/host/paths/state) is actually exercised.
field_mutations = [
    ('all_timestamp_missing', 'timestamp_missing'),
    ('all_timestamp_bool', 'timestamp_bool'),
    ('all_wrong_runner', 'wrong_runner'),
    ('all_wrong_dsha', 'wrong_dsha'),
    ('all_wrong_usha', 'wrong_usha'),
    ('all_wrong_run_id', 'wrong_run_id'),
    ('all_wrong_root', 'wrong_root'),
    ('all_wrong_host', 'wrong_host'),
    ('all_wrong_paths', 'wrong_paths'),
    ('all_wrong_schema', 'wrong_schema'),
    ('all_wrong_state', 'wrong_state'),
    ('all_one_shot_false', 'one_shot_false'),
    ('all_no_retry_false', 'no_retry_false'),
    ('all_wrong_budget', 'wrong_budget'),
]
for tag, mut in field_mutations:
    fx_all = build_fixture('claim_' + tag, K=1)
    before_all = snapshot_tree(fx_all['local'])
    for which in ('global_claim', 'claim_l', 'claim_r'):
        mutate_claim_one(fx_all, which, mut)
    calls_all = []
    factory_all, _ = make_resume_factory(fx_all)
    rout_all = run_resume(fx_all, replay_step(4, calls_all), factory_all)
    after_all = snapshot_tree(fx_all['local'])
    claim_attacks[tag] = dict(
        rejected=not bool(rout_all.get('returned')), calls=[c[0] for c in calls_all],
        error=(rout_all['result'] or {}).get('error') or rout_all['system_exit'] or rout_all['exception'],
        exception=rout_all['exception'], calls_len=len(calls_all),
        result_exists=rout_all['result_exists'], journal_exists=any(fx_all['base'].glob('result.json.RESUME_*.json')),
        local_tree_changed=(before_all != after_all),
        quarantine_marker_exists=(fx_all['base'] / 'result.json.RESUME_QUARANTINE' / 'resume_0001' / 'archive' / 'segment_00002' / 'partial_tail.bin').exists(),
    )
# Old v12 claim bytes copied read-only into a v13 fixture must be rejected.
fx_old = build_fixture('claim_old_v12', K=1)
for cp in (fx_old['global_claim'], fx_old['claim_l'], fx_old['claim_r']):
    cp.write_bytes(old_v12_claim_bytes)
before_old = snapshot_tree(fx_old['local'])
calls_o = []
factory_o, _ = make_resume_factory(fx_old)
rout_o = run_resume(fx_old, replay_step(4, calls_o), factory_o)
claim_attacks['old_v12_claim_bytes'] = dict(
    rejected=not bool(rout_o.get('returned')), calls=[c[0] for c in calls_o],
    error=(rout_o['result'] or {}).get('error') or rout_o['system_exit'] or rout_o['exception'],
    system_exit=rout_o['system_exit'], exception=rout_o['exception'],
    local_tree_changed=(before_old != snapshot_tree(fx_old['local'])),
    quarantine_marker_exists=(fx_old['base'] / 'result.json.RESUME_QUARANTINE' / 'resume_0001' / 'archive' / 'segment_00002' / 'partial_tail.bin').exists(),
    result_exists=rout_o['result_exists'], journal_exists=any(fx_old['base'].glob('result.json.RESUME_*.json')),
)
results['claim_attacks'] = claim_attacks

# ---------------------------------------------------------------------------
# Attack B9: identity segment_size mismatch accepted by resume_prefix audit.
# Build K=1 size=4 prefix, then tamper BOTH local/cold identity.json to
# segment_size=5 and rehash segment1 CLOSE previous + receipt1 head/chain.
# Resume may accept boundary and even publish new segments before final audit
# detects nonfinal short segment. Record exact behavior and remote mutations.
# ---------------------------------------------------------------------------
fx_id = build_fixture('identity_size', K=1)
new_ident = canon(dict(schema=arc.SCHEMA, root_sha256=ROOT, root_gzip_sha256=sha(RZ), segment_size=5))
new_ident_sha = sha(new_ident)
for side in (fx_id['local'], fx_id['cold']):
    (side / 'identity.json').write_bytes(new_ident)
    close_p = side / 'segment_00001' / 'CLOSE.json'
    c = json.loads(close_p.read_bytes())
    c['previous'] = new_ident_sha
    cb = canon(c)
    close_p.write_bytes(cb)
# Local and cold segment1 CLOSE are same bytes? cold copy from publish; update both same.
# Receipt1 head must equal sha(CLOSE) (same close bytes both).
new_close_sha = sha((fx_id['local'] / 'segment_00001' / 'CLOSE.json').read_bytes())
rp = fx_id['receipts'] / 'segment_00001.json'
o = json.loads(rp.read_bytes()); o['head'] = new_close_sha; rp.write_bytes(canon(o) + b'\n')
fx_id['last_receipt'] = o
fx_id['last_receipt_bytes'] = canon(o) + b'\n'
calls_id = []
factory_id, created_id = make_resume_factory(fx_id)
rout_id = run_resume(fx_id, replay_step(4, calls_id), factory_id)
res_id = rout_id['result'] or {}
results['attack_identity_segment_size_mismatch'] = summary_result(fx_id, rout_id) | dict(
    calls=[c[0] for c in calls_id], accepted_initial_boundary=bool(calls_id),
    result_error=res_id.get('error') or rout_id.get('system_exit'),
    result_state=res_id.get('state'),
    remote_after=remote_tip(fx_id), remote_commit_count_after=remote_count(fx_id),
    receipt_count_after=len(list(fx_id['receipts'].iterdir())),
    local_segment2_exists=(fx_id['local'] / 'segment_00002').exists(),
    local_segment3_exists=(fx_id['local'] / 'segment_00003').exists(),
    journal_exists=any(fx_id['base'].glob('result.json.RESUME_*.json')),
    failure_result_exists=rout_id['result_exists'],
)

# ---------------------------------------------------------------------------
# Attack B10: derived path collision not prevalidated in resume; claim_file
# equals future resume journal path. resume_prefix quarantines before refusal.
# ---------------------------------------------------------------------------
# Use standard fixture but point claim_file at result.json.RESUME_0001.json.
fx_dp = build_fixture('derived_collision', K=1)
# Rebuild claims/paths for modified claim_file isn't trivial; instead set
# result name so publish_scratch collision? Simpler: check existing quarantine
# mutation before claim refusal already covered in B8; here test overlap of
# result_file parent? We can make result_file itself inside archive? check_bound_paths
# rejects before resume. Instead test derived qdir pre-existing as symlink/file:
# create result.json.RESUME_QUARANTINE as a regular file -> resume_prefix line 718 fails.
qbase = fx_dp['result'].with_name(fx_dp['result'].name + '.RESUME_QUARANTINE')
qbase.write_bytes(b'not-a-directory')
calls_dp = []
factory_dp, _ = make_resume_factory(fx_dp)
rout_dp = run_resume(fx_dp, replay_step(4, calls_dp), factory_dp)
res_dp = rout_dp['result'] or {}
results['attack_resume_quarantine_base_file'] = summary_result(fx_dp, rout_dp) | dict(
    calls=[c[0] for c in calls_dp], error=res_dp.get('error') or rout_dp['system_exit'],
    rejected=not bool(rout_dp.get('returned')),
    local_segment2_still_exists=(fx_dp['local'] / 'segment_00002' / 'partial_tail.bin').exists(),
    quarantine_base_bytes=qbase.read_bytes(),
)

# ---------------------------------------------------------------------------
# B11: repeated resume / crash simulation: first resume raises BaseException
# (simulated process interruption) before completion, leaving partial new
# segment; second resume should increment resume_index to 0002 and finish.
# ---------------------------------------------------------------------------
fx_rr = build_fixture('resume_twice', K=1)
calls_rr1 = []
stop_at = {'n': 5}
def crash_step(w, log):
    i = w.base.cursor + 1; log.append(i)
    if i == 5:
        raise SystemExit(143)  # simulate external process termination/Kill? SystemExit avoids failure receipt
    u = UNITS[i - 1]
    return arc.uh.restore_uh2(arc.raw(u['boundary'])), arc.decode(arc.raw(u['event']))
# Need step_fn signature one arg; wrap.
def step_crash(w):
    return crash_step(w, calls_rr1)
factory_rr1, _ = make_resume_factory(fx_rr)
rout_rr1 = run_resume(fx_rr, step_crash, factory_rr1)
assert rout_rr1['system_exit'] == '143' and not rout_rr1['result_exists']
# Add a new unpublished segment_00002 partial? It exists from first run attempt after step5:
# run loop created segment_00002 (K=1), persisted attempt_00005.json; crash left partial.
second_local_before = snapshot_tree(fx_rr['local'])
calls_rr2 = []
factory_rr2, created_rr2 = make_resume_factory(fx_rr)
rout_rr2 = run_resume(fx_rr, replay_step(4, calls_rr2), factory_rr2)
res_rr2 = rout_rr2['result'] or {}
results['repeated_resume_index_and_partial_quarantine'] = dict(
    first=dict(system_exit=rout_rr1['system_exit'], result_exists=rout_rr1['result_exists'],
               calls=calls_rr1, local_segment2_attempt_exists=('segment_00002/attempt_00005.json' in second_local_before),
               quarantine_dirs=summary_result(fx_rr, rout_rr1)['quarantine_dirs']),
    second=summary_result(fx_rr, rout_rr2) | dict(
        calls=[c[0] for c in calls_rr2],
        accepted=bool(rout_rr2.get('returned') and res_rr2.get('state') == 'PASS_FIXTURE_REPLAY_ONLY_NOT_ADMITTED'),
        error=res_rr2.get('error') or rout_rr2['system_exit'],
        resume_index=res_rr2.get('resume_index'),
        quarantine_dirs_after=summary_result(fx_rr, rout_rr2)['quarantine_dirs'],
        journal_files=summary_result(fx_rr, rout_rr2)['journal_files'],
        scratch_dirs=summary_result(fx_rr, rout_rr2)['scratch_dirs'],
    ),
)

# ---------------------------------------------------------------------------
# B12: publisher verify_terminal full 536-segment synthetic receipt chain
# check (P0-3 count coverage), independent of run fixture; last receipt
# fields anchored to a bare remote tip, intermediate commits need only
# regex/link format. This also shows what verify_terminal does/doesn't
# independently check about Git ancestry.
# ---------------------------------------------------------------------------
base536 = Path(tempfile.mkdtemp(prefix='v13-terminal536-', dir=WORK))
bare536 = base536 / 'bare.git'; bare536.mkdir()
git(bare536, 'init', '--bare', '-q')
work536 = base536 / 'w'; work536.mkdir()
git(work536, 'init', '-q'); git(work536, 'config', 'user.name', 'D'); git(work536, 'config', 'user.email', 'd@example.invalid')
(work536 / 'm').write_bytes(b'x'); git(work536, 'add', '.'); git(work536, 'commit', '-qm', 'tip')
tip536 = git(work536, 'rev-parse', 'HEAD')[1]
branch536 = 'test/uh2-i08-terminal536'
git(work536, 'remote', 'add', 'origin', bare536.as_uri())
git(work536, 'push', '-q', 'origin', 'HEAD:refs/heads/' + branch536)
local536 = base536 / 'local'
receipts536 = base536 / 'receipts'
receipts536.mkdir()
init_head = '1' * 40
prev_chain = None
last_receipt = None
for n in range(1, 537):
    d = local536 / f'segment_{n:05d}'; d.mkdir(parents=True)
    end = min(n * 128, 68488)
    close = canon(dict(schema=arc.SCHEMA, segment=n, start=(n - 1) * 128 + 1, end=end,
                       previous='2' * 40, root_sha256=ROOT,
                       before_checkpoint_sha256='3' * 64, after_checkpoint_sha256='4' * 64, files={})) + b'\n'
    (d / 'CLOSE.json').write_bytes(close)
    prev_pub = init_head if n == 1 else last_receipt['published']
    pub_commit = tip536 if n == 536 else (f'{n:040x}')
    staged = f'{n + 1000:040x}'
    rec = dict(segment=n, count=end, head=sha(close), manifest_sha256=f'{n:064x}',
               staged=staged, published=pub_commit, previous_published_commit=prev_pub,
               previous_receipt_sha256=prev_chain)
    raw = canon(rec) + b'\n'
    (receipts536 / f'segment_{n:05d}.json').write_bytes(raw)
    prev_chain = sha(raw)
    last_receipt = rec
# Verify chain helper directly with expected 536.
ch536 = pub.verify_receipt_files(receipts536, local536, 536, 128, init_head, prev_chain)
assert ch536['complete'] is True and ch536['present_count'] == 536 and ch536['last_segment'] == 536
# Use a Publisher-like object for verify_terminal remote_tip/expected/ref.
pp536 = types.SimpleNamespace(ref='refs/heads/' + branch536, expected=tip536,
                             receipt_dir=receipts536, initial_head=init_head,
                             receipt_chain_head=prev_chain, size=128,
                             verify_receipt_chain=lambda local=None, expected_segments=None: pub.verify_receipt_files(
                                 receipts536, local, 536 if expected_segments is None else expected_segments, 128, init_head, prev_chain),
                             remote_tip=lambda: git(bare536, 'ls-remote', '--heads', bare536.as_uri(), 'refs/heads/' + branch536)[1].split()[0],
                             __class__=Publisher)
# Actually use unbound methods on a dummy subclass instance via simple class.
class P536:
    ref = 'refs/heads/' + branch536; expected = tip536
    receipt_dir = receipts536; initial_head = init_head; receipt_chain_head = prev_chain; size = 128
    def remote_tip(self):
        return git(bare536, 'ls-remote', '--heads', bare536.as_uri(), self.ref)[1].split()[0]
    def verify_receipt_chain(self, local=None, expected_segments=None):
        return pub.verify_receipt_files(self.receipt_dir, local, 536 if expected_segments is None else expected_segments,
                                        self.size, self.initial_head, self.receipt_chain_head)
p536 = P536()
term536 = Publisher.verify_terminal(p536, local536, 536)
assert term536['terminal_complete'] is True and term536['complete'] is True
# Delete one middle receipt; must be incomplete with missing_first including 268.
mid = receipts536 / 'segment_00268.json'
saved_mid = mid.read_bytes(); mid.unlink()
term536_missing = Publisher.verify_terminal(p536, local536, 536)
assert term536_missing['terminal_complete'] is False and term536_missing['complete'] is False
assert 268 in term536_missing['missing_first']
# Wrong expected segment count 535: must not be complete.
term536_wrong_count = Publisher.verify_terminal(p536, local536, 535)
assert term536_wrong_count['terminal_complete'] is False
# Restore, then move remote tip to earlier commit; must not be complete.
mid.write_bytes(saved_mid)
mid2 = receipts536 / 'segment_00400.json'
o = json.loads(mid2.read_bytes()); o['head'] = 'e' * 64; mid2.write_bytes(canon(o) + b'\n')
term536_tamper = Publisher.verify_terminal(p536, local536, 536)
assert term536_tamper['terminal_complete'] is False and term536_tamper['complete'] is False
results['terminal_536_synthetic_chain'] = dict(
    complete=term536['complete'], terminal_complete=term536['terminal_complete'],
    present_count=term536['present_count'], missing_count=term536['missing_count'],
    chain_valid=term536['chain_valid'], remote_matches_expected=term536['remote_matches_expected'],
    missing_mid=dict(complete=term536_missing['complete'], terminal_complete=term536_missing['terminal_complete'],
                     missing_first=term536_missing['missing_first'], present_count=term536_missing['present_count']),
    wrong_count=dict(complete=term536_wrong_count['complete'], present_count=term536_wrong_count['present_count'],
                     missing_count=term536_wrong_count['missing_count']),
    tampered_receipt=dict(complete=term536_tamper['complete'], chain_valid=term536_tamper['chain_valid'],
                          error_count=term536_tamper['error_count']),
    expected_segments_runner=(r.BUDGET + r.SEGMENT_SIZE - 1) // r.SEGMENT_SIZE,
    exact_536_synthetic_all_present=ch536['complete'] and ch536['present_count'] == 536,
)

# ---------------------------------------------------------------------------
# B13: resume refuses existing result/audit attachments; no archives touched.
# ---------------------------------------------------------------------------
fx_ea = build_fixture('existing_result', K=1)
fx_ea['result'].write_bytes(b'{"state":"EXISTING"}\n')
calls_ea = []
factory_ea, _ = make_resume_factory(fx_ea)
rout_ea = run_resume(fx_ea, replay_step(4, calls_ea), factory_ea)
results['resume_existing_result_refused'] = dict(
    rejected=(rout_ea.get('system_exit') is not None and not calls_ea),
    system_exit=rout_ea['system_exit'], calls=calls_ea,
    result_bytes=fx_ea['result'].read_bytes().decode(),
    local_segment2_still=(fx_ea['local'] / 'segment_00002' / 'partial_tail.bin').exists(),
    quarantine_exists=(fx_ea['result'].with_name(fx_ea['result'].name + '.RESUME_QUARANTINE')).exists(),
)

# ---------------------------------------------------------------------------
# v14-specific remote history coverage and forged manifest/commit tests.
# ---------------------------------------------------------------------------
# H1: K=2 receipt 1 manifest_sha256 tamper with chain rehash: must be rejected
# while checking receipt 1, not only the last receipt.
fx_hn = build_fixture('hist_nonfinal_manifest', K=2)
h1p = fx_hn['receipts'] / 'segment_00001.json'
h2p = fx_hn['receipts'] / 'segment_00002.json'
h1o = json.loads(h1p.read_bytes()); h2o = json.loads(h2p.read_bytes())
h1o['manifest_sha256'] = 'e' * 64
h1p.write_bytes(canon(h1o) + b'\n')
h2o['previous_receipt_sha256'] = sha(h1p.read_bytes())
h2p.write_bytes(canon(h2o) + b'\n')
before_hn = snapshot_tree(fx_hn['local']); before_hn_c = snapshot_tree(fx_hn['cold'])
calls_hn = []; factory_hn, _ = make_resume_factory(fx_hn)
rout_hn = run_resume(fx_hn, replay_step(8, calls_hn), factory_hn)
res_hn = rout_hn['result'] or {}
results['v16_history_nonfinal_manifest_tamper_k2'] = summary_result(fx_hn, rout_hn) | dict(
    calls=[c[0] for c in calls_hn], result_state=res_hn.get('state'),
    error=res_hn.get('error'),
    local_unchanged=(before_hn == snapshot_tree(fx_hn['local'])),
    cold_unchanged=(before_hn_c == snapshot_tree(fx_hn['cold'])),
    quarantine_exists=fx_hn['result'].with_name(fx_hn['result'].name + '.RESUME_QUARANTINE').exists(),
    journal_exists=any(fx_hn['base'].glob('result.json.RESUME_*.json')),
)

# H2: K=1 last receipt manifest_sha256 tamper with format-valid value.
fx_hf = build_fixture('hist_final_manifest', K=1)
hfp = fx_hf['receipts'] / 'segment_00001.json'
hfo = json.loads(hfp.read_bytes()); hfo['manifest_sha256'] = 'd' * 64
hfp.write_bytes(canon(hfo) + b'\n')
before_hf = snapshot_tree(fx_hf['local']); before_hf_c = snapshot_tree(fx_hf['cold'])
calls_hf = []; factory_hf, _ = make_resume_factory(fx_hf)
rout_hf = run_resume(fx_hf, replay_step(4, calls_hf), factory_hf)
res_hf = rout_hf['result'] or {}
results['v16_history_final_manifest_tamper_k1'] = summary_result(fx_hf, rout_hf) | dict(
    calls=[c[0] for c in calls_hf], result_state=res_hf.get('state'),
    error=res_hf.get('error'),
    local_unchanged=(before_hf == snapshot_tree(fx_hf['local'])),
    cold_unchanged=(before_hf_c == snapshot_tree(fx_hf['cold'])),
    quarantine_exists=fx_hf['result'].with_name(fx_hf['result'].name + '.RESUME_QUARANTINE').exists(),
)

# H3: K=2 receipt 1 staged/published replaced by real existing commits from
# receipt 2 (so existence is true but parent link is wrong), with receipt 2
# chain link rehashed; remote tip and last receipt stay genuine.
fx_hp = build_fixture('hist_real_wrong_parent', K=2)
p1p = fx_hp['receipts'] / 'segment_00001.json'
p2p = fx_hp['receipts'] / 'segment_00002.json'
p1o = json.loads(p1p.read_bytes()); p2o = json.loads(p2p.read_bytes())
existing_staged2 = p2o['staged']; existing_pub2 = p2o['published']
p1o['staged'] = existing_staged2; p1o['published'] = existing_pub2
p1p.write_bytes(canon(p1o) + b'\n')
p2o['previous_receipt_sha256'] = sha(p1p.read_bytes())
p2o['previous_published_commit'] = existing_pub2
p2p.write_bytes(canon(p2o) + b'\n')
before_hp = snapshot_tree(fx_hp['local']); before_hp_c = snapshot_tree(fx_hp['cold'])
calls_hp = []; factory_hp, _ = make_resume_factory(fx_hp)
rout_hp = run_resume(fx_hp, replay_step(8, calls_hp), factory_hp)
res_hp = rout_hp['result'] or {}
results['v16_history_existing_commits_wrong_parent_k2'] = summary_result(fx_hp, rout_hp) | dict(
    calls=[c[0] for c in calls_hp], result_state=res_hp.get('state'),
    error=res_hp.get('error'),
    existing_commits_fetched={x: (git(fx_hp['bare'], 'cat-file', '-e', x, check=False)[0] == 0)
                              for x in (existing_staged2, existing_pub2)},
    local_unchanged=(before_hp == snapshot_tree(fx_hp['local'])),
    cold_unchanged=(before_hp_c == snapshot_tree(fx_hp['cold'])),
    quarantine_exists=fx_hp['result'].with_name(fx_hp['result'].name + '.RESUME_QUARANTINE').exists(),
)


def rewrite_fake_history(fx, manifest_present=True, anchor=None, segment=None, end_delta=0,
                         manifest_overrides=None, files_mode='empty', fake_root_state=None):
    """Rewrite file:// disposable remote ref to a synthetic history and rewrite
    local receipt fields coherently, to probe verify_resume_history checks.
    Returns metadata; no real remote or production ref is touched.
    """
    rp = fx['receipts'] / 'segment_00001.json'
    robj = json.loads(rp.read_bytes())
    root_commit = robj['previous_published_commit']
    head = robj['head']; count = robj['count']
    work = fx['base'] / ('fake_hist_' + os.urandom(4).hex())
    work.mkdir()
    git(fx['base'], 'clone', '-q', str(fx['bare']), str(work))
    git(work, 'config', 'user.name', 'D fake only')
    git(work, 'config', 'user.email', 'fixture@example.invalid')
    git(work, 'checkout', '-q', '--detach', root_commit)
    if fake_root_state is not None:
        git(work, 'checkout', '-q', '--orphan', 'fake_root_branch')
        for child in list(work.iterdir()):
            if child.name == '.git':
                continue
            if child.is_dir():
                shutil.rmtree(child)
            else:
                child.unlink()
        (work / 'data').mkdir()
        (work / STATE).write_bytes(canon(fake_root_state))
        git(work, 'add', STATE)
        git(work, 'commit', '-qm', 'fake root')
        root_commit = git(work, 'rev-parse', 'HEAD')[1]
        robj['previous_published_commit'] = root_commit
    git(work, 'commit', '--allow-empty', '-qm', 'fake staged')
    fake_staged = git(work, 'rev-parse', 'HEAD')[1]
    identity_head = sha((Path(fx['local']) / 'identity.json').read_bytes())
    m = dict(schema=SCHEMA, run_id=fx['runid'], root=ROOT, segment=1, start=1, end=count,
             previous=identity_head, anchor=head, dirs=['segment_00001'], files=[])
    if anchor is not None: m['anchor'] = anchor
    if segment is not None: m['segment'] = segment
    if end_delta: m['end'] = count + end_delta
    if manifest_overrides:
        m.update(manifest_overrides)
    object_writes = {}
    if files_mode in ('names_minimal', 'names_missing', 'names_extra', 'files_malformed_list',
                      'files_malformed_item', 'payload_valid', 'payload_valid_duplicate_path',
                      'payload_no_objects', 'payload_missing_object', 'payload_extra_object',
                      'payload_wrong_object', 'payload_wrong_segment_object',
                      'payload_size_mismatch', 'payload_sha_mismatch', 'payload_chunks_mismatch'):
        close_obj = arc.decode((Path(fx['local']) / 'segment_00001' / 'CLOSE.json').read_bytes())
        exp = sorted({f'segment_00001/{nm}' for nm in close_obj['files']} |
                     {'segment_00001/CLOSE.json', 'identity.json', 'boundary_00000.json.gz'})
        if files_mode == 'names_missing':
            exp = exp[1:]
        elif files_mode == 'names_extra':
            exp = exp + ['segment_00001/extra.bin']
        if files_mode in ('names_minimal', 'names_missing', 'names_extra'):
            m['files'] = [{'path': q, 'sha': '0' * 64, 'size': 1, 'chunks': ['0' * 64]} for q in exp]
        elif files_mode in ('files_malformed_list', 'files_malformed_item'):
            m['files'] = 'not-a-list' if files_mode == 'files_malformed_list' else ['not-a-dict']
        else:
            valid_files = []
            for q in exp:
                raw = (Path(fx['local']) / q).read_bytes()
                z = raw if q.endswith('.gz') else gzip.compress(raw, mtime=0)
                chunks = []
                for off in range(0, len(z), 512 * 1024):
                    b = z[off:off + 512 * 1024]
                    h = sha(b)
                    chunks.append(h)
                    op = f'data/segment_00001/objects/{h}'
                    if op in object_writes:
                        assert object_writes[op] == b
                    object_writes[op] = b
                valid_files.append({'path': q, 'size': len(raw), 'sha': sha(raw), 'chunks': chunks})
            if files_mode == 'payload_size_mismatch':
                valid_files[0]['size'] += 1
            elif files_mode == 'payload_sha_mismatch':
                valid_files[0]['sha'] = 'f' * 64
            elif files_mode == 'payload_chunks_mismatch':
                valid_files[0]['chunks'][0] = '0' * 64
            m['files'] = valid_files
            if files_mode == 'payload_valid_duplicate_path':
                m['files'] = valid_files + [dict(valid_files[0])]
            all_objpaths = sorted(object_writes)
            if files_mode in ('payload_no_objects',
                              'payload_size_mismatch', 'payload_sha_mismatch', 'payload_chunks_mismatch'):
                object_writes = {}
            elif files_mode == 'payload_missing_object':
                object_writes.pop(all_objpaths[-1])
            elif files_mode == 'payload_extra_object':
                extra = b'D independent extra object payload'
                object_writes[f'data/segment_00001/objects/{sha(extra)}'] = extra
            elif files_mode == 'payload_wrong_object':
                target = all_objpaths[-1]
                object_writes[target] = b'D independent wrong object payload'
            elif files_mode == 'payload_wrong_segment_object':
                target = all_objpaths[-1]
                object_writes[f'data/segment_00002/objects/{target.rsplit("/", 1)[1]}'] = object_writes.pop(target)
    for op, ob in object_writes.items():
        fp = work / op
        fp.parent.mkdir(parents=True, exist_ok=True)
        fp.write_bytes(ob)
    mb = canon(m)
    msha = sha(mb)
    mp = work / 'data' / 'segment_00001' / 'manifest.json'
    if manifest_present:
        mp.parent.mkdir(parents=True, exist_ok=True); mp.write_bytes(mb)
    else:
        msha = sha(b'{}')
    state = dict(schema=SCHEMA, run_id=fx['runid'], root=ROOT, phase='PUBLISHED', seq=1,
                 count=count, head=head, manifest_sha256=msha, staged_commit=fake_staged)
    (work / STATE).parent.mkdir(parents=True, exist_ok=True)
    (work / STATE).write_bytes(canon(state))
    if manifest_present or object_writes:
        git(work, 'add', '-A', 'data')
    git(work, 'add', STATE)
    git(work, 'commit', '-qm', 'fake published')
    fake_pub = git(work, 'rev-parse', 'HEAD')[1]
    fake_tree_files = git(work, 'ls-tree', '-r', '--name-only', fake_pub)[1].splitlines()
    git(work, 'push', '-q', '--force', 'origin', 'HEAD:' + fx['ref'])
    robj['staged'] = fake_staged; robj['published'] = fake_pub; robj['manifest_sha256'] = msha
    rp.write_bytes(canon(robj) + b'\n')
    return dict(fake_staged=fake_staged, fake_published=fake_pub, manifest_sha256=msha,
                manifest_bytes=len(mb) if manifest_present else 0, fake_manifest=m,
                fake_root_commit=root_commit, fake_tree_files=fake_tree_files,
                fake_tree_objects=sorted(p for p in fake_tree_files if '/objects/' in p),
                expected_object_count=len([p for p in object_writes]))


def fake_initial_state(fx, *, wrong_head=False, wrong_phase=False, wrong_seq=False):
    ident_sha = sha((Path(fx['local']) / 'identity.json').read_bytes())
    return dict(schema=SCHEMA, run_id=fx['runid'], root=ROOT,
                phase=('STAGED' if wrong_phase else 'UNARMED'),
                seq=(1 if wrong_seq else 0), count=(1 if wrong_seq else 0),
                head=('0' * 64 if wrong_head else ident_sha))


# H4: rewritten remote history with manifest/initial field mismatches must reject.
history_field_cases = {}
# Build the initial-state mismatch cases with a real fixture so identity matches local.
for name, st_kwargs in [
    ('initial_state_wrong_head', dict(wrong_head=True)),
    ('initial_state_wrong_phase', dict(wrong_phase=True)),
    ('initial_state_wrong_seq', dict(wrong_seq=True)),
]:
    fx_hx = build_fixture('hist_fake_' + name, K=1)
    fstate = fake_initial_state(fx_hx, **st_kwargs)
    meta = rewrite_fake_history(fx_hx, files_mode='names_minimal', fake_root_state=fstate)
    before_hx = snapshot_tree(fx_hx['local']); before_hx_c = snapshot_tree(fx_hx['cold'])
    calls_hx = []; factory_hx, _ = make_resume_factory(fx_hx)
    rout_hx = run_resume(fx_hx, replay_step(4, calls_hx), factory_hx)
    res_hx = rout_hx['result'] or {}
    history_field_cases[name] = summary_result(fx_hx, rout_hx) | dict(
        calls=[c[0] for c in calls_hx], result_state=res_hx.get('state'),
        error=res_hx.get('error'), fake_history=meta,
        local_unchanged=(before_hx == snapshot_tree(fx_hx['local'])),
        cold_unchanged=(before_hx_c == snapshot_tree(fx_hx['cold'])),
        quarantine_exists=fx_hx['result'].with_name(fx_hx['result'].name + '.RESUME_QUARANTINE').exists(),
        journal_exists=any(fx_hx['base'].glob('result.json.RESUME_*.json')),
    )
for name, kw in [
    ('anchor_mismatch', dict(anchor='f' * 64)),
    ('segment_mismatch', dict(segment=2)),
    ('end_mismatch', dict(end_delta=1)),
    ('manifest_missing', dict(manifest_present=False)),
    ('schema_mismatch', dict(manifest_overrides={'schema': 'BAD_MANIFEST_SCHEMA'})),
    ('run_id_mismatch', dict(manifest_overrides={'run_id': 'wrong-run-id'})),
    ('root_mismatch', dict(manifest_overrides={'root': 'f' * 64})),
    ('previous_mismatch', dict(manifest_overrides={'previous': 'f' * 64})),
    ('start_mismatch', dict(files_mode='names_minimal', manifest_overrides={'start': 2})),
    ('files_empty', dict(files_mode='empty')),
    ('files_missing', dict(files_mode='names_missing')),
    ('files_extra', dict(files_mode='names_extra')),
    ('manifest_dirs_empty', dict(files_mode='names_minimal', manifest_overrides={'dirs': []})),
    ('manifest_dirs_extra', dict(files_mode='names_minimal', manifest_overrides={'dirs': ['segment_00001', 'segment_00002']})),
    ('files_malformed_list', dict(files_mode='files_malformed_list')),
    ('files_malformed_item', dict(files_mode='files_malformed_item')),
]:
    fx_hx = build_fixture('hist_fake_' + name, K=1)
    meta = rewrite_fake_history(fx_hx, **kw)
    before_hx = snapshot_tree(fx_hx['local']); before_hx_c = snapshot_tree(fx_hx['cold'])
    calls_hx = []; factory_hx, _ = make_resume_factory(fx_hx)
    rout_hx = run_resume(fx_hx, replay_step(4, calls_hx), factory_hx)
    res_hx = rout_hx['result'] or {}
    history_field_cases[name] = summary_result(fx_hx, rout_hx) | dict(
        calls=[c[0] for c in calls_hx], result_state=res_hx.get('state'),
        error=res_hx.get('error'), fake_history=meta,
        local_unchanged=(before_hx == snapshot_tree(fx_hx['local'])),
        cold_unchanged=(before_hx_c == snapshot_tree(fx_hx['cold'])),
        quarantine_exists=fx_hx['result'].with_name(fx_hx['result'].name + '.RESUME_QUARANTINE').exists(),
        journal_exists=any(fx_hx['base'].glob('result.json.RESUME_*.json')),
    )
results['v16_history_fake_manifest_field_mismatches'] = history_field_cases

# H5: v16 manifest-content and tree-object binding.  Start with the exact v15
# coherent fake history (paths exact, zero sha/chunks, dirs=[], no objects),
# then progressively add real dirs/metadata/chunks/object blobs to verify each
# binding layer rejects or accepts at the correct boundary without side effects.
h5_cases = [
    ('v16_history_coherent_fake_names_boundary', 'names_minimal', {'manifest_overrides': {'dirs': []}}),
    ('v16_history_names_minimal_dirs_ok_zero_metadata', 'names_minimal', {}),
    ('v16_history_payload_no_objects', 'payload_no_objects', {}),
    ('v16_history_payload_missing_object', 'payload_missing_object', {}),
    ('v16_history_payload_extra_object', 'payload_extra_object', {}),
    ('v16_history_payload_wrong_object', 'payload_wrong_object', {}),
    ('v16_history_payload_wrong_segment_object', 'payload_wrong_segment_object', {}),
    ('v16_history_payload_size_mismatch', 'payload_size_mismatch', {}),
    ('v16_history_payload_sha_mismatch', 'payload_sha_mismatch', {}),
    ('v16_history_payload_chunks_mismatch', 'payload_chunks_mismatch', {}),
    ('v16_history_payload_valid', 'payload_valid', {}),
    ('v16_history_payload_valid_duplicate_path', 'payload_valid_duplicate_path', {}),
]
for key, mode, extra in h5_cases:
    fx_h5 = build_fixture('hist_fake_' + key, K=1)
    meta_h5 = rewrite_fake_history(fx_h5, files_mode=mode, **extra)
    before_h5_l = snapshot_tree(fx_h5['local'])
    before_h5_c = snapshot_tree(fx_h5['cold'])
    before_h5_tip = remote_tip(fx_h5)
    before_h5_count = remote_count(fx_h5)
    calls_h5 = []; factory_h5, _ = make_resume_factory(fx_h5)
    rout_h5 = run_resume(fx_h5, replay_step(4, calls_h5), factory_h5)
    res_h5 = rout_h5['result'] or {}
    q_h5 = fx_h5['result'].with_name(fx_h5['result'].name + '.RESUME_QUARANTINE')
    results[key] = summary_result(fx_h5, rout_h5) | dict(
        calls=[c[0] for c in calls_h5], result_state=res_h5.get('state'),
        error=res_h5.get('error'), fake_history=meta_h5,
        accepted=(res_h5.get('state') == 'PASS_FIXTURE_REPLAY_ONLY_NOT_ADMITTED'),
        terminal_complete=(res_h5.get('publication_terminal') or {}).get('terminal_complete'),
        local_unchanged=(before_h5_l == snapshot_tree(fx_h5['local'])),
        cold_unchanged=(before_h5_c == snapshot_tree(fx_h5['cold'])),
        quarantine_exists=q_h5.exists(),
        journal_exists=any(fx_h5['base'].glob('result.json.RESUME_*.json')),
        remote_tip_before=before_h5_tip, remote_tip_after=remote_tip(fx_h5),
        remote_tip_unchanged=(before_h5_tip == remote_tip(fx_h5)),
        remote_commit_count_before=before_h5_count,
        remote_commit_count_after=remote_count(fx_h5),
        final_remote_manifest=git(fx_h5['bare'], 'show',
                                  f"{remote_tip(fx_h5)}:data/segment_00001/manifest.json", raw=True)[1].decode()
                                  if git(fx_h5['bare'], 'cat-file', '-e',
                                         f"{remote_tip(fx_h5)}:data/segment_00001/manifest.json", check=False)[0] == 0 else None,
    )

# H6: cold-prefix corruption causes failure AFTER resume_restore_prefix moved
# >K segments into quarantine; record exact accounting/receipt/quarantine state.
fx_rf = build_fixture('restore_failure_accounting', K=1)
cold_bad = fx_rf['cold'] / 'segment_00001' / 'verified_00001.json'
cold_bad.write_bytes(cold_bad.read_bytes() + b' ')
before_rf_l = snapshot_tree(fx_rf['local']); before_rf_c = snapshot_tree(fx_rf['cold'])
calls_rf = []; cap_rf = {}
factory_rf, created_rf = make_resume_factory(fx_rf, cap_rf)
rout_rf = run_resume(fx_rf, replay_step(4, calls_rf), factory_rf)
res_rf = rout_rf['result'] or {}
qroot_rf = fx_rf['result'].with_name(fx_rf['result'].name + '.RESUME_QUARANTINE') / 'resume_0001'
qfiles_rf = sorted(str(p.relative_to(qroot_rf)) for p in qroot_rf.rglob('*') if p.is_file()) if qroot_rf.exists() else []
q_logical = sum(p.stat().st_size for p in qroot_rf.rglob('*') if p.is_file()) if qroot_rf.exists() else 0
l_logical = sum(p.stat().st_size for p in fx_rf['local'].rglob('*') if p.is_file())
c_logical = sum(p.stat().st_size for p in fx_rf['cold'].rglob('*') if p.is_file())
storage_records = created_rf[0].storage.records if created_rf else {}
tracked_under = lambda base: [str(p) for p in storage_records if str(p).startswith(str(base))]
results['v16_restore_failure_quarantine_accounting'] = summary_result(fx_rf, rout_rf) | dict(
    calls=[c[0] for c in calls_rf], result_state=res_rf.get('state'),
    error=res_rf.get('error'),
    local_changed=(before_rf_l != snapshot_tree(fx_rf['local'])),
    cold_changed=(before_rf_c != snapshot_tree(fx_rf['cold'])),
    quarantine_files=qfiles_rf,
    quarantine_exists=qroot_rf.exists(),
    quarantine_marker_preserved=(qroot_rf / 'archive' / 'segment_00002' / 'partial_tail.bin').exists()
                               and (qroot_rf / 'cold_archive' / 'segment_00002' / 'partial_tail.bin').exists(),
    result_has_resume_quarantine=('resume_quarantine' in res_rf),
    result_has_resume_moved_paths=('resume_moved_paths' in res_rf),
    result_resume_quarantine=res_rf.get('resume_quarantine'),
    result_resume_index=res_rf.get('resume_index'),
    result_resumed_from_segment=res_rf.get('resumed_from_segment'),
    result_resumed_from_count=res_rf.get('resumed_from_count'),
    storage_accounting_uncertain=(res_rf.get('storage_before_receipt') or {}).get('accounting_uncertain'),
    storage_logical_bytes=(res_rf.get('storage_before_receipt') or {}).get('logical_bytes'),
    storage_tracked_paths=(res_rf.get('storage_before_receipt') or {}).get('tracked_paths'),
    journal_exists=any(fx_rf['base'].glob('result.json.RESUME_*.json')),
    receipt_storage=res_rf.get('storage_before_receipt'),
    actual_local_cold_quarantine_logical=l_logical + c_logical + q_logical,
    actual_quarantine_logical=q_logical,
    tracked_paths_under_local=len(tracked_under(fx_rf['local'])),
    tracked_paths_under_cold=len(tracked_under(fx_rf['cold'])),
    tracked_paths_under_quarantine=len(tracked_under(qroot_rf.parent)),
)

# H7: production flow ordering with unit stand-in (NO tmpfs mount, file:// only).
fx_pc = build_fixture('prod_bad_claim', K=1)
mutate_claim_one(fx_pc, 'claim_l', 'wrong_run_id')
before_pc_l = snapshot_tree(fx_pc['local']); before_pc_c = snapshot_tree(fx_pc['cold'])
calls_pc = []; factory_pc, _ = make_resume_factory(fx_pc)
rout_pc = run_resume(fx_pc, replay_step(4, calls_pc), factory_pc, production=True)
res_pc = rout_pc['result'] or {}
results['v16_production_invalid_claim_pre_quarantine'] = summary_result(fx_pc, rout_pc) | dict(
    calls=[c[0] for c in calls_pc], result_state=res_pc.get('state'),
    production_mode=res_pc.get('production_mode'), error=res_pc.get('error'),
    scratch_calls=fx_pc.get('scratch_calls', []),
    local_unchanged=(before_pc_l == snapshot_tree(fx_pc['local'])),
    cold_unchanged=(before_pc_c == snapshot_tree(fx_pc['cold'])),
    quarantine_exists=any(fx_pc['base'].glob('result.json.RESUME_QUARANTINE')),
    journal_exists=any(fx_pc['base'].glob('result.json.RESUME_*.json')),
)

fx_pf = build_fixture('prod_forged_history', K=1)
pfp = fx_pf['receipts'] / 'segment_00001.json'
pfo = json.loads(pfp.read_bytes()); pfo['previous_published_commit'] = 'f' * 40
pfp.write_bytes(canon(pfo) + b'\n')
before_pf_l = snapshot_tree(fx_pf['local']); before_pf_c = snapshot_tree(fx_pf['cold'])
calls_pf = []; factory_pf, _ = make_resume_factory(fx_pf)
rout_pf = run_resume(fx_pf, replay_step(4, calls_pf), factory_pf, production=True)
res_pf = rout_pf['result'] or {}
results['v16_production_forged_history_pre_quarantine'] = summary_result(fx_pf, rout_pf) | dict(
    calls=[c[0] for c in calls_pf], result_state=res_pf.get('state'),
    production_mode=res_pf.get('production_mode'), error=res_pf.get('error'),
    scratch_calls=fx_pf.get('scratch_calls', []),
    bounded_git_scratch=res_pf.get('bounded_git_scratch'),
    local_unchanged=(before_pf_l == snapshot_tree(fx_pf['local'])),
    cold_unchanged=(before_pf_c == snapshot_tree(fx_pf['cold'])),
    quarantine_exists=any(fx_pf['base'].glob('result.json.RESUME_QUARANTINE')),
    journal_exists=any(fx_pf['base'].glob('result.json.RESUME_*.json')),
)

# H8: production-mode restore-failure (NO mount, file:// only): demonstrates
# failure receipt ledger has no knowledge of local/cold/quarantine bytes even
# though the failure happened after quarantine move.
fx_prf = build_fixture('prod_restore_failure_accounting', K=1)
cold_prf_bad = fx_prf['cold'] / 'segment_00001' / 'verified_00001.json'
cold_prf_bad.write_bytes(cold_prf_bad.read_bytes() + b' ')
before_prf_l = snapshot_tree(fx_prf['local']); before_prf_c = snapshot_tree(fx_prf['cold'])
calls_prf = []; cap_prf = {}
factory_prf, created_prf = make_resume_factory(fx_prf, cap_prf)
rout_prf = run_resume(fx_prf, replay_step(4, calls_prf), factory_prf, production=True)
res_prf = rout_prf['result'] or {}
qroot_prf = fx_prf['result'].with_name(fx_prf['result'].name + '.RESUME_QUARANTINE') / 'resume_0001'
qfiles_prf = sorted(str(p.relative_to(qroot_prf)) for p in qroot_prf.rglob('*') if p.is_file()) if qroot_prf.exists() else []
q_logical_prf = sum(p.stat().st_size for p in qroot_prf.rglob('*') if p.is_file()) if qroot_prf.exists() else 0
l_logical_prf = sum(p.stat().st_size for p in fx_prf['local'].rglob('*') if p.is_file())
c_logical_prf = sum(p.stat().st_size for p in fx_prf['cold'].rglob('*') if p.is_file())
storage_records_prf = created_prf[0].storage.records if created_prf else {}
tracked_under_prf = lambda base: [str(p) for p in storage_records_prf if str(p).startswith(str(base))]
results['v16_production_restore_failure_quarantine_accounting'] = summary_result(fx_prf, rout_prf) | dict(
    calls=[c[0] for c in calls_prf], result_state=res_prf.get('state'),
    production_mode=res_prf.get('production_mode'), error=res_prf.get('error'),
    scratch_calls=fx_prf.get('scratch_calls', []),
    local_changed=(before_prf_l != snapshot_tree(fx_prf['local'])),
    cold_changed=(before_prf_c != snapshot_tree(fx_prf['cold'])),
    quarantine_exists=qroot_prf.exists(),
    quarantine_files=qfiles_prf,
    quarantine_marker_preserved=(qroot_prf / 'archive' / 'segment_00002' / 'partial_tail.bin').exists()
                               and (qroot_prf / 'cold_archive' / 'segment_00002' / 'partial_tail.bin').exists(),
    result_has_resume_quarantine=('resume_quarantine' in res_prf),
    result_has_resume_moved_paths=('resume_moved_paths' in res_prf),
    result_resume_quarantine=res_prf.get('resume_quarantine'),
    result_resume_index=res_prf.get('resume_index'),
    result_resumed_from_segment=res_prf.get('resumed_from_segment'),
    result_resumed_from_count=res_prf.get('resumed_from_count'),
    storage_accounting_uncertain=(res_prf.get('storage_before_receipt') or {}).get('accounting_uncertain'),
    storage_logical_bytes=(res_prf.get('storage_before_receipt') or {}).get('logical_bytes'),
    storage_tracked_paths=(res_prf.get('storage_before_receipt') or {}).get('tracked_paths'),
    journal_exists=any(fx_prf['base'].glob('result.json.RESUME_*.json')),
    receipt_storage=res_prf.get('storage_before_receipt'),
    actual_local_cold_quarantine_logical=l_logical_prf + c_logical_prf + q_logical_prf,
    actual_quarantine_logical=q_logical_prf,
    tracked_paths_under_local=len(tracked_under_prf(fx_prf['local'])),
    tracked_paths_under_cold=len(tracked_under_prf(fx_prf['cold'])),
    tracked_paths_under_quarantine=len(tracked_under_prf(qroot_prf.parent)),
)

# ---------------------------------------------------------------------------
# Guard/assertions.
# ---------------------------------------------------------------------------
sys.setprofile(None)
assert not forbidden, forbidden
assert not os.path.lexists(REAL_GLOBAL)
out = dict(
    schema='D_UH2_V16_RESUME_INDEPENDENT_TESTS_1',
    reviewed_commit='acaf897858ca97b9e10deaf4b86285fa2992f4bd',
    reviewed_hashes=EXPECTED,
    host=os.uname().nodename,
    native_calls=len(forbidden),
    guard_u1r_calls=guard_seen,
    real_global_claim_created=os.path.lexists(REAL_GLOBAL),
    production_ref_created=False,
    real_remote_contact=False,
    results=results,
)
print(json.dumps(out, sort_keys=True, indent=2, default=lambda o: f'<{type(o).__name__} len={len(o) if hasattr(o,"__len__") else None} sha256={sha(o) if isinstance(o,bytes) else None}>'))
