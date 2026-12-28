#!/usr/bin/env python3
"""Independent D audit P0-regression tests for UH2 v16 exact commit acaf8978 (adapted from v12 D harness).

Zero native calls. file:// disposable Git repos only. No real claim,
no production ref, no real D/user credential, no real GitHub contact.
Tests both D v11 counterexamples, additional late-drift windows, normal
multi-segment publication, terminal receipt checks, bounded scratch/filter,
and capacity arithmetic.
"""
import errno, hashlib, json, os, shutil, stat, subprocess, sys, tempfile
from pathlib import Path

BASE = Path('/root/uh2_v16_isolated')
CODE = BASE / 'science/Q-GAP13-5_UH2_CONTINUOUS'
WORK = Path('/root/d_v16_audit/work/regression')
WORK.mkdir(parents=True, exist_ok=True)
sys.path.insert(0, str(CODE))
os.environ['GIT_ALLOW_PROTOCOL'] = 'file'
os.environ['GIT_CONFIG_COUNT'] = '2'
os.environ['GIT_CONFIG_KEY_0'] = 'core.fsync'
os.environ['GIT_CONFIG_VALUE_0'] = 'none'
os.environ['GIT_CONFIG_KEY_1'] = 'core.fsyncMethod'
os.environ['GIT_CONFIG_VALUE_1'] = 'writeout-only'

# Audit semantic tests only: neutralize fsync in test process to avoid shared-host journal stalls.
os.fsync = lambda fd: None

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
from uh2_i08_segment_publication import Publisher, SCHEMA, STATE
from verify_uh2_segment_archive import read_source

assert hashlib.sha256(Path(r.__file__).read_bytes()).hexdigest() == '552693b1289a24f2d2d5a32013902e302cfbac67c14eb3d2057df4415f213eae'
assert hashlib.sha256(Path(pub.__file__).read_bytes()).hexdigest() == '012c1e2578d1e6f610177091a0dbf2a766531af18c488c14810ae8324811ffbf'
assert hashlib.sha256(Path(CODE / 'verify_uh2_origin200_long_runner.py').read_bytes()).hexdigest() == '1576f7ea12f7e9710344f81983a042829e34a1620379ebe4d84b8399fada3e3f'
assert not os.path.lexists(r.GLOBAL_CLAIM_PATH)


def sha(b):
    return hashlib.sha256(b).hexdigest()


def git(cwd, *args, raw=False, timeout=120, check=True):
    env = dict(os.environ, GIT_TERMINAL_PROMPT='0', GIT_ALLOW_PROTOCOL='file')
    p = subprocess.run(['git', '-c', 'gc.auto=0', '-C', str(cwd), *args],
                       capture_output=True, timeout=timeout, env=env)
    if check and p.returncode:
        raise RuntimeError(str(args[:3]) + ': ' + p.stderr.decode(errors='replace')[:500])
    return (p.returncode, p.stdout if raw else p.stdout.decode().strip())


def n_seg(tag, n=2, allow_filter=True, size=1):
    """Isolated n-segment fixture from archived JCC1b units (file:// only)."""
    base = Path(tempfile.mkdtemp(prefix='d-v12-' + tag + '-', dir=WORK))
    bare = base / 'bare.git'
    bare.mkdir()
    git(bare, 'init', '--bare', '-q')
    git(bare, 'config', 'uploadpack.allowFilter', 'true' if allow_filter else 'false')
    git(bare, 'config', 'uploadpack.allowAnySHA1InWant', 'true')
    rz, units = read_source()
    root = sha(arc.raw(rz))
    seed = base / 'seed'
    seed.mkdir()
    git(seed, 'init', '-q')
    git(seed, 'config', 'user.name', 'D fixture only')
    git(seed, 'config', 'user.email', 'fixture@example.invalid')
    runid = 'fixture-' + tag
    ident = arc.canon(dict(schema=arc.SCHEMA, root_sha256=root, root_gzip_sha256=sha(rz), segment_size=size))
    (seed / 'data').mkdir()
    (seed / STATE).write_bytes(arc.canon(dict(schema=SCHEMA, run_id=runid, root=root,
                                              phase='UNARMED', seq=0, count=0, head=sha(ident))))
    git(seed, 'add', '.')
    git(seed, 'commit', '-qm', 'D v12 isolated fixture')
    expected = git(seed, 'rev-parse', 'HEAD')[1]
    branch = 'test/uh2-i08-' + tag
    ref = 'refs/heads/' + branch
    git(seed, 'remote', 'add', 'origin', bare.as_uri())
    git(seed, 'push', '-q', 'origin', 'HEAD:' + ref)
    local, cold = base / 'local', base / 'cold'
    alloc = r.RunStorage()
    with alloc.archive_writes(arc):
        arc.ingest(local, rz, root, units[:n], size)
        arc.begin(cold, rz, root, size)
    p = Publisher(bare.as_uri(), branch, expected, base / 'scratch', alloc, root, size, runid,
                  receipt_dir=base / 'receipts')
    return dict(base=base, bare=bare, url=bare.as_uri(), branch=branch, ref=ref, seed=seed,
                expected=expected, local=local, cold=cold, alloc=alloc, p=p, root=root,
                size=size, units=units, rz=rz, runid=runid)


def remote_tip(fx):
    return git(fx['bare'], 'rev-parse', fx['ref'])[1]


def commit_count(fx):
    return int(git(fx['bare'], 'rev-list', '--count', fx['ref'])[1])


def remote_state(fx, tip):
    return json.loads(git(fx['bare'], 'show', tip + ':' + STATE)[1])


def remote_diff(fx, old, new):
    out = git(fx['bare'], 'diff', '--name-status', old, new)[1]
    d = {}
    for line in out.splitlines():
        p = line.split('\t')
        d[p[1]] = p[0]
    return d


def remote_has(fx, tip, path):
    return git(fx['bare'], 'cat-file', '-e', f'{tip}:{path}', check=False)[0] == 0


results = {}

# ---------------------------------------------------------------------------
# 1. Normal 3-segment publication via v12 safe CAS; verify exact commits,
#    immutability of old segment blobs, receipt chain and terminal gate.
# ---------------------------------------------------------------------------
fx = n_seg('normal', 3)
p = fx['p']
# Prove the locked old cas() driver is no longer invoked by transition.
def forbidden_cas(*a, **k):
    raise AssertionError('locked cas() was called')
p.ns['cas'] = forbidden_cas
observed = []
orig_trans = p.transition
orig_tip = remote_tip(fx)


def recording_transition(state, extra, label):
    old = p.expected
    target = orig_trans(state, extra, label)
    d = remote_diff(fx, old, target)
    observed.append(dict(phase=state['phase'], seg=state['seq'], extra_keys=sorted(extra),
                         old=old, target=target, diff=d, label=label))
    return target


p.transition = recording_transition
old_blobs = {}
for n in range(1, 4):
    p.publish(fx['local'], fx['cold'], n, arc, fx['alloc'])
    tip = remote_tip(fx)
    assert tip == p.receipts[-1]['published']
    assert commit_count(fx) == 1 + 2 * n
    manifest_n = json.loads(git(fx['bare'], 'show', tip + f':data/segment_{n:05d}/manifest.json')[1])
    for f in manifest_n['files']:
        for h in f['chunks']:
            path = f'data/segment_{n:05d}/objects/{h}'
            old_blobs[path] = git(fx['bare'], 'show', tip + ':' + path, raw=True)[1]
assert old_blobs
for path, raw in old_blobs.items():
    assert git(fx['bare'], 'show', remote_tip(fx) + ':' + path, raw=True)[1] == raw

# Verify each recorded STAGED/PUBLISHED diff was exactly the whitelist at push time.
shape_errors = []
for rec in observed:
    if rec['phase'] == 'STAGED':
        segprefix = f'data/segment_{rec["seg"]:05d}/'
        for k in rec['extra_keys']:
            rel = k[len(segprefix):] if k.startswith(segprefix) else None
            if rel is None or not (rel == 'manifest.json' or (rel.startswith('objects/') and len(rel) == len('objects/') + 64)):
                shape_errors.append(k)
        exp = {k: 'A' for k in rec['extra_keys']}
        exp[STATE] = 'M'
    else:
        exp = {STATE: 'M'}
    if rec['diff'] != exp:
        shape_errors.append(dict(phase=rec['phase'], seg=rec['seg'], got=rec['diff'], exp=exp))
terminal3 = p.verify_terminal(fx['local'], 3)
state_tip = remote_state(fx, remote_tip(fx))
receipts = [json.loads((fx['base'] / 'receipts' / f'segment_{i:05d}.json').read_bytes()) for i in range(1, 4)]
chain_links = ([receipts[0]['previous_published_commit'] == fx['expected']] +
               [receipts[i]['previous_published_commit'] == receipts[i - 1]['published'] for i in range(1, 3)])
results['normal_3_segment'] = dict(
    published_segments=p.seq, count=p.count, receipts=len(p.receipts),
    remote_state_phase=state_tip['phase'], remote_state_seq=state_tip['seq'],
    remote_state_count=state_tip['count'], commit_count_remote=commit_count(fx),
    terminal_complete=terminal3['terminal_complete'], chain_complete=terminal3['complete'],
    chain_valid=terminal3['chain_valid'], present_count=terminal3['present_count'],
    chain_links=chain_links, observed_shape_errors=shape_errors,
    old_blobs_immutable=len(old_blobs), locked_cas_called=False,
    receipt_chain_head_matches=terminal3['chain_head'] == p.receipt_chain_head,
    observed_phases=[(x['phase'], x['seg']) for x in observed],
)

# ---------------------------------------------------------------------------
# 2. D v11 counterexample 1: untracked probe present before second STAGED.
#    Must be rejected before push; remote tip and commit count unchanged.
# ---------------------------------------------------------------------------
fx2 = n_seg('untracked_before')
p2 = fx2['p']
p2.publish(fx2['local'], fx2['cold'], 1, arc, fx2['alloc'])
first2 = remote_tip(fx2)
count2 = commit_count(fx2)
receipt1_bytes2 = (fx2['base'] / 'receipts' / 'segment_00001.json').read_bytes()
orig_trans2 = p2.transition


def inject_untracked_before(state, extra, label):
    if state.get('phase') == 'STAGED' and state.get('seq') == 2:
        d = p2.writer / 'data' / 'segment_00002'
        d.mkdir(parents=True, exist_ok=True)
        (d / 'unexpected_probe.bin').write_bytes(b'PROBE-BEFORE')
    return orig_trans2(state, extra, label)


p2.transition = inject_untracked_before
err2 = None
try:
    p2.publish(fx2['local'], fx2['cold'], 2, arc, fx2['alloc'])
    raise AssertionError('untracked probe accepted')
except RuntimeError as exc:
    err2 = str(exc)
tip2 = remote_tip(fx2)
results['untracked_before_staged'] = dict(
    error=err2,
    rejected_before_push=('?? data/segment_00002/unexpected_probe.bin' in err2),
    remote_tip_before=first2, remote_tip_after=tip2, remote_tip_unchanged=(tip2 == first2),
    remote_commit_count_before=count2, remote_commit_count_after=commit_count(fx2),
    commit_count_unchanged=(commit_count(fx2) == count2),
    remote_has_probe=remote_has(fx2, tip2, 'data/segment_00002/unexpected_probe.bin'),
    remote_state_phase=remote_state(fx2, tip2)['phase'],
    receipt2_exists=(fx2['base'] / 'receipts' / 'segment_00002.json').exists(),
    receipt1_unchanged=(fx2['base'] / 'receipts' / 'segment_00001.json').read_bytes() == receipt1_bytes2,
    p_failed=p2.failed, p_seq=p2.seq, p_expected_unchanged=(p2.expected == first2),
    local_head=git(p2.writer, 'rev-parse', 'HEAD')[1], local_head_unchanged=(git(p2.writer, 'rev-parse', 'HEAD')[1] == first2),
    scratch_retained=(fx2['base'] / 'scratch' / 'segment_00002').is_dir(),
)

# ---------------------------------------------------------------------------
# 3. Untracked probe injected AFTER the pre-write status check (but before
#    staging), via independent _status_lines hook: must be caught post-write.
# ---------------------------------------------------------------------------
fx3 = n_seg('untracked_late')
p3 = fx3['p']
p3.publish(fx3['local'], fx3['cold'], 1, arc, fx3['alloc'])
first3 = remote_tip(fx3)
count3 = commit_count(fx3)
orig_lines3 = p3._status_lines
done3 = {'v': False}


def late_lines3():
    out = orig_lines3()
    if not done3['v']:
        done3['v'] = True
        d = p3.writer / 'data' / 'segment_00002'
        d.mkdir(parents=True, exist_ok=True)
        (d / 'late_probe.bin').write_bytes(b'PROBE-LATE')
    return out


p3._status_lines = late_lines3
err3 = None
try:
    p3.publish(fx3['local'], fx3['cold'], 2, arc, fx3['alloc'])
    raise AssertionError('late untracked probe accepted')
except RuntimeError as exc:
    err3 = str(exc)
tip3 = remote_tip(fx3)
results['untracked_after_precheck'] = dict(
    error=err3, injected=done3['v'],
    rejected_before_push=('unexpected path before staging: data/segment_00002/late_probe.bin' in err3),
    remote_tip_before=first3, remote_tip_after=tip3, remote_tip_unchanged=(tip3 == first3),
    remote_commit_count_before=count3, remote_commit_count_after=commit_count(fx3),
    commit_count_unchanged=(commit_count(fx3) == count3),
    remote_has_probe=remote_has(fx3, tip3, 'data/segment_00002/late_probe.bin'),
    receipt2_exists=(fx3['base'] / 'receipts' / 'segment_00002.json').exists(),
    p_failed=p3.failed, p_seq=p3.seq, p_expected_unchanged=(p3.expected == first3),
    local_head=git(p3.writer, 'rev-parse', 'HEAD')[1], local_head_unchanged=(git(p3.writer, 'rev-parse', 'HEAD')[1] == first3),
    scratch_retained=(fx3['base'] / 'scratch' / 'segment_00002').is_dir(),
)

# ---------------------------------------------------------------------------
# 4. D v11 counterexample 2: old published segment object is materialized and
#    one byte flipped after the clean pre-write status precheck. Must reject
#    before staging/commit/push; remote tip unchanged; remote blob unchanged.
# ---------------------------------------------------------------------------
fx4 = n_seg('late_drift_precheck')
p4 = fx4['p']
p4.publish(fx4['local'], fx4['cold'], 1, arc, fx4['alloc'])
first4 = remote_tip(fx4)
count4 = commit_count(fx4)
manifest4 = json.loads(git(fx4['bare'], 'show', first4 + ':data/segment_00001/manifest.json')[1])
old_obj_paths4 = [f'data/segment_00001/objects/{h}' for f in manifest4['files'] for h in f['chunks']]
orig_obj_path4 = sorted(p for p in old_obj_paths4 if git(fx4['bare'], 'cat-file', '-e', first4 + ':' + p, check=False)[0] == 0)[0]
orig_obj_raw4 = git(fx4['bare'], 'show', first4 + ':' + orig_obj_path4, raw=True)[1]
orig_lines4 = p4._status_lines
done4 = {'v': False}
inj4 = {}


def late_drift_lines4():
    out = orig_lines4()
    if not done4['v']:
        done4['v'] = True
        p4.git('sparse-checkout', 'set', '--no-cone', '/' + STATE,
               '/data/segment_00001/**', '/data/segment_00002/**', cwd=p4.writer)
        rel = orig_obj_path4
        target = p4.writer / rel
        raw = target.read_bytes()
        assert sha(raw) == target.name and raw == orig_obj_raw4
        changed = bytes([raw[0] ^ 1]) + raw[1:]
        target.write_bytes(changed)
        inj4.update(path=rel, expected_sha256=sha(raw), changed_sha256=sha(changed))
    return out


p4._status_lines = late_drift_lines4
err4 = None
try:
    p4.publish(fx4['local'], fx4['cold'], 2, arc, fx4['alloc'])
    raise AssertionError('late old-object drift accepted')
except RuntimeError as exc:
    err4 = str(exc)
tip4 = remote_tip(fx4)
results['late_old_object_drift_after_precheck'] = dict(
    error=err4, injected=done4['v'], injected_path=inj4.get('path'),
    rejected_before_push=(tip4 == first4 and ('unexpected path before staging: ' + inj4.get('path', '###')) in err4),
    remote_tip_before=first4, remote_tip_after=tip4, remote_tip_unchanged=(tip4 == first4),
    remote_commit_count_before=count4, remote_commit_count_after=commit_count(fx4),
    commit_count_unchanged=(commit_count(fx4) == count4),
    remote_old_blob_sha256=sha(git(fx4['bare'], 'show', tip4 + ':' + orig_obj_path4, raw=True)[1]),
    expected_old_sha256=sha(orig_obj_raw4),
    remote_old_blob_unchanged=(git(fx4['bare'], 'show', tip4 + ':' + orig_obj_path4, raw=True)[1] == orig_obj_raw4),
    remote_has_injected_change=remote_has(fx4, tip4, orig_obj_path4) and
        sha(git(fx4['bare'], 'show', tip4 + ':' + orig_obj_path4, raw=True)[1]) == inj4.get('changed_sha256'),
    remote_state_phase=remote_state(fx4, tip4)['phase'],
    receipt2_exists=(fx4['base'] / 'receipts' / 'segment_00002.json').exists(),
    p_failed=p4.failed, p_seq=p4.seq, p_expected_unchanged=(p4.expected == first4),
    local_head=git(p4.writer, 'rev-parse', 'HEAD')[1], local_head_unchanged=(git(p4.writer, 'rev-parse', 'HEAD')[1] == first4),
    scratch_retained=(fx4['base'] / 'scratch' / 'segment_00002').is_dir(),
)

# ---------------------------------------------------------------------------
# 5. Drift injected immediately before explicit git add (after post-write
#    status): must be caught at post-staging status before commit/push.
# ---------------------------------------------------------------------------
fx5 = n_seg('drift_before_add')
p5 = fx5['p']
p5.publish(fx5['local'], fx5['cold'], 1, arc, fx5['alloc'])
first5 = remote_tip(fx5)
count5 = commit_count(fx5)
old_obj_path5 = orig_obj_path4
orig_obj_raw5 = git(fx5['bare'], 'show', first5 + ':' + old_obj_path5, raw=True)[1]
orig_git5 = p5.git
armed5 = {'on': False, 'done': False}
inj5 = {}


def wrapped_git5(*args, cwd=None, env=None):
    if armed5['on'] and not armed5['done'] and args and args[0] == 'add':
        armed5['done'] = True
        p5.git('sparse-checkout', 'set', '--no-cone', '/' + STATE,
               '/data/segment_00001/**', '/data/segment_00002/**', cwd=p5.writer)
        target = p5.writer / old_obj_path5
        raw = target.read_bytes()
        assert sha(raw) == target.name and raw == orig_obj_raw5
        changed = bytes([raw[0] ^ 1]) + raw[1:]
        target.write_bytes(changed)
        inj5.update(expected_sha256=sha(raw), changed_sha256=sha(changed))
    return orig_git5(*args, cwd=cwd, env=env)


p5.git = wrapped_git5
armed5['on'] = True
err5 = None
try:
    p5.publish(fx5['local'], fx5['cold'], 2, arc, fx5['alloc'])
    raise AssertionError('drift before add accepted')
except RuntimeError as exc:
    err5 = str(exc)
armed5['on'] = False
tip5 = remote_tip(fx5)
results['old_object_drift_before_add'] = dict(
    error=err5, injected=armed5['done'],
    rejected_before_push=(tip5 == first5 and ('unexpected path after staging: ' + old_obj_path5) in err5),
    remote_tip_unchanged=(tip5 == first5), remote_tip_before=first5, remote_tip_after=tip5,
    remote_commit_count_unchanged=(commit_count(fx5) == count5),
    remote_old_blob_unchanged=(git(fx5['bare'], 'show', tip5 + ':' + old_obj_path5, raw=True)[1] == orig_obj_raw5),
    receipt2_exists=(fx5['base'] / 'receipts' / 'segment_00002.json').exists(),
    p_failed=p5.failed, p_seq=p5.seq, local_head=git(p5.writer, 'rev-parse', 'HEAD')[1],
    local_head_unchanged=(git(p5.writer, 'rev-parse', 'HEAD')[1] == first5),
    scratch_retained=(fx5['base'] / 'scratch' / 'segment_00002').is_dir(),
)

# ---------------------------------------------------------------------------
# 6. Drift injected during commit step (after staged diff check, before the
#    commit command runs): commit itself remains whitened (index clean), and
#    post-commit worktree-dirty check rejects before push; remote unchanged.
# ---------------------------------------------------------------------------
fx6 = n_seg('drift_at_commit')
p6 = fx6['p']
p6.publish(fx6['local'], fx6['cold'], 1, arc, fx6['alloc'])
first6 = remote_tip(fx6)
count6 = commit_count(fx6)
orig_obj_raw6 = git(fx6['bare'], 'show', first6 + ':' + old_obj_path5, raw=True)[1]
orig_git6 = p6.git
armed6 = {'on': False, 'done': False}
inj6 = {}


def wrapped_git6(*args, cwd=None, env=None):
    if armed6['on'] and not armed6['done'] and 'commit' in args and args and args[0] == '-c':
        armed6['done'] = True
        p6.git('sparse-checkout', 'set', '--no-cone', '/' + STATE,
               '/data/segment_00001/**', '/data/segment_00002/**', cwd=p6.writer)
        target = p6.writer / old_obj_path5
        raw = target.read_bytes()
        assert sha(raw) == target.name and raw == orig_obj_raw6
        changed = bytes([raw[0] ^ 1]) + raw[1:]
        target.write_bytes(changed)
        inj6.update(expected_sha256=sha(raw), changed_sha256=sha(changed))
    return orig_git6(*args, cwd=cwd, env=env)


p6.git = wrapped_git6
armed6['on'] = True
err6 = None
try:
    p6.publish(fx6['local'], fx6['cold'], 2, arc, fx6['alloc'])
    raise AssertionError('drift at commit accepted')
except RuntimeError as exc:
    err6 = str(exc)
armed6['on'] = False
tip6 = remote_tip(fx6)
local_head6 = git(p6.writer, 'rev-parse', 'HEAD')[1]
results['old_object_drift_at_commit'] = dict(
    error=err6, injected=armed6['done'],
    rejected_before_push=(tip6 == first6 and 'writer dirty after commit' in err6),
    remote_tip_unchanged=(tip6 == first6), remote_tip_before=first6, remote_tip_after=tip6,
    remote_commit_count_unchanged=(commit_count(fx6) == count6),
    remote_state_phase=remote_state(fx6, tip6)['phase'],
    remote_old_blob_unchanged=(git(fx6['bare'], 'show', tip6 + ':' + old_obj_path5, raw=True)[1] == orig_obj_raw6),
    receipt2_exists=(fx6['base'] / 'receipts' / 'segment_00002.json').exists(),
    p_failed=p6.failed, p_seq=p6.seq,
    local_head_advanced_but_not_pushed=(local_head6 != first6),
    local_head=local_head6,
    scratch_retained=(fx6['base'] / 'scratch' / 'segment_00002').is_dir(),
)

# ---------------------------------------------------------------------------
# 6b. Tamper one allowed new file's bytes after write/status but before add:
#     exact committed-bytes cat-file re-check must reject before push.
# ---------------------------------------------------------------------------
fx6b = n_seg('tamper_new_path')
p6b = fx6b['p']
p6b.publish(fx6b['local'], fx6b['cold'], 1, arc, fx6b['alloc'])
first6b = remote_tip(fx6b)
count6b = commit_count(fx6b)
orig_git6b = p6b.git
armed6b = {'on': False, 'done': False}
tamper6b = {}


def wrapped_git6b(*args, cwd=None, env=None):
    if armed6b['on'] and not armed6b['done'] and args and args[0] == 'add':
        armed6b['done'] = True
        target = p6b.writer / 'data/segment_00002/manifest.json'
        raw = target.read_bytes()
        tamper6b.update(path='data/segment_00002/manifest.json', orig_sha256=sha(raw))
        target.write_bytes(raw + b'\n')
        tamper6b['tampered_sha256'] = sha(target.read_bytes())
    return orig_git6b(*args, cwd=cwd, env=env)


p6b.git = wrapped_git6b
armed6b['on'] = True
err6b = None
try:
    p6b.publish(fx6b['local'], fx6b['cold'], 2, arc, fx6b['alloc'])
    raise AssertionError('tampered new manifest accepted')
except RuntimeError as exc:
    err6b = str(exc)
armed6b['on'] = False
tip6b = remote_tip(fx6b)
results['tampered_new_path_before_add'] = dict(
    error=err6b, injected=armed6b['done'], tamper=tamper6b,
    rejected_before_push=(tip6b == first6b and 'committed extra bytes mismatch: data/segment_00002/manifest.json' in err6b),
    remote_tip_unchanged=(tip6b == first6b), remote_tip_before=first6b, remote_tip_after=tip6b,
    remote_commit_count_unchanged=(commit_count(fx6b) == count6b),
    remote_state_phase=remote_state(fx6b, tip6b)['phase'],
    remote_has_bad_manifest=(git(fx6b['bare'], 'show', tip6b + ':data/segment_00002/manifest.json', check=False)[0] == 0),
    receipt2_exists=(fx6b['base'] / 'receipts' / 'segment_00002.json').exists(),
    p_failed=p6b.failed, p_seq=p6b.seq,
    local_head=git(p6b.writer, 'rev-parse', 'HEAD')[1],
    local_head_advanced_but_not_pushed=(git(p6b.writer, 'rev-parse', 'HEAD')[1] != first6b),
    scratch_retained=(fx6b['base'] / 'scratch' / 'segment_00002').is_dir(),
)

# ---------------------------------------------------------------------------
# 6c. Tamper STATE bytes after write/status but before add: exact committed
#     STATE cat-file check must reject before push.
# ---------------------------------------------------------------------------
fx6c = n_seg('tamper_state')
p6c = fx6c['p']
p6c.publish(fx6c['local'], fx6c['cold'], 1, arc, fx6c['alloc'])
first6c = remote_tip(fx6c)
count6c = commit_count(fx6c)
orig_git6c = p6c.git
armed6c = {'on': False, 'done': False}


def wrapped_git6c(*args, cwd=None, env=None):
    if armed6c['on'] and not armed6c['done'] and args and args[0] == 'add':
        armed6c['done'] = True
        target = p6c.writer / STATE
        raw = target.read_bytes()
        target.write_bytes(raw + b' ')
    return orig_git6c(*args, cwd=cwd, env=env)


p6c.git = wrapped_git6c
armed6c['on'] = True
err6c = None
try:
    p6c.publish(fx6c['local'], fx6c['cold'], 2, arc, fx6c['alloc'])
    raise AssertionError('tampered STATE accepted')
except RuntimeError as exc:
    err6c = str(exc)
armed6c['on'] = False
tip6c = remote_tip(fx6c)
results['tampered_state_before_add'] = dict(
    error=err6c, injected=armed6c['done'],
    rejected_before_push=(tip6c == first6c and 'committed STATE bytes mismatch' in err6c),
    remote_tip_unchanged=(tip6c == first6c), remote_tip_before=first6c, remote_tip_after=tip6c,
    remote_commit_count_unchanged=(commit_count(fx6c) == count6c),
    remote_state_phase=remote_state(fx6c, tip6c)['phase'],
    receipt2_exists=(fx6c['base'] / 'receipts' / 'segment_00002.json').exists(),
    p_failed=p6c.failed, p_seq=p6c.seq,
    local_head=git(p6c.writer, 'rev-parse', 'HEAD')[1],
    local_head_advanced_but_not_pushed=(git(p6c.writer, 'rev-parse', 'HEAD')[1] != first6c),
    scratch_retained=(fx6c['base'] / 'scratch' / 'segment_00002').is_dir(),
)

# ---------------------------------------------------------------------------
# 7. Terminal receipt chain checks (P0-3 not regressed) after healthy 2-seg.
# ---------------------------------------------------------------------------
fx7 = n_seg('terminal')
p7 = fx7['p']
p7.publish(fx7['local'], fx7['cold'], 1, arc, fx7['alloc'])
p7.publish(fx7['local'], fx7['cold'], 2, arc, fx7['alloc'])
base7 = p7.verify_terminal(fx7['local'], 2)
assert base7['terminal_complete'] is True and base7['complete'] is True
rx1 = fx7['base'] / 'receipts' / 'segment_00001.json'
rx2 = fx7['base'] / 'receipts' / 'segment_00002.json'
b1, b2 = rx1.read_bytes(), rx2.read_bytes()
term = {}
rx1.unlink()
t = p7.verify_terminal(fx7['local'], 2)
term['delete_first'] = {k: t[k] for k in ('terminal_complete', 'complete', 'chain_valid', 'missing_first', 'present_count', 'remote_matches_expected')}
rx1.write_bytes(b1)
rx2.write_bytes(bytes([b2[0] ^ 0x20]) + b2[1:])
t = p7.verify_terminal(fx7['local'], 2)
term['byte_flip'] = {k: t[k] for k in ('terminal_complete', 'complete', 'chain_valid', 'error_count')}
rx2.write_bytes(b2[:10])
t = p7.verify_terminal(fx7['local'], 2)
term['truncated'] = {k: t[k] for k in ('terminal_complete', 'complete', 'chain_valid', 'error_count')}
rx2.write_bytes(b2)
(fx7['base'] / 'receipts' / 'segment_99999.json').write_bytes(b'{"extra":1}\n')
t = p7.verify_terminal(fx7['local'], 2)
term['extra_segment_shaped'] = {k: t[k] for k in ('terminal_complete', 'complete', 'unexpected_files')}
(fx7['base'] / 'receipts' / 'segment_99999.json').unlink()
(fx7['base'] / 'receipts' / 'extra.txt').write_bytes(b'x')
t = p7.verify_terminal(fx7['local'], 2)
term['extra_nonsegment'] = {k: t[k] for k in ('terminal_complete', 'complete', 'unexpected_files')}
(fx7['base'] / 'receipts' / 'extra.txt').unlink()
t = p7.verify_terminal(fx7['local'], 3)
term['expected_count_mismatch'] = {k: t[k] for k in ('terminal_complete', 'complete', 'present_count', 'missing_first')}
tip7 = p7.expected
git(fx7['bare'], 'update-ref', fx7['ref'], json.loads(b1)['published'])
t = p7.verify_terminal(fx7['local'], 2)
term['remote_tip_moved_back'] = {k: t[k] for k in ('terminal_complete', 'remote_matches_expected', 'remote_tip', 'expected_tip')}
git(fx7['bare'], 'update-ref', '-d', fx7['ref'])
t = p7.verify_terminal(fx7['local'], 2)
term['remote_ref_missing'] = {k: t[k] for k in ('terminal_complete', 'remote_tip', 'remote_error', 'complete')}
git(fx7['bare'], 'update-ref', fx7['ref'], tip7)
term['healthy_restored'] = {k: p7.verify_terminal(fx7['local'], 2)[k] for k in ('terminal_complete', 'complete', 'chain_valid')}
results['terminal_receipt_chain'] = term

# ---------------------------------------------------------------------------
# 8. Bounded tmpfs isolation, production prewrite reserve + successful
#    initialize on 24 MiB tmpfs, and filter-fallback refusal (P0-1 not regressed).
# ---------------------------------------------------------------------------
scratch_tests = {}
sb = Path(tempfile.mkdtemp(prefix='d-v12-tmpfs-', dir=WORK)) / 'scratch'
info = r.ensure_bounded_git_scratch(sb, [sb.parent], 4 << 20)
try:
    st = r.RunStorage(bounded_scratch_root=sb, bounded_scratch_cap=4 << 20)
    enospc = None
    try:
        with open(sb / 'fill', 'wb') as fh:
            for _ in range(5):
                fh.write(b'x' * (1 << 20))
            fh.flush()
    except OSError as exc:
        enospc = exc.errno
    snap = st.snapshot()
    receipt_path = sb.parent / 'main_fs_failure_receipt.json'
    tgt, errs = r.persist_failure_receipt(receipt_path, {'state': 'FAILED', 'note': 'tmpfs full'}, storage=st)
    scratch_tests['tmpfs_4m_hard_bound_and_main_receipt'] = dict(
        mounted_total=info['total_bytes'], enospc_errno=enospc,
        enospc_is_enospc=(enospc == errno.ENOSPC),
        main_logical=snap['logical_bytes'], main_allocated=snap['allocated_bytes'],
        scratch_used=snap['bounded_git_scratch']['used_bytes'],
        receipt_written=(str(tgt) == str(receipt_path)), receipt_errors=errs,
        receipt_state=json.loads(receipt_path.read_bytes())['state'])
finally:
    subprocess.run(['umount', str(sb)], check=True)
    scratch_tests['mounts_left_1'] = [l for l in Path('/proc/mounts').read_text().splitlines() if str(sb) in l]

# 8b) production unbounded scratch rejected; prewrite reserve on 4 MiB rejected
st_plain = r.RunStorage()
try:
    Publisher(r.PUBLICATION_URL, 'run/uh2-origin200-dv12', None, WORK / 'no_bounded_work', st_plain,
              r.ROOT_SHA, r.SEGMENT_SIZE, 'dv12probe', allow_production=True, initial_state_head='a' * 64)
    reject_unbounded = None
except RuntimeError as exc:
    reject_unbounded = str(exc)
sb2 = Path(tempfile.mkdtemp(prefix='d-v12-tmpfs2-', dir=WORK)) / 'scratch'
r.ensure_bounded_git_scratch(sb2, [sb2.parent], 4 << 20)
try:
    st2 = r.RunStorage(bounded_scratch_root=sb2, bounded_scratch_cap=4 << 20)
    bare2 = sb2.parent / 'bare.git'
    bare2.mkdir()
    git(bare2, 'init', '--bare', '-q')
    work2 = sb2 / 'work'
    p2b = Publisher(r.PUBLICATION_URL, 'run/uh2-origin200-dv12', None, work2, st2,
                    r.ROOT_SHA, r.SEGMENT_SIZE, 'dv12probe', allow_production=True,
                    initial_state_head='a' * 64)
    og = p2b.git

    def local_git(*args, cwd=None, env=None):
        a = list(args)
        if a[:4] == ['remote', 'add', 'origin', r.PUBLICATION_URL]:
            a[3] = bare2.as_uri()
        return og(*a, cwd=cwd, env=env)

    p2b.git = local_git
    err_res = None
    try:
        p2b.initialize()
        raise AssertionError('tiny tmpfs reserve accepted')
    except RuntimeError as exc:
        err_res = str(exc)
    scratch_tests['production_unbounded_rejected'] = reject_unbounded
    scratch_tests['prewrite_reserve_on_4m'] = dict(
        error=err_res, reserve_bytes=pub.git_segment_reserve(r.SEGMENT_SIZE),
        scratch_total=st2.snapshot()['bounded_git_scratch']['total_bytes'],
        ref_created=(git(bare2, 'rev-parse', '--verify', 'refs/heads/run/uh2-origin200-dv12', check=False)[0] == 0),
        initialize_dir_exists=(work2 / 'initialize').exists(),
        publisher_failed=p2b.failed,
        main_logical=st2.snapshot()['logical_bytes'],
        main_allocated=st2.snapshot()['allocated_bytes'])
finally:
    subprocess.run(['umount', str(sb2)], check=True)
    scratch_tests['mounts_left_2'] = [l for l in Path('/proc/mounts').read_text().splitlines() if str(sb2) in l]

# 8c) production initialize succeeds on 24 MiB tmpfs, main ledger 0, state UNARMED
sb3 = Path(tempfile.mkdtemp(prefix='d-v12-tmpfs3-', dir=WORK)) / 'scratch'
info3 = r.ensure_bounded_git_scratch(sb3, [sb3.parent], 24 << 20)
try:
    st3 = r.RunStorage(bounded_scratch_root=sb3, bounded_scratch_cap=24 << 20)
    bare3 = sb3.parent / 'bare.git'
    bare3.mkdir()
    git(bare3, 'init', '--bare', '-q')
    git(bare3, 'config', 'uploadpack.allowFilter', 'true')
    git(bare3, 'config', 'uploadpack.allowAnySHA1InWant', 'true')
    work3 = sb3 / 'work'
    p3b = Publisher(r.PUBLICATION_URL, 'run/uh2-origin200-dv12init', None, work3, st3,
                    r.ROOT_SHA, r.SEGMENT_SIZE, 'dv12init', allow_production=True,
                    initial_state_head='b' * 64)
    og3 = p3b.git

    def local_git3(*args, cwd=None, env=None):
        a = list(args)
        if a[:4] == ['remote', 'add', 'origin', r.PUBLICATION_URL]:
            a[3] = bare3.as_uri()
        return og3(*a, cwd=cwd, env=env)

    p3b.git = local_git3
    init_err = None
    try:
        init_sha = p3b.initialize()
    except Exception as exc:
        init_err = type(exc).__name__ + ':' + str(exc)
        init_sha = None
    snap3 = st3.snapshot()
    tip3b = git(bare3, 'ls-remote', '--heads', bare3.as_uri(), 'refs/heads/run/uh2-origin200-dv12init')[1]
    scratch_tests['production_initialize_24m_tmpfs'] = dict(
        error=init_err, init_sha=init_sha,
        remote_ls_remote=tip3b, initialized=p3b.initialized,
        state_phase=(p3b.read_state(p3b.work / 'initialize_readback')['phase'] if init_err is None else None),
        main_logical=snap3['logical_bytes'], main_allocated=snap3['allocated_bytes'],
        scratch_total=snap3['bounded_git_scratch']['total_bytes'],
        scratch_used=snap3['bounded_git_scratch']['used_bytes'],
        bounds_ok=max(snap3['logical_bytes'], snap3['allocated_bytes']) <= st3.limit - st3.receipt_reserve)
finally:
    subprocess.run(['umount', str(sb3)], check=True)
    scratch_tests['mounts_left_3'] = [l for l in Path('/proc/mounts').read_text().splitlines() if str(sb3) in l]

# 8d) filter-unsupported server refusal
fx8 = n_seg('filter_fallback', allow_filter=False)
p8 = fx8['p']
err_filter = None
try:
    p8.publish(fx8['local'], fx8['cold'], 1, arc, fx8['alloc'])
    raise AssertionError('filter fallback accepted')
except RuntimeError as exc:
    err_filter = str(exc)
scratch_tests['filter_fallback_refused'] = dict(
    error=err_filter, remote_ref_unchanged=(remote_tip(fx8) == fx8['expected']),
    p_failed=p8.failed, p_seq=p8.seq,
    receipts_dir_exists=(fx8['base'] / 'receipts').exists(),
    scratch_retained=(fx8['base'] / 'scratch' / 'segment_00001').exists())
results['bounded_scratch_and_filter'] = scratch_tests

# ---------------------------------------------------------------------------
# 9. Capacity arithmetic.
# ---------------------------------------------------------------------------
single = r.BUDGET * sum(r.CAPS.values())
dual = 2 * single
results['capacity_arithmetic'] = dict(
    budget=r.BUDGET, segment_size=r.SEGMENT_SIZE, caps=r.CAPS,
    single=single, dual=dual, storage_bound=r.STORAGE_BOUND,
    dual_exceeds_bound_by=dual - r.STORAGE_BOUND,
    git_scratch_fs_bytes=r.GIT_SCRATCH_FS_BYTES,
    per_segment_git_reserve=pub.git_segment_reserve(r.SEGMENT_SIZE),
    init_reserve=pub.GIT_INIT_RESERVE, receipt_reserve=r.RECEIPT_RESERVE,
    matches_preflight_constants=(
        single == 6171590656 and dual == 12343181312 and r.STORAGE_BOUND == 9546563584
        and dual - r.STORAGE_BOUND == 2796617728 and r.GIT_SCRATCH_FS_BYTES == 536870912),
)

out = dict(schema='D_UH2_V16_REGRESSION_INDEPENDENT_TESTS_1',
           reviewed_commit='acaf897858ca97b9e10deaf4b86285fa2992f4bd',
           reviewed_hashes={p: sha((CODE / p).read_bytes()) for p in (
               'uh2_origin200_long_runner.py', 'uh2_i08_segment_publication.py',
               'verify_uh2_origin200_long_runner.py', 'verify_uh2_i08_segment_integration_v11.py')},
           native_calls=len(forbidden), guard_u1r_calls=guard_seen,
           real_global_claim_created=False, production_ref_created=False, real_remote_contact=False,
           results=results)
sys.setprofile(None)
assert not os.path.lexists(r.GLOBAL_CLAIM_PATH)
print(json.dumps(out, sort_keys=True, indent=2))
