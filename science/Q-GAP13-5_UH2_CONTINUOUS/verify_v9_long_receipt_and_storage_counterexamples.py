"""Zero-native bounded counterexamples: terminal receipt cap and production
Git initialization scratch accounting. All claims/refs are disposable local
fixtures; actual repository endpoint is never contacted.
"""
import hashlib,json,os,subprocess,sys,tempfile
from pathlib import Path
from unittest.mock import patch
import uh2_origin200_long_runner as r
import uh2_i08_segment_publication as pub
EXPECTED='8690d8eccff3224e7f186d941465408eb4e356eca71abaedb9f68504ea0d33a5'
assert r.sha(Path(r.__file__).read_bytes())==EXPECTED
assert not os.path.lexists(r.GLOBAL_CLAIM_PATH)
def guard(frame,event,arg):
    if event=='call' and '/u1r/' in frame.f_code.co_filename.replace('\\','/'):
        n=frame.f_code.co_name
        if n.startswith(('step','advance','evolve','_evolve','prepare','_prepare')) or n in ('_successor','physical','_physical','step_law','_input_one','input_one','age_one','gate_one','widened','_decoded_expression','_formation_permit','shared_prepare'):
            print('FORBIDDEN',n,file=sys.stderr,flush=True);os._exit(97)
def git(cwd,*args):
    return subprocess.check_output(['git','-C',str(cwd),*args],stderr=subprocess.PIPE,text=True).strip()
def main():
    sys.setprofile(guard);os.environ['GIT_ALLOW_PROTOCOL']='file'
    n=(r.BUDGET+r.SEGMENT_SIZE-1)//r.SEGMENT_SIZE
    # Only four mandatory hash fields per segment. This is a strict subset
    # of the actual Publisher.receipts entries, NOT synthetic native evidence.
    minimal=[dict(head='a'*64,manifest_sha256='b'*64,staged='c'*40,published='d'*40) for _ in range(n)]
    def payload(m):return r.canon(dict(state='FAILED',publication_receipts=minimal[:m]))+b'\n'
    first=next(i for i in range(1,n+1) if len(payload(i))>r.RECEIPT_CAP)
    with tempfile.TemporaryDirectory(prefix='v9_receipt_storage_probe_',dir=r.ROOT) as td:
        w=Path(td);paths=[w/'result.json',w/'failure.json',w/'fallback.json']
        with patch.object(r,'receipt_paths',return_value=paths):
            try:r.persist_failure_receipt(paths[0],dict(state='FAILED',publication_receipts=minimal),r.RunStorage())
            except RuntimeError as e:
                err=str(e);assert 'failure receipt exceeds cap' in err
            else:raise AssertionError('oversized terminal fallback accepted')
        assert not any(p.exists() for p in paths)
        p1=dict(segments=n,mandatory_hash_value_chars_per_segment=208,minimal_failure_bytes=len(payload(n)),
                mandatory_hash_chars_only=n*208,receipt_cap=r.RECEIPT_CAP,first_minimal_receipt_over_cap_segments=first,
                first_minimal_receipt_over_cap_ticks=first*r.SEGMENT_SIZE,prior_minimal_bytes=len(payload(first-1)),
                first_over_cap_bytes=len(payload(first)),all_three_refused_before_write=not any(p.exists() for p in paths),error=err.replace(str(w),'<fixture>'))
        # Small artificial budget, real local Git filesystem. The production
        # constructor's permitted URL is redirected exclusively to the
        # disposable bare repository at git remote-add; network prohibited.
        bare=w/'bare.git';bare.mkdir();git(bare,'init','--bare','-q')
        for k,v in [('uploadpack.allowFilter','true'),('uploadpack.allowAnySHA1InWant','true')]:git(bare,'config',k,v)
        limit=128*1024;ledger=r.RunStorage(limit=limit,receipt_reserve=1024)
        p=pub.Publisher(r.PUBLICATION_URL,'run/uh2-origin200-fixture-budget',None,w/'scratch',ledger,r.ROOT_SHA,r.SEGMENT_SIZE,'fixture-budget',allow_production=True,initial_state_head='a'*64)
        original=p.git;calls=[]
        def local_git(*args,cwd=None,env=None):
            a=list(args);calls.append(a[0])
            if a[:4]==['remote','add','origin',r.PUBLICATION_URL]:a[3]=bare.as_uri()
            return original(*a,cwd=cwd,env=env)
        p.git=local_git
        before=ledger.snapshot()
        try:p.initialize()
        except RuntimeError as e:msg=str(e);assert 'publication storage cap after operation' in msg
        else:raise AssertionError('tight initialization did not exceed cap; choose sharper fixture')
        after=ledger.snapshot()
        tip=git(bare,'rev-parse','refs/heads/run/uh2-origin200-fixture-budget')
        state=json.loads(git(bare,'show',tip+':data/STATE.json'))
        assert state['phase']=='UNARMED' and max(after['logical_bytes'],after['allocated_bytes'])>limit and p.failed and not p.initialized
        p2=dict(storage_bound=limit,receipt_reserve=1024,before=before,after=after,actual_git_commands=calls,
                local_only_ref_created_before_cap_rejection=True,remote_phase=state['phase'],local_fixture_ref=tip,
                failed=p.failed,initialized=p.initialized,error=msg,real_remote_contact=False)
    assert not os.path.lexists(r.GLOBAL_CLAIM_PATH)
    sys.setprofile(None)
    print(json.dumps(dict(schema='UH2_V9_A_ZERO_NATIVE_BLOCKERS_1',runner_sha256=EXPECTED,native_calls=0,real_global_claim_created=False,real_production_ref_created=False,receipt=p1,git_initialization=p2),sort_keys=True,indent=2))
if __name__=='__main__':main()
