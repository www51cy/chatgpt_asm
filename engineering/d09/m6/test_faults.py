"""Fixed-boundary packed-authority faults; source remains untouched."""
import json,os,sys,shutil,resource,time,subprocess
from pathlib import Path
import packed_authority as b
import pack16 as p
base=Path(sys.argv[1]);repo=Path(sys.argv[2]);source=repo/'run';packs=Path(sys.argv[3]);dest=base/'fault';b.install(source,packs,dest)
resource.setrlimit(resource.RLIMIT_NOFILE,(64,resource.getrlimit(resource.RLIMIT_NOFILE)[1]))
m,cls=b.configure(repo);tests={};grp=dest/'packs/group-00.pack';orig=packs/grp.name

def reject(n,f):
    try:f()
    except (ValueError,OSError,AssertionError,KeyError) as e:tests[n]=type(e).__name__+': '+str(e)
    else:raise AssertionError('unexpected acceptance '+n)
def cold():
    a=cls(dest)
    try:a.act('recover')
    finally:a.close()
# Cold missing and wrong bytes cannot be supplied by any loose history.
grp.unlink();reject('missing_group_recover',cold);shutil.copyfile(orig,grp)
with grp.open('r+b') as f:f.seek(-1,2);v=f.read(1);f.seek(-1,2);f.write(bytes([v[0]^1]))
reject('tampered_group_recover',cold);shutil.copyfile(orig,grp)
a=cls(dest)
try:
    assert a.act('recover')['status']=='BUDGET_END'
    tmp=grp.with_suffix('.replace');shutil.copyfile(orig,tmp);os.replace(tmp,grp)
    reject('live_same_bytes_replacement_receipt',lambda:a.act('receipt',1))
finally:a.close()
a=cls(dest)
try:
    assert a.act('recover')['status']=='BUDGET_END'
    loose=dest/'writer/obs/000000000001.unit';shutil.copyfile(source/'integrated/writer/obs'/loose.name,loose)
    reject('loose_history_not_admitted',lambda:a.act('recover'));loose.unlink()
    import store
    before=store.breaks()
    try:fd=os.open(grp,os.O_WRONLY|os.O_NONBLOCK)
    except BlockingIOError as e:tests['write_open_blocked']=str(e)
    else:os.close(fd);raise AssertionError('writer admitted')
    deadline=time.monotonic()+1
    while store.breaks()==before and time.monotonic()<deadline:time.sleep(.01)
    assert store.breaks()>before
    reject('kernel_lease_break_receipt',lambda:a.act('receipt',1))
finally:a.close()
assert p.filehash(dest/'authority/ledger.db')==p.DB
assert len(tests)==6
print(json.dumps(dict(status='PASS',tests=tests,authority_unchanged=True,advance_calls=sum(x['kind']=='advance' for x in m.WORKER_CALLS)),indent=2))
