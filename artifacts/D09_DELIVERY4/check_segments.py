"""Check original gzip files, SQLite manifest bindings and optional retained writer directory."""
import gzip,hashlib,json,sqlite3,sys
from pathlib import Path
assert __debug__
d=Path(__file__).resolve().parent
d3=d.parent/'D09_DELIVERY3'
h=lambda b:hashlib.sha256(b).hexdigest()
for run in ('d3-sham','d3-cf'):
    db=sqlite3.connect(':memory:')
    data=gzip.decompress((d/(run+'.db.gz')).read_bytes())
    db.deserialize(data)
    rows=gzip.decompress((d3/(run+'.jsonl.gz')).read_bytes()).splitlines(True)
    if len(sys.argv)==2:
        folder=Path(sys.argv[1])/run
        w=folder/'writer'
        assert data==(folder/'authority/ledger.db').read_bytes()
        assert (w/'root').read_bytes()==rows[0][:-1] and not list((w/'units').iterdir())
        for i in range(1,8):
            obs=(w/'obs'/f'{i:012d}.unit').read_bytes()
            assert obs==gzip.decompress((d3/f'{run}-{i}.gz').read_bytes())
        assert (w/'alternate'/'000000000001.unit').read_bytes()==(w/'obs'/'000000000001.unit').read_bytes()+b' '
    out=[]
    for end,m,digest in db.execute('select i,m,h from archives where i>0 order by i'):
        manifest=json.loads(m)
        p=d/'segments'/run/('%012d-%012d.jsonl.gz'%(manifest['first'],end))
        raw=gzip.decompress(p.read_bytes())
        assert h(m)==digest and h(raw)==manifest['sha256'] and len(raw)==manifest['bytes']
        if len(sys.argv)==2:
            assert p.read_bytes()==(w/'segments'/p.name).read_bytes()
            assert (w/'segments'/p.name.replace('.jsonl.gz','.json')).read_bytes()==m
        out.extend(raw.splitlines(True))
        print(run,p.name,h(p.read_bytes()),len(raw))
    assert out==rows[1:]
