"""A zero-advance admission and descriptor qualification, reconstructible from audited M5/M6-A and M7 result."""
import json, os, resource, shutil, sqlite3, sys, tempfile, fcntl
from pathlib import Path
import tail as t
p=t.p; root=Path(__file__).resolve().parent.parent; repo=root/'m5'; packs=root/'m6a/packs'
source=repo/'run/integrated'; db=source/'authority/ledger.db'
assert p.filehash(db)==p.DB
resource.setrlimit(resource.RLIMIT_NOFILE,(512,resource.getrlimit(resource.RLIMIT_NOFILE)[1]))
assert shutil.disk_usage(root).free>=12*1024**3
cat_raw=(packs/'catalog.json').read_bytes(); assert p.H(cat_raw)==t.x.PIN
cat=json.loads(cat_raw); prior=json.loads((root/'m7/result.json').read_bytes()); rec=prior['record']; commit=prior['commit_sha256']
assert p.H(p.J(rec))==commit=='0682a458a080de5359913deda494533ba71911621718af4c3c7e212eed191bba'
assert rec['pack_sha256']==cat['groups'][7]['sha256']
# Reconstruct a committed prefix, not a new publication experiment.
home=Path(sys.argv[1]).resolve();home.mkdir();(home/'writer').mkdir();(home/'authority').mkdir();(home/'packs').mkdir()
for n in ('obs','segments','units','alternate'):(home/'writer'/n).mkdir()
shutil.copyfile(db,home/'authority/ledger.db');shutil.copyfile(source/'writer/root',home/'writer/root')
shutil.copyfile(packs/'catalog.json',home/'packs/catalog.json')
for g in range(8):
    q=home/'packs'/p.PN(g);shutil.copyfile(packs/q.name,q);assert p.filehash(q)==cat['groups'][g]['sha256']
with sqlite3.connect(home/'authority/ledger.db') as c:
    c.execute('create table publication_base(g integer primary key,pin text not null)');c.execute('insert into publication_base values(?,?)',(6,cat['groups'][6]['sha256']))
    c.execute('create table publication(g integer primary key,record blob not null,digest text not null)');c.execute('insert into publication values(?,?,?)',(7,p.J(rec),commit))
store,_=p.load(repo)
s=store.Sealed(); max_leases=8+304+1
try:
    with tempfile.TemporaryDirectory(dir=home) as tmp:
        work=Path(tmp)
        for g in range(8):s.seal_bytes(home/'packs'/p.PN(g),cat['groups'][g]['sha256'])
        for j,n in enumerate(p.names(7)):
            q=work/str(j);shutil.copyfile(source/'writer'/n,q);s.seal_bytes(q,p.filehash(source/'writer'/n))
        q=work/'stage';shutil.copyfile(packs/p.PN(7),q);s.seal_bytes(q,rec['pack_sha256'])
        assert len(s)==max_leases and s.valid() and all(fcntl.fcntl(v[0],fcntl.F_GETLEASE)==fcntl.F_RDLCK for v in s.files.values())
        probe=dict(leases=len(s),fd_limit=resource.getrlimit(resource.RLIMIT_NOFILE)[0],open_fds=len(os.listdir('/proc/self/fd')),bytes=s.counts()['bytes'],free_bytes=shutil.disk_usage(home).free)
        s.clear()
finally:s.clear()
sys.path.insert(0,str(repo/'design'));m,cls=t.configure(repo);m.reset();a=cls(home)
try:
    token=a.l.state();assert a.act('recover')==dict(token=token,status='READY');assert token['u']==token['a']==2176 and token['v']==4480
    assert a.worker_head==dict(index=2176,digest=p.UNIT,state=p.STATE) and len(a.seals)==8
    assert a.l.one('select digest from publication where g=7')==(commit,)
    rows=a.l.history();assert len(rows)==2176 and all(b==(repo/'run/plain'/f'{i:012d}.unit').read_bytes() for i,b in enumerate(rows,1));del rows
    with sqlite3.connect(db.resolve().as_uri()+'?mode=ro&immutable=1',uri=True) as orig:
        tables={}
        for name in ('runs','units','archives','obs','requests','issued','conflicts'):
            old=orig.execute('select * from '+name).fetchall();new=a.l.sql('select * from '+name).fetchall();assert set(old)==set(new);tables[name]=len(new)
    assert not any(q['kind']=='advance' for q in m.WORKER_CALLS)
    out=dict(status='ZERO_ADVANCE_RESOURCE_QUALIFIED',probe=probe,token=token,head=a.worker_head,commit=commit,original_tables=tables,history_rows=2176,leases=8,horizon=m.BUDGET,new_advances=0,source_db_sha256=p.filehash(db))
finally:a.close()
assert p.filehash(db)==p.DB and all(p.filehash(home/'packs'/p.PN(g))==cat['groups'][g]['sha256'] for g in range(8))
print(json.dumps(out,indent=2))
