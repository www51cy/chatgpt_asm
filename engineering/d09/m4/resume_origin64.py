"""M4 continuation: one copied authority history, preserve unissued residue, no root rerun.
Run only under explicit manager recovery authorization; no automatic retry after a new fault.
"""
import gzip,json,os,shutil,sqlite3,sys,time
from pathlib import Path
from run_origin64 import configure,preflight,H,RUN,EPOCH,ROOT,BUDGET,WIDTH,POINTS
from check_unissued_resume import inventory

def sync(d):
    fd=os.open(d,os.O_RDONLY|os.O_DIRECTORY)
    try:os.fsync(fd)
    finally:os.close(fd)

def put(p,obj):
    with p.open('x') as f:
        json.dump(obj,f,indent=2);f.write('\n');f.flush();os.fsync(f.fileno())
    sync(p.parent)

def prepare(src,dst):
    m1,m,cls,p=configure();assert not dst.exists();dst.mkdir()
    r=dst/'run';shutil.copytree(src,r);original=inventory(src);assert inventory(r)==original
    w=r/'integrated/writer';dbp=r/'integrated/authority/ledger.db'
    assert H(dbp.read_bytes())=='5f68d27224083f922218479b228a2843e29d478d5d6867659fcd8f3c333ca9cc'
    with sqlite3.connect(dbp.as_uri()+'?mode=ro',uri=True) as db:
        assert db.execute('pragma integrity_check').fetchone()==('ok',)
        assert db.execute('select u,a,rev from runs').fetchone()==(112,102,230)
        assert not db.execute('select * from conflicts').fetchall()
        for t in ('issued','units','obs','archives'):assert not db.execute(f'select * from {t} where i>112').fetchall()
    active=list(w.glob('m3-active-*'));assert len(active)==1
    stage=w/'inflight';assert stage.is_dir() and not list(stage.iterdir())
    gz=active[0]/f'{RUN}-113.gz';assert list(active[0].iterdir())==[gz]
    assert H(gz.read_bytes())=='da88cf46296e471c9a8813858e803c8f50b7559f6a3630140f1631a22d697e32'
    q=dst/'preserved';q.mkdir();os.rename(active[0],q/active[0].name);os.rename(stage,q/stage.name)
    for d in (q,w,dst):sync(d)
    assert inventory(src)==original
    put(dst/'prepared.json',dict(source_files=len(original),source_unchanged=True,source_ledger=H(dbp.read_bytes()),preserved=inventory(q),root=ROOT,run=RUN,preflight=preflight(r,True),max_additional_advances=976,prior_private_113=1))

def execute(dst,seconds):
    m1,m,cls,p=configure();r=dst/'run';w=r/'integrated/writer';assert (dst/'prepared.json').is_file()
    assert not (dst/'FAILURE.json').exists() and not (dst/'IN_PROGRESS.json').exists()
    assert inventory(dst/'preserved')==json.loads((dst/'prepared.json').read_bytes())['preserved']
    prior=sorted(dst.glob('slice-*.json'));n=len(prior);start=time.monotonic();env=preflight(r);m.reset()
    a=cls(r/'integrated',RUN,EPOCH);log=[];timings=[];initial=a.l.state();u=initial['u']
    assert 112<=u<=BUDGET and initial['a']==u//WIDTH*WIDTH and initial['v']==2*u+u//WIDTH
    if prior:
        assert json.loads(prior[-1].read_bytes())['final']==initial
    else:assert (u,initial['a'],initial['v'])==(112,102,230)
    put(dst/'IN_PROGRESS.json',dict(slice=n,initial=initial))
    def op(o,i=0,status=None):
        z=a.act(o,i);assert status is None or z['status']==status,(o,i,z)
        rec=[o,i,z['status'],*[z['token'][k] for k in ('u','a','v')]];log.append(rec)
        with (dst/'operations.jsonl').open('a') as f:
            f.write(json.dumps(rec,separators=(',',':'))+'\n');f.flush();os.fsync(f.fileno())
        return z
    try:
        op('recover',status='BUDGET_END' if u==BUDGET else 'READY')
        limit=next((x for x in POINTS if x>u),BUDGET)
        for i in range(u+1,limit+1):
            op('advance',i,'PENDING_CONFIRM');timings.append([i,*a.timing])
            assert (a.l.s/m.name(i)).read_bytes()==(r/'plain'/m.name(i)).read_bytes(),i
            if i==113:
                old=next((dst/'preserved').glob('m3-active-*/*.gz'))
                assert (a.l.o/m.name(i)).read_bytes()==gzip.decompress(old.read_bytes()),'113 private observation changed'
            if i==545:
                a.close();a=cls(r/'integrated',RUN,EPOCH);op('recover',status='PENDING_CONFIRM')
            op('confirmUnit',i,'OBSERVATION_INCOMPLETE');op('observe',i,'BUDGET_END' if i==BUDGET else 'READY')
            if i%WIDTH==0:
                op('packSegment',i);op('confirmArchive',i);op('reclaim',i);assert not list(a.l.s.glob('*.unit'))
            if time.monotonic()-start>=seconds:break
        final=a.l.state();u=final['u'];assert final['a']==u//WIDTH*WIDTH and final['v']==2*u+u//WIDTH
        if u==BUDGET:
            assert final['a']==BUDGET and final['v']==2240
            op('finish',status='BUDGET_END');assert a.l.history()==[(r/'plain'/m.name(i)).read_bytes() for i in range(1,BUDGET+1)]
        result=dict(initial=initial,final=final,log=log,timings=timings,seconds=time.monotonic()-start,preflight=env,stats={k:dict(v) for k,v in m.STATS.items()},full_auths=m.FULL_AUTHS,boundaries=m.BOUNDARIES,peaks=dict(m.PEAKS),worker_calls=m.WORKER_CALLS,private113_exact=any(x[:2]==['advance',113] for x in log))
        put(dst/f'slice-{n:04d}.json',result)
    except BaseException as e:
        put(dst/'FAILURE.json',dict(error=repr(e),log=log,last=a.l.state()));raise
    finally:a.close()
    (dst/'IN_PROGRESS.json').unlink();sync(dst)
    print(json.dumps(dict(slice=n,initial=initial,final=final,seconds=result['seconds'],advances=len(timings),private113_exact=result['private113_exact'])),flush=True)

if __name__=='__main__':
    if sys.argv[1]=='prepare':prepare(Path(sys.argv[2]).resolve(),Path(sys.argv[3]).resolve())
    elif sys.argv[1]=='execute':execute(Path(sys.argv[2]).resolve(),float(sys.argv[3]))
    else:raise ValueError('mode')
