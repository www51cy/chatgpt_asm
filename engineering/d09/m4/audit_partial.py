"""Read-only verification of the interrupted ORIGIN64 run; no machine advance."""
import csv, sqlite3, tempfile, collections
from run_origin64 import *
from pathlib import Path

def audit(base,out):
    m1,m,cls,p=configure()
    from d04_stream_archive import Segment, root_anchor, read_segment, paths
    from d04_version_edges import observe, unpack
    out.mkdir(exist_ok=True)
    w=base/'integrated/writer';db=sqlite3.connect((base/'integrated/authority/ledger.db').as_uri()+'?mode=ro',uri=True)
    assert db.execute('pragma integrity_check').fetchone()==('ok',)
    q=lambda s,*a:db.execute(s,a).fetchall()
    [(key,u,a,v)]=q('select k,u,a,rev from runs');assert not q('select * from conflicts')
    rb=(base/'root.json').read_bytes();root=json.loads(rb);assert rb==(w/'root').read_bytes() and H(rb)==ROOT
    assert json.loads(key)==dict(epoch=EPOCH,root=ROOT,identity=root['identity'],spec=m1.SPEC)
    refs=[(base/'plain'/m.name(i)).read_bytes() for i in range(1,BUDGET+1)]
    assert len(list((base/'plain').glob('*.unit')))==BUDGET
    rr=list(map(json.loads,refs));refhead=json.loads((base/'plain.json').read_bytes())['head']
    refversion=observe(root,rr,refhead,lambda e:None)
    units=[];anchor=root_anchor(root);mans={}
    for i,mb,h,rev in q('select i,m,h,rev from archives where i>0 order by i'):
        manifest=json.loads(mb);assert H(mb)==h and i==manifest['last']
        z,_,_=read_segment(w/'segments',root,anchor,m.LIMIT,manifest)
        assert z['manifest']==h and manifest['last']-manifest['first']+1==WIDTH
        body,_=paths(w/'segments',manifest);units.extend(gzip.decompress(body.read_bytes()).splitlines(keepends=True));anchor=z;mans[i]=manifest
    assert len(units)==a and len(mans)==a//WIDTH
    assert sorted(x.name for x in (w/'units').glob('*.unit'))==[m.name(i) for i in range(a+1,u+1)]
    units.extend((w/'units'/m.name(i)).read_bytes() for i in range(a+1,u+1));assert units==refs[:u]
    rows=list(map(json.loads,units));head=dict(index=u,digest=H(units[-1]),state=rows[-1]['after'])
    assert len(q('select * from issued'))==u and len(q('select * from obs'))==u and len(q('select * from units'))==u+1
    assert len(q('select * from requests'))==v==2*u+len(mans)
    obs_hash={};words=ports=links=0;events=collections.Counter()
    with tempfile.TemporaryDirectory() as d, (out/'event_links.csv').open('w',newline='') as fo, (out/'events.jsonl').open('wb') as eo:
        d=Path(d);cw=csv.writer(fo);cw.writerow(['unit','ordinal','sub','step','access'])
        pre=root
        for i,(b,x) in enumerate(zip(units,rows),1):
            raw=(w/'obs'/m.name(i)).read_bytes();meta=json.loads(raw);assert J(meta)==raw;h=H(raw);obs_hash[i]=h
            assert q('select unit,side from issued where i=?',i)==[(H(b),h)]
            assert q('select h,unit from obs where i=?',i)==[(h,H(b))]
            assert q('select h,b,z from units where i=?',i)==[(H(b),x['before'],x['after'])]
            f=f'{RUN}-{i}.gz';(d/f).write_bytes(gzip.compress(raw,mtime=0));t=dict(meta,file=f,sha256=h,steps=len(meta['steps']))
            z=p.check(d,t,b,pre,ROOT,KIND);words+=z['words'];ports+=z['ports'];links+=len(z['links']);cw.writerows([i,*l] for l in z['links']);pre=x['state']
            for e in x['events']:events[e['op']]+=1;eo.write(J(dict(unit=i,**e))+b'\n')
            (d/f).unlink()
    prev=dict(u=0,a=0,v=0,unit=ROOT,archive=ROOT,locked=False)
    req=sorted(q('select op,id,h,result from requests'),key=lambda r:json.loads(r[3])['token']['v'])
    for op,rid,h,raw in req:
        o=json.loads(raw);i=o['i'];t=prev.copy();t['v']+=1
        if op=='unit':
            assert rid==f'confirmUnit-{i}' and i==t['u']+1;payload=dict(i=i,h=H(units[i-1]));t.update(u=i,unit=payload['h']);assert q('select rev from units where i=?',i)==[(t['v'],)]
        elif op=='obs':
            assert rid==f'observe-{i}' and i==t['u'];payload=dict(i=i,unit=H(units[i-1]),spec=m1.SPEC,part='all',src='obs',h=obs_hash[i]);assert o['binding']==[obs_hash[i],H(units[i-1]),t['v']];assert q('select rev from obs where i=?',i)==[(t['v'],)]
        elif op=='archive':
            assert rid==f'confirmArchive-{i}' and i==t['u']==t['a']+WIDTH;payload=dict(i=i,m=mans[i]);t.update(a=i,archive=H(J(mans[i])));assert q('select rev from archives where i=?',i)==[(t['v'],)]
        else:raise ValueError(op)
        assert h==H(J([op,rid,prev,payload]))==o['request'] and o['token']==t and o['status']=='OK';prev=t
    assert (prev['u'],prev['a'],prev['v'])==(u,a,v)
    with (out/'versions.jsonl').open('wb') as f:ver=observe(root,rows,head,lambda e:f.write(J(e)+b'\n'))
    with (out/'matrix.csv').open('w',newline='') as f:
        cw=csv.writer(f);cw.writerow(['unit','slot','epoch','status',*[f'cell{i}' for i in range(92)]])
        for i,s in [(0,root),*[(i,x['state']) for i,x in enumerate(rows,1) if i%WIDTH==0 or i==u]]:
            for slot,(ep,st,values) in enumerate(unpack(s)):cw.writerow([i,slot,ep,st,*values])
    stage=w/'inflight';assert stage.is_dir() and not list(stage.iterdir())
    residue=list(w.glob('m3-active-*'));assert len(residue)==1
    files=list(residue[0].iterdir());assert len(files)==1 and files[0].name==f'{RUN}-{u+1}.gz'
    gz=files[0];raw=gzip.decompress(gz.read_bytes());meta=json.loads(raw);t=dict(meta,file=gz.name,sha256=H(raw),steps=len(meta['steps']))
    z=p.check(gz.parent,t,refs[u],rows[-1]['state'],ROOT,KIND)
    assert not (w/'units'/m.name(u+1)).exists() and not (w/'obs'/m.name(u+1)).exists()
    result=dict(status='PARTIAL_HOST_TIMEOUT',reference_units=BUDGET,reference_head=refhead,reference_events=dict(collections.Counter(e['op'] for x in rr for e in x['events'])),reference_versions=refversion,confirmed=prev,confirmed_head=head,complete_ticks=u//WIDTH,partial_tick_units=u%WIDTH,byte_equal_units=u,verified_observations=u,verified_receipts=v,archived_segments=len(mans),words=words,ports=ports,event_links=links,events=dict(events),versions=ver,private_unissued_observation=dict(path=str(gz.relative_to(base)),gzip_sha256=H(gz.read_bytes()),raw_sha256=H(raw),size=gz.stat().st_size,index=u+1,reference_unit=H(refs[u]),word_accesses=z['words'],ports=z['ports'],event_links=len(z['links'])),ledger_sha256=H((base/'integrated/authority/ledger.db').read_bytes()),candidate_timing_complete=False)
    (out/'audit.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n');print(json.dumps(result,ensure_ascii=False))
if __name__=='__main__':audit(Path(sys.argv[1]).resolve(),Path(sys.argv[2]).resolve())
