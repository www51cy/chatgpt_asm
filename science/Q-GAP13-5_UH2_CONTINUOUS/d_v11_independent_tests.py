#!/usr/bin/env python3
"""Independent D audit tests for UH2 v11 exact commit f630cb86.

Zero native calls. file:// disposable Git repos only. No real claim,
no production ref, no real D/user credential. Tests target the three v10 P0
items, the pre-push ordering question, capacity arithmetic and tmpfs isolation.
"""
import errno, hashlib, json, os, shutil, stat, subprocess, sys, tempfile
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

BASE = Path('/root/uh2_v11_isolated')
CODE = BASE / 'science/Q-GAP13-5_UH2_CONTINUOUS'
WORK = Path('/root/d_v11_audit/work')
sys.path.insert(0, str(CODE))
os.environ['GIT_ALLOW_PROTOCOL'] = 'file'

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

assert r.sha(Path(r.__file__).read_bytes()) == '4e5054b90d7eb94aa528d0245a2f789c65b85edc2d0afd791bff550ff5062ecd'
assert hashlib.sha256(Path(pub.__file__).read_bytes()).hexdigest() == '133312d62b88e08ddd1e05fb79e17decec5014193eab9b3776567f84c921545e'
assert not os.path.lexists(r.GLOBAL_CLAIM_PATH)


def sha(b):
    return hashlib.sha256(b).hexdigest()


def git(cwd, *args, raw=False, timeout=120):
    env = dict(os.environ, GIT_TERMINAL_PROMPT='0', GIT_ALLOW_PROTOCOL='file')
    p = subprocess.run(['git', '-c', 'gc.auto=0', '-C', str(cwd), *args],
                       capture_output=True, timeout=timeout, env=env)
    if p.returncode:
        raise RuntimeError(str(args[:2]) + ': ' + p.stderr.decode(errors='replace')[:500])
    return p.stdout if raw else p.stdout.decode().strip()


def two_seg(tag, allow_filter=True, size=1, n=2):
    """Isolated two-segment fixture from archived JCC1b units (file:// only)."""
    base = Path(tempfile.mkdtemp(prefix='d-v11-' + tag + '-', dir=WORK))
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
    git(seed, 'commit', '-qm', 'D v11 isolated fixture')
    expected = git(seed, 'rev-parse', 'HEAD')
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
    return git(fx['bare'], 'rev-parse', fx['ref'])

results = {}

# ---------------------------------------------------------------------------
# 1. v10 cross-segment old-object corruption at (pre-existing) transition time
# ---------------------------------------------------------------------------
fx = two_seg('old_object')
p = fx['p']
p.publish(fx['local'], fx['cold'], 1, arc, fx['alloc'])
first_pub = p.expected
first_receipt = (fx['base'] / 'receipts' / 'segment_00001.json').read_bytes()
orig_trans = p.transition
inj = {}


def corrupt_before_transition(state, extra, label):
    if state.get('phase') == 'STAGED' and state.get('seq') == 2:
        p.git('sparse-checkout', 'set', '--no-cone', '/' + STATE,
              '/data/segment_00001/**', '/data/segment_00002/**', cwd=p.writer)
        target = next(iter(sorted((p.writer / 'data/segment_00001/objects').iterdir())))
        raw = target.read_bytes()
        assert sha(raw) == target.name and raw
        changed = bytes([raw[0] ^ 1]) + raw[1:]
        target.write_bytes(changed)
        inj.update(path=str(target.relative_to(p.writer)), expected_sha256=sha(raw),
                   changed_sha256=sha(changed), bytes=len(raw))
    return orig_trans(state, extra, label)


p.transition = corrupt_before_transition
err_old = None
try:
    p.publish(fx['local'], fx['cold'], 2, arc, fx['alloc'])
    raise AssertionError('old-object corruption accepted')
except RuntimeError as exc:
    err_old = str(exc)
tip_after = remote_tip(fx)
results['old_object_existing_drift'] = dict(
    error=err_old, rejected_before_push=tip_after == first_pub,
    remote_tip_unchanged=tip_after == first_pub, remote_tip=tip_after, first_pub=first_pub,
    p_failed=p.failed, p_seq=p.seq, receipts_count=len(p.receipts),
    receipt2_exists=(fx['base'] / 'receipts' / 'segment_00002.json').exists(),
    first_receipt_unchanged=(fx['base'] / 'receipts' / 'segment_00001.json').read_bytes() == first_receipt,
    injected=inj,
    scratch_retained=(fx['base'] / 'scratch' / 'segment_00002').is_dir(),
)

# ---------------------------------------------------------------------------
# 2. Untracked stray file in writer/data: pre-check ignores untracked; cas
#    stages/commits/PUSHES before the STAGED diff whitelist rejects.
# ---------------------------------------------------------------------------
fx2 = two_seg('untracked_stage')
p2 = fx2['p']
p2.publish(fx2['local'], fx2['cold'], 1, arc, fx2['alloc'])
first_pub2 = p2.expected
orig_trans2 = p2.transition


def add_stray(state, extra, label):
    if state.get('phase') == 'STAGED' and state.get('seq') == 2:
        # Untracked file inside the writer's sparse-checkout segment cone:
        # invisible to `git diff --name-only HEAD`, but staged by `git add -- data`.
        d = p2.writer / 'data' / 'segment_00002'
        d.mkdir(parents=True, exist_ok=True)
        (d / 'unexpected_probe.bin').write_bytes(b'stray-probe')
    return orig_trans2(state, extra, label)


p2.transition = add_stray
err_stray = None
try:
    p2.publish(fx2['local'], fx2['cold'], 2, arc, fx2['alloc'])
    raise AssertionError('stray untracked file accepted')
except RuntimeError as exc:
    err_stray = str(exc)
tip_stray = remote_tip(fx2)
state_stray = json.loads(git(fx2['bare'], 'show', tip_stray + ':' + STATE))
diff_stray = git(fx2['bare'], 'diff', '--name-status', first_pub2, tip_stray).splitlines()
results['stray_untracked_pushed_then_rejected'] = dict(
    error=err_stray, remote_tip_before=first_pub2, remote_tip_after=tip_stray,
    remote_tip_moved=tip_stray != first_pub2, remote_state_phase=state_stray.get('phase'),
    remote_state_seq=state_stray.get('seq'),
    stray_in_remote_commit=any('unexpected_probe.bin' in line for line in diff_stray),
    allowed_shape_violated_after_push=any('unexpected_probe.bin' in line for line in diff_stray),
    diff_lines=diff_stray, p_failed=p2.failed, p_seq=p2.seq,
    receipts_count=len(p2.receipts),
    scratch_retained=(fx2['base'] / 'scratch' / 'segment_00002').is_dir(),
)

# ---------------------------------------------------------------------------
# 3. Fault/change injected in the window AFTER the working-tree pre-check and
#    BEFORE cas commits/pushes: cas pushes old-segment corruption; only the
#    post-push diff whitelist notices. Demonstrates check is not pre-push.
# ---------------------------------------------------------------------------
fx3 = two_seg('postcheck_window')
p3 = fx3['p']
p3.publish(fx3['local'], fx3['cold'], 1, arc, fx3['alloc'])
first_pub3 = p3.expected
orig_git3 = p3.git
armed = {'on': False, 'done': False}
inj3 = {}


def wrapper_git(*args, cwd=None, env=None):
    if armed['on'] and not armed['done'] and args == ('diff', '--name-only', 'HEAD'):
        out = orig_git3(*args, cwd=cwd, env=env)  # clean pre-check result
        # State change in the interval before cas commits/pushes.
        orig_git3('sparse-checkout', 'set', '--no-cone', '/' + STATE,
                  '/data/segment_00001/**', '/data/segment_00002/**', cwd=p3.writer)
        target = next(iter(sorted((p3.writer / 'data/segment_00001/objects').iterdir())))
        raw = target.read_bytes()
        assert sha(raw) == target.name and raw
        changed = bytes([raw[0] ^ 1]) + raw[1:]
        target.write_bytes(changed)
        inj3.update(path=str(target.relative_to(p3.writer)), expected_sha256=sha(raw),
                    changed_sha256=sha(changed), bytes=len(raw))
        armed['done'] = True
        return out
    return orig_git3(*args, cwd=cwd, env=env)


p3.git = wrapper_git
armed['on'] = True
err3 = None
try:
    p3.publish(fx3['local'], fx3['cold'], 2, arc, fx3['alloc'])
    raise AssertionError('post-precheck corruption accepted')
except RuntimeError as exc:
    err3 = str(exc)
armed['on'] = False
tip3 = remote_tip(fx3)
state3 = json.loads(git(fx3['bare'], 'show', tip3 + ':' + STATE))
diff3 = git(fx3['bare'], 'diff', '--name-status', first_pub3, tip3).splitlines()
old_blob_tip = git(fx3['bare'], 'show', tip3 + ':' + inj3['path'], raw=True) if inj3 else b''
manifest3 = json.loads(git(fx3['bare'], 'show', tip3 + ':data/segment_00001/manifest.json'))
old_manifest_sha_set = {h for f in manifest3['files'] for h in f['chunks']}
results['old_object_change_between_precheck_and_push'] = dict(
    error=err3, remote_tip_before=first_pub3, remote_tip_after=tip3,
    remote_tip_moved=tip3 != first_pub3, remote_state_phase=state3.get('phase'),
    remote_state_seq=state3.get('seq'),
    old_path_in_pushed_diff=any(inj3.get('path', '###') in line for line in diff3),
    remote_old_blob_sha256=sha(old_blob_tip) if old_blob_tip else None,
    expected_old_sha256=inj3.get('expected_sha256'),
    old_blob_corrupted_on_remote=bool(old_blob_tip) and sha(old_blob_tip) == inj3.get('changed_sha256'),
    manifest_expected_old_sha_present=inj3.get('expected_sha256') in old_manifest_sha_set,
    injected=inj3, diff_lines=diff3, p_failed=p3.failed, p_seq=p3.seq,
    receipts_count=len(p3.receipts),
    scratch_retained=(fx3['base'] / 'scratch' / 'segment_00002').is_dir(),
)

# ---------------------------------------------------------------------------
# 4. Terminal receipt chain checks read actual disk receipts + remote tip
# ---------------------------------------------------------------------------
fx4 = two_seg('terminal_chain')
p4 = fx4['p']
p4.publish(fx4['local'], fx4['cold'], 1, arc, fx4['alloc'])
p4.publish(fx4['local'], fx4['cold'], 2, arc, fx4['alloc'])
base_term = p4.verify_terminal(fx4['local'], 2)
assert base_term['terminal_complete'] is True and base_term['complete'] is True
rx1 = fx4['base'] / 'receipts' / 'segment_00001.json'
rx2 = fx4['base'] / 'receipts' / 'segment_00002.json'
rx1_bytes = rx1.read_bytes()
rx2_bytes = rx2.read_bytes()
term = {}

# a) delete receipt 1
rx1.unlink()
t = p4.verify_terminal(fx4['local'], 2)
term['delete_first'] = dict(terminal_complete=t['terminal_complete'], complete=t['complete'],
                            chain_valid=t['chain_valid'], missing_first=t['missing_first'],
                            present_count=t['present_count'], remote_matches_expected=t['remote_matches_expected'])
rx1.write_bytes(rx1_bytes)

# b) flip one byte in receipt 2 (keeping valid JSON shape by replacing a hex digit)
flipped = bytes([rx2_bytes[0] ^ 0x20]) + rx2_bytes[1:] if rx2_bytes[0] ^ 0x20 != rx2_bytes[0] else b' ' + rx2_bytes[1:]
rx2.write_bytes(flipped)
t = p4.verify_terminal(fx4['local'], 2)
term['byte_flip'] = dict(terminal_complete=t['terminal_complete'], complete=t['complete'],
                         chain_valid=t['chain_valid'], error_count=t['error_count'],
                         errors_first=t['errors_first'][:2])
rx2.write_bytes(rx2_bytes)

# c) unexpected extra receipt file
extra = fx4['base'] / 'receipts' / 'segment_99999.json'
extra.write_bytes(b'{"extra":1}\n')
t = p4.verify_terminal(fx4['local'], 2)
term['unexpected_file'] = dict(terminal_complete=t['terminal_complete'], complete=t['complete'],
                               unexpected_files=t['unexpected_files'],
                               errors_first=t['errors_first'][:2])
extra.unlink()

# d) truncated receipt
rx2.write_bytes(rx2_bytes[:10])
t = p4.verify_terminal(fx4['local'], 2)
term['truncated'] = dict(terminal_complete=t['terminal_complete'], complete=t['complete'],
                         chain_valid=t['chain_valid'], missing_first=t['missing_first'],
                         error_count=t['error_count'])
rx2.write_bytes(rx2_bytes)

# e) expected segment count mismatch (short receipt set for expected 3)
t = p4.verify_terminal(fx4['local'], 3)
term['expected_count_mismatch'] = dict(terminal_complete=t['terminal_complete'],
                                       complete=t['complete'], missing_first=t['missing_first'],
                                       present_count=t['present_count'])
# f) remote tip moved to earlier commit while disk receipts intact
tip_before = p4.expected
first_commit = json.loads(rx1_bytes)['published']
git(fx4['bare'], 'update-ref', fx4['ref'], first_commit)
t = p4.verify_terminal(fx4['local'], 2)
term['remote_tip_moved_back'] = dict(terminal_complete=t['terminal_complete'],
                                     remote_tip=t['remote_tip'], expected_tip=t['expected_tip'],
                                     remote_matches_expected=t['remote_matches_expected'],
                                     complete=t['complete'])
# g) remote ref missing
git(fx4['bare'], 'update-ref', '-d', fx4['ref'])
t = p4.verify_terminal(fx4['local'], 2)
term['remote_ref_missing'] = dict(terminal_complete=t['terminal_complete'], remote_tip=t['remote_tip'],
                                  remote_error=t['remote_error'], complete=t['complete'])
# restore ref to final tip for summary sanity
git(fx4['bare'], 'update-ref', fx4['ref'], tip_before)
s_final = p4.summary(fx4['local'], 2)
term['healthy_after_restore'] = dict(terminal_complete=p4.verify_terminal(fx4['local'], 2)['terminal_complete'],
                                     summary_receipt_count=s_final['receipt_count'],
                                     summary_chain_valid=s_final['receipt_chain']['chain_valid'])
results['terminal_receipt_chain'] = term

# ---------------------------------------------------------------------------
# 5. Bounded tmpfs scratch isolation, filter-fallback refusal, prewrite reserve
# ---------------------------------------------------------------------------
scratch_tests = {}
sb = Path(tempfile.mkdtemp(prefix='d-v11-tmpfs-', dir=WORK)) / 'scratch'
info = r.ensure_bounded_git_scratch(sb, [sb.parent], 4 << 20)
try:
    st = r.RunStorage(bounded_scratch_root=sb, bounded_scratch_cap=4 << 20)
    before = st.snapshot()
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
    scratch_tests['tmpfs_hard_bound_and_main_receipt'] = dict(
        mounted_total=info['total_bytes'], declared_cap=4 << 20,
        enospc_errno=enospc, enospc_is_enospc=(enospc == errno.ENOSPC),
        main_logical=snap['logical_bytes'], main_allocated=snap['allocated_bytes'],
        scratch_used=snap['bounded_git_scratch']['used_bytes'],
        scratch_total=snap['bounded_git_scratch']['total_bytes'],
        receipt_written=str(tgt) == str(receipt_path), receipt_errors=errs,
        receipt_state=json.loads(receipt_path.read_bytes())['state'],
    )
finally:
    subprocess.run(['umount', str(sb)], check=True)
    scratch_tests['mounts_left_after_test'] = [l for l in Path('/proc/mounts').read_text().splitlines() if str(sb) in l]

# 5b) production Publisher requires bounded scratch filesystem + prewrite reservation
st_plain = r.RunStorage()
try:
    Publisher(r.PUBLICATION_URL, 'run/uh2-origin200-dv11', None, WORK / 'no_bounded_work', st_plain,
              r.ROOT_SHA, r.SEGMENT_SIZE, 'dv11probe', allow_production=True, initial_state_head='a' * 64)
    reject_unbounded = None
except RuntimeError as exc:
    reject_unbounded = str(exc)

sb2 = Path(tempfile.mkdtemp(prefix='d-v11-tmpfs2-', dir=WORK)) / 'scratch'
r.ensure_bounded_git_scratch(sb2, [sb2.parent], 4 << 20)
try:
    st2 = r.RunStorage(bounded_scratch_root=sb2, bounded_scratch_cap=4 << 20)
    bare2 = sb2.parent / 'bare.git'
    bare2.mkdir()
    git(bare2, 'init', '--bare', '-q')
    work2 = sb2 / 'work'
    p2b = Publisher(r.PUBLICATION_URL, 'run/uh2-origin200-dv11', None, work2, st2,
                    r.ROOT_SHA, r.SEGMENT_SIZE, 'dv11probe', allow_production=True,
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
    ref_exists = subprocess.run(['git', '-C', str(bare2), 'rev-parse', '--verify',
                                 'refs/heads/run/uh2-origin200-dv11'],
                                capture_output=True).returncode == 0
    scratch_tests['production_unbounded_rejected'] = reject_unbounded
    scratch_tests['prewrite_reserve_against_tmpfs'] = dict(
        error=err_res, reserve_bytes=pub.git_segment_reserve(r.SEGMENT_SIZE),
        scratch_total=st2.snapshot()['bounded_git_scratch']['total_bytes'],
        ref_created=ref_exists, initialize_dir_exists=(work2 / 'initialize').exists(),
        publisher_failed=p2b.failed,
        main_logical=st2.snapshot()['logical_bytes'],
        main_allocated=st2.snapshot()['allocated_bytes'],
    )
finally:
    subprocess.run(['umount', str(sb2)], check=True)
    scratch_tests['mounts_left_after_test2'] = [l for l in Path('/proc/mounts').read_text().splitlines() if str(sb2) in l]

# 5c) filter-unsupported server: v11 must refuse degraded full-history fetch
fx5 = two_seg('filter_fallback', allow_filter=False)
p5 = fx5['p']
err_filter = None
try:
    p5.publish(fx5['local'], fx5['cold'], 1, arc, fx5['alloc'])
    raise AssertionError('filter fallback accepted')
except RuntimeError as exc:
    err_filter = str(exc)
scratch_tests['filter_fallback_refused'] = dict(
    error=err_filter, remote_ref_unchanged=remote_tip(fx5) == fx5['expected'],
    p_failed=p5.failed, p_seq=p5.seq, receipts_dir_exists=(fx5['base'] / 'receipts').exists(),
    scratch_retained=(fx5['base'] / 'scratch' / 'segment_00001').exists(),
)
results['bounded_scratch_and_filter'] = scratch_tests

# ---------------------------------------------------------------------------
# 6. Capacity arithmetic and declared boundary
# ---------------------------------------------------------------------------
single = r.BUDGET * sum(r.CAPS.values())
dual = 2 * single
results['capacity_arithmetic'] = dict(
    budget=r.BUDGET, segment_size=r.SEGMENT_SIZE, caps=r.CAPS,
    single=single, dual=dual, storage_bound=r.STORAGE_BOUND,
    dual_exceeds_bound_by=dual - r.STORAGE_BOUND,
    git_scratch_fs_bytes=r.GIT_SCRATCH_FS_BYTES,
    per_segment_git_reserve=pub.git_segment_reserve(r.SEGMENT_SIZE),
    init_reserve=pub.GIT_INIT_RESERVE,
    receipt_reserve=r.RECEIPT_RESERVE,
    matches_preflight_constants=(
        single == 6171590656 and dual == 12343181312 and r.STORAGE_BOUND == 9546563584
        and dual - r.STORAGE_BOUND == 2796617728 and r.GIT_SCRATCH_FS_BYTES == 536870912),
)

out = dict(schema='D_UH2_V11_INDEPENDENT_TESTS_1',
           reviewed_commit='f630cb86c4f44a6f09b25ca31f6b092cb1667da5',
           reviewed_hashes={p: sha((CODE / p).read_bytes()) for p in (
               'uh2_origin200_long_runner.py', 'uh2_i08_segment_publication.py',
               'verify_uh2_origin200_long_runner.py', 'verify_uh2_i08_segment_integration_v11.py')},
           native_calls=len(forbidden), guard_u1r_calls=guard_seen,
           real_global_claim_created=False, production_ref_created=False, real_remote_contact=False,
           results=results)
sys.setprofile(None)
assert not os.path.lexists(r.GLOBAL_CLAIM_PATH)
print(json.dumps(out, sort_keys=True, indent=2))
