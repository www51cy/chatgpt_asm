"""M2 same-history benchmark; original M1 coordinator with external timing wrappers."""
import gzip, json, platform, shutil, subprocess, sys, time
from collections import defaultdict
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'multi'))
import controller as m1
import run as runner
from authority import H,J,name
ROOT=HERE.parents[2]
REF=ROOT/'artifacts/D09_MULTITICK'
counts=defaultdict(int); times=defaultdict(int); worker_calls=[]
now=time.perf_counter_ns

def timed(key,fn):
    def f(*a,**kw):
        t=now()
        try:return fn(*a,**kw)
        finally:times[key]+=now()-t;counts[key]+=1
    return f

class Baseline(m1.System):
    def __init__(self,*a,**kw):
        super().__init__(*a,**kw)
        for key in ('history','observation','confirm'):
            setattr(self.l,key,timed(key,getattr(self.l,key)))
    def authenticate(self,b):
        t=now()
        try:return super().authenticate(b)
        finally:times['authenticate']+=now()-t;counts['authenticate']+=1

def instrumented_worker(args,*a,**kw):
    if isinstance(args,list) and len(args)>1 and Path(args[1]).name=='worker.js':
        args=list(args);args[1]=HERE/'timed_worker.js'
        t=now();out=original_check_output(args,*a,**kw);wall=now()-t
        data=json.loads(out);worker_calls.append(dict(data['profile'],wall=wall,starts=1))
        return out
    return original_check_output(args,*a,**kw)
original_check_output=subprocess.check_output

def prepare(base):
    base.mkdir();(base/'plain').mkdir()
    shutil.copyfile(REF/'root.json',base/'root.json')
    for path in sorted(REF.glob('0*.jsonl.gz')):
        for b in gzip.decompress(path.read_bytes()).splitlines(True):
            (base/'plain'/name(json.loads(b)['index'])).write_bytes(b)
    (base/'plain.json').write_bytes(J(json.loads((REF/'measured.json').read_bytes())['plain']))
    assert len(list((base/'plain').glob('*.unit')))==68

def run(base,mode):
    assert __debug__
    prepare(base)
    if mode=='baseline':
        runner.System=Baseline
        subprocess.check_output=instrumented_worker
    else:
        from resident import Resident
        runner.System=Resident
    runner.main(base)
    p=dict(mode=mode,python=platform.python_version(),node=original_check_output(['node','-v']).decode().strip(),
           times_ns=dict(times),counts=dict(counts),workers=worker_calls)
    (base/'profile.json').write_text(json.dumps(p,indent=2)+'\n')

if __name__=='__main__':
    sys.modules['benchmark']=sys.modules[__name__]
    run(Path(sys.argv[2]).resolve(),sys.argv[1])
