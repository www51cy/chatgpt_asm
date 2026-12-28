"""v11 zero-native replay of stored JCC1b events through runner close boundary.
Uses an isolated file:// bare Git ref, never production or real claim.
Checks audit attachments, terminal receipt chain and prior-history integrity.
"""
import argparse, errno, gzip, io, json, os, re, stat, subprocess, sys, tempfile, types
from contextlib import nullcontext, redirect_stdout
from pathlib import Path
from unittest.mock import patch
import uh2_origin200_long_runner as r
import uh2_segment_archive as arc
from uh2_i08_segment_publication import Publisher, SCHEMA, STATE
from verify_uh2_segment_archive import read_source

PHASE_COUNTS={}
def guard(frame,event,arg):
    if event=='call' and '/u1r/' in frame.f_code.co_filename.replace('\\','/'):
        n=frame.f_code.co_name
        if n.startswith(('step','advance','evolve','_evolve','prepare','_prepare')) or n in ('_successor','physical','_physical','step_law','shared_prepare'):
            print("FORBIDDEN",n,file=sys.stderr,flush=True);os._exit(97)
        if n in ('_input_one','input_one','age_one','gate_one','widened','_decoded_expression','_formation_permit'):
            f=frame.f_back
            while f and not (f.f_code.co_name=='verify_event' and f.f_code.co_filename.endswith('/uh2_lifecycle_observer.py')):f=f.f_back
            if f is None:print("FORBIDDEN phase outside observer",n,file=sys.stderr,flush=True);os._exit(97)
            PHASE_COUNTS[n]=PHASE_COUNTS.get(n,0)+1
def git(cwd,*args):
    p=subprocess.run(['git',*args],cwd=cwd,capture_output=True,text=True,timeout=120,env=dict(os.environ,GIT_TERMINAL_PROMPT='0'))
    assert p.returncode==0,p.stderr
    return p.stdout.strip()
def inventory(d):
    return {str(p.relative_to(d)):arc.sha(p.read_bytes()) for p in sorted(d.rglob('*')) if p.is_file()}
def main():
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--target-test-branch');ap.add_argument('--expected-host');args=ap.parse_args()
    target=args.target_test_branch is not None
    if target:
        assert args.expected_host==r.actual_host_identity() and re.fullmatch(r'test/uh2-i08-[A-Za-z0-9._-]+',args.target_test_branch),'exact host / test branch required'
    else:assert args.expected_host is None
    sys.setprofile(guard)
    rz,units=read_source();root=arc.sha(arc.raw(rz));n=10;size=4
    assert root=='fff0cbbebb4e21215834e157f62e832a5b72379dc982a340bea12fefa8b95681'
    real=r.GLOBAL_CLAIM_PATH
    assert not os.path.lexists(real)
    results={}
    workspace=nullcontext(tempfile.mkdtemp(prefix='uh2_i08_v8_target_fixture_',dir=r.ROOT)) if target else tempfile.TemporaryDirectory(prefix='uh2_i08_v8_fixture_',dir=r.ROOT)
    with workspace as td:
        top=Path(td)
        def fixture(label):
            b=top/label;b.mkdir();bare=b/'bare.git'
            if target:url='https://github.com/www51cy/chatgpt_asm'
            else:
                bare.mkdir();git(bare,'init','--bare','-q');git(bare,'config','uploadpack.allowFilter','true');git(bare,'config','uploadpack.allowAnySHA1InWant','true');url=bare.as_uri()
            seed=b/'seed';seed.mkdir();git(seed,'init','-q');git(seed,'config','user.name','UH2 fixture');git(seed,'config','user.email','fixture@example.invalid')
            (seed/'data').mkdir()
            identity=arc.canon(dict(schema=arc.SCHEMA,root_sha256=root,root_gzip_sha256=arc.sha(rz),segment_size=size))
            runid='fixture-'+label
            (seed/STATE).write_bytes(arc.canon(dict(schema=SCHEMA,run_id=runid,root=root,phase='UNARMED',seq=0,count=0,head=arc.sha(identity))))
            git(seed,'add','.');git(seed,'commit','-qm','fixture only unarmed')
            expected=git(seed,'rev-parse','HEAD');branch=args.target_test_branch if target else 'test/uh2-i08-'+label
            git(seed,'remote','add','origin',url)
            assert not git(seed,'ls-remote','--heads','origin','refs/heads/'+branch),'test ref exists; no retry'
            git(seed,'push','origin','HEAD:refs/heads/'+branch)
            rootgz=b/'fixture_root.gz';rootgz.write_bytes(rz)
            gl=b/'global-fixture.json'
            a=types.SimpleNamespace(d_admission_file='not-real',user_authorization_file='not-real',d_admission_commit='not-real',user_authorization_commit='not-real',host_identity='not-real',
                archive_root=str(b/'archive'),remote_archive_root=str(b/'cold_archive'),claim_file=str(b/'local_claim'),remote_claim_file=str(b/'remote_claim'),result_file=str(b/'result.json'))
            paths={k:str(Path(getattr(a,k)).resolve()) for k in r.PATH_KEYS if k!='global_claim_file'}|{'global_claim_file':str(gl)}
            d=dict(run_id=runid,paths=paths)
            calls=[];publishers=[]
            def replay(w):
                i=len(calls);calls.append(w.base.tick)
                assert arc.decode(units[i]['attempt'])['before']==w.digest()
                return arc.uh.restore_uh2(arc.raw(units[i]['boundary'])),arc.decode(arc.raw(units[i]['event']))
            def factory(local,cold,storage):
                p=Publisher(url,branch,expected,b/'scratch',storage,root,size,runid,receipt_dir=b/'receipts')
                publishers.append(p)
                if label=='cold-failure':
                    actual=p.fresh
                    def fail(d,h,seg):
                        if d.name=='cold':
                            offline=bare.with_name('offline.git');bare.rename(offline)
                            try:return actual(d,h,seg)
                            finally:offline.rename(bare)
                        return actual(d,h,seg)
                    p.fresh=fail
                if label=='receipt-loss':
                    actual_pub=p.publish
                    def publish_with_loss(local,cold,n,archive_mod,storage):
                        res=actual_pub(local,cold,n,archive_mod,storage)
                        if n==1:(b/'receipts'/'segment_00001.json').unlink()
                        return res
                    p.publish=publish_with_loss
                return p
            def receipts(p):return [p,p.with_name(p.name+'.FAILURE_FALLBACK.json'),b/'host_fallback']
            with patch.multiple(r,ROOT_GZ=rootgz,ROOT_SHA=root,BUDGET=n,SEGMENT_SIZE=size,GLOBAL_CLAIM_PATH=gl,validate_authority=lambda *args:(d,{},'fixture-D','fixture-U','fixture-runner'),receipt_paths=receipts):
                if label in ('cold-failure','receipt-loss'):
                    try:
                        with redirect_stdout(io.StringIO()):r.run_authorized(a,step_fn=replay,publisher_factory=factory)
                    except SystemExit as e:assert e.code==2
                    else:raise AssertionError('failure accepted')
                else:
                    try:
                        with redirect_stdout(io.StringIO()):r.run_authorized(a,step_fn=replay,publisher_factory=factory)
                    except SystemExit:
                        print(Path(a.result_file).read_text(),file=sys.stderr);raise
            receipt=json.loads(Path(a.result_file).read_bytes());p=publishers[0]
            if target:
                tip=git(seed,'ls-remote','--heads','origin','refs/heads/'+branch).split()[0]
                assert tip==p.expected
                git(seed,'fetch','--depth=1','--filter=blob:none','origin','refs/heads/'+branch)
                assert git(seed,'rev-parse','FETCH_HEAD')==tip
                remote_state=json.loads(git(seed,'show','FETCH_HEAD:'+STATE))
            else:
                tip=git(bare,'rev-parse','refs/heads/'+branch)
                remote_state=json.loads(git(bare,'show',tip+':'+STATE))
            if label=='cold-failure':
                assert len(calls)==4 and receipt['attempt_count']==receipt['completed']==4 and receipt['state']=='FAILED' and receipt['publication_uncertain']
                assert 'publication_receipts' not in receipt
                sm=receipt['publication_summary']
                assert sm['segment_count']==0 and sm['receipt_count']==0 and sm['chain_head'] is None and sm['last_receipt_path'] is None
                assert remote_state['phase']=='STAGED' and p.failed and not (b/'receipts').exists()
                assert not (Path(a.archive_root)/'segment_00002').exists() and not (Path(a.remote_archive_root)/'segment_00001').exists()
                assert (Path(a.archive_root)/'segment_00001'/'CLOSE.json').exists()
                assert receipt['storage_before_receipt']['accounting_uncertain'] is True
                assert (b/'scratch'/'segment_00001').is_dir() and 'Git operation failed: ls-remote' in receipt['error']
                try:p.publish(Path(a.archive_root),Path(a.remote_archive_root),1,arc,p.storage);raise AssertionError('retry accepted')
                except RuntimeError as e:assert 'not reusable' in str(e)
                assert git(bare,'rev-parse','refs/heads/'+branch)==tip
                return dict(replay_callbacks=len(calls),next_attempt=False,remote_phase=remote_state['phase'],local_close_preserved=True,failed_receipt=receipt['state'],retry_refused=True,actual_local_git_exit=True,scratch_preserved=True,storage_uncertain=True,summary=sm)
            if label=='receipt-loss':
                assert len(calls)==10 and receipt['state']=='FAILED' and not receipt['executed'] and 'terminal receipt/Git chain verification failed' in receipt['error']
                sm=receipt['publication_summary'];ch=sm['receipt_chain']
                assert sm['segment_count']==3 and ch['complete'] is False and ch['chain_valid'] is False
                assert ch['missing_first']==[1] and ch['present_count']==2 and sm['receipt_count']==2
                assert sorted(x.name for x in (b/'receipts').iterdir())==['segment_00002.json','segment_00003.json']
                assert remote_state['phase']=='PUBLISHED' and remote_state['count']==10
                return dict(replay_callbacks=len(calls),failed_receipt=receipt['state'],error=receipt['error'],summary=sm,remote_phase=remote_state['phase'],missing_first=ch['missing_first'],present_count=ch['present_count'])
            assert len(calls)==10 and receipt['state']=='PASS_FIXTURE_REPLAY_ONLY_NOT_ADMITTED' and not receipt['executed']
            assert not list((b/'scratch').iterdir())
            sm=receipt['publication_summary'];assert 'publication_receipts' not in receipt
            assert sm['segment_count']==3 and sm['receipt_count']==3 and sm['chain_head'] and not sm['publisher_failed']
            rd=Path(sm['receipts_dir']);assert rd==b/'receipts' and len(list(rd.iterdir()))==3
            prev=None;segs=[]
            for i in range(1,4):
                rb=(rd/f'segment_{i:05d}.json').read_bytes();rseg=json.loads(rb)
                assert rseg['segment']==i and rseg['previous_receipt_sha256']==prev and rseg['scratch_retired'] is True
                prev=arc.sha(rb);segs.append(rseg)
            assert prev==sm['chain_head'] and sm['last_receipt_path']==str(rd/'segment_00003.json')
            assert sm['last_published_commit']==segs[-1]['published'] and sm['last_manifest_sha256']==segs[-1]['manifest_sha256']
            assert receipt['completed']==10 and remote_state['phase']=='PUBLISHED' and remote_state['count']==10
            assert inventory(Path(a.archive_root))==inventory(Path(a.remote_archive_root))
            # Fake callback uses the exact recorded after-checkpoint and event
            # JSON, but runner re-encodes evidence (old attempt/verified include
            # a newline). Never describe this new replay archive as original bytes.
            for i,u in enumerate(units,1):
                seg=arc.segpath(Path(a.archive_root),(i-1)//size+1)
                got={k:arc.read(seg/arc.name(k,i)) for k in arc.KINDS}
                assert arc.decode(got['attempt'])==arc.decode(u['attempt'])
                assert arc.decode(arc.raw(got['event']))==arc.decode(arc.raw(u['event']))
                assert arc.raw(got['boundary'])==arc.raw(u['boundary'])
                v1,v2=arc.decode(got['verified']),arc.decode(u['verified'])
                assert v1['event_sha256']==arc.sha(arc.raw(got['event'])) and v2['event_sha256']==arc.sha(arc.raw(u['event']))
                assert {k:v for k,v in v1.items() if k!='event_sha256'}=={k:v for k,v in v2.items() if k!='event_sha256'}
            la=receipt['local_audit_attachment'];ra=receipt['remote_audit_attachment']
            assert la['fields']==470 and ra['fields']==470 and receipt['audits_equal'] is True
            assert la['sha256']==arc.sha(Path(la['path']).read_bytes()) and ra['sha256']==arc.sha(Path(ra['path']).read_bytes())
            assert json.loads(Path(la['path']).read_bytes())==json.loads(Path(ra['path']).read_bytes())
            assert receipt['publication_terminal']['terminal_complete'] is True
            assert remote_state['head']==receipt['close_head']
            # Per-segment manifests must retain only one incremental delta.
            assert [x['source_files'] for x in segs]==[19,17,9]
            return dict(branch=branch,remote_head=tip,remote_state=remote_state,replay_callbacks=len(calls),publication_summary=sm,segment_receipt_source_files=[x['source_files'] for x in segs],verified_fields=receipt['fields'],recorded_event_json_and_checkpoint_equal=10,archive_files=len(inventory(Path(a.archive_root))),archive_equal=True,remote_phase=remote_state['phase'],storage_before_receipt=receipt['storage_before_receipt'])
        results['successful_replay']=fixture('success')
        if target:
            # Do not deliberately disrupt the real endpoint. The remote ref
            # and local fixture evidence are retained; stop after this one run.
            results['target_workspace']=str(top)
            assert not os.path.lexists(real)
            sys.setprofile(None)
            print(json.dumps(dict(schema='UH2_I08_V8_TARGET_FIXTURE_1',native_calls=0,real_global_claim_created=False,fixture_root=root,fixture_budget=n,read_only_observer_phase_calls=PHASE_COUNTS,host_identity=r.actual_host_identity(),results=results,limits=['representative target GitHub readback; not full long-run quota','fixture only; not native admission']),sort_keys=True,indent=2));return
        results['interruption_after_staged']=fixture('cold-failure')
        results['terminal_receipt_loss']=fixture('receipt-loss')
        # D4 residual of exactly the known moved-directory failure.
        t=top/'moved';t.mkdir();bound=t/'bound';bound.mkdir();moved=t/'renamed';file=bound/'fixture.json';data=b'x'*1107;ledger=r.RunStorage()
        actual=os.fsync;seen=[False]
        def move(fd):
            actual(fd)
            if not seen[0] and stat.S_ISREG(os.fstat(fd).st_mode):
                seen[0]=True;bound.rename(moved);bound.mkdir()
        with patch.object(r.os,'fsync',move):
            try:ledger.claim(file,data);raise AssertionError('moved claim accepted')
            except OSError as e:assert 'accounting uncertain' in str(e)
        assert not file.exists() and (moved/file.name).read_bytes()==data
        st=(moved/file.name).stat();snap=ledger.snapshot()
        assert snap['accounting_uncertain'] and snap['retained_logical_bytes']>=st.st_size and snap['retained_allocated_bytes']>=st.st_blocks*512
        try:ledger.claim(bound/'next',b'no');raise AssertionError('non-receipt accepted')
        except RuntimeError as e:assert 'accounting uncertain' in str(e)
        receipt=t/'receipt.json'
        ledger.claim(receipt,arc.canon(dict(state='FAILED',storage=snap)),emergency=True)
        assert json.loads(receipt.read_bytes())['storage']==snap
        results['moved_residual']=dict(residual_bytes=st.st_size,residual_allocated=st.st_blocks*512,retained=snap,emergency_receipt=True,next_write_refused=True)
    assert not os.path.lexists(real)
    sys.setprofile(None)
    print(json.dumps(dict(schema='UH2_I08_V11_INTEGRATION_FIXTURE_1',native_calls=0,read_only_observer_phase_calls=PHASE_COUNTS,real_global_claim_created=False,fixture_root=root,fixture_budget=n,results=results,host_identity=r.actual_host_identity(),limits=['file:// isolated Git endpoint; not designated host','Git internal temporary high-water and service quota unproven','fixture-only ref and synthetic authority; no production native entry']),sort_keys=True,indent=2))
if __name__=='__main__':main()
