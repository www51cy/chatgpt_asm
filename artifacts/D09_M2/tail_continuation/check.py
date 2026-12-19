"""A M2-T2: existing M1 history only; no independent D signoff."""
import gzip,json,os,signal,shutil,sqlite3,subprocess,sys,tempfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[3]
sys.path.insert(0,str(ROOT/'engineering/d09/m2'))
from benchmark import REF,H,J,name,worker_calls
from resident import Resident
import resident,tail_candidate as tc
from tail_candidate import TailResident
RUN='m1-cycle'; EPOCH='M1synthetic'
def app(p,create=False):return TailResident(p,RUN,EPOCH,create)
def die():os.kill(os.getpid(),signal.SIGKILL)
def originals():
    units=[b for p in sorted(REF.glob('0*.jsonl.gz')) for b in gzip.decompress(p.read_bytes()).splitlines(True)]
    obs=[b for p in sorted(REF.glob('obs-*.jsonl.gz')) for b in gzip.decompress(p.read_bytes()).splitlines()]
    assert len(units)==len(obs)==68
    return units,obs

def ref(op,i):
    tag={'confirmUnit':'unit','observe':'obs','confirmArchive':'archive'}[op]
    db=sqlite3.connect(':memory:');db.deserialize(gzip.decompress((REF/'ledger.db.gz').read_bytes()))
    r=json.loads(db.execute('select result from requests where op=? and id=?',(tag,f'{op}-{i}')).fetchone()[0]);db.close();return r

def confirm(a,i):
    out={}
    for op in ('confirmUnit','observe'):
        r=a.act(op,i)['receipt'];assert r==ref(op,i)
        assert a.act(op,i)['receipt']==r
        out[op]=H(J(r))
    return out

def stage_hash(p):return {str(x.relative_to(p)):H(x.read_bytes()) for x in sorted(p.rglob('*')) if x.is_file()}
def token(a):return [a.l.state()[k] for k in ('u','a','v')]
def publish_cut(p):
    units,obs=originals();a=app(p,True)
    for i in range(1,18):
        assert a.act('advance',i)['status']=='PENDING_CONFIRM'
        assert (a.l.s/name(i)).read_bytes()==units[i-1] and (a.l.o/name(i)).read_bytes()==obs[i-1]
        confirm(a,i)
    a.act('packSegment',17);assert a.act('confirmArchive',17)['receipt']==ref('confirmArchive',17)
    a.act('reclaim',17);assert not list(a.l.s.glob('*.unit'))
    assert token(a)==[17,17,35] and a.l.history()==units[:17]
    seg=next(a.l.a.glob('*.gz'));assert seg.read_bytes()==(REF/seg.name).read_bytes()
    put=resident.put
    def cut(x,b):
        put(x,b)
        if x==a.l.s/name(18):die()
    resident.put=cut
    a.act('advance',18)
    raise AssertionError('publish cut not reached')

def recovery_cut(p,when):
    a=app(p);rename=tc.os.rename;sync=tc.sync;kept=a.w/'recovered-stage-000000000018'
    def rename_cut(src,dst):
        if src==a.stage and dst==kept:
            if when=='before_rename':die()
            rename(src,dst)
            if when=='after_rename':die()
        else:rename(src,dst)
    def sync_cut(path):
        sync(path)
        if when=='after_fsync' and path==a.w and kept.exists() and not a.stage.exists():die()
    tc.os.rename=rename_cut;tc.sync=sync_cut
    a.act('recover')
    raise AssertionError('recovery cut not reached')

def child(*args):
    r=subprocess.run([sys.executable,'-B',__file__,*map(str,args)],timeout=60)
    assert r.returncode==-signal.SIGKILL,r.returncode

def reject(fn):
    try:fn()
    except (ValueError,OSError,EOFError) as e:return str(e)
    raise AssertionError('unexpected acceptance')

def main():
    units,obs=originals();result={'scope':'M1_FIXED_UNITS_1_TO_19','role':'A_NOT_D','input':'1572c01e439c71667b9ebf742f1905a866cd1168','cuts':{},'negative':{}}
    with tempfile.TemporaryDirectory(prefix='m2-t2-') as tmp:
        d=Path(tmp);src=d/'original_cut';child('publish',src)
        a=app(src)
        try:
            assert token(a)==[17,17,35] and a.l.history()==units[:17]
            assert (a.l.s/name(18)).read_bytes()==units[17] and (a.l.o/name(18)).read_bytes()==obs[17]
            assert a.l.one('select unit,side from issued where i=18')==(H(units[17]),H(obs[17]))
            initial=stage_hash(a.stage);assert len(initial)==2
            result['publication']={'signal':'SIGKILL','watermarks':token(a),'confirmed_prefix':17,'prefix_archive_sha256':H(next(a.l.a.glob('*.gz')).read_bytes()),'unit18':H(units[17]),'observation18':H(obs[17]),'stage':initial}
        finally:a.close()
        for label in ('missing_prior_observation','corrupt_archive'):
            p=d/label;shutil.copytree(src,p);a=app(p)
            try:
                if label=='missing_prior_observation':(a.l.o/name(1)).unlink()
                else:
                    z=next(a.l.a.glob('*.gz'));z.write_bytes(z.read_bytes()[:-1])
                msg=reject(lambda:a.act('recover'))
                assert token(a)==[17,17,35] and stage_hash(a.stage)==initial
                result['negative'][label]={'rejected':msg,'watermarks':token(a),'stage_unchanged':True}
            finally:a.close()
        for when in ('before_rename','after_rename','after_fsync'):
            p=d/when;shutil.copytree(src,p);child('recover',p,when);a=app(p)
            try:
                kept=a.w/'recovered-stage-000000000018'
                assert token(a)==[17,17,35] and a.stage.exists()==(when=='before_rename')
                assert stage_hash(a.stage if a.stage.exists() else kept)==initial
                n=len(worker_calls);assert a.act('recover')['status']=='PENDING_CONFIRM'
                replay=sum(x['tails'] for x in worker_calls[n:]);assert replay==1
                assert not a.stage.exists() and stage_hash(kept)==initial
                assert token(a)==[17,17,35]
                receipts=confirm(a,18);assert token(a)==[18,17,37]
                assert a.act('recover')['status']=='READY' and a.l.history()==units[:18]
                result['cuts'][when]={'signal':'SIGKILL','restart_replays':replay,'receipt_sha256':receipts,'watermarks':token(a),'retained_unchanged':True}
                if when=='after_fsync':
                    assert a.act('advance',19)['status']=='PENDING_CONFIRM'
                    assert (a.l.s/name(19)).read_bytes()==units[18] and (a.l.o/name(19)).read_bytes()==obs[18]
                    r=confirm(a,19);assert token(a)==[19,17,39] and a.l.history()==units[:19]
                    result['successor']={'unit':19,'unit_sha256':H(units[18]),'observation_sha256':H(obs[18]),'receipt_sha256':r,'watermarks':token(a),'status':a.act('recover')['status']}
                    assert result['successor']['status']=='READY'
            finally:a.close()
            a=app(p)
            try:
                assert a.act('recover')['status']=='READY'
                assert a.act('confirmUnit',18)['receipt']==ref('confirmUnit',18)
                assert a.act('observe',18)['receipt']==ref('observe',18)
            finally:a.close()
    result['explicit_advances']=19;result['natural_units']=0
    print(json.dumps(result,indent=2,sort_keys=True))
if __name__=='__main__':
    if len(sys.argv)>1:
        if sys.argv[1]=='publish':publish_cut(Path(sys.argv[2]))
        else:recovery_cut(Path(sys.argv[2]),sys.argv[3])
    else:main()
