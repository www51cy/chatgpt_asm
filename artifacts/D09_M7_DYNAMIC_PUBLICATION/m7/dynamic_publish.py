"""M7 pre-integration fixture: dynamic byte commitment in a COPY of M5 authority.
Trusted exclusive local namespace; no machine advance, no original authority write.
Requires sibling M6-A pack16.py and M5 package. No production runtime adapter.
"""
import gzip, hashlib, io, json, os, shutil, signal, sqlite3, struct, sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'m6a'))
import pack16 as p

def need(ok,msg):
    if not ok: raise ValueError(msg)

def kill(cut,where):
    if cut==where: os.kill(os.getpid(),signal.SIGKILL)

def anchor(db,i):
    h,z=db.execute('select h,z from units where i=?',(i,)).fetchone()
    return dict(index=i,digest=h,state=z,manifest=db.execute('select h from archives where i=?',(i,)).fetchone()[0])

def add_loose(repo,home,g):
    for name in p.names(g):
        dst=home/'loose'/name;dst.parent.mkdir(exist_ok=True)
        shutil.copyfile(repo/'run/integrated/writer'/name,dst)

def init(repo,home,prior,g=7,source_db=None,expected_db=None):
    home.mkdir(); (home/'loose').mkdir(); (home/'packs').mkdir()
    src=repo/'run/integrated'; dbp=home/'ledger.db'
    shutil.copyfile(source_db or src/'authority/ledger.db',dbp)
    need(p.filehash(dbp)==(expected_db or p.DB),'source identity')
    shutil.copyfile(src/'writer/root',home/'root')
    add_loose(repo,home,g)
    # Only the old prefix is given a trusted pin. The new group has no expected hash.
    with sqlite3.connect(dbp) as db:
        db.execute('pragma synchronous=FULL')
        db.execute('create table publication_base(g integer primary key, pin text not null)')
        db.execute('insert into publication_base values(?,?)',(g-1,prior))
        db.execute('create table publication(g integer primary key, record blob not null, digest text not null)')
    p.syncdir(home)

def inspect_pack(path,g):
    need(path.is_file() and not path.is_symlink(),'regular pack')
    raw=path.read_bytes();need(raw[:8]==p.MAGIC and len(raw)>=16,'magic')
    n=struct.unpack('>Q',raw[8:16])[0];need(0<n<=p.HEADER,'header size')
    head=raw[16:16+n];idx=json.loads(head)
    need(p.J(idx)==head and idx['group']==g,'canonical index')
    rows=idx['rows'];need([r[0] for r in rows]==list(p.names(g)),'coverage')
    off=0;data={}
    for name,offset,size,h in rows:
        need(offset==off and 0<size<=p.MAX,'extent');b=raw[16+n+off:16+n+off+size]
        need(len(b)==size and p.H(b)==h,'object hash');data[name]=b;off+=size
    need(16+n+off==len(raw),'trailing bytes')
    return p.H(raw),p.H(head),len(raw),data

def build(loose,target,g):
    rows=[];data=[];off=0
    for name in p.names(g):
        q=loose/name;need(q.is_file() and not q.is_symlink(),'missing loose')
        b=q.read_bytes();need(0<len(b)<=p.MAX,'object limit')
        rows.append([name,off,len(b),p.H(b)]);data.append(b);off+=len(b)
    head=p.J(dict(group=g,rows=rows));need(len(head)<=p.HEADER,'header')
    p.durable(target,p.MAGIC+struct.pack('>Q',len(head))+head+b''.join(data))

def record(db,home,path,g,seg,confirmed=None):
    h,idx,size,data=inspect_pack(path,g);lo=g*272+1;hi=lo+271
    k,u,a,v=db.execute('select k,u,a,rev from runs').fetchone()
    need(u>=hi and a>=hi and db.execute('select count(*) from conflicts').fetchone()==(0,),'unconfirmed history')
    live=dict(u=u,a=a,v=v)
    if confirmed is None:confirmed=live
    need(set(confirmed)==set(live) and all(type(confirmed[x]) is int and 0<=confirmed[x]<=live[x] for x in live) and min(confirmed['u'],confirmed['a'])>=hi,'historical watermark')
    prev=db.execute('select record,digest from publication where g=?',(g-1,)).fetchone()
    if prev:
        need(p.H(prev[0])==prev[1],'predecessor commitment')
        old=json.loads(prev[0]);need(old['last']==anchor(db,lo-1) and old['run_sha256']==p.H(k),'predecessor boundary')
        prior=(prev[1],)
    else:prior=db.execute('select pin from publication_base where g=?',(g-1,)).fetchone()
    need(prior is not None,'missing predecessor')
    root=json.loads((home/'root').read_bytes());need(seg.root_anchor(root)['digest']==p.ROOT,'root')
    first=anchor(db,lo-1);z=first;obs=units=segments=0
    for i in range(lo,hi+1,17):
        for j in range(i,i+17):
            b=data[f'obs/{j:012d}.unit'];unit=db.execute('select h from units where i=?',(j,)).fetchone()[0]
            need(db.execute('select h,unit from obs where i=?',(j,)).fetchone()==(p.H(b),unit) and db.execute('select side,unit from issued where i=?',(j,)).fetchone()==(p.H(b),unit),'observation authority');obs+=1
        stem=f'segments/{i:012d}-{i+16:012d}';mb=data[stem+'.json'];need(db.execute('select m,h from archives where i=?',(i+16,)).fetchone()==(mb,p.H(mb)),'manifest authority')
        s=seg.Segment(root,z,65536)
        with gzip.GzipFile(fileobj=io.BytesIO(data[stem+'.jsonl.gz'])) as f:
            for j in range(i,i+17):
                b=f.readline(65537);s.add(b);x=json.loads(b)
                need(db.execute('select h,b,z from units where i=?',(j,)).fetchone()==(p.H(b),x['before'],x['after']),'unit authority');units+=1
            need(not f.read(1),'trailing rows')
        m,z=s.finish();need(seg.J(m)==mb,'segment chain');segments+=1
    need(z==anchor(db,hi),'terminal anchor')
    return dict(schema='ASM-DYNAMIC-PUBLICATION-v1',group=g,prior=prior[0],run_sha256=p.H(k),root=p.ROOT,first=first,last=z,confirmed=confirmed,pack_sha256=h,index_sha256=idx,bytes=size,observations=obs,units=units,segments=segments),data

def execute(repo,home,cut='none',verify_only=False,g=7):
    sys.path.insert(0,str(repo/'design'));import d04_stream_archive as seg
    target=home/'packs'/p.PN(g);stage=target.with_suffix('.stage');loose=home/'loose';names=set(p.names(g))
    db=sqlite3.connect(home/'ledger.db',isolation_level=None)
    try:
        db.execute('pragma synchronous=FULL');db.execute('begin immediate')
        existing=db.execute('select record,digest from publication where g=?',(g,)).fetchone()
        actual={str(q.relative_to(loose)) for q in loose.rglob('*') if q.is_file() or q.is_symlink()}
        need(actual<=names,'unexpected loose')
        if not existing:
            need(not verify_only,'not committed');need(actual==names,'uncommitted loose coverage')
            if not target.exists():
                if not stage.exists():build(loose,stage,g)
                r,data=record(db,home,stage,g,seg)
                need(all((loose/n).read_bytes()==b for n,b in data.items()),'source bytes')
                kill(cut,'stage');os.replace(stage,target);p.syncdir(target.parent)
            need(not stage.exists(),'unexpected stage')
            kill(cut,'rename');r,data=record(db,home,target,g,seg)
            need(all((loose/n).read_bytes()==b for n,b in data.items()),'source bytes')
            raw=p.J(r);digest=p.H(raw)
            db.execute('insert into publication values(?,?,?)',(g,raw,digest))
            kill(cut,'before_commit');db.execute('commit');kill(cut,'after_commit')
            db.execute('begin immediate')
        else:
            raw,digest=existing;need(p.H(raw)==digest,'commit identity')
        r,data=record(db,home,target,g,seg,json.loads(raw)['confirmed'])
        need(p.J(r)==raw and not stage.exists(),'published byte identity')
        # Preflight ALL residual originals before deleting any.
        need(all((loose/n).is_file() and not (loose/n).is_symlink() and (loose/n).read_bytes()==data[n] for n in actual),'duplicate conflict')
        removed=0
        if not verify_only:
            for n in sorted(actual):
                (loose/n).unlink();removed+=1
                if removed==152:
                    p.syncdir(loose/'obs');p.syncdir(loose/'segments');kill(cut,'half')
            p.syncdir(loose/'obs');p.syncdir(loose/'segments')
        db.execute('commit')
        return dict(record=r,commit_sha256=digest,removed=removed,remaining=sum(q.is_file() for q in loose.rglob('*')),new_machine_advances=0)
    finally:db.close()
