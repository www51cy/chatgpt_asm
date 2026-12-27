"""A zero-native v7 review: replay prior D fault conditions, and inspect full failure state.
Only disposable local paths/fake authority, no real global claim or step.
"""
import errno, hashlib, json, os, stat, sys, tempfile, types
from pathlib import Path
from unittest.mock import patch
root=Path(sys.argv[1]).resolve()
sys.path.insert(0,str(root/'science/Q-GAP13-5_UH2_CONTINUOUS'))
import uh2_origin200_long_runner as r
import uh2_segment_archive as arc
assert r.sha(Path(r.__file__).read_bytes())=='63ca055f73b1e3ace51cd91a0b4f704739a444abd9bbf95f726c00a478912dc3'
assert sys.gettrace() is not None
real_global=r.GLOBAL_CLAIM_PATH
assert not os.path.lexists(real_global)
out={'schema':'a-v7-incremental-probe/v1','native_calls':0,'fixture_only':True,'reviewed_commit':'546138270e0b7281c3b9ef3b5ccb3af35955a472'}
with tempfile.TemporaryDirectory(prefix='a_v7_probe_',dir=root) as d:
 t=Path(d); bound=t/'bound';bound.mkdir(); moved=t/'moved'
 # Reproduce previous D3 failure at the full fake-authority runner level.
 paths=dict(archive_root=str(t/'local_archive'),remote_archive_root=str(t/'remote_archive'),
    claim_file=str(bound/'local.json'),remote_claim_file=str(t/'remote_claim.json'),
    result_file=str(t/'result.json'),global_claim_file=str(t/'global_fixture.json'))
 args=types.SimpleNamespace(**{k:v for k,v in paths.items() if k!='global_claim_file'},d_admission_file='FIXTURE',user_authorization_file='FIXTURE',host_identity=r.actual_host_identity(),user_authorization_commit='FIXTURE',d_admission_commit='FIXTURE')
 fake_d={'paths':paths,'run_id':'A-TEST-ONLY-NOT-AUTHORIZED'}
 receipt_dest=[t/'result.json',t/'fallback.json',t/'host_fallback_fixture.json']
 calls=[]; fsync=os.fsync; changed=[]
 real_create=r.create_claim
 def inject(path,payload):
  if str(path)!=paths['claim_file']:return real_create(path,payload)
  def rename_after_file_fsync(fd):
   val=fsync(fd)
   if not changed and stat.S_ISREG(os.fstat(fd).st_mode):
    bound.rename(moved);bound.mkdir();changed.append(True)
   return val
  with patch.object(r.os,'fsync',rename_after_file_fsync):return real_create(path,payload)
 def fake_step(w):
  calls.append(1);raise RuntimeError('FIXTURE FAKE STEP')
 with patch.object(r,'GLOBAL_CLAIM_PATH',Path(paths['global_claim_file'])),patch.object(r,'validate_authority',return_value=(fake_d,{},'FIXTURE','FIXTURE','63ca055f-fixture')),patch.object(r,'receipt_paths',return_value=receipt_dest),patch.object(r,'create_claim',side_effect=inject):
  try:r.run_authorized(args,step_fn=fake_step);raise AssertionError('success forbidden')
  except SystemExit as ex:assert ex.code==2
 rec=json.loads(receipt_dest[0].read_bytes()); residual=moved/'local.json'
 assert rec['claim_status']=={'global':'DURABLE_VERIFIED','local':'ATTEMPTED_UNCERTAIN_NO_RETRY','remote':'NOT_ATTEMPTED'}
 assert rec['attempt_count']==rec['completed']==len(calls)==0
 assert residual.read_bytes()==Path(paths['global_claim_file']).read_bytes() and not Path(paths['claim_file']).exists()
 assert not Path(paths['remote_claim_file']).exists()
 out['path_rename_full_failure']={'claim_status':rec['claim_status'],'error':rec['error'],'attempt_count':rec['attempt_count'],'completed':rec['completed'],'fake_calls':len(calls),'detached_claim_bytes':residual.stat().st_size,'detached_allocated':residual.stat().st_blocks*512,'storage_before_receipt':rec['storage_before_receipt'],'preserved_original':True,'receipt_valid':True,'bound_path_absent':True,'fixture_global_claim_preserved':True,'detached_file_not_in_path_ledger':rec['storage_before_receipt']['logical_bytes']==Path(paths['global_claim_file']).stat().st_size}
 # D4 replay with independent unique-inode scan and failure receipt.
 b=t/'hardlink';b.mkdir();p=b/'quarantine.chunk_00000.bin';part=b/('.'+p.name+'.partial')
 data=b'q'*(2<<20);v=os.statvfs(b);block=max(4096,v.f_frsize,v.f_bsize)
 proj=((len(data)+block-1)//block)*block+2*block
 led=r.RunStorage(limit=b.stat().st_blocks*512+proj+r.RECEIPT_RESERVE)
 with patch.object(arc,'fsync_dir',side_effect=OSError(errno.EIO,'fixture EIO')),led.archive_writes(arc):
  try:arc.persist(p,data);raise AssertionError('success forbidden')
  except OSError as e:assert e.errno==errno.EIO
 assert p.stat().st_ino==part.stat().st_ino and p.read_bytes()==part.read_bytes()==data
 snap=led.snapshot()
 def rescan(paths):
  by={}
  for q in paths:
   if q.exists():
    st=q.lstat();by[(st.st_dev,st.st_ino)]=(st.st_size if stat.S_ISREG(st.st_mode) else 0,st.st_blocks*512)
  return [sum(x[i] for x in by.values()) for i in (0,1)]
 unique=rescan([b,p,part])
 assert [snap['logical_bytes'],snap['allocated_bytes']]==unique
 targets=[b/'result',b/'fallback',b/'third']
 with patch.object(r,'receipt_paths',return_value=targets):target,errs=r.persist_failure_receipt(targets[0],{'state':'FAILED','fixture':True},storage=led)
 assert json.loads(Path(target).read_bytes())['state']=='FAILED' and not errs
 after=led.snapshot();assert [after['logical_bytes'],after['allocated_bytes']]==rescan([b,p,part,Path(target)])
 out['hardlink_unique_scan_and_receipt']={'file_and_partial_same_inode':True,'links':p.stat().st_nlink,'unique_bytes':unique,'before':snap,'after':after,'limit':led.limit,'receipt_errors':len(errs),'receipt_valid':True,'receipt_after_unique_scan_match':True}
assert not os.path.lexists(real_global)
out['real_global_claim_created']=False
print(json.dumps(out,sort_keys=True,indent=2))
