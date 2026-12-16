"""Compare a fresh D4 test_i08 output, then check public CLI at an early boundary."""
from pathlib import Path
import sys, tempfile, json, gzip, subprocess, hashlib
assert __debug__
repo=Path(__file__).resolve().parents[2]
orig=repo/'artifacts/D09_DELIVERY4'
fresh=Path(sys.argv[1])
report={'input':'a35e1d93ba3bff598480004eee5df6d875c67663','runs':{}}
def get(d):
    r=json.loads((d/'result.json').read_bytes())
    r.pop('maxRSSKiB')
    for x in r['arms']: x.pop('seconds')
    return r
assert get(orig)==get(fresh)
for arm in get(orig)['arms']:
    run=arm['run']
    db=run+'.db.gz'
    assert gzip.decompress((orig/db).read_bytes())==(fresh/run/'authority/ledger.db').read_bytes()
    w=fresh/run/'writer'
    blocks=sorted(gzip.decompress(p.read_bytes()) for p in (w/'segments').glob('*.gz'))
    lines=gzip.decompress((repo/'artifacts/D09_DELIVERY3'/(run+'.jsonl.gz')).read_bytes()).splitlines(True)
    assert blocks==sorted([b''.join(lines[1:5]),b''.join(lines[5:8])])
    assert all(hashlib.sha256((w/'obs'/('%012d.unit'%x['index'])).read_bytes()).hexdigest()==x['observation'] for x in arm['units'])
    out=report['runs'][run]={'db':arm['db'],'segments':2,'observations':7,'early':[]}
    out['gzip']={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted((w/'segments').glob('*.gz'))}
    with tempfile.TemporaryDirectory() as temp:
        home=Path(temp)/'audit'
        def cli(op,i,status):
            r=subprocess.run([sys.executable,'-B',repo/'engineering/d09/i08.py',home,run,'EarlyTest1',op,str(i)],capture_output=True)
            data=json.loads(r.stdout)
            assert data['status']==status and r.returncode==int(status=='STOP'),data
            out['early'].append([op,i,data.get('detail',status)])
            return data
        cli('configure',0,'READY')
        w=home/'writer'
        root=w/'root'
        b=root.read_bytes()
        root.write_bytes(b+b' ')
        cli('recover',0,'STOP')
        root.write_bytes(b)
        stage=w/'inflight'
        stage.mkdir()
        (stage/'marker').write_bytes(b'preserve')
        cli('recover',0,'PRESERVED_STAGE')
        cli('advance',1,'STOP')
        assert (stage/'marker').read_bytes()==b'preserve' and not list((w/'units').iterdir())
        stage.rename(home/'held')
        cli('advance',1,'PENDING_CONFIRM')
        f=w/'units/000000000001.unit'
        assert f.read_bytes()==lines[1]
        f.write_bytes(lines[1][:-1])
        cli('confirmUnit',1,'STOP')
        f.write_bytes(lines[1])
        a=cli('confirmUnit',1,'OBSERVATION_INCOMPLETE')
        o=w/'obs'/f.name
        raw=o.read_bytes()
        o.unlink()
        cli('advance',2,'STOP')
        o.write_bytes(raw)
        old=cli('observe',1,'READY')
        o.write_bytes(raw+b' ')
        cli('observe',1,'CONFLICT')
        o.write_bytes(raw)
        for op,ack in [('observe',old),('confirmUnit',a)]:
            z=cli(op,1,'CONFLICT')
            assert z['receipt']==ack['receipt'] and z['token']['locked'] and z['token']['v']==3
        cli('advance',2,'STOP')
        assert list((w/'units').iterdir())==[f]
print(json.dumps(report,indent=2))
