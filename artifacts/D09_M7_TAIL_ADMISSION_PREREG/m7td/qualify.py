"""Read-only D05 qualification of the actual interrupted 2227 scene; no worker."""
import gzip, hashlib, json, sqlite3, sys, tempfile
from pathlib import Path
H=lambda b:hashlib.sha256(b).hexdigest()
def inv(p):return {str(f.relative_to(p)):H(f.read_bytes()) for f in p.rglob('*') if f.is_file()}
def main(root,scene,evidence):
    expected=json.loads((evidence/'inventory.json').read_bytes())
    assert inv(scene)==expected['files'] and len(expected['files'])==2325
    assert sorted(str(q.relative_to(scene)) for q in scene.rglob('*') if q.is_dir())==expected['dirs']
    dbpath=scene/'integrated/authority/ledger.db'
    assert H(dbpath.read_bytes())=='2e4f78822822e37e8bf4d5972d4fb70d4e141cc4a1f332bfccc3db528267ecab'
    sys.path.insert(0,str(root/'m7tc'));import closure as c
    sys.path.insert(0,str(root/'m5/design'));from d04_stream_archive import Segment,J,LIMIT
    m,cls,_,_=c.configure(root/'m5');c.check(m,cls)
    w=scene/'integrated/writer';name=m.name
    db=sqlite3.connect(dbpath.resolve().as_uri()+'?mode=ro&immutable=1',uri=True)
    assert db.execute('select u,a,rev from runs').fetchone()==(2227,2210,4583)
    assert db.execute('select count(*) from conflicts').fetchone()==(0,)
    assert db.execute('select i from obs order by i').fetchall()==[(i,) for i in range(1,2227)]
    assert db.execute('select i from units order by i').fetchall()==[(i,) for i in range(2228)]
    assert db.execute('select i from issued order by i').fetchall()==[(i,) for i in range(1,2228)]
    assert not db.execute("select 1 from requests where op='obs' and id='observe-2227'").fetchone()
    assert db.execute("select 1 from requests where op='unit' and id='confirmUnit-2227'").fetchone()
    assert not db.execute('select 1 from archives where i=2227').fetchone()
    root_hash=H((w/'root').read_bytes()); prev=json.loads((scene/'plain'/name(2193)).read_bytes())['state']; reports=[];neg=[]
    with tempfile.TemporaryDirectory() as tmp:
        d=Path(tmp)
        for i in range(2194,2228):
            b=(scene/'plain'/name(i)).read_bytes(); raw=(w/'obs'/name(i)).read_bytes(); x=json.loads(b); z=json.loads(raw)
            assert J(z)==raw and db.execute('select unit,side from issued where i=?',(i,)).fetchone()==(H(b),H(raw))
            assert db.execute('select h,b,z from units where i=?',(i,)).fetchone()==(H(b),x['before'],x['after'])
            token=dict(z,file=f"{x['run']}-{i}.gz",sha256=H(raw),steps=len(z['steps']))
            p=d/token['file'];p.write_bytes(gzip.compress(raw,mtime=0))
            r=m.m1.ports.check(d,token,b,prev,root_hash,'ORIGIN_LIVE');reports.append(dict(i=i,words=r['words'],ports=r['ports'],links=len(r['links'])))
            if i==2227:
                bad=json.loads(raw);bad['unit']='0'*64;badraw=J(bad);p.write_bytes(gzip.compress(badraw,mtime=0));badtoken=dict(bad,file=token['file'],sha256=H(badraw),steps=len(bad['steps']))
                try:m.m1.ports.check(d,badtoken,b,prev,root_hash,'ORIGIN_LIVE')
                except AssertionError:neg.append('wrong_unit_even_with_new_digest')
                else:raise AssertionError('wrong unit accepted')
                bad=json.loads(raw);bad['steps'][0][3][0][2]='18446744073709551615';badraw=J(bad);p.write_bytes(gzip.compress(badraw,mtime=0));badtoken=dict(bad,file=token['file'],sha256=H(badraw),steps=len(bad['steps']))
                try:m.m1.ports.check(d,badtoken,b,prev,root_hash,'ORIGIN_LIVE')
                except AssertionError:neg.append('altered_access_even_with_new_digest')
                else:raise AssertionError('altered access accepted')
            prev=x['state']
    h,b,z=db.execute('select h,b,z from units where i=2210').fetchone(); ah,=db.execute('select h from archives where i=2210').fetchone()
    seg=Segment(json.loads((w/'root').read_bytes()),dict(index=2210,digest=h,state=z,manifest=ah),LIMIT)
    for i in range(2211,2228):
        b=(w/'units'/name(i)).read_bytes();assert b==(scene/'plain'/name(i)).read_bytes();seg.add(b)
    manifest,end=seg.finish();assert end['index']==2227
    db.close(); assert inv(scene)==expected['files']; assert not m.WORKER_CALLS
    print(json.dumps(dict(status='READ_ONLY_D05_QUALIFIED_WAIT_D',observations_verified=len(reports),observations=reports,negative=neg,proposed_manifest=manifest,proposed_anchor=end,initial=[2227,2210,4583],after_observe=[2227,2210,4584],after_archive=[2227,2227,4585],source_files=2325,new_advances=0,new_authority_transactions=0),sort_keys=True,indent=2))
if __name__=='__main__':main(*(Path(p).resolve() for p in sys.argv[1:]))
