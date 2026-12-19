"""Reauthenticate the actual stopped 2193 checkpoint; do not remove the stop marker."""
import json, resource, sys, shutil
from pathlib import Path
import closure as c
p=c.t.p
root=Path(__file__).resolve().parent.parent; repo=root/'m5'; evidence=Path(sys.argv[1]).resolve(); source=Path(sys.argv[2]).resolve(); work=Path(sys.argv[3]).resolve()
assert not work.exists(); inv=json.loads((evidence/'work_inventory.json').read_bytes())['files']
def inventory(q):return {str(f.relative_to(q)):p.filehash(f) for f in q.rglob('*') if f.is_file()}
assert inventory(source)==inv and len(inv)==2233
shutil.copytree(source,work); assert inventory(work)==inv
resource.setrlimit(resource.RLIMIT_NOFILE,(512,resource.getrlimit(resource.RLIMIT_NOFILE)[1]))
sys.path.insert(0,str(repo/'design'))
expected=json.loads((evidence/'result.json').read_bytes()); token=expected['final']; head=expected['head']
m,cls=c.t.configure(repo);m.reset(); a=cls(work/'integrated')
try:
    try:a.act('recover')
    except ValueError as e:assert str(e)=='watermarks'; negative=str(e)
    else:raise AssertionError('old candidate accepted')
    assert not any(x['kind']=='advance' for x in m.WORKER_CALLS)
finally:a.close()
assert inventory(work)==inv
m,cls,before,after=c.configure(repo);m.reset();a=cls(work/'integrated')
try:
    assert a.act('recover')==dict(token=token,status='READY') and a.worker_head==head
    assert len(a.seals)==27 and a._obs_complete()
    rows=a.l.history();assert len(rows)==2193 and all(b==(work/'plain'/m.name(i)).read_bytes() for i,b in enumerate(rows,1));del rows
    assert len(m.BOUNDARIES)==1 and m.BOUNDARIES[0]['boundary']==2193
    assert m.BOUNDARIES[0]['sealed_files']==27 and m.BOUNDARIES[0]['observation_files']==2193
    assert a.l.one('select count(*) from requests')==(4515,)
    assert a.l.one('select digest from publication where g=7')==(expected['old_commit'],)
    rejects={}
    for op,i in [('advance',2194),('advance',2449),('confirmUnit',2194),('observe',2194),('packSegment',2210)]:
        try:a.act(op,i)
        except ValueError as e:rejects[f'{op}:{i}']=str(e)
        else:raise AssertionError('unauthorized '+op)
    try:a.publish()
    except ValueError as e:rejects['publish']=str(e)
    else:raise AssertionError('unauthorized publish')
    assert not any(x['kind']=='advance' for x in m.WORKER_CALLS) and a.l.state()==token
    # Prove the guard detects a stale captured bound even when module stays correct.
    g=cls._full_auth.__globals__;g['BUDGET']=2176
    try:c.check(m,cls)
    except ValueError as e:guard=str(e)
    else:raise AssertionError('closure mismatch accepted')
    finally:g['BUDGET']=2448
    c.check(m,cls)
    out=dict(status='REOPEN_2193_ZERO_ADVANCE_PASS',old_candidate_rejection=negative,token=token,head=head,history_rows=2193,leases=len(a.seals),requests=4515,before=before,after=after,guard_negative=guard,negative=rejects,full_auths=m.FULL_AUTHS,boundaries=m.BOUNDARIES,new_advances=0)
finally:a.close()
assert inventory(source)==inv and inventory(work)==inv and p.filehash(repo/'run/integrated/authority/ledger.db')==p.DB
out.update(source_files=len(inv),copy_files=len(inv),source_and_copy_unchanged=True,stopped_marker_preserved=(work/'FAILURE.json').is_file())
print(json.dumps(out,indent=2))
