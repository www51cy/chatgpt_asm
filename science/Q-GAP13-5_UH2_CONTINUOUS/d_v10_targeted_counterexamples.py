"""Independent D audit of v10, replay only from an already archived 2-unit prefix.
No native stepping, no authority documents, no real claim or production ref.
All Git operations forced to disposable local file:// repos and test ref.
"""
import sys,os,hashlib,json,subprocess,io
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
from unittest.mock import patch
from contextlib import redirect_stdout
HERE=Path(__file__).resolve().parent
CODE=HERE if (HERE/'uh2_origin200_long_runner.py').is_file() else HERE/'repo/science/Q-GAP13-5_UH2_CONTINUOUS'
sys.path.insert(0,str(CODE))
os.environ['GIT_ALLOW_PROTOCOL']='file'
forbidden=[];guard_seen=0
def guard(frame,event,arg):
    global guard_seen
    if event=='call' and '/u1r/' in frame.f_code.co_filename.replace('\\','/'):
        n=frame.f_code.co_name
        if n.startswith(('step','advance','evolve','_evolve','prepare','_prepare')) or n in ('_successor','physical','_physical','step_law','shared_prepare'):
            forbidden.append(n); print('NATIVE FORBIDDEN',n,file=sys.stderr);os._exit(97)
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
def fixture(mode):
    rz,units=read_source();root=sha(arc.raw(rz));size=1;n=2
    with TemporaryDirectory(dir=HERE,prefix='d-v10-fixture-') as td:
        b=Path(td);bare=b/'bare.git';bare.mkdir(); git(bare,'init','--bare','-q')
        git(bare,'config','uploadpack.allowFilter','true');git(bare,'config','uploadpack.allowAnySHA1InWant','true')
        url=bare.as_uri();branch='test/uh2-i08-d-v10-'+mode;ref='refs/heads/'+branch
        seed=b/'seed';seed.mkdir();git(seed,'init','-q');git(seed,'config','user.name','D fixture only');git(seed,'config','user.email','fixture@example.invalid')
        runid='fixture-'+mode;identity=arc.canon(dict(schema=arc.SCHEMA,root_sha256=root,root_gzip_sha256=sha(rz),segment_size=size))
        (seed/'data').mkdir();(seed/STATE).write_bytes(arc.canon(dict(schema=SCHEMA,run_id=runid,root=root,phase='UNARMED',seq=0,count=0,head=sha(identity))))
        git(seed,'add','.');git(seed,'commit','-qm','D v10 isolated fixture');expected=git(seed,'rev-parse','HEAD')
        git(seed,'remote','add','origin',url);git(seed,'push','origin','HEAD:'+ref)
        rootgz=b/'fixture_root.gz';rootgz.write_bytes(rz);gl=b/'global-fixture-only.json'
        result=b/'fixture_result.json'
        rd=result.with_name(result.name+'.SEGMENT_RECEIPTS')
        a=SimpleNamespace(d_admission_file='NOT-REAL',user_authorization_file='NOT-REAL',d_admission_commit='NOT-REAL',user_authorization_commit='NOT-REAL',host_identity='NOT-REAL',
            archive_root=str(b/'archive'),remote_archive_root=str(b/'cold_archive'),claim_file=str(b/'local-fixture-only'),remote_claim_file=str(b/'remote-fixture-only'),result_file=str(result))
        paths={k:str(Path(getattr(a,k)).resolve()) for k in r.PATH_KEYS if k!='global_claim_file'}|{'global_claim_file':str(gl)}
        d=dict(run_id=runid,paths=paths)
        calls=[];pubs=[];injected={}
        def replay(w):
            i=len(calls);calls.append(w.base.tick)
            assert arc.decode(units[i]['attempt'])['before']==w.digest()
            return arc.uh.restore_uh2(arc.raw(units[i]['boundary'])),arc.decode(arc.raw(units[i]['event']))
        def factory(local,cold,storage):
            p=Publisher(url,branch,expected,b/'scratch',storage,root,size,runid,receipt_dir=rd)
            pubs.append(p)
            actual=p.transition
            def transition(state,extra,label):
                if (mode=='old_object' and state['phase']=='STAGED' and state['seq']==2):
                    # Local simulated sparse configuration drift, and a single
                    # byte corruption on a prior known immutable tracked object.
                    # No change outside disposable test tree; no direct bare ref edit.
                    p.git('sparse-checkout','set','--no-cone','/'+STATE,'/data/segment_00001/**','/data/segment_00002/**',cwd=p.writer)
                    seg=p.writer/'data/segment_00001/objects'
                    target=next(iter(sorted(seg.iterdir())));raw=target.read_bytes()
                    assert sha(raw)==target.name and raw
                    changed=bytes([raw[0]^1])+raw[1:]
                    target.write_bytes(changed)
                    injected.update(path=str(target.relative_to(p.writer)),expected_sha256=sha(raw),changed_sha256=sha(changed),bytes=len(raw))
                if (mode=='receipt_loss' and state['phase']=='STAGED' and state['seq']==2):
                    # Simulate an accidentally lost prior durable receipt.
                    prior=rd/'segment_00001.json'
                    injected.update(receipt_sha_before_loss=sha(prior.read_bytes()),prior_path_exists_before=prior.exists())
                    prior.unlink()
                return actual(state,extra,label)
            p.transition=transition
            return p
        def receipt_paths(p):return [p,p.with_name(p.name+'.FAILURE_FALLBACK.json'),b/'host-fallback']
        real_claim=r.create_claim
        def isolated_claim(p,payload):
            # Hard safety fence: only fixture files inside this scratch directory.
            assert Path(p).resolve().is_relative_to(b)
            return real_claim(p,payload)
        with patch.multiple(r,ROOT_GZ=rootgz,ROOT_SHA=root,BUDGET=n,SEGMENT_SIZE=size,GLOBAL_CLAIM_PATH=gl,
              validate_authority=lambda *args:(d,{},'fixture-D','fixture-U','fixture-runner'),receipt_paths=receipt_paths,create_claim=isolated_claim):
            try:
                with redirect_stdout(io.StringIO()):r.run_authorized(a,step_fn=replay,publisher_factory=factory)
            except SystemExit:
                print(result.read_text() if result.exists() else "no fixture receipt",file=sys.stderr);raise
        p=pubs[0];receipt=json.loads(result.read_text());sm=receipt['publication_summary'];tip=git(bare,'rev-parse',ref)
        assert receipt['state']=='PASS_FIXTURE_REPLAY_ONLY_NOT_ADMITTED' and receipt['executed'] is False
        assert receipt['completed']==2 and receipt['local_audit']==receipt['remote_audit'] and len(calls)==2
        assert sm['last_published_commit']==tip and sm['receipt_count']==2 and sm['segment_count']==2
        actual_state=json.loads(git(bare,'show',tip+':'+STATE))
        assert actual_state['phase']=='PUBLISHED' and actual_state['seq']==2
        # All checks derive from local fixture and published Git objects.
        summary=dict(phase=actual_state['phase'],tip_matches_summary=tip==sm['last_published_commit'],
          fixture_result=receipt['state'],executed=receipt['executed'],verified_fields=receipt['fields'],
          local_cold_audits_equal=True,reported_segments=sm['segment_count'],reported_receipts=sm['receipt_count'],
          publisher_failed=sm['publisher_failed'],reported_chain_head=sm['chain_head'],scratch_empty=not list((b/'scratch').iterdir()),injected=injected)
        if mode=='old_object':
            path=injected['path'];s1=p.receipts[0]['published'];s2=p.receipts[1]['staged'];p2=p.receipts[1]['published']
            orig=git(bare,'show',s1+':'+path,raw=True);staged2=git(bare,'show',s2+':'+path,raw=True);published2=git(bare,'show',p2+':'+path,raw=True)
            m=json.loads(git(bare,'show',p2+':data/segment_00001/manifest.json'))
            assert sha(orig)==injected['expected_sha256'] and sha(staged2)==sha(published2)==injected['changed_sha256']
            assert injected['expected_sha256'] in {h for f in m['files'] for h in f['chunks']}
            ch=git(bare,'diff','--name-only',s1,s2).splitlines();pdiff=git(bare,'diff','--name-only',s2,p2).splitlines()
            assert path in ch and pdiff==[STATE]
            summary.update(first_published_blob_sha256=sha(orig),second_staged_blob_sha256=sha(staged2),final_published_blob_sha256=sha(published2),
              earlier_object_manifest_mismatch=True,stage_diff_contains_prior_segment=path in ch,published_diff_only_state=pdiff==[STATE],
              actual_prior_published=s1,actual_second_staged=s2,actual_final_published=p2)
        if mode=='receipt_loss':
            actual_receipts=sorted(x.name for x in rd.iterdir());r2=(rd/'segment_00002.json').read_bytes()
            r2obj=json.loads(r2)
            assert actual_receipts==['segment_00002.json']
            assert r2obj['previous_receipt_sha256']==injected['receipt_sha_before_loss'] and sha(r2)==sm['chain_head']
            summary.update(receipt_disk_inventory=actual_receipts,receipt_chain_missing_predecessor=True,actual_disk_count=len(actual_receipts),
                 second_previous_receipt_sha256=r2obj['previous_receipt_sha256'],last_receipt_sha_matches_report=True)
        return summary
out=dict(schema='D_UH2_V10_TARGETED_COUNTEREXAMPLES_1',reviewed_commit='dfdae2fefff199d0c9edbaff424853b58e792a4c')
out['reviewed_files']={p:sha((CODE/p).read_bytes()) for p in ('uh2_origin200_long_runner.py','uh2_i08_segment_publication.py','verify_uh2_origin200_long_runner.py')}
out['cross_segment_published_integrity']=fixture('old_object')
out['receipt_chain_loss']=fixture('receipt_loss')
out.update(native_calls=len(forbidden),guard_u1r_calls=guard_seen,real_global_claim_created=False,auth_issued=False,production_ref_created=False)
sys.setprofile(None)
print(json.dumps(out,sort_keys=True,indent=2))
