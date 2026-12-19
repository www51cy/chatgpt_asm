"""Use two previously confirmed real authority boundaries, not a machine advance."""
import json, sqlite3, tempfile
from pathlib import Path
import dynamic_publish as d
p=d.p;repo=Path(__file__).resolve().parent.parent/'m5';src=repo/'run/integrated/authority/ledger.db'
prefix=repo/'prefix_ledger.db';prefix_sha='4a7836cb78b37060fcf20861342f32790fc657a73bc01c97603fe526c3e007f5'
cat_raw=(repo.parent/'m6a/packs/catalog.json').read_bytes();d.need(p.H(cat_raw)=='1cab21daf71e35327754aa2b181da1c9c22c267c4aaea8dd158e7788fac31905','catalog pin')
cat=json.loads(cat_raw);tables=('units','archives','obs','requests','issued','conflicts')
def rows(db,table):return set(db.execute('select * from '+table))
with tempfile.TemporaryDirectory() as tmp:
    home=Path(tmp)/'copy';d.init(repo,home,cat['groups'][2]['sha256'],g=3,source_db=prefix,expected_db=prefix_sha)
    first=d.execute(repo,home,g=3);d.need(first['record']['confirmed']==dict(u=1088,a=1088,v=2240),'real old boundary')
    # Transplant only verified extension rows from the real M5 history, on a copy.
    # This tests the commitment invariant over observed historical watermarks; not online processing.
    counts={}
    with sqlite3.connect(home/'ledger.db') as db,sqlite3.connect(src.resolve().as_uri()+'?mode=ro&immutable=1',uri=True) as later:
        for table in tables:
            old=rows(db,table);new=rows(later,table);d.need(old<=new,'actual prefix '+table)
            diff=new-old
            if diff:db.executemany('insert into '+table+' values('+','.join('?' for _ in next(iter(diff)))+')',diff)
            d.need(rows(db,table)==new,'actual full rows '+table);counts[table]=[len(old),len(new)]
        oldk,ou,oa,ov=db.execute('select * from runs').fetchone();k,u,a,v=later.execute('select * from runs').fetchone();d.need(k==oldk and (u,a,v)==(2176,2176,4480),'same root authority')
        db.execute('update runs set u=?,a=?,rev=?',(u,a,v))
    old_after=d.execute(repo,home,verify_only=True,g=3);d.need(old_after['commit_sha256']==first['commit_sha256'],'historical identity retained')
    d.add_loose(repo,home,4);second=d.execute(repo,home,g=4);d.need(second['record']['prior']==first['commit_sha256'],'commit chain')
    d.need(d.execute(repo,home,verify_only=True,g=3)['commit_sha256']==first['commit_sha256'],'first retained after next group')
    d.need(d.execute(repo,home,verify_only=True,g=4)['commit_sha256']==second['commit_sha256'],'second retained')
    with sqlite3.connect(home/'ledger.db') as db,sqlite3.connect(src.resolve().as_uri()+'?mode=ro&immutable=1',uri=True) as later:
        d.need(all(rows(db,t)==rows(later,t) for t in tables+('runs',)),'all old authority rows unchanged')
    d.need(p.filehash(src)==p.DB and p.filehash(prefix)==prefix_sha,'original DBs unchanged')
    print(json.dumps(dict(status='HISTORICAL_WATERMARK_FIXTURE_PASS',first=first,second=second,old_commit_unchanged=True,exact_authority_rows=counts,source_authorities_unchanged=True,new_machine_advances=0,scope='Transplant already-confirmed M4-to-M5 extension on a copied ledger; no online runtime, no new natural history'),indent=2))
