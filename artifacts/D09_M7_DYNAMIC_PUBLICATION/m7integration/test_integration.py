import json, resource, shutil, sqlite3, sys, tempfile
from pathlib import Path
import integrate as x
p=x.p
root=Path(__file__).resolve().parent.parent;repo=root/'m5';source=repo/'run/integrated';packs=root/'m6a/packs';db=source/'authority/ledger.db'
resource.setrlimit(resource.RLIMIT_NOFILE,(512,resource.getrlimit(resource.RLIMIT_NOFILE)[1]))
assert p.filehash(db)==p.DB
sys.path.insert(0,str(repo/'design'))
m,cls=x.configure(repo);m.reset()
with tempfile.TemporaryDirectory(dir=root) as tmp:
    home=Path(tmp)/'integrated';(home/'writer').mkdir(parents=True);(home/'authority').mkdir();(home/'packs').mkdir()
    for n in ('obs','segments','units','alternate'):(home/'writer'/n).mkdir()
    shutil.copyfile(db,home/'authority/ledger.db');shutil.copyfile(source/'writer/root',home/'writer/root')
    shutil.copyfile(packs/'catalog.json',home/'packs/catalog.json')
    for g in range(7):shutil.copyfile(packs/p.PN(g),home/'packs'/p.PN(g))
    for n in p.names(7):shutil.copyfile(source/'writer'/n,home/'writer'/n)
    with sqlite3.connect(home/'authority/ledger.db') as c:
        c.execute('create table publication_base(g integer primary key,pin text not null)');c.execute('insert into publication_base values(?,?)',(6,json.loads((packs/'catalog.json').read_bytes())['groups'][6]['sha256']));c.execute('create table publication(g integer primary key,record blob not null,digest text not null)')
    def snapshot(a):
        return dict(token=a.l.state(),worker_head=a.worker_head,leases=len(a.seals),obs=len(a.obs_sealed),archives=len(a.sealed_archives),loose=sum(1 for d in ('obs','segments') for _ in (a.w/d).iterdir()),groups=len(a.reader.groups))
    def checks(a):
        assert a.act('recover')['status']=='BUDGET_END';assert a.worker_head==dict(index=2176,digest=p.UNIT,state=p.STATE)
        for i in (1,1904,1905,2176):assert a.act('receipt',i)['digest']==p.filehash(repo/'run/plain'/f'{i:012d}.unit')
        assert a.l.one('select count(*) from requests')==(4480,)
    a=cls(home)
    try:
        checks(a);before=snapshot(a);print('before',before,file=sys.stderr,flush=True)
        h=a.publish();checks(a);after=snapshot(a);print('after',after,file=sys.stderr,flush=True)
        record=json.loads(a.l.one('select record from publication')[0]);assert h==p.H(p.J(record))
    finally:a.close()
    a=cls(home)
    try:
        checks(a);reopen=snapshot(a);assert reopen==after
        rows=a.l.history();assert len(rows)==2176 and all(b==(repo/'run/plain'/f'{i:012d}.unit').read_bytes() for i,b in enumerate(rows,1));del rows
        with sqlite3.connect(db.resolve().as_uri()+'?mode=ro&immutable=1',uri=True) as orig:
            counts={}
            for t in ('runs','units','archives','obs','requests','issued','conflicts'):
                old=orig.execute('select * from '+t).fetchall();new=a.l.sql('select * from '+t).fetchall();assert set(old)==set(new);counts[t]=len(new)
    finally:a.close()
    # Actual worker adapter rejects invalid committed authority, missing group and loose residue.
    negatives={}
    def reject(label):
        a=cls(home)
        try:
            try:a.act('recover')
            except (ValueError,OSError,KeyError) as e:negatives[label]=str(e)
            else:raise AssertionError('unexpected acceptance '+label)
        finally:a.close()
    dbcopy=home/'authority/ledger.db';pack=home/'packs'/p.PN(7)
    with sqlite3.connect(dbcopy) as c:
        raw,h0=c.execute('select record,digest from publication').fetchone();r=json.loads(raw);r['run_sha256']='0'*64;bad=p.J(r);c.execute('update publication set record=?,digest=?',(bad,p.H(bad)))
    reject('rehashed_wrong_run_binding')
    with sqlite3.connect(dbcopy) as c:c.execute('update publication set record=?,digest=?',(raw,h0))
    moved=home/'group-preserved';pack.rename(moved);reject('missing_committed_group');moved.rename(pack)
    n=next(iter(p.names(7)));q=home/'writer'/n;shutil.copyfile(source/'writer'/n,q);reject('committed_loose_residue');assert q.read_bytes()==(source/'writer'/n).read_bytes();q.unlink()
    q=home/'packs/group-08.stage';q.write_bytes(b'preserve');reject('uncommitted_stage_residue');assert q.read_bytes()==b'preserve';q.unlink()
    assert p.filehash(db)==p.DB and before['leases']==311 and after['leases']==8 and after['loose']==0
    assert not any(q['kind']=='advance' for q in m.WORKER_CALLS)
    print(json.dumps(dict(status='MIXED_REAL_WORKER_ZERO_ADVANCE_PASS',before=before,after=after,reopen=reopen,commit=h,record=record,exact_original_table_rows=counts,reference_rows=2176,negative=negatives,full_auths=m.FULL_AUTHS,new_advances=0,source_db_sha256=p.filehash(db)),indent=2))
