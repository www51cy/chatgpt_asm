"""Verify saved synthetic external-host 180s fixture. No ASM imports or computation."""
import gzip, hashlib, json, sqlite3, sys, tempfile
from pathlib import Path

def verify(root):
    raw = root / 'raw'
    members = {}
    for line in (root / 'RAW_SHA256SUMS').read_text().splitlines():
        digest, name = line.split('  ', 1)
        b = gzip.decompress((raw / (name + '.gz')).read_bytes())
        assert hashlib.sha256(b).hexdigest() == digest, name
        members[name] = b
    rows = [json.loads(x) for x in members['fixture180/heartbeat.jsonl'].splitlines()]
    steps = [x for x in rows if x['kind'] == 'step']
    assert len(steps) == 180 and rows[0]['kind'] == 'start' and rows[-1]['kind'] == 'complete'
    assert rows[0]['seconds'] == 180 and rows[-1]['seconds'] == 180
    h = b'host-fixture-v1'
    expected = []
    for i, x in enumerate(steps, 1):
        for _ in range(10000):
            h = hashlib.sha256(h).digest()
        assert x['i'] == i and x['digest'] == h.hex()
        expected.append((i, h.hex()))
    with tempfile.TemporaryDirectory() as td:
        f = Path(td) / 'fixture.db'
        f.write_bytes(members['fixture180/fixture.db'])
        con = sqlite3.connect(f.resolve().as_uri() + '?mode=ro', uri=True)
        actual = con.execute('select * from checks order by i').fetchall()
        integrity = con.execute('pragma integrity_check').fetchone()[0]
        con.close()
    assert actual == expected and integrity == 'ok'
    result = json.loads(members['fixture180/result.json'])
    assert result == rows[-1] and result['kind'] == 'complete'
    return {
        'requested_s': 180,
        'completed': True,
        'steps': len(steps),
        'db_rows': len(actual),
        'integrity': integrity,
        'digest': h.hex(),
        'last_elapsed_s': rows[-1]['elapsed_s'],
        'verified_raw_files': len(members),
    }

if __name__ == '__main__':
    print(json.dumps(verify(Path(sys.argv[1])), sort_keys=True, indent=2))
