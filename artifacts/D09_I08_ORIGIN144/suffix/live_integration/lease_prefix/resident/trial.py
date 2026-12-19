from pathlib import Path
import os,sys,resource,tempfile,time,shutil,sqlite3,fcntl,json,hashlib,subprocess
from measure import files,batch,check
from prefix import build
from resident import Window
dep=Path('deps').resolve()
sys.path[:0]=[str(dep/'m5/design'),str(dep/'m7tc')]
import closure as c
resource.setrlimit(resource.RLIMIT_NOFILE,(512,resource.getrlimit(resource.RLIMIT_NOFILE)[1]))
m,b,*_=c.configure(dep/'m5',False)
class ReadOnly(b):
    _obs_complete=build(batch.build_for_resident(m,b))
    def act(self,op,i=0,cut=None):
        check(op in ('recover','receipt') and cut is None,'scope')
        return super().act(op,i,cut)
c.check(m,ReadOnly)
def H(x):return hashlib.sha256(x).hexdigest()
def emit(**kw):
    print(json.dumps(dict(**kw,auths=len(m.FULL_AUTHS),calls=len(m.WORKER_CALLS),
          advances=sum(x['kind']=='advance' for x in m.WORKER_CALLS)),sort_keys=True),flush=True)
def compact(r):
    return [r['row']['index'],r['digest'],H(json.dumps(r['row'],sort_keys=True,separators=(',',':')).encode())]
def run(u,bad):
    src=Path(str(u)).resolve();inv=files(src);m.reset()
    with tempfile.TemporaryDirectory(dir=Path.cwd()) as tmp:
        d=Path(tmp)/'integrated';shutil.copytree(src,d)
        check(files(d)==inv,'copy')
        a=ReadOnly(d)
        try:
            t=time.perf_counter_ns();w=Window(a)
            emit(event='open',u=u,negative=bad,token=w.t,head=w.head,status=w.status,ns=time.perf_counter_ns()-t,
                inv=inv,mro=[x.__name__ for x in ReadOnly.__mro__],pid=w.proc.pid)
            if not bad:
                for start in range(2177,u+1,17):
                    t=time.perf_counter_ns();rs=w.read(start);ns=time.perf_counter_ns()-t
                    emit(event='batch',ns=ns,rows=list(map(compact,rs)),pid=a.proc.pid,token=a.l.state(),head=a.worker_head)
            else:
                package=d/'packs/group-08.pack';saved=Path(tmp)/'saved'
                db=d/'authority/ledger.db'
                def version(v):
                    q=sqlite3.connect(db)
                    try:q.execute('pragma user_version='+str(v));q.commit()
                    finally:q.close()
                def swap():
                    data=bytearray(package.read_bytes());data[-1]^=1
                    package.rename(saved);package.write_bytes(data)
                old=a.l.one('pragma user_version')[0]
                actions=[('lease',lambda:fcntl.fcntl(a.reader.cache[8][0],fcntl.F_SETLEASE,fcntl.F_UNLCK)),
                  ('worker',lambda:(a.proc.terminate(),a.proc.wait(timeout=5))),
                  ('version',lambda:version(old+1)),('restore',lambda:version(old)),('pack',swap)]
                for name,action in actions:
                    fired=[]
                    def trip():
                        action();fired.append(True)
                    try:w.read(2177,trip)
                    except ValueError as e:
                        check(fired==[True],'not injected')
                        emit(event='blocked',case=name,why=str(e),version=a.l.one('pragma data_version')[0],pid=w.proc.pid)
                    else:raise RuntimeError('released invalid batch')
                    if name=='pack':
                        try:
                            try:Window(a)
                            except Exception as e:emit(event='reject_pack',why=str(e),kind=type(e).__name__)
                            else:raise RuntimeError('accepted damaged pack')
                        finally:os.replace(saved,package)
                    w=Window(a)
                    emit(event='resume',case=name,rows=list(map(compact,w.read(2177))),token=w.t,head=w.head,pid=w.proc.pid)
            check(a.l.db.total_changes==0,'resident write')
        finally:a.close()
        end=files(d)
        check(files(src)==inv,'source')
        if bad:
            x=bytearray(db.read_bytes());y=(src/'authority/ledger.db').read_bytes()
            diff=[j for j,(v,z) in enumerate(zip(x,y)) if v!=z]
            ref=Path(tmp)/'reference.db';shutil.copyfile(src/'authority/ledger.db',ref)
            for val in [old+1,old]:
                con=sqlite3.connect(ref)
                con.execute('pragma user_version='+str(val));con.commit();con.close()
            emit(event='compare',version=sqlite3.sqlite_version,deltas=[[j,y[j],x[j]] for j in diff],control=H(ref.read_bytes()))
            check(x==ref.read_bytes() and set(diff)<=set(range(24,28))|set(range(92,100)),'sqlite header and matched control')
            check({**end,'authority/ledger.db':inv['authority/ledger.db']}==inv,'files')
        else:check(end==inv,'end')
        emit(event='end',end=end,source=files(src),dbdiff=diff if bad else [])
if __name__=='__main__':
    run(2448,True)
