"""A: read-only D09 delivery4 archived authority/receipt/observation cross-check."""
import gzip, hashlib, json, sqlite3, sys
from pathlib import Path
repo=Path(sys.argv[1]).resolve()
sys.path[:0]=[str(repo/'engineering/d09'),str(repo/'design')]
import ports
from d04_version_edges import unpack,observe
H=lambda b:hashlib.sha256(b).hexdigest()
J=lambda x:json.dumps(x,ensure_ascii=False,separators=(',',':')).encode()
d3=repo/'artifacts/D09_DELIVERY3'; d4=repo/'artifacts/D09_DELIVERY4'
idx=json.loads((d3/'index.json').read_bytes()); result=json.loads((d4/'result.json').read_bytes())
assert result['scope']=='SYNTHETIC_ONLY' and result['naturalRejected']
spec=H(J(['I08-v1',ports.SCHEMA,ports.ADAPTER,'SYNTHETIC_LIVE','REQUIRED','all']))
assert spec==result['spec']
out=[]
for a in result['arms']:
    run=a['run']; meta=next(x for x in idx['runs'] if x['identity']['run']==run)
    raw=gzip.decompress((d3/(run+'.jsonl.gz')).read_bytes()); lines=raw.splitlines(True)
    assert H(raw)==a['archive']==meta['archive'] and len(lines)==8
    root=json.loads(lines[0]); rid=H(lines[0][:-1]); assert rid==meta['root'] and root['identity']==meta['identity']
    dbraw=gzip.decompress((d4/(run+'.db.gz')).read_bytes()); assert H(dbraw)==a['db'] and len(dbraw)==a['authorityBytes']
    db=sqlite3.connect(':memory:'); db.deserialize(dbraw); q=db.execute
    assert q('pragma integrity_check').fetchone()==('ok',)
    key,u,A,rev=q('select * from runs').fetchone(); assert (u,A,rev)==(7,7,17)
    assert json.loads(key)==dict(epoch='D09delivery4',root=rid,identity=root['identity'],spec=spec)
    assert q('select h,b,z,rev from units where i=0').fetchone()==(rid,rid,rid,0)
    assert q('select m,h,rev from archives where i=0').fetchone()==(J(dict(index=0,digest=rid,state=rid,manifest=rid)),rid,0)
    assert q('select count(*) from units').fetchone()==(8,)
    assert q('select count(*) from issued').fetchone()==(7,)
    assert q('select count(*) from obs').fetchone()==(7,)
    before=prev=rid; pre=root; rows=[]; units={}; side={}; words=fields=links=steps=events=0
    for i,b in enumerate(lines[1:],1):
        x=json.loads(b); assert b==J(x)+b'\n' and x['index']==i and x['prev']==prev and x['before']==before
        h=H(b); after=H(J(x['state'])); assert x['after']==after
        assert x['state']['identity']==root['identity']
        t=next(y for y in idx['evidence'] if y['run']==run and y['index']==i)
        s=gzip.decompress((d3/t['file']).read_bytes()); sh=H(s)
        assert sh==t['sha256']; check=ports.check(d3,t,b,pre,rid,'SYNTHETIC_LIVE')
        assert q('select unit,side from issued where i=?',(i,)).fetchone()==(h,sh)
        assert q('select h,b,z from units where i=?',(i,)).fetchone()==(h,before,after)
        assert q('select h,unit from obs where i=?',(i,)).fetchone()==(sh,h)
        assert a['units'][i-1]==dict(index=i,unit=h,observation=sh,state=after,**x['receipt'])
        units[i]=dict(h=h,b=before,z=after);side[i]=(sh,s); rows.append(x)
        words+=check['words'];fields+=check['ports'];links+=len(check['links']);steps+=x['receipt']['cost'];events+=len(x['events'])
        prev=h; before=after; pre=x['state']
    head=dict(index=7,digest=prev,state=before); assert head==meta['head']
    assert observe(root,rows,head,lambda _:None)==a['versions']
    matrix=unpack(rows[-1]['state'])[0][2]; assert matrix==a['matrix']
    # Rebuild raw segment bodies from the byte-identical D3 originals, not D4 gzip files.
    archives={0:rid}; manifests={}; last=0; mh=rid
    for i,mraw,mh_db,v in q('select i,m,h,rev from archives where i>0 order by i'):
        m=json.loads(mraw); body=b''.join(lines[last+1:i+1]); first=last+1
        exp=dict(first=first,last=i,previous=rid if last==0 else units[last]['h'],firstBefore=rid if last==0 else units[last]['z'],lastDigest=units[i]['h'],lastState=units[i]['z'],bytes=len(body),sha256=H(body),previousSegment=mh)
        assert m==exp and mraw==J(exp) and H(mraw)==mh_db
        archives[i]=mh_db;manifests[i]=m; last=i;mh=mh_db
    assert set(archives)=={0,4,7} and last==A
    # Recompute each historical request hash and full token using the original payload order.
    token=dict(u=0,a=0,v=0,unit=rid,archive=rid,locked=False); history=[]
    requests=sorted(q('select op,id,h,result from requests'),key=lambda row:json.loads(row[3])['token']['v'])
    assert len(requests)==17
    for op,ridreq,reqhash,rr in requests:
        r=json.loads(rr); i=r['i']; expected=token.copy(); new=token.copy();new['v']+=1
        if op=='unit':
            assert ridreq==f'confirmUnit-{i}' and i==expected['u']+1
            payload=dict(i=i,h=units[i]['h']);new.update(u=i,unit=units[i]['h'])
            assert q('select rev from units where i=?',(i,)).fetchone()==(new['v'],)
        elif op=='archive':
            assert ridreq==f'confirmArchive-{i}' and manifests[i]['first']==expected['a']+1 and i<=expected['u']
            payload=dict(i=i,m=manifests[i]);new.update(a=i,archive=archives[i])
            assert q('select rev from archives where i=?',(i,)).fetchone()==(new['v'],)
        elif op=='obs':
            assert i<=expected['u']; sh,s=side[i]
            if ridreq==f'conflict-{i}':
                sh2=H(s+b' '); payload=dict(i=i,unit=units[i]['h'],spec=spec,part='all',src='alternate',h=sh2);new['locked']=True
                assert r['status']=='CONFLICT' and i==1 and list(q('select * from conflicts'))==[(i,sh,sh2,'alternate',new['v'])]
            else:
                assert ridreq==f'observe-{i}' and r['status']=='OK'
                payload=dict(i=i,unit=units[i]['h'],spec=spec,part='all',src='obs',h=sh)
                assert q('select rev from obs where i=?',(i,)).fetchone()==(new['v'],)
                assert r['binding']==[sh,units[i]['h'],new['v']]
        else: raise AssertionError(op)
        assert H(J([op,ridreq,expected,payload]))==reqhash==r['request']
        assert r['token']==new and 0<=new['a']<=new['u']<=7
        if not new['locked']: assert r['status']=='OK'
        token=new;history.append(token.copy())
    assert token==dict(u=7,a=7,v=17,unit=units[7]['h'],archive=archives[7],locked=True)
    assert a['finished']==dict(token=history[-2],status='BUDGET_END')
    out.append(dict(run=run,dbSha256=H(dbraw),originalRawSha256=H(raw),integrity='ok',units=7,issued=7,observations=7,requestHashes=17,segments=2,conflicts=1,steps=steps,wordAccesses=words,fieldAccesses=fields,eventLinks=links,events=events,materialCells=a['versions']['compared'],finalCell80=matrix[80],finalToken=token))
    db.close()
assert [x['finalCell80'] for x in out]==[0,1]
assert [i for i,(x,y) in enumerate(zip(*(a['matrix'] for a in result['arms']))) if x!=y]==[80]
print(json.dumps(dict(inputCommit='a35e1d93ba3bff598480004eee5df6d875c67663',scope='A_READ_ONLY_ARCHIVE_RECONSTRUCTION',engineCalls=0,arms=out,totals={k:sum(x[k] for x in out) for k in ['units','issued','observations','requestHashes','segments','conflicts','steps','wordAccesses','fieldAccesses','eventLinks','events','materialCells']},matrixDifference=[80],boundary='Reconstructed raw segment bodies from D3 bytes and verified D4 authority manifests; no original D4 compressed segment files or live D4 directory audited. Not independent D review or deployment/physics acceptance.'),indent=2))
