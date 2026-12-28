"""Independent D counterexamples: no natural calls, no claim/real authority/publication.
The only Git endpoint is a scratch-local file:// bare repo, test branch only.
"""
import sys,os,hashlib,json,copy,subprocess,io
from pathlib import Path
from contextlib import redirect_stdout
from unittest.mock import patch
from tempfile import TemporaryDirectory
from types import SimpleNamespace
HERE=Path(__file__).resolve().parent
CODE=HERE if (HERE/'uh2_origin200_long_runner.py').is_file() else HERE/'repo/science/Q-GAP13-5_UH2_CONTINUOUS'
# Force every Git subprocess (including Publisher.git) to scratch-local file://.
os.environ['GIT_ALLOW_PROTOCOL']='file'
sys.path.insert(0,str(CODE))
forbidden=[];guard_seen=0
def guard(frame,event,arg):
    global guard_seen
    if event=='call' and '/u1r/' in frame.f_code.co_filename.replace('\\','/'):
        n=frame.f_code.co_name
        if n.startswith(('step','advance','evolve','_evolve','prepare','_prepare')) or n in ('_successor','physical','_physical','step_law','shared_prepare'):
            forbidden.append(n); raise RuntimeError('native forbidden '+n)
        guard_seen+=1
sys.setprofile(guard)
import uh2_origin200_long_runner as r
import uh2_segment_archive as arc
from uh2_i08_segment_publication import Publisher, SCHEMA, STATE
from verify_uh2_segment_archive import read_source
def sha(b):return hashlib.sha256(b).hexdigest()
def git(cwd,*args,raw=False):
    p=subprocess.run(['git',*args],cwd=cwd,capture_output=True,timeout=60,env=dict(os.environ,GIT_TERMINAL_PROMPT='0'))
    if p.returncode:raise RuntimeError(p.stderr.decode())
    return p.stdout if raw else p.stdout.decode().strip()
def receipt_counterexample():
    fixture=json.loads((CODE/'uh2_i08_v8_segment_integration_result.json').read_text())['results']['successful_replay']['published_segments'][0]
    count=(r.BUDGET+r.SEGMENT_SIZE-1)//r.SEGMENT_SIZE
    rec=[dict(copy.deepcopy(fixture),segment=k,count=min(k*r.SEGMENT_SIZE,r.BUDGET),initial_publication_storage=None) for k in range(1,count+1)]
    obj={'state':'FAILED','publication_receipts':rec}
    attempted=[]
    with TemporaryDirectory(dir=HERE,prefix='receipt-') as td:
        base=Path(td); result=base/'fixture.json'
        with patch.object(r,'HOST_RECEIPT_DIR',base):
            try:r.persist_failure_receipt(result,obj,SimpleNamespace(claim=lambda *a,**k:attempted.append(str(a[0]))))
            except RuntimeError as e:error=str(e).replace(str(base),'TEST_DIR')
            else:raise AssertionError('oversized failure accepted')
        assert not attempted and not list(base.iterdir())
    threshold=next(k for k in range(1,count+1) if len(r.canon(dict(state='FAILED',publication_receipts=rec[:k]))+b'\n')>r.RECEIPT_CAP)
    return dict(full_segments=count,receipt_cap=r.RECEIPT_CAP,hash_values_only_lower_bound=count*(64+64+40+40),
        representative_full_bytes=len(r.canon(obj)+b'\n'),representative_first_over_cap_segment=threshold,
        attempted_writes=len(attempted),receipt_error=error)
def field_counterexample():
    d=dict(run_id='fixture-0001',production_scope=r.PRODUCTION_SCOPE,publication_url=r.PUBLICATION_URL,publication_branch=r.PUBLICATION_BRANCH_PREFIX+'fixture-0001',publication_mode=r.PUBLICATION_MODE,capacity_policy=r.CAPACITY_POLICY)
    u={k:d[k] for k in ('production_scope','publication_branch','capacity_policy')}
    a=r.validate_production_scope(d,u)
    wrong=dict(u,publication_url='https://example.invalid',publication_mode='CONFLICT')
    b=r.validate_production_scope(d,wrong)
    buf=io.StringIO()
    with patch.object(r,'validate_authority',return_value=(d,{},'fixture-digest','fixture-user-digest','fixture-runner-digest')),redirect_stdout(buf):
        assert r.main(['--validate-authority-only'])==0
    status=json.loads(buf.getvalue())
    try:r.validate_production_scope(d,{})
    except SystemExit as e:execute_rejection=str(e)
    else:raise AssertionError('no user fields accepted')
    return dict(user_url_mode_missing_accepted=a,user_url_mode_explicit_mismatch_accepted=b,production_fields_ready_with_empty_user_production_fields=status['production_fields_ready'],exec_rejects_empty_user_production_fields=execute_rejection,authority_validation_stubbed=True)
def cold_corruption_counterexample():
    # Existing archived JCC1b byte evidence; ingest and audit only, no execution.
    rz,units=read_source();root=sha(arc.raw(rz));size=128
    with TemporaryDirectory(dir=HERE,prefix='cold-corrupt-') as td:
        base=Path(td); bare=base/'bare.git'; bare.mkdir()
        git(bare,'init','--bare','-q')
        git(bare,'config','uploadpack.allowFilter','true')
        git(bare,'config','uploadpack.allowAnySHA1InWant','true')
        url=bare.as_uri(); branch='test/uh2-i08-d-v9-published-integrity'; ref='refs/heads/'+branch
        seed=base/'seed'; seed.mkdir();git(seed,'init','-q');git(seed,'config','user.name','D test only');git(seed,'config','user.email','fixture@example.invalid')
        local=base/'local';cold=base/'cold';runid='fixture-d-v9-1'
        storage=r.RunStorage()
        with storage.archive_writes(arc):
            ingested=arc.ingest(local,rz,root,units[:1],size)
            _,initial=arc.begin(cold,rz,root,size)
            assert initial==sha((local/'identity.json').read_bytes())
            (seed/'data').mkdir()
            (seed/STATE).write_bytes(arc.canon(dict(schema=SCHEMA,run_id=runid,root=root,phase='UNARMED',seq=0,count=0,head=initial)))
            git(seed,'add','.');git(seed,'commit','-qm','D scratch fixture seed');expected=git(seed,'rev-parse','HEAD')
            git(seed,'remote','add','origin',url);git(seed,'push','origin','HEAD:'+ref)
            p=Publisher(url,branch,expected,base/'scratch',storage,root,size,runid)
            original_transition=p.transition
            injected={}
            def transition(state,extra,label):
                if state['phase']=='PUBLISHED':
                    # Post-STAGED/verified, simulate one accidental changed byte
                    # in the writer's own immutable evidence. No remote mutation.
                    target=next(iter(sorted((p.writer/'data/segment_00001/objects').iterdir())))
                    raw=target.read_bytes()
                    assert sha(raw)==target.name and raw
                    changed=bytes([raw[0]^1])+raw[1:]
                    target.write_bytes(changed)
                    injected.update(path=str(target.relative_to(p.writer)),expected_sha256=sha(raw),changed_sha256=sha(changed),bytes=len(raw))
                return original_transition(state,extra,label)
            p.transition=transition
            restored=p.publish(local,cold,1,arc,storage)
        assert len(p.receipts)==1 and not p.failed and p.receipts[0]['scratch_retired']
        receipt=p.receipts[0]
        actual_tip=git(bare,'rev-parse',ref);assert actual_tip==receipt['published']
        staged_blob=git(bare,'show',receipt['staged']+':'+injected['path'],raw=True)
        published_blob=git(bare,'show',actual_tip+':'+injected['path'],raw=True)
        state=json.loads(git(bare,'show',actual_tip+':'+STATE))
        assert sha(staged_blob)==injected['expected_sha256'] and sha(published_blob)==injected['changed_sha256']
        assert state['phase']=='PUBLISHED' and state['manifest_sha256']==receipt['manifest_sha256']
        manifest=json.loads(git(bare,'show',actual_tip+':data/segment_00001/manifest.json'))
        assert injected['expected_sha256'] in {key for f in manifest['files'] for key in f['chunks']}
        au1=arc.audit(local,root,1,ingested['head']);au2=arc.audit(cold,root,1,ingested['head'])
        assert au1==au2
        return dict(publication_reported_success=True,local_cold_audits_equal=True,field_count=au1['fields'],
            source_fixture_count=1,restored_bytes=restored,scope='local file:// test branch only',phase=state['phase'],
            actual_published_state=state,staged_blob_sha256=sha(staged_blob),published_blob_sha256=sha(published_blob),
            manifest_expected_hash_but_published_mismatch=True,git_tip_matches_receipt=True,scratch_retired=receipt['scratch_retired'],
            corrupted_fixture_object=injected,staged=receipt['staged'],published=receipt['published'])
out=dict(schema='D_UH2_V9_TARGETED_COUNTEREXAMPLES_1',reviewed_commit='d7ebc47efb2503d8c979348fc9aa0030b7c894e7')
out['reviewed_files']={p:sha((CODE/p).read_bytes()) for p in ('uh2_origin200_long_runner.py','uh2_i08_segment_publication.py','verify_uh2_origin200_long_runner.py')}
out['receipt']=receipt_counterexample()
out['production_fields']=field_counterexample()
out['published_integrity']=cold_corruption_counterexample()
out.update(native_calls=len(forbidden),guard_u1r_calls=guard_seen,real_global_claim_created=False,auth_issued=False,production_ref_created=False)
sys.setprofile(None)
print(json.dumps(out,sort_keys=True,indent=2))
