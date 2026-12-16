"""Export and recheck the bounded multi-slot run, including observed physical accesses."""
from controller import *
import csv,io,sqlite3
from d04_version_edges import observe,unpack
assert __debug__
run='m1-cycle'
def write_gz(p,b): p.write_bytes(gzip.compress(b,mtime=0))
def export(src,d):
    w=src/'integrated/writer'
    assert (w/'root').read_bytes()==config(run)==(src/'root.json').read_bytes()
    assert not list((w/'units').glob('*.unit'))
    shutil.copyfile(src/'measured.json',d/'measured.json')
    write_gz(d/'ledger.db.gz',(src/'integrated/authority/ledger.db').read_bytes())
    for p in (w/'segments').glob('*gz'): shutil.copyfile(p,d/p.name)
    for f in range(0,BUDGET,WIDTH):
        for first,end in [(1,11),(12,17)]:
            b=b''.join((w/'obs'/name(f+i)).read_bytes()+b'\n' for i in range(first,end+1))
            write_gz(d/f'obs-{f+first:02}-{f+end:02}.jsonl.gz',b)
    for path in d.glob('0*.jsonl.gz'):
        first,last=map(int,path.name.split('.')[0].split('-'))
        assert gzip.decompress(path.read_bytes())==b''.join((src/'plain'/name(i)).read_bytes() for i in range(first,last+1))

def audit(d,write=False):
    raw=lambda p:gzip.decompress((d/p).read_bytes())
    db=sqlite3.connect(':memory:');db.deserialize(raw('ledger.db.gz'))
    sql=db.execute
    assert sql('pragma integrity_check').fetchone()==('ok',)
    root=json.loads(config(run));rid=H(J(root))
    key,u,a,rev=sql('select * from runs').fetchone()
    assert json.loads(key)==dict(epoch='M1synthetic',root=rid,identity=root['identity'],spec=SPEC)
    assert (u,a,rev)==(BUDGET,BUDGET,2*BUDGET+4)
    assert not sql('select * from conflicts').fetchone()
    assert sql('select count(*) from obs').fetchone()==(u,)
    stats=json.loads((d/'measured.json').read_bytes())
    anchor=dict(index=0,digest=rid,state=rid,manifest=rid)
    data=[]
    for end,m,h in sql('select i,m,h from archives where i>0 order by i'):
        manifest=json.loads(m)
        assert end==anchor['index']+WIDTH and H(m)==h
        body=raw(f"{manifest['first']:012}-{end:012}.jsonl.gz")
        seg=Segment(root,anchor,LIMIT)
        for b in body.splitlines(True): seg.add(b);data.append(b)
        expected,anchor=seg.finish()
        assert expected==manifest and anchor['manifest']==h
    assert len(data)==u
    assert stats['plain']['head']=={k:anchor[k] for k in ('index','digest','state')}
    seen=set()
    for op,ridreq,h,receipt in sql('select * from requests'):
        result=json.loads(receipt);t=result['token']
        assert t['v'] not in seen and not t['locked'] and result['request']==h
        assert t['unit']==sql('select h from units where i=?',(t['u'],)).fetchone()[0]
        assert t['archive']==sql('select h from archives where i=?',(t['a'],)).fetchone()[0]
        assert 0<=t['a']<=t['u']<=u and result['status']=='OK'
        seen.add(t['v'])
        if t['v']==rev: assert stats['final']==dict(token=t,status='BUDGET_END')
    assert seen==set(range(1,rev+1))
    obs=[b for p in sorted(d.glob('obs-*.jsonl.gz')) for b in raw(p.name).splitlines()]
    assert len(obs)==u
    tables={}
    def table(key,header):
        f=io.StringIO();tables[key]=f
        csvout=csv.writer(f,lineterminator='\n');csvout.writerow(header.split())
        return csvout.writerow
    event=table('events','unit digest tick slot phase ordinal op body')
    link=table('links','unit digest ordinal subindex sidecar step access')
    matrix=table('matrix','index state slot epoch status cell material')
    def snapshot(n,packet):
        for j,(ep,status,values) in enumerate(unpack(packet)):
            for k,v in enumerate(values):
                matrix([n,H(J(packet)),j,ep,status,k,'VACANT' if not status else 'HOLE' if v==3 else v])
    snapshot(0,root)
    rows=[];prior=root;words=fields=links=events=0
    with tempfile.TemporaryDirectory() as temp:
        folder=Path(temp)
        for i,(b,side) in enumerate(zip(data,obs),1):
            x=json.loads(b);rows.append(x)
            assert sql('select h,b,z from units where i=?',(i,)).fetchone()==(H(b),x['before'],x['after'])
            assert sql('select unit,h from obs where i=?',(i,)).fetchone()==(H(b),H(side))
            assert sql('select unit,side from issued where i=?',(i,)).fetchone()==(H(b),H(side))
            path=folder/f'{run}-{i}.gz'
            path.write_bytes(gzip.compress(side,compresslevel=1,mtime=0))
            token=dict(json.loads(side),file=path.name,sha256=H(side),steps=x['receipt']['cost'])
            check=ports.check(folder,token,b,prior,rid,'SYNTHETIC_LIVE')
            prior=x['state'];words+=check['words'];fields+=check['ports']
            for o,sub,k,j in check['links']:
                link([i,H(b),o,sub,H(side),k,j]);links+=1
            for e in x['events']:
                event([i,H(b),x['tick'],x['slot'],x['phase'],e['ordinal'],e['op'],J(e).decode()])
                events+=1
            if i%WIDTH==0: snapshot(i,prior)
    versions=observe(root,rows,stats['plain']['head'],lambda e:None)
    lifecycle=[(x['index'],e['op'],e['to']) for x in rows for e in x['events'] if e['op'] in ('ALLOC','AGE','WRITE')]
    assert lifecycle==[(14,'ALLOC',[1,1]),(31,'WRITE',[1,1]),(42,'AGE',[0,1]),(42,'AGE',[1,1]),(67,'ALLOC',[0,2])]
    assert unpack(rows[33]['state'])[1][2][80]==1
    assert unpack(rows[50]['state'])[0][:2]==(1,0)
    assert rows[49]['events'][0]['result']=='refuse'
    assert rows[66]['events'][0]['result']=='advance'
    assert not any(e['op']=='INPUT' for x in rows[-WIDTH:] for e in x['events'])
    assert int(rows[-1]['tick'])==40001
    metrics=dict(scope='SYNTHETIC_ONLY',units=u,revisions=rev,events=events,links=links,words=words,fields=fields,
        steps=sum(x['receipt']['cost'] for x in rows),actions=sum(x['receipt']['actions'] for x in rows),
        lifecycle=lifecycle,versions=versions,unitBytes=sum(map(len,data)),obsBytes=sum(map(len,obs)),
        compressedObsBytes=sum(p.stat().st_size for p in d.glob('obs*.gz')),dbBytes=len(raw('ledger.db.gz')),
        plainCoreMs=sum(stats['plain']['times'])/1e6,observedCoreMs=sum(x[0] for x in stats['observed'])/1e6,
        controllerSeconds=stats['seconds'],driverKiB=stats['driverKiB'],workerMaxKiB=max(x[1] for x in stats['observed']),
        plainMaxKiB=stats['plain']['rssKiB'],production=0,recursion='OPEN')
    files={k+'.csv':f.getvalue().encode() for k,f in tables.items()}
    files['result.json']=(json.dumps(metrics,indent=2)+'\n').encode()
    for p,b in files.items():
        if write: (d/p).write_bytes(b)
        else: assert (d/p).read_bytes()==b
    print(json.dumps(metrics))
if __name__=='__main__':
    dest=Path(sys.argv[1])
    if len(sys.argv)==3: export(Path(sys.argv[2]),dest)
    audit(dest,len(sys.argv)==3)
