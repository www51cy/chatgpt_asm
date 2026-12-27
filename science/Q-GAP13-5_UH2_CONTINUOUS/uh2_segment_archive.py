"""Read-only-evidence segmentation using existing raw gzip/attempt/verified files.
Ingests already-produced bytes; never starts/resumes a machine. Close manifests
are hash-chained; source root and completed close head must be supplied externally.
Failure leaves immutable prefix and partial evidence, never retries."""
from pathlib import Path
import os, re, json, gzip, hashlib, stat
from uh2_lifecycle_observer import verify_event,Lifecycle,uh,canon,sha,require

SCHEMA='UH2_RAW_SEGMENTS_V1'
CAP=4*1024*1024  # input file/decompressed unit safety bound, no machine budget
KINDS=('attempt','event','boundary','verified')
def name(kind,i):
    return f'{kind}_{i:05d}.json'+('.gz' if kind in ('event','boundary') else '')
def unique(pairs):
    d={}
    for k,v in pairs:
        require(k not in d,'duplicate key '+k);d[k]=v
    return d
def decode(b):
    return json.loads(b,object_pairs_hook=unique)
def fsync_dir(p):
    fd=os.open(p,os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW)
    try:os.fsync(fd)
    finally:os.close(fd)
def mkdir(p):
    p.mkdir(mode=0o700);fsync_dir(p.parent)
def persist(p,b,partial_exit=False):
    """Create-only; process interruption preserves .partial, no replacement."""
    require(len(b)<=CAP,'file cap')
    q=p.with_name('.'+p.name+'.partial')
    fd=os.open(q,os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,0o600)
    with os.fdopen(fd,'wb') as f:
        f.write(b);f.flush();os.fsync(f.fileno())
    if partial_exit:os._exit(73)
    os.link(q,p,follow_symlinks=False);fsync_dir(p.parent)
    q.unlink();fsync_dir(p.parent)
def read(p):
    fd=os.open(p,os.O_RDONLY|os.O_NOFOLLOW|os.O_NONBLOCK)
    with os.fdopen(fd,'rb') as f:
        s=os.fstat(f.fileno());require(stat.S_ISREG(s.st_mode) and s.st_size<=CAP,'file type/size')
        b=f.read(CAP+1);require(len(b)<=CAP,'file cap');return b
def raw(b):
    import io
    with gzip.GzipFile(fileobj=io.BytesIO(b)) as f:
        z=f.read(CAP+1);require(len(z)<=CAP,'expanded cap');return z
def segpath(base,n):return base/f'segment_{n:05d}'
def info(b,kind):
    return dict(bytes=len(b),sha256=sha(b),raw_sha256=sha(raw(b)) if kind in ('event','boundary') else sha(b))
def check_unit(w,i,files,tracker):
    """Exact original raw bytes plus previous authenticated checkpoint."""
    a=decode(files['attempt']);v=decode(files['verified'])
    eb=raw(files['event']);cb=raw(files['boundary']);e=decode(eb)
    require(a==dict(before=w.digest(),before_checkpoint_sha256=sha(w.checkpoint()),state='ABOUT_TO_CALL_NO_RETRY',step=i),'attempt identity')
    after,f,n=verify_event(w,e)
    require(after.checkpoint()==cb,'boundary bytes')
    require(v==dict(checkpoint_sha256=sha(cb),event_sha256=sha(eb),step=i,world_digest=after.digest()),'verified identity')
    tracker.consume(f)
    return after,n
def begin(base,root_gz,expected_root,segment_size):
    require(type(segment_size) is int and 1<=segment_size<=256,'segment size')
    cp=raw(root_gz);require(sha(cp)==expected_root,'root anchor')
    w=uh.restore_uh2(cp);require(w.checkpoint()==cp,'root canonical')
    mkdir(base);persist(base/'boundary_00000.json.gz',root_gz)
    ident=dict(schema=SCHEMA,root_sha256=expected_root,root_gzip_sha256=sha(root_gz),segment_size=segment_size)
    persist(base/'identity.json',canon(ident))
    return w,sha(canon(ident))
def close_image(n,start,end,previous,root_hash,first,last,files):
    return dict(schema=SCHEMA,segment=n,start=start,end=end,previous=previous,root_sha256=root_hash,
                before_checkpoint_sha256=first,after_checkpoint_sha256=last,files=files)
def ingest(base,root_gz,expected_root,source_units,segment_size=128):
    """Archive EXISTING bytes, never a runner. source_units yields immutable units."""
    w,head=begin(base,root_gz,expected_root,segment_size)
    tracker=Lifecycle('ARCHIVE_INGEST',w.base.rows)
    count=0;fields=0
    for i,unit in enumerate(source_units,1):
        n=(i-1)//segment_size+1
        if (i-1)%segment_size==0:
            d=segpath(base,n);mkdir(d);first=sha(w.checkpoint());start=i;entries={}
        require(set(unit)==set(KINDS),'unit files')
        # Store original bytes first, even before independent semantic validation.
        for k in KINDS[:-1]:persist(d/name(k,i),unit[k])
        w,m=check_unit(w,i,unit,tracker);fields+=m
        persist(d/name('verified',i),unit['verified'])
        for k in KINDS:entries[name(k,i)]=info(unit[k],k)
        count=i
        if i%segment_size==0:
            im=close_image(n,start,i,head,expected_root,first,sha(w.checkpoint()),entries)
            b=canon(im);persist(d/'CLOSE.json',b);head=sha(b)
    if count%segment_size:
        im=close_image(n,start,count,head,expected_root,first,sha(w.checkpoint()),entries)
        b=canon(im);persist(d/'CLOSE.json',b);head=sha(b)
    return dict(count=count,head=head,fields=fields,end_checkpoint_sha256=sha(w.checkpoint()))
def audit(base,expected_root,expected_count=None,expected_head=None):
    """Only reads. No restart capability. Closed prefixes plus interrupted tail."""
    require((expected_count is None)==(expected_head is None),'count and head anchor together')
    ib=read(base/'identity.json');ident=decode(ib);require(canon(ident)==ib,'identity canonical')
    require(set(ident)=={'schema','root_sha256','root_gzip_sha256','segment_size'} and ident['schema']==SCHEMA and ident['root_sha256']==expected_root,'identity')
    size=ident['segment_size'];require(type(size) is int and 1<=size<=256,'segment size')
    gz=read(base/'boundary_00000.json.gz');require(sha(gz)==ident['root_gzip_sha256'],'root gzip')
    cp=raw(gz);require(sha(cp)==expected_root,'root bytes')
    w=uh.restore_uh2(cp);require(w.checkpoint()==cp,'canonical root')
    head=sha(ib);i=0;closed=0;fields=0;tail=None
    tracker=Lifecycle('ARCHIVE_READBACK',w.base.rows)
    dirs=sorted(p for p in base.iterdir() if p.name not in ('identity.json','boundary_00000.json.gz'))
    for n,d in enumerate(dirs,1):
        require(d==segpath(base,n) and d.is_dir() and not d.is_symlink(),'segment order/path')
        require(tail is None,'data after unsealed tail')
        start=i+1;first=sha(w.checkpoint());entries={};found={};partials=[]
        for p in sorted(d.iterdir()):
            if p.name=='CLOSE.json':continue
            if p.name.startswith('.') and p.name.endswith('.partial'):
                m=re.fullmatch(r'\.(?:(attempt|event|boundary|verified)_(\d{5})\.json(?:\.gz)?|CLOSE\.json)\.partial',p.name)
                require(m is not None and p.is_file() and not p.is_symlink(),'partial identity');partials.append(p.name);continue
            m=re.fullmatch(r'(attempt|event|boundary|verified)_(\d{5})\.json(?:\.gz)?',p.name)
            require(m is not None,'unexpected segment file')
            k,j=m.group(1),int(m.group(2));require(p.name==name(k,j) and start<=j<start+size,'file ordinal')
            found.setdefault(j,{})[k]=read(p)
        gap=False
        for j,unit in sorted(found.items()):
            require(j==i+1 and not gap,'step gap')
            actual=set(unit);prefix=set(KINDS[:len(actual)]);require(actual==prefix,'partial write order')
            if len(actual)==4:
                w,m=check_unit(w,j,unit,tracker);fields+=m;i=j
                for k in KINDS:entries[name(k,j)]=info(unit[k],k)
            else:
                gap=True;tail=dict(ordinal=j,present=sorted(actual),partials=partials,state='INTERRUPTED_UNCERTAIN_NO_RETRY')
        close=d/'CLOSE.json'
        if close.exists():
            require(not partials and not gap and i>=start,'closed incomplete')
            if n<len(dirs):require(i-start+1==size,'nonfinal short closed segment')
            im=close_image(n,start,i,head,expected_root,first,sha(w.checkpoint()),entries)
            cb=read(close);require(cb==canon(im),'close manifest')
            head=sha(cb);closed=i
        else:
            require(n==len(dirs),'unsealed nonfinal')
            if tail is None:tail=dict(ordinal=i+1,present=[],partials=partials,state='UNCLOSED_NO_RETRY')
    if expected_count is not None:
        require(tail is None and closed==i==expected_count and head==expected_head,'external close anchor/count')
    return dict(verified=i,closed=closed,head=head,fields=fields,tail=tail,end_checkpoint_sha256=sha(w.checkpoint()),summary=tracker.result(),
                terminal='COMPLETE_ANCHORED' if expected_count is not None else 'READ_ONLY_PREFIX_NOT_AUTHORITY')

if __name__=='__main__':
    import argparse,sys
    ap=argparse.ArgumentParser(description='Read-only archive recovery; no machine entry or resume.')
    ap.add_argument('archive',type=Path)
    ap.add_argument('--root-sha',required=True)
    ap.add_argument('--expected-count',type=int)
    ap.add_argument('--expected-head')
    args=ap.parse_args()
    def guard(frame,event,arg):
        if event=='call' and '/u1r/' in frame.f_code.co_filename.replace('\\','/'):
            n=frame.f_code.co_name
            require(not (n.startswith(('step','advance','evolve','_evolve','prepare')) or n in ('_successor','physical','_physical')),'native entry denied')
    sys.setprofile(guard)
    try:print(canon(audit(args.archive,args.root_sha,args.expected_count,args.expected_head)).decode())
    finally:sys.setprofile(None)
