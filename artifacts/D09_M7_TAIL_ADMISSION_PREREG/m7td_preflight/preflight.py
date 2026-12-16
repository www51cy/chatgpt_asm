import sys, json, resource, hashlib, shutil, tempfile, os
from pathlib import Path
root,source,evidence=map(lambda x:Path(x).resolve(),sys.argv[1:])
H=lambda b:hashlib.sha256(b).hexdigest()
def inv(p): return {str(f.relative_to(p)):H(f.read_bytes()) for f in p.rglob('*') if f.is_file()}
idx=json.loads((evidence/'inventory.json').read_bytes());assert inv(source)==idx['files']
assert sorted(str(q.relative_to(source)) for q in source.rglob('*') if q.is_dir())==idx['dirs']
resource.setrlimit(resource.RLIMIT_NOFILE,(512,resource.getrlimit(resource.RLIMIT_NOFILE)[1]))
sys.path.insert(0,str(root/'m7tc'));import closure as c
sys.path.insert(0,str(root/'m5/design'));m,base,_,_=c.configure(root/'m5',allow_advance=False);m.reset()
class ReadOnly(base):
    def act(self,op,i=0,cut=None):
        assert (op,i,cut)==('recover',0,None),'read-only recovery only';return super().act(op,i,cut)
    def inspect(self,go=False):
        assert not go,'no advance';return super().inspect(False)
    def publish(self,*args,**kw):raise ValueError('no publication')
with tempfile.TemporaryDirectory(prefix='m7td_worker_preflight_') as tmp:
    w=Path(tmp)/'copy';shutil.copytree(source,w);assert inv(w)==idx['files'];a=ReadOnly(w/'integrated')
    try:
        try:a.act('recover')
        except ValueError as e:
            assert str(e)=='PRESERVED_ACTIVE_RESIDUE',str(e);old_error=str(e)
        else:raise AssertionError('active residue accepted')
        old=list(a.w.glob('m3-active-*'));assert len(old)==1 and old[0].is_dir() and not old[0].is_symlink() and not list(old[0].iterdir());old_name=old[0].name
        old[0].rename(a.w/('preserved-'+old_name));c.t.p.syncdir(a.w)
        r=a.act('recover');assert r['status']=='OBSERVATION_INCOMPLETE';assert tuple(r['token'][k] for k in ('u','a','v'))==(2227,2210,4583)
        assert a.l.history()==[(w/'plain'/m.name(i)).read_bytes() for i in range(1,2228)]
        assert not a._obs_complete();assert not any(x['kind']=='advance' for x in m.WORKER_CALLS)
        result=dict(status='READ_ONLY_WORKER_CONFIRMED_INCOMPLETE',old_residue_rejection=old_error,quarantined=old_name,token=r['token'],head=a.worker_head,leases=len(a.seals),history_rows=2227,observations_confirmed=2226,worker_calls={k:sum(x['kind']==k for x in m.WORKER_CALLS) for k in sorted({x['kind'] for x in m.WORKER_CALLS})},new_advances=0,new_authority_transactions=0)
    finally:a.close()
    assert inv(w)==idx['files'];assert inv(source)==idx['files'];result['source_and_copy_file_hashes_match']=2325
print(json.dumps(result,sort_keys=True,indent=2))
