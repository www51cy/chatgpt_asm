"""Zero-advance qualification on reconstructed interrupted2 copy, not original recovery."""
import fcntl, gzip, json, os, resource, shutil, sqlite3, sys
from pathlib import Path
import tail as t
p=t.p;root=Path(__file__).resolve().parent.parent;repo=root/'m5';packs=root/'m6a/packs';source=repo/'run/integrated';db=source/'authority/ledger.db'
resource.setrlimit(resource.RLIMIT_NOFILE,(512,resource.getrlimit(resource.RLIMIT_NOFILE)[1]))
assert p.filehash(db)==p.DB
inter=root/'m7recovery';inventory=json.loads((inter/'interruptions.json').read_bytes())[1];expected=inventory['files']
home=Path(sys.argv[1]).resolve();home.mkdir();(home/'writer').mkdir();(home/'authority').mkdir();(home/'packs').mkdir()
for n in ('obs','segments','units','alternate'):(home/'writer'/n).mkdir()
for n,h in expected.items():
    q=home/n
    if n=='authority/ledger.db':q.write_bytes(gzip.decompress((inter/'interrupted2_ledger.db.gz').read_bytes()))
    elif n=='authority/lock':q.touch()
    elif n=='writer/root':shutil.copyfile(source/'writer/root',q)
    elif n.startswith('packs/'):shutil.copyfile(packs/Path(n).name,q)
    else:raise ValueError('unexpected inventory '+n)
    assert p.filehash(q)==h,(n,h)
for n in inventory['active_directories']:(home/n).mkdir()
def files():return {str(q.relative_to(home)):p.filehash(q) for q in home.rglob('*') if q.is_file()}
assert files()==expected
sys.path.insert(0,str(repo/'design'));m,cls=t.configure(repo);m.reset();a=cls(home)
try:
    try:a.act('recover')
    except ValueError as e:assert str(e)=='PRESERVED_ACTIVE_RESIDUE';stale=str(e)
    else:raise AssertionError('stale accepted')
finally:a.close()
assert files()==expected
# New isolated copy, no worker ever ran in the stale dir. Keep directory by rename,
# under the original authority lock; do NOT apply this to an arbitrary live host.
with (home/'authority/lock').open('a') as lock:
    fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
    for n in inventory['active_directories']:
        q=home/n;assert q.is_dir() and not q.is_symlink() and not list(q.iterdir())
        z=q.with_name('preserved-'+q.name);assert not z.exists();q.rename(z);p.syncdir(q.parent)
assert files()==expected
m.reset();a=cls(home)
try:
    token=a.l.state();assert a.act('recover')==dict(token=token,status='READY')
    assert a.worker_head==dict(index=2176,digest=p.UNIT,state=p.STATE) and len(a.seals)==8
    rows=a.l.history();assert len(rows)==2176 and all(b==(repo/'run/plain'/f'{i:012d}.unit').read_bytes() for i,b in enumerate(rows,1));del rows
    with sqlite3.connect(db.resolve().as_uri()+'?mode=ro&immutable=1',uri=True) as orig:
        counts={}
        for table in ('runs','units','archives','obs','requests','issued','conflicts'):
            old=orig.execute('select * from '+table).fetchall();new=a.l.sql('select * from '+table).fetchall();assert set(old)==set(new);counts[table]=len(new)
    bad={}
    for op,i in [('advance',2177),('advance',2449),('confirmUnit',2177),('packSegment',2193),('observe',2177)]:
        try:a.act(op,i)
        except ValueError as e:bad[f'{op}:{i}']=str(e)
        else:raise AssertionError('unauthorized command accepted')
    try:a.publish()
    except ValueError as e:bad['publish']=str(e)
    else:raise AssertionError('unauthorized publication')
    assert token==a.l.state() and not any(q['kind']=='advance' for q in m.WORKER_CALLS)
    out=dict(status='READY_ZERO_ADVANCE_ONLY',token=token,head=a.worker_head,leases=len(a.seals),old_commit=a.l.one('select digest from publication where g=7')[0],original_tables=counts,reference_rows=2176,source_inventory_files=len(expected),stale_rejection=stale,preserved_directories=['writer/preserved-'+Path(n).name for n in inventory['active_directories']],negative=bad,full_auths=m.FULL_AUTHS,new_machine_advances=0,source_db_sha256=p.filehash(db),candidate_horizon=m.BUDGET)
finally:a.close()
assert files()==expected and p.filehash(db)==p.DB
print(json.dumps(out,indent=2))
