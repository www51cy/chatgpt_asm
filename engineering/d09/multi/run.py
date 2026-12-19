"""One fixed, continuous engineering run. Fresh baseline made by fixture.js."""
from controller import *
import time, resource
assert __debug__
RUN='m1-cycle'
def main(base):
    start=time.monotonic()
    root=base/'integrated'
    log=[];timing=[]
    def open_app(create=False):
        return System(root,RUN,'M1synthetic',create)
    app=open_app(True)
    def do(op,i=0,status=None):
        result=app.act(op,i)
        if status: assert result['status']==status,(op,i,result)
        log.append([op,i,result['status'],*[result['token'][k] for k in ('u','a','v')]])
        return result
    def reject(op,i,msg):
        try: do(op,i)
        except ValueError as ex:
            assert msg in str(ex),str(ex)
            log.append([op,i,'REJECT',str(ex)])
        else: raise AssertionError(op)
    do('configure',0,'READY')
    try: config('D04-origin-200-v1')
    except ValueError: pass
    else: raise AssertionError()
    reject('advance',2,'sequence')
    for i in range(1,BUDGET+1):
        if i==WIDTH+1:
            p=app.l.o/name(1)
            p.rename(base/'held')
            reject('advance',i,'OBSERVATION_INCOMPLETE')
            assert not (app.l.s/name(i)).exists()
            (base/'held').rename(p)
        do('advance',i,'PENDING_CONFIRM')
        timing.append(app.timing)
        if i==WIDTH+1:
            app.close();app=open_app()
            do('recover',0,'PENDING_CONFIRM')
            reject('advance',i,'PENDING_CONFIRM')
        assert (app.l.s/name(i)).read_bytes()==(base/'plain'/name(i)).read_bytes()
        do('confirmUnit',i,'OBSERVATION_INCOMPLETE')
        do('observe',i,'READY' if i<BUDGET else 'BUDGET_END')
        if i%WIDTH==0:
            do('packSegment',i);do('confirmArchive',i);do('reclaim',i)
            assert not list(app.l.s.glob('*.unit'))
            app.close();app=open_app()
            r=do('recover',0,'READY' if i<BUDGET else 'BUDGET_END')
            assert r['token']['u']==r['token']['a']==i
            print(i,r,flush=True)
    reject('advance',BUDGET+1,'index')
    final=do('finish',0,'BUDGET_END')
    assert app.l.history()==[(base/'plain'/name(i)).read_bytes() for i in range(1,BUDGET+1)]
    app.close()
    (base/'measured.json').write_bytes(J(dict(log=log,observed=timing,plain=json.loads((base/'plain.json').read_bytes()),
        final=final,seconds=time.monotonic()-start,driverKiB=resource.getrusage(0).ru_maxrss)))
if __name__=='__main__': main(Path(sys.argv[1]).resolve())
