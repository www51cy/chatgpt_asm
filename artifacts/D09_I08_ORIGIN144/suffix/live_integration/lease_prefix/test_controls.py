import tempfile,shutil,json,sys,resource,os,fcntl
from pathlib import Path
from measure import files,check,batch
from prefix import build
def run(dep,root):
    sys.path[:0]=[str(dep/'m5/design'),str(dep/'m7tc')]
    import closure as c
    resource.setrlimit(resource.RLIMIT_NOFILE,(512,resource.getrlimit(resource.RLIMIT_NOFILE)[1]))
    m,b,*_=c.configure(dep/'m5',False)
    v=batch.build_for_resident(m,b);results={}
    for u,status in [(2244,'READY'),(2448,'BUDGET_END'),(2240,'OBSERVATION_INCOMPLETE')]:
        src=root/('source' if u==2240 else str(u))
        orig=files(src);results[u]={}
        for arm,method in [('V2',v),('prefix',build(v))]:
            if u==2240 and arm=='V2':continue
            cls=type('TestTail',(b,),{'_obs_complete':method});m.reset();c.check(m,cls)
            with tempfile.TemporaryDirectory(dir=root) as td:
                d=Path(td)/'integrated';shutil.copytree(src,d)
                a=cls(d)
                try:
                    r=a.act('recover');t=r['token']
                    check(r['status']==status and t['u']==u and a.inspect()==status,'guard')
                    z=a.act('receipt',u)
                    check(z['token']==t and z['status']==status,'receipt')
                    check(not any(x['kind']=='advance' for x in m.WORKER_CALLS),'advance')
                    output=dict(state=t,head=a.worker_head,receipt=z,observed=len(a.obs_sealed),leases=len(a.seals),calls=len(m.WORKER_CALLS))
                    if u==2240:
                        bad=[]
                        def reject(why,fn):
                            try:fn()
                            except ValueError as e:check(str(e)==why,(why,str(e)));bad.append(why)
                            else:raise AssertionError(why)
                        for op in ('advance','confirmUnit','observe','packSegment'):
                            reject('NO_ADVANCE_AUTHORIZATION',lambda:a.act(op,2240))
                        for obj,key,x,why in [(a.snap_obs,1,'wrong','binding'),(a.snap_units,2177,'wrong','unit'),
                                (a.reader.groups,0,'wrong','descriptor')]:
                            old=obj[key];obj[key]=x
                            try:reject(why,a._obs_complete)
                            finally:obj[key]=old
                        a.db_version+=1
                        try:reject('authority changed',a._obs_complete)
                        finally:a.db_version-=1
                        for path in [a.reader.out/'group-00.pack',a.l.o/'000000002239.unit']:
                            saved=path.with_suffix('.saved');path.rename(saved)
                            try:
                                path.write_bytes(b'changed');reject('lease/path identity',a._obs_complete)
                            finally:os.replace(saved,path)
                        check(a.inspect()==status,'restored')
                        fcntl.fcntl(a.reader.cache[0][0],fcntl.F_SETLEASE,fcntl.F_UNLCK)
                        reject('lease/path identity',a._obs_complete)
                        check(a.inspect()==status and len(m.FULL_AUTHS)==2,'cold recovery')
                        output.update(rejections=bad,after_lease_loss_auths=len(m.FULL_AUTHS))
                    check(t==a.l.state() and output['head']==a.worker_head,'final')
                    results[u][arm]=output
                finally:a.close()
                check(files(d)==orig==files(src),'changed')
        if u!=2240:check(results[u]['V2']==results[u]['prefix'],'parity')
        print(u,'ok',file=sys.stderr)
    return results
if __name__=='__main__':print(json.dumps(run(Path('deps').resolve(),Path.cwd()),sort_keys=True,indent=2))
