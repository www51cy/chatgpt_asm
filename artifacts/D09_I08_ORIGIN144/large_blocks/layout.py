"""Lossless layout change of previously published fixture objects; no machine advance."""
import hashlib,json,sys,shutil
from pathlib import Path
H=lambda b:hashlib.sha256(b).hexdigest()
J=lambda v:json.dumps(v,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()
CAP=512*1024
def check(m,objects):
    for f in m['files']:
        for h in f['chunks']:
            assert H((objects/h).read_bytes())==h
def repack(old,objects,out,previous_old,previous_new):
    data=old.read_bytes();m=json.loads(data);check(m,objects)
    assert m['previous']==previous_old
    out.mkdir();(out/'objects').mkdir()
    for f in m['files']:
        if f['path']=='store/authority/ledger.db':
            raw=b''.join((objects/h).read_bytes() for h in f['chunks'])
            chunks=[raw[i:i+CAP] for i in range(0,len(raw),CAP)]
            f['chunks']=[H(b) for b in chunks]
            for h,b in zip(f['chunks'],chunks):(out/'objects'/h).write_bytes(b)
            assert raw==b''.join((out/'objects'/h).read_bytes() for h in f['chunks'])
        else:
            for h in f['chunks']:
                p=out/'objects'/h
                if not p.exists():shutil.copyfile(objects/h,p)
    m['previous']=previous_new
    (out/'manifest.json').write_bytes(J(m));check(m,out/'objects')
    return H(J(m))
if __name__=='__main__':
    src=Path(sys.argv[1]);out=Path(sys.argv[2]);out.mkdir()
    first=src/'run/272.json';last=src/'run/4352.json'
    p=repack(first,src/'objects',out/'272','NEW','NEW')
    q=repack(last,src/'objects',out/'4352',H(first.read_bytes()),p)
    a=set(x.name for x in (out/'272/objects').iterdir());b=set(x.name for x in (out/'4352/objects').iterdir())
    old=set(x.name for x in (src/'objects').iterdir())
    print(json.dumps(dict(first=p,last=q,firstObjects=len(a),lastObjects=len(b),shared=len(a&b),newObjects=sorted((a|b)-old),newBytes=sum((out/'4352/objects'/h).stat().st_size for h in b-old),naturalUnits=0),indent=2))
