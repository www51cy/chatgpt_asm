"""M4-ORIGIN64: fixed original root/tape, 64 ticks, one reference and one observed arm.
Separate processes at the four preregistered boundaries; the authority is continuous.
"""
import gzip, hashlib, json, os, resource, sys, time, types, subprocess, fcntl
from pathlib import Path
assert __debug__
HERE=Path(__file__).resolve().parent; REPO=HERE.parents[2]
ROOT='a13d7ab292472a052714c68fcac44728dc0649da00778eabc036463579219636'
RUN='D04-origin-200-v1'; EPOCH='Origin64v1'; WIDTH=17; BUDGET=1088
KIND='ORIGIN_LIVE'; POINTS=(272,544,816,1088)
H=lambda b:hashlib.sha256(b).hexdigest()
J=lambda x:json.dumps(x,separators=(',',':')).encode()
def pinned(path,sha):
    b=path.read_bytes();assert H(b)==sha,(str(path),H(b));return b

def configure():
    # Bind only this separate process; accepted M1/M3 source files stay unchanged.
    sys.path[:0]=[str(HERE.parent/'multi'),str(HERE.parent/'m3'),str(HERE.parent)]
    import controller as m1
    root=(REPO/'design/d04_origin_root.json').read_bytes(); assert H(root)==ROOT
    raw=gzip.decompress((REPO/'design/d04_origin_tape.le21.gz').read_bytes())
    assert H(raw)=='85d4f67ddd1a48f326b8fd38b3c4855cac41b8ca210f4bd9966347f3cf13cc11'
    tape=[int.from_bytes(raw[i:i+3],'little') for i in range(0,len(raw),3)]
    assert len(tape)==68488 and all(0<=v<=0x10ffff and not 0xd800<=v<=0xdfff for v in tape)
    assert H(''.join(map(chr,tape)).encode())=='0e38f9619b72950fb391ac99b4e22483b7f1c25b478dc43cc1fcd1827dec5063'
    def config(run):
        assert run==RUN and H((REPO/'design/d04_origin_root.json').read_bytes())==ROOT
        return root
    # Exact accepted physical-port replay; substitute only external tape and start.
    src=HERE.parent/'multi/access.py'; p=types.ModuleType('origin_ports');p.__file__=str(src)
    exec(compile(pinned(src,'889a9fb21ac0d83c7affb83e25315c11c0d3ed7e1f876857685d56e23fc92a77'),str(src),'exec'),p.__dict__)
    p.START=0;p.TAPE=tape
    m1.config=config;m1.BUDGET=BUDGET;m1.ports=p
    m1.SPEC=H(J(['I08-M4-ORIGIN64',p.SCHEMA,p.ADAPTER,KIND,'REQUIRED','all',BUDGET,ROOT]))
    src=HERE.parent/'m3/m3.py';b=pinned(src,'2a266a303923baba9f300187f1c196fae3305ff89c50c84bb3e92f02995e8d1c')
    a=b"m1.ports.check(d, token, b, prev, self.root, 'SYNTHETIC_LIVE')"
    assert b.count(a)==1;b=b.replace(a,a.replace(b'SYNTHETIC_LIVE',b'ORIGIN_LIVE'))
    m=types.ModuleType('origin_m3');m.__file__=str(src);sys.modules[m.__name__]=m
    exec(compile(b,str(src),'exec'),m.__dict__);m.HERE=HERE;m.BOUNDARY_POINTS=POINTS
    assert m.WIDTH==WIDTH and m.BUDGET==BUDGET
    class OriginResident(m.StreamingResident):
        def stale_guard(self):
            leftovers=[p for p in self.w.glob('m3-active-*') if p!=self.active]
            if leftovers:
                info=[(str(p),sum(q.stat().st_size for q in p.rglob('*') if q.is_file() and not q.is_symlink())) for p in leftovers]
                raise ValueError('PRESERVED_ACTIVE_RESIDUE '+repr(info))
            if resource.getrlimit(resource.RLIMIT_NOFILE)[0]<1280:
                raise ValueError('RESOURCE_LIMIT fd')
        def inspect(self,go=False):
            self.stale_guard();return super().inspect(go)
        def act(self,*a,**kw):
            self.stale_guard();return super().act(*a,**kw)
    return m1,m,OriginResident,p

def preflight(base,probe=False):
    import tempfile
    v=os.statvfs(base);free=v.f_bavail*v.f_frsize;assert free>=12*1024**3
    soft,hard=resource.getrlimit(resource.RLIMIT_NOFILE);assert soft>=1280
    if probe:
        with tempfile.TemporaryDirectory(dir=base) as temp:
            fds=[]
            try:
                for i in range(1216):
                    f=Path(temp)/str(i);f.write_bytes(b'probe');fd=os.open(f,os.O_RDONLY|os.O_NOFOLLOW);fds.append(fd);fcntl.fcntl(fd,1024,fcntl.F_RDLCK)
                assert all(fcntl.fcntl(fd,1025)==fcntl.F_RDLCK for fd in fds)
            finally:
                for fd in fds:os.close(fd)
    return dict(free_bytes=free,free_inodes=v.f_favail,rlimit_nofile=[soft,hard],simultaneous_read_leases=1216 if probe else None)

def execute(base,chunk):
    assert base.is_dir() and len(list((base/'plain').glob('*.unit')))==BUDGET
    assert chunk in (0,1,2,3,4)
    a0=chunk*272;b0=min(BUDGET,a0+272)
    assert (base/'integrated').exists()==(chunk>0)
    result_path=base/f'chunk-{chunk}.json'
    assert not result_path.exists() and not (base/'failure.json').exists()
    assert all((base/f'chunk-{j}.json').exists() for j in range(chunk))
    m1,m,cls,p=configure();env=preflight(base,chunk==0);m.reset();start=time.monotonic()
    log=[];timings=[];a=cls(base/'integrated',RUN,EPOCH,chunk==0)
    def op(o,i=0,status=None):
        r=a.act(o,i);assert status is None or r['status']==status,(o,i,r)
        log.append([o,i,r['status'],*[r['token'][k] for k in ('u','a','v')]])
        return r
    try:
        assert [a.l.state()[k] for k in ('u','a','v')]==[a0,a0,2*a0+a0//WIDTH]
        op('configure' if chunk==0 else 'recover',status='READY' if a0<BUDGET else 'BUDGET_END')
        for i in range(a0+1,b0+1):
            op('advance',i,'PENDING_CONFIRM');timings.append(a.timing)
            assert (a.l.s/m.name(i)).read_bytes()==(base/'plain'/m.name(i)).read_bytes(),i
            if i==545:
                a.close();a=cls(base/'integrated',RUN,EPOCH);op('recover',status='PENDING_CONFIRM')
            op('confirmUnit',i,'OBSERVATION_INCOMPLETE')
            op('observe',i,'READY' if i<BUDGET else 'BUDGET_END')
            if i%WIDTH==0:
                op('packSegment',i);op('confirmArchive',i);op('reclaim',i)
                assert not list(a.l.s.glob('*.unit'))
                if i%(4*WIDTH)==0:print(json.dumps(dict(tick=i//WIDTH,watermarks=a.l.state(),elapsed=time.monotonic()-start)),flush=True)
        assert [a.l.state()[k] for k in ('u','a','v')]==[b0,b0,2*b0+b0//WIDTH]
        if chunk==4:
            final=op('finish',status='BUDGET_END');assert [final['token'][k] for k in ('u','a','v')]==[BUDGET,BUDGET,2240]
            assert a.l.history()==[(base/'plain'/m.name(i)).read_bytes() for i in range(1,BUDGET+1)]
        else:final={'token':a.l.state(),'status':'ARCHIVED_BOUNDARY'}
    except BaseException as e:
        (base/'failure.json').write_text(json.dumps(dict(error=repr(e),log=log,last=a.l.state(),stats=m.STATS),indent=2)+'\n');raise
    finally:a.close()
    result_path.write_text(json.dumps(dict(scope='ORIGIN64_ENGINEERING',chunk=chunk,preflight=env,log=log,observed=timings,final=final,seconds=time.monotonic()-start,driverKiB=resource.getrusage(0).ru_maxrss,stats=m.STATS,worker_calls=m.WORKER_CALLS,full_auths=m.FULL_AUTHS,boundaries=m.BOUNDARIES,peaks=m.PEAKS,python=sys.version,node=subprocess.check_output(['node','-v']).decode().strip()),indent=2)+'\n')
    print('ORIGIN64 CHUNK',chunk,final,flush=True)
if __name__=='__main__':execute(Path(sys.argv[1]).resolve(),int(sys.argv[2]))
