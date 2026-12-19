"""Full terminal machine acceptance for the archived 2448 scene (read-only on source).

Checks, using the fixed dependency tree only for an isolated read-only reopen and
micro-action checker (no advance/publish command is invoked):
  * original work scene matches archived terminal inventory (2515 files/11 dirs);
  * terminal DB integrity/counts/runs, old work132 rows preserved in all tables;
  * publication g7+g8 records present and exact;
  * micro-action checker accepts all 204 new observations with DB three-way bindings
    and rejects two tampered observations (wrong unit / altered access);
  * isolated copy reopens via recover to terminal BUDGET_END at 2448, D=U, O(U),
    full history, requests 5040, publications 6d47.../0682..., five out-of-range /
    unauthorized actions rejected, zero advance/tick worker calls and unchanged
    copy and original.
"""
import gzip, hashlib, json, resource, shutil, sqlite3, sys, tempfile, time
from pathlib import Path

H = lambda b: hashlib.sha256(b).hexdigest()
J = lambda x: json.dumps(x, ensure_ascii=False, separators=(',', ':')).encode()

def need(x, msg):
    if not x:
        raise AssertionError(msg)

def inv(p):
    return {str(f.relative_to(p)): H(f.read_bytes()) for f in p.rglob('*') if f.is_file()}

def dirs(p):
    return sorted(str(f.relative_to(p)) for f in p.rglob('*') if f.is_dir())

def read_raw(pkg):
    out = {}
    for line in (pkg / 'RAW_SHA256SUMS').read_text().splitlines():
        d, n = line.split('  ', 1)
        b = gzip.decompress((pkg / 'delta' / (n + '.gz')).read_bytes())
        need(H(b) == d, 'raw digest ' + n)
        out[n] = b
    return out

def main(pkg, dep, work, source):
    pkg = Path(pkg).resolve(); dep = Path(dep).resolve()
    work = Path(work).resolve(); source = Path(source).resolve()
    raw = read_raw(pkg)
    term_inv = json.loads(gzip.decompress((pkg / 'state/work_inventory.json.gz').read_bytes()))
    terminal_token = {
        'u': 2448, 'a': 2448, 'v': 5040, 'locked': False,
        'unit': '9af729c8b918b137bceed1ba5e33d15e2a2f2d953a76bdbacf6a2a29d4f68331',
        'archive': '395b8d6c52ff70f8049408c43f177af81bc1ed9e37269f50c97ef5de0e27600d',
    }
    expected_head = {
        'index': 2448,
        'digest': '9af729c8b918b137bceed1ba5e33d15e2a2f2d953a76bdbacf6a2a29d4f68331',
        'state': '758521de23b4865ecf3ecbc799fb4779c02bd0864047dc36caab3d91abe744a2',
    }
    start = time.time()

    # ---- original work scene vs archived inventory ----
    w_inv = inv(work); w_dirs = dirs(work)
    need(w_inv == term_inv['files'] and w_dirs == term_inv['dirs'], 'original work inventory mismatch')

    # ---- DB integrity, counts, old rows preserved, publication ----
    db_raw = raw['integrated/authority/ledger.db']
    need(H(db_raw) == 'b0570b4d68f911ec46cf58b32500d915a753278cf1cef3576a76dd7a17be5b69', 'terminal db sha')
    tables = ['units', 'archives', 'obs', 'requests', 'issued', 'publication', 'conflicts', 'publication_base']
    with tempfile.TemporaryDirectory() as tmp:
        tf = Path(tmp) / 'term.db'; sf = Path(tmp) / 'src.db'
        tf.write_bytes(db_raw); sf.write_bytes((source / 'integrated/authority/ledger.db').read_bytes())
        tc = sqlite3.connect(tf.resolve().as_uri() + '?mode=ro&immutable=1', uri=True)
        sc = sqlite3.connect(sf.resolve().as_uri() + '?mode=ro&immutable=1', uri=True)
        need(tc.execute('pragma integrity_check').fetchone()[0] == 'ok', 'terminal db integrity')
        counts = {t: tc.execute('select count(*) from ' + t).fetchone()[0] for t in tables}
        need(counts == {'units': 2449, 'issued': 2448, 'obs': 2448, 'archives': 145,
                        'requests': 5040, 'publication': 2, 'conflicts': 0,
                        'publication_base': 1}, 'terminal counts')
        for t in tables:
            old = set(sc.execute('select * from ' + t))
            new = set(tc.execute('select * from ' + t))
            need(old <= new, 'old rows not preserved ' + t)
        need(tc.execute('select u,a,rev from runs').fetchone() == (2448, 2448, 5040), 'runs D=U')
        pubrows = tc.execute('select g,digest from publication order by g').fetchall()
        need(pubrows == [(7, '0682a458a080de5359913deda494533ba71911621718af4c3c7e212eed191bba'),
                         (8, '6d474ed24b26bab8d9508ed2d236d09b0aa8bfa8f2939d8457b4afab28cbe4fa')],
             'publication rows')
        need(tc.execute('select * from publication_base').fetchall() ==
             [(6, '0d6d0bbaf1715db8f7c6d70964e7fbf37378892d001225bbfada22a4bdabdf5f')],
             'publication base')
        lu = tc.execute('select i,h,z from units order by i desc limit 1').fetchone()
        need(lu == (2448, terminal_token['unit'], expected_head['state']), 'last unit')
        la = tc.execute('select i,h from archives order by i desc limit 1').fetchone()
        need(la == (2448, terminal_token['archive']), 'last archive')
        lr = json.loads(tc.execute('select result from requests order by rowid desc limit 1').fetchone()[0])
        need(lr['token'] == terminal_token, 'last request token')
        tc.close(); sc.close()

    out = {
        'original_inventory_files': len(w_inv), 'original_inventory_dirs': len(w_dirs),
        'db_sha256': H(db_raw), 'db_integrity': 'ok', 'db_counts': counts,
        'old_rows_subset_all_tables': True,
        'runs': {'u': 2448, 'a': 2448, 'rev': 5040},
        'publication': [{'g': g, 'digest': d} for g, d in pubrows],
    }

    # ---- micro-action checker on all 204 new observations ----
    sys.path.insert(0, str(dep / 'm7tc')); import closure as c
    m, cls, _, _ = c.configure(dep / 'm5'); c.check(m, cls); m.reset()
    root_hash = H((work / 'integrated/writer/root').read_bytes())
    prev = json.loads((work / 'plain' / '000000002244.unit').read_bytes())['state']
    reports = []; neg = []
    db = sqlite3.connect((work / 'integrated/authority/ledger.db').as_uri() + '?mode=ro&immutable=1', uri=True)
    with tempfile.TemporaryDirectory() as tmp:
        d = Path(tmp)
        for i in range(2245, 2449):
            b = (work / 'plain' / f'{i:012d}.unit').read_bytes()
            raw_obs = raw[f'integrated/writer/obs/{i:012d}.unit']
            x = json.loads(b); z = json.loads(raw_obs)
            need(J(x) + b'\n' == b and J(z) == raw_obs, 'canonical ' + str(i))
            need(db.execute('select unit,side from issued where i=?', (i,)).fetchone() ==
                 (H(b), H(raw_obs)), 'issued binding ' + str(i))
            need(db.execute('select h,unit from obs where i=?', (i,)).fetchone() ==
                 (H(raw_obs), H(b)), 'obs row binding ' + str(i))
            need(db.execute('select h,b,z from units where i=?', (i,)).fetchone() ==
                 (H(b), x['before'], x['after']), 'units row binding ' + str(i))
            pp = d / f"{x['run']}-{i}.gz"
            pp.write_bytes(gzip.compress(raw_obs, mtime=0))
            token = dict(z, file=pp.name, sha256=H(raw_obs), steps=len(z['steps']))
            r = m.m1.ports.check(d, token, b, prev, root_hash, 'ORIGIN_LIVE')
            reports.append({'i': i, 'words': r['words'], 'ports': r['ports'], 'links': len(r['links'])})
            if i == 2448:
                bad = json.loads(raw_obs); bad['unit'] = '0' * 64
                badraw = J(bad); pp.write_bytes(gzip.compress(badraw, mtime=0))
                badtok = dict(bad, file=pp.name, sha256=H(badraw), steps=len(bad['steps']))
                try:
                    m.m1.ports.check(d, badtok, b, prev, root_hash, 'ORIGIN_LIVE')
                except AssertionError:
                    neg.append('wrong_unit_even_with_new_digest')
                else:
                    raise AssertionError('wrong unit accepted')
                bad = json.loads(raw_obs); bad['steps'][0][3][0][2] = '18446744073709551615'
                badraw = J(bad); pp.write_bytes(gzip.compress(badraw, mtime=0))
                badtok = dict(bad, file=pp.name, sha256=H(badraw), steps=len(bad['steps']))
                try:
                    m.m1.ports.check(d, badtok, b, prev, root_hash, 'ORIGIN_LIVE')
                except AssertionError:
                    neg.append('altered_access_even_with_new_digest')
                else:
                    raise AssertionError('altered access accepted')
            prev = x['state']
    db.close()
    need(not m.WORKER_CALLS, 'unexpected worker calls during micro actions')
    out['micro_actions'] = {
        'observations_verified': len(reports), 'negative': neg,
        'total_words': sum(r['words'] for r in reports),
        'total_ports': sum(r['ports'] for r in reports),
        'total_links': sum(r['links'] for r in reports),
    }

    # ---- isolated read-only reopen of terminal work ----
    resource.setrlimit(resource.RLIMIT_NOFILE, (512, resource.getrlimit(resource.RLIMIT_NOFILE)[1]))
    m2, cls2, _, _ = c.configure(dep / 'm5'); c.check(m2, cls2); m2.reset()
    with tempfile.TemporaryDirectory(prefix='tg2448-reopen-') as tmp:
        wc = Path(tmp) / 'work'; shutil.copytree(work, wc)
        a = cls2(wc / 'integrated')
        try:
            r = a.act('recover')
            need(r['status'] == 'BUDGET_END' and r['token'] == terminal_token, 'reopen recover')
            reopen_status = r['status']
            need(a.worker_head == expected_head, 'reopen head')
            need(a.l.one('select u,a,rev from runs') == (2448, 2448, 5040), 'reopen runs D=U')
            need(a.l.state() == terminal_token and not list(a.l.s.iterdir()), 'reopen state/spool')
            hist = a.l.history()
            need(hist == [(wc / 'plain' / m2.name(i)).read_bytes() for i in range(1, 2449)], 'reopen history')
            need(a._obs_complete(), 'reopen O(U)')
            need(a.l.one('select count(*) from requests') == (5040,), 'reopen requests')
            need(a.l.one('select digest from publication where g=7') ==
                 ('0682a458a080de5359913deda494533ba71911621718af4c3c7e212eed191bba',), 'reopen pub g7')
            need(a.l.one('select digest from publication where g=8') ==
                 ('6d474ed24b26bab8d9508ed2d236d09b0aa8bfa8f2939d8457b4afab28cbe4fa',), 'reopen pub g8')
            neg2 = {}
            for op, i in [('advance', 2449), ('confirmUnit', 2449), ('observe', 2449), ('packSegment', 2449)]:
                try:
                    a.act(op, i)
                except ValueError as e:
                    neg2[op] = str(e)
                else:
                    raise AssertionError('unauthorized accepted ' + op)
            try:
                a.publish()
            except ValueError as e:
                neg2['publish'] = str(e)
            else:
                raise AssertionError('unauthorized publish accepted')
            need(neg2 == {'advance': 'bounded index',
                          'confirmUnit': 'bounded index',
                          'observe': 'bounded index',
                          'packSegment': 'bounded index',
                          'publish': 'NO_PUBLICATION_AUTHORIZATION'}, 'negative reasons ' + str(neg2))
            need(a.l.state() == terminal_token and a.l.one('select count(*) from requests') == (5040,),
                 'reopen unchanged')
            need(not any(w['kind'] == 'advance' for w in m2.WORKER_CALLS), 'reopen advance calls')
            calls = len(m2.WORKER_CALLS)
        finally:
            a.close()
        need(inv(wc) == w_inv and dirs(wc) == term_inv['dirs'], 'reopen copy modified')
    out['reopen'] = {
        'status': reopen_status, 'token': terminal_token, 'head': expected_head,
        'D_equals_U': True, 'O_of_U': True, 'history_rows': len(hist), 'spool_empty': True,
        'requests': 5040, 'negative': neg2, 'advance_worker_calls': 0,
        'worker_startup_calls': calls, 'copy_unchanged': True,
        'new_advances': 0, 'new_authority_transactions': 0,
    }

    # ---- original scene untouched ----
    need(inv(work) == w_inv and dirs(work) == term_inv['dirs'], 'original work changed')
    out['original_scene_unchanged'] = True
    out['elapsed_s'] = time.time() - start
    return out

if __name__ == '__main__':
    print(json.dumps(main(*sys.argv[1:5]), sort_keys=True, indent=2))
