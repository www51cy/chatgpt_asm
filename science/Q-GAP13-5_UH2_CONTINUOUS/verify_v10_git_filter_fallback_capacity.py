"""Zero-native transport counterexample: a real Git endpoint that declines
blob filtering fetches a legal-size historical object set into reserved
scratch. This fixture is not a natural run or the designated GitHub endpoint.
"""
import hashlib,json,os,random,subprocess,sys,tempfile
from pathlib import Path
from unittest.mock import patch
import uh2_origin200_long_runner as r
import uh2_i08_segment_publication as pub
os.environ['GIT_ALLOW_PROTOCOL']='file'
assert r.sha(Path(r.__file__).read_bytes())=='3a0f88728029f586e3c227aa625ab45b9b2f2b6c6ef3f3fa9d9019b7bcef7aa3'
assert not os.path.lexists(r.GLOBAL_CLAIM_PATH)
def guard(frame,event,arg):
    if event=='call' and '/u1r/' in frame.f_code.co_filename.replace('\\','/'):
        n=frame.f_code.co_name
        if n.startswith(('step','advance','evolve','_evolve','prepare','_prepare')) or n in ('_successor','physical','_physical','step_law','_input_one','input_one','age_one','gate_one','widened','_decoded_expression','_formation_permit','shared_prepare'):
            print('FORBIDDEN',n,file=sys.stderr,flush=True);os._exit(97)
def git(cwd,*args):
    p=subprocess.run(['git','-c','gc.auto=0','-c','maintenance.auto=false','-C',str(cwd),*args],capture_output=True,text=True,timeout=180)
    if p.returncode:raise RuntimeError(str(args[0])+': '+p.stderr[:500])
    return p.stdout.strip()
def main():
    sys.setprofile(guard)
    with tempfile.TemporaryDirectory(prefix='v10_filter_fallback_',dir=r.ROOT) as td:
        w=Path(td);bare=w/'bare.git';bare.mkdir();git(bare,'init','--bare','-q');git(bare,'config','uploadpack.allowFilter','false')
        seed=w/'seed';seed.mkdir();git(seed,'init','-q');git(seed,'config','user.name','isolated fixture');git(seed,'config','user.email','fixture@invalid')
        # Incompressible historical bytes, divided into actual I08-sized objects.
        # 16 history segments, 16 chunks of 512 KiB each (< per-segment raw cap).
        rng=random.Random(20261228);nsegments=16;chunks_per=16;chunk_size=512*1024
        for n in range(1,nsegments+1):
            d=seed/'data'/f'segment_{n:05d}'/'objects';d.mkdir(parents=True)
            for _ in range(chunks_per):
                b=rng.randbytes(chunk_size);(d/hashlib.sha256(b).hexdigest()).write_bytes(b)
        state=dict(schema=pub.SCHEMA,run_id='v10-filter-fixture',root=r.ROOT_SHA,phase='PUBLISHED',seq=nsegments,count=nsegments*r.SEGMENT_SIZE,head='a'*64)
        (seed/pub.STATE).write_bytes(r.canon(state))
        git(seed,'add','.');git(seed,'commit','-qm','synthetic historical transport objects')
        head=git(seed,'rev-parse','HEAD');branch='test/uh2-i08-v10-filter-fallback';git(seed,'remote','add','origin',bare.as_uri());git(seed,'push','origin','HEAD:refs/heads/'+branch)
        # Actual frozen segment size; 120 MiB artificial local limit and 1 MiB receipt reserve.
        limit=120<<20;ledger=r.RunStorage(limit=limit,receipt_reserve=1<<20)
        p=pub.Publisher(bare.as_uri(),branch,head,w/'scratch',ledger,r.ROOT_SHA,r.SEGMENT_SIZE,state['run_id'])
        before=ledger.snapshot();reserve=pub.git_segment_reserve(r.SEGMENT_SIZE)
        tok=p.begin_git_phase('filter_fallback',reserve);reserved=ledger.snapshot()
        assert reserved['effective_allocated_bytes']<=limit-ledger.receipt_reserve
        try:p.fresh(p.work/'cold',head,f'segment_{nsegments+1:05d}')
        except RuntimeError as e:err=str(e);assert 'publication storage cap after operation' in err
        else:raise AssertionError('failed to trigger actual Git overrun')
        try:p.end_git_phase(tok,'filter_fallback',ok=False)
        except RuntimeError as exc:posterror=str(exc)
        else:posterror=None
        after=ledger.snapshot()
        assert max(after['logical_bytes'],after['allocated_bytes'])>limit
        packs=[q for q in (p.work/'cold'/'.git/objects/pack').glob('*.pack')]
        pack_bytes=sum(q.stat().st_size for q in packs)
        targets=[w/'result',w/'fallback',w/'host_fixture_fallback']
        with patch.object(r,'receipt_paths',return_value=targets):
            try:r.persist_failure_receipt(targets[0],dict(state='FAILED',message='fixture filter fallback',storage=after),ledger)
            except RuntimeError as e:receipt_error=str(e).replace(str(w),'<fixture>')
            else:raise AssertionError('receipt written despite full storage ledger')
        assert not any(q.exists() for q in targets)
        assert git(bare,'rev-parse','refs/heads/'+branch)==head
        out=dict(schema='UH2_V10_GIT_FILTER_FALLBACK_COUNTEREXAMPLE_1',reviewed_commit='dfdae2fefff199d0c9edbaff424853b58e792a4c',native_calls=0,real_global_claim_created=False,real_remote_contact=False,production_ref_created=False,
            scope='local file:// disposable Git bare, synthetic historical transport chunks; no real machine events',server_uploadpack_allowFilter=False,
            historical_segments=nsegments,chunks_per_segment=chunks_per,chunk_bytes=chunk_size,history_bytes=nsegments*chunks_per*chunk_size,
            cap=limit,receipt_reserve=ledger.receipt_reserve,declared_git_reserve=reserve,before=before,reserved=reserved,after=after,
            actual_pack_bytes=pack_bytes,ref_unchanged=True,fetch_overrun_error=err,post_reconcile_error=posterror,
            failure_receipt_all_paths_refused=True,receipt_error=receipt_error)
    assert not os.path.lexists(r.GLOBAL_CLAIM_PATH)
    sys.setprofile(None);print(json.dumps(out,sort_keys=True,indent=2))
if __name__=='__main__':main()
