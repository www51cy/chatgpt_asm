"""Compare each M2 arm against the original M1 raw history and full receipts."""
import gzip,json,sqlite3,sys,tempfile,shutil
from pathlib import Path
from benchmark import REF,H,J,name,ROOT
from authority import paths
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'multi'))
import evidence

def db(path,compressed=False):
    a=sqlite3.connect(':memory:')
    b=path.read_bytes();a.deserialize(gzip.decompress(b) if compressed else b)
    assert a.execute('pragma integrity_check').fetchone()==('ok',)
    return a

def verify(base):
    w=base/'integrated/writer';d=base/'integrated/authority/ledger.db'
    assert (w/'root').read_bytes()==(REF/'root.json').read_bytes()
    assert not list((w/'units').glob('*.unit')) and not (w/'inflight').exists()
    expected=[b for p in sorted(REF.glob('0*.jsonl.gz')) for b in gzip.decompress(p.read_bytes()).splitlines(True)]
    sides=[b for p in sorted(REF.glob('obs-*.jsonl.gz')) for b in gzip.decompress(p.read_bytes()).splitlines()]
    assert len(expected)==len(sides)==68
    unit_hashes=[]
    seg_hashes=[]
    for p in sorted(REF.glob('0*.jsonl.gz')):
        actual=w/'segments'/p.name
        assert gzip.decompress(actual.read_bytes())==gzip.decompress(p.read_bytes())
        seg_hashes.append(dict(file=p.name,raw=H(gzip.decompress(p.read_bytes())),stored_equal=actual.read_bytes()==p.read_bytes()))
    a,b=db(d),db(REF/'ledger.db.gz',True)
    assert a.execute('select name,sql from sqlite_master order by name').fetchall()==b.execute('select name,sql from sqlite_master order by name').fetchall()
    tables={}
    for table in ['runs','units','archives','obs','conflicts','requests','issued']:
        x=a.execute(f'select * from {table} order by 1,2').fetchall();y=b.execute(f'select * from {table} order by 1,2').fetchall()
        assert x==y,table
        tables[table]=len(x)
    for i,(u,s) in enumerate(zip(expected,sides),1):
        assert (base/'plain'/name(i)).read_bytes()==u
        assert (w/'obs'/name(i)).read_bytes()==s
        row=json.loads(u);assert a.execute('select h,z from units where i=?',(i,)).fetchone()==(H(u),row['after'])
        unit_hashes.append([i,H(u),H(s),row['after']])
    ref=json.loads((REF/'measured.json').read_bytes());cur=json.loads((base/'measured.json').read_bytes())
    assert cur['log']==ref['log'] and cur['final']==ref['final']
    # Actual state packets, observation micro-access verification and regenerated CSVs.
    with tempfile.TemporaryDirectory() as temp:
        out=Path(temp)
        evidence.export(base,out);evidence.audit(out,True)
        csvs={}
        for n in ('events.csv','links.csv','matrix.csv'):
            assert (out/n).read_bytes()==(REF/n).read_bytes(),n
            csvs[n]=H((out/n).read_bytes())
    res=dict(scope='M1_SYNTHETIC_ONLY',units=68,observations=68,segments=seg_hashes,tables=tables,operations=len(cur['log']),unit_observation_checkpoint_sha256=unit_hashes,csvs=csvs,final=cur['final'],db_storage_equal=d.read_bytes()==gzip.decompress((REF/'ledger.db.gz').read_bytes()))
    (base/'verified.json').write_text(json.dumps(res,indent=2)+'\n')
    return res
if __name__=='__main__':
    res=verify(Path(sys.argv[1]).resolve()); print(json.dumps({k:v for k,v in res.items() if k!='unit_observation_checkpoint_sha256'},indent=2))
