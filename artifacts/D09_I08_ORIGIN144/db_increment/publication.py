"""Read-only V2 paused seal adapter and exact V3 DB delta transport.
No run/advance entry. Independent review and new A authorization required for origin.
"""
import sys,json,gzip,shutil,sqlite3,re,os,fcntl
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'remote_recovery'))
import remote as r
from delta import H,encode,decode
J=r.J
DB='store/authority/ledger.db'
CAP=512*1024
def paused(d,anchor,mode,authfile=None):
    d=Path(d).resolve()
    assert mode in ('fixture','origin')
    auth=r.w.ZERO
    if mode=='origin':
        assert d==r.w.ROOT/'i08-local-authority-v2'
        a=r.w.n.validate_authorization(authfile)
        v=a['document']['continuityV2']
        assert v['identity']==r.w.identity() and v['location']=='local' and v['windowTicks']==4096
        assert v['review']=='PASS' and r.w.sha(r.w.ROOT/'science/D09_I08_CONTINUITY/AUDIT.md')==v['reviewSha256']
        # New review must be a separate accepted document, bound to exact adapter.
        v3=a['document']['continuityRemoteDelta']
        assert v3['review']=='PASS' and v3['adapterSHA']==r.w.sha(Path(__file__))
        assert v3['deltaSHA']==r.w.sha(Path(__file__).with_name('delta.py'))
        assert v3['reviewSHA']==r.w.sha(r.w.ROOT/'science/D09_I08_DB_INCREMENT/AUDIT.md')
        auth=a['sha256']
    else:
        assert not authfile and d!=r.w.ROOT/'i08-local-authority-v2'
    with (d/'lock').open('rb') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        q=r.w.latest(d,anchor,mode,auth)
        t=q['state']['token'];u=t['u']
        assert q['state']['identity']['run']==('I08-fixture-v1' if mode=='fixture' else r.w.n.IDENTITY['run'])
        assert t['a']==u//272*272 and t['v']==2*u+(t['a']+271)//272 and not t['locked']
        assert not any((d/(DB+x)).exists() for x in ('-wal','-shm','-journal'))
        with sqlite3.connect((d/DB).as_uri()+'?mode=ro&immutable=1',uri=True) as c:
            assert c.execute('pragma integrity_check').fetchone()==('ok',)
            assert c.execute('select u,a,rev from runs').fetchone()==(u,t['a'],t['v'])
            assert c.execute('select count(*) from obs').fetchone()==(u,)
            assert c.execute('select count(*) from units').fetchone()==(u+1,)
        return dict(anchor=anchor,mode=mode,auth=auth,units=u,seal=q)
def capture(d,anchor,mode,out,authfile=None):
    """Capture a V2 PAUSED boundary under its existing single-writer lock.
    No authorization issuance, no execution or remote-ref mutation.
    """
    d=Path(d).resolve();out=Path(out).resolve()
    assert not out.exists() and d not in out.parents
    proof=paused(d,anchor,mode,authfile)
    with (d/'lock').open('rb') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        assert r.w.latest(d,anchor,mode,proof['auth'])==proof['seal']
        for p in d.rglob('*'):
            assert not p.is_symlink()
            r.safe(str(p.relative_to(d)))
        try:
            shutil.copytree(d,out)
            assert r.w.latest(out,anchor,mode,proof['auth'])==proof['seal']
            assert r.w.inventory(out)==r.w.inventory(d)
        except BaseException:
            if out.exists():shutil.rmtree(out)
            raise
    return proof
def manifest(path,expected):
    b=Path(path).read_bytes();assert H(b)==expected
    m=json.loads(b);assert J(m)==b
    return m
def dbentry(m):return next(f for f in m['files'] if f['path']==DB)
def filebytes(f,objects):
    raw=b''.join((objects/h).read_bytes() for h in f['chunks'])
    for h in f['chunks']:assert re.fullmatch('[0-9a-f]{64}',h) and H((objects/h).read_bytes())==h
    b=raw if f['path'].endswith('.gz') else gzip.decompress(raw)
    assert H(b)==f['sha'] and len(b)==f['size']
    return b
def pack(first,last,base,target,out):
    first=Path(first);last=Path(last);out=Path(out)
    a=manifest(first/'manifest.json',H((first/'manifest.json').read_bytes()))
    m=manifest(last/'manifest.json',H((last/'manifest.json').read_bytes()))
    assert a['schema']==m['schema']=='ASM-V3-fixture-1' and a['units']==272 and m['units']==4352
    assert m['previous']==H(J(a)) and a['anchor']==m['proof']['seal']['prev']
    assert paused(base,a['anchor'],'fixture')['seal']==a['proof']['seal']
    assert r.check(Path(target),m['anchor'],True)==m['proof']
    f=dbentry(m);ba=filebytes(dbentry(a),first/'objects');ta=filebytes(f,last/'objects')
    assert ba==(Path(base)/DB).read_bytes() and ta==(Path(target)/DB).read_bytes()
    gz,stats=encode(ba,ta)
    meta=dict(baseSHA=H(ba),baseSize=len(ba),targetSHA=H(ta),targetSize=len(ta),deltaSHA=H(gz),deltaSize=len(gz))
    assert decode(ba,gz,meta)==ta
    out.mkdir();(out/'objects').mkdir()
    oldchunks=f.pop('chunks')
    chunks=[]
    for pos in range(0,len(gz),CAP):
        z=gz[pos:pos+CAP];h=H(z);(out/'objects'/h).write_bytes(z);chunks.append(h)
    f['delta']=dict(meta,chunks=chunks)
    m['schema']='ASM-V3-db-delta-1'
    for e in m['files']:
        for h in e.get('chunks',[]):
            dest=out/'objects'/h
            if not dest.exists():shutil.copyfile(last/'objects'/h,dest)
    (out/'manifest.json').write_bytes(J(m))
    return dict(stats,**meta,fullCompressedBytes=sum((last/'objects'/h).stat().st_size for h in oldchunks),
       deltaChunks=chunks,manifestSHA=H(J(m)),previous=H(J(a)),baseObjects=len(list((first/'objects').iterdir())))
def restore(first,src,out,expected,latest,previous):
    first=Path(first);src=Path(src);out=Path(out);assert expected==latest and not out.exists()
    a=manifest(first/'manifest.json',previous);m=manifest(src/'manifest.json',expected)
    assert a['schema']=='ASM-V3-fixture-1' and m['schema']=='ASM-V3-db-delta-1'
    assert a['units']==272 and m['units']==4352 and m['previous']==previous and a['anchor']==m['proof']['seal']['prev']
    names=m['dirs']+[f['path'] for f in m['files']]
    assert len(names)==len(set(names))
    for name in names:r.safe(name)
    f=dbentry(m);meta=f['delta']
    objects={h for e in m['files'] for h in e.get('chunks',[])}|set(meta['chunks'])
    assert objects=={p.name for p in (src/'objects').iterdir()}
    for h in objects:assert re.fullmatch('[0-9a-f]{64}',h) and H((src/'objects'/h).read_bytes())==h
    ba=filebytes(dbentry(a),first/'objects')
    raw=decode(ba,b''.join((src/'objects'/h).read_bytes() for h in meta['chunks']),meta)
    assert H(raw)==f['sha'] and len(raw)==f['size']
    out.mkdir()
    try:
        for name in m['dirs']:(out/name).mkdir(parents=True,exist_ok=True)
        for e in m['files']:
            (out/e['path']).write_bytes(raw if e['path']==DB else filebytes(e,src/'objects'))
        assert r.check(out,m['anchor'],True)==m['proof']
    except BaseException:
        shutil.rmtree(out);raise
    return m['proof']
if __name__=='__main__':
    op,*args=sys.argv[1:]
    print(json.dumps(globals()[op](*args),sort_keys=True))
