"""Verify archived failure state of the authorized slice-0 attempt. No ASM imports or computation."""
import gzip, hashlib, json, sqlite3, sys, tempfile
from pathlib import Path

def verify(root):
    root = Path(root)
    raw = {}
    for line in (root / 'RAW_SHA256SUMS').read_text().splitlines():
        digest, name = line.split('  ', 1)
        b = gzip.decompress((root / 'delta' / (name + '.gz')).read_bytes())
        assert hashlib.sha256(b).hexdigest() == digest, name
        raw[name] = b
    assert set(raw) == {'TF_ORIGIN.json', 'TF_IN_PROGRESS.json', 'TF_FAILURE.json', 'integrated/authority/ledger.db'}
    approval_sha = hashlib.sha256((root / 'logs/approval.json').read_bytes()).hexdigest()
    origin = json.loads(raw['TF_ORIGIN.json'])
    progress = json.loads(raw['TF_IN_PROGRESS.json'])
    failure = json.loads(raw['TF_FAILURE.json'])
    assert origin == {'approval_sha256': approval_sha, 'inventory_sha256': '0e9538808be0239ab5db150d944aa39162cb343cea3b1e973da3fda4288dbf4d', 'source_commit': 'a2c4bfee45dc1bd3b6c4b22db1676474eb4cb943'}
    assert progress == {'approval_sha256': approval_sha, 'initial': [2240, 2227, 4610], 'slice': 0}
    assert failure == {'error': "ValueError('no time reserve for mutating group')", 'slice': 0}
    ext = json.loads((root / 'logs/slice-0.external.json').read_bytes())
    assert ext['exit_code'] == 1 and ext['slice'] == 0 and ext['wall_elapsed_s'] < 20
    assert 'no time reserve for mutating group' in (root / 'logs/slice-0.stderr').read_text()
    assert 'Exit status: 1' in (root / 'logs/slice-0.time').read_text()
    with tempfile.TemporaryDirectory() as td:
        f = Path(td) / 'ledger.db'
        f.write_bytes(raw['integrated/authority/ledger.db'])
        con = sqlite3.connect(f.resolve().as_uri() + '?mode=ro', uri=True)
        integrity = con.execute('pragma integrity_check').fetchone()[0]
        counts = {t: con.execute('select count(*) from ' + t).fetchone()[0]
                  for t in ['units', 'issued', 'obs', 'archives', 'requests', 'publication', 'conflicts']}
        last_unit = con.execute('select i, rev, h, z from units order by i desc limit 1').fetchone()
        last_archive = con.execute('select i, rev, h from archives order by i desc limit 1').fetchone()
        pub = con.execute('select g, digest from publication').fetchall()
        last_result = json.loads(con.execute('select result from requests order by rowid desc limit 1').fetchone()[0])
        con.close()
    assert integrity == 'ok'
    assert counts == {'units': 2241, 'issued': 2240, 'obs': 2239, 'archives': 132, 'requests': 4610, 'publication': 1, 'conflicts': 0}
    assert list(last_unit) == [2240, 4610, 'e8f379f370226f012c1600a0f03723ce365c9df99b186ca70ae846a4059f3ff6', '5f08fd8c3410b380cbf8ba46b2d5263946c770ae53007d19b56afacb30248627']
    assert list(last_archive) == [2227, 4585, '8a778448eab125174476a52ff2428fd2490c99ee7c841316d6e190a8e54c9d77']
    assert pub == [(7, '0682a458a080de5359913deda494533ba71911621718af4c3c7e212eed191bba')]
    assert last_result['token'] == {'a': 2227, 'archive': '8a778448eab125174476a52ff2428fd2490c99ee7c841316d6e190a8e54c9d77', 'locked': False, 'u': 2240, 'unit': 'e8f379f370226f012c1600a0f03723ce365c9df99b186ca70ae846a4059f3ff6', 'v': 4610}
    return {
        'failure_slice': 0,
        'exit_code': 1,
        'error': "ValueError('no time reserve for mutating group')",
        'external_wall_elapsed_s': ext['wall_elapsed_s'],
        'approval_sha256': approval_sha,
        'db_sha256': hashlib.sha256(raw['integrated/authority/ledger.db']).hexdigest(),
        'db_integrity': integrity,
        'counts': counts,
        'terminal_token': {'u': 2240, 'a': 2227, 'v': 4610},
        'tf_cut_files': sorted(p.name for p in (root / 'delta').rglob('TF_CUT-*.gz')),
        'verified_raw_files': len(raw),
    }

if __name__ == '__main__':
    print(json.dumps(verify(sys.argv[1]), sort_keys=True, indent=2))
