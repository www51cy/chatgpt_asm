"""V3 finite fixture transport. No origin mode, no authorization path."""
import sys, os, json, gzip, hashlib, shutil, sqlite3, re
from pathlib import Path, PurePosixPath
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'continuity'))
import window as w
assert __debug__ and 'D09_NATURAL_AUTHORIZATION' not in os.environ
H=w.H; J=w.J
REF='21a66f22eed943ea73c1d949f5df91c783040674117f6973f22c882d1cc479a3'
BASE=w.n.LONG
assert w.sha(BASE/'verified.jsonl.gz')=='a234a40d0879518607e5660102b08c433e78763daf08294b9ead570186639406'
def safe(s):
    p=PurePosixPath(s)
    assert not p.is_absolute() and str(p)==s and all(x not in ('','.','..') for x in p.parts)
    assert p.parts and p.parts[0] in ('store','seals','lock')
    return p
def check(d,anchor,terminal=False):
    if not terminal: q=w.latest(d,anchor,'fixture',w.ZERO)
    else:
        paths=sorted((d/'seals').iterdir())
        data=paths[-1].read_bytes();q=json.loads(data)
        assert H(data)==anchor and q['status']=='FIXTURE_END' and q['mode']=='fixture' and q['auth']==w.ZERO
        assert q['prev']==H(paths[-2].read_bytes()) and q['first']==273 and q['code']==w.identity()
        assert w.inventory(d/'store')==q['files'] and not (d/'STOPPED_ERROR').exists()
    t=q['state']['token'];u=t['u']
    assert q['state']['identity']['run']=='I08-fixture-v1'
    assert (u,t['a'],t['v'])==(u,u,2*u+u//272) and u in (272,4352)
    root=d/'store/writer'
    digest=hashlib.sha256(); count=0
    with gzip.open(BASE/'verified.jsonl.gz','rb') as ref:
        for p in sorted((root/'segments').glob('*.jsonl.gz')):
            with gzip.open(p,'rb') as f:
                for line in f:
                    assert line==ref.readline()
                    count+=1;digest.update(line)
        assert count==u and H(line)==t['unit'] and json.loads(line)['state']['digest']==q['state']['image']
        if terminal: assert not ref.read(1) and digest.hexdigest()==REF
    assert not list((root/'units').glob('*.unit')) and not list((root/'obs').glob('*.unit'))
    with sqlite3.connect('file:'+str(d/'store/authority/ledger.db')+'?mode=ro',uri=True) as db:
        assert db.execute('pragma integrity_check').fetchone()==('ok',)
        assert db.execute('select u,a,rev from runs').fetchone()==(u,t['a'],t['v'])
        assert db.execute('select count(*) from obs').fetchone()==(u,)
        assert db.execute('select count(*) from units').fetchone()==(u+1,)
    if terminal: assert t==json.loads((BASE/'result.json').read_bytes())['fixture']
    return dict(units=count,rawSHA=digest.hexdigest(),seal=q,anchor=anchor)
def pack(d,out,anchor,previous):
    d=Path(d);out=Path(out);out.mkdir();(out/'objects').mkdir()
    q=check(d,anchor,previous!='NEW')
    files=[];dirs=[]
    for p in sorted(d.rglob('*')):
        assert not p.is_symlink()
        name=str(p.relative_to(d));safe(name)
        if p.is_dir():dirs.append(name);continue
        assert p.is_file()
        raw=p.read_bytes()
        gz=raw if name.endswith('.gz') else gzip.compress(raw,mtime=0)
        chunks=[]
        for i in range(0,len(gz),120000):
            b=gz[i:i+120000];h=H(b);dest=out/'objects'/h
            if dest.exists():assert dest.read_bytes()==b
            else:dest.write_bytes(b)
            chunks.append(h)
        files.append(dict(path=name,size=len(raw),sha=H(raw),chunks=chunks))
    manifest=dict(schema='ASM-V3-fixture-1',previous=previous,anchor=anchor,units=q['units'],files=files,dirs=dirs,proof=q)
    (out/'manifest.json').write_bytes(J(manifest))
    return manifest
def restore(src,d,expected,latest,terminal=False):
    src=Path(src);d=Path(d)
    data=(src/'manifest.json').read_bytes();assert H(data)==expected==latest
    m=json.loads(data);assert J(m)==data and m['schema']=='ASM-V3-fixture-1'
    assert m['units']==(4352 if terminal else 272)
    assert m['previous']!='NEW' if terminal else m['previous']=='NEW'
    assert not d.exists()
    names=m['dirs']+[f['path'] for f in m['files']]
    assert len(names)==len(set(names))
    for s in names:safe(s)
    objects={h for f in m['files'] for h in f['chunks']}
    assert all(re.fullmatch('[0-9a-f]{64}',h) for h in objects)
    assert objects=={p.name for p in (src/'objects').iterdir()}
    for h in objects:assert H((src/'objects'/h).read_bytes())==h
    d.mkdir()
    try:
        for name in m['dirs']:(d/name).mkdir(parents=True,exist_ok=True)
        for f in m['files']:
            gz=b''.join((src/'objects'/h).read_bytes() for h in f['chunks'])
            raw=gz if f['path'].endswith('.gz') else gzip.decompress(gz)
            assert len(raw)==f['size'] and H(raw)==f['sha']
            (d/f['path']).write_bytes(raw)
        assert check(d,m['anchor'],terminal)==m['proof']
    except BaseException:
        shutil.rmtree(d);raise
    return m['proof']
if __name__=='__main__':
    op,*args=sys.argv[1:]
    if op=='pack': result=pack(*args)
    elif op=='restore':result=restore(*args[:4],terminal=len(args)==5 and args[4]=='terminal')
    elif op=='check':result=check(Path(args[0]),args[1],len(args)==3 and args[2]=='terminal')
    else:raise ValueError(op)
    print(json.dumps(result,sort_keys=True))
