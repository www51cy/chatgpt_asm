#!/usr/bin/env python3
"""V8 host-only preflight. No native step, no genuine credentials or claim."""
import errno, hashlib, json, os, shutil, subprocess, sys, tempfile, types
from pathlib import Path
from unittest.mock import patch

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
RUNNER=HERE/'uh2_origin200_long_runner.py'
EXPECTED_RUNNER_SHA256='8690d8eccff3224e7f186d941465408eb4e356eca71abaedb9f68504ea0d33a5'
GUARD_SOURCE=r'''import os,sys
def rec(s):
    with open(os.environ["UH2_V6_GUARD_LOG"],"a") as f: f.write(s+"\n")
def guard(frame,event,arg):
    if event=="call" and "/u1r/" in frame.f_code.co_filename.replace("\\","/"):
        n=frame.f_code.co_name
        if n.startswith(("step","advance","evolve","_evolve","prepare","_prepare")) or n in ("_successor","physical","_physical","step_law","_input_one","input_one","age_one","gate_one","widened","_decoded_expression","_formation_permit","shared_prepare"):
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
    assert v.get('production_fields_ready') is False and v.get('missing_production_fields')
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
               publication_mode=r.PUBLICATION_MODE, capacity_policy=r.CAPACITY_POLICY)
    uprod=dict(U, production_scope=r.PRODUCTION_SCOPE, publication_branch=dprod['publication_branch'],
               capacity_policy=r.CAPACITY_POLICY)
    try:
        r.validate_production_scope(dprod,uprod)
        scope_ok=True
    except SystemExit:
        scope_ok=False
    assert scope_ok
    badprod=dict(dprod); badprod['publication_branch']='run/uh2-origin200-wrong-run'
    try:r.validate_production_scope(badprod,uprod);raise AssertionError('bad production branch accepted')
    except SystemExit as e:assert 'BLOCKED_NOT_ADMITTED' in str(e)
    try:r.validate_production_scope(dprod,U);raise AssertionError('user missing production fields accepted')
    except SystemExit as e:assert 'BLOCKED_NOT_ADMITTED' in str(e)
    ok('production_scope_fields_required')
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
    def prod_step(w): events.append('step'); raise RuntimeError('FAKE_STEP_PROD')
    with patch.object(r,'receipt_paths',receipts),patch.object(r.shutil,'disk_usage',return_value=fake_disk):
        try:r.run_authorized(a,step_fn=prod_step,publisher_factory=lambda l,rm,s:FakePublisher(),production=True);raise AssertionError('production fake not stopped')
        except SystemExit as e:assert e.code==2
    rec=json.loads(Path(a.result_file).read_bytes())
    assert events==['initialize','step'] and rec['state']=='FAILED' and rec['production_mode'] is True
    assert rec['publication_branch']==dprod['publication_branch'] and rec['capacity_policy']==r.CAPACITY_POLICY
    ok('production_initialize_before_first_step',sequence=events,publication_uncertain=rec['publication_uncertain'])
    # Adapter production interface constraints (no network).
    import uh2_i08_segment_publication as pub
    p0=t/'pub_interface'; st0=r.RunStorage()
    try:
        pub.Publisher(r.PUBLICATION_URL,'test/uh2-i08-x',None,p0,st0,r.ROOT_SHA,r.SEGMENT_SIZE,'run-test01',allow_production=True,initial_state_head='a'*64)
        raise AssertionError('test ref accepted as production')
    except RuntimeError as e:assert 'production ref pattern' in str(e)
    pdir=t/'pub_prod_interface'
    bare=t/'pub_prod_local.git'
    subprocess.run(['git','init','--bare','-q',str(bare)],check=True)
    for k,v in (('uploadpack.allowFilter','true'),('uploadpack.allowAnySHA1InWant','true')):
        subprocess.run(['git','-C',str(bare),'config',k,v],check=True)
    init_head=sha(b'fixture-initial-state-head')
    pp=pub.Publisher(r.PUBLICATION_URL,'run/uh2-origin200-run-test01',None,pdir,st0,r.ROOT_SHA,r.SEGMENT_SIZE,'run-test01',allow_production=True,initial_state_head=init_head)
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
    ok('publisher_production_initialize_local_fixture',branch_head=branch_head,state_phase=st['phase'],init_snapshot=pp.init_snapshot['logical_bytes'])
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
    assert not os.path.lexists(real_global)
    trace=log.read_text().splitlines();assert trace and all(x=='ARMED' for x in trace),trace
    result=dict(schema='uh2-origin200-long-runner-v9-host-preflight/v1',runner_sha256=info['runner_sha256'],static_preflight=info,
                tests=results,test_count=len(results),guard_armed=len(trace),guard_forbidden=0,guard_log=trace,guard_sha256=sha(GUARD_SOURCE.encode()),
                native_calls=0,real_global_claim_created=False,external_admission=False,
                limits=['synthetic Git identity only','local allocation prediction not universal filesystem proof','no true remote storage/quota/ENOSPC','no cross-host claim','no full run','name-based guard not universal proof','limited single-host cooperative scope candidate; native execute still hard-blocked pending D/user'])
    (HERE/'uh2_origin200_long_runner_v9_preflight_result.json').write_bytes(canon(result)+b'\n')
    print('runner',info['runner_sha256'],'tests',len(results),'guard_armed',len(trace),'native_calls=0')
    sys.settrace(None)
