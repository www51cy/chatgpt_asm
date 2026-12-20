"""V2 safe-boundary archive transport. No natural advance or authorization issuance.
Publication CAS / remote latest receipt are external responsibilities.
"""
import sys,os,json,gzip,hashlib,fcntl,sqlite3,shutil,time,re
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'db_increment'))
import publication as old
r=old.r;w=r.w;n=w.n;H=w.H;J=w.J
DB=old.DB;CAP=old.CAP;SCHEMA='ASM-V2-remote-window-1'
def authorized(mode,authfile):
    assert mode in ('fixture','origin')
    if mode=='fixture':
        assert not authfile
        return w.ZERO
    a=n.validate_authorization(authfile)
    v=a['document']['continuityV2']
    assert v['identity']==w.identity() and v['location']=='local' and v['windowTicks']==4096
    assert v['review']=='PASS' and w.sha(w.ROOT/'science/D09_I08_CONTINUITY/AUDIT.md')==v['reviewSha256']
    v=a['document']['continuityRemoteWindow']
    assert v['review']=='PASS' and v['sourceSHA']==w.sha(Path(__file__))
    assert v['reviewSHA']==w.sha(w.ROOT/'science/D09_I08_REMOTE_WINDOW/AUDIT.md')
    return a['sha256']
def check(d,anchor,mode,auth):
    assert not (d/'STOPPED_ERROR').exists()
    paths=sorted((d/'seals').iterdir())
    assert paths
    prev=w.ZERO;last=0
    for i,p in enumerate(paths):
        raw=p.read_bytes();q=json.loads(raw)
        assert raw==J(q) and q['prev']==prev and q['first']==last+1
        assert q['code']==w.identity() and q['mode']==mode and q['auth']==auth
        last=q['state']['token']['u'];assert last>=q['first'] and p.name==f'{last:012}.json'
        prev=H(raw)
        if i<len(paths)-1:assert q['status']=='PAUSED'
    assert prev==anchor and w.inventory(d/'store')==q['files']
    t=q['state']['token'];u=t['u'];limit=4352 if mode=='fixture' else n.PHYSICAL_UNITS
    terminal=q['status']!='PAUSED'
    assert 0<u<=limit and not t['locked']
    if terminal:
        assert q['status']==('FIXTURE_END' if mode=='fixture' else 'COMPLETED_EOF') and u==limit
        if mode=='origin':assert n.classify_terminal(u,q['state']['globals'])=='COMPLETED_EOF'
    else:
        assert u<limit and w.latest(d,anchor,mode,auth)==q
    assert t['a']==(u if terminal else u//272*272) and t['v']==2*u+(t['a']+271)//272
    identity=json.loads((n.LONG/('origin.json' if mode=='origin' else 'fixture.json')).read_bytes())
    assert q['state']['identity']==identity['identity'] and q['state']['root']==identity['digest']
    assert not any((d/(DB+x)).exists() for x in ('-wal','-shm','-journal'))
    with sqlite3.connect((d/DB).as_uri()+'?mode=ro&immutable=1',uri=True) as c:
        assert c.execute('pragma integrity_check').fetchone()==('ok',)
        assert c.execute('select u,a,rev from runs').fetchone()==(u,t['a'],t['v'])
        assert c.execute('select count(*) from obs').fetchone()==(u,)
        assert c.execute('select count(*) from units').fetchone()==(u+1,)
    writer=d/'store/writer'
    expected=list(range(t['a']+1,u+1))
    for folder in ('units','obs'):
        assert [int(p.stem) for p in sorted((writer/folder).glob('*.unit'))]==expected
    assert not list((d/'store').rglob('.tmp-*')) and not list((d/'store').rglob('.pending-*'))
    digest=hashlib.sha256();count=0
    ref=gzip.open(n.LONG/'verified.jsonl.gz','rb') if mode=='fixture' else None
    try:
        def rows():
            for p in sorted((writer/'segments').glob('*.jsonl.gz')):
                with gzip.open(p,'rb') as f:yield from f
            for p in sorted((writer/'units').glob('*.unit')):yield p.read_bytes()
        for b in rows():
            count+=1
            if ref:assert b==ref.readline()
            assert json.loads(b)['index']==count
            digest.update(b)
        assert count==u and H(b)==t['unit'] and json.loads(b)['state']['digest']==q['state']['image']
        if terminal and ref:assert not ref.read(1) and t==json.loads((n.LONG/'result.json').read_bytes())['fixture']
    finally:
        if ref:ref.close()
    return dict(anchor=anchor,units=u,mode=mode,auth=auth,rawSHA=digest.hexdigest(),seal=q)
def previous(prior,expected,proof):
    q=proof['seal']
    if expected=='NEW':
        assert prior=='NEW' and q['prev']==w.ZERO and q['first']==1
        return
    m=old.manifest(prior,expected)
    assert m['schema'] in (SCHEMA,'ASM-V3-fixture-1')
    s=m['proof']['seal']
    assert s['status']=='PAUSED' and q['prev']==m['anchor'] and q['first']==m['units']+1
    assert s['mode']==q['mode'] and s['auth']==q['auth'] and s['code']==q['code']
    assert m['anchor']==H(J(s)) and s['state']['identity']==q['state']['identity']
def pack(d,out,anchor,mode,prior,expected,authfile=None):
    d=Path(d).resolve();out=Path(out).resolve()
    auth=authorized(mode,authfile)
    assert (d==w.ROOT/'i08-local-authority-v2')==(mode=='origin')
    assert not out.exists() and d not in out.parents
    with (d/'lock').open('rb') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        proof=check(d,anchor,mode,auth);previous(prior,expected,proof)
        files=[];dirs=[]
        out.mkdir();(out/'objects').mkdir()
        try:
            for p in sorted(d.rglob('*')):
                assert not p.is_symlink()
                name=str(p.relative_to(d));r.safe(name)
                if p.is_dir():dirs.append(name);continue
                assert p.is_file()
                raw=p.read_bytes();z=raw if name.endswith('.gz') else gzip.compress(raw,mtime=0)
                chunks=[]
                for i in range(0,len(z),CAP):
                    b=z[i:i+CAP];h=H(b);dest=out/'objects'/h
                    if dest.exists():assert dest.read_bytes()==b
                    else:w.save(dest,b)
                    chunks.append(h)
                files.append(dict(path=name,size=len(raw),sha=H(raw),chunks=chunks))
            assert check(d,anchor,mode,auth)==proof
            m=dict(schema=SCHEMA,previous=expected,anchor=anchor,units=proof['units'],proof=proof,dirs=dirs,files=files)
            w.save(out/'manifest.json',J(m))
        except BaseException:
            shutil.rmtree(out);raise
    return dict(manifestSHA=H(J(m)),units=m['units'],files=len(files),objects=len(list((out/'objects').iterdir())),encodedBytes=sum(p.stat().st_size for p in (out/'objects').iterdir()),rawBytes=sum(f['size'] for f in files))
def restore(src,out,expected,latest,prior,previousSHA,mode,authfile=None):
    src=Path(src);out=Path(out).resolve()
    auth=authorized(mode,authfile)
    assert expected==latest and not out.exists() and (out==w.ROOT/'i08-local-authority-v2')==(mode=='origin')
    m=old.manifest(src/'manifest.json',expected)
    assert m['schema']==SCHEMA and m['previous']==previousSHA
    q=m['proof'];assert q['mode']==mode and q['auth']==auth and m['anchor']==q['anchor'] and m['units']==q['units']
    previous(prior,previousSHA,q)
    names=m['dirs']+[x['path'] for x in m['files']]
    assert len(names)==len(set(names))
    for name in names:r.safe(name)
    objects={h for f in m['files'] for h in f['chunks']}
    assert objects=={p.name for p in (src/'objects').iterdir()}
    for h in objects:assert re.fullmatch('[0-9a-f]{64}',h) and H((src/'objects'/h).read_bytes())==h
    out.mkdir()
    try:
        for name in m['dirs']:(out/name).mkdir(parents=True,exist_ok=True)
        for f in m['files']:w.save(out/f['path'],old.filebytes(f,src/'objects'))
        assert check(out,m['anchor'],mode,auth)==q
        n.check_freeze_manifest();ns,_=n.load_derived_ledger()
        run=ns['Run'](out/'store',mode,False)
        try:assert w.checkpoint(run)==q['seal']['state']
        finally:run.close()
        assert check(out,m['anchor'],mode,auth)==q
    except BaseException:
        shutil.rmtree(out);raise
    return q
if __name__=='__main__':
    op,*args=sys.argv[1:]
    t=time.monotonic();res=globals()[op](*args)
    print(json.dumps(dict(result=res,seconds=time.monotonic()-t),sort_keys=True))
