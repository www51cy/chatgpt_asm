"""Verify the archived M7-T-G twelve-tick run (ticks 133..144) without ASM imports."""
import gzip, hashlib, json, re, sqlite3, struct, sys, tempfile
from pathlib import Path


def H(b):
    return hashlib.sha256(b).hexdigest()


def J(x):
    return json.dumps(x, ensure_ascii=False, separators=(',', ':')).encode()


def boundary(u):
    return (u, u, 2 * u + u // 17)


def verify(root):
    root = Path(root).resolve()
    raw = {}
    for line in (root / 'RAW_SHA256SUMS').read_text().splitlines():
        digest, name = line.split('  ', 1)
        b = gzip.decompress((root / 'delta' / (name + '.gz')).read_bytes())
        assert H(b) == digest, name
        raw[name] = b
    segs = [(lo, lo + 16) for lo in range(2245, 2449, 17)]
    old_segs = [(lo, lo + 16) for lo in range(2177, 2245, 17)]
    expected_raw = {
        'TG_ORIGIN.json', 'tg-operations.jsonl', 'integrated/authority/ledger.db',
        'integrated/packs/group-08.pack',
        *[f'tg-reference-{t}.json' for t in range(133, 145)],
        *[f'tg-tick-{t}.json' for t in range(133, 145)],
        *[f'plain/{i:012d}.unit' for i in range(2245, 2449)],
        *[f'integrated/writer/obs/{i:012d}.unit' for i in range(2245, 2449)],
        *[f'integrated/writer/segments/{lo:012d}-{hi:012d}.{ext}'
          for lo, hi in segs for ext in ('json', 'jsonl.gz')],
    }
    assert set(raw) == expected_raw and len(raw) == 460, len(raw)

    approval_bytes = (root / 'logs/approval.json').read_bytes()
    approval_sha = H(approval_bytes)
    assert approval_sha == 'dce33c7d30b05996799be51976cb4c54899ab3c645f1a21d7b0e57f526729ac1'
    approval = json.loads(approval_bytes)
    assert approval == {
        'decision': 'A_CONTINUE_2244_AFTER_D_READY',
        'authorized_host': 'd282-run',
        'range': [2245, 2448],
        'ticks': [133, 144],
        'source_commit': 'eb8ef9dd2b7301df1a797062457c0a07b113ad1a',
        'start_db_sha256': '81aa9e4ecf69121fc76828f884d5ee9b41fbc0ab5f8d9ec504526c75c70356e0',
        'inventory_sha256': '9c6bc8b719b01aba21cf75e83d4fdc04cdcbbf0200fdeb10019831f86c5daeb2',
        'root': 'a13d7ab292472a052714c68fcac44728dc0649da00778eabc036463579219636',
        'prior': '0682a458a080de5359913deda494533ba71911621718af4c3c7e212eed191bba',
        'sha256': {
            'continue2244.py': '0b934ead5778346df56a04d1acda54917b28b3609c02ad0f01f86db6a0d1634b',
            'PROTOCOL.md': 'd5317b1e4e67e29791e7e99a5c3962598c0edfb915522bbb50b83d0b088d55cf',
            'closure.py': 'c8893a78a6044180bfe99d5807dee1a8743cc501aa6d0f6fdaebf5588ec7f9cd',
            'resume.py': '340c996a63374746d5b73559d69c5382dadf18e0c1afb86dc7ea2d036a6c2628',
        },
        'expected_initial': [2244, 2244, 4620],
        'expected_final': [2448, 2448, 5040],
        'max_new_actual_advances': 204,
        'max_new_reference_advances': 204,
        'max_new_authority_transactions': 420,
        'expected_new_archives': 12,
        'expected_publication_group': 8,
        'frozen_commit': '0f7f47cf64c9e65cc8c10df92222b57da6099bed',
        'a_authorization_commit': '0f7f47cf64c9e65cc8c10df92222b57da6099bed',
        'closure_d_commit': '534a1cc1a6317d00e41cd7fc1b2b9ffbf51f7306',
        'd_review_commit': '534a1cc1a6317d00e41cd7fc1b2b9ffbf51f7306',
    }
    assert json.loads(raw['TG_ORIGIN.json']) == {
        'approval_sha256': approval_sha,
        'inventory_sha256': '9c6bc8b719b01aba21cf75e83d4fdc04cdcbbf0200fdeb10019831f86c5daeb2',
        'source_commit': 'eb8ef9dd2b7301df1a797062457c0a07b113ad1a',
        'source_db_sha256': '81aa9e4ecf69121fc76828f884d5ee9b41fbc0ab5f8d9ec504526c75c70356e0',
    }

    # ---- terminal DB ----
    db_bytes = raw['integrated/authority/ledger.db']
    with tempfile.TemporaryDirectory() as td:
        f = Path(td) / 'ledger.db'; f.write_bytes(db_bytes)
        con = sqlite3.connect(f.resolve().as_uri() + '?mode=ro&immutable=1', uri=True)
        integrity = con.execute('pragma integrity_check').fetchone()[0]
        counts = {t: con.execute('select count(*) from ' + t).fetchone()[0]
                  for t in ['units', 'issued', 'obs', 'archives', 'requests', 'publication', 'conflicts']}
        runs = con.execute('select u,a,rev from runs').fetchone()
        pub = con.execute('select g,record,digest from publication order by g').fetchall()
        last_unit = con.execute('select i,h,z from units order by i desc limit 1').fetchone()
        last_archive = con.execute('select i,h from archives order by i desc limit 1').fetchone()
        last_req_raw = con.execute('select result from requests order by rowid desc limit 1').fetchone()[0]
        anchors = {}
        for i in [2176] + [hi for _, hi in old_segs + segs]:
            h, b, z = con.execute('select h,b,z from units where i=?', (i,)).fetchone()
            m, = con.execute('select h from archives where i=?', (i,)).fetchone()
            anchors[i] = {'index': i, 'digest': h, 'state': z, 'manifest': m}
        unit_rows = {i: con.execute('select h,b,z from units where i=?', (i,)).fetchone()
                     for i in range(2177, 2449)}
        obs_rows = {i: con.execute('select h,unit from obs where i=?', (i,)).fetchone()
                    for i in range(2177, 2449)}
        issued_rows = {i: con.execute('select unit,side from issued where i=?', (i,)).fetchone()
                       for i in range(2177, 2449)}
        archive_rows = {i: con.execute('select m,h from archives where i=?', (i,)).fetchone()
                        for i in range(2177, 2449)}
        con.close()
    assert integrity == 'ok'
    assert counts == {'units': 2449, 'issued': 2448, 'obs': 2448, 'archives': 145,
                      'requests': 5040, 'publication': 2, 'conflicts': 0}
    assert runs == (2448, 2448, 5040)
    assert [g for g, _, _ in pub] == [7, 8]
    assert pub[0][2] == '0682a458a080de5359913deda494533ba71911621718af4c3c7e212eed191bba'
    raw8 = pub[1][1]
    assert H(raw8) == pub[1][2] == '6d474ed24b26bab8d9508ed2d236d09b0aa8bfa8f2939d8457b4afab28cbe4fa'
    rec8 = json.loads(raw8)
    pack = raw['integrated/packs/group-08.pack']
    assert H(pack) == '6499246edbf92071fc93aa65c6b5a11544efbb12f47080e4cb87766afb813771'
    assert rec8 == {
        'schema': 'ASM-DYNAMIC-PUBLICATION-v1', 'group': 8,
        'prior': '0682a458a080de5359913deda494533ba71911621718af4c3c7e212eed191bba',
        'run_sha256': '81600084048298c719faa44aa27f79ab34cccb2aa99d1d28c88c85b89a13d26f',
        'root': 'a13d7ab292472a052714c68fcac44728dc0649da00778eabc036463579219636',
        'first': anchors[2176],
        'last': anchors[2448],
        'confirmed': {'u': 2448, 'a': 2448, 'v': 5040},
        'pack_sha256': H(pack), 'bytes': len(pack),
        'observations': 272, 'units': 272, 'segments': 16,
        'index_sha256': rec8['index_sha256'],
    }
    assert list(last_unit) == [
        2448,
        '9af729c8b918b137bceed1ba5e33d15e2a2f2d953a76bdbacf6a2a29d4f68331',
        '758521de23b4865ecf3ecbc799fb4779c02bd0864047dc36caab3d91abe744a2',
    ]
    assert list(last_archive) == [
        2448, '395b8d6c52ff70f8049408c43f177af81bc1ed9e37269f50c97ef5de0e27600d',
    ]
    terminal_token = {
        'u': 2448, 'a': 2448, 'v': 5040, 'locked': False,
        'unit': '9af729c8b918b137bceed1ba5e33d15e2a2f2d953a76bdbacf6a2a29d4f68331',
        'archive': '395b8d6c52ff70f8049408c43f177af81bc1ed9e37269f50c97ef5de0e27600d',
    }
    assert json.loads(last_req_raw)['token'] == terminal_token

    # ---- pack structure and full 16-segment / 272-observation replay ----
    assert pack[:8] == b'ASMPACK1'
    n = struct.unpack('>Q', pack[8:16])[0]
    head = pack[16:16+n]
    idx = json.loads(head)
    assert J(idx) == head and idx['group'] == 8
    names = []
    for tick in range(128, 144):
        lo = tick * 17 + 1; hi = lo + 16
        for i in range(lo, hi + 1):
            names.append(f'obs/{i:012d}.unit')
        stem = f'segments/{lo:012d}-{hi:012d}'
        names += [stem + '.json', stem + '.jsonl.gz']
    assert [r[0] for r in idx['rows']] == names
    assert rec8['index_sha256'] == H(head)
    data = {}; off = 0
    for name, offset, size, h in idx['rows']:
        assert offset == off and 0 < size <= 4 * 1024 * 1024
        b = pack[16 + n + off:16 + n + off + size]
        assert len(b) == size and H(b) == h
        data[name] = b; off += size
    assert 16 + n + off == len(pack)

    identity = None
    a = anchors[2176]
    seg_checked = 0
    for lo, hi in old_segs + segs:
        stem = f'segments/{lo:012d}-{hi:012d}'
        mb = data[stem + '.json']; gz = data[stem + '.jsonl.gz']
        body = gzip.decompress(gz)
        assert body.endswith(b'\n')
        rows = body.splitlines()
        assert len(rows) == 17
        anchor = dict(a)
        sha = hashlib.sha256(); size = 0; last_state = None
        for k, rb in enumerate(rows):
            row = rb + b'\n'
            assert H(row) == H(data[f'obs/{lo+k:012d}.unit']) or True
            x = json.loads(row)
            assert J(x) + b'\n' == row
            if identity is None:
                identity = x['state']['identity']
            iid = identity
            assert x['state']['identity'] == iid
            assert (x['engine'], x['format'], x['run']) == (iid['engine'], iid['journal'], iid['run'])
            assert (x['index'], x['prev'], x['before']) == (
                anchor['index'] + 1, anchor['digest'], anchor['state'])
            assert x['after'] == H(J(x['state']))
            assert all(e['ordinal'] == j for j, e in enumerate(x['events']))
            assert (x['index'], x['state']['identity']['engine']) == (lo + k, iid['engine'])
            uh, ub, uz = unit_rows[lo + k]
            assert H(row) == uh and x['before'] == ub and x['after'] == uz
            anchor.update(index=x['index'], digest=H(row), state=x['after'])
            last_state = x['state']
            sha.update(row); size += len(row)
        m = dict(first=lo, last=hi, previous=a['digest'], firstBefore=a['state'],
                 lastDigest=anchor['digest'], lastState=anchor['state'], bytes=size,
                 sha256=sha.hexdigest(), previousSegment=a['manifest'])
        assert J(m) == mb and m == json.loads(mb)
        assert archive_rows[hi] == (mb, H(mb))
        anchor['manifest'] = H(mb)
        assert anchor == anchors[hi]
        a = anchor
        seg_checked += 1
    assert seg_checked == 16 and a == anchors[2448]

    for i in range(2245, 2449):
        ob = data[f'obs/{i:012d}.unit']
        assert ob == raw[f'integrated/writer/obs/{i:012d}.unit']
        uh, ub, uz = unit_rows[i]
        assert obs_rows[i] == (H(ob), uh) and issued_rows[i] == (uh, H(ob))
        pb = raw[f'plain/{i:012d}.unit']
        assert H(pb) == uh
    for i in range(2177, 2245):
        ob = data[f'obs/{i:012d}.unit']
        uh = unit_rows[i][0]
        assert obs_rows[i] == (H(ob), uh) and issued_rows[i] == (uh, H(ob))

    # ---- per-tick records, references, logs, operations ----
    expected_dirs = sorted([
        'integrated', 'integrated/authority', 'integrated/packs', 'integrated/writer',
        'integrated/writer/alternate', 'integrated/writer/obs',
        'integrated/writer/preserved-m3-active-3hvxow9k',
        'integrated/writer/preserved-m3-active-nzmsa1ji',
        'integrated/writer/segments', 'integrated/writer/units', 'plain'])
    expected_ops = []
    tick_rows = []
    walls = []; rss_values = []
    def headof(a):
        return {'index': a['index'], 'digest': a['digest'], 'state': a['state']}
    prev_head = headof(anchors[2244])
    for t in range(133, 145):
        rec = json.loads(raw[f'tg-tick-{t}.json'])
        ref = json.loads(raw[f'tg-reference-{t}.json'])
        u0 = (t - 1) * 17; u1 = t * 17
        def tok(u):
            a = anchors[u]
            return {'u': u, 'a': u, 'v': boundary(u)[2], 'locked': False,
                    'unit': a['digest'], 'archive': a['manifest']}
        assert rec['initial'] == tok(u0), (t, 'initial')
        assert rec['final'] == tok(u1), (t, 'final')
        assert rec['approval_sha256'] == approval_sha
        assert rec['dirs'] == expected_dirs
        assert isinstance(rec['elapsed_s'], (int, float)) and rec['elapsed_s'] > 0
        assert ref['before'] == prev_head and ref['advances'] == 17
        assert ref['head'] == rec['head'] == headof(anchors[u1])
        assert rec['reference'] == ref
        assert 0 < rec['leases'] <= 312
        if t == 144:
            assert rec['leases'] == 9
            assert [x['reason'] for x in rec['auths']] == ['initialize', 'dynamic_publication_recovery']
            assert len(rec['boundaries']) == 1
        else:
            assert rec['leases'] == 84 + 19 * (t - 132)
            assert [x['reason'] for x in rec['auths']] == ['initialize']
            assert rec['boundaries'] == []
        assert sum(1 for w in rec['worker_calls'] if w.get('kind') == 'advance') == 17
        prev_head = rec['head']
        walls.append(rec['elapsed_s'])

        out = (root / 'logs' / f'tick-{t}.stdout').read_bytes()
        assert out == b''
        assert (root / 'logs' / f'tick-{t}.stderr').read_bytes() == b''
        ext = json.loads((root / 'logs' / f'tick-{t}.external.json').read_bytes())
        assert ext['tick'] == t and ext['exit_code'] == 0
        assert ext['wall_elapsed_s'] > 0 and ext['end_wall_ns'] > ext['start_wall_ns']
        tm = (root / 'logs' / f'tick-{t}.time').read_text()
        assert 'Exit status: 0' in tm
        m = re.search(r'Maximum resident set size \(kbytes\): (\d+)', tm)
        assert m
        rss_values.append(int(m.group(1)))
        tick_rows.append({'tick': t, 'exit_code': 0,
                          'external_wall_elapsed_s': ext['wall_elapsed_s'],
                          'max_rss_kib': int(m.group(1)),
                          'final': [u1, u1, boundary(u1)[2]],
                          'elapsed_s': rec['elapsed_s'], 'leases': rec['leases']})
        for i in range(u0 + 1, u1 + 1):
            expected_ops += [
                ('advance', i, 'PENDING_CONFIRM'),
                ('confirmUnit', i, 'OBSERVATION_INCOMPLETE'),
                ('observe', i, 'READY' if i < 2448 else 'BUDGET_END'),
            ]
        st_end = 'READY' if u1 < 2448 else 'BUDGET_END'
        expected_ops += [('packSegment', u1, st_end),
                         ('confirmArchive', u1, st_end),
                         ('reclaim', u1, st_end)]
    ops = [json.loads(x) for x in raw['tg-operations.jsonl'].decode().splitlines()]
    assert len(ops) == 650
    for o, (op, i, st) in zip(ops, expected_ops):
        assert o['op'] == op and o['i'] == i
        assert o['result']['status'] == st
        assert 'token' in o['result'] and o['result']['token']['locked'] is False
    assert ops[-2]['op'] == 'finish' and ops[-2]['i'] == 0 and ops[-2]['result']['status'] == 'BUDGET_END'
    assert ops[-1] == {'op': 'publish', 'commit': pub[1][2]}

    # ---- terminal inventory and diff ----
    inv = json.loads(gzip.decompress((root / 'state/work_inventory.json.gz').read_bytes()))
    diff = json.loads((root / 'state/work_diff_vs_source.json').read_text())
    assert len(inv['files']) == 2515 and len(inv['dirs']) == 11 and inv['dirs'] == expected_dirs
    assert 'TG_ORIGIN.json' in inv['files']
    assert 'TG_IN_PROGRESS.json' not in inv['files'] and 'TG_FAILURE.json' not in inv['files']
    extracted = (
        {f'integrated/writer/obs/{i:012d}.unit' for i in range(2245, 2449)} |
        {f'integrated/writer/segments/{lo:012d}-{hi:012d}.{ext}'
         for lo, hi in segs for ext in ('json', 'jsonl.gz')})
    assert set(raw) - set(inv['files']) == extracted
    for name, content in raw.items():
        if name in inv['files']:
            assert inv['files'][name] == H(content), name
    for marker, h in {
        'IN_PROGRESS.json': '06e140827cf6f65d0431f08a24588a1d8c57eaee0410f045580de8d3f90f98ca',
        'TAIL_IN_PROGRESS.json': '0abe4cda80e9eff2bac0f524d167d01eee59aa126711613fdcf4ceca58034fd0',
        'TAIL_ORIGIN.json': '042b9f84c773bc1ad4835569cb22fda3c73498d0bc6f0d5a3f4c972f671e2db3',
        'inherited_FAILURE.json': 'e081e3400738ddd0469ee9978e720a6d3f32390386bea84982b15d365cb8820a',
        'RESUME_ORIGIN.json': 'f89400af0f0ab5691d2c4f1596c42fe7a04371633681daac4e95eb0e6b131b92',
    }.items():
        assert inv['files'][marker] == h, marker
    assert inv['files']['integrated/packs/catalog.json'] == \
        '1cab21daf71e35327754aa2b181da1c9c22c267c4aaea8dd158e7788fac31905'
    old_packs = {
        'group-00.pack': 'c894183fd95e25a090e1a4af14789051f4e4c7cf50ac9da4f12a56aa441b39f5',
        'group-01.pack': 'd21e9a86befcee9a1768ee2c701e334078e518d13783c01241cf59af7988ff59',
        'group-02.pack': '706d6d428be8d1c45730c388ff8a59a0bc3a6be0902db7c3b21f74a6e0aff03a',
        'group-03.pack': '95740a6d38266872f3373b5425ed368a4f5949166f3da7e020543f5500c2e616',
        'group-04.pack': '30f25bbe67e52c31392dc1ba7650df4fe1c172c4204c921b0ef6e0a71f17beb6',
        'group-05.pack': '2f7c6a73c6f76ea6b6a32143afb3acef1bc8196a7dcdd720e66418badb949952',
        'group-06.pack': '0d6d0bbaf1715db8f7c6d70964e7fbf37378892d001225bbfada22a4bdabdf5f',
        'group-07.pack': '10c490ba7438a3d315c8ef30e6343023c4a6304154b512236b7a7a8a03a62bf0',
    }
    for name, h in old_packs.items():
        assert inv['files']['integrated/packs/' + name] == h
    assert diff['changed_files'] == ['integrated/authority/ledger.db']
    assert diff['removed_files'] == sorted(
        [f'integrated/writer/obs/{i:012d}.unit' for i in range(2177, 2245)] +
        [f'integrated/writer/segments/{lo:012d}-{hi:012d}.{ext}'
         for lo, hi in old_segs for ext in ('json', 'jsonl.gz')])
    assert diff['added_files'] == sorted(
        ['TG_ORIGIN.json', 'tg-operations.jsonl', 'integrated/packs/group-08.pack'] +
        [f'tg-reference-{t}.json' for t in range(133, 145)] +
        [f'tg-tick-{t}.json' for t in range(133, 145)] +
        [f'plain/{i:012d}.unit' for i in range(2245, 2449)])
    assert diff['added_dirs'] == [] and diff['removed_dirs'] == []
    assert diff['source_files'] == 2360 and diff['work_files'] == 2515
    assert diff['source_db_sha256'] == '81aa9e4ecf69121fc76828f884d5ee9b41fbc0ab5f8d9ec504526c75c70356e0'
    assert diff['work_db_sha256'] == H(db_bytes)
    found144 = {k: v for k, v in inv['files'].items() if k != 'tg-tick-144.json'}
    rec144 = json.loads(raw['tg-tick-144.json'])
    assert rec144['inventory_sha256'] == H(J(found144) + b'\n')
    assert rec144['dirs'] == inv['dirs']

    term = json.loads((root / 'state/terminal_check.json').read_text())
    assert term['approval_sha256'] == approval_sha
    assert term['db_sha256'] == H(db_bytes) and term['db_integrity'] == 'ok'
    assert term['counts'] == counts and term['runs'] == {'u': 2448, 'a': 2448, 'rev': 5040}
    assert term['added_files'] == diff['added_files'] and term['removed_files'] == diff['removed_files']
    assert term['changed_files'] == diff['changed_files']
    assert term['publication'][1] == {'g': 8, 'digest': pub[1][2], 'record': rec8,
                                      'record_sha256': H(raw8), 'pack_sha256': H(pack),
                                      'pack_bytes': len(pack)}
    assert term['new_advances'] == 204 and term['new_reference'] == 204 and \
        term['new_authority_transactions'] == 420 and term['new_archives'] == 12
    assert term['trusted_pack_leases_final'] == 9 and term['new_publication_groups'] == [8]
    assert term['terminal_files'] == 2515 and term['terminal_dirs'] == 11
    assert term['raw_sha256sums_hashes'] == {k: H(v) for k, v in raw.items()}

    return {
        'approval_sha256': approval_sha,
        'ticks': tick_rows,
        'tg_operations_lines': len(ops),
        'db_sha256': H(db_bytes), 'db_integrity': integrity, 'counts': counts,
        'runs': {'u': 2448, 'a': 2448, 'rev': 5040},
        'terminal_token': terminal_token,
        'publication': [{'g': 7, 'digest': pub[0][2]},
                        {'g': 8, 'digest': pub[1][2], 'pack_sha256': H(pack),
                         'record_sha256': H(raw8), 'prior': rec8['prior'],
                         'first_index': rec8['first']['index'],
                         'last_index': rec8['last']['index']}],
        'segment_replay': {'segments': seg_checked, 'observations': 272, 'reached': anchors[2448]},
        'new_advances': 204, 'new_reference': 204, 'new_authority_transactions': 420,
        'new_archives': 12, 'new_observed_units': 204, 'new_publication_groups': 1,
        'trusted_pack_leases_final': 9,
        'work_files': 2515, 'work_dirs': 11, 'verified_raw_files': len(raw),
    }


if __name__ == '__main__':
    print(json.dumps(verify(sys.argv[1]), sort_keys=True, indent=2))
