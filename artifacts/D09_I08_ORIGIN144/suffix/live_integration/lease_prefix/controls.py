from restore import *
import shutil
def controls(src,inv132,db132,once):
    b=gzip.decompress((once/'delta/integrated/packs/group-08.pack.gz').read_bytes())
    check(H(b)=='6499246edbf92071fc93aa65c6b5a11544efbb12f47080e4cb87766afb813771','pack')
    n=struct.unpack('>Q',b[8:16])[0]
    parts={'writer/'+k:b[16+n+i:16+n+i+s] for k,i,s,h in json.loads(b[16:16+n])['rows']}
    parts['packs/group-08.pack']=b
    for u,meta,db in [(2244,inv132,db132),(2448,once/'state/work_inventory.json.gz',once/'delta/integrated/authority/ledger.db.gz')]:
        out=src.parent/str(u);out.mkdir()
        parts['authority/ledger.db']=gzip.decompress(db.read_bytes())
        x=json.loads(gzip.decompress(meta.read_bytes()))
        for d in x['dirs']:
            if d.startswith('integrated/'):(out/d[11:]).mkdir(exist_ok=True)
        for name,h in x['files'].items():
            if name.startswith('integrated/'):
                k=name[11:];p=out/k
                if k in parts:p.write_bytes(parts[k])
                else:shutil.copyfile(src/k,p)
                check(H(p.read_bytes())==h,k)
if __name__=='__main__':controls(*map(Path,sys.argv[1:]))
