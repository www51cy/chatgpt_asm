"""Verify the archived successful six-slice run without ASM imports or computation."""
import gzip, hashlib, json, re, sqlite3, sys, tempfile
from pathlib import Path


def H(b):
    return hashlib.sha256(b).hexdigest()


def verify(root):
    root = Path(root)
    raw = {}
    for line in (root / 'RAW_SHA256SUMS').read_text().splitlines():
        digest, name = line.split('  ', 1)
        b = gzip.decompress((root / 'delta' / (name + '.gz')).read_bytes())
        assert H(b) == digest, name
        raw[name] = b
    expected_raw = {
        'TF_ORIGIN.json', 'TF_OPERATIONS.jsonl',
        *[f'TF_CUT-{k}.json' for k in range(6)],
        'integrated/authority/ledger.db',
        *[f'integrated/writer/obs/{i:012d}.unit' for i in range(2241, 2245)],
        'integrated/writer/segments/000000002228-000000002244.json',
        'integrated/writer/segments/000000002228-000000002244.jsonl.gz',
    }
    assert set(raw) == expected_raw

    approval_sha = H((root / 'logs/approval.json').read_bytes())
    assert approval_sha == 'b19914e4ef63664b6e51a8c3ae1b41ad13e0c4bedbd91827ca10f3250c2d77f8'
    approval = json.loads((root / 'logs/approval.json').read_bytes())
    assert approval['decision'] == 'A_STABLE_HOST_SLICE132_AFTER_D_READY'
    assert approval['authorized_host'] == 'd282-run'
    assert approval['failed_attempt_commit'] == '03ba1cb700823a6fe83dfa09ba3cf2a2e97fc119'
    assert approval['frozen_commit'] == '237c9ef36e1978da1ef29a8d5bc1b625b1f823bc'
    assert approval['d_review_commit'] == approval['stopped_d_commit'] == 'a0fcf339875d1254f4e3312c570c0d7e8c909ab5'
    assert approval['a_authorization_commit'] == '8eb345e25706d78828e3e08f83faa823434befc0'
    assert approval['sha256']['slice132.py'] == 'f7b55af712d9a6299cc4132bf71da7ec8e100b42ef038b2e4ece4050b5b8ddf6'
    assert approval['sha256']['PROTOCOL.md'] == '6a0ad939ea067e25f3fd75fbd23f1f87139b45d77d4b2f6a4aeef2501c7df465'
    origin = json.loads(raw['TF_ORIGIN.json'])
    assert origin == {
        'approval_sha256': approval_sha,
        'inventory_sha256': '0e9538808be0239ab5db150d944aa39162cb343cea3b1e973da3fda4288dbf4d',
        'source_commit': 'a2c4bfee45dc1bd3b6c4b22db1676474eb4cb943',
    }

    cuts = [json.loads(raw[f'TF_CUT-{k}.json']) for k in range(6)]
    expected_dirs = [
        'integrated', 'integrated/authority', 'integrated/packs', 'integrated/writer',
        'integrated/writer/alternate', 'integrated/writer/obs',
        'integrated/writer/preserved-m3-active-3hvxow9k',
        'integrated/writer/preserved-m3-active-nzmsa1ji',
        'integrated/writer/segments', 'integrated/writer/units', 'plain',
    ]
    expected_steps = [
        ([2240, 2227, 4610], [2240, 2227, 4611], 0),
        ([2240, 2227, 4611], [2241, 2227, 4613], 1),
        ([2241, 2227, 4613], [2242, 2227, 4615], 1),
        ([2242, 2227, 4615], [2243, 2227, 4617], 1),
        ([2243, 2227, 4617], [2244, 2227, 4619], 1),
        ([2244, 2227, 4619], [2244, 2244, 4620], 0),
    ]
    walls = []
    rss_values = []
    for k, (initial, final, advances) in enumerate(expected_steps):
        c = cuts[k]
        assert c['slice'] == k and c['initial'] == initial and c['final'] == final
        assert c['new_advances'] == advances and c['approval_sha256'] == approval_sha
        assert c['dirs'] == expected_dirs and isinstance(c['elapsed_s'], (int, float)) and c['elapsed_s'] > 0
        assert c['head']['index'] == final[0]
        assert (root / 'logs' / f'slice-{k}.stdout').read_bytes() == raw[f'TF_CUT-{k}.json']
        assert (root / 'logs' / f'slice-{k}.stderr').read_bytes() == b''
        ext = json.loads((root / 'logs' / f'slice-{k}.external.json').read_bytes())
        assert ext['slice'] == k and ext['exit_code'] == 0
        assert ext['wall_elapsed_s'] > 0 and ext['end_wall_ns'] > ext['start_wall_ns']
        tm = (root / 'logs' / f'slice-{k}.time').read_text()
        assert 'Exit status: 0' in tm
        m = re.search(r'Maximum resident set size \(kbytes\): (\d+)', tm)
        assert m
        walls.append(ext['wall_elapsed_s'])
        rss_values.append(int(m.group(1)))
    assert cuts[4]['head'] == cuts[5]['head']

    ops = [json.loads(line) for line in raw['TF_OPERATIONS.jsonl'].decode().splitlines()]
    assert len(ops) == 16
    expected_ops = [(0, 'observe', 2240, 'READY')]
    for k, i in [(1, 2241), (2, 2242), (3, 2243), (4, 2244)]:
        expected_ops += [
            (k, 'advance', i, 'PENDING_CONFIRM'),
            (k, 'confirmUnit', i, 'OBSERVATION_INCOMPLETE'),
            (k, 'observe', i, 'READY'),
        ]
    expected_ops += [
        (5, 'packSegment', 2244, 'READY'),
        (5, 'confirmArchive', 2244, 'READY'),
        (5, 'reclaim', 2244, 'READY'),
    ]
    for o, (k, op, i, status) in zip(ops, expected_ops):
        assert (o['slice'], o['op'], o['i']) == (k, op, i)
        assert o['result']['status'] == status

    inv = json.loads(gzip.decompress((root / 'state/work132_inventory.json.gz').read_bytes()))
    diff = json.loads((root / 'state/work_diff_vs_source.json').read_bytes())
    assert len(inv['files']) == 2360 and inv['dirs'] == expected_dirs
    assert 'TF_IN_PROGRESS.json' not in inv['files'] and 'TF_FAILURE.json' not in inv['files']
    for name, content in raw.items():
        assert inv['files'][name] == H(content), name
    for i in range(2228, 2241):
        assert f'integrated/writer/units/{i:012d}.unit' not in inv['files']
    for i in range(2241, 2245):
        assert f'integrated/writer/obs/{i:012d}.unit' in inv['files']
    found5 = {k: v for k, v in inv['files'].items() if k != 'TF_CUT-5.json'}
    assert cuts[5]['inventory_sha256'] == H((json.dumps(found5, sort_keys=True, separators=(',', ':')) + '\n').encode())
    assert diff['added_files'] == sorted([
        'TF_CUT-0.json', 'TF_CUT-1.json', 'TF_CUT-2.json', 'TF_CUT-3.json',
        'TF_CUT-4.json', 'TF_CUT-5.json', 'TF_OPERATIONS.jsonl', 'TF_ORIGIN.json',
        *[f'integrated/writer/obs/{i:012d}.unit' for i in range(2241, 2245)],
        'integrated/writer/segments/000000002228-000000002244.json',
        'integrated/writer/segments/000000002228-000000002244.jsonl.gz',
    ])
    assert diff['removed_files'] == [f'integrated/writer/units/{i:012d}.unit' for i in range(2228, 2241)]
    assert diff['changed_files'] == ['integrated/authority/ledger.db']
    assert diff['added_dirs'] == ['integrated/writer/preserved-m3-active-nzmsa1ji']
    assert diff['removed_dirs'] == ['integrated/writer/m3-active-nzmsa1ji']
    assert diff['source_files'] == 2359 and diff['work_files'] == 2360

    db_bytes = raw['integrated/authority/ledger.db']
    with tempfile.TemporaryDirectory() as td:
        f = Path(td) / 'ledger.db'
        f.write_bytes(db_bytes)
        con = sqlite3.connect(f.resolve().as_uri() + '?mode=ro', uri=True)
        integrity = con.execute('pragma integrity_check').fetchone()[0]
        counts = {t: con.execute('select count(*) from ' + t).fetchone()[0]
                  for t in ['units', 'issued', 'obs', 'archives', 'requests', 'publication', 'conflicts']}
        last_unit = con.execute('select i, rev, h, z from units order by i desc limit 1').fetchone()
        last_archive = con.execute('select i, rev, h from archives order by i desc limit 1').fetchone()
        pub = con.execute('select g, digest from publication').fetchall()
        last_result_raw = con.execute('select result from requests order by rowid desc limit 1').fetchone()[0]
        con.close()
    assert integrity == 'ok'
    assert counts == {'units': 2245, 'issued': 2244, 'obs': 2244, 'archives': 133,
                      'requests': 4620, 'publication': 1, 'conflicts': 0}
    assert list(last_unit) == [
        2244, 4618,
        '6f36b002d8c1b2bc9ab95f73e89c9fb2c840842461ae02354036da1a19c87d44',
        'fd632d960a7a57e0393f355051e03533d47b3d7963cfcb1d27630f02e8b3ea70',
    ]
    assert list(last_archive) == [
        2244, 4620, '6968f45d48d3ea5a41939a4fa1b098838646e8067e1bdde90a181fda9c999e79',
    ]
    assert pub == [(7, '0682a458a080de5359913deda494533ba71911621718af4c3c7e212eed191bba')]
    last_result = json.loads(last_result_raw)
    expected_token = {
        'u': 2244, 'a': 2244, 'v': 4620, 'locked': False,
        'unit': '6f36b002d8c1b2bc9ab95f73e89c9fb2c840842461ae02354036da1a19c87d44',
        'archive': '6968f45d48d3ea5a41939a4fa1b098838646e8067e1bdde90a181fda9c999e79',
    }
    assert last_result['token'] == expected_token
    assert cuts[5]['head'] == {
        'index': 2244,
        'digest': expected_token['unit'],
        'state': last_unit[3],
    }

    return {
        'approval_sha256': approval_sha,
        'slices': [{'slice': k, 'exit_code': 0, 'external_wall_elapsed_s': walls[k],
                    'max_rss_kib': rss_values[k], 'final': expected_steps[k][1]}
                   for k in range(6)],
        'tf_operations_lines': len(ops),
        'db_sha256': H(db_bytes),
        'db_integrity': integrity,
        'counts': counts,
        'terminal_token': {'u': 2244, 'a': 2244, 'v': 4620},
        'terminal_token_unit': expected_token['unit'],
        'terminal_token_archive': expected_token['archive'],
        'publication': [{'g': g, 'digest': d} for g, d in pub],
        'last_unit': {'i': last_unit[0], 'rev': last_unit[1], 'h': last_unit[2], 'z': last_unit[3]},
        'last_archive': {'i': last_archive[0], 'rev': last_archive[1], 'h': last_archive[2]},
        'new_advances': 4,
        'new_authority_transactions': 10,
        'new_reference': 0,
        'work_files': len(inv['files']),
        'work_dirs': len(inv['dirs']),
        'verified_raw_files': len(raw),
    }


if __name__ == '__main__':
    print(json.dumps(verify(sys.argv[1]), sort_keys=True, indent=2))
