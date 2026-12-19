"""A supplemental fault regression on M1, not independent D signoff."""
import gzip,json,os,signal,shutil,sqlite3,sys,tempfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[3]
sys.path.insert(0,str(ROOT/'engineering/d09/m2'))
from benchmark import REF,H,J,name
from resident import Resident
RUN='m1-cycle'; EPOCH='M1synthetic'
def app(p,create=False):return Resident(p,RUN,EPOCH,create)
def read_state(p):
    db=sqlite3.connect(p/'authority/ledger.db')
    try:return db.execute('select u,a,rev from runs').fetchone()
    finally:db.close()
def receipt_ref(op,i):
    db=sqlite3.connect(':memory:');db.deserialize(gzip.decompress((REF/'ledger.db.gz').read_bytes()))
    tag={'confirmUnit':'unit','observe':'obs','confirmArchive':'archive'}[op]
    out=json.loads(db.execute('select result from requests where op=? and id=?',(tag,f'{op}-{i}')).fetchone()[0]);db.close();return out

def probe(src,dst,op,i,cut):
    shutil.copytree(src,dst);before=read_state(dst)
    pid=os.fork()
    if pid==0:
        try:
            a=app(dst);a.act(op,i,cut);a.close();os._exit(99)
        except BaseException:
            import traceback;traceback.print_exc();os._exit(98)
    _,status=os.waitpid(pid,0)
    assert os.WIFSIGNALED(status) and os.WTERMSIG(status)==signal.SIGKILL,(op,cut,status)
    after=read_state(dst);ref=receipt_ref(op,i);expected=tuple(ref['token'][k] for k in ('u','a','v'))
    assert after==(before if cut=='before' else expected),(op,cut,before,after,expected)
    a=app(dst)
    try:
        recovered=a.act('recover');out=a.act(op,i);again=a.act(op,i)
        assert out['receipt']==again['receipt']==ref,(op,cut)
        assert read_state(dst)==expected
        return dict(op=op,index=i,cut=cut,before=before,after_kill=after,recovery=recovered['status'],after_retry=expected,receipt_sha256=H(J(ref)))
    finally:a.close()

def main():
    units=[b for p in sorted(REF.glob('0*.jsonl.gz')) for b in gzip.decompress(p.read_bytes()).splitlines(True)]
    sides=[b for p in sorted(REF.glob('obs-*.jsonl.gz')) for b in gzip.decompress(p.read_bytes()).splitlines()]
    records=[]
    with tempfile.TemporaryDirectory(prefix='m2-manager-review-') as tmp:
        d=Path(tmp);p=d/'history';a=app(p,True)
        try:
            for i in range(1,18):
                assert a.act('advance',i)['status']=='PENDING_CONFIRM'
                assert (a.l.s/name(i)).read_bytes()==units[i-1]
                assert (a.l.o/name(i)).read_bytes()==sides[i-1]
                if i==1:
                    a.close()
                    for cut in ('before','after'):records.append(probe(p,d/('unit-'+cut),'confirmUnit',i,cut))
                    a=app(p)
                a.act('confirmUnit',i)
                if i==1:
                    a.close()
                    for cut in ('before','after'):records.append(probe(p,d/('obs-'+cut),'observe',i,cut))
                    a=app(p)
                a.act('observe',i)
            a.act('packSegment',17);a.close()
            for cut in ('before','after'):records.append(probe(p,d/('archive-'+cut),'confirmArchive',17,cut))
            a=app(p);a.act('confirmArchive',17);a.act('reclaim',17)
            assert a.l.history()==units[:17]
        finally:a.close()
        # Real worker termination after computation but before publication.
        p=d/'worker-cut';a=app(p,True)
        try:
            a.act('configure');original=a.response
            def cut_response():
                result=original()
                if result.get('token') is not None:
                    os.kill(a.proc.pid,signal.SIGKILL);a.proc.wait()
                    raise OSError('injected worker loss after compute before publish')
                return result
            a.response=cut_response
            try:a.act('advance',1)
            except OSError as e:assert 'injected worker loss' in str(e)
            else:raise AssertionError('expected worker loss')
            assert read_state(p)==(0,0,0) and a.stage.exists()
            assert not list(a.l.s.glob('*.unit')) and not list(a.l.o.glob('*.unit'))
            assert a.l.one('select count(*) from issued')==(0,)
        finally:a.close()
        a=app(p)
        try:
            assert a.act('recover')['status']=='PRESERVED_STAGE'
            try:a.act('advance',1)
            except ValueError as e:assert 'PRESERVED_STAGE' in str(e)
            else:raise AssertionError('residue bypass')
        finally:a.close()
    result=dict(input='e9c0e56fb24746319a9e617f6c699c9d22258244',role='A_MANAGER_SUPPLEMENT_NOT_D',scope='M1_SYNTHETIC_ONLY',new_natural_units=0,primary_prefix_units=17,worker_cut_computed_units=1,transactions=records,worker_cut=dict(authority=[0,0,0],issued=0,spool=0,observations=0,recovery='PRESERVED_STAGE',advance='REJECT'),prefix_units_equal=17,prefix_observations_equal=17)
    print(json.dumps(result,indent=2))
if __name__=='__main__':main()
