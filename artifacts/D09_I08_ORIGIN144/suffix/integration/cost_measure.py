"""I-08 zero-advance layered cost measurement on independent 2244/2448 copies.

Binds timers to the actual configured M7-T-G MRO and the live Ledger/Sealed/Packed
objects, runs only the approved read-only recover/receipt/finish entries plus rejected
mutation probes, and never creates a unit, reference, or authority transaction.
"""
import copy, gzip, hashlib, json, os, resource, shutil, sqlite3, subprocess, sys, tempfile, time, types
from pathlib import Path

H = lambda b: hashlib.sha256(b).hexdigest()
J = lambda v: json.dumps(v, ensure_ascii=False, separators=(',', ':')).encode()
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
DEFAULT_AUDIT = Path('/tmp/d09_m7te_audit')
DEFAULT_W132 = Path('/tmp/asm_ext_host_tf2_20261217/work132')
DEFAULT_W2448 = Path('/tmp/asm_ext_host_tg_20261217/work2448')
PINS = {
    'm7tail/tail.py': 'e1b23cdf870be02eb3db2d416d620863181844f14700dfd6876a5ac0ea0f0552',
    'm7tc/closure.py': 'c8893a78a6044180bfe99d5807dee1a8743cc501aa6d0f6fdaebf5588ec7f9cd',
    'm7tg/continue2244.py': '0b934ead5778346df56a04d1acda54917b28b3609c02ad0f01f86db6a0d1634b',
    'm7recovery/recover.py': 'b8d69dcbd363a7b4e57e43576fcb7c68bccbef906a2d44ed1c60dfc8d0e44d23',
    'm7integration/integrate.py': '9d3d5da6a4dc7378e475ebdf9d762e4cbafe167ae8e86118aa337196efda8203',
    'm5/engineering/d09/m3/m3.py': '2a266a303923baba9f300187f1c196fae3305ff89c50c84bb3e92f02995e8d1c',
    'm5/engineering/d09/m3/store.py': '39d8d3e5ae835972782791ff68b70725bf3f2f8f3ce947ae468f484c21cdcc03',
    'm5/engineering/d09/authority.py': 'b7a63ddef61466e1ef6979e5598d7509da853783434f72f4fa3509043cba10a0',
}
ROOT_SHA = 'a13d7ab292472a052714c68fcac44728dc0649da00778eabc036463579219636'
EXPECTED = {
    '2244': dict(
        db='81aa9e4ecf69121fc76828f884d5ee9b41fbc0ab5f8d9ec504526c75c70356e0',
        token=dict(u=2244, a=2244, v=4620,
                   unit='6f36b002d8c1b2bc9ab95f73e89c9fb2c840842461ae02354036da1a19c87d44',
                   archive='6968f45d48d3ea5a41939a4fa1b098838646e8067e1bdde90a181fda9c999e79',
                   locked=False),
        head=dict(index=2244,
                  digest='6f36b002d8c1b2bc9ab95f73e89c9fb2c840842461ae02354036da1a19c87d44',
                  state='fd632d960a7a57e0393f355051e03533d47b3d7963cfcb1d27630f02e8b3ea70'),
        recover_status='READY', finish_status=None, finish_error='incomplete',
        table_counts=None),
    '2448': dict(
        db='b0570b4d68f911ec46cf58b32500d915a753278cf1cef3576a76dd7a17be5b69',
        token=dict(u=2448, a=2448, v=5040,
                   unit='9af729c8b918b137bceed1ba5e33d15e2a2f2d953a76bdbacf6a2a29d4f68331',
                   archive='395b8d6c52ff70f8049408c43f177af81bc1ed9e37269f50c97ef5de0e27600d',
                   locked=False),
        head=dict(index=2448,
                  digest='9af729c8b918b137bceed1ba5e33d15e2a2f2d953a76bdbacf6a2a29d4f68331',
                  state='758521de23b4865ecf3ecbc799fb4779c02bd0864047dc36caab3d91abe744a2'),
        recover_status='BUDGET_END', finish_status='BUDGET_END', finish_error=None,
        table_counts=dict(runs=1, units=2449, issued=2448, obs=2448, archives=145,
                          requests=5040, publication=2, publication_base=1, conflicts=0)),
}


def filehash(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()


def inventory(root):
    entries = []
    files = dirs = 0
    for p in sorted(root.rglob('*')):
        rel = str(p.relative_to(root))
        if p.is_dir():
            dirs += 1; entries.append('D ' + rel)
        elif p.is_symlink():
            files += 1; entries.append('L ' + rel + ' ' + os.readlink(p))
        elif p.is_file():
            files += 1; entries.append('F ' + rel + ' ' + filehash(p))
    return dict(files=files, dirs=dirs, digest=H('\n'.join(entries).encode()))


class Timer:
    def __init__(self):
        self.rec = {}
        self.stack = []

    def measure(self, label, fn):
        t0 = time.perf_counter_ns()
        frame = [t0, 0]
        self.stack.append(frame)
        failed = False
        try:
            return fn()
        except BaseException:
            failed = True
            raise
        finally:
            dt = time.perf_counter_ns() - t0
            frame = self.stack.pop()
            if self.stack:
                self.stack[-1][1] += dt
            r = self.rec.get(label)
            if r is None:
                r = self.rec[label] = dict(calls=0, inclusive_ns=0, exclusive_ns=0,
                                           max_ns=0, errors=0)
            r['calls'] += 1
            r['inclusive_ns'] += dt
            r['exclusive_ns'] += dt - frame[1]
            r['max_ns'] = max(r['max_ns'], dt)
            if failed:
                r['errors'] += 1

    def snap(self):
        return copy.deepcopy(self.rec)

    def diff(self, before):
        out = {}
        for k, r in self.rec.items():
            b = before.get(k, dict(calls=0, inclusive_ns=0, exclusive_ns=0,
                                   max_ns=0, errors=0))
            d = {f: r[f] - b[f] for f in ('calls', 'inclusive_ns', 'exclusive_ns', 'errors')}
            d['max_ns'] = r['max_ns']
            if d['calls']:
                out[k] = d
        return out


def wrap_method(timer, cls, name, label):
    orig = cls.__dict__.get(name)
    if not isinstance(orig, types.FunctionType) or getattr(orig, '_i08_wrapped', False):
        return 0
    def wrapped(*a, **kw):
        return timer.measure(label, lambda: orig(*a, **kw))
    wrapped._i08_wrapped = True
    wrapped.__name__ = orig.__name__
    wrapped.__qualname__ = orig.__qualname__
    setattr(cls, name, wrapped)
    return 1


M3_METHODS = ('_full_auth', '_ensure_verified', 'root_bytes', '_seals_valid',
              '_db_version_check', '_obs_complete', '_temp_inventory', '_sample_temp',
              'authenticate', 'start_worker', 'stop_worker', 'send_worker',
              '_seal_archive', '_seal_obs', '_sync_after_confirm', '_w_confirm',
              '_w_history', '_w_observation', '_w_original', '_w_segment', 'inspect',
              'act', 'close', 'recover_published_tail', 'stale_guard', 'publish',
              'segment_m', 'original_m', 'history_m', 'observation_m')


def install(timer, m, cls, a, copyroot):
    installed = []
    for owner in cls.__mro__:
        for name in M3_METHODS:
            if name in owner.__dict__:
                n = wrap_method(timer, owner, name, f'mro.{owner.__name__}.{name}')
                if n:
                    installed.append(f'{owner.__name__}.{name}')
    reader_cls = None
    for n in ('_full_auth', 'inspect', 'act'):
        f = getattr(cls, n, None)
        g = getattr(f, '__globals__', {})
        if isinstance(g.get('Mixed'), type):
            reader_cls = g['Mixed']; break
    if reader_cls is not None:
        for name in ('guard', 'read', 'size', 'packed'):
            if wrap_method(timer, reader_cls, name, f'reader.{name}'):
                installed.append(f'{reader_cls.__name__}.{name}')
    seal_cls = type(a.seals)
    for name in ('valid', 'check_path', 'seal_bytes', 'open_sealed', 'register',
                 'unseal', 'counts', 'clear'):
        if wrap_method(timer, seal_cls, name, f'sealed.{name}'):
            installed.append(f'{seal_cls.__name__}.{name}')
    if hasattr(m, 'HashingReader'):
        if wrap_method(timer, m.HashingReader, 'read', 'hashreader.read'):
            installed.append('HashingReader.read')
    ledger_cls = type(a.l)
    for name in ('state', 'unit', 'anchor', 'segment', 'original', 'history',
                 'observation', 'one', 'archived', 'recover'):
        if wrap_method(timer, ledger_cls, name, f'ledger.{name}'):
            installed.append(f'{ledger_cls.__name__}.{name}')
    return installed


def patch_io(timer, copyroot):
    orig_rb = Path.read_bytes
    orig_pread = os.pread

    def classify(p):
        s = str(p)
        for part, cat in (('/integrated/writer/units/', 'spool'),
                          ('/integrated/writer/obs/', 'obs'),
                          ('/integrated/writer/segments/', 'segments'),
                          ('/integrated/writer/alternate/', 'alternate'),
                          ('/integrated/packs/', 'pack'),
                          ('/integrated/authority/', 'db')):
            if part in s:
                return cat
        if s.endswith('/integrated/writer/root'):
            return 'root'
        return 'other'

    def read_bytes(p):
        return timer.measure('io.read_bytes.' + classify(p), lambda: orig_rb(p))

    def pread(fd, n, off):
        return timer.measure('io.pread', lambda: orig_pread(fd, n, off))

    Path.read_bytes = read_bytes
    os.pread = pread
    return lambda: (setattr(Path, 'read_bytes', orig_rb), setattr(os, 'pread', orig_pread))


def counts_stats(m):
    return {ph: {k: v for k, v in d.items() if not k.endswith('_ns')}
            for ph, d in m.STATS.items()}


def all_stats(m):
    return {ph: dict(d) for ph, d in m.STATS.items()}


def diff_maps(a, b):
    out = {}
    for phase in set(a) | set(b):
        da, db = a.get(phase, {}), b.get(phase, {})
        for k in sorted(set(da) | set(db)):
            d = db.get(k, 0) - da.get(k, 0)
            if d:
                out.setdefault(phase, {})[k] = d
    return out


def state_token(a):
    return a.l.state()


def worker(snapshot, audit):
    snapshot = Path(snapshot).resolve()
    audit = Path(audit).resolve()
    snapkey = '2244' if snapshot.name == 'work132' else '2448'
    exp = EXPECTED[snapkey]
    resource.setrlimit(resource.RLIMIT_NOFILE,
                       (max(512, resource.getrlimit(resource.RLIMIT_NOFILE)[0]),
                        resource.getrlimit(resource.RLIMIT_NOFILE)[1]))
    for rel, sha in PINS.items():
        got = filehash(audit / rel)
        if got != sha:
            raise ValueError('dependency pin ' + rel)
    sys.path.insert(0, str(audit / 'm7tc'))
    import closure
    source = snapshot
    source_before = inventory(source)
    if source_before['files'] == 0:
        raise ValueError('empty source')
    if filehash(source / 'integrated/authority/ledger.db') != exp['db']:
        raise ValueError('source db identity')
    with tempfile.TemporaryDirectory(prefix='i08-cost-', dir='/tmp') as td:
        tdir = Path(td)
        t0 = time.perf_counter_ns()
        copyroot = tdir / 'work'
        shutil.copytree(source, copyroot, symlinks=True)
        copy_s = (time.perf_counter_ns() - t0) / 1e9
        copy_before = inventory(copyroot)
        if copy_before != dict(source_before):
            raise ValueError('copy identity mismatch')
        m, cls, cfg_before, cfg_after = closure.configure(audit / 'm5', allow_advance=False)
        m.reset()
        timer = Timer()
        # Patch classes before first app construction; __init__ uses the same MRO.
        dummy = cls(copyroot / 'integrated')
        installed = install(timer, m, cls, dummy, copyroot)
        restore_io = patch_io(timer, copyroot)
        ops_det = []
        ops_timing = []
        current = [None]

        def set_sql(app):
            orig = app.l.sql
            def sql(*a, **kw):
                return timer.measure('ledger.sql', lambda: orig(*a, **kw))
            app.l.sql = sql

        def call(label, fn, summarize):
            before_t = timer.snap()
            before_s = all_stats(m)
            wc0 = len(m.WORKER_CALLS); fa0 = len(m.FULL_AUTHS)
            t0 = time.perf_counter_ns()
            val = None; err = None
            try:
                val = timer.measure('call.' + label, fn)
            except Exception as e:
                err = dict(type=type(e).__name__, message=str(e))
            wall = time.perf_counter_ns() - t0
            det = dict(label=label)
            if err is not None:
                det['error'] = err
            else:
                det.update(summarize(val))
            det['stats_delta'] = counts_stats_diff(before_s, all_stats(m), only_counts=True)
            timing = dict(label=label, wall_ns=wall, timer=timer.diff(before_t),
                          stats_delta=diff_maps(before_s, all_stats(m)),
                          worker_calls=[{k: v for k, v in e.items() if k not in ('profile', 'cache')}
                                        for e in m.WORKER_CALLS[wc0:]],
                          full_auths=m.FULL_AUTHS[fa0:])
            ops_det.append(det); ops_timing.append(timing)
            return val, err

        def counts_stats_diff(before, after, only_counts=False):
            out = {}
            for phase in sorted(set(before) | set(after)):
                db, da = before.get(phase, {}), after.get(phase, {})
                keys = sorted(set(db) | set(da))
                if only_counts:
                    keys = [k for k in keys if not k.endswith('_ns')]
                for k in keys:
                    d = da.get(k, 0) - db.get(k, 0)
                    if d:
                        out.setdefault(phase, {})[k] = d
            return out

        def rec_sum(v):
            row = v['row']
            return dict(status=v['status'], digest=v['digest'], token=v['token'],
                        row_index=row.get('index'), row_sha256=H(J(row)),
                        row_bytes=len(J(row)))

        def state_sum(v):
            return v

        def finish_sum(v):
            return dict(token=v['token'], status=v['status'])

        def run_session(tag, app, reopen=False):
            set_sql(app)
            def label(x): return ('reopen_' + x) if reopen else x
            call(label('recover'), lambda: app.act('recover'), lambda v: dict(token=v['token'], status=v['status']))
            call(label('state_check'), lambda: dict(state=state_token(app), head=app.worker_head,
                                                   obs_complete=bool(app._obs_complete())), state_sum)
            call(label('receipt_head'), lambda: app.act('receipt', exp['token']['u']), rec_sum)
            if not reopen:
                call('receipt_old_1', lambda: app.act('receipt', 1), rec_sum)
                call('recover_warm', lambda: app.act('recover'), lambda v: dict(token=v['token'], status=v['status']))
                bad = [('advance', exp['token']['u']),
                       ('confirmUnit', exp['token']['u']),
                       ('observe', exp['token']['u']),
                       ('packSegment', exp['token']['u']),
                       ('confirmArchive', exp['token']['u']),
                       ('reclaim', exp['token']['u'])]
                for op, idx in bad:
                    call('reject_' + op, lambda op=op, idx=idx: app.act(op, idx), lambda v: dict(value=v))
                call('reject_publish', lambda: app.publish(), lambda v: dict(value=v))
            call(label('finish'), lambda: app.act('finish'),
                 lambda v: dict(token=v['token'], status=v['status']))
            call(label('state_check_end'), lambda: dict(state=state_token(app), head=app.worker_head,
                                                      obs_complete=bool(app._obs_complete())), state_sum)
            call(label('close'), app.close, lambda v: dict(closed=True))

        run_session('s1', dummy, reopen=False)
        a2 = cls(copyroot / 'integrated')
        run_session('s2', a2, reopen=True)
        restore_io()
        copy_after = inventory(copyroot)
        copy_db_ok = filehash(copyroot / 'integrated/authority/ledger.db') == exp['db']
        source_after = inventory(source)
        if copy_after != copy_before:
            raise ValueError('copy changed')
        if source_after != source_before:
            raise ValueError('source changed')
        if not copy_db_ok:
            raise ValueError('copy database changed')
        # Deterministic assertions on all actual returns.
        for det in ops_det:
            lab = det['label']
            if 'error' not in det:
                if lab.endswith('recover') or lab == 'recover_warm':
                    if lab == 'reopen_recover':
                        want = exp['recover_status']
                    else:
                        want = exp['recover_status']
                    if det['status'] != want:
                        raise ValueError('recover status ' + lab)
                    if det['token'] != exp['token']:
                        raise ValueError('recover token ' + lab)
                if 'finish' in lab:
                    if exp['finish_status'] is None:
                        raise ValueError('finish accepted at 2244')
                    if det['status'] != exp['finish_status'] or det['token'] != exp['token']:
                        raise ValueError('finish result')
                if 'state_check' in lab:
                    if det['state'] != exp['token'] or det['head'] != exp['head'] or not det['obs_complete']:
                        raise ValueError('state check')
                if 'receipt' in lab and 'row_sha256' in det:
                    if det['token'] != exp['token']:
                        raise ValueError('receipt token')
            else:
                typ = det['error']['type']; msg = det['error']['message']
                if lab.startswith('reject_'):
                    want = 'NO_PUBLICATION_AUTHORIZATION' if lab == 'reject_publish' else 'NO_ADVANCE_AUTHORIZATION'
                    if not (typ == 'ValueError' and want in msg):
                        raise ValueError('reject op unexpected ' + lab + ' ' + typ + ' ' + msg)
                elif 'finish' in lab and exp['finish_error']:
                    if not (typ == 'ValueError' and msg == exp['finish_error']):
                        raise ValueError('finish reject unexpected')
                elif lab in ('receipt_old_1', 'receipt_head', 'reopen_receipt_head', 'recover', 'reopen_recover'):
                    raise ValueError('unexpected read error ' + lab + ' ' + typ + ' ' + msg)
        # verify no advance worker calls and no new units/txns.
        worker_kinds = {}
        for e in m.WORKER_CALLS:
            worker_kinds[e['kind']] = worker_kinds.get(e['kind'], 0) + 1
        if worker_kinds.get('advance', 0):
            raise ValueError('advance worker called')
        # Collect deterministic table counts from an immutable read-only copy handle.
        dbpath = copyroot / 'integrated/authority/ledger.db'
        with sqlite3.connect(dbpath.as_uri() + '?mode=ro&immutable=1', uri=True) as c:
            if c.execute('pragma integrity_check').fetchone() != ('ok',):
                raise ValueError('db integrity')
            tables = {}
            for t in ('runs', 'units', 'issued', 'obs', 'archives', 'requests',
                      'publication', 'publication_base', 'conflicts'):
                tables[t] = c.execute('select count(*) from ' + t).fetchone()[0]
            runs = c.execute('select u,a,rev from runs').fetchone()
            pub = c.execute('select g,digest from publication order by g').fetchall()
        if exp['table_counts'] is not None and tables != exp['table_counts']:
            raise ValueError('table counts')
        result = dict(
            snapshot=snapkey, source_files=source_before['files'],
            source_dirs=source_before['dirs'], source_inventory_sha256=source_before['digest'],
            copy_files=copy_before['files'], copy_dirs=copy_before['dirs'],
            copy_inventory_sha256=copy_before['digest'],
            source_db_sha256=exp['db'], copy_db_sha256=filehash(dbpath),
            source_preserved=True, copy_preserved=True,
            config=dict(BUDGET=m.BUDGET, WIDTH=m.WIDTH,
                        BOUNDARY_POINTS=list(m.BOUNDARY_POINTS),
                        mro=[c.__name__ for c in cls.__mro__],
                        installed=sorted(set(installed))),
            ops=ops_det, tables=tables, runs=list(runs), publication=[list(x) for x in pub],
            worker_kinds=worker_kinds, advance_worker_calls=0,
            full_auths_det=[{k: v for k, v in e.items() if k not in ('ns', 'worker_pid')}
                            for e in m.FULL_AUTHS],
            stats_counts=counts_stats(m), peaks=dict(m.PEAKS), boundaries=len(m.BOUNDARIES),
            new_advances=0, new_authority_transactions=0, new_reference=0,
        )
        timing = dict(snapshot=snapkey, setup=dict(copy_s=copy_s,
                      configure_and_install_s=None), ops=ops_timing,
                      stats_all=all_stats(m), peaks=dict(m.PEAKS),
                      total_wall_s=None)
        return result, timing


def original_summary(work2448):
    work = Path(work2448)
    ops = [json.loads(l) for l in (work / 'tg-operations.jsonl').read_text().splitlines()]
    by = {}
    for o in ops:
        by[o['op']] = by.get(o['op'], 0) + 1
    if len(ops) != 650 or by.get('confirmUnit') != 204 or by.get('observe') != 204 or by.get('confirmArchive') != 12:
        raise ValueError('original operation extent')
    ticks = []
    tot = dict(elapsed_s=0.0, worker_calls=0, worker_wall_s=0.0,
               advance_worker_wall_s=0.0, auths=0, auth_ns=0)
    for tick in range(133, 145):
        t = json.loads((work / f'tg-tick-{tick}.json').read_text())
        wc = t['worker_calls']; au = t['auths']
        kinds = {}
        for e in wc:
            kinds[e['kind']] = kinds.get(e['kind'], 0) + 1
        wwall = sum(e['wall'] for e in wc) / 1e9
        aww = sum(e['wall'] for e in wc if e['kind'] == 'advance') / 1e9
        ans = sum(e['ns'] for e in au) / 1e9
        ticks.append(dict(tick=tick, elapsed_s=t['elapsed_s'],
                          initial=t['initial'], final=t['final'], head=t['head'],
                          worker_calls=len(wc), worker_kinds=kinds,
                          worker_wall_s=wwall, advance_worker_wall_s=aww,
                          auths=len(au), auth_ns_s=ans,
                          boundaries=len(t.get('boundaries', []))))
        tot['elapsed_s'] += t['elapsed_s']; tot['worker_calls'] += len(wc)
        tot['worker_wall_s'] += wwall; tot['advance_worker_wall_s'] += aww
        tot['auths'] += len(au); tot['auth_ns'] += sum(e['ns'] for e in au)
    tot['auth_ns_s'] = tot.pop('auth_ns') / 1e9
    return dict(ops_total=len(ops), ops_by_kind=by,
                operations_sha256=filehash(work / 'tg-operations.jsonl'),
                ticks=ticks, totals=tot)


def main():
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument('--audit', default=str(DEFAULT_AUDIT))
    ap.add_argument('--work132', default=str(DEFAULT_W132))
    ap.add_argument('--work2448', default=str(DEFAULT_W2448))
    ap.add_argument('--worker', choices=('2244', '2448'))
    ap.add_argument('--out-result')
    ap.add_argument('--out-timing')
    ns = ap.parse_args()
    if ns.worker:
        snap = ns.work132 if ns.worker == '2244' else ns.work2448
        res, tim = worker(snap, ns.audit)
        print(json.dumps(dict(result=res, timing=tim)))
        return
    t0 = time.perf_counter()
    parts = []
    for key, path in (('2244', ns.work132), ('2448', ns.work2448)):
        cp = subprocess.run([sys.executable, '-B', str(Path(__file__).resolve()),
                             '--worker', key, '--audit', ns.audit,
                             '--work132', ns.work132, '--work2448', ns.work2448],
                            capture_output=True, text=True, check=True,
                            env=dict(os.environ, PYTHONDONTWRITEBYTECODE='1'))
        parts.append(json.loads(cp.stdout))
    orig = original_summary(ns.work2448)
    result = dict(status='ZERO_ADVANCE_LAYERED_COST_AND_MRO_EVIDENCE_WAIT_D',
                  measurements={p['result']['snapshot']: p['result'] for p in parts},
                  original_m7tg=orig,
                  inherited_suffix=dict(
                      verifier_sha256=filehash(ROOT / 'artifacts/D09_I08_ORIGIN144/suffix/verify_suffix.py'),
                      result_logical_json_sha256='0bc7842a49706807120ea81f55a86d8d6e07a540ae7a87b3c64e1092a919e9f9'),
                  new_advances=0, new_authority_transactions=0, new_reference=0,
                  write_paths='NOT_MEASURED_PENDING_D_AND_LIVE_AUTHORIZATION')
    timing = dict(status='ACTUAL_HOST_TIMING_ONCE', total_wall_s=time.perf_counter() - t0,
                  measurements={p['result']['snapshot']: p['timing'] for p in parts},
                  note='timing is one actual run on this host; result.json holds the deterministic evidence')
    if ns.out_result:
        Path(ns.out_result).write_text(json.dumps(result, ensure_ascii=False, sort_keys=True, indent=2) + '\n')
    if ns.out_timing:
        Path(ns.out_timing).write_text(json.dumps(timing, ensure_ascii=False, sort_keys=True, indent=2) + '\n')
    print(json.dumps(result, ensure_ascii=False, sort_keys=True, indent=2))


if __name__ == '__main__':
    main()
