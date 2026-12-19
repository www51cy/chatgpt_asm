"""Failure tests on a disposable copy of the completed same-history arm. No new machine units."""
import json,shutil,sys,tempfile,signal,os
from pathlib import Path
from benchmark import REF,H,name,worker_calls
from resident import Resident
from authority import put

def tests(base):
    with tempfile.TemporaryDirectory() as temp:
        root=Path(temp)/'copy';shutil.copytree(base/'integrated',root)
        app=Resident(root,'m1-cycle','M1synthetic')
        logs={}
        def recover(status='BUDGET_END'):
            r=app.act('recover');assert r['status']==status,r;return r
        def reject(fn,match=None):
            try:fn()
            except (ValueError,OSError,EOFError) as ex:
                if match:assert match in str(ex),str(ex)
                return str(ex)
            raise AssertionError('unexpected acceptance')
        try:
            initial=recover()['token'];assert initial['u']==initial['a']==68 and initial['v']==140
            before=len(worker_calls);pid=app.proc.pid;os.kill(pid,signal.SIGKILL);app.proc.wait()
            assert recover()['token']==initial and app.proc.pid!=pid
            new=worker_calls[before:];assert sum(x['starts'] for x in new)==1 and sum(x['rows'] for x in new)==68
            logs['worker_sigkill_reopen']={'reloaded':68,'same_token':True}
            p=app.w/'root';b=p.read_bytes();p.write_bytes(b+b' ')
            try:logs['root_tamper']=reject(recover,'wrong root')
            finally:p.write_bytes(b)
            assert recover()['token']==initial
            p=app.l.o/name(1);b=p.read_bytes();p.rename(root/'held')
            try:recover('OBSERVATION_INCOMPLETE');logs['missing_observation']='OBSERVATION_INCOMPLETE'
            finally:(root/'held').rename(p)
            p.write_bytes(b+b' ')
            try:recover('OBSERVATION_INCOMPLETE');logs['observation_tamper']='OBSERVATION_INCOMPLETE'
            finally:p.write_bytes(b)
            assert recover()['token']==initial
            p=next(iter(sorted(app.l.a.glob('*.gz'))));b=p.read_bytes();p.write_bytes(b[:-1])
            try:logs['archive_truncated']=reject(recover)
            finally:p.write_bytes(b)
            assert recover()['token']==initial
            app.stage.mkdir();(app.stage/'residual').write_bytes(b'partial')
            try:
                recover('PRESERVED_STAGE');assert app.inspect(True)=='PRESERVED_STAGE';logs['residual_stage']='PRESERVED_STAGE'
            finally:shutil.rmtree(app.stage)
            assert recover()['token']==initial
            app.hashes[0]='0'*64
            logs['cache_disagreement']=reject(recover,'cached prefix disagreement')
            assert app.proc is None and recover()['token']==initial
            # A real differing alternate body produces a durable authority conflict, not a new observation.
            p=app.w/'alternate'/name(1);put(p,(app.l.o/name(1)).read_bytes()+b' ')
            r=app.act('conflict',1);assert r['status']=='CONFLICT' and r['token']['v']==141 and r['token']['locked']
            assert recover('CONFLICT')['token']==r['token'] and app.inspect(True)=='CONFLICT'
            logs['conflict_lock']=reject(lambda:app.act('finish'),'incomplete')
            app.close();app=Resident(root,'m1-cycle','M1synthetic')
            assert recover('CONFLICT')['token']==r['token'];logs['conflict_persistent']=True
            assert app.l.state()['u']==68 and not list(app.l.s.glob('*.unit'))
        finally:app.close()
    res=dict(scope='same_history_completed_copy',additional_machine_units=0,tests=logs)
    (base/'faults.json').write_text(json.dumps(res,indent=2)+'\n');print(json.dumps(res))
if __name__=='__main__':tests(Path(sys.argv[1]).resolve())
