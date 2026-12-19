import os,sys,resource,json,subprocess,shutil,time,fcntl
from pathlib import Path
from measure import files,batch,H,check
from prefix import build
root=Path('trial2240').resolve()
src=Path('source').resolve()
db='authority/ledger.db'
obs='writer/obs/000000002240.unit'
cases=['V2a','Pa','Pb','V2b','before','after','missing','wrong']
def save(p,v):p.write_text(json.dumps(v,sort_keys=True,indent=1))
def child(case,phase):
    check(case in cases and phase in ['first','reopen'],'case')
    home=root/case/'integrated'
    check(home.resolve()==home and home.is_dir() and not os.path.samefile(home/db,src/db),'copy')
    resource.setrlimit(resource.RLIMIT_NOFILE,(512,resource.getrlimit(resource.RLIMIT_NOFILE)[1]))
    dep=Path('deps').resolve()
    sys.path[:0]=[str(dep/'m5/design'),str(dep/'m7tc')]
    import closure as c
    m,base,*_=c.configure(dep/'m5',True)
    v=batch.build_for_resident(m,base)
    class Probe(base):
        _obs_complete=v if case.startswith('V2') else build(v)
        def act(self,op,i=0,cut=None):
            check((op,i,cut)==('recover',0,None) or (op=='observe' and i==2240 and cut in (None,'before','after')),'op')
            return super().act(op,i,cut)
        def inspect(self,go=False):
            check(not go,'go')
            return super().inspect(False)
        def publish(self,*a,**kw):raise ValueError('publish forbidden')
    c.check(m,Probe);m.reset()
    a=Probe(home)
    def log(**kw):
        print(json.dumps(dict(**kw,state=a.l.state(),head=a.worker_head,changes=a.l.db.total_changes,
            workers=len(m.WORKER_CALLS),advances=sum(x['kind']=='advance' for x in m.WORKER_CALLS),
            auths=len(m.FULL_AUTHS),sealed=len(a.obs_sealed))),flush=True)
        os.fsync(1)
    def call(label,op,i=0,cut=None):
        cnt=0
        old=os.pread
        def read(*args):
            nonlocal cnt
            cnt+=1
            return old(*args)
        os.pread=read
        t=time.perf_counter_ns()
        try:r=a.act(op,i,cut)
        except Exception as e:
            log(label=label,error=[type(e).__name__,str(e)],reads=cnt)
            if case not in ('missing','wrong'):raise
            return False
        finally:os.pread=old
        log(label=label,result=r,ns=time.perf_counter_ns()-t,reads=cnt)
        return True
    try:
        if not call('cold','recover'):return
        cut=case if case in ('before','after') and phase=='first' else None
        if cut:log(label='armed',cut=cut)
        if call('observe','observe',2240,cut):call('retry','observe',2240)
    finally:a.close()
def parent():
    root.mkdir()
    inv=files(src)
    check(inv[db]=='eac170968250cd1f63e721b80dc5235000493d26e00441e94e673ebfe216dd53' and inv[obs]=='8bf75c6a25339009afcf5309077099d708e60e9a8ad581011c9a742b750bc1ec','source')
    save(root/'original.json',inv)
    for case in cases:
        d=root/case;home=d/'integrated'
        shutil.copytree(src,home)
        p=home/obs
        if case=='missing':p.unlink()
        if case=='wrong':
            b=bytearray(p.read_bytes());b[-1]^=1;p.write_bytes(b)
        save(d/'start.json',files(home))
        for phase in ('first','reopen'):
            with (d/(phase+'.jsonl')).open('xb') as f:
                rc=subprocess.run([sys.executable,'-B',__file__,case,phase],stdout=f).returncode
            print(case,phase,rc,flush=True)
            save(d/(phase+'.rc'),rc)
            if phase=='reopen' or case not in ('before','after'):
                check(rc==0,'driver');break
            check(rc==-9,'cut')
            with (home/'authority/lock').open('rb') as lock:
                fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
                save(d/'crash.json',files(home))
                for p in (home/'authority').glob('ledger.db*'):shutil.copyfile(p,d/p.name)
                w=home/'writer'; stages=list(w.glob('m3-active-*'))
                check(len(stages)==1 and stages[0].is_dir() and not any(stages[0].iterdir()),'stage')
                save(d/'stage.json',dict(name=stages[0].name,entries=[]))
                stages[0].rename(w/('preserved-'+stages[0].name))
                fd=os.open(w,os.O_DIRECTORY);os.fsync(fd);os.close(fd)
        end=files(home);save(d/'end.json',end)
        check(files(src)==inv and {**end,db:inv[db]}==json.loads((d/'start.json').read_text()),'originals')
    save(root/'final.json',files(src))
if __name__=='__main__':
    if len(sys.argv)==1:parent()
    else:child(*sys.argv[1:])
