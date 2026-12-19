"""Rebuild integrated/ only. Other files in the inventory are not exposed to the worker."""
from pathlib import Path
import hashlib,json,struct,gzip,sys
def H(x):return hashlib.sha256(x).hexdigest()
def check(x,m):
    if not x:raise ValueError(m)
def restore(dep,inventory,db,g8,home):
    check(H(inventory.read_bytes())=='0e9538808be0239ab5db150d944aa39162cb343cea3b1e973da3fda4288dbf4d','inventory')
    inv=json.loads(inventory.read_bytes())
    sys.path.insert(0,str(dep/'m6a'))
    import pack16 as p
    check(not home.exists(),'fresh directory')
    home.mkdir()
    m5=dep/'m5/run/integrated'
    p.create(dep/'m5/run',home/'packs')
    for d in inv['dirs']:
        if d.startswith('integrated/'): (home/d[11:]).mkdir(exist_ok=True)
    data=gzip.decompress(g8.read_bytes())
    check(H(data)=='6499246edbf92071fc93aa65c6b5a11544efbb12f47080e4cb87766afb813771','g8')
    n=struct.unpack('>Q',data[8:16])[0]
    pool={'writer/'+k:data[16+n+i:16+n+i+s] for k,i,s,h in json.loads(data[16:16+n])['rows']}
    for k,b in list(pool.items()):
        if k.endswith('.jsonl.gz'):
            for line in gzip.decompress(b).splitlines(True):
                i=json.loads(line)['index'];pool[f'writer/units/{i:012d}.unit']=line
    pool['authority/ledger.db']=gzip.decompress(db.read_bytes())
    expected={}
    for name,h in inv['files'].items():
        if not name.startswith('integrated/'):continue
        k=name[11:];expected[k]=h;f=home/k
        if not f.exists(): f.write_bytes(pool[k] if k in pool else (m5/k).read_bytes())
        check(H(f.read_bytes())==h,k)
    check(set(expected)=={str(f.relative_to(home)) for f in home.rglob('*') if f.is_file()},'inventory')
    d=home/'writer/m3-active-nzmsa1ji'
    check(not list(d.iterdir()),'stage');d.rename(d.with_name('preserved-'+d.name))
    print(len(expected),'verified')
if __name__=='__main__':restore(*map(lambda s:Path(s).resolve(),sys.argv[1:]))
