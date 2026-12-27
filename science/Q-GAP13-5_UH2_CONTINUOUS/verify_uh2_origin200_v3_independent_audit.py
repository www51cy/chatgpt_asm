#!/usr/bin/env python3
"""Independent zero-native D audit of 4565eb4. Only synthetic fail callbacks
and authenticated archived JCC1b returns; never execute a machine transition."""
from pathlib import Path
import sys, json, gzip, tempfile, types, collections, contextlib, io
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
sys.path.insert(0,str(HERE))
import uh2_origin200_long_runner as r
from uh2_segment_archive import audit,raw,sha,canon,require
from u1r import unified_history_v2 as uh
forbidden=[];calls=collections.Counter()
def guard(frame,event,arg):
    if event!='call' or '/u1r/' not in frame.f_code.co_filename.replace('\\','/'):return
    n=frame.f_code.co_name
    if n.startswith(('step','advance','evolve','_evolve','prepare')) or n in ('_successor','physical','_physical'):
        forbidden.append(n);raise RuntimeError('native entry denied '+n)
    if n in ('derive','input_one','age_one','gate_one'):calls[n]+=1
def fixture_auth(t,root=r.ROOT_SHA,budget=r.BUDGET,segment=r.SEGMENT_SIZE):
    # Untrusted shape fixture, never actual D/user authority, never passed to native.
    sh=sha(Path(r.__file__).read_bytes())
    d=dict(schema=r.D_SCHEMA,decision=r.D_DECISION,runner_sha256=sh,root_sha256=root,archive_interface_sha256=r.FROZEN['science/Q-GAP13-5_UH2_CONTINUOUS/uh2_segment_archive.py'],
           budget_transitions=budget,segment_size=segment,reviewed_commit='0'*40,d_audit_commit='1'*40,
           host_identity='SYNTHETIC_NOT_A_HOST',caps=r.CAPS,storage_bound_bytes=r.STORAGE_BOUND,one_shot=True,no_retry=True)
    dp=t/'D_FIXTURE.json';dp.write_bytes(canon(d))
    u=dict(schema=r.U_SCHEMA,authorized=True,runner_sha256=sh,root_sha256=root,d_admission_sha256=sha(dp.read_bytes()),budget_transitions=budget,
           host_identity=d['host_identity'],one_shot=True,no_retry=True,scope=f'UH2 {budget} 68488 SYNTHETIC TEST ONLY')
    up=t/'U_FIXTURE.json';up.write_bytes(canon(u));return dp,up
def args_for(base,dp,up):
    base.mkdir()
    return types.SimpleNamespace(d_admission_file=str(dp),user_authorization_file=str(up),host_identity='SYNTHETIC_NOT_A_HOST',
         archive_root=str(base/'local'),remote_archive_root=str(base/'remote'),claim_file=str(base/'local_claim.json'),
         remote_claim_file=str(base/'remote_claim.json'),result_file=str(base/'result.json'))
def failcall(a, fake):
    try:r.run_authorized(a,step_fn=fake);raise AssertionError('failure fixture returned success')
    except SystemExit as ex:require(ex.code==2,'wrong exit')
    return json.loads(Path(a.result_file).read_bytes())
def main():
    static=r.check_static()
    require(len(r.FROZEN)==13,'frozen item count')
    require(sha(Path(r.__file__).read_bytes())=='7acb5d1c2855fb9380ae7e774beed1668741c1d28c4845184e0313a557930a65','runner identity')
    rp=ROOT/'artifacts/U1_R_UNIFIED/unified_history_v2';jp=rp/'jcc1b_native10_run'
    receipt=json.loads((HERE/'jcc1b_native10_raw_readback_result.json').read_bytes())
    for f in receipt['files']:require(sha((jp/f['filename']).read_bytes())==f['sha256'],'historical raw hash '+f['filename'])
    for line in (jp/'SHA256SUMS').read_text().splitlines():
        h,n=line.split('  ');q=jp/n;require(sha(q.read_bytes() if q.exists() else raw(q.with_suffix(q.suffix+'.gz').read_bytes()))==h,'historical source manifest '+n)
    source=[json.loads(gzip.decompress((jp/f'event_{i:02}.json.gz').read_bytes())) for i in range(1,11)]
    cps=[gzip.decompress((jp/f'boundary_{i:02}.json.gz').read_bytes()) for i in range(11)]
    old=uh.restore_uh2(cps[0]);orig=uh.restore_uh2(gzip.decompress((rp/'uh2_origin200_root.json.gz').read_bytes()))
    mismatch=dict(origin_checkpoint_sha256=sha(orig.checkpoint()),origin_digest=orig.digest(),origin_tape=len(orig.base.tape),
         actual_jcc_checkpoint_sha256=sha(old.checkpoint()),actual_jcc_digest=old.digest(),actual_jcc_tape=len(old.base.tape),
         event0_before=source[0]['before'],packed_first_root_matches_event=False)
    require(source[0]['before']==old.digest() and source[0]['before']!=orig.digest(),'packed root conflict')
    from uh2_lifecycle_observer import verify_event
    try:verify_event(orig,source[0]);raise AssertionError('cross root falsely verified')
    except ValueError as ex:mismatch['independent_semantic_rejection']=str(ex)
    findings={}
    with tempfile.TemporaryDirectory(prefix='D_ZERO_NATIVE_V3_') as tmp:
        t=Path(tmp);dp,up=fixture_auth(t)
        d,u,ds,us,rs=r.validate_authority(dp,up,'SYNTHETIC_NOT_A_HOST')
        require(d['reviewed_commit']=='0'*40,'fixture')
        findings['untrusted_shape_accepted']=True
        fake_calls=[]
        def fake(w):
            fake_calls.append(w.digest())
            raise RuntimeError('D_TEST_NO_NATIVE')
        # Same literal permission bytes; only path names change. Both reach
        # the non-native callback, so O_EXCL by arbitrary path is not one-shot.
        results=[]
        for j in [1,2]:
            a=args_for(t/f'replay{j}',dp,up)
            x=failcall(a,fake)
            require(x['state']=='FAILED' and x['attempt_count']==1 and x['completed']==0,'failure receipt')
            require(Path(a.claim_file).is_file() and Path(a.remote_claim_file).is_file(),'claims')
            local_attempt=Path(a.archive_root)/'segment_00001/attempt_00001.json'
            remote_attempt=Path(a.remote_archive_root)/'segment_00001/attempt_00001.json'
            require(local_attempt.is_file() and not remote_attempt.exists(),'remote prefix')
            results.append(dict(attempt=x['attempt_count'],completed=x['completed'],local_attempt=local_attempt.is_file(),remote_attempt=remote_attempt.exists()))
        require(len(fake_calls)==2,'callback replay negative')
        findings['same_receipt_different_paths']=dict(callback_calls=2,results=results,authority_hashes=[ds,us],same_device=True)
        require(Path(a.archive_root).stat().st_dev==Path(a.remote_archive_root).stat().st_dev,'fixture same device')
        # Remote claim path invalid AFTER local claim creation.
        a=args_for(t/'remote_claim_failure',dp,up);bad=t/'remote_claim_failure'/'not_directory';bad.write_bytes(b'x')
        a.remote_claim_file=str(bad/'claim.json')
        try:r.run_authorized(a,step_fn=fake);raise AssertionError('remote claim failure passed')
        except OSError as ex:findings['remote_claim_failure']=dict(error_type=type(ex).__name__,local_claim=Path(a.claim_file).exists(),failure_receipt=Path(a.result_file).exists(),callback_calls=0)
        require(findings['remote_claim_failure']['local_claim'] and not findings['remote_claim_failure']['failure_receipt'] and len(fake_calls)==2,'claim loss receipt negative')
        # Simulated disk report only: 3GiB (> reserve but < declared bound).
        # An actual process runs the real gate and reaches only fake callback.
        a=args_for(t/'simulated_low_free',dp,up);old_disk=r.shutil.disk_usage
        r.shutil.disk_usage=lambda p:types.SimpleNamespace(free=3<<30)
        try:x=failcall(a,fake)
        finally:r.shutil.disk_usage=old_disk
        require(x['attempt_count']==1 and len(fake_calls)==3,'disk cap')
        findings['low_space_gate']=dict(simulated_free=3<<30,declared_storage_bound=r.STORAGE_BOUND,callback_reached=True,scope='simulated stat, not actual disk pressure')
        # Positive TRANSPORT-ONLY path from the genuine historical JCC1b bytes:
        # patch fixed root/budget and preflight solely inside this non-native
        # harness. All historical transitions are read, never rerun.
        saved={k:getattr(r,k) for k in ('ROOT_GZ','ROOT_SHA','ROOT_GZ_SHA','BUDGET','SEGMENT_SIZE','check_static')}
        r.ROOT_GZ=jp/'boundary_00.json.gz';r.ROOT_SHA=sha(cps[0]);r.ROOT_GZ_SHA=sha(r.ROOT_GZ.read_bytes());r.BUDGET=10;r.SEGMENT_SIZE=4;r.check_static=lambda: None
        try:
            a_dir=t/'archived_transport';a_dir.mkdir();d2,u2=fixture_auth(a_dir,r.ROOT_SHA,10,4);a2=args_for(a_dir/'run',d2,u2)
            replay=[]
            def replay_archive(w):
                i=len(replay);require(i<10 and w.checkpoint()==cps[i],'stored before')
                replay.append(i)
                return uh.restore_uh2(cps[i+1]),source[i]
            with contextlib.redirect_stdout(io.StringIO()):r.run_authorized(a2,step_fn=replay_archive)
            z=json.loads(Path(a2.result_file).read_bytes())
            require(z['completed']==z['attempt_count']==10 and z['fields']==470 and z['local_audit']==z['remote_audit'],'transport success')
            require(z['end_checkpoint_sha256']==sha(cps[-1]),'transport final')
            findings['archived_transport_fixture']=dict(scope='patched root, budget and preflight; 10 archived returns, zero native, not origin200 admission',count=10,fields=z['fields'],segments=3,close_head=z['close_head'],final_checkpoint_sha256=z['end_checkpoint_sha256'])
        finally:
            for k,v in saved.items():setattr(r,k,v)
    return dict(scope='independent D zero-native audit of 4565eb4327f234b3a49447906ec9a0302ba6f152',static=static,frozen_items=len(r.FROZEN),packed_root=mismatch,findings=findings,
                decision='BLOCKED_NOT_ADMITTED',native_calls=len(forbidden),helper_calls=dict(calls))
if __name__=='__main__':
    sys.setprofile(guard)
    try:rout=main()
    finally:sys.setprofile(None)
    require(not forbidden,'native calls')
    print(canon(rout).decode())
