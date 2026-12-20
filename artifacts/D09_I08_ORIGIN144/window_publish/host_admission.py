"""A actual execution-volume preflight. No advance(), fixture run or natural authorization."""
import sys,os,shutil,time,json,subprocess,tempfile,hashlib,platform,base64
from pathlib import Path
if not __debug__ or 'D09_NATURAL_AUTHORIZATION' in os.environ:raise RuntimeError('invalid environment')
import publish as p
w=p.w;n=w.n
def free(path):return shutil.disk_usage(path).free
def mount(path):
    path=str(path.resolve());rows=[]
    for line in Path('/proc/self/mountinfo').read_text().splitlines():
        pre,post=line.split(' - ',1);parts=pre.split()
        dst=parts[4].replace('\\040',' ')
        if path==dst or path.startswith(dst.rstrip('/')+'/'):
            rows.append((len(dst),dst,post.split()[:2]))
    _,target,fs=max(rows)
    return dict(mount=target,filesystem=fs[0],device=fs[1])
def syncdir(p):
    fd=os.open(p,os.O_RDONLY|os.O_DIRECTORY)
    try:os.fsync(fd)
    finally:os.close(fd)
def hashfiles(d):
    return {str(x.relative_to(d)):w.sha(x) for x in sorted(d.rglob('*')) if x.is_file()}
def main(source):
    root=w.ROOT;authority=root/'i08-local-authority-v2'
    assert not authority.exists()
    source=Path(source).resolve()
    start=time.monotonic()
    freeze,freeze_sha=n.check_freeze_manifest()
    ns,patch=n.load_derived_ledger()
    actual=dict(root=str(root),mount=mount(root),python=platform.python_version(),
      node=subprocess.check_output(['node','-v'],text=True).strip(),freeBytesBefore=free(root),
      freeInodes=os.statvfs(root).f_favail,memoryAvailable=int(next(x.split()[1] for x in open('/proc/meminfo') if x.startswith('MemAvailable:')))*1024,
      freezeSHA=freeze_sha,derived=patch,windowIdentity=w.identity(),adapterSHA=w.sha(Path(p.__file__)),
      naturalUnits=0,fixtureUnits=0,continuousWindowVerified=False,
      originAuthorityCreated=False,source=str(source),storageModelBytes=4377062208)
    with tempfile.TemporaryDirectory(prefix='i08-host-zero-',dir=root) as tmp:
        d=Path(tmp);assert d.stat().st_dev==root.stat().st_dev
        # Reserve blocks only, not a workload/throughput simulation.
        reserve=d/'reserve.test';goal=6000000000;before=free(d);t=time.monotonic()
        try:
            with reserve.open('xb') as f:
                os.posix_fallocate(f.fileno(),0,goal);f.flush();os.fsync(f.fileno())
                s=os.fstat(f.fileno());allocated=s.st_blocks*512
                assert s.st_size==goal and allocated>=goal
                syncdir(d)
                actual['reservation']=dict(requestedBytes=goal,allocatedBytes=allocated,
                   freeBefore=before,freeDuring=free(d),seconds=time.monotonic()-t,passed=True)
        except (OSError,AssertionError) as e:
            actual['reservation']=dict(requestedBytes=goal,passed=False,error=str(e))
        finally:
            if reserve.exists():reserve.unlink()
            syncdir(d)
            actual['reservation']['freeAfterRelease']=free(d)
        # No machine unit is executed. Only the original root is created and reopened.
        q=d/'origin';q.mkdir();results=[]
        for create in (True,False):
            t=time.monotonic()
            run=ns['Run'](q,'origin',create)
            try:
                assert run.index==0 and run.root==json.loads((n.LONG/'origin.json').read_bytes())
                assert run.root['digest']==n.ROOT_DIGEST and run.root['identity']==n.IDENTITY
                result=w.checkpoint(run);assert result['token']['u']==result['token']['a']==result['token']['v']==0
                image=base64.b64decode(run.prior['image'],validate=True)
                results.append(dict(create=create,state=result,bytes=len(image),mro=[c.__name__ for c in type(run).__mro__],seconds=time.monotonic()-t))
            finally:run.close()
        assert results[0]['state']==results[1]['state']
        actual['origin']=results
        # Reuse historical terminal dataset; no Run.advance. Real independent same-volume copy.
        expected=hashfiles(source);assert expected
        dest=d/'backup';t=time.monotonic();shutil.copytree(source,dest)
        for f in dest.rglob('*'):
            if f.is_file():
                with f.open('rb') as fp:os.fsync(fp.fileno())
        for f in sorted((f for f in dest.rglob('*') if f.is_dir()),key=lambda x:len(x.parts),reverse=True):syncdir(f)
        syncdir(dest);syncdir(d)
        assert hashfiles(dest)==expected and hashfiles(source)==expected
        actual['historicalCopy']=dict(files=len(expected),bytes=sum(f.stat().st_size for f in dest.rglob('*') if f.is_file()),inventory=w.inventory(dest),seconds=time.monotonic()-t,sameVolume=dest.stat().st_dev==root.stat().st_dev)
        # Gate rejection must happen before the fixed authority directory can exist.
        cmd=[sys.executable,'-B',str(w.HERE/'window.py'),'origin',str(d/'missing_auth.json'),'NEW']
        t=time.monotonic();proc=subprocess.run(cmd,capture_output=True,text=True,timeout=30)
        assert proc.returncode and not authority.exists() and 'authorization file missing' in proc.stderr
        actual['missingAuthorizationReject']=dict(status=proc.returncode,stderr=proc.stderr.splitlines()[-1],seconds=time.monotonic()-t)
    assert not authority.exists() and 'D09_NATURAL_AUTHORIZATION' not in os.environ
    actual['freeBytesAfter']=free(root);actual['seconds']=time.monotonic()-start
    return actual
if __name__=='__main__':print(json.dumps(main(sys.argv[1]),indent=2,sort_keys=True))
