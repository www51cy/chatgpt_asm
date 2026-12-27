"""Zero-native D probe for e55e3d7. All writes are in disposable local fixture paths."""
import errno, hashlib, json, os, shutil, stat, sys, tempfile
from pathlib import Path
from unittest.mock import patch
root = Path(sys.argv[1]).resolve()
sys.path.insert(0, str(root/'science/Q-GAP13-5_UH2_CONTINUOUS'))
import uh2_origin200_long_runner as r
import uh2_segment_archive as arc
assert r.sha(Path(r.__file__).read_bytes()) == '94513e126bde06364575a1c6924b5c3f52e411b75abe88fced2d6009a717e145'
assert sys.gettrace() is not None, 'independent native guard missing'
assert not os.path.lexists(r.GLOBAL_CLAIM_PATH)
out = {'schema':'d-uh2-v6-independent-zero-native-probe/v1','reviewed_commit':'e55e3d730c9cdb23bbb0e33e1b0e342953d0f844','native_calls':0,'fixture_only':True,'true_claim_created':False}
payload = b'0123456789abcdefghijklmnopqrstuvwxyz'
with tempfile.TemporaryDirectory(prefix='d_v6_probe_',dir=root) as td:
    t=Path(td)
    # Positive repeat of short-write with EINTR, verifying retry only interrupted syscall.
    real_write=os.write; seen=[0]
    def short_eintr(fd,b):
        seen[0]+=1
        if seen[0]==1: raise InterruptedError(errno.EINTR,'fixture EINTR')
        return real_write(fd,b[:5])
    p=t/'short_eintr'
    with patch.object(r.os,'write',short_eintr):
        h=r.create_claim(p,payload)
    assert h==r.sha(payload) and p.read_bytes()==payload
    out['write_all_eintr_short']={'payload':len(payload),'actual':p.stat().st_size,'write_calls':seen[0],'sha256':h}
    # Distinguish directory fsync failure from first file fsync failure.
    real_fsync=os.fsync; phases=[]
    def fail_dir(fd):
        if stat.S_ISDIR(os.fstat(fd).st_mode):
            phases.append('directory_EIO'); raise OSError(errno.EIO,'fixture directory fsync')
        phases.append('file_fsync_ok'); return real_fsync(fd)
    p=t/'dir_fsync_failure'
    with patch.object(r.os,'fsync',fail_dir):
        try: r.create_claim(p,payload); raise AssertionError('unexpected success')
        except OSError as e: assert e.errno==errno.EIO
    assert p.read_bytes()==payload
    try: r.create_claim(p,payload); raise AssertionError('unexpected second write')
    except FileExistsError: rejected=True
    out['directory_fsync_failure']={'phases':phases,'preserved_bytes':p.stat().st_size,'retry_refused':rejected}
    # NEW D3: directory fd can remain valid after rename of the bound parent.
    # Trigger real rename after the data-file fsync; the remaining fsync and
    # final read via the old directory FD succeed. No privilege, no real claim.
    bound=t/'bound_parent'; moved=t/'moved_parent'; bound.mkdir()
    p=bound/'fixture.json'; changed=[False]
    def rename_parent(fd):
        result=real_fsync(fd)
        if not changed[0] and stat.S_ISREG(os.fstat(fd).st_mode):
            changed[0]=True; bound.rename(moved);bound.mkdir()
        return result
    ledger=r.RunStorage()
    with patch.object(r.os,'fsync',rename_parent):
        first_hash=ledger.claim(p,payload)
    missing=(not p.exists())
    old=moved/p.name
    first_ledger=ledger.snapshot()
    # The same absolute path can be created again even though the earlier
    # call reported success; no claim authority is in use.
    second_hash=r.create_claim(p,payload)
    assert changed[0] and first_hash==second_hash==r.sha(payload) and missing and old.read_bytes()==p.read_bytes()==payload
    assert old.stat().st_ino!=p.stat().st_ino and first_ledger['logical_bytes']==0
    out['bound_parent_rename_counterexample']={'first_returned_sha256':first_hash,'original_bound_path_absent_after_return':missing,'detached_claim_bytes':old.stat().st_size,'second_same_bound_path_create_returned_sha256':second_hash,'different_inodes':old.stat().st_ino!=p.stat().st_ino,'ledger_at_first_success':first_ledger,'actual_detached_file_allocated_bytes':old.stat().st_blocks*512}
    # D4: after real hard-link creation, inject directory fsync EIO. The
    # two names remain as desired, but the conservative path ledger double
    # charges one physical inode; its reserve can become unusable.
    b=t/'hardlink_fixture';b.mkdir()
    p=b/'quarantine.chunk_00000.bin'; part=b/('.'+p.name+'.partial')
    data=b'q'*(2<<20); reserve=r.RECEIPT_RESERVE
    v=os.statvfs(b); block=max(4096,v.f_frsize,v.f_bsize)
    proj=((len(data)+block-1)//block)*block+2*block
    st=b.stat(); allocated_dir=st.st_blocks*512
    ledger=r.RunStorage(limit=allocated_dir+proj+reserve)
    with patch.object(arc,'fsync_dir',side_effect=OSError(errno.EIO,'fixture fsync after hard-link')),ledger.archive_writes(arc):
        try: arc.persist(p,data); raise AssertionError('unexpected persist success')
        except OSError as e: assert e.errno==errno.EIO
    assert p.exists() and part.exists() and p.stat().st_ino==part.stat().st_ino and p.read_bytes()==part.read_bytes()==data
    snap=ledger.snapshot()
    unique_alloc=p.stat().st_blocks*512+b.stat().st_blocks*512
    assert snap['allocated_bytes']>ledger.limit and unique_alloc<ledger.limit
    targets=[b/'result',b/'fallback',b/'host_fixture_fallback']
    with patch.object(r,'receipt_paths',return_value=targets):
        try: r.persist_failure_receipt(targets[0],{'state':'FAILED'},storage=ledger); raise AssertionError('unexpected receipt success')
        except RuntimeError as e:
            assert 'failure receipt could not be persisted' in str(e)
            errors=json.loads(str(e).split(': ',1)[1])
    assert len(errors)==3 and not any(x.exists() for x in targets)
    out['hardlink_uncertain_accounting']={'payload_bytes':len(data),'predicted_allocated_growth_bytes':proj,'configured_total_limit':ledger.limit,'receipt_reserve_bytes':reserve,'file_and_partial_same_inode':True,'links':p.stat().st_nlink,'actual_unique_inode_allocation_including_dir':unique_alloc,'ledger':snap,'physical_free_bytes_at_fault':shutil.disk_usage(b).free,'receipt_all_three_prewrite_refusals':[{'type':x['error'],'message':x['message']} for x in errors],'receipt_created':False}
    # D4: prove local surrogate shares actual st_dev; not a real remote adapter.
    l=t/'local_surrogate'; rr=t/'remote_surrogate';l.mkdir();rr.mkdir()
    out['remote_identity_boundary']={'local_device':l.stat().st_dev,'surrogate_device':rr.stat().st_dev,'same_device':l.stat().st_dev==rr.stat().st_dev}
    r.check_resources(l/'archive',rr/'archive',0)
    out['remote_identity_boundary']['resource_check_passed_on_same_device']=True
assert not os.path.lexists(r.GLOBAL_CLAIM_PATH)
assert sys.gettrace() is not None
print(json.dumps(out,sort_keys=True,indent=2))
