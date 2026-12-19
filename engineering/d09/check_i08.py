"""Offline join of the D4 authority DB with the byte-identical D3 evidence. No engine calls."""
import csv,sqlite3
from i08 import *
from d04_version_edges import unpack
assert __debug__
def table(n,run):
    with gzip.open(D3/(n+'.csv.gz'),'rt') as f: return [row for row in csv.reader(f) if row[0]==run]
def audit(directory,arm):
    run=arm['run']
    db=sqlite3.connect(':memory:')
    content=gzip.decompress((directory/(run+'.db.gz')).read_bytes())
    assert H(content)==arm['db']
    db.deserialize(content)
    q=db.execute
    assert q('pragma integrity_check').fetchone()==('ok',)
    key,u,a,v=q('select * from runs').fetchone()
    assert (u,a,v)==(7,7,17)
    payload=gzip.decompress((D3/(run+'.jsonl.gz')).read_bytes())
    assert H(payload)==arm['archive']
    lines=payload.splitlines(True)
    assert len(lines)==8 and lines[0]==config(run)+b'\n'
    start=pre=json.loads(lines[0]);root=prev=H(lines[0][:-1])
    assert json.loads(key)==dict(epoch='D09delivery4',root=root,identity=start['identity'],spec=SPEC)
    events=[];links=[]
    for i,b in enumerate(lines[1:],1):
        row=json.loads(b)
        assert row['index']==i and row['prev']==prev and row['before']==H(J(pre))
        h=H(b);after=H(J(row['state']))
        assert row['after']==after
        assert q('select h,b,z from units where i=?',(i,)).fetchone()==(h,row['before'],after)
        filename=f'{run}-{i}.gz'
        raw=gzip.decompress((D3/filename).read_bytes())
        side=H(raw)
        assert q('select unit,side from issued where i=?',(i,)).fetchone()==(h,side)
        assert q('select unit,h from obs where i=?',(i,)).fetchone()==(h,side)
        assert arm['units'][i-1]==dict(index=i,unit=h,observation=side,state=after,**row['receipt'])
        token=dict(json.loads(raw),file=filename,sha256=side,steps=row['receipt']['cost'])
        access=ports.check(D3,token,b,pre,root,'SYNTHETIC_LIVE')
        for o,s,k,j in access['links']: links.append([run,str(i),h,str(o),str(s),side,str(k),str(j)])
        for e in row['events']: events.append([run,root,str(i),h,str(e['ordinal']),e['op'],J(e).decode()])
        pre=row['state'];prev=h
    assert table('events',run)==events and table('links',run)==links
    old=unpack(start)[0][2];end=unpack(pre)[0][2]
    assert end==arm['matrix']
    assert table('matrix',run)==[[run,root,prev,'0','1',str(k),str(x),str(y),str((y-x)%3)] for k,(x,y) in enumerate(zip(old,end))]
    anchor=dict(index=0,digest=root,state=root,manifest=root)
    for n in (4,7):
        seg=Segment(start,anchor,LIMIT)
        for b in lines[anchor['index']+1:n+1]: seg.add(b)
        manifest,anchor=seg.finish()
        assert q('select m,h from archives where i=?',(n,)).fetchone()==(J(manifest),anchor['manifest'])
    revs=set()
    for op,rid,h,data in q('select * from requests'):
        result=json.loads(data);t=result['token']
        assert h==result['request'] and t['v'] not in revs
        assert 0<=t['a']<=t['u']<=7
        assert t['unit']==q('select h from units where i=?',(t['u'],)).fetchone()[0]
        assert t['archive']==q('select h from archives where i=?',(t['a'],)).fetchone()[0]
        assert t['locked']==(t['v']==17)
        if t['v']==16: assert t==arm['finished']['token']
        revs.add(t['v'])
    assert revs==set(range(1,18))
    original=gzip.decompress((D3/f'{run}-1.gz').read_bytes())
    assert list(q('select * from conflicts'))==[(1,H(original),H(original+b' '),'alternate',17)]
    return dict(run=run,units=7,events=len(events),links=len(links),cells=len(end),revisions=len(revs),locked=True)
if __name__=='__main__':
    d=Path(sys.argv[1])
    r=json.loads((d/'result.json').read_bytes())
    assert r['spec']==SPEC and [a['run'] for a in r['arms']]==['d3-sham','d3-cf']
    print(json.dumps([audit(d,a) for a in r['arms']],indent=2))
