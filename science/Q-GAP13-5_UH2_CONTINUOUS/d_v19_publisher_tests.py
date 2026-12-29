#!/usr/bin/env python3
"""Independent D publisher/cache/recovery tests for v19 candidate. Zero native transitions."""
import copy, errno, json, os, shutil, subprocess, sys, traceback, types, zlib
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, '/root/d_v19_audit/scripts')
import d19_helpers as H
from d19_helpers import archive, pub, r, sha, canon

BASE = Path('/root/d_v19_audit/indep_pub_work')
if BASE.exists():
    shutil.rmtree(BASE)
BASE.mkdir(parents=True)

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
        print('PASS', name, json.dumps(res, sort_keys=True)[:500], flush=True)
    except Exception as e:
        errors[name] = {'error': repr(e), 'traceback': traceback.format_exc()}
        print('FAIL', name, repr(e), flush=True)

# ---------------- Test 1: multi-segment tree cache and fresh independence ----------------
def test_normal_cache_multi():
    fx = H.cache_fixture(BASE, 'normal-cache', n_units=10, size=2)
    p = fx['make_pub'](fx['scratch'], fx['storage'], fx['receipts'])
    p.initialize()
    cache_path = p.cache_path
    fresh_records = []
    chunk_oid_set = set()
    orig_fresh = p.fresh
    def hooked_fresh(d, expected, seg, base=None):
        orig_fresh(d, expected, seg, base=base)
        alt = (d / '.git/objects/info/alternates')
        sh = (d / '.git/shallow')
        inv = H.own_objects(d)
        counts = {}
        for t in inv.values(): counts[t] = counts.get(t, 0) + 1
        rec = dict(name=d.name, expected=expected, base=base, head=H.git_out(d, 'rev-parse', 'HEAD'),
                   alternates=(alt.read_text().strip() if alt.exists() else None),
                   shallow=(sh.read_text().strip() if sh.exists() else None),
                   own_counts=counts, own_total=len(inv))
        mp = d / 'data' / seg / 'manifest.json'
        if mp.exists():
            m = json.loads(mp.read_bytes())
            chunks = []
            missing = []
            for f in m['files']:
                for h in f['chunks']:
                    chunks.append(h)
                    objp = d / 'data' / seg / 'objects' / h
                    if not objp.exists():
                        missing.append(('file_absent', h)); continue
                    oid = H.git_blob_oid(objp.read_bytes())
                    if inv.get(oid) != 'blob': missing.append((h, oid, inv.get(oid)))
            rec.update(manifest_files=len(m['files']), manifest_chunks=len(chunks),
                       manifest_missing_own=len(missing), missing_sample=missing[:3],
                       chunk_oids=sorted(set(H.git_blob_oid((d / 'data' / seg / 'objects' / h).read_bytes())
                                             for f in m['files'] for h in f['chunks']
                                             if (d / 'data' / seg / 'objects' / h).exists())))
            chunk_oid_set.update(rec['chunk_oids'])
        fresh_records.append(rec)
    p.fresh = hooked_fresh
    cache_stats = []
    cache_alt_str = str((cache_path / 'objects').resolve())
    for n in range(1, 6):
        p.publish(fx['local'], fx['cold'], n, archive, fx['storage'])
        inv_cache = H.own_objects(cache_path)
        ccounts = {}
        for t in inv_cache.values(): ccounts[t] = ccounts.get(t, 0) + 1
        cache_bytes = sum(q.stat().st_size for q in cache_path.rglob('*') if q.is_file())
        overlap = sorted(set(inv_cache) & chunk_oid_set)
        assert not overlap, ('payload chunk in cache after segment', n, overlap[:3])
        assert 'blob' not in ccounts, ('blob in cache', n, ccounts)
        cache_stats.append(dict(n=n, seq=p.seq, count=p.count, cache_base=p.cache_base,
                                expected=p.expected, cache_counts=ccounts,
                                cache_total_bytes=cache_bytes,
                                cache_file_count=sum(1 for q in cache_path.rglob('*') if q.is_file()),
                                payload_chunk_overlap=len(overlap)))
    assert all(s['cache_base'] == s['expected'] for s in cache_stats)
    assert len(fresh_records) == 15
    assert [x['name'] for x in fresh_records] == ['writer', 'cold', 'final'] * 5
    # Independent repos: writer uses base==expected; cold/final fetch increment from base.
    for i in range(5):
        w, c, f = fresh_records[3*i:3*i+3]
        for x in (w, c, f):
            assert x['alternates'] == cache_alt_str
            assert x['shallow'] == x['base']
            assert x['head'] == x['expected']
        assert w['base'] == w['expected'] and 'manifest_chunks' not in w
        assert c['base'] == w['expected'] and c['expected'] != c['base']
        assert f['base'] == c['base'] and f['expected'] != f['base']
        for x in (c, f):
            assert x['manifest_chunks'] > 0 and x['manifest_missing_own'] == 0, x
            assert x['own_counts'].get('blob', 0) >= x['manifest_chunks']
    # Check fresh repo growth bounded (not re-downloading all history)
    cold_totals = [fresh_records[3*i+1]['own_total'] for i in range(5)]
    final_totals = [fresh_records[3*i+2]['own_total'] for i in range(5)]
    assert max(cold_totals + final_totals) < 120, (cold_totals, final_totals)
    assert cold_totals[-1] <= cold_totals[0] + 15 and final_totals[-1] <= final_totals[0] + 15
    la = archive.audit(fx['local'], fx['root'], 10, p.head)
    ra = archive.audit(fx['cold'], fx['root'], 10, p.head)
    assert la == ra and la['verified'] == la['closed'] == 10 and la['tail'] is None
    term = p.verify_terminal(fx['local'], 5)
    assert term['terminal_complete'] and term['complete']
    objtypes = H.git_out(cache_path, 'cat-file', '--batch-all-objects', '--batch-check=%(objecttype)').split()
    assert objtypes and 'blob' not in objtypes
    return dict(cache_stats=cache_stats, fresh_cold_totals=cold_totals, fresh_final_totals=final_totals,
                writer_totals=[fresh_records[3*i]['own_total'] for i in range(5)],
                fresh_sample=[{k: v for k, v in x.items() if k != 'chunk_oids'} for x in fresh_records[:3]],
                cache_catfile_types=sorted(set(objtypes)), terminal_complete=term['terminal_complete'])

# ---------------- Test 2: loose remote payload/STATE corruption pre/post ----------------
def test_loose_corruption():
    out = {}
    for mode in ('pre', 'post', 'state_post'):
        fx = H.cache_fixture(BASE, 'atk-' + mode, n_units=8, size=4, loose=True)
        pa = fx['make_pub'](fx['scratch'], fx['storage'], fx['receipts'])
        pa.initialize()
        pa.publish(fx['local'], fx['cold'], 1, archive, fx['storage'])
        before_base = pa.cache_base
        r1bytes = (fx['receipts'] / 'segment_00001.json').read_bytes()
        used = {}
        def corrupt(tree, kind):
            if kind == 'payload':
                raw = H.git(['ls-tree', '-r', '-z', tree, '--', 'data/segment_00002/objects'], fx['bare']).stdout
                recs = [x for x in raw.split(b'\0') if x]
                meta, _, pathx = recs[0].partition(b'\t')
                oid = meta.split()[2].decode()
            else:
                raw = H.git(['ls-tree', tree, 'data/STATE.json'], fx['bare']).stdout
                meta, pathx = raw.strip().split(b'\t')
                oid = meta.split()[2].decode()
                pathx = b'data/STATE.json'
            obj = fx['bare'] / 'objects' / oid[:2] / oid[2:]
            assert obj.exists(), ('expected loose object', mode, kind, oid)
            old = obj.read_bytes()
            new = zlib.compress(b'blob 1\0X')
            obj.chmod(0o644); obj.write_bytes(new)
            used.update(oid=oid, path=pathx.decode(), old_sha=sha(old), new_sha=sha(new), old_len=len(old), new_len=len(new))
        orig_trans = pa.transition
        def trans(state, extra, label):
            if mode == 'pre' and state.get('phase') == 'PUBLISHED' and state.get('seq') == 2:
                tip = H.git_out(fx['bare'], 'rev-parse', 'refs/heads/' + fx['branch'])
                corrupt(tip, 'payload')
            out_tip = orig_trans(state, extra, label)
            if mode == 'post' and state.get('phase') == 'PUBLISHED' and state.get('seq') == 2:
                corrupt(out_tip, 'payload')
            if mode == 'state_post' and state.get('phase') == 'PUBLISHED' and state.get('seq') == 2:
                corrupt(out_tip, 'state')
            return out_tip
        pa.transition = trans
        err = None
        try:
            pa.publish(fx['local'], fx['cold'], 2, archive, fx['storage'])
            raise AssertionError('corrupted remote accepted ' + mode)
        except RuntimeError as e:
            err = str(e)
        assert 'checkout exit=128' in err, (mode, err)
        assert used and pa.failed and pa.seq == 1 and pa.cache_base == before_base
        assert len(pa.receipts) == 1 and not (fx['receipts'] / 'segment_00002.json').exists()
        assert (fx['receipts'] / 'segment_00001.json').read_bytes() == r1bytes
        cache_inv = H.own_objects(pa.cache_path)
        assert 'blob' not in cache_inv.values(), ('cache cornered blob', mode, cache_inv)
        tip = H.git_out(fx['bare'], 'rev-parse', 'refs/heads/' + fx['branch'])
        rstate = json.loads(H.git(['show', tip + ':data/STATE.json'], fx['bare'], check=False).stdout) if mode != 'state_post' else None
        out[mode] = dict(error=err, oid=used['oid'], path=used['path'], old_sha=used['old_sha'],
                         new_sha=used['new_sha'], cache_base_unchanged=True,
                         publisher_failed=pa.failed, seq=pa.seq,
                         remote_tip=tip, remote_state_phase=(rstate.get('phase') if rstate else 'CORRUPT_STATE_BLOB'),
                         cache_object_types=sorted(set(cache_inv.values())))
    return out

# ---------------- Test 3A: cache_update only after final verify + failure behavior ----------------
def test_cache_update_order():
    fx = H.cache_fixture(BASE, 'cache-update-fail', n_units=4, size=4)
    p = fx['make_pub'](fx['scratch'], fx['storage'], fx['receipts'])
    p.initialize()
    initial_commit = p.expected
    events = []
    orig_vt = p._verify_tree
    def vt(root, *a, **k):
        events.append(('verify', Path(root).name))
        return orig_vt(root, *a, **k)
    def cu(tip):
        events.append(('cache_update', tip))
        raise RuntimeError('INJECTED_CACHE_UPDATE_FAILURE')
    p._verify_tree = vt
    p.cache_update = cu
    err = None
    try:
        p.publish(fx['local'], fx['cold'], 1, archive, fx['storage'])
        raise AssertionError('injected cache_update failure accepted')
    except RuntimeError as e:
        err = str(e)
    assert err == 'INJECTED_CACHE_UPDATE_FAILURE'
    assert events == [('verify', 'writer'), ('verify', 'writer'), ('verify', 'final'), ('cache_update', initial_commit if False else events[-1][1])], events
    assert events[0][0] == events[1][0] == events[2][0] == 'verify' and events[2][1] == 'final'
    assert events[3][0] == 'cache_update'
    assert p.failed and p.seq == 0 and p.count == 0 and not p.receipts
    assert p.cache_base == initial_commit and not p.receipts
    assert not (fx['receipts']).exists()
    tip = H.git_out(fx['bare'], 'rev-parse', 'refs/heads/' + fx['branch'])
    state = json.loads(H.git(['show', tip + ':data/STATE.json'], fx['bare']).stdout)
    assert state['phase'] == 'PUBLISHED' and state['seq'] == 1 and state['count'] == 4
    assert p.expected == tip and tip != initial_commit
    assert (fx['scratch'] / 'work' / 'segment_00001').exists()
    return dict(error=err, events=events, publisher_failed=p.failed, seq=p.seq, count=p.count,
                publisher_expected_advanced_to_published=(p.expected == tip), cache_base_unchanged=True,
                remote_tip=tip, remote_phase=state['phase'], receipts_absent=True,
                scratch_segment_retained=True,
                note='cache_update failure after verified PUBLISHED leaves remote PUBLISHED unreceipted; fail-closed')

# ---------------- Test 3B: pre-push CAS untracked-file whitelist unchanged ----------------
def test_prepush_untracked_rejected():
    fx = H.cache_fixture(BASE, 'cas-untracked', n_units=8, size=4)
    p = fx['make_pub'](fx['scratch'], fx['storage'], fx['receipts'])
    p.initialize(); p.publish(fx['local'], fx['cold'], 1, archive, fx['storage'])
    before_base = p.cache_base
    tip1 = H.git_out(fx['bare'], 'rev-parse', 'refs/heads/' + fx['branch'])
    orig = p.fresh
    def hooked(d, expected, seg, base=None):
        orig(d, expected, seg, base=base)
        if d.name == 'writer' and seg == 'segment_00002':
            q = d / 'data' / 'segment_00002'
            q.mkdir(parents=True, exist_ok=True)
            (q / 'extra.bin').write_bytes(b'not-allowed')
    p.fresh = hooked
    err = None
    try:
        p.publish(fx['local'], fx['cold'], 2, archive, fx['storage'])
        raise AssertionError('untracked extra path accepted')
    except RuntimeError as e:
        err = str(e)
    assert 'writer not clean before transition' in err, err
    tip_after = H.git_out(fx['bare'], 'rev-parse', 'refs/heads/' + fx['branch'])
    assert tip_after == tip1
    assert p.failed and p.seq == 1 and p.cache_base == before_base
    assert sorted(x.name for x in fx['receipts'].iterdir()) == ['segment_00001.json']
    state = json.loads(H.git(['show', tip_after + ':data/STATE.json'], fx['bare']).stdout)
    assert state['phase'] == 'PUBLISHED' and state['seq'] == 1
    return dict(error=err, remote_tip_unchanged=True, remote_seq=state['seq'], receipts_unchanged=True,
                cache_base_unchanged=True)

# ---------------- Test 3C: transient retry only for read-only git fetch/ls-remote/checkout/show ----------------
def test_transient_retry():
    fx = H.cache_fixture(BASE, 'retry', n_units=2, size=2)
    p = fx['make_pub'](fx['scratch'], fx['storage'], fx['receipts'])
    p.initialize()
    p_test = object.__new__(pub.Publisher)
    p_test.allow_production = False
    p_test.work = p.work
    calls = []
    script = []
    def fake_run(cmd, cwd=None, env=None, stdout=None, stderr=None, timeout=None):
        calls.append({'cmd': list(cmd), 'timeout': timeout, 'cwd': str(cwd) if cwd else None})
        rc, out, err = script.pop(0)
        if rc == 'TIMEOUT':
            raise subprocess.TimeoutExpired(cmd, timeout)
        return types.SimpleNamespace(returncode=rc, stdout=out, stderr=err)
    out = {}
    with patch.object(pub.subprocess, 'run', side_effect=fake_run), patch('time.sleep', lambda s: None):
        # fetch succeeds after 2 transient failures (3 attempts, timeout 1800)
        calls.clear(); script[:] = [(128, b'', b'fatal: unable to access url: Connection timed out'),
                                    (128, b'', b'fatal: TLS connection reset by peer'),
                                    (0, b'ok\n', b'')]
        val = p.git('fetch', '--filter=blob:none', 'origin', 'refs/heads/x', cwd=p.work)
        assert val == 'ok' and len(calls) == 3 and [c['timeout'] for c in calls] == [1800, 1800, 1800]
        out['fetch_transient_then_ok'] = len(calls)
        # fetch exhausts 3 failures
        calls.clear(); script[:] = [(128, b'', b'fatal: unable to access url: Connection timed out')] * 3
        try: p.git('fetch', 'origin', 'r', cwd=p.work); raise AssertionError('fetch retry exhausted accepted')
        except RuntimeError as e: out['fetch_exhausted_error'] = str(e)
        assert len(calls) == 3
        # ls-remote retries and timeout 600
        calls.clear(); script[:] = [(128, b'', b'fatal: unable to access: timed out'),
                                    (0, b'deadbeef\n', b'')]
        # note second response never reached because needs 3? first transient -> retry; second success -> returns
        assert p.git('ls-remote', '--heads', 'origin', 'r', cwd=p.work) == 'deadbeef'
        assert len(calls) == 2 and [c['timeout'] for c in calls] == [600, 600]
        out['ls_remote_transient_then_ok'] = len(calls)
        # checkout retries timeout 1800
        calls.clear(); script[:] = [(128, b'', b'fatal: early EOF'), (0, b'', b'')]
        assert p.git('checkout', '--detach', 'x', cwd=p.work) == ''
        assert len(calls) == 2 and [c['timeout'] for c in calls] == [1800, 1800]
        out['checkout_transient_then_ok'] = len(calls)
        # show (git_raw) retries timeout 1800
        calls.clear(); script[:] = [(128, b'', b'fatal: remote end hung up unexpectedly'), (0, b'STATEBYTES', b'')]
        raw = p.git_raw('show', 'x:data/STATE.json', cwd=p.work)
        assert raw == b'STATEBYTES' and len(calls) == 2 and [c['timeout'] for c in calls] == [1800, 1800]
        out['show_transient_then_ok'] = len(calls)
        # push not retried
        calls.clear(); script[:] = [(128, b'', b'fatal: unable to access: Connection timed out')]
        try: p.git('push', 'origin', 'HEAD:refs/heads/x', cwd=p.work); raise AssertionError('push retry accepted')
        except RuntimeError as e: out['push_error'] = str(e)
        assert len(calls) == 1
        # commit not retried
        calls.clear(); script[:] = [(128, b'', b'fatal: unable to access: Connection timed out')]
        try: p.git('commit', '-m', 'x', cwd=p.work); raise AssertionError('commit retry accepted')
        except RuntimeError as e: out['commit_error'] = str(e)
        assert len(calls) == 1
        # status (git_raw) not retried
        calls.clear(); script[:] = [(128, b'', b'fatal: unable to access: timed out')]
        try: p.git_raw('status', '--porcelain', cwd=p.work); raise AssertionError('status retry accepted')
        except RuntimeError as e: out['status_error'] = str(e)
        assert len(calls) == 1
        # non-transient fetch not retried
        calls.clear(); script[:] = [(128, b'', b'fatal: repository not found')]
        try: p.git('fetch', 'origin', 'r', cwd=p.work); raise AssertionError('fatal fetch retry accepted')
        except RuntimeError as e: out['nontransient_error'] = str(e)
        assert len(calls) == 1
        # rc=0 filtering warning refused, single attempt
        calls.clear(); script[:] = [(0, b'', b'warning: filtering not recognized by server, ignoring\n')]
        try: p.git('fetch', '--filter=blob:none', 'origin', 'r', cwd=p.work); raise AssertionError('filter warning accepted')
        except RuntimeError as e: out['filter_error'] = str(e)
        assert 'blob filter' in str(out['filter_error']) and len(calls) == 1
        # fetch timeout retried 3 times
        calls.clear(); script[:] = [('TIMEOUT', b'', b'')] * 3
        try: p.git('fetch', 'origin', 'r', cwd=p.work); raise AssertionError('fetch timeout accepted')
        except RuntimeError as e: out['timeout_error'] = str(e)
        assert len(calls) == 3 and 'exit=timeout' in out['timeout_error']
        # non-production fetch not retried
        calls.clear(); script[:] = [(128, b'', b'fatal: unable to access: timed out')]
        try: p_test.git('fetch', 'origin', 'r', cwd=p.work); raise AssertionError('nonproduction retry accepted')
        except RuntimeError as e: out['nonproduction_error'] = str(e)
        assert len(calls) == 1
        # git_raw timeout retried 3 times
        calls.clear(); script[:] = [('TIMEOUT', b'', b'')] * 3
        try: p.git_raw('show', 'x', cwd=p.work); raise AssertionError('show timeout accepted')
        except RuntimeError as e: out['show_timeout_error'] = str(e)
        assert len(calls) == 3
    return out

# ---------------- Test 3D: bounded tmpfs capacity/reservation ----------------
def test_tmpfs_bound():
    sb = BASE / 'tmpfs_iso'
    mounted = False
    try:
        info = r.ensure_bounded_git_scratch(sb, [BASE], 4 << 20)
        mounted = os.path.ismount(sb)
        assert mounted and info['mounted_by_runner']
        stv = os.statvfs(sb)
        total = stv.f_blocks * stv.f_frsize
        assert 0 < total <= (4 << 20), total
        st = r.RunStorage(bounded_scratch_root=sb, bounded_scratch_cap=4 << 20)
        st.claim(sb / 'small.bin', b'x' * 1024)
        snap = st.snapshot()
        assert snap['logical_bytes'] == 0 and snap['allocated_bytes'] == 0
        assert snap['bounded_git_scratch']['used_bytes'] > 0
        # reserve too large for free scratch refused
        free = shutil.disk_usage(sb).free
        refused_reserve = False
        try:
            st.reserve(sb / 'too_big', free + (1 << 20), 'too_big')
        except RuntimeError as e:
            refused_reserve = 'reservation exceeds bounded scratch' in str(e)
        assert refused_reserve
        # direct write beyond 4MB hits ENOSPC
        enospc = False
        try:
            with open(sb / 'fill.bin', 'wb') as fh:
                for _ in range(8):
                    fh.write(b'y' * (1 << 20)); fh.flush()
        except OSError as e:
            enospc = (e.errno == errno.ENOSPC)
        assert enospc
        return dict(mounted=mounted, total_bytes=total, free_before_fill=free,
                    main_ledger_logical=snap['logical_bytes'],
                    scratch_used=snap['bounded_git_scratch']['used_bytes'],
                    reserve_refused=refused_reserve, enospc=enospc)
    finally:
        if mounted or os.path.ismount(sb):
            subprocess.run(['umount', str(sb)], check=True)
        if sb.exists():
            try: sb.rmdir()
            except OSError: pass

# ---------------- Test 4: direct Publisher recovery positive/negative/foreign ----------------
def build_failed_fixture(tag, loose=False):
    fx = H.cache_fixture(BASE, tag, n_units=8, size=4, loose=loose)
    pr = fx['make_pub'](fx['scratch'], fx['storage'], fx['receipts'])
    pr.initialize()
    pr.publish(fx['local'], fx['cold'], 1, archive, fx['storage'])
    H.inject_final_failure(pr)
    err = None
    try:
        pr.publish(fx['local'], fx['cold'], 2, archive, fx['storage'])
        raise AssertionError('injected final failure accepted')
    except RuntimeError as e:
        err = str(e)
    assert 'fetch exit=128' in err and pr.failed and pr.seq == 1
    assert sorted(x.name for x in fx['receipts'].iterdir()) == ['segment_00001.json']
    # local and cold already contain closed segment2 from v18-like publish
    assert (fx['local'] / 'segment_00002' / 'CLOSE.json').is_file()
    assert (fx['cold'] / 'segment_00002' / 'CLOSE.json').is_file()
    return fx, pr

def make_new_pub(fx, tag):
    b = fx['base'] / tag
    b.mkdir(parents=True, exist_ok=True)
    scratch = b / 'scratch'; scratch.mkdir()
    storage = r.RunStorage(bounded_scratch_root=scratch, bounded_scratch_cap=64 << 20)
    receipts = b / 'receipts'
    return scratch, storage, receipts

def test_direct_recovery():
    out = {}
    fx, pr = build_failed_fixture('direct-rec')
    d = H.derive_remote_expectation(fx, fx['receipts'] / 'segment_00001.json')
    old_snap = dict(local=H.snapshot_tree(fx['local']), cold=H.snapshot_tree(fx['cold']),
                    receipts=H.snapshot_tree(fx['receipts']))
    # 1) wrong expected published commit rejected before cache creation
    sc, st, rc = make_new_pub(fx, 'bad-commit')
    pbad = fx['make_pub'](sc, st, rc)
    err = None
    try:
        pbad.recover_published(fx['local'], fx['cold'], 2, dict(d['exp'], remote_published_commit='0'*40),
                               d['r1'], d['chain1'], d['initial_head'])
        raise AssertionError('wrong remote committed accepted')
    except RuntimeError as e:
        err = str(e)
    assert 'recovery remote tip mismatch' in err
    assert pbad.failed and not getattr(pbad, 'recovered_info', None)
    assert not pbad.cache_path.exists()
    out['wrong_remote_commit'] = dict(error=err, cache_created=pbad.cache_path.exists())
    # 2) wrong previous receipt rejected before cache creation
    sc, st, rc = make_new_pub(fx, 'bad-prev')
    pp = fx['make_pub'](sc, st, rc)
    err = None
    try:
        pp.recover_published(fx['local'], fx['cold'], 2, d['exp'], dict(d['r1'], published='0'*40),
                             d['chain1'], d['initial_head'])
        raise AssertionError('wrong prev receipt accepted')
    except RuntimeError as e:
        err = str(e)
    assert 'recovery previous receipt commit' in err
    assert not pp.cache_path.exists()
    out['wrong_prev_receipt'] = dict(error=err, cache_created=pp.cache_path.exists())
    # 3) wrong expected remote_state head rejected (after cache_init; state mismatch)
    sc, st, rc = make_new_pub(fx, 'bad-state')
    ps = fx['make_pub'](sc, st, rc)
    err = None
    try:
        ps.recover_published(fx['local'], fx['cold'], 2,
                             dict(d['exp'], remote_state=dict(d['st'], head='0'*64)),
                             d['r1'], d['chain1'], d['initial_head'])
        raise AssertionError('wrong expected state accepted')
    except RuntimeError as e:
        err = str(e)
    assert 'recovery PUBLISHED state mismatch' in err, err
    assert ps.failed and not getattr(ps, 'recovered_info', None)
    assert not rc.exists()
    out['wrong_expected_state'] = dict(error=err, receipts_dir_created=rc.exists())
    assert H.snapshot_tree(fx['local']) == old_snap['local']
    assert H.snapshot_tree(fx['cold']) == old_snap['cold']
    assert H.snapshot_tree(fx['receipts']) == old_snap['receipts']
    # 4) positive recovery + inspect cache blobs/fresh repo + finalize + continue seg3
    sc, st, rc = make_new_pub(fx, 'positive')
    rc.mkdir(mode=0o700)
    shutil.copyfile(fx['receipts'] / 'segment_00001.json', rc / 'segment_00001.json')
    pr2 = fx['make_pub'](sc, st, rc)
    info = pr2.recover_published(fx['local'], fx['cold'], 2, d['exp'], d['r1'], d['chain1'], d['initial_head'])
    assert info['segment'] == 2 and info['count'] == 8 and info['head'] == d['st']['head']
    assert info['manifest_sha256'] == d['st']['manifest_sha256']
    assert info['staged_commit'] == d['staged'] and info['published_commit'] == d['tip']
    assert info['previous_published_commit'] == d['prev']
    assert info['restored_bytes'] > 0 and info['source_files'] > 0
    assert info['state'] == d['st'] and info['staged_state']['phase'] == 'STAGED'
    assert info['previous_state']['phase'] == 'PUBLISHED' and info['previous_state']['seq'] == 1
    # old receipts untouched by recover_published
    assert H.snapshot_tree(fx['receipts']) == old_snap['receipts']
    rb = sc / 'work' / 'recovery_published'
    rb_inv = H.own_objects(rb)
    mp = rb / 'data' / 'segment_00002' / 'manifest.json'
    m2 = json.loads(mp.read_bytes())
    chunk_shas = {h for f in m2['files'] for h in f['chunks']}
    chunk_oids = {H.git_blob_oid((rb / 'data' / 'segment_00002' / 'objects' / h).read_bytes()) for h in chunk_shas}
    assert all(rb_inv.get(o) == 'blob' for o in chunk_oids), 'fresh recovery repo missing payload'
    cache_inv = H.own_objects(pr2.cache_path)
    cache_blob_oids = sorted(o for o, t in cache_inv.items() if t == 'blob')
    cache_blob_sha = {sha(H.git(['cat-file', '-p', o], pr2.cache_path).stdout) for o in cache_blob_oids}
    blob_contents = []
    for o in cache_blob_oids:
        raw = H.git(['cat-file', '-p', o], pr2.cache_path).stdout
        try: obj = json.loads(raw)
        except Exception: obj = None
        blob_contents.append(dict(oid=o, len=len(raw), state_phase=(obj.get('phase') if isinstance(obj, dict) else None),
                                  seq=(obj.get('seq') if isinstance(obj, dict) else None)))
    assert not (chunk_shas & cache_blob_sha), 'payload chunk leaked into cache during recovery'
    assert len(cache_blob_oids) <= 2, ('unexpected cache blobs', blob_contents)
    assert all(x['state_phase'] in ('STAGED', 'PUBLISHED') for x in blob_contents)
    state_phases = sorted(set((x['state_phase'], x['seq']) for x in blob_contents))
    assert state_phases == [('PUBLISHED', 1), ('STAGED', 2)], state_phases
    alt_rb = (rb / '.git/objects/info/alternates').read_text().strip()
    assert alt_rb == str((pr2.cache_path / 'objects').resolve())
    assert (rb / '.git/shallow').read_text().strip() == d['prev']
    out['positive_recover'] = dict(segment=info['segment'], count=info['count'], restored_bytes=info['restored_bytes'],
                                   source_files=info['source_files'], fresh_own_blob_count=sum(1 for t in rb_inv.values() if t == 'blob'),
                                   cache_object_counts={t: list(cache_inv.values()).count(t) for t in set(cache_inv.values())},
                                   cache_blobs=blob_contents,
                                   payload_chunk_leaked=bool(chunk_shas & cache_blob_sha))
    # finalize rejection with wrong digest, then correct
    rec = dict(segment=info['segment'], count=info['count'], head=info['head'],
               manifest_sha256=info['manifest_sha256'], staged=info['staged_commit'],
               published=info['published_commit'], previous_published_commit=info['previous_published_commit'],
               source_files=info['source_files'], restored_bytes=info['restored_bytes'],
               initial_publication_storage=None,
               recovery=dict(schema=r.RECOVERY_RECEIPT_SCHEMA))
    badfin = None
    try:
        pr2.finalize_recovered(fx['local'], rec, rc / 'segment_00002.json', '0'*64)
        raise AssertionError('wrong finalize digest accepted')
    except RuntimeError as e:
        badfin = str(e)
    assert 'recovery receipt chain invalid' in badfin
    assert pr2.expected is None and pr2.failed
    rpath, rdigest, recl = pub.append_segment_receipt(rc, rec, d['chain1'], st)
    pr2.finalize_recovered(fx['local'], recl, rpath, rdigest)
    assert pr2.seq == 2 and pr2.count == 8 and pr2.head == info['head']
    assert pr2.receipts[-1]['previous_receipt_sha256'] == d['chain1']
    assert (rc / 'segment_00001.json').read_bytes() == (fx['receipts'] / 'segment_00001.json').read_bytes()
    vr2 = pub.verify_receipt_files(rc, fx['local'], 2, 4, d['initial_head'], rdigest)
    assert vr2['complete'] and vr2['last_segment'] == 2
    # segment 3 from deterministic 10-unit ingest
    allbase = fx['base'] / 'all_local'
    with r.RunStorage().archive_writes(archive):
        archive.ingest(allbase, H.read_source_units()[0], fx['root'], H.read_source_units()[1][:10], 4)
    assert (allbase / 'segment_00002' / 'CLOSE.json').read_bytes() == (fx['local'] / 'segment_00002' / 'CLOSE.json').read_bytes()
    shutil.copytree(allbase / 'segment_00003', fx['local'] / 'segment_00003')
    pr2.publish(fx['local'], fx['cold'], 3, archive, st)
    assert pr2.seq == 3 and pr2.count == 10
    la = archive.audit(fx['local'], fx['root'], 10, pr2.head)
    ra = archive.audit(fx['cold'], fx['root'], 10, pr2.head)
    assert la == ra
    term = pr2.verify_terminal(fx['local'], 3)
    assert term['terminal_complete']
    vr3 = pub.verify_receipt_files(rc, fx['local'], 3, 4, d['initial_head'], pr2.receipt_chain_head)
    assert vr3['complete'] and vr3['last_segment'] == 3
    cache_inv2 = H.own_objects(pr2.cache_path)
    cache_blob_oids2 = sorted(o for o, t in cache_inv2.items() if t == 'blob')
    cache_blob_sha2 = {sha(H.git(['cat-file', '-p', o], pr2.cache_path).stdout) for o in cache_blob_oids2}
    assert not (chunk_shas & cache_blob_sha2)
    out['continuation'] = dict(seq=pr2.seq, count=pr2.count, head=pr2.head,
                               terminal_complete=term['terminal_complete'], receipt_count=vr3['present_count'],
                               cache_blob_oids_after_continuation=cache_blob_oids2,
                               cache_types_after_continuation=sorted(set(cache_inv2.values())))
    # old receipts still unchanged; local/cold old prefix files unchanged
    assert H.snapshot_tree(fx['receipts']) == old_snap['receipts']
    for root_name, root in (('local', fx['local']), ('cold', fx['cold'])):
        for rel, h in old_snap[root_name].items():
            cur = root / rel
            assert cur.is_file() and sha(cur.read_bytes()) == h, ('old archive mutated', root_name, rel)
    # 5) loose remote payload corruption rejected in recovery
    fxc, prc = build_failed_fixture('rec-corrupt-payload', loose=True)
    dc = H.derive_remote_expectation(fxc, fxc['receipts'] / 'segment_00001.json')
    snapc = dict(local=H.snapshot_tree(fxc['local']), cold=H.snapshot_tree(fxc['cold']),
                 receipts=H.snapshot_tree(fxc['receipts']))
    raw = H.git(['ls-tree', '-r', '-z', dc['tip'], '--', 'data/segment_00002/objects'], fxc['bare']).stdout
    meta, _, pathx = [x for x in raw.split(b'\0') if x][0].partition(b'\t')
    oid = meta.split()[2].decode()
    obj = fxc['bare'] / 'objects' / oid[:2] / oid[2:]
    assert obj.exists()
    obj.chmod(0o644); obj.write_bytes(zlib.compress(b'blob 1\0X'))
    sc, st, rc = make_new_pub(fxc, 'corrupt')
    pcc = fxc['make_pub'](sc, st, rc)
    err = None
    try:
        pcc.recover_published(fxc['local'], fxc['cold'], 2, dc['exp'], dc['r1'], dc['chain1'], dc['initial_head'])
        raise AssertionError('corrupt remote payload accepted in recovery')
    except RuntimeError as e:
        err = str(e)
    assert 'checkout exit=128' in err or 'tree' in err, err
    assert pcc.failed and not getattr(pcc, 'recovered_info', None)
    assert not rc.exists()
    assert H.snapshot_tree(fxc['local']) == snapc['local']
    assert H.snapshot_tree(fxc['cold']) == snapc['cold']
    assert H.snapshot_tree(fxc['receipts']) == snapc['receipts']
    cache_inv_c = H.own_objects(pcc.cache_path) if pcc.cache_path.exists() else {}
    out['corrupt_remote_payload'] = dict(error=err, oid=oid, path=pathx.decode(),
                                         old_receipts_preserved=True,
                                         cache_types=dict((t, list(cache_inv_c.values()).count(t)) for t in set(cache_inv_c.values())))
    # 6) loose remote STATE corruption rejected in recovery
    fxs, prs = build_failed_fixture('rec-corrupt-state', loose=True)
    ds = H.derive_remote_expectation(fxs, fxs['receipts'] / 'segment_00001.json')
    snapcs = dict(local=H.snapshot_tree(fxs['local']), cold=H.snapshot_tree(fxs['cold']),
                  receipts=H.snapshot_tree(fxs['receipts']))
    raw = H.git(['ls-tree', ds['tip'], 'data/STATE.json'], fxs['bare']).stdout
    meta, _ = raw.strip().split(b'\t')
    oid = meta.split()[2].decode()
    obj = fxs['bare'] / 'objects' / oid[:2] / oid[2:]
    assert obj.exists()
    obj.chmod(0o644); obj.write_bytes(zlib.compress(b'blob 1\0X'))
    sc, st, rc = make_new_pub(fxs, 'corrupt-state')
    pcs = fxs['make_pub'](sc, st, rc)
    err = None
    try:
        pcs.recover_published(fxs['local'], fxs['cold'], 2, ds['exp'], ds['r1'], ds['chain1'], ds['initial_head'])
        raise AssertionError('corrupt remote STATE accepted in recovery')
    except RuntimeError as e:
        err = str(e)
    assert 'checkout exit=128' in err or 'state' in err.lower(), err
    assert pcs.failed and not getattr(pcs, 'recovered_info', None) and not rc.exists()
    assert H.snapshot_tree(fxs['local']) == snapcs['local'] and H.snapshot_tree(fxs['cold']) == snapcs['cold']
    assert H.snapshot_tree(fxs['receipts']) == snapcs['receipts']
    out['corrupt_remote_state'] = dict(error=err, oid=oid, old_evidence_preserved=True)
    # 7) foreign remote histories: extra inside segment tree, extra outside segment, changed segment tree
    out['foreign'] = {}
    for variant in ('extra_inside_segment', 'extra_outside_segment', 'segment_tree_mismatch'):
        fxf, prf = build_failed_fixture('foreign-' + variant)
        df = H.derive_remote_expectation(fxf, fxf['receipts'] / 'segment_00001.json')
        snapf = dict(local=H.snapshot_tree(fxf['local']), cold=H.snapshot_tree(fxf['cold']),
                     receipts=H.snapshot_tree(fxf['receipts']))
        foreign = fxf['base'] / 'foreign.git'
        shutil.copytree(fxf['bare'], foreign)
        idx = fxf['base'] / 'idx'
        env = dict(os.environ, GIT_INDEX_FILE=str(idx))
        # Build tree from original staged tree
        subprocess.run(['git', '-C', str(foreign), 'read-tree', df['staged'] + '^{tree}'], env=env, check=True)
        blob_oid = None
        if variant != 'segment_tree_mismatch':
            blob_oid = H.git(['hash-object', '-w', '--stdin'], foreign, input=b'evil-bytes\n').stdout.decode().strip()
            path = ('data/segment_00002/evil.txt' if variant == 'extra_inside_segment'
                    else 'data/segment_00099/evil.txt')
            subprocess.run(['git', '-C', str(foreign), 'update-index', '--add', '--cacheinfo',
                            '100644,' + blob_oid + ',' + path], env=env, check=True)
            staged_tree = H.git(['write-tree'], foreign, env=env).stdout.decode().strip()
            new_staged = H.git(['commit-tree', staged_tree, '-p', df['prev'], '-m', 'evil staged'],
                               foreign, env=H.fixed_env()).stdout.decode().strip()
            # Published tree from staged tree: replace STATE with published state referencing new staged
            subprocess.run(['git', '-C', str(foreign), 'read-tree', staged_tree], env=env, check=True)
            orig_state_raw = H.git(['show', df['tip'] + ':data/STATE.json'], fxf['bare']).stdout
            new_state_obj = dict(df['st'], staged_commit=new_staged)
            new_state_raw = H.canon(new_state_obj)
            assert json.loads(new_state_raw) == new_state_obj
            st_oid = H.git(['hash-object', '-w', '--stdin'], foreign, input=new_state_raw).stdout.decode().strip()
            subprocess.run(['git', '-C', str(foreign), 'update-index', '--add', '--cacheinfo',
                            '100644,' + st_oid + ',data/STATE.json'], env=env, check=True)
            pub_tree = H.git(['write-tree'], foreign, env=env).stdout.decode().strip()
            new_pub = H.git(['commit-tree', pub_tree, '-p', new_staged, '-m', 'evil pub'],
                            foreign, env=H.fixed_env()).stdout.decode().strip()
            expf = dict(df['exp'], remote_published_commit=new_pub, remote_staged_commit=new_staged,
                        remote_state=dict(df['st'], staged_commit=new_staged))
        else:
            # Keep staged original; publish tree from staged tree but change one segment object blob
            seg_entries = [x for x in H.git(['ls-tree', '-r', '-z', df['staged'], '--', 'data/segment_00002/objects'],
                                            foreign).stdout.split(b'\0') if x]
            meta, _, segpath = seg_entries[0].partition(b'\t')
            mode, typ, old_oid = meta.decode().split()
            segpath = segpath.decode()
            evil_oid = H.git(['hash-object', '-w', '--stdin'], foreign, input=b'evil-object').stdout.decode().strip()
            subprocess.run(['git', '-C', str(foreign), 'update-index', '--add', '--cacheinfo',
                            '100644,' + evil_oid + ',' + segpath], env=env, check=True)
            pub_tree = H.git(['write-tree'], foreign, env=env).stdout.decode().strip()
            new_staged = df['staged']
            new_pub = H.git(['commit-tree', pub_tree, '-p', new_staged, '-m', 'evil pub tree mismatch'],
                            foreign, env=H.fixed_env()).stdout.decode().strip()
            expf = dict(df['exp'], remote_published_commit=new_pub)
        H.git(['update-ref', 'refs/heads/' + fxf['branch'], new_pub], foreign)
        sc, st, rc = make_new_pub(fxf, 'recovery')
        pf = fxf['make_pub'](sc, st, rc, bare_obj=foreign)
        err = None
        try:
            pf.recover_published(fxf['local'], fxf['cold'], 2, expf, df['r1'], df['chain1'], df['initial_head'])
            raise AssertionError('foreign history accepted ' + variant)
        except RuntimeError as e:
            err = str(e)
        assert not getattr(pf, 'recovered_info', None), variant
        assert not rc.exists()
        assert H.snapshot_tree(fxf['local']) == snapf['local']
        assert H.snapshot_tree(fxf['cold']) == snapf['cold']
        assert H.snapshot_tree(fxf['receipts']) == snapf['receipts']
        out['foreign'][variant] = dict(error=err, old_evidence_preserved=True)
    return out

run_test('v19_normal_cache_multi', test_normal_cache_multi)
run_test('v19_loose_corruption', test_loose_corruption)
run_test('v19_cache_update_order', test_cache_update_order)
run_test('v19_prepush_untracked_rejected', test_prepush_untracked_rejected)
run_test('v19_transient_retry', test_transient_retry)
run_test('v19_tmpfs_bound', test_tmpfs_bound)
run_test('v19_direct_recovery', test_direct_recovery)

sys.setprofile(None)
output = dict(results=results, errors=errors, guard_events=guard_events,
              tests_run=len(results) + len(errors), passed=len(results), failed=len(errors))
dest = Path('/root/d_v19_audit/indep_publisher_results.json')
dest.write_text(json.dumps(output, sort_keys=True, indent=2) + '\n')
print('SUMMARY passed', output['passed'], 'failed', output['failed'], 'guard_events', guard_events, flush=True)
sys.exit(1 if errors else 0)
