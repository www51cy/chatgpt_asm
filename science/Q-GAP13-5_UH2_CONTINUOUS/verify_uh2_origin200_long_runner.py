#!/usr/bin/env python3
"""V10 host-only preflight. No native step, no genuine credentials or claim."""
import errno, hashlib, io, json, os, shutil, subprocess, sys, tempfile, types, zlib
from pathlib import Path
from unittest.mock import patch
from contextlib import redirect_stdout

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
RUNNER=HERE/'uh2_origin200_long_runner.py'
EXPECTED_RUNNER_SHA256='9ecd04006a49a3672e5fd7746eeed2d6f9d72557e81ad01ad67d157f8abdb35e'
GUARD_SOURCE=r'''import os,sys
PHASE={"input_one","age_one","gate_one","widened","_input_one","_decoded_expression","_formation_permit"}
def rec(s):
    with open(os.environ["UH2_V6_GUARD_LOG"],"a") as f: f.write(s+"\n")
def guard(frame,event,arg):
    if event=="call" and "/u1r/" in frame.f_code.co_filename.replace("\\","/"):
        n=frame.f_code.co_name
        if n in PHASE:
            f=frame.f_back
            while f and not (f.f_code.co_name=="verify_event" and f.f_code.co_filename.replace("\\","/").endswith("/uh2_lifecycle_observer.py")):
                f=f.f_back
            if f is not None: return None
        if n.startswith(("step","advance","evolve","_evolve","prepare","_prepare")) or n in ("_successor","physical","_physical","step_law","shared_prepare") or n in PHASE:
            rec("FORBIDDEN "+n)
            os._exit(97)
    return None
rec("ARMED")
sys.settrace(guard)
'''
def sha(x): return hashlib.sha256(x).hexdigest()
def canon(x): return json.dumps(x,sort_keys=True,separators=(',',':'),allow_nan=False).encode()
assert sha(RUNNER.read_bytes())==EXPECTED_RUNNER_SHA256
# isolate tmp files in the checkout volume, not a small default /tmp.
with tempfile.TemporaryDirectory(prefix='uh2_v7_host_only_',dir=ROOT) as td:
    t=Path(td); guard=t/'guard'; guard.mkdir(); (guard/'sitecustomize.py').write_text(GUARD_SOURCE)
    log=t/'trace.log'; os.environ['UH2_V6_GUARD_LOG']=str(log)
    exec(compile(GUARD_SOURCE,str(guard/'sitecustomize.py'),'exec'),{})
    env=dict(os.environ,PYTHONPATH=str(guard),PYTHONDONTWRITEBYTECODE='1')
    sys.path.insert(0,str(HERE))
    import uh2_origin200_long_runner as r
    import uh2_segment_archive as archive
    real_global=r.GLOBAL_CLAIM_PATH
    assert not os.path.lexists(real_global)
    results={}
    def ok(name,**data):
        assert name not in results; results[name]=data or {'pass':True}
    def cli(args, runner=RUNNER):
        return subprocess.run([sys.executable,'-B',str(runner)]+args,capture_output=True,text=True,env=env)
    def refuse(name,args,needle,runner=RUNNER):
        p=cli(args,runner); assert p.returncode!=0 and needle in p.stderr,(name,p.returncode,p.stderr)
        ok(name,exit=p.returncode,refused=needle)
    pre=cli(['--preflight-only']); assert pre.returncode==0,pre.stderr
    info=json.loads(pre.stdout); assert info['native_calls']==0 and info['tape_tokens']==68488 and info['tick']==0 and not info['native_admitted']
    ok('frozen_root_preflight',frozen_count=len(r.FROZEN),budget=info['budget'])
    refuse('no_mode',[],'exactly one mode required')
    refuse('unknown_mode',['--unknown'],'unrecognized arguments')
    refuse('multiple_modes',['--preflight-only','--validate-authority-only'],'exactly one mode required')
    refuse('missing_execute_bindings',['--execute-after-d-admission'],'missing execute binding argument')
    refuse('missing_authority',['--validate-authority-only'],'D and user files required')
    # A fresh local Git repository, synthetic blobs only. Never use real D/user.
    fake=t/'synthetic'; fake.mkdir()
    def git(*args):
        p=subprocess.run(['git','-C',str(fake),*args],capture_output=True,text=True)
        assert p.returncode==0,p.stderr
        return p.stdout.strip()
    git('init','-q');git('config','user.name','synthetic-not-D');git('config','user.email','synthetic@example.invalid')
    rel=str(RUNNER.relative_to(ROOT))
    for name in list(r.FROZEN)+list(r.ENGINEERING_LOCKS)+[rel]:
        dst=fake/name;dst.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(ROOT/name,dst)
    git('add','.');git('commit','-qm','synthetic frozen tree');base=git('rev-parse','HEAD')
    report=fake/'synthetic_audit.txt';report.write_text('SYNTHETIC STRUCTURE ONLY - NOT ADMISSION\n')
    git('add','.');git('commit','-qm','synthetic audit');audit=git('rev-parse','HEAD')
    host=info['host_identity']; paths=dict(archive_root=str(t/'real_never_local'),remote_archive_root=str(t/'real_never_remote'),claim_file=str(t/'real_never_claim_l'),remote_claim_file=str(t/'real_never_claim_r'),result_file=str(t/'real_never_result'),global_claim_file=str(real_global.resolve()))
    D=dict(schema=r.D_SCHEMA,decision=r.D_DECISION,runner_sha256=info['runner_sha256'],root_sha256=r.ROOT_SHA,archive_interface_sha256=info['archive_interface_sha256'],budget_transitions=r.BUDGET,segment_size=r.SEGMENT_SIZE,reviewed_commit=base,d_audit_commit=audit,d_audit_report_path=str(report),d_audit_report_sha256=sha(report.read_bytes()),host_identity=host,run_id='synthetic-only-0001',caps=r.CAPS,storage_bound_bytes=r.STORAGE_BOUND,one_shot=True,no_retry=True,paths=paths)
    dp=fake/'D_synthetic.json';up=fake/'U_synthetic.json'
    dp.write_bytes(canon(D)+b'\n');git('add','.');git('commit','-qm','synthetic D carrier');dc=git('rev-parse','HEAD')
    U=dict(schema=r.U_SCHEMA,authorized=True,runner_sha256=info['runner_sha256'],root_sha256=r.ROOT_SHA,d_admission_sha256=sha(dp.read_bytes()),budget_transitions=r.BUDGET,host_identity=host,one_shot=True,no_retry=True,run_id=D['run_id'],paths=paths,scope='UH2 68488 SYNTHETIC ONLY')
    up.write_bytes(canon(U)+b'\n');git('add','.');git('commit','-qm','synthetic U carrier');uc=git('rev-parse','HEAD')
    fr=fake/rel
    args=['--d-admission-file',str(dp),'--user-authorization-file',str(up),'--d-admission-commit',dc,'--user-authorization-commit',uc,'--host-identity',host]
    valid=cli(['--validate-authority-only']+args,fr)
    assert valid.returncode==0,valid.stderr
    v=json.loads(valid.stdout);assert v['valid'] and not v['native_admitted']
    assert v.get('production_fields_ready') is False and v.get('missing_d_production_fields') and v.get('missing_u_production_fields')
    ok('synthetic_chain_structure_only',valid=True,native_admitted=False,production_fields_ready=False)
    execute=['--execute-after-d-admission']+args
    for k in ('archive_root','remote_archive_root','claim_file','remote_claim_file','result_file'):execute+=['--'+k.replace('_','-'),paths[k]]
    refuse('synthetic_chain_execute_blocked',execute,'BLOCKED_NOT_ADMITTED',fr)
    assert not any(os.path.lexists(p) for p in paths.values())
    original=dp.read_bytes()
    dp.write_bytes(canon(dict(D,schema='wrong'))+b'\n')
    refuse('wrong_schema_specific',['--validate-authority-only']+args,'D schema/decision mismatch',fr)
    dp.write_bytes(canon(dict(D,reviewed_commit='0'*40))+b'\n')
    refuse('missing_commit_specific',['--validate-authority-only']+args,'D/admission commit does not exist',fr)
    dp.write_bytes(original+b' ')
    refuse('changed_blob_specific',['--validate-authority-only']+args,'D admission file not identical',fr)
    dp.write_bytes(original)
    missing=list(args);missing[missing.index(dc)]=audit
    # carrier=audit is rejected before blob; direct blob helper tests controlled absent blob.
    refuse('carrier_order_specific',['--validate-authority-only']+missing,'D admission commit must follow',fr)
    # Make a valid descendant that lacks D path, retain original working-tree D file.
    dp.unlink();git('add','-A');git('commit','-qm','synthetic absent blob');no_blob=git('rev-parse','HEAD');dp.write_bytes(original)
    missing=list(args);missing[missing.index(dc)]=no_blob
    refuse('absent_blob_specific',['--validate-authority-only']+missing,'authority Git blob unavailable',fr)
    dp.write_bytes(canon(dict(D,d_audit_report_sha256='0'*64))+b'\n')
    git('add',str(dp.relative_to(fake)));git('commit','-qm','synthetic incorrect report digest');bad_report=git('rev-parse','HEAD')
    bad_args=list(args);bad_args[bad_args.index(dc)]=bad_report
    refuse('report_hash_specific',['--validate-authority-only']+bad_args,'D audit report blob/hash mismatch',fr)
    dp.write_bytes(original)
    outside=t/'outside.json';outside.write_bytes(original)
    outside_args=list(args);outside_args[1]=str(outside)
    refuse('outside_repo_specific',['--validate-authority-only']+outside_args,'authority file must be committed under repository root',fr)
    # Exact short write and zero progress; only disposable host files.
    payload=b'0123456789abcdefghijklmnopqrstuvwxyz';realwrite=os.write
    with patch.object(r.os,'write',lambda fd,b:realwrite(fd,b[:5])):
        p=t/'write_all'
        assert r.create_claim(p,payload)==sha(payload) and p.read_bytes()==payload
    ok('short_write_exact',expected=len(payload),actual=p.stat().st_size,sha256=sha(p.read_bytes()))
    with patch.object(r.os,'write',return_value=0):
        p=t/'zero_progress'
        try:r.create_claim(p,payload);raise AssertionError('zero progress accepted')
        except OSError as e:assert e.errno==errno.EIO and p.exists() and p.stat().st_size==0
    ok('zero_progress_no_retry',preserved=True)
    with patch.object(r.os,'fsync',side_effect=OSError(errno.EIO,'injected')):
        p=t/'fsync_failure'
        try:r.create_claim(p,payload);raise AssertionError('fsync accepted')
        except OSError as e:assert e.errno==errno.EIO and p.read_bytes()==payload
    ok('fsync_uncertain_preserved',size=p.stat().st_size)
    try:r.create_claim(p,payload);raise AssertionError('duplicate accepted')
    except FileExistsError:pass
    ok('duplicate_claim_refused')
    # D3 primary truncated result, then successful fallback. Force zero
    # progress only after first 5 bytes, so the incomplete primary persists.
    real_create=r.create_claim; p=t/'short_receipt.json';writes=[]
    def partial_then_zero(fd,b):
        if not writes:writes.append(1);return realwrite(fd,b[:5])
        return 0
    def inject_primary(path,data):
        if Path(path)==p:
            with patch.object(r.os,'write',partial_then_zero):return real_create(path,data)
        return real_create(path,data)
    with patch.object(r,'create_claim',inject_primary):
        target,errors=r.persist_failure_receipt(p,{'state':'FAILED','error':'FIXTURE'})
    assert p.stat().st_size==5 and len(errors)==1
    assert Path(target)==r.receipt_paths(p)[1] and json.loads(Path(target).read_bytes())['state']=='FAILED'
    ok('truncated_primary_falls_back',truncated_bytes=5,verified_fallback=True,errors=len(errors))
    # Real short writes that make progress are completed, not false success.
    p=t/'short_receipt_full.json'
    with patch.object(r.os,'write',lambda fd,b:realwrite(fd,b[:5])):
        target,errors=r.persist_failure_receipt(p,{'state':'FAILED'})
    assert Path(target)==p and not errors and json.loads(p.read_bytes())=={'state':'FAILED'}
    ok('short_receipt_complete_valid_json')
    # Test actual post-write mismatch, not just a partial return.
    realread=os.read
    with patch.object(r.os,'read',lambda fd,n:b'!'*min(n,1) if n else b''):
        p=t/'readback_mismatch'
        try:r.create_claim(p,payload);raise AssertionError('mismatch accepted')
        except OSError as e:assert e.errno==errno.EIO and p.read_bytes()==payload
    ok('readback_mismatch_refused')
    # Directory fsync only failure: file fsync succeeded, full bytes preserved.
    real_fsync = os.fsync; dphases = []
    def fail_dir_fsync(fd):
        if __import__('stat').S_ISDIR(os.fstat(fd).st_mode):
            dphases.append('directory'); raise OSError(errno.EIO, 'injected directory fsync')
        dphases.append('file'); return real_fsync(fd)
    p=t/'dir_fsync_failure'
    with patch.object(r.os,'fsync',fail_dir_fsync):
        try:r.create_claim(p,payload);raise AssertionError('directory fsync accepted')
        except OSError as e:assert e.errno==errno.EIO
    assert dphases==['file','directory'] and p.read_bytes()==payload
    try:r.create_claim(p,payload);raise AssertionError('duplicate after dir fsync accepted')
    except FileExistsError:pass
    ok('directory_fsync_uncertain_preserved',phases=dphases,size=p.stat().st_size)
    # v7 D3 counterexample fix: bound parent renamed/replaced after file fsync.
    import stat as _stat
    bound=t/'bound_parent'; moved=t/'moved_parent'; bound.mkdir()
    bp=bound/'fixture.json'; changed=[False]
    def rename_after_file_fsync(fd):
        res=real_fsync(fd)
        if not changed[0] and _stat.S_ISREG(os.fstat(fd).st_mode):
            changed[0]=True; bound.rename(moved); bound.mkdir()
        return res
    with patch.object(r.os,'fsync',rename_after_file_fsync):
        try:r.create_claim(bp,payload);raise AssertionError('bound parent rename accepted')
        except OSError as e:assert e.errno==errno.EIO and 'bound claim parent changed' in str(e)
    assert changed[0] and not bp.exists() and (moved/'fixture.json').read_bytes()==payload
    ok('bound_parent_rename_refused',changed=changed[0],bound_path_absent=not bp.exists(),preserved_bytes=(moved/'fixture.json').stat().st_size)
    # Host fallback with two failed targets, but never use actual /var/tmp.
    p=t/'host_fallback.json';host_fallback=t/'host_sink.json'
    def fallback_paths(result):return [result,result.with_name(result.name+'.FAILURE_FALLBACK.json'),host_fallback]
    def fail_two(path,data):
        if Path(path)!=host_fallback:raise OSError(errno.ENOSPC,'injected')
        return real_create(path,data)
    with patch.object(r,'receipt_paths',fallback_paths),patch.object(r,'create_claim',fail_two):
        target,errors=r.persist_failure_receipt(p,{'state':'FAILED'})
    assert Path(target)==host_fallback and len(errors)==2 and len(json.loads(host_fallback.read_bytes())['receipt_write_errors'])==2
    ok('third_fallback_fixture',errors=2)
    # Primary and sibling short-write then zero-progress must not suppress
    # the third fallback. Third path is a disposable stand-in, not /var/tmp.
    p=t/'two_partial_receipts.json';third=t/'third_after_two_partial.json'
    targets=[p,p.with_name(p.name+'.FAILURE_FALLBACK.json'),third]
    def truncate_two(path,data):
        if Path(path) in targets[:2]:
            seen=[False]
            def short_zero(fd,b):
                if not seen[0]: seen[0]=True; return realwrite(fd,b[:5])
                return 0
            with patch.object(r.os,'write',short_zero):return real_create(path,data)
        return real_create(path,data)
    with patch.object(r,'receipt_paths',return_value=targets),patch.object(r,'create_claim',truncate_two):
        target,errors=r.persist_failure_receipt(p,{'state':'FAILED'})
    assert Path(target)==third and len(errors)==2 and all(x.stat().st_size==5 for x in targets[:2])
    assert json.loads(third.read_bytes())['state']=='FAILED'
    ok('primary_and_sibling_truncated_third_fallback',partial_lengths=[x.stat().st_size for x in targets[:2]],valid_third=True)
    # Reject overlap rather than silently treating an archive as a claim parent.
    a=types.SimpleNamespace(**{k:v for k,v in paths.items() if k!='global_claim_file'})
    a.claim_file=str(Path(a.archive_root)/'claim.json')
    dd=dict(D,paths=paths|{'claim_file':a.claim_file})
    try:r.check_bound_paths(dd,a);raise AssertionError('overlap accepted')
    except ValueError as e:assert 'overlap' in str(e)
    ok('bound_path_overlap_refused')

    # Host fixture mechanics, not real authority. All claim paths disposable.
    orig_validate=r.validate_authority
    fake_disk=types.SimpleNamespace(free=64<<30,total=100<<30,used=36<<30)
    def fixture(tag):
        b=t/tag;b.mkdir();(b/'remote_parent').mkdir();r.GLOBAL_CLAIM_PATH=b/'global.json'
        a=types.SimpleNamespace(d_admission_file='synthetic',user_authorization_file='synthetic',host_identity=host,user_authorization_commit=uc,d_admission_commit=dc,archive_root=str(b/'archive'),remote_archive_root=str(b/'remote_parent'/'archive'),claim_file=str(b/'local.json'),remote_claim_file=str(b/'remote.json'),result_file=str(b/'result.json'))
        d=dict(D,paths={k:str(Path(getattr(a,k)).resolve()) for k in r.PATH_KEYS if k!='global_claim_file'}|{'global_claim_file':str(r.GLOBAL_CLAIM_PATH)})
        r.validate_authority=lambda *args:(d,U,sha(canon(d)),sha(canon(U)),info['runner_sha256'])
        # Never write actual /var/tmp even if an injection reaches all fallback paths.
        def receipts(p):return [p,p.with_name(p.name+'.FAILURE_FALLBACK.json'),b/'host_fallback.json']
        return b,a,receipts
    def count_fail(calls):
        def fail(w):calls.append(w.base.tick);raise RuntimeError('FAKE_STEP')
        return fail
    def stopped(a,fn):
        try:r.run_authorized(a,step_fn=fn);raise AssertionError('did not stop')
        except SystemExit as e:assert e.code==2,e.code
    try:
        b,a,receipts=fixture('low_disk'); calls=[]
        with patch.object(r,'receipt_paths',receipts),patch.object(r.shutil,'disk_usage',return_value=types.SimpleNamespace(free=3<<30)):
            try:r.run_authorized(a,step_fn=count_fail(calls));raise AssertionError('no low disk refusal')
            except SystemExit as e:assert 'disk free' in str(e)
        assert not calls and not r.GLOBAL_CLAIM_PATH.exists()
        ok('low_disk_refused_preclaim')
        b,a,receipts=fixture('fsync_global');calls=[]
        orig_fsync=os.fsync;n=[0]
        def first_fsync(fd):
            n[0]+=1
            if n[0]==1:raise OSError(errno.EIO,'injected global fsync')
            return orig_fsync(fd)
        with patch.object(r,'receipt_paths',receipts),patch.object(r.shutil,'disk_usage',return_value=fake_disk),patch.object(r.os,'fsync',first_fsync):
            stopped(a,count_fail(calls))
        rec=json.loads(Path(a.result_file).read_bytes())
        assert rec['claim_status']=={'global':'ATTEMPTED_UNCERTAIN_NO_RETRY','local':'NOT_ATTEMPTED','remote':'NOT_ATTEMPTED'} and r.GLOBAL_CLAIM_PATH.exists() and not calls
        ok('global_fsync_uncertain_receipt',claim_status=rec['claim_status'],fake_calls=0)
        b,a,receipts=fixture('remote_claim');calls=[]
        def fail_remote(path,data):
            if str(path)==a.remote_claim_file:raise OSError(errno.ENOSPC,'injected remote claim')
            return real_create(path,data)
        with patch.object(r,'receipt_paths',receipts),patch.object(r.shutil,'disk_usage',return_value=fake_disk),patch.object(r,'create_claim',fail_remote):
            stopped(a,count_fail(calls))
        rec=json.loads(Path(a.result_file).read_bytes())
        assert rec['claim_status']=={'global':'DURABLE_VERIFIED','local':'DURABLE_VERIFIED','remote':'ATTEMPTED_UNCERTAIN_NO_RETRY'} and not calls
        ok('remote_claim_failure_no_call',claim_status=rec['claim_status'])
        b,a,receipts=fixture('fake_step');calls=[]
        with patch.object(r,'receipt_paths',receipts),patch.object(r.shutil,'disk_usage',return_value=fake_disk):
            stopped(a,count_fail(calls))
        rec=json.loads(Path(a.result_file).read_bytes())
        assert calls==[0] and rec['attempt_count']==1 and rec['completed']==0 and rec['error']=='FAKE_STEP'
        assert all(v=='DURABLE_VERIFIED' for v in rec['claim_status'].values())
        assert (Path(a.archive_root)/'segment_00001'/'attempt_00001.json').exists()
        assert not (Path(a.archive_root)/'segment_00001'/'event_00001.json.gz').exists()
        snap=rec['storage_before_receipt'];assert snap['logical_bytes']>12126 and snap['allocated_bytes']>0
        ok('fake_step_attempt_before_call',fake_calls=1,completed=0,root_bytes_accounted=True)
        b,a,receipts=fixture('all_receipts_fail_after_claim');calls=[]
        failed=[]
        def all_fail(path,data):
            if Path(path) in receipts(Path(a.result_file)):
                failed.append(Path(path).name);raise OSError(errno.ENOSPC,'injected all receipts fail')
            return real_create(path,data)
        with patch.object(r,'receipt_paths',receipts),patch.object(r.shutil,'disk_usage',return_value=fake_disk),patch.object(r,'create_claim',all_fail):
            try:r.run_authorized(a,step_fn=count_fail(calls));raise AssertionError('did not fail fatally')
            except RuntimeError as e:assert 'failure receipt persistence failed' in str(e)
        assert calls==[0] and len(failed)==3 and r.GLOBAL_CLAIM_PATH.exists() and Path(a.claim_file).exists() and Path(a.remote_claim_file).exists()
        ok('all_receipts_fail_after_claim',fake_calls=1,claim_preserved=True,failed_targets=len(failed))
    finally:r.validate_authority=orig_validate;r.GLOBAL_CLAIM_PATH=real_global
    # v9 production admission fields: missing/mismatch must refuse before claims/steps.
    host=info['host_identity']
    dprod=dict(D, production_scope=r.PRODUCTION_SCOPE, publication_url=r.PUBLICATION_URL,
               publication_branch=r.PUBLICATION_BRANCH_PREFIX+D['run_id'],
               publication_mode=r.PUBLICATION_MODE, capacity_policy=r.CAPACITY_POLICY,
               resume_policy=r.RESUME_POLICY)
    uprod=dict(U, production_scope=r.PRODUCTION_SCOPE, publication_url=r.PUBLICATION_URL,
               publication_branch=dprod['publication_branch'], publication_mode=r.PUBLICATION_MODE,
               capacity_policy=r.CAPACITY_POLICY, resume_policy=r.RESUME_POLICY)
    try:
        r.validate_production_scope(dprod,uprod);scope_ok=True
    except SystemExit:scope_ok=False
    assert scope_ok
    assert r.production_scope_status(dprod,uprod)['ready'] is True
    badprod=dict(dprod); badprod['publication_branch']='run/uh2-origin200-wrong-run'
    try:r.validate_production_scope(badprod,uprod);raise AssertionError('bad production branch accepted')
    except SystemExit as e:assert 'BLOCKED_NOT_ADMITTED' in str(e)
    for label,mut in [('user_missing_url_mode',{}),('user_conflict_url',{'publication_url':'https://example.invalid'}),('user_conflict_mode',{'publication_mode':'CONFLICT'})]:
        uu=dict(uprod)
        if label=='user_missing_url_mode': uu.pop('publication_url'); uu.pop('publication_mode')
        else: uu.update(mut)
        try:r.validate_production_scope(dprod,uu);raise AssertionError(label+' accepted')
        except SystemExit as e:assert 'BLOCKED_NOT_ADMITTED' in str(e)
    st_bad=r.production_scope_status(dprod,{})
    assert st_bad['ready'] is False and len(st_bad['u_missing'])==6
    ok('production_scope_fields_required',d_missing=0,u_missing_absent=6,conflicts_rejected=True)
    # Production execute mechanics with fake step/publisher only (no native/no remote).
    b,a,receipts=fixture('production_mechanics')
    dprod_fixture=dict(dprod, paths={k:str(Path(getattr(a,k)).resolve()) for k in r.PATH_KEYS if k!='global_claim_file'}|{'global_claim_file':str(r.GLOBAL_CLAIM_PATH)})
    r.validate_authority=lambda *args:(dprod_fixture,uprod,sha(canon(dprod_fixture)),sha(canon(uprod)),info['runner_sha256'])
    events=[]
    class FakePublisher:
        failed=False
        receipts=[]
        def initialize(self): events.append('initialize')
        def publish(self,*args): raise AssertionError('publish not expected before fake step failure')
        def summary(self,*args,**kwargs): return dict(schema='fixture-summary',segment_count=0,chain_head=None,publisher_failed=self.failed)
    def prod_step(w): events.append('step'); raise RuntimeError('FAKE_STEP_PROD')
    with patch.object(r,'receipt_paths',receipts),patch.object(r.shutil,'disk_usage',return_value=fake_disk):
        try:r.run_authorized(a,step_fn=prod_step,publisher_factory=lambda l,rm,s:FakePublisher(),production=True);raise AssertionError('production fake not stopped')
        except SystemExit as e:assert e.code==2
    rec=json.loads(Path(a.result_file).read_bytes())
    assert events==['initialize','step'] and rec['state']=='FAILED' and rec['production_mode'] is True
    assert rec['publication_branch']==dprod['publication_branch'] and rec['capacity_policy']==r.CAPACITY_POLICY
    assert rec['bounded_git_scratch']['mounted_by_runner'] is True
    subprocess.run(['umount',rec['bounded_git_scratch']['path']],check=True)
    ok('production_initialize_before_first_step',sequence=events,publication_uncertain=rec['publication_uncertain'],bounded_scratch_mounted=True)
    # Adapter production interface constraints (no network).
    import uh2_i08_segment_publication as pub
    p0=t/'pub_interface'; st0=r.RunStorage()
    try:
        pub.Publisher(r.PUBLICATION_URL,'test/uh2-i08-x',None,p0,st0,r.ROOT_SHA,r.SEGMENT_SIZE,'run-test01',allow_production=True,initial_state_head='a'*64)
        raise AssertionError('test ref accepted as production')
    except RuntimeError as e:assert 'production ref pattern' in str(e)
    pdir=t/'pub_prod_interface'
    pfs=t/'pub_prod_scratchfs'
    bare=t/'pub_prod_local.git'
    subprocess.run(['git','init','--bare','-q',str(bare)],check=True)
    for k,v in (('uploadpack.allowFilter','true'),('uploadpack.allowAnySHA1InWant','true')):
        subprocess.run(['git','-C',str(bare),'config',k,v],check=True)
    init_head=sha(b'fixture-initial-state-head')
    r.ensure_bounded_git_scratch(pfs,[t],64<<20)
    try:
        st_bound=r.RunStorage(bounded_scratch_root=pfs,bounded_scratch_cap=64<<20)
        pp=pub.Publisher(r.PUBLICATION_URL,'run/uh2-origin200-run-test01',None,pfs/'work',st_bound,r.ROOT_SHA,r.SEGMENT_SIZE,'run-test01',allow_production=True,initial_state_head=init_head)
        orig_git=pp.git
        def local_git(*args,cwd=None,env=None):
            a=list(args)
            if a[:4]==['remote','add','origin',r.PUBLICATION_URL]: a[3]=bare.as_uri()
            if 'commit' in a:
                e=dict(os.environ if env is None else env,
                       GIT_AUTHOR_DATE='2000-01-01T00:00:00+0000',GIT_COMMITTER_DATE='2000-01-01T00:00:00+0000')
                return orig_git(*a,cwd=cwd,env=e)
            return orig_git(*a,cwd=cwd,env=env)
        pp.git=local_git
        initial=pp.initialize()
        branch_head=subprocess.run(['git','-C',str(bare),'rev-parse','refs/heads/run/uh2-origin200-run-test01'],capture_output=True,text=True,check=True).stdout.strip()
        st=json.loads(subprocess.run(['git','-C',str(bare),'show',initial+':data/STATE.json'],capture_output=True,text=True,check=True).stdout)
        assert initial==branch_head and st['phase']=='UNARMED' and st['head']==init_head and pp.initialized and pp.expected==initial
        bs=st_bound.snapshot()
        assert bs['logical_bytes']==0 and bs['allocated_bytes']==0 and bs['bounded_git_scratch']['used_bytes']>0
        ok('publisher_production_initialize_local_fixture',branch_head=branch_head,state_phase=st['phase'],init_snapshot=pp.init_snapshot['logical_bytes'],bounded_scratch_used=bs['bounded_git_scratch']['used_bytes'])
    finally:
        subprocess.run(['umount',str(pfs)],check=True)
    # P0-2 pre-write bounded scratch reservation: scratch tmpfs smaller than reserve must fail BEFORE any Git write/ref.
    rb=t/'git_reserve_small';rb.mkdir()
    bare_small=rb/'bare.git';subprocess.run(['git','init','--bare','-q',str(bare_small)],check=True)
    sfs=rb/'scratchfs';r.ensure_bounded_git_scratch(sfs,[rb],8<<20)
    try:
        st_small=r.RunStorage(bounded_scratch_root=sfs,bounded_scratch_cap=8<<20)
        work_small=sfs/'work'
        ps=pub.Publisher(r.PUBLICATION_URL,'run/uh2-origin200-tiny001',None,work_small,st_small,r.ROOT_SHA,r.SEGMENT_SIZE,'tiny001',allow_production=True,initial_state_head=sha(b'fixture-small'))
        og=ps.git
        def small_git(*args,cwd=None,env=None):
            a=list(args)
            if a[:4]==['remote','add','origin',r.PUBLICATION_URL]:a[3]=bare_small.as_uri()
            return og(*a,cwd=cwd,env=env)
        ps.git=small_git
        before_small=st_small.snapshot()
        try:ps.initialize();raise AssertionError('tiny bounded scratch git init accepted')
        except RuntimeError as e:err_small=str(e)
        after_small=st_small.snapshot()
        ref_check=subprocess.run(['git','-C',str(bare_small),'rev-parse','--verify','refs/heads/run/uh2-origin200-tiny001'],capture_output=True,text=True)
        assert 'reservation exceeds bounded scratch filesystem free space' in err_small and ref_check.returncode!=0
        assert not (work_small/'initialize').exists() and after_small['logical_bytes']==0 and after_small['allocated_bytes']==0
        assert after_small['reserved_allocated_bytes']==0
        ok('git_scratch_prewrite_reservation_refused',error=err_small,before_scratch_used=before_small['bounded_git_scratch']['used_bytes'],after_scratch_used=after_small['bounded_git_scratch']['used_bytes'])
    finally:
        subprocess.run(['umount',str(sfs)],check=True)
    # P0-2 failed Git operation: residual retained on bounded scratch, main ledger unaffected/uncertain marked; emergency receipt writable.
    rb2=t/'git_fail_reconcile';rb2.mkdir()
    bare2=rb2/'bare.git';subprocess.run(['git','init','--bare','-q',str(bare2)],check=True)
    sfs2=rb2/'scratchfs';r.ensure_bounded_git_scratch(sfs2,[rb2],64<<20)
    try:
        st2=r.RunStorage(bounded_scratch_root=sfs2,bounded_scratch_cap=64<<20);work2=sfs2/'work'
        pf=pub.Publisher(r.PUBLICATION_URL,'run/uh2-origin200-fail001',None,work2,st2,r.ROOT_SHA,r.SEGMENT_SIZE,'fail001',allow_production=True,initial_state_head=sha(b'fixture-fail'))
        og2=pf.git
        def fail_git(*args,cwd=None,env=None):
            a=list(args)
            if a[:4]==['remote','add','origin',r.PUBLICATION_URL]:a[3]=bare2.as_uri()
            if a and a[0]=='push':raise RuntimeError('injected git push failure')
            if 'commit' in a:
                e=dict(os.environ if env is None else env,GIT_AUTHOR_DATE='2000-01-01T00:00:00+0000',GIT_COMMITTER_DATE='2000-01-01T00:00:00+0000')
                return og2(*a,cwd=cwd,env=e)
            return og2(*a,cwd=cwd,env=env)
        pf.git=fail_git
        before2=st2.snapshot()
        try:pf.initialize();raise AssertionError('injected push failure accepted')
        except RuntimeError as e:assert 'injected git push failure' in str(e)
        snap2=st2.snapshot()
        assert pf.failed and (work2/'initialize').exists() and snap2['accounting_uncertain'] and snap2['reserved_allocated_bytes']==0
        assert snap2['logical_bytes']==0 and snap2['allocated_bytes']==0
        assert snap2['bounded_git_scratch']['used_bytes']>before2['bounded_git_scratch']['used_bytes']
        block2=rb2/'block_file';block2.write_text('x')
        targets2=[block2/'res.json',block2/'fallback.json',rb2/'host_fallback.json']
        with patch.object(r,'receipt_paths',return_value=targets2):
            tgt2,errs2=r.persist_failure_receipt(targets2[0],{'state':'FAILED','publication_summary':pf.summary()},storage=st2)
        assert Path(tgt2)==targets2[2] and len(errs2)==2 and json.loads(Path(tgt2).read_bytes())['state']=='FAILED'
        ok('git_failure_residual_uncertain_and_receipt',scratch_residual=snap2['bounded_git_scratch']['used_bytes']-before2['bounded_git_scratch']['used_bytes'],main_allocated=snap2['allocated_bytes'],fallback_errors=len(errs2))
    finally:
        subprocess.run(['umount',str(sfs2)],check=True)
    # P0-3 PUBLISHED integrity: corrupt one writer object before PUBLISHED transition; must reject before push/retire.
    from verify_uh2_segment_archive import read_source
    rz,units=read_source();proot=sha(archive.raw(rz));psize=128
    p3=t/'published_integrity';p3.mkdir()
    bare3=p3/'bare.git';subprocess.run(['git','init','--bare','-q',str(bare3)],check=True)
    for kk,vv in (('uploadpack.allowFilter','true'),('uploadpack.allowAnySHA1InWant','true')):
        subprocess.run(['git','-C',str(bare3),'config',kk,vv],check=True)
    seed3=p3/'seed';seed3.mkdir()
    subprocess.run(['git','-C',str(seed3),'init','-q'],check=True)
    subprocess.run(['git','-C',str(seed3),'config','user.name','fixture'],check=True)
    subprocess.run(['git','-C',str(seed3),'config','user.email','fixture@example.invalid'],check=True)
    alloc3=r.RunStorage();local3=p3/'local';cold3=p3/'cold';runid3='fixture-v10-published-integrity'
    with alloc3.archive_writes(archive):
        ing3=archive.ingest(local3,rz,proot,units[:1],psize)
        _,inithead3=archive.begin(cold3,rz,proot,psize)
        assert inithead3==sha((local3/'identity.json').read_bytes())
        (seed3/'data').mkdir()
        (seed3/'data/STATE.json').write_bytes(pub.arc.canon(dict(schema=pub.SCHEMA,run_id=runid3,root=proot,phase='UNARMED',seq=0,count=0,head=inithead3)))
        subprocess.run(['git','-C',str(seed3),'add','.'],check=True)
        subprocess.run(['git','-C',str(seed3),'-c','user.name=fixture','-c','user.email=fixture@example.invalid','commit','-q','-m','fixture seed'],check=True)
        expected3=subprocess.run(['git','-C',str(seed3),'rev-parse','HEAD'],capture_output=True,text=True,check=True).stdout.strip()
        subprocess.run(['git','-C',str(seed3),'remote','add','origin',bare3.as_uri()],check=True)
        branch3='test/uh2-i08-v10-published-integrity'
        subprocess.run(['git','-C',str(seed3),'push','origin','HEAD:refs/heads/'+branch3],check=True,capture_output=True)
        pp3=pub.Publisher(bare3.as_uri(),branch3,expected3,p3/'scratch',alloc3,proot,psize,runid3,receipt_dir=p3/'receipts')
        orig_trans3=pp3.transition;injected3={}
        def corrupt_transition(state,extra,label):
            if state.get('phase')=='PUBLISHED':
                target=next(iter(sorted((pp3.writer/'data/segment_00001/objects').iterdir())))
                raw=target.read_bytes();changed=bytes([raw[0]^1])+raw[1:];target.write_bytes(changed)
                injected3.update(path=str(target),expected_sha256=sha(raw),changed_sha256=sha(changed),bytes=len(raw))
            return orig_trans3(state,extra,label)
        pp3.transition=corrupt_transition
        try:pp3.publish(local3,cold3,1,archive,alloc3);raise AssertionError('corrupted PUBLISHED accepted')
        except RuntimeError as e:err3=str(e)
    assert injected3 and injected3['expected_sha256']!=injected3['changed_sha256']
    tip3=subprocess.run(['git','-C',str(bare3),'rev-parse','refs/heads/'+branch3],capture_output=True,text=True,check=True).stdout.strip()
    state3=json.loads(subprocess.run(['git','-C',str(bare3),'show',tip3+':data/STATE.json'],capture_output=True,text=True,check=True).stdout)
    assert state3['phase']=='STAGED' and pp3.failed and not pp3.receipts and (p3/'scratch'/'segment_00001').is_dir()
    assert not (p3/'receipts').exists()
    ok('published_integrity_corruption_rejected',error=err3,remote_phase=state3['phase'],scratch_retained=True,receipt_chain_not_advanced=True)
    # P0-1 536-segment receipt chain and bounded final/failure receipts.
    fullshape=json.loads((HERE/'uh2_i08_v8_segment_integration_result.json').read_bytes())['results']['successful_replay']['published_segments'][0]
    rd536=t/'segment_receipts_536';st536=r.RunStorage();prev_chain=None;receipt_total_bytes=0
    for n in range(1,537):
        recn=dict(fullshape,segment=n,count=min(n*r.SEGMENT_SIZE,r.BUDGET),initial_publication_storage=None)
        pathn,digestn,rec2=pub.append_segment_receipt(rd536,recn,prev_chain,st536)
        prev_chain=digestn;receipt_total_bytes+=Path(pathn).stat().st_size
    assert len(list(rd536.iterdir()))==536 and prev_chain
    # verify chain links and hashes
    prev_check=None
    for n in range(1,537):
        raw=(rd536/f'segment_{n:05d}.json').read_bytes();obj=json.loads(raw)
        assert obj['segment']==n and obj['previous_receipt_sha256']==prev_check
        prev_check=sha(raw)
    assert prev_check==prev_chain
    summary536=dict(schema=pub.RECEIPT_SUMMARY_SCHEMA,segment_count=536,receipt_count=536,chain_head=prev_chain,
                    last_receipt_path=str(rd536/'segment_00536.json'),last_segment=536,last_published_count=68488,
                    last_published_commit=fullshape['published'],last_manifest_sha256=fullshape['manifest_sha256'],
                    last_head=fullshape['head'],receipts_dir=str(rd536),receipt_file_cap=pub.RECEIPT_FILE_CAP,publisher_failed=False)
    bounded_success=dict(state='PASS_UH2_ORIGIN200_LONG_68488',executed=True,completed=68488,attempt_count=68488,publication_summary=summary536)
    assert len(canon(bounded_success)+b'\n')<r.RECEIPT_CAP
    late_failure=dict(bounded_success,state='FAILED',executed=False,completed=68096,error='late segment failure fixture',publication_summary=dict(summary536,publisher_failed=True))
    assert len(canon(late_failure)+b'\n')<r.RECEIPT_CAP
    blockfile=t/'receipt_blocker_file';blockfile.write_text('x')
    targets536=[blockfile/'final.json',blockfile/'fallback.json',t/'host_fallback_536.json']
    with patch.object(r,'receipt_paths',return_value=targets536):
        tgt536,errs536=r.persist_failure_receipt(targets536[0],late_failure)
    assert Path(tgt536)==targets536[2] and len(errs536)==2 and json.loads(Path(tgt536).read_bytes())['state']=='FAILED'
    ok('long_536_receipt_chain_bounded',segments=536,total_receipt_bytes=receipt_total_bytes,bounded_success_bytes=len(canon(bounded_success)+b'\n'),bounded_failure_bytes=len(canon(late_failure)+b'\n'),late_fallback_errors=len(errs536))
    # v11 D-audit counterexamples: isolated bounded tmpfs capacity; filter fallback; cross-segment and receipt-loss.
    def two_seg_fixture(tag,allow_filter=True):
        rz2,u2=read_source();root2=sha(archive.raw(rz2));size=1;base=t/tag;base.mkdir()
        bare=base/'bare.git';subprocess.run(['git','init','--bare','-q',str(bare)],check=True)
        for kk,vv in (('uploadpack.allowFilter','true' if allow_filter else 'false'),('uploadpack.allowAnySHA1InWant','true')):
            subprocess.run(['git','-C',str(bare),'config',kk,vv],check=True)
        url=bare.as_uri();branch='test/uh2-i08-'+tag;seed=base/'seed';seed.mkdir()
        subprocess.run(['git','-C',str(seed),'init','-q'],check=True)
        subprocess.run(['git','-C',str(seed),'config','user.name','fixture'],check=True)
        subprocess.run(['git','-C',str(seed),'config','user.email','fixture@invalid'],check=True)
        runid='fixture-'+tag;ident=archive.canon(dict(schema=archive.SCHEMA,root_sha256=root2,root_gzip_sha256=sha(rz2),segment_size=size))
        (seed/'data').mkdir();(seed/'data/STATE.json').write_bytes(pub.arc.canon(dict(schema=pub.SCHEMA,run_id=runid,root=root2,phase='UNARMED',seq=0,count=0,head=sha(ident))))
        subprocess.run(['git','-C',str(seed),'add','.'],check=True)
        subprocess.run(['git','-C',str(seed),'-c','user.name=fixture','-c','user.email=fixture@invalid','commit','-q','-m','fixture'],check=True)
        expected=subprocess.run(['git','-C',str(seed),'rev-parse','HEAD'],capture_output=True,text=True,check=True).stdout.strip()
        subprocess.run(['git','-C',str(seed),'remote','add','origin',url],check=True)
        subprocess.run(['git','-C',str(seed),'push','-q','origin','HEAD:refs/heads/'+branch],check=True)
        local=base/'local';cold=base/'cold';alloc=r.RunStorage()
        with alloc.archive_writes(archive):
            archive.ingest(local,rz2,root2,u2[:2],size)
            archive.begin(cold,rz2,root2,size)
        p=pub.Publisher(url,branch,expected,base/'scratch',alloc,root2,size,runid,receipt_dir=base/'receipts')
        return dict(base=base,bare=bare,url=url,branch=branch,expected=expected,local=local,cold=cold,alloc=alloc,p=p,root2=root2,size=size)
    # P0-1 bounded tmpfs capacity truly stops writes; main receipt space unaffected.
    sb=t/'bounded_scratch_iso';r.ensure_bounded_git_scratch(sb,[t],4<<20)
    try:
        stb=r.RunStorage(bounded_scratch_root=sb,bounded_scratch_cap=4<<20)
        try:
            with open(sb/'fill','wb') as fh:
                for _ in range(5): fh.write(b'x'*(1<<20)); fh.flush()
            raise AssertionError('tmpfs quota not enforced')
        except OSError as exc:assert exc.errno==errno.ENOSPC
        snapb=stb.snapshot()
        assert snapb['logical_bytes']==0 and snapb['allocated_bytes']==0
        assert snapb['bounded_git_scratch']['total_bytes']<=4<<20 and snapb['bounded_git_scratch']['used_bytes']>0
        tb=[t/'bounded_failure_result.json',t/'bounded_failure_fallback.json',t/'bounded_failure_host.json']
        with patch.object(r,'receipt_paths',return_value=tb):
            tbpath,tberr=r.persist_failure_receipt(tb[0],{'state':'FAILED','publication_summary':{'bounded_git_scratch':snapb['bounded_git_scratch']}},storage=stb)
        assert Path(tbpath)==tb[0] and tberr==[] and json.loads(tb[0].read_bytes())['state']=='FAILED'
        ok('bounded_tmpfs_isolated_receipt',scratch_used=snapb['bounded_git_scratch']['used_bytes'],main_logical=snapb['logical_bytes'],receipt_written=True)
    finally:
        subprocess.run(['umount',str(sb)],check=True)
    # P0-1 filter-unsupported server refused before full default fetch is accepted; failure preserves scratch/claims, no success.
    fx=two_seg_fixture('filter-fallback',allow_filter=False);pp=fx['p']
    try:pp.publish(fx['local'],fx['cold'],1,archive,fx['alloc']);raise AssertionError('filter fallback accepted')
    except RuntimeError as exc:errf=str(exc)
    assert 'blob filter' in errf and pp.failed and not pp.receipts and (fx['base']/'scratch'/'segment_00001').exists()
    assert not (fx['base']/'receipts').exists()
    ok('git_filter_fallback_refused',error=errf,scratch_retained=True,receipts_absent=True)
    # P0-2 cross-segment old object corruption: reject before new STAGED pushes; first receipt/chain stays.
    fx2=two_seg_fixture('cross-seg');p2=fx2['p'];p2.publish(fx2['local'],fx2['cold'],1,archive,fx2['alloc'])
    first_pub=p2.expected;first_receipt=json.loads((fx2['base']/'receipts'/'segment_00001.json').read_bytes())
    orig_trans=p2.transition;inj={}
    def corrupt_old(state,extra,label):
        if state.get('phase')=='STAGED' and state.get('seq')==2:
            p2.git('sparse-checkout','set','--no-cone','/'+pub.STATE,'/data/segment_00001/**','/data/segment_00002/**',cwd=p2.writer)
            target=next(iter(sorted((p2.writer/'data/segment_00001/objects').iterdir())))
            raw=target.read_bytes();chg=bytes([raw[0]^1])+raw[1:];target.write_bytes(chg)
            inj.update(path=str(target.relative_to(p2.writer)),expected=sha(raw),changed=sha(chg))
        return orig_trans(state,extra,label)
    p2.transition=corrupt_old
    try:p2.publish(fx2['local'],fx2['cold'],2,archive,fx2['alloc']);raise AssertionError('cross-segment corruption accepted')
    except RuntimeError as exc:errc=str(exc)
    tip2=subprocess.run(['git','-C',str(fx2['bare']),'rev-parse','refs/heads/'+fx2['branch']],capture_output=True,text=True,check=True).stdout.strip()
    assert inj and p2.failed and p2.seq==1 and tip2==first_pub and len(p2.receipts)==1
    assert not (fx2['base']/'receipts'/'segment_00002.json').exists()
    assert p2.verify_terminal(fx2['local'],1)['terminal_complete'] is True
    ok('cross_segment_corruption_rejected',error=errc,remote_tip_unchanged=True,prior_receipt_preserved=True)
    # D v11 audit: whitelist must be enforced before push (untracked probe and late drift).
    fx4=two_seg_fixture('untracked-probe');p4=fx4['p'];p4.publish(fx4['local'],fx4['cold'],1,archive,fx4['alloc'])
    first4=p4.expected;orig_trans4=p4.transition;probe4={}
    def inject_untracked(state,extra,label):
        if state.get('phase')=='STAGED' and state.get('seq')==2:
            d=p4.writer/'data/segment_00002';d.mkdir(parents=True,exist_ok=True)
            (d/'unexpected_probe.bin').write_bytes(b'PROBE');probe4['path']='data/segment_00002/unexpected_probe.bin'
        return orig_trans4(state,extra,label)
    p4.transition=inject_untracked
    try:p4.publish(fx4['local'],fx4['cold'],2,archive,fx4['alloc']);raise AssertionError('untracked probe accepted')
    except RuntimeError as e4:err4=str(e4)
    tip4=subprocess.run(['git','-C',str(fx4['bare']),'rev-parse','refs/heads/'+fx4['branch']],capture_output=True,text=True,check=True).stdout.strip()
    assert probe4 and tip4==first4 and p4.seq==1 and p4.failed
    ok('prepush_untracked_probe_rejected',error=err4,remote_tip_unchanged=True)
    fx5=two_seg_fixture('late-drift');p5=fx5['p'];p5.publish(fx5['local'],fx5['cold'],1,archive,fx5['alloc'])
    first5=p5.expected;orig_raw5=p5.git_raw;done5=[False];inject5={}
    def late_raw(*args,cwd=None,env=None):
        out=orig_raw5(*args,cwd=cwd,env=env)
        if not done5[0] and args and args[0]=='status' and args[1:3]==('--porcelain','--untracked-files=all'):
            done5[0]=True
            p5.git('sparse-checkout','set','--no-cone','/'+pub.STATE,'/data/segment_00001/**','/data/segment_00002/**',cwd=p5.writer)
            target=next(iter(sorted((p5.writer/'data/segment_00001/objects').iterdir())))
            raw=target.read_bytes();target.write_bytes(bytes([raw[0]^1])+raw[1:])
            inject5.update(path=str(target.relative_to(p5.writer)),expected=sha(raw),changed=sha(target.read_bytes()))
        return out
    p5.git_raw=late_raw
    try:p5.publish(fx5['local'],fx5['cold'],2,archive,fx5['alloc']);raise AssertionError('late drift accepted')
    except RuntimeError as e5:err5=str(e5)
    tip5=subprocess.run(['git','-C',str(fx5['bare']),'rev-parse','refs/heads/'+fx5['branch']],capture_output=True,text=True,check=True).stdout.strip()
    assert done5[0] and inject5 and tip5==first5 and p5.seq==1 and p5.failed
    ok('prepush_late_drift_rejected',error=err5,remote_tip_unchanged=True,injected=inject5['path'])
    # P0-3 missing first receipt: disk verification must report incomplete, not memory count.
    fx3=two_seg_fixture('receipt-loss');p3=fx3['p'];p3.publish(fx3['local'],fx3['cold'],1,archive,fx3['alloc'])
    (fx3['base']/'receipts'/'segment_00001.json').unlink()
    p3.publish(fx3['local'],fx3['cold'],2,archive,fx3['alloc'])
    term3=p3.verify_terminal(fx3['local'],2);sm3=p3.summary(fx3['local'],2)
    assert term3['complete'] is False and term3['terminal_complete'] is False and term3['missing_first']==[1]
    assert term3['chain_valid'] is False and term3['present_count']==1
    assert sm3['receipt_chain']['complete'] is False and sm3['receipt_count']==1
    ok('terminal_receipt_chain_loss_rejected',missing_first=term3['missing_first'],present_count=term3['present_count'],memory_seq=p3.seq)
    # v13 resume from last PUBLISHED segment boundary with quarantine of unpublished segment.
    rzr,ur=read_source();rootr=sha(archive.raw(rzr));rsize=4;rbound=10
    rb=t/'resume_fixture';rb.mkdir();rlocal=rb/'archive';rcold=rb/'cold_archive'
    rbare=rb/'bare.git';subprocess.run(['git','init','--bare','-q',str(rbare)],check=True)
    for kk,vv in (('uploadpack.allowFilter','true'),('uploadpack.allowAnySHA1InWant','true')):
        subprocess.run(['git','-C',str(rbare),'config',kk,vv],check=True)
    rurl=rbare.as_uri();rbranch='test/uh2-i08-resume-v13';rseed=rb/'seed';rseed.mkdir()
    subprocess.run(['git','-C',str(rseed),'init','-q'],check=True)
    subprocess.run(['git','-C',str(rseed),'config','user.name','fixture'],check=True)
    subprocess.run(['git','-C',str(rseed),'config','user.email','fixture@invalid'],check=True)
    rrunid='fixture-resume-v13';rident=archive.canon(dict(schema=archive.SCHEMA,root_sha256=rootr,root_gzip_sha256=sha(rzr),segment_size=rsize))
    (rseed/'data').mkdir();(rseed/'data/STATE.json').write_bytes(pub.arc.canon(dict(schema=pub.SCHEMA,run_id=rrunid,root=rootr,phase='UNARMED',seq=0,count=0,head=sha(rident))))
    subprocess.run(['git','-C',str(rseed),'add','.'],check=True)
    subprocess.run(['git','-C',str(rseed),'-c','user.name=fixture','-c','user.email=fixture@invalid','commit','-q','-m','fixture'],check=True)
    rexp=subprocess.run(['git','-C',str(rseed),'rev-parse','HEAD'],capture_output=True,text=True,check=True).stdout.strip()
    subprocess.run(['git','-C',str(rseed),'remote','add','origin',rurl],check=True)
    subprocess.run(['git','-C',str(rseed),'push','-q','origin','HEAD:refs/heads/'+rbranch],check=True)
    rst=r.RunStorage();rreceipts=rb/'result.json.SEGMENT_RECEIPTS'
    with rst.archive_writes(archive):
        archive.ingest(rlocal,rzr,rootr,ur[:4],rsize)
        archive.begin(rcold,rzr,rootr,rsize)
    rpub=pub.Publisher(rurl,rbranch,rexp,rb/'initial_scratch',rst,rootr,rsize,rrunid,receipt_dir=rreceipts)
    rpub.publish(rlocal,rcold,1,archive,rst)
    rlast=json.loads((rreceipts/'segment_00001.json').read_bytes())
    # Add unpublished partial segment dirs to verify quarantine.
    (rlocal/'segment_00002').mkdir();(rlocal/'segment_00002'/'partial_tail.bin').write_bytes(b'TAIL')
    (rcold/'segment_00002').mkdir();(rcold/'segment_00002'/'partial_tail.bin').write_bytes(b'TAIL')
    rresult=rb/'result.json';rarchive_root=rlocal;rremote_root=rcold
    rclaim_l=rb/'claim_local.json';rclaim_r=rb/'claim_remote.json';rglobal=rb/'global_claim.json'
    ra=types.SimpleNamespace(d_admission_file='not-real',user_authorization_file='not-real',d_admission_commit='not-real',user_authorization_commit='not-real',host_identity='not-real',
        archive_root=str(rarchive_root),remote_archive_root=str(rremote_root),claim_file=str(rclaim_l),remote_claim_file=str(rclaim_r),result_file=str(rresult))
    rpaths={k:str(Path(getattr(ra,k)).resolve()) for k in r.PATH_KEYS if k!='global_claim_file'}|{'global_claim_file':str(rglobal.resolve())}
    rd=dict(run_id=rrunid,paths=rpaths);ru={};rdsha='fixture-D';rusha='fixture-U'
    rinfo=json.loads(cli(['--preflight-only']).stdout) if False else None
    # Build claims in the same layout as production without touching real global claim.
    old_budget,old_size,old_roota,old_rootgz,old_global=r.BUDGET,r.SEGMENT_SIZE,r.ROOT_SHA,r.ROOT_GZ,r.GLOBAL_CLAIM_PATH
    r.BUDGET=rbound;r.SEGMENT_SIZE=rsize;r.ROOT_SHA=rootr;r.ROOT_GZ=rb/'root.gz';r.GLOBAL_CLAIM_PATH=rglobal
    (rb/'root.gz').write_bytes(rzr)
    try:
        rclaims=dict(r.claim_core(rd,{},rdsha,rusha,sha(RUNNER.read_bytes())),timestamp_unix=1234567890)
        rcraw=canon(rclaims)+b'\n'
        for cp in (rglobal,rclaim_l,rclaim_r):
            r.create_claim(cp,rcraw)
        def tree_inventory(root):
            root=Path(root);return {str(p.relative_to(root)):sha(p.read_bytes()) for p in sorted(root.rglob('*')) if p.is_file()}
        def make_neg_copy(tag):
            nb=t/tag;nb.mkdir()
            shutil.copytree(rlocal,nb/'archive');shutil.copytree(rcold,nb/'cold_archive')
            shutil.copytree(rreceipts,nb/'result.json.SEGMENT_RECEIPTS')
            cl=nb/'claim_local.json';cr=nb/'claim_remote.json';cg=nb/'global_claim.json';res=nb/'result.json'
            na=types.SimpleNamespace(d_admission_file='not-real',user_authorization_file='not-real',d_admission_commit='not-real',user_authorization_commit='not-real',host_identity='not-real',
                archive_root=str(nb/'archive'),remote_archive_root=str(nb/'cold_archive'),claim_file=str(cl),remote_claim_file=str(cr),result_file=str(res))
            npaths={k:str(Path(getattr(na,k)).resolve()) for k in r.PATH_KEYS if k!='global_claim_file'}|{'global_claim_file':str(cg.resolve())}
            nd=dict(run_id=rrunid,paths=npaths);raw=canon(dict(r.claim_core(nd,{},rdsha,rusha,sha(RUNNER.read_bytes())),timestamp_unix=1234567890))+b'\n'
            for cp in (cg,cl,cr): r.create_claim(cp,raw)
            return nb,na,nd,cl,cr,cg,res
        # P1-B regression: invalid claim must fail before any quarantine move and leave a failure receipt.
        nb,na,nd,ncl,ncr,ncg,nres=make_neg_copy('resume_claim_neg')
        with open(ncr,'ab') as fh: fh.write(b'!')
        before_inv=tree_inventory(nb/'archive');before_cold=tree_inventory(nb/'cold_archive')
        r.GLOBAL_CLAIM_PATH=ncg
        def nreceipts(p):return [p,p.with_name(p.name+'.FAILURE_FALLBACK.json'),nb/'host_fallback.json']
        with patch.multiple(r,validate_authority=lambda *a:(nd,{},rdsha,rusha,sha(RUNNER.read_bytes())),receipt_paths=nreceipts):
            try:
                r.run_authorized(na,step_fn=lambda w:(_ for _ in ()).throw(AssertionError('native should not run')),publisher_factory=lambda *a:(_ for _ in ()).throw(AssertionError('publisher should not run')),production=False,resume=True)
                raise AssertionError('invalid resume claim accepted')
            except SystemExit as ex:assert ex.code==2
        nres_obj=json.loads(nres.read_bytes())
        assert nres_obj['state']=='FAILED' and 'resume claim' in nres_obj['error']
        assert not (nb/'result.json.RESUME_QUARANTINE').exists() and not list(nb.glob('result.json.RESUME_*.json'))
        assert tree_inventory(nb/'archive')==before_inv and tree_inventory(nb/'cold_archive')==before_cold
        ok('resume_invalid_claim_no_quarantine_failure_receipt',error=nres_obj['error'][:120],archive_unchanged=True)
        r.GLOBAL_CLAIM_PATH=rglobal
        # P1-A regression: forged receipt history must be rejected by remote history check before quarantine.
        fb,fba,fbd,fcl,fcr,fcg,fres=make_neg_copy('resume_forged_receipt')
        rp=fb/'result.json.SEGMENT_RECEIPTS'/'segment_00001.json';robj=json.loads(rp.read_bytes())
        robj['previous_published_commit']='f'*40;rp.write_bytes(canon(robj)+b'\n')
        fbefore=tree_inventory(fb/'archive');fcold=tree_inventory(fb/'cold_archive')
        callsf=[]
        def replayf(w):callsf.append(w.base.tick);raise AssertionError('native should not run')
        def factoryf(local,cold,storage):
            return pub.Publisher(rurl,rbranch,robj['published'],fb/'resume_scratch',storage,rootr,rsize,rrunid,
                                 receipt_dir=fb/'result.json.SEGMENT_RECEIPTS',resume_mode=True)
        def freceipts(p):return [p,p.with_name(p.name+'.FAILURE_FALLBACK.json'),fb/'host_fallback.json']
        r.GLOBAL_CLAIM_PATH=fcg
        with patch.multiple(r,validate_authority=lambda *a:(fbd,{},rdsha,rusha,sha(RUNNER.read_bytes())),receipt_paths=freceipts):
            try:
                r.run_authorized(fba,step_fn=replayf,publisher_factory=factoryf,production=False,resume=True)
                raise AssertionError('forged receipt history accepted')
            except SystemExit as ex:assert ex.code==2
        fobj=json.loads(fres.read_bytes())
        assert fobj['state']=='FAILED' and not callsf
        assert not (fb/'result.json.RESUME_QUARANTINE').exists() and not list(fb.glob('result.json.RESUME_*.json'))
        assert tree_inventory(fb/'archive')==fbefore and tree_inventory(fb/'cold_archive')==fcold
        ok('resume_forged_receipt_history_rejected_no_quarantine',error=fobj['error'][:120],archive_unchanged=True)
        r.GLOBAL_CLAIM_PATH=rglobal
        # Post-quarantine audit failure: failure receipt must report actual residuals/quarantine.
        ab,aba,abd,acl,acr,acg,ares=make_neg_copy('resume_audit_fail')
        with open(ab/'cold_archive'/'segment_00001'/'attempt_00001.json','ab') as fh: fh.write(b'!')
        callsa=[];rpubs_a=[]
        def replaya(w):callsa.append(1);raise AssertionError('native should not run')
        def factorya(local,cold,storage):
            pp=pub.Publisher(rurl,rbranch,rlast['published'],ab/'resume_scratch',storage,rootr,rsize,rrunid,
                             receipt_dir=ab/'result.json.SEGMENT_RECEIPTS',resume_mode=True)
            rpubs_a.append(pp);return pp
        def areceipts(p):return [p,p.with_name(p.name+'.FAILURE_FALLBACK.json'),ab/'host_fallback.json']
        r.GLOBAL_CLAIM_PATH=acg
        try:
            with patch.multiple(r,validate_authority=lambda *a:(abd,{},rdsha,rusha,sha(RUNNER.read_bytes())),receipt_paths=areceipts):
                try:
                    r.run_authorized(aba,step_fn=replaya,publisher_factory=factorya,production=False,resume=True)
                    raise AssertionError('post-quarantine audit failure accepted')
                except SystemExit as ex:assert ex.code==2
            aobj=json.loads(ares.read_bytes());asb=aobj['storage_before_receipt']
            assert aobj['state']=='FAILED' and not callsa
            assert aobj.get('resume_quarantine') and aobj.get('resume_moved_paths')
            assert Path(aobj['resume_quarantine']).is_dir() and (Path(aobj['resume_quarantine'])/'archive'/'segment_00002'/'partial_tail.bin').exists()
            assert asb['logical_bytes']>0 and asb['tracked_paths']>0 and asb['accounting_uncertain'] is True
            ok('resume_post_quarantine_failure_accounted',error=aobj['error'][:120],storage_logical_nonzero=asb['logical_bytes']>0,tracked_nonzero=asb['tracked_paths']>0,moved=len(aobj['resume_moved_paths']))
        finally:
            r.GLOBAL_CLAIM_PATH=rglobal
        # Also test forged manifest empty-file rejection at history check is impossible via valid history;
        # existing forged receipt test covers remote-history rejection.
        # Need authority validator stub using patched BUDGET/ROOT etc.
        calls2=[];rpubs=[]
        def replay2(w):
            i=w.base.cursor+1;calls2.append(i)
            assert archive.decode(ur[i-1]['attempt'])['before']==w.digest()
            return archive.uh.restore_uh2(archive.raw(ur[i-1]['boundary'])),archive.decode(archive.raw(ur[i-1]['event']))
        def factory2(local,cold,storage):
            p=pub.Publisher(rurl,rbranch,rlast['published'],rb/'resume_scratch',storage,rootr,rsize,rrunid,
                            receipt_dir=rreceipts,resume_mode=True)
            rpubs.append(p);return p
        def rreceipts_fn(p):return [p,p.with_name(p.name+'.FAILURE_FALLBACK.json'),rb/'host_fallback']
        with patch.multiple(r,validate_authority=lambda *a:(rd,ru,rdsha,rusha,sha(RUNNER.read_bytes())),receipt_paths=rreceipts_fn):
            try:
                with redirect_stdout(io.StringIO()):
                    r.run_authorized(ra,step_fn=replay2,publisher_factory=factory2,production=False,resume=True)
            except BaseException:
                print('RESUME ERR',rresult.read_text() if rresult.exists() else 'no result',file=sys.stderr)
                raise
        rrec=json.loads(rresult.read_bytes());rsm=rrec['publication_summary']
        assert rrec['state']=='PASS_FIXTURE_REPLAY_ONLY_NOT_ADMITTED' and rrec['executed'] is False
        assert rrec['resumed_from_segment']==1 and rrec['resumed_from_count']==4 and rrec['completed']==10 and rrec['attempt_count']==10
        assert calls2==[5,6,7,8,9,10] and rrec['resume_index']==1
        assert rrec['publication_terminal']['terminal_complete'] is True
        assert rsm['segment_count']==3 and rsm['receipt_count']==3 and len(list(rreceipts.iterdir()))==3
        pq=Path(rrec['resume_quarantine'])
        assert (pq/'archive'/'segment_00002'/'partial_tail.bin').read_bytes()==b'TAIL'
        assert (pq/'cold_archive'/'segment_00002'/'partial_tail.bin').read_bytes()==b'TAIL'
        assert Path(rrec['resume_journal_path']).is_file() and json.loads(Path(rrec['resume_journal_path']).read_bytes())['last_published_segment']==1
        ok('resume_from_last_published_boundary',replayed=calls2,quarantined=len(rrec['resume_moved_paths']),receipts=3,terminal=True)
    finally:
        r.BUDGET=old_budget;r.SEGMENT_SIZE=old_size;r.ROOT_SHA=old_roota;r.ROOT_GZ=old_rootgz;r.GLOBAL_CLAIM_PATH=old_global

    # D4 local measured logical/allocated accounting and pre-write refusal.
    b=t/'accounting';b.mkdir();L=b/'local';R=b/'remote';q=b/'q'
    ledger=r.RunStorage()
    with ledger.archive_writes(archive):
        archive.begin(L,r.ROOT_GZ.read_bytes(),r.ROOT_SHA,r.SEGMENT_SIZE)
        archive.begin(R,r.ROOT_GZ.read_bytes(),r.ROOT_SHA,r.SEGMENT_SIZE)
        assert ledger.logical==12126
        begin=ledger.snapshot()
        archive.mkdir(q);qbytes,_=r.persist_oversize_quarantine(q,'fixture',b'K'*10000,archive)
        assert ledger.logical==12126+qbytes and ledger.allocated>begin['allocated_bytes']
        q_snapshot=ledger.snapshot()
        ledger.claim(b/'claim.json',payload)
        assert ledger.logical==12126+qbytes+36
        seg=archive.segpath(L,1);archive.mkdir(seg);archive.persist(seg/'a.bin',b'a');archive.persist(seg/'b.bin',b'b')
        # lower cap deliberately: no additional write may occur.
        oldlimit=ledger.limit;ledger.limit=max(ledger.logical,ledger.allocated)+ledger.receipt_reserve
        try:
            try:r.mirror_segment(L,R,1,archive);raise AssertionError('mirror accepted')
            except RuntimeError as e:assert 'before write' in str(e)
            assert not archive.segpath(R,1).exists()
        finally:ledger.limit=oldlimit
    ok('begin_quarantine_claim_and_premirror',begin_logical=begin['logical_bytes'],begin_allocated=begin['allocated_bytes'],quarantine_logical=qbytes,allocated_after_quarantine=q_snapshot['allocated_bytes'],allocated_increased=q_snapshot['allocated_bytes']>begin['allocated_bytes'],before_write_refused=True)
    # Inject fault after first remote file via frozen raw persist; partial remains and is counted.
    first=archive.persist
    def inject_partial(path,data,*args,**kwargs):
        if Path(path).parent.parent==R and Path(path).name=='b.bin':
            Path(path).with_name('.b.bin.partial').write_bytes(b'b')
            raise OSError(errno.ENOSPC,'injected mirror partial')
        return first(path,data,*args,**kwargs)
    with patch.object(archive,'persist',inject_partial),ledger.archive_writes(archive):
        try:r.mirror_segment(L,R,1,archive);raise AssertionError('mirror accepted')
        except OSError as e:assert e.errno==errno.ENOSPC
    partial=archive.segpath(R,1)/'.b.bin.partial'
    assert partial.exists() and ledger.records[partial][0]==1
    ok('partial_mirror_counted_preserved',partial_bytes=ledger.records[partial][0],partial_allocated=ledger.records[partial][1],remote_prefix=True)
    # Independent local sum over tracked namespace (conservative duplicate hardlink count).
    expected_logical=expected_allocated=0
    for p in ledger.records:
        if p.exists():
            st=p.lstat()
            if p.is_file():expected_logical+=st.st_size
            expected_allocated+=st.st_blocks*512
    assert (ledger.logical,ledger.allocated)==(expected_logical,expected_allocated)
    ok('incremental_ledger_matches_rescan',matches=True)
    # v7 D4 counterexample fix: hard-link aliases share one physical inode and
    # are charged once; removing one alias leaves the other charged.
    b0=t/'inode_dedupe';b0.mkdir();fp=b0/'a';fq=b0/'b'
    fp.write_bytes(b'x'*10000);os.link(fp,fq)
    led=r.RunStorage();led.observe(fp);led.observe(fq)
    st=fp.stat();assert led.logical==st.st_size and led.allocated==st.st_blocks*512 and len(led.by_inode)==1
    fq.unlink();led.observe(fq);assert led.logical==st.st_size
    fp.unlink();led.observe(fp);assert led.logical==0 and led.allocated==0 and len(led.by_inode)==0
    ok('hardlink_inode_counted_once',logical=st.st_size,allocated=st.st_blocks*512)
    # Residual final/.partial hard-link pair after directory fsync EIO must not
    # double-charge the receipt reserve; failure receipt remains writable.
    b=t/'hardlink_reserve';b.mkdir()
    hp=b/'quarantine.chunk_00000.bin';hpart=b/('.'+hp.name+'.partial')
    hdata=b'q'*(2<<20);reserve=r.RECEIPT_RESERVE
    v=os.statvfs(b);block=max(4096,v.f_frsize,v.f_bsize)
    proj=((len(hdata)+block-1)//block)*block+2*block
    allocated_dir=b.stat().st_blocks*512
    ledger=r.RunStorage(limit=allocated_dir+proj+reserve)
    with patch.object(archive,'fsync_dir',side_effect=OSError(errno.EIO,'fixture fsync after hard-link')),ledger.archive_writes(archive):
        try:archive.persist(hp,hdata);raise AssertionError('persist hardlink accepted')
        except OSError as e:assert e.errno==errno.EIO
    assert hp.exists() and hpart.exists() and hp.stat().st_ino==hpart.stat().st_ino and hp.stat().st_nlink==2
    assert hp.read_bytes()==hdata
    hsnap=ledger.snapshot()
    assert hsnap['logical_bytes']<ledger.limit and hsnap['allocated_bytes']<ledger.limit
    targets=[b/'result',b/'fallback',b/'host_fixture_fallback']
    with patch.object(r,'receipt_paths',return_value=targets):
        htarget,herrors=r.persist_failure_receipt(targets[0],{'state':'FAILED','error':'fixture_hardlink'},storage=ledger)
    assert Path(htarget)==targets[0] and herrors==[] and json.loads(Path(htarget).read_bytes())['state']=='FAILED'
    ok('hardlink_residual_reserve_usable',logical=hsnap['logical_bytes'],allocated=hsnap['allocated_bytes'],limit=ledger.limit,receipt_errors=len(herrors),aliases_nlink=hp.stat().st_nlink)
    b=t/'cap';b.mkdir();tight=r.RunStorage(limit=8192,receipt_reserve=1024)
    try:tight.claim(b/'tiny',b'x');raise AssertionError('allocation prediction accepted')
    except RuntimeError as e:assert 'before write' in str(e) and not (b/'tiny').exists()
    ok('allocated_prediction_prewrite_refusal',logical_candidate=1,path_absent=True)
    # v19 production tree-cache and recovery tests (synthetic file://, zero native).
    def cache_fixture(tag,n_units=8,loose=False):
        rzc,uc=read_source(); rootc=sha(archive.raw(rzc)); sz=4
        b=t/tag; b.mkdir(); barec=b/'bare.git'
        subprocess.run(['git','init','--bare','-q',str(barec)],check=True)
        cfg=[('uploadpack.allowFilter','true'),('uploadpack.allowAnySHA1InWant','true')]
        if loose: cfg += [('receive.unpackLimit','999999'),('transfer.unpackLimit','1')]
        for kk,vv in cfg: subprocess.run(['git','-C',str(barec),'config',kk,vv],check=True)
        sc=b/'scratch'; sc.mkdir(); loc=b/'local'; cod=b/'cold'; recd=b/'receipts'
        st=r.RunStorage(bounded_scratch_root=sc,bounded_scratch_cap=64<<20)
        with st.archive_writes(archive):
            archive.ingest(loc,rzc,rootc,uc[:n_units],sz)
            _,initc=archive.begin(cod,rzc,rootc,sz)
        runid='fixture-v19-'+tag; branchc='run/uh2-origin200-'+runid
        def make_pub(scratch,storage,receipt_dir,initial_head=initc):
            pp=pub.Publisher(r.PUBLICATION_URL,branchc,None,scratch/'work',storage,rootc,sz,runid,
                             allow_production=True,initial_state_head=initial_head,receipt_dir=receipt_dir)
            og=pp.git
            def lg(*args,cwd=None,env=None):
                a=[barec.as_uri() if x==r.PUBLICATION_URL else x for x in args]
                if 'commit' in a:
                    e=dict(os.environ if env is None else env,GIT_AUTHOR_DATE='2000-01-01T00:00:00+0000',GIT_COMMITTER_DATE='2000-01-01T00:00:00+0000')
                    return og(*a,cwd=cwd,env=e)
                return og(*a,cwd=cwd,env=env)
            pp.git=lg; return pp
        return dict(b=b,bare=barec,scratch=sc,local=loc,cold=cod,receipts=recd,storage=st,root=rootc,size=sz,
                    runid=runid,branch=branchc,initial=initc,make_pub=make_pub)
    # Cache mode positive: two segments; cache contains commits/trees but no payload blobs;
    # each cold/final checkout uses its own fresh repo and expected base commit.
    fx=cache_fixture('v19-cache-pos'); p=fx['make_pub'](fx['scratch'],fx['storage'],fx['receipts'])
    initc=p.initialize(); assert p.cache_path.is_dir() and p.cache_base==initc
    fresh_calls=[]; orig_fresh=p.fresh
    def log_fresh(d,expected,seg,base=None):
        fresh_calls.append((d.name,expected,base)); return orig_fresh(d,expected,seg,base=base)
    p.fresh=log_fresh
    p.publish(fx['local'],fx['cold'],1,archive,fx['storage'])
    p.publish(fx['local'],fx['cold'],2,archive,fx['storage'])
    assert len(p.receipts)==2 and p.seq==2 and p.count==8 and p.cache_base==p.expected
    assert [c[0] for c in fresh_calls]==['writer','cold','final','writer','cold','final']
    assert fresh_calls[0]==('writer',initc,initc)
    assert fresh_calls[1][0]=='cold' and fresh_calls[1][2]==initc
    assert fresh_calls[2][0]=='final' and fresh_calls[2][2]==initc
    pub1=fresh_calls[2][1]
    assert fresh_calls[3]==('writer',pub1,pub1)
    assert fresh_calls[4][0]=='cold' and fresh_calls[4][2]==pub1
    assert fresh_calls[5][0]=='final' and fresh_calls[5][2]==pub1
    objtypes=subprocess.run(['git','-C',str(p.cache_path),'cat-file','--batch-all-objects','--batch-check=%(objecttype)'],capture_output=True,text=True,check=True).stdout.split()
    assert objtypes and 'blob' not in objtypes
    la=archive.audit(fx['local'],fx['root'],8,p.head); ra=archive.audit(fx['cold'],fx['root'],8,p.head)
    assert la==ra and p.verify_terminal(fx['local'],2)['terminal_complete']
    ok('v19_production_cache_multisegment',cache_types=sorted(set(objtypes)),fresh_calls=len(fresh_calls),receipts=2,terminal=True)
    # Cache mode remote payload corruption after STAGED / PUBLISHED push must be rejected by final fresh checkout.
    atk={}
    for mode in ('pre','post'):
        fxa=cache_fixture('v19-cache-atk-'+mode,loose=True)
        pa=fxa['make_pub'](fxa['scratch'],fxa['storage'],fxa['receipts']); pa.initialize()
        pa.publish(fxa['local'],fxa['cold'],1,archive,fxa['storage'])
        before_base=pa.cache_base
        orig_trans=pa.transition; used={}
        def corrupt_remote(tree):
            out=subprocess.run(['git','-C',str(fxa['bare']),'ls-tree','-r','-z',tree,'--','data/segment_00002/objects'],capture_output=True,check=True).stdout
            recs=[x for x in out.split(b'\0') if x]; meta,_,pathx=recs[0].partition(b'\t'); oid=meta.split()[2].decode()
            obj=fxa['bare']/'objects'/oid[:2]/oid[2:]
            if not obj.exists(): raise RuntimeError('expected loose remote blob for fixture')
            raw=obj.read_bytes(); new=zlib.compress(b'blob 1\0X')
            obj.chmod(0o644); obj.write_bytes(new)
            used.update(oid=oid,path=pathx.decode(),old_sha=sha(raw),new_sha=sha(new))
        def trans_a(state,extra,label):
            if state.get('phase')=='PUBLISHED' and state.get('seq')==2 and mode=='pre':
                tip=subprocess.run(['git','-C',str(fxa['bare']),'rev-parse','refs/heads/'+fxa['branch']],capture_output=True,text=True,check=True).stdout.strip()
                corrupt_remote(tip)
            out=orig_trans(state,extra,label)
            if state.get('phase')=='PUBLISHED' and state.get('seq')==2 and mode=='post': corrupt_remote(out)
            return out
        pa.transition=trans_a
        try:
            pa.publish(fxa['local'],fxa['cold'],2,archive,fxa['storage']); raise AssertionError('corrupted remote accepted '+mode)
        except RuntimeError as ea:
            assert 'checkout exit=128' in str(ea)
        assert used and pa.failed and pa.seq==1 and pa.cache_base==before_base
        assert not (fxa['receipts']/'segment_00002.json').exists()
        atk[mode]=dict(error='checkout exit=128',oid=used['oid'],cache_base_unchanged=True)
    ok('v19_cache_payload_corruption_rejected',**atk)
    # Recovery positive: segment2 PUBLISHED remote exists without receipt after injected final-fetch
    # failure; new publisher verifies remote chain/manifest/payload, appends recovery receipt and
    # continues with segment3 using the recovered cache/expected state.
    fxr=cache_fixture('v19-recovery-pos',n_units=8); pr=fxr['make_pub'](fxr['scratch'],fxr['storage'],fxr['receipts'])
    pr.initialize(); pr.publish(fxr['local'],fxr['cold'],1,archive,fxr['storage'])
    orig_freshr=pr.fresh
    def fail_final(d,expected,seg,base=None):
        if d.name=='final': raise RuntimeError('Git operation failed: fetch exit=128')
        return orig_freshr(d,expected,seg,base=base)
    pr.fresh=fail_final
    try:
        pr.publish(fxr['local'],fxr['cold'],2,archive,fxr['storage']); raise AssertionError('injected final failure accepted')
    except RuntimeError as er: assert 'fetch exit=128' in str(er)
    assert pr.failed and pr.seq==1
    r1p=fxr['receipts']/'segment_00001.json'; r1=json.loads(r1p.read_bytes())
    chain1=sha(r1p.read_bytes()); init_head1=r1['previous_published_commit']
    tip2=subprocess.run(['git','-C',str(fxr['bare']),'rev-parse','refs/heads/'+fxr['branch']],capture_output=True,text=True,check=True).stdout.strip()
    st2=json.loads(subprocess.run(['git','-C',str(fxr['bare']),'show',tip2+':data/STATE.json'],capture_output=True,text=True,check=True).stdout)
    staged2=subprocess.run(['git','-C',str(fxr['bare']),'rev-parse',tip2+'^'],capture_output=True,text=True,check=True).stdout.strip()
    prev2=subprocess.run(['git','-C',str(fxr['bare']),'rev-parse',staged2+'^'],capture_output=True,text=True,check=True).stdout.strip()
    assert prev2==r1['published']
    exp=dict(remote_state=st2,remote_published_commit=tip2,remote_staged_commit=staged2,remote_previous_published_commit=prev2)
    sc2=fxr['b']/'scratch2'; sc2.mkdir(); st2r=r.RunStorage(bounded_scratch_root=sc2,bounded_scratch_cap=64<<20)
    rec2dir=fxr['b']/'receipts2'; rec2dir.mkdir(); shutil.copyfile(r1p,rec2dir/'segment_00001.json')
    scbad=fxr['b']/'scratch_bad'; scbad.mkdir(); stbad=r.RunStorage(bounded_scratch_root=scbad,bounded_scratch_cap=64<<20)
    pbad=fxr['make_pub'](scbad,stbad,rec2dir)
    # Wrong expected published commit must be rejected before mutation.
    bad=dict(exp,remote_published_commit='0'*40)
    try:pbad.recover_published(fxr['local'],fxr['cold'],2,bad,r1,chain1,init_head1);raise AssertionError('wrong recovery remote accepted')
    except RuntimeError as eb: assert 'remote tip mismatch' in str(eb)
    pr2=fxr['make_pub'](sc2,st2r,rec2dir)
    rinfo=pr2.recover_published(fxr['local'],fxr['cold'],2,exp,r1,chain1,init_head1)
    assert rinfo['segment']==2 and rinfo['count']==8 and rinfo['restored_bytes']>0 and rinfo['source_files']>0
    rec=dict(segment=rinfo['segment'],count=rinfo['count'],head=rinfo['head'],manifest_sha256=rinfo['manifest_sha256'],
             staged=rinfo['staged_commit'],published=rinfo['published_commit'],previous_published_commit=rinfo['previous_published_commit'],
             source_files=rinfo['source_files'],restored_bytes=rinfo['restored_bytes'],initial_publication_storage=None,
             recovery=dict(schema=r.RECOVERY_RECEIPT_SCHEMA))
    rp2,rd2,rec2=pub.append_segment_receipt(rec2dir,rec,chain1,st2r); pr2.finalize_recovered(fxr['local'],rec2,rp2,rd2)
    assert pr2.seq==2 and pr2.count==8 and pr2.receipts and pr2.receipts[-1]['recovery']['schema']==r.RECOVERY_RECEIPT_SCHEMA
    # construct segment3 local files from a complete deterministic ingest into a separate root
    allbase2=fxr['b']/'all_local2'; rzb,ub=read_source()
    with st2r.archive_writes(archive): archive.ingest(allbase2,rzb,fxr['root'],ub[:10],4)
    shutil.copytree(allbase2/'segment_00003',fxr['local']/'segment_00003')
    pr2.publish(fxr['local'],fxr['cold'],3,archive,st2r)
    la2=archive.audit(fxr['local'],fxr['root'],10,pr2.head); ra2=archive.audit(fxr['cold'],fxr['root'],10,pr2.head)
    assert la2==ra2 and pr2.verify_terminal(fxr['local'],3)['terminal_complete']
    vrrec=pub.verify_receipt_files(rec2dir,fxr['local'],3,4,init_head1,pr2.receipt_chain_head)
    assert vrrec['complete'] and (rec2dir/'segment_00002.json').read_bytes()==canon(rec2)+b'\n'
    ok('v19_recovery_verify_and_continue',recovered_segment=2,restored_bytes=rinfo['restored_bytes'],source_files=rinfo['source_files'],terminal=True,receipt_segments=3)
    # Full runner recovery mode end-to-end on a synthetic v18-style failed final fetch:
    # new claims/journal/receipt chain, old v18 failure artifacts preserved, continuation to budget.
    fxrun=cache_fixture('v19-runrec',n_units=8); b=fxrun['b']
    olddir=b/'v18old'; olddir.mkdir(); newdir=b/'v19new'; newdir.mkdir(); hostdir=b/'host'; hostdir.mkdir()
    prun=fxrun['make_pub'](fxrun['scratch'],fxrun['storage'],fxrun['receipts']); prun.initialize()
    prun.publish(fxrun['local'],fxrun['cold'],1,archive,fxrun['storage'])
    orig_fr=prun.fresh
    def fail_fr(d,expected,seg,base=None):
        if d.name=='final': raise RuntimeError('Git operation failed: fetch exit=128')
        return orig_fr(d,expected,seg,base=base)
    prun.fresh=fail_fr
    try:
        prun.publish(fxrun['local'],fxrun['cold'],2,archive,fxrun['storage']); raise AssertionError('run fixture fail not injected')
    except RuntimeError: pass
    assert prun.failed and prun.seq==1 and not (fxrun['receipts']/'segment_00002.json').exists()
    r1p=fxrun['receipts']/'segment_00001.json'; r1=json.loads(r1p.read_bytes()); chain1=sha(r1p.read_bytes())
    tip2=subprocess.run(['git','-C',str(fxrun['bare']),'rev-parse','refs/heads/'+fxrun['branch']],capture_output=True,text=True,check=True).stdout.strip()
    staged2=subprocess.run(['git','-C',str(fxrun['bare']),'rev-parse',tip2+'^'],capture_output=True,text=True,check=True).stdout.strip()
    prev2=subprocess.run(['git','-C',str(fxrun['bare']),'rev-parse',staged2+'^'],capture_output=True,text=True,check=True).stdout.strip()
    st2=json.loads(subprocess.run(['git','-C',str(fxrun['bare']),'show',tip2+':data/STATE.json'],capture_output=True,text=True,check=True).stdout)
    oldres_path=olddir/'result.json'; oldclaims={'global':str(olddir/'claim_global.json'),'local':str(olddir/'claim_local.json'),'remote':str(olddir/'claim_remote.json')}
    v18_runner='1'*64; v18_d='2'*64; v18_u='3'*64
    oldres=dict(schema='u1r-uh2-origin200-long-result-v1',state='FAILED',executed=False,
        error='Git operation failed: fetch exit=128',error_type='RuntimeError',completed=8,attempt_count=8,
        runner_sha256=v18_runner,d_admission_sha256=v18_d,user_authorization_sha256=v18_u,run_id=fxrun['runid'],
        budget_transitions=10,host_identity=r.actual_host_identity(),production_scope=r.PRODUCTION_SCOPE,
        publication_url=r.PUBLICATION_URL,publication_branch=fxrun['branch'],publication_mode=r.PUBLICATION_MODE,
        capacity_policy=r.CAPACITY_POLICY,resume_policy=r.RESUME_POLICY,publication_uncertain=True,
        claim_global_sha256='',claim_local_sha256='',claim_remote_sha256='',
        publication_summary=dict(last_segment=1,receipt_count=1,chain_head=chain1,last_published_count=4,
            last_published_commit=r1['published'],last_head=r1['head'],last_manifest_sha256=r1['manifest_sha256'],
            receipt_chain=dict(complete=True,last_segment=1,chain_head=chain1)),
        segment_payload_local_bytes=5000,segment_payload_mirror_bytes=4000,storage_before_receipt={})
    oldbound=dict(archive_root=str(fxrun['local']),remote_archive_root=str(fxrun['cold']),
        claim_file=oldclaims['local'],remote_claim_file=oldclaims['remote'],result_file=str(oldres_path),
        global_claim_file=oldclaims['global'])
    oldclaim=dict(schema='u1r-uh2-origin200-long-claim-v1',state='DURABLY_CLAIMED_BEFORE_FIRST_CALL',
        runner_sha256=v18_runner,d_admission_sha256=v18_d,user_authorization_sha256=v18_u,root_sha256=fxrun['root'],
        budget_transitions=10,host_identity=r.actual_host_identity(),run_id=fxrun['runid'],bound_paths=oldbound,
        one_shot_consumed=True,no_retry_after_interruption=True,timestamp_unix=123.0)
    oldclaim_raw=canon(oldclaim)+b'\n'; ocsha=sha(oldclaim_raw)
    for pth in oldclaims.values(): Path(pth).write_bytes(oldclaim_raw)
    oldres['claim_global_sha256']=oldres['claim_local_sha256']=oldres['claim_remote_sha256']=ocsha
    oldres_raw=canon(oldres)+b'\n'; oldres_path.write_bytes(oldres_raw)
    rdrec=dict(schema=r.RECOVERY_SCHEMA,v18_result_file=str(oldres_path),v18_result_sha256=sha(oldres_raw),
        v18_claim_files=oldclaims,v18_claim_sha256=ocsha,v18_receipts_dir=str(fxrun['receipts']),
        v18_receipt_count=1,v18_receipt_chain_head=chain1,v18_last_receipt_sha256=chain1,
        v18_runner_sha256=v18_runner,v18_d_admission_sha256=v18_d,v18_user_authorization_sha256=v18_u,
        failed_segment=2,failed_count=8,failed_attempt_count=8,remote_published_commit=tip2,
        remote_staged_commit=staged2,remote_previous_published_commit=prev2,remote_state=st2)
    newcl=newdir/'claim_local.json'; newcr=newdir/'claim_remote.json'; newglob=newdir/'global_claim.json'
    newres=newdir/'result.json'
    newpaths=dict(archive_root=str(fxrun['local']),remote_archive_root=str(fxrun['cold']),claim_file=str(newcl),
        remote_claim_file=str(newcr),result_file=str(newres),global_claim_file=str(newglob))
    drec=dict(run_id=fxrun['runid'],paths=newpaths,recovery=rdrec,production_scope=r.PRODUCTION_SCOPE,
        publication_url=r.PUBLICATION_URL,publication_branch=fxrun['branch'],publication_mode=r.PUBLICATION_MODE,
        capacity_policy=r.CAPACITY_POLICY,resume_policy=r.RESUME_POLICY)
    urec=dict(drec,authorized=True)
    arec=types.SimpleNamespace(d_admission_file='x',user_authorization_file='x',d_admission_commit='x',
        user_authorization_commit='x',host_identity='x',archive_root=str(fxrun['local']),
        remote_archive_root=str(fxrun['cold']),claim_file=str(newcl),remote_claim_file=str(newcr),result_file=str(newres))
    def rfrec(local_arg,remote_arg,stc):
        return fxrun['make_pub'](Path(stc.bounded_scratch_root),stc,newdir/'result.json.SEGMENT_RECEIPTS')
    rec_units=read_source()[1]
    def steprec(w):
        i=w.base.cursor+1
        assert archive.decode(rec_units[i-1]['attempt'])['before']==w.digest()
        return archive.uh.restore_uh2(archive.raw(rec_units[i-1]['boundary'])),archive.decode(archive.raw(rec_units[i-1]['event']))
    oldg=(r.BUDGET,r.SEGMENT_SIZE,r.ROOT_SHA,r.ROOT_GZ,r.GLOBAL_CLAIM_PATH,r.HOST_RECEIPT_DIR,r.validate_authority)
    (b/'root.gz').write_bytes(read_source()[0])
    scratch_path=newres.with_name(newres.name+'.PUBLISH_SCRATCH')
    try:
        r.BUDGET=10; r.SEGMENT_SIZE=4; r.ROOT_SHA=fxrun['root']; r.ROOT_GZ=b/'root.gz'
        r.HOST_RECEIPT_DIR=hostdir
        # D v19 P1 regressions: run BEFORE the positive continuation so archives are
        # still at the failed-segment prefix count; remote verification failure must
        # happen BEFORE new claims, preserve validated old-prefix accounting, and
        # keep publication_uncertain=true.
        bad_dir=b/'v19bad'; bad_dir.mkdir(); bad_res=bad_dir/'result.json'
        bcl=bad_dir/'claim_local.json'; bcr=bad_dir/'claim_remote.json'; bglob=bad_dir/'global_claim.json'
        badpaths=dict(archive_root=str(fxrun['local']),remote_archive_root=str(fxrun['cold']),claim_file=str(bcl),
            remote_claim_file=str(bcr),result_file=str(bad_res),global_claim_file=str(bglob))
        rd_badrec=dict(rdrec,remote_published_commit='0'*40)
        d_badrec=dict(drec,paths=badpaths,recovery=rd_badrec); u_badrec=dict(d_badrec,authorized=True)
        a_badrec=types.SimpleNamespace(d_admission_file='x',user_authorization_file='x',d_admission_commit='x',
            user_authorization_commit='x',host_identity='x',archive_root=str(fxrun['local']),
            remote_archive_root=str(fxrun['cold']),claim_file=str(bcl),remote_claim_file=str(bcr),result_file=str(bad_res))
        r.GLOBAL_CLAIM_PATH=bglob
        r.validate_authority=lambda *a:(d_badrec,u_badrec,sha(canon(d_badrec)),sha(canon(u_badrec)),sha(RUNNER.read_bytes()))
        badscratch=bad_res.with_name(bad_res.name+'.PUBLISH_SCRATCH')
        try:
            with redirect_stdout(io.StringIO()):
                r.run_authorized(a_badrec,step_fn=steprec,publisher_factory=lambda l,rm,stc:fxrun['make_pub'](Path(stc.bounded_scratch_root),stc,bad_dir/'result.json.SEGMENT_RECEIPTS'),production=True,recovery=True)
            raise AssertionError('wrong remote recovery accepted')
        except SystemExit as ebad:
            assert ebad.code==2
        finally:
            if os.path.lexists(badscratch): subprocess.run(['umount',str(badscratch)],capture_output=True)
        bres=json.loads(bad_res.read_bytes())
        assert bres['state']=='FAILED' and bres['error']=='recovery remote tip mismatch',bres.get('error')
        assert bres['completed']==8 and bres['attempt_count']==8
        assert bres['segment_payload_local_bytes']==5000 and bres['segment_payload_mirror_bytes']==4000
        assert bres['publication_uncertain'] is True
        assert bres.get('recovered_segment')==2 and bres.get('recovered_count')==8
        assert bres['claim_status']=={'global':'NOT_ATTEMPTED','local':'NOT_ATTEMPTED','remote':'NOT_ATTEMPTED'}
        assert not any(os.path.lexists(p) for p in (bcl,bcr,bglob)) and not (bad_dir/'result.json.SEGMENT_RECEIPTS').exists()
        ok('v19_recovery_failure_accounting_no_claims',completed=bres['completed'],local_bytes=bres['segment_payload_local_bytes'],mirror_bytes=bres['segment_payload_mirror_bytes'],publication_uncertain=bres['publication_uncertain'],new_claims_absent=True)
        # Positive recovery and continuation to 10-step synthetic budget.
        r.GLOBAL_CLAIM_PATH=newglob
        r.validate_authority=lambda *a:(drec,urec,sha(canon(drec)),sha(canon(urec)),sha(RUNNER.read_bytes()))
        try:
            with redirect_stdout(io.StringIO()):
                r.run_authorized(arec,step_fn=steprec,publisher_factory=rfrec,production=True,recovery=True)
        except SystemExit:
            if newres.exists(): print('RECOVERY TEST FAIL',newres.read_text()[:4000],file=sys.stderr)
            raise
        recj=json.loads(newres.read_bytes())
        assert recj['state']=='PASS_PRODUCTION_MECHANICS_FIXTURE_NOT_ADMITTED' and recj['executed'] is False
        assert recj['completed']==10 and recj['attempt_count']==10 and recj['recovery_receipt_path'].endswith('segment_00002.json')
        assert recj['publication_summary']['segment_count']==3 and recj['publication_summary']['receipt_count']==3
        assert recj['publication_terminal']['terminal_complete'] and newres.with_name(newres.name+'.RECOVERY_JOURNAL.json').is_file()
        vrr=pub.verify_receipt_files(newdir/'result.json.SEGMENT_RECEIPTS',fxrun['local'],3,4,r1['previous_published_commit'],recj['publication_summary']['chain_head'])
        assert vrr['complete'] and oldres_path.read_bytes()==oldres_raw
        ok('v19_recovery_runner_end_to_end',completed=recj['completed'],segments=3,terminal=True,old_evidence_preserved=True)
    finally:
        r.BUDGET,r.SEGMENT_SIZE,r.ROOT_SHA,r.ROOT_GZ,r.GLOBAL_CLAIM_PATH,r.HOST_RECEIPT_DIR,r.validate_authority=oldg
        if os.path.lexists(scratch_path): subprocess.run(['umount',str(scratch_path)],capture_output=True)
        badsp=b/'v19bad'/'result.json.PUBLISH_SCRATCH'
        if os.path.lexists(badsp): subprocess.run(['umount',str(badsp)],capture_output=True)
    # Recovery runtime rejects tampered old result bytes before any claims/remote work.
    badold=t/'v19_bad_v18_result.json'; badold.write_bytes(b'{"state":"FAILED"}')
    rd_bad=dict(schema=r.RECOVERY_SCHEMA,v18_result_file=str(badold),v18_result_sha256='0'*64)
    try:
        r.validate_recovery_runtime(rd_bad,dict(run_id='synthetic-only-0001',paths={}),object(),t/'v19_new_result.json',archive)
        raise AssertionError('tampered v18 result accepted')
    except RuntimeError as et: assert 'hash mismatch' in str(et)
    d_rs=dict(run_id='x',recovery=dict(schema='x'));u_rs=dict(run_id='x')
    try:
        r.validate_recovery_scope(d_rs,u_rs); raise AssertionError('mismatched recovery accepted')
    except SystemExit: pass
    d_rs2=dict(run_id='x',recovery=dict(schema='wrong'));u_rs2=dict(run_id='x',recovery=dict(schema='wrong'))
    try:
        r.validate_recovery_scope(d_rs2,u_rs2); raise AssertionError('bad schema accepted')
    except SystemExit: pass
    ok('v19_recovery_tamper_and_scope_rejected',result_hash_rejected=True,scope_schema_rejected=True)
    # v20 fast anchored non-replay archive verifier equivalence and tamper checks.
    rzf,uf=read_source(); rootf=sha(archive.raw(rzf)); fbase=t/'v20_fast_archive'
    with r.RunStorage().archive_writes(archive):
        ing=archive.ingest(fbase,rzf,rootf,uf[:10],4)
    fa=r.fast_archive_verify(fbase,rootf,10,ing['head'],archive,expected_segment_size=4)
    au=archive.audit(fbase,rootf,10,ing['head'])
    assert fa['verified']==au['verified']==10 and fa['closed']==au['closed']==10
    assert fa['head']==au['head']==ing['head'] and fa['fields']==au['fields'] and fa['end_checkpoint_sha256']==au['end_checkpoint_sha256']
    assert fa['tail'] is None and fa['terminal']=='COMPLETE_ANCHORED' and fa['summary']['files_verified']==40
    # Extra file rejected.
    extra=fbase/'segment_00001'/'unexpected.bin'; extra.write_bytes(b'X')
    try:r.fast_archive_verify(fbase,rootf,10,ing['head'],archive,expected_segment_size=4);raise AssertionError('extra archive file accepted')
    except RuntimeError as ef: assert 'inventory' in str(ef) or 'unexpected' in str(ef)
    extra.unlink()
    # One changed payload byte rejected by CLOSE SHA256.
    tgt=fbase/'segment_00002'/'attempt_00005.json';rawt=tgt.read_bytes()
    tgt.write_bytes(bytes([rawt[0]^1])+rawt[1:])
    try:r.fast_archive_verify(fbase,rootf,10,ing['head'],archive,expected_segment_size=4);raise AssertionError('tampered archive byte accepted')
    except RuntimeError as ef2: assert 'entry bytes/sha' in str(ef2)
    tgt.write_bytes(rawt)
    assert r.fast_archive_verify(fbase,rootf,10,ing['head'],archive,expected_segment_size=4)['head']==ing['head']
    ok('v20_fast_archive_verify_equivalence_and_tamper',fields=fa['fields'],end_checkpoint=fa['end_checkpoint_sha256'],extra_rejected=True,tamper_rejected=True)
    assert not os.path.lexists(real_global)
    trace=log.read_text().splitlines();assert trace and all(x=='ARMED' for x in trace),trace
    result=dict(schema='uh2-origin200-long-runner-v20-host-preflight/v1',runner_sha256=info['runner_sha256'],static_preflight=info,
                tests=results,test_count=len(results),guard_armed=len(trace),guard_forbidden=0,guard_log=trace,guard_sha256=sha(GUARD_SOURCE.encode()),
                native_calls=0,real_global_claim_created=False,external_admission=False,
                limits=['synthetic Git identity only','local allocation prediction not universal filesystem proof','no true remote storage/quota/ENOSPC','no cross-host claim','no full run','name-based guard not universal proof','limited single-host cooperative scope candidate; native execute still hard-blocked pending D/user'])
    (HERE/'uh2_origin200_long_runner_v20_preflight_result.json').write_bytes(canon(result)+b'\n')
    print('runner',info['runner_sha256'],'tests',len(results),'guard_armed',len(trace),'native_calls=0')
    sys.settrace(None)
