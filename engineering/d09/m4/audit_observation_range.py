"""Read-only shard of actual M4 observations; no new machine advance."""
import gzip,json,sqlite3,sys,tempfile
from pathlib import Path
from run_origin64 import configure,RUN,ROOT,KIND,H,J,BUDGET

def audit(base,lo,hi,out):
    m1,m,cls,p=configure(); assert 1<=lo<=hi<=BUDGET
    w=base/'integrated/writer';db=sqlite3.connect((base/'integrated/authority/ledger.db').as_uri()+'?mode=ro',uri=True)
    assert db.execute('select u,a,rev from runs').fetchone()==(BUDGET,BUDGET,2240)
    pre=json.loads((base/'root.json').read_bytes()) if lo==1 else json.loads((base/'plain'/m.name(lo-1)).read_bytes())['state']
    records=[]
    with tempfile.TemporaryDirectory() as d:
        d=Path(d)
        for i in range(lo,hi+1):
            b=(base/'plain'/m.name(i)).read_bytes();x=json.loads(b);raw=(w/'obs'/m.name(i)).read_bytes();meta=json.loads(raw);assert J(meta)==raw;h=H(raw)
            assert db.execute('select unit,side from issued where i=?',(i,)).fetchone()==(H(b),h)
            assert db.execute('select h,unit from obs where i=?',(i,)).fetchone()==(h,H(b))
            assert db.execute('select h,b,z from units where i=?',(i,)).fetchone()==(H(b),x['before'],x['after'])
            f=f'{RUN}-{i}.gz';(d/f).write_bytes(gzip.compress(raw,mtime=0));z=p.check(d,dict(meta,file=f,sha256=h,steps=len(meta['steps'])),b,pre,ROOT,KIND)
            records.append(dict(index=i,unit=H(b),observation=h,words=z['words'],ports=z['ports'],links=z['links']));pre=x['state'];(d/f).unlink()
    db.close();result=dict(first=lo,last=hi,records=records)
    with out.open('x') as f:json.dump(result,f,separators=(',',':'));f.write('\n')
    print(json.dumps(dict(first=lo,last=hi,verified=len(records),words=sum(z['words'] for z in records),ports=sum(z['ports'] for z in records),links=sum(len(z['links']) for z in records))))
if __name__=='__main__':audit(Path(sys.argv[1]).resolve(),int(sys.argv[2]),int(sys.argv[3]),Path(sys.argv[4]).resolve())
