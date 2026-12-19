"""F4-2 remediation: synthetic whole-machine authority negative matrix.

Runs at the patched 4352 confirmation bound with the canonical 16 x 272 fixture
(identity I08-fixture-v1).  Path A drives the frozen M5 serve() IPC dispatcher
through service.serve_bound (same Ledger methods; whole-machine recover binding);
Path B opens the same durable store through primary long/ledger.py Run and runs
the negative matrix on its patched Ledger / archive functions.  Zero natural
ticks; origin root is never advanced.
"""
import gc, gzip, hashlib, importlib.util, json, multiprocessing as mp, os, shutil, sys, tempfile
from pathlib import Path
if not __debug__: raise RuntimeError('assertions required')
import service as S

EPOCH = 'fixture'
H, J = S.H, S.J
name, Segment, root_anchor = S.name, S.Segment, S.root_anchor
ROOT_DUMMY = '0' * 64

def load_long():
    os.environ['M5_DESIGN'] = str(S.DESIGN)
    spec = importlib.util.spec_from_file_location('long_ledger_f4', S.PRIMARY / 'long' / 'ledger.py')
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod

class Server:
    def __init__(self, base, root_path, rows_path, epoch=EPOCH):
        self.base = base
        self.home, self.w = base / 'authority', base / 'writer'
        self.root_path, self.rows_path, self.epoch = root_path, rows_path, epoch
        self.ctx = mp.get_context('spawn')
    def boot(self, create=False):
        pipe, peer = self.ctx.Pipe()
        child = self.ctx.Process(target=S.serve_bound,
            args=(peer, str(self.home), str(self.w), self.epoch, create,
                  str(self.root_path), str(self.rows_path), S.LIMIT), daemon=True)
        child.start(); peer.close()
        try: state = pipe.recv()
        except EOFError:
            child.join(); raise
        self.pipe, self.child = pipe, child
        return state
    def call(self, *args):
        self.pipe.send(args)
        ok, result = self.pipe.recv()
        if not ok: raise ValueError(result)
        return result
    def reject(self, reason, *args):
        try: self.call(*args)
        except ValueError as e:
            assert reason in str(e), (reason, str(e))
            return str(e)
        raise AssertionError(reason)
    def stop(self):
        self.pipe.send(None); self.child.join()
        assert self.child.exitcode == 0

def payload_obs(i, b, h, src='obs'):
    return dict(i=i, h=h, spec=S.SPEC_VALUE, part='all', unit=H(b), src=src)

def run_serve_path(base, snapshot, root, rows, root_path, rows_path):
    S.configure(root)
    root_obj = json.loads(root)
    srv = Server(base, root_path, rows_path)
    t = srv.boot(True)
    assert t['u'] == 0 and t['a'] == 0 and t['v'] == 0 and not t['locked']
    initial = t
    try: S._ns['Ledger'](base / 'authority', base / 'writer', EPOCH, False)
    except BlockingIOError: exclusive = 'BlockingIOError'
    else: raise AssertionError('two writers accepted')
    pre = srv.call('prepare')
    assert pre['index'] == 4352 and pre['rows'] == 4352 and pre['checked'] == 4352
    s, a, o, alt = (base / 'writer' / k for k in ('units', 'segments', 'obs', 'alternate'))
    anchor = root_anchor(root_obj)
    manifests = []; faults = []; reopens = []
    first = None
    for i in range(1, 4353):
        b = rows[i - 1]
        S.put(s / name(i), b)
        t_before = t
        r = srv.call('confirm', 'unit', str(i), t, dict(i=i, h=H(b)))
        assert r['status'] == 'OK' and r['i'] == i
        t = r['token']
        if i == 1: first = (t_before, dict(i=1, h=H(b)), r)
        v = S.projection(b)
        S.put(o / name(i), v)
        r = srv.call('confirm', 'obs', str(i), t, payload_obs(i, b, H(v)))
        assert r['status'] == 'OK'
        t = r['token']
        if i % S.B == 0:
            seg = Segment(root_obj, anchor, S.ROW_LIMIT)
            for k in range(anchor['index'] + 1, i + 1): seg.add(rows[k - 1])
            m, z = seg.finish()
            assert S.publish(a, root_obj, anchor, S.ROW_LIMIT, m,
                             [rows[k - 1] for k in range(anchor['index'] + 1, i + 1)]) == z
            if i == 272:
                faults.append(['unconfirmed_reclaim', srv.reject('unconfirmed archive', 'reclaim', i)])
                bad = dict(m); bad['first'] = 2
                faults.append(['archive_order', srv.reject('archive order', 'confirm', 'archive',
                               'bad-order', t, dict(i=i, m=bad))])
            if i == 544:
                p = s / name(anchor['index'] + 1)
                old = p.read_bytes(); p.write_bytes(old + b' ')
                try:
                    faults.append(['overlap', srv.reject('overlap', 'confirm', 'archive',
                                   'overlap', t, dict(i=i, m=m))])
                finally: p.write_bytes(old)
            ar = srv.call('confirm', 'archive', str(i), t, dict(i=i, m=m))
            assert ar['status'] == 'OK' and ar['token']['archive'] == z['manifest']
            t = ar['token']
            srv.call('reclaim', i); srv.call('reclaim', i)
            anchor = z; manifests.append(m)
            if i in (272, 3536):
                srv.stop()
                t2 = srv.boot(False)
                assert t2 == t, 'state token changed across reopen'
                rec = srv.call('recover', False)
                assert rec['status'] == 'READY' and rec['u'] == i and rec['a'] == i, rec['status']
                pre2 = srv.call('prepare')
                assert pre2['index'] == 4352
                reopens.append([i, rec['status'], rec['u'], rec['a']])
    srv.stop()
    # Reopen final complete 4352 state: validate read/recovery surfaces.
    assert srv.boot(False) == t
    rec_final = srv.call('recover', False)
    assert rec_final['status'] == 'BUDGET_END' and rec_final['u'] == 4352 and rec_final['a'] == 4352
    hist = srv.call('history')
    assert len(hist) == 4352 and hist == rows
    assert srv.call('original', 1) == rows[0]
    assert srv.call('original', 272) == rows[271]
    assert srv.call('original', 4352) == rows[-1]
    obs1 = srv.call('observation', 1)
    assert obs1 and obs1[0] == H(S.projection(rows[0]))
    t0, p1, r1 = first
    assert srv.call('confirm', 'unit', '1', t0, p1) == r1
    faults.append(['request_conflict', srv.reject('request conflict', 'confirm', 'unit', '1', t, dict(i=1, h='0' * 64))])
    faults.append(['stale', srv.reject('stale', 'confirm', 'unit', 'stale-1', t0, p1)])
    assert srv.call('state') == t
    srv.stop()
    # Durable snapshot of the clean complete store for the primary long/ledger.py path.
    shutil.copytree(base, snapshot)
    # Alternate observation creates CONFLICT and locks the original store copy.
    assert srv.boot(False) == t
    altb = S.projection(rows[-1]) + b' '
    S.put(alt / name(4352), altb)
    c_payload = payload_obs(4352, rows[-1], H(altb), 'alternate')
    before_conflict = t
    conf = srv.call('confirm', 'obs', 'conflict', t, c_payload)
    assert conf['status'] == 'CONFLICT'
    t = conf['token']; assert t['locked']
    assert srv.call('confirm', 'obs', 'conflict', before_conflict, c_payload) == conf
    assert srv.call('recover', False)['status'] == 'CONFLICT'
    faults.append(['locked', srv.reject('locked', 'confirm', 'obs', 'after-lock', t, c_payload)])
    srv.stop()
    assert srv.boot(False) == t
    assert srv.call('recover', False)['status'] == 'CONFLICT'
    assert srv.call('confirm', 'obs', 'conflict', before_conflict, c_payload) == conf
    faults.append(['locked_after_reopen', srv.reject('locked', 'confirm', 'obs', 'after-lock-2', t, c_payload)])
    srv.stop()
    try: S._ns['Ledger'](base / 'authority', base / 'writer', 'wrong-epoch', False)
    except ValueError as e: assert str(e) == 'epoch'; epoch_err = str(e)
    else: raise AssertionError('wrong epoch accepted')
    gc.collect()
    result = dict(initial=initial, final=t, prepare=pre, manifests=manifests,
                faults=[f[0] for f in faults], faults_detail=dict(faults),
                reopens=reopens, final_recover=rec_final, exclusive=exclusive,
                epoch_error=epoch_err, history_sha=H(b''.join(hist)),
                segments=len(manifests), observes_checked=4352, units=4352,
                naturalUnits=0, service=True, frozen_serve_used=True,
                fixture_root=H(root), fixture_rows=4352)
    return result, first

def run_long_path(base, root, rows, first):
    LL = load_long()
    r = LL.Run(base, 'fixture', False)
    assert r.index == 4352 and r.l.state()['a'] == 4352
    rec_full = r.l.state()
    t0, p1, r1 = first
    assert r.l.confirm('unit', '1', t0, p1) == r1
    long_faults = []
    def lreject(reason, fn):
        try: fn()
        except Exception as e:
            assert reason in str(e), (reason, str(e))
            return str(e)
        raise AssertionError(reason)
    long_faults.append(['request_conflict', lreject('request conflict',
        lambda: r.l.confirm('unit', '1', rec_full, dict(i=1, h='0' * 64)))])
    long_faults.append(['stale', lreject('stale',
        lambda: r.l.confirm('unit', 'stale-long', t0, p1))])
    assert r.l.state() == rec_full
    # Overlap in last segment (4097..4352), then idempotent reclaim.
    p = r.l.s / name(4097)
    p.write_bytes(b'x')
    try:
        long_faults.append(['overlap', lreject('overlap', lambda: r.l.reclaim(4352))])
        assert p.exists()
    finally: p.unlink()
    r.l.reclaim(4352)
    # Source mismatch in frozen archive reclaim_copies on an isolated spool copy.
    m = r.l.archived(272)
    copy = base / 'spoolcopy'; copy.mkdir()
    try:
        for k in range(1, 273): S.put(copy / name(k), rows[k - 1] + (b' ' if k == 1 else b''))
        long_faults.append(['source_differs', lreject('source differs',
            lambda: S.reclaim_copies(r.l.a, r.l.root, root_anchor(r.l.root), S.ROW_LIMIT,
                                     m, r.l.anchor(272), copy))])
        assert len(list(copy.glob('*.unit'))) == 272
    finally:
        shutil.rmtree(copy)
    # Publish source mismatch on a disposable segment directory.
    bad = base / 'badpub'; bad.mkdir()
    try:
        err = lreject('source differs from trusted manifest',
            lambda: S.publish(bad, r.l.root, root_anchor(r.l.root), S.ROW_LIMIT, m, rows[:271]))
    finally:
        shutil.rmtree(bad)
    long_faults.append(['publish_source', err])
    # Exclusive second writer while Run holds lock.
    try: LL.Ledger(base / 'authority', base / 'writer', 'fixture', False)
    except BlockingIOError: long_excl = 'BlockingIOError'
    else: raise AssertionError('second writer accepted')
    r.close()
    # Wrong epoch after close.
    try: LL.Ledger(base / 'authority', base / 'writer', 'wrong', False)
    except ValueError as e: assert str(e) == 'epoch'; long_epoch = str(e)
    else: raise AssertionError('wrong epoch accepted')
    gc.collect()
    # (b) Small one-unit store: duplicate idempotence, stale/conflict, unconfirmed archive/reclaim, alternate lock.
    small = base / 'small'; small.mkdir()
    r = LL.Run(small, 'fixture', True)
    s_t0 = r.l.state()
    b1 = r.advance()
    assert H(b1) == H(rows[0])
    small_faults = []
    req = r.l.confirm('unit', '1', s_t0, dict(i=1, h=H(b1)))
    assert req['status'] == 'OK'
    assert r.l.confirm('unit', '1', s_t0, dict(i=1, h=H(b1))) == req
    small_faults.append(['request_conflict', lreject('request conflict',
        lambda: r.l.confirm('unit', '1', s_t0, dict(i=1, h='0' * 64)))])
    small_faults.append(['stale', lreject('stale',
        lambda: r.l.confirm('unit', 'stale-small', s_t0, dict(i=2, h=ROOT_DUMMY)))])
    small_faults.append(['unconfirmed_archive', lreject('unconfirmed archive',
        lambda: r.l.archived(1))])
    small_faults.append(['unconfirmed_reclaim', lreject('unconfirmed archive',
        lambda: r.l.reclaim(1))])
    small_faults.append(['archive_order', lreject('archive order',
        lambda: r.l.confirm('archive', 'bad', r.l.state(), dict(i=2, m={'first': 2})))])
    altb = S.projection(b1) + b' '
    (r.l.w / 'alternate' / name(1)).write_bytes(altb)
    cur = r.l.state()
    cp = payload_obs(1, b1, H(altb), 'alternate')
    conf = r.l.confirm('obs', 'alt-small', cur, cp)
    assert conf['status'] == 'CONFLICT' and conf['token']['locked']
    assert r.l.confirm('obs', 'alt-small', cur, cp) == conf
    small_faults.append(['locked', lreject('locked',
        lambda: r.l.confirm('obs', 'after-small', conf['token'], cp))])
    try: r.recover()
    except AssertionError: recover_locked = 'AssertionError'
    else: raise AssertionError('locked recovery accepted')
    r.close()
    # (c) Fresh 272 boundary store: reopen at boundary + idempotent reclaim.
    b272 = base / 'boundary272'; b272.mkdir()
    r = LL.Run(b272, 'fixture', True)
    for _ in range(272): r.advance()
    st272 = r.l.state()
    assert st272['u'] == st272['a'] == 272 and not list(r.l.s.glob('*.unit'))
    r.close()
    r = LL.Run(b272, 'fixture', False)
    assert r.index == 272 and r.l.state() == st272
    r.l.reclaim(272)
    r.close()
    return dict(full_state=rec_full, faults=[k for k, _ in long_faults],
                small_faults=[k for k, _ in small_faults],
                faults_detail=dict(long_faults), small_faults_detail=dict(small_faults),
                exclusive=long_excl, epoch_error=long_epoch, recover_locked=recover_locked,
                boundary272=st272['u'], boundary_reopen=True, naturalUnits=0)

def main():
    outdir = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parent
    root, rows = S.fixture()
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        rows_path = tmp / 'fixture-rows.jsonl.gz'
        raw = gzip.decompress((S.PRIMARY / 'long' / 'verified.jsonl.gz').read_bytes())
        rows_path.write_bytes(gzip.compress(raw, mtime=0))
        assert raw == b''.join(rows)
        root_path = tmp / 'fixture-root.json'; root_path.write_bytes(root)
        serve_base = tmp / 'serve_store'
        for k in ('authority', 'writer', 'writer/units', 'writer/segments', 'writer/obs', 'writer/alternate'):
            (serve_base / k).mkdir(parents=True)
        S.configure(root)
        S.put(serve_base / 'writer' / 'root', root)
        snapshot = tmp / 'long_store'
        serve_result, first = run_serve_path(serve_base, snapshot, root, rows, root_path, rows_path)
        S.configure(root)
        long_result = run_long_path(snapshot, root, rows, first)
        out = dict(
            serve=serve_result, long=long_result,
            legacy=S.legacy_scope_probe(),
            scope='synthetic fixture only; zero natural ticks; origin root not advanced',
            naturalUnits=0)
    (outdir / 'authority.json').write_text(json.dumps(out, indent=2, sort_keys=True) + '\n')

if __name__ == '__main__':
    main()
