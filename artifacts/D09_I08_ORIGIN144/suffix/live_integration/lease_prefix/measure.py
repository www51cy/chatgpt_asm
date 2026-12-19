"""Zero-advance original resident measurement. One independent process per arm."""
from pathlib import Path
import sys,os,shutil,json,time,tempfile,resource,hashlib,statistics
from restore import H,check
import live_obs_batch as batch
def files(d):
    return {str(p.relative_to(d)):H(p.read_bytes()) for p in d.rglob('*') if p.is_file()}
def main(dep,source,arm):
    resource.setrlimit(resource.RLIMIT_NOFILE,(512,resource.getrlimit(resource.RLIMIT_NOFILE)[1]))
    sys.path[:0]=[str(dep/'m5/design'),str(dep/'m7tc')]
    import closure as c
    m,base,*_=c.configure(dep/'m5',False)
    original=batch.build_for_resident(m,base)
    method=original
    if arm=='prefix':
        from prefix import build
        method=build(original)
    else:check(arm=='V2','arm')
    cls=type('TestTail',(base,),{'_obs_complete':method})
    c.check(m,cls);m.reset()
    inv=files(source)
    def sample(fn):
        calls=size=0
        old=os.pread
        def pread(*args):
            nonlocal calls,size
            b=old(*args);calls+=1;size+=len(b);return b
        os.pread=pread
        start=time.perf_counter_ns()
        try:value=fn()
        finally:os.pread=old
        return value,dict(ns=time.perf_counter_ns()-start,pread_calls=calls,pread_bytes=size)
    metrics={}
    with tempfile.TemporaryDirectory(dir=source.parent) as tmp:
        home=Path(tmp)/'integrated';shutil.copytree(source,home)
        a=cls(home)
        try:
            rec,metrics['cold']=sample(lambda:a.act('recover'))
            print('cold',rec,metrics['cold'],file=sys.stderr)
            state=a.l.state();head=a.worker_head
            check(rec==dict(token=state,status='OBSERVATION_INCOMPLETE') and (state['u'],state['a'],state['v'])==(2240,2227,4610),'recovery')
            check(head['index']==2240 and head['digest']==state['unit'],'head')
            metrics['inspect']=[]
            for i in range(3):
                val,t=sample(a.inspect);check(val=='OBSERVATION_INCOMPLETE','inspect');metrics['inspect'].append(t)
            receipt,metrics['receipt']=sample(lambda:a.act('receipt',2240))
            check(receipt['token']==state and receipt['status']==val and receipt['digest']==head['digest'],'receipt')
            check(len(m.WORKER_CALLS)==134 and len(m.FULL_AUTHS)==1 and not any(w['kind']=='advance' for w in m.WORKER_CALLS),'worker')
            check(len(a.snap_obs)==len(a.obs_sealed)==2239 and len(a.seals)==77,'seals')
            check(state==a.l.state() and head==a.worker_head,'end')
            result=dict(arm=arm,state=state,head=head,receipt=receipt,auths=len(m.FULL_AUTHS),worker_calls=len(m.WORKER_CALLS),
                seals=len(a.seals),observed=len(a.obs_sealed),mro=[k.__name__ for k in cls.__mro__],metrics=metrics)
        finally:a.close()
        check(files(home)==files(source)==inv,'noninterference')
    print(json.dumps(result,sort_keys=True,indent=2))
if __name__=='__main__':main(Path(sys.argv[1]).resolve(),Path(sys.argv[2]).resolve(),sys.argv[3])
