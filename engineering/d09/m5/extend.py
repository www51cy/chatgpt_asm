"""M5 finite capacity extension on one copied M4 authority history; no key migration."""
import fcntl, inspect, json, os, resource, shutil, sqlite3, sys, tempfile, textwrap, time, types
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'m4'))
import run_origin64 as old
from check_unissued_resume import inventory
from resume_origin64 import put,sync
START=1088; END=2176; WIDTH=17; LEASES=END+2*(END//WIDTH); FD_MIN=LEASES+64
DB_SHA='4a7836cb78b37060fcf20861342f32790fc657a73bc01c97603fe526c3e007f5'
STATE='bf3a29c9e2456dc99401d020daac7fe665029d490dc6e3449e4bbcf9c0de579c'
def configure():
    m1,m,base,p=old.configure(); spec=m1.SPEC
    m1.BUDGET=m.BUDGET=END; m.HERE=HERE; m.BOUNDARY_POINTS=(START,1360,1632,1904,END)
    assert old.H((HERE.parent/'authority.py').read_bytes())=='b7a63ddef61466e1ef6979e5598d7509da853783434f72f4fa3509043cba10a0'
    class Extended(base):
        def __init__(self,*a,**kw):
            super().__init__(*a,**kw)
            # Preserve existing key/SPEC and every receipt. Only the reachable transaction bound changes.
            original=self._orig['confirm']; src=textwrap.dedent(inspect.getsource(original)); needle='1<=i<=1217'
            assert src.count(needle)==1
            ns=dict(original.__func__.__globals__); exec(compile(src.replace(needle,'1<=i<=2176'),'<M5-confirm>','exec'),ns)
            self._orig['confirm']=types.MethodType(ns['confirm'],self.l)
            assert m1.SPEC==spec
        def stale_guard(self):
            super().stale_guard()
            if resource.getrlimit(resource.RLIMIT_NOFILE)[0]<FD_MIN: raise ValueError('M5 descriptor budget')
            if len(self.seals)>LEASES: raise ValueError('M5 seal budget')
            if shutil.disk_usage(self.w).free<12*1024**3: raise ValueError('M5 disk budget')
    return m1,m,Extended,p

def probe(base):
    assert resource.getrlimit(resource.RLIMIT_NOFILE)[0]>=FD_MIN
    assert shutil.disk_usage(base).free>=12*1024**3
    fds=[]
    with tempfile.TemporaryDirectory(dir=base) as d:
        try:
            for i in range(LEASES):
                f=Path(d)/str(i);f.write_bytes(b'probe');fd=os.open(f,os.O_RDONLY|os.O_NOFOLLOW);fds.append(fd);fcntl.fcntl(fd,1024,fcntl.F_RDLCK)
            assert all(fcntl.fcntl(fd,1025)==fcntl.F_RDLCK for fd in fds)
        finally:
            for fd in fds:os.close(fd)
    return dict(leases=LEASES,fd_min=FD_MIN,rlimit=resource.getrlimit(resource.RLIMIT_NOFILE),free=shutil.disk_usage(base).free)

def prepare(src,dst):
    assert not dst.exists(); dst.mkdir(); r=dst/'run'; original=inventory(src)
    assert old.H((src/'integrated/authority/ledger.db').read_bytes())==DB_SHA
    shutil.copytree(src,r); assert inventory(r)==original
    m1,m,cls,p=configure(); env=probe(r); a=cls(r/'integrated',old.RUN,old.EPOCH)
    try:
        t=a.l.state();assert (t['u'],t['a'],t['v'])==(START,START,2240)
        result=a.act('recover');assert result==dict(token=t,status='READY');assert a.worker_head['state']==STATE
        assert len(a.seals)==1216 and not [x for x in m.WORKER_CALLS if x['kind']=='advance']
        # Exact rejection beyond new bound before any state-changing transaction.
        try:a.act('advance',END+1)
        except ValueError:pass
        else:raise AssertionError('external horizon bypass')
        assert a.l.state()==t
        put(dst/'prepared.json',dict(status='READY_ZERO_ADVANCE',token=t,head=a.worker_head,source_files=len(original),preflight=env,auth=m.FULL_AUTHS,source_db=DB_SHA))
    finally:a.close()
    assert inventory(src)==original and inventory(r)==original

def execute(dst,seconds):
    r=dst/'run'; assert (dst/'prepared.json').is_file() and (r/'reference128.json').is_file()
    assert not (dst/'FAILURE.json').exists() and not (dst/'IN_PROGRESS.json').exists()
    m1,m,cls,p=configure();m.reset();a=cls(r/'integrated',old.RUN,old.EPOCH);start=time.monotonic();t=a.l.state();u=t['u']; n=len(list(dst.glob('slice-*.json')));log=[]
    assert START<=u<=END and t['a']==u//WIDTH*WIDTH and t['v']==2*u+u//WIDTH
    prev=json.loads((dst/(f'slice-{n-1:04d}.json' if n else 'prepared.json')).read_bytes());assert t==prev.get('final',prev.get('token'))
    put(dst/'IN_PROGRESS.json',dict(initial=t,slice=n))
    def op(o,i=0,status=None):
        z=a.act(o,i);assert status is None or z['status']==status,(o,i,z)
        rec=[o,i,z['status'],*[z['token'][k] for k in ('u','a','v')]];log.append(rec)
        with (dst/'operations.jsonl').open('a') as f:f.write(json.dumps(rec,separators=(',',':'))+'\n');f.flush();os.fsync(f.fileno())
        return z
    try:
        op('recover',status='READY' if u<END else 'BUDGET_END')
        for i in range(u+1,END+1):
            op('advance',i,'PENDING_CONFIRM');assert (a.l.s/m.name(i)).read_bytes()==(r/'plain'/m.name(i)).read_bytes(),i
            op('confirmUnit',i,'OBSERVATION_INCOMPLETE');op('observe',i,'READY' if i<END else 'BUDGET_END')
            if i%WIDTH==0:
                op('packSegment',i);op('confirmArchive',i);op('reclaim',i);assert not list(a.l.s.glob('*.unit'))
                if time.monotonic()-start>=seconds:break
        final=a.l.state();assert final['a']==final['u'] and final['v']==2*final['u']+final['u']//WIDTH
        if final['u']==END:op('finish',status='BUDGET_END')
        put(dst/f'slice-{n:04d}.json',dict(initial=t,final=final,seconds=time.monotonic()-start,log=log,stats={k:dict(v) for k,v in m.STATS.items()},full_auths=m.FULL_AUTHS,boundaries=m.BOUNDARIES,peaks=dict(m.PEAKS),worker_calls=m.WORKER_CALLS))
        print(json.dumps(dict(initial=t,final=final,seconds=time.monotonic()-start)),flush=True)
    except BaseException as e:
        put(dst/'FAILURE.json',dict(error=repr(e),last=a.l.state(),log=log));raise
    finally:a.close()
    (dst/'IN_PROGRESS.json').unlink();sync(dst)
if __name__=='__main__':
    if sys.argv[1]=='prepare':prepare(Path(sys.argv[2]).resolve(),Path(sys.argv[3]).resolve())
    elif sys.argv[1]=='execute':execute(Path(sys.argv[2]).resolve(),float(sys.argv[3]))
    else:raise ValueError('mode')
