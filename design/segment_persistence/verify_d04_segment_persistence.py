"""External storage design test, not a machine runner. Linux exclusive writer."""
import gzip, hashlib, json, os, signal, tempfile
from pathlib import Path
from fixture import root, rows
H=lambda b:hashlib.sha256(b).hexdigest()
J=lambda x:json.dumps(x,separators=(',',':')).encode()
def need(x):
    if not x: raise ValueError('contract violation')
def sync(d):
    f=os.open(d,os.O_RDONLY|os.O_DIRECTORY)
    try: os.fsync(f)
    finally: os.close(f)
def initial():
    h=H(J(root));return dict(index=0,digest=h,state=h,manifest=h)
def chain(lines,anchor):
    a=anchor.copy();identity=root['identity']
    for b in lines:
        x=json.loads(b);need(b==J(x)+b'\n' and len(b)<=16384)
        need(x['index']==a['index']+1 and x['prev']==a['digest'] and x['before']==a['state'])
        need(x['state']['identity']==identity and x['engine']==identity['engine'] and x['format']==identity['journal'] and x['run']==identity['run'])
        need(x['after']==H(J(x['state'])) and all(e['ordinal']==k for k,e in enumerate(x['events'])))
        a.update(index=x['index'],digest=H(b),state=x['after'])
    return a
def manifest(lines,a):
    b=b''.join(lines);z=chain(lines,a)
    need(0<len(lines)<=4352)
    m=dict(first=a['index']+1,last=z['index'],previous=a['digest'],firstBefore=a['state'],lastDigest=z['digest'],lastState=z['state'],bytes=len(b),sha256=H(b),previousSegment=a['manifest'])
    z['manifest']=H(J(m));return m,z
def names(d,m):
    p=d/f"{m['first']:012d}-{m['last']:012d}"
    return p.with_suffix('.jsonl.gz'),p.with_suffix('.json')
def publish_file(p,b,kind,cut):
    if p.exists(): need(p.read_bytes()==b);sync(p.parent);return
    fd,name=tempfile.mkstemp(prefix='.pending-',dir=p.parent)
    try:
        with os.fdopen(fd,'wb') as f:
            n=len(b)//2;f.write(b[:n]);f.flush();cut(kind+'-half')
            f.write(b[n:]);f.flush();cut(kind+'-written');os.fsync(f.fileno());cut(kind+'-fsync')
        os.link(name,p);cut(kind+'-link');sync(p.parent);cut(kind+'-dirsync')
    finally:
        Path(name).unlink(missing_ok=True)
    sync(p.parent)
def read_segment(d,m,a):
    body,meta=names(d,m);need(meta.read_bytes()==J(m))
    raw=gzip.decompress(body.read_bytes());lines=raw.splitlines(keepends=True)
    check,z=manifest(lines,a);need(check==m);return lines,z
def publish(d,lines,a,cut=lambda _:None):
    m,z=manifest(lines,a);body,meta=names(d,m)
    # A published manifest without its body is corruption, not a retry.
    need(not meta.exists() or body.exists())
    publish_file(body,gzip.compress(b''.join(lines),compresslevel=9,mtime=0),'body',cut)
    publish_file(meta,J(m),'manifest',cut)
    read,z2=read_segment(d,m,a);need(read==lines and z2==z);return m,z
def reclaim(src,d,m,a,confirmed,cut=lambda _:None):
    lines,z=read_segment(d,m,a);need(z==confirmed)
    for j,b in enumerate(lines,m['first']):
        p=src/f'{j:012d}.unit'
        if p.exists(): need(p.read_bytes()==b)
    for j in range(m['first'],m['last']+1):
        (src/f'{j:012d}.unit').unlink(missing_ok=True);cut('reclaim-'+str(j-m['first']))
    sync(src)
def scan(d,anchor,confirmed):
    a=anchor.copy();last=None;used=set()
    for p in sorted(d.glob('*.json')):
        m=json.loads(p.read_bytes());need(p==names(d,m)[1]);lines,a=read_segment(d,m,a);last=json.loads(lines[-1])['state'];used.add(names(d,m)[0])
    need(a==confirmed);return a,last
CUTS=[k+'-'+s for k in ('body','manifest') for s in ('half','written','fsync','link','dirsync')]
def killed(fn,cut):
    pid=os.fork()
    if pid==0:
        try: fn(lambda p:os.kill(os.getpid(),signal.SIGKILL) if p==cut else None)
        except BaseException: os._exit(3)
        os._exit(0)
    _,status=os.waitpid(pid,0);need(os.WIFSIGNALED(status) and os.WTERMSIG(status)==signal.SIGKILL)
def main():
    a=initial();m1,z1=manifest(rows[:2],a);m2,z2=manifest(rows[2:],z1)
    need(z2['digest']=='2b9e9a9fafffd6f112404309cf3e877651a39e653e222cfd59bbe0efb842f755')
    need(z2['state']=='0055509a873064bd4483627d0c5fd94765a7930d8d53adcb35a00a40fc9e3be5')
    tests=0;rejects=0
    def reject(fn):
        nonlocal rejects
        try:fn()
        except (ValueError,OSError,EOFError):rejects+=1;return
        raise RuntimeError('unexpected acceptance')
    with tempfile.TemporaryDirectory() as t:
        top=Path(t)
        for segment,lines,anchor,expected in [(1,rows[:2],a,z1),(2,rows[2:],z1,z2)]:
            for i,cut in enumerate(CUTS):
                d=top/f'{segment}-{i}';d.mkdir()
                if segment==2:publish(d,rows[:2],a)
                killed(lambda hook:publish(d,lines,anchor,hook),cut)
                # Previous confirmed prefix still reads; pending body is not a confirmed segment.
                if segment==2:need(read_segment(d,m1,a)[1]==z1)
                need(publish(d,lines,anchor)[1]==expected);need(scan(d,a,expected)[0]==expected)
                tests+=1
        d=top/'normal';d.mkdir();src=top/'source';src.mkdir()
        for j,b in enumerate(rows,1):(src/f'{j:012d}.unit').write_bytes(b)
        publish(d,rows[:2],a);publish(d,rows[2:],z1)
        reject(lambda:reclaim(src,d,m1,a,z2));need(len(list(src.glob('*.unit')))==4)
        for i in range(2):
            for j,b in enumerate(rows[:2],1):(src/f'{j:012d}.unit').write_bytes(b)
            killed(lambda hook:reclaim(src,d,m1,a,z1,hook),'reclaim-'+str(i));reclaim(src,d,m1,a,z1)
            need(len(list(src.glob('*.unit')))==2);need(scan(d,a,z2)[0]==z2);tests+=1
        need(read_segment(d,m2,z1)[1]==z2)
        reject(lambda:scan(d,a,z1));reject(lambda:scan(d,a,{**z2,'digest':'0'*64}))
        body,meta=names(d,m2);b=body.read_bytes();body.unlink();reject(lambda:publish(d,rows[2:],z1));body.write_bytes(b)
        body.write_bytes(b[:-1]);reject(lambda:scan(d,a,z2));body.write_bytes(b)
        q=meta.read_bytes();meta.unlink();reject(lambda:scan(d,a,z2));meta.write_bytes(q)
        reject(lambda:publish(d,[rows[2],rows[2]],z1))
        # Actual canonical state bytes available from last archived record; no machine restore.
        end,state=scan(d,a,z2);need(H(J(state))==z2['state'])
        result=dict(sourceBlob='672fa4a5c4b6219925948194b186461ee4952bac',root=a['state'],units=4,segments=2,rawBytes=sum(map(len,rows)),gzipBytes=sum(p.stat().st_size for p in d.glob('*.gz')),sigkill=tests,rejected=rejects,head=end,manifests=[m1,m2],machine_units=0,scope='actual local exclusive process interruption; no power-loss, full-tape or machine restore')
        print(json.dumps(result,indent=2))
if __name__=='__main__':main()
