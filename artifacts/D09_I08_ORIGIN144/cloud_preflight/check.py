"""One hosted zero-step measurement. No authorization, no advance."""
import hashlib,json,os,platform,shutil,subprocess,sys,tempfile,time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[3]
WP=ROOT/'artifacts/D09_I08_ORIGIN144/window_publish'
sys.path.insert(0,str(WP))
import publish as p,host_admission as host
def sha(b):return hashlib.sha256(b).hexdigest()
def read(path):return path.read_bytes()
def main():
    assert os.environ.get('GITHUB_ACTIONS')=='true'
    assert os.environ.get('GITHUB_REF')=='refs/heads/i08-cloud-host-preflight-20261220'
    assert 'D09_NATURAL_AUTHORIZATION' not in os.environ
    current=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip()
    assert current==os.environ['GITHUB_SHA']
    assert subprocess.check_output(['git','rev-parse','HEAD^'],text=True).strip()=='36c1268006f825d420ea7443630f1f85a7cf096f'
    assert not (ROOT/'i08-local-authority-v2').exists()
    check=p.n.check();assert check['naturalUnits']==0
    ptr=json.loads(read(WP/'LATEST.json'))
    assert ptr['unit']==4352 and ptr['manifestSHA']=='b06001ee46b7a8bcbf394405db007d864fde81664b15e53c4a137acb0f538135'
    raw=read(ROOT/ptr['manifestPath']);assert sha(raw)==ptr['manifestSHA']
    prior=ROOT/ptr['previousManifestPath'];assert sha(read(prior))==ptr['previous']
    started=time.monotonic()
    with tempfile.TemporaryDirectory(prefix='i08-cloud-zero-',dir=ROOT) as tmp:
        work=Path(tmp);src=work/'source';src.mkdir();(src/'objects').mkdir()
        (src/'manifest.json').write_bytes(raw)
        for h,path in ptr['objects'].items():
            b=read(ROOT/path);assert sha(b)==h
            (src/'objects'/h).write_bytes(b)
        # Read-only reconstruction of prior published synthetic trajectory.
        t=time.monotonic()
        restored=work/'restored'
        proof=p.restore(src,restored,ptr['manifestSHA'],ptr['manifestSHA'],prior,ptr['previous'],'fixture')
        assert proof['units']==4352
        cold=dict(files=len(json.loads(raw)['files']),objects=len(ptr['objects']),seconds=time.monotonic()-t,rawSHA=proof['rawSHA'])
        measured=host.main(restored)
        # 120s same-volume real file I/O, no machine computation.
        t=time.monotonic();last=t;count=0;nb=0
        buf=os.urandom(32*1024*1024);digest=sha(buf);sample=work/'io.bin'
        while time.monotonic()-t<120:
            with sample.open('wb') as f:f.write(buf);f.flush();os.fsync(f.fileno())
            assert sha(read(sample))==digest
            count+=1;nb+=len(buf)
            if time.monotonic()-last>=20:
                print('verified I/O heartbeat',count,flush=True);last=time.monotonic()
            time.sleep(2)
        soak=dict(seconds=time.monotonic()-t,verifiedIterations=count,bytesWrittenAndVerified=nb)
    assert not (ROOT/'i08-local-authority-v2').exists() and 'D09_NATURAL_AUTHORIZATION' not in os.environ
    report=dict(schema='I08-cloud-host-zero-preflight-v1',runID=os.environ['GITHUB_RUN_ID'],commit=current,job=os.environ['GITHUB_JOB'],runnerOS=os.environ.get('RUNNER_OS'),platform=platform.platform(),check=check,host=measured,cold=cold,io=soak,elapsed=time.monotonic()-started,naturalUnits=0,fixtureUnits=0,execution='NOT_AUTHORIZED',declaredJobTimeoutMinutes=30)
    out=Path(sys.argv[1]);out.write_text(json.dumps(report,indent=2,sort_keys=True)+'\n')
    print('host zero preflight',sha(out.read_bytes()),flush=True)
    assert measured['reservation']['passed']
if __name__=='__main__':main()
