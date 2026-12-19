"""Run from repository root with a fresh work directory on durable storage."""
from authority import *
import multiprocessing as mp, resource, time, uuid
assert __debug__
def run(base):
    start=time.monotonic()
    base.mkdir(mode=0o700)
    w=base/'writer'
    home=base/'authority'
    for p in (home,w): p.mkdir()
    s,a,o,src,alt=[w/n for n in ('units','segments','obs','import','alternate')]
    for p in (s,a,o,src,alt): p.mkdir()
    sync(w)
    sync(base)
    sync(base.parent)
    raw=gzip.decompress((HERE.parents[1]/'design/d04_word_dense.jsonl.gz').read_bytes())
    assert H(raw)=='a8c82d1cf2611abce8f5bd1bc303a385e7a9d7365c39ec0b161a6edd6c551af6'
    lines=raw.splitlines(True)
    root=json.loads(lines[0])
    put(w/'root',J(root))
    for i in range(1,1216): put(src/name(i),lines[i])
    epoch=uuid.uuid4().hex
    log=[]
    def mark(label,**data):
        log.append(dict(label=label,seconds=round(time.monotonic()-start,3),**data))
        print(log[-1],flush=True)
    ctx=mp.get_context('spawn')
    child=pipe=None
    def boot(fresh=False):
        nonlocal child,pipe
        pipe,peer=ctx.Pipe()
        child=ctx.Process(target=serve,args=(peer,home,w,epoch,fresh),daemon=True)
        child.start()
        peer.close()
        return pipe.recv()
    def call(*args):
        pipe.send(args)
        ok,result=pipe.recv()
        if not ok: raise ValueError(result)
        return result
    def stop():
        pipe.send(None)
        child.join()
        assert child.exitcode==0
    def reject(reason,*args):
        try: call(*args)
        except ValueError as e:
            assert reason in str(e),str(e)
            mark(reason)
        else: raise AssertionError(reason)
    def crash(place,args):
        try: call(*args,place)
        except EOFError: pass
        else: raise AssertionError('not killed')
        child.join()
        assert child.exitcode==-9
        token=boot()
        mark('SIGKILL-'+place,token=token)
        return token
    t=boot(True)
    try: Ledger(home,w,epoch,False)
    except BlockingIOError: mark('exclusive')
    else: raise AssertionError()
    mark('Q+ import',head=call('prepare'))
    def obs(i,b,loc='obs'):
        return dict(i=i,unit=H(b),spec=SPEC,part='all',src=loc,h=H((w/loc/name(i)).read_bytes()))
    def commit(op,payload,rid=None):
        nonlocal t
        receipt=call('confirm',op,rid or str(payload['i']),t,payload)
        t=receipt['token']
        return receipt
    anchor=root_anchor(root)
    manifests=[]
    def pack(last):
        nonlocal anchor
        rows=[(s/name(i)).read_bytes() for i in range(anchor['index']+1,last+1)]
        seg=Segment(root,anchor,LIMIT)
        for b in rows: seg.add(b)
        m,z=seg.finish()
        assert publish(a,root,anchor,LIMIT,m,rows)==z
        reject('unconfirmed archive','reclaim',last)
        assert (s/name(last)).exists()
        if last==1200:
            reject('archive order','confirm','archive','order',t,dict(i=last,m={**m,'first':2}))
        commit('archive',dict(i=last,m=m))
        assert t['archive']==z['manifest']
        if last==1200:
            p=s/name(last)
            old=p.read_bytes()
            p.write_bytes(old+b' ')
            reject('overlap','reclaim',last)
            assert (s/name(1)).exists()
            p.unlink()
            put(p,old)
        call('reclaim',last)
        call('reclaim',last)
        anchor=z
        manifests.append(m)
        mark('reclaimed',last=last)
    for i in range(1,1216):
        b=(src/name(i)).read_bytes()
        put(s/name(i),b)
        receipt=commit('unit',dict(i=i,h=H(b)))
        if i==1: first=receipt
        put(o/name(i),projection(b))
        commit('obs',obs(i,b))
        if i==1200: pack(i)
    src.rename(base/'offline-input')
    assert call('original',1)==lines[1]
    assert call('confirm','unit','1',{**first['token'],'u':0,'unit':ROOT,'v':0},dict(i=1,h=H(lines[1])))==first
    reject('request conflict','confirm','unit','1',t,dict(i=1,h=ROOT))
    reject('stale','confirm','unit','old',first['token'],dict(i=1216,h=ROOT))
    assert t==call('state')
    p=s/name(1215)
    p.rename(base/'held')
    reject('FileNotFoundError','recover',True)
    assert t==call('state')
    (base/'held').rename(p)
    put(s/name(1),lines[1])
    call('reclaim',1200)
    mark('rollback rejected',token=t)
    def resume(go,status):
        r=call('recover',go)
        mark('recover',**r)
        assert r['status']==status
        return r
    r=resume(True,'RECOVERY_REQUIRED')
    assert r['d']==1216
    b=(s/name(1216)).read_bytes()
    assert b==lines[1216]
    stop()
    assert boot()==t
    assert resume(True,'RECOVERY_REQUIRED')['head']==r['head']
    assert not (s/name(1217)).exists()
    args=('confirm','unit','1216',t,dict(i=1216,h=H(b)))
    assert crash('before',args)==t
    assert resume(False,'RECOVERY_REQUIRED')['head']==r['head']
    new=crash('after',args)
    assert new['u']==1216 and new['v']==t['v']+1
    assert call(*args)==call(*args) and call(*args)['token']==new
    t=new
    put(o/name(1216),projection(b))
    resume(True,'OBSERVATION_INCOMPLETE')
    assert not (s/name(1217)).exists()
    reject('binding','confirm','obs','bad',t,{**obs(1216,b),'part':'other'})
    ar=('confirm','obs','1216',t,obs(1216,b))
    new=crash('after',ar)
    receipt=call(*ar)
    assert receipt['token']==new
    t=new
    assert commit('obs',obs(1216,b),'duplicate')['binding']==receipt['binding']
    (o/name(1)).rename(base/'held')
    resume(True,'OBSERVATION_INCOMPLETE')
    assert not (s/name(1217)).exists()
    (base/'held').rename(o/name(1))
    assert resume(True,'RECOVERY_REQUIRED')['d']==1217
    b=(s/name(1217)).read_bytes()
    assert b==lines[1217]
    commit('unit',dict(i=1217,h=H(b)))
    put(o/name(1217),projection(b))
    commit('obs',obs(1217,b))
    pack(1217)
    assert not list(s.glob('*.unit'))
    stop()
    assert boot()==t
    resume(False,'BUDGET_END')
    assert call('history')==lines[1:]
    assert call('original',1217)==b
    mark('all receipts',count=1217,token=t)
    put(alt/name(1217),projection(b)+b' ')
    assert commit('obs',obs(1217,b,'alternate'),'different')['status']=='CONFLICT'
    stop()
    assert boot()==t and t['locked']
    assert call(*ar)==receipt
    resume(True,'CONFLICT')
    reject('locked','confirm','obs','again',t,obs(1217,b))
    stop()
    try: Ledger(home,w,'wrong',False)
    except ValueError as e: assert str(e)=='epoch'
    else: raise AssertionError()
    def size(d): return sum(p.stat().st_size for p in d.iterdir() if p.is_file())
    result=dict(scope='dense-word/synthetic',epoch=epoch,spec=SPEC,input=H(raw),root=ROOT,
                sqlite=sqlite3.sqlite_version,log=log,manifests=manifests,
                bytes=dict(authority=size(home),segments=size(a),originalObservations=size(o)),
                rssKiB=dict(driver=resource.getrusage(0).ru_maxrss,
                            maxChild=resource.getrusage(-1).ru_maxrss))
    (base/'result.json').write_text(json.dumps(result,indent=2)+'\n')
if __name__=='__main__': run(Path(sys.argv[1]).resolve())
