"""D04 external segment storage refinement. No engine import, no machine execution.
Canonical rows and manifest schema inherited from D04_VERSION_ARCHIVE and SEGMENT_PERSISTENCE.
Exclusive local writer; externally supplied trusted head and segment manifests required.
"""
import gzip, hashlib, json, os, tempfile, sys
from pathlib import Path
H = lambda b: hashlib.sha256(b).hexdigest()
J = lambda x: json.dumps(x, ensure_ascii=False, separators=(',', ':')).encode()
CAP = 71_303_168
LIMIT = 4352

def require(x, msg):
    if not x: raise ValueError(msg)

def sync(d):
    fd = os.open(d, os.O_RDONLY | os.O_DIRECTORY)
    try: os.fsync(fd)
    finally: os.close(fd)

def root_anchor(root):
    h=H(J(root));return dict(index=0,digest=h,state=h,manifest=h)

def paths(directory, m):
    stem=directory/f"{m['first']:012d}-{m['last']:012d}"
    return stem.with_suffix('.jsonl.gz'),stem.with_suffix('.json')

class Segment:
    def __init__(self,root,anchor,limit):
        self.identity=root['identity'];self.anchor=anchor.copy();self.head=anchor.copy()
        self.limit=limit;self.digest=hashlib.sha256();self.size=0;self.maximum=0;self.last=None
    def add(self,b):
        require(0<len(b)<=self.limit and b.endswith(b'\n'),'row limit/framing')
        require(self.head['index']-self.anchor['index']<LIMIT and self.size+len(b)<=CAP,'segment budget')
        x=json.loads(b);a=self.head;i=self.identity
        require(J(x)+b'\n'==b,'canonical row')
        require((x['index'],x['prev'],x['before'])==(a['index']+1,a['digest'],a['state']),'unit chain')
        require(x['state']['identity']==i and (x['engine'],x['format'],x['run'])==(i['engine'],i['journal'],i['run']),'identity')
        require(x['after']==H(J(x['state'])) and all(e['ordinal']==k for k,e in enumerate(x['events'])),'state/event')
        a.update(index=x['index'],digest=H(b),state=x['after']);self.last=x['state']
        self.digest.update(b);self.size+=len(b);self.maximum=max(self.maximum,len(b))
    def finish(self):
        a,z=self.anchor,self.head.copy();require(self.last is not None,'empty segment')
        m=dict(first=a['index']+1,last=z['index'],previous=a['digest'],firstBefore=a['state'],lastDigest=z['digest'],lastState=z['state'],bytes=self.size,sha256=self.digest.hexdigest(),previousSegment=a['manifest'])
        z['manifest']=H(J(m));return m,z

def scan_body(path,root,anchor,limit,expected):
    s=Segment(root,anchor,limit)
    with gzip.open(path,'rb') as f:
        while b:=f.readline(limit+1):s.add(b)
    m,z=s.finish();require(m==expected,'manifest mismatch');return z,s.last,s.maximum

def read_segment(directory,root,anchor,limit,expected):
    body,meta=paths(directory,expected)
    require(meta.read_bytes()==J(expected),'manifest bytes')
    return scan_body(body,root,anchor,limit,expected)

def publish_link(tmp,path):
    # Existing bytes are immutable; content is verified by caller before reuse.
    if not path.exists():os.link(tmp,path)
    sync(path.parent)

def publish(directory,root,anchor,limit,expected,source):
    body,meta=paths(directory,expected);require(not meta.exists() or body.exists(),'missing committed body')
    fd,tmp=tempfile.mkstemp(prefix='.pending-body-',dir=directory);tmp=Path(tmp)
    try:
        s=Segment(root,anchor,limit)
        with os.fdopen(fd,'wb') as raw:
            with gzip.GzipFile(filename='',mode='wb',fileobj=raw,mtime=0,compresslevel=9) as out:
                for b in source:s.add(b);out.write(b)
            raw.flush();os.fsync(raw.fileno())
        m,z=s.finish();require(m==expected,'source differs from trusted manifest')
        scan_body(tmp,root,anchor,limit,expected)
        if body.exists():scan_body(body,root,anchor,limit,expected)
        publish_link(tmp,body)
        fd,mt=tempfile.mkstemp(prefix='.pending-manifest-',dir=directory);mt=Path(mt)
        try:
            with os.fdopen(fd,'wb') as f:f.write(J(m));f.flush();os.fsync(f.fileno())
            if meta.exists():require(meta.read_bytes()==J(m),'immutable manifest')
            publish_link(mt,meta)
        finally:mt.unlink(missing_ok=True)
        require(read_segment(directory,root,anchor,limit,expected)[0]==z,'readback')
        return z
    finally:tmp.unlink(missing_ok=True);sync(directory)

def recover(directory,root,anchor,limit,manifests,confirmed,checkpoint=None):
    if checkpoint is not None:require(H(J(checkpoint))==anchor['state'] and checkpoint['identity']==root['identity'],'checkpoint bytes')
    else:require(anchor==root_anchor(root),'missing trusted checkpoint')
    z=anchor.copy();last=checkpoint or root
    for m in manifests:z,last,_=read_segment(directory,root,z,limit,m)
    require(z==confirmed,'confirmed head mismatch');require(H(J(last))==z['state'],'last state')
    return last

def reclaim_copies(directory,root,anchor,limit,manifest,confirmed,spool):
    z,_,_=read_segment(directory,root,anchor,limit,manifest);require(z==confirmed,'unconfirmed reclaim')
    body,_=paths(directory,manifest)
    # Verify every extant source before deleting any. Only test copies are used in main.
    with gzip.open(body,'rb') as f:
        for n in range(manifest['first'],manifest['last']+1):
            p=spool/f'{n:012d}.unit';b=f.readline(limit+1)
            if p.exists():require(p.read_bytes()==b,'source differs')
    for n in range(manifest['first'],manifest['last']+1):(spool/f'{n:012d}.unit').unlink(missing_ok=True)
    sync(spool)

def rawcheck(path,meta):
    h=hashlib.sha256();size=0
    with gzip.open(path,'rb') as f:
        while b:=f.read(65536):h.update(b);size+=len(b)
    require(h.hexdigest()==meta['sha256'] and size==meta['bytes'],'original archive identity')

def main(repo,out):
    design=repo/'design';read=lambda p:json.loads((design/p).read_bytes())
    info=read('verified_d04_word_journal.json');dense=read('verified_d04_word_capacity.json');prior=read('verified_d04_version_archive.json')['runs']
    ap=design/'d04_word_arms.jsonl.gz';dp=design/'d04_word_dense.jsonl.gz';rawcheck(ap,info['archive']);rawcheck(dp,dense['archive'])
    out.mkdir(parents=True,exist_ok=False);results=[];rejected=0
    def reject(fn):
        nonlocal rejected
        try:fn()
        except (ValueError,OSError,EOFError):rejected+=1;return
        raise RuntimeError('unexpected acceptance')
    def run(root,source,ref,head,limit):
        directory=out/root['identity']['run'];directory.mkdir();spool=directory/'spool';spool.mkdir()
        a=root_anchor(root);initial=a.copy();ms=ref['archive']['segments'];checkpoints=[];maximum=0;count=0
        for m in ms:
            # Original canonical rows staged in bounded independent test copies; originals never deleted.
            for n in range(m['first'],m['last']+1):
                b=next(source);(spool/f'{n:012d}.unit').write_bytes(b);count+=1
            sync(spool)
            def rows():
                for n in range(m['first'],m['last']+1):yield (spool/f'{n:012d}.unit').read_bytes()
            z=publish(directory,root,a,limit,m,rows());require(publish(directory,root,a,limit,m,rows())==z,'idempotence')
            q,last,peak=read_segment(directory,root,a,limit,m);require(q==z,'read')
            maximum=max(maximum,peak);checkpoints.append((z,last));reclaim_copies(directory,root,a,limit,m,z,spool);a=z
        require(next(source,None) is None and count==head['index'],'source length')
        expected=dict(**head,manifest=ref['archive']['anchor']['manifest']);require(a==expected,'original head')
        last=recover(directory,root,initial,limit,ms,expected);suffixes=0
        for i,(anchor,state) in enumerate(checkpoints[:-1],1):
            require(recover(directory,root,anchor,limit,ms[i:],expected,state)==last,'suffix state');suffixes+=1
        reject(lambda:recover(directory,root,initial,limit,ms[:-1],expected))
        reject(lambda:recover(directory,root,initial,limit,ms,{**expected,'digest':'0'*64}))
        if len(ms)>1:reject(lambda:recover(directory,root,initial,limit,[ms[1],ms[0],*ms[2:]],expected))
        body,_=paths(directory,ms[-1]);raw=body.read_bytes();body.write_bytes(raw[:-1]);reject(lambda:recover(directory,root,initial,limit,ms,expected));body.write_bytes(raw)
        reject(lambda:read_segment(directory,root,initial,1,ms[0]))
        reject(lambda:reclaim_copies(directory,root,initial,limit,ms[0],{**expected,'manifest':'0'*64},spool))
        require(not list(spool.iterdir()),'unreclaimed copies');require(recover(directory,root,initial,limit,ms,expected)==last,'final readback')
        results.append(dict(run=root['identity']['run'],units=count,segments=len(ms),suffixes=suffixes,rawBytes=sum(m['bytes'] for m in ms),gzipBytes=sum(paths(directory,m)[0].stat().st_size for m in ms),maxUnit=maximum,head=expected))
    with gzip.open(ap,'rb') as f:
        for i,b in enumerate(f):
            arm=json.loads(b);require(H(J(arm['root']))==arm['digest'],'root');run(arm['root'],(J(x)+b'\n' for x in arm['packets']),prior[i],info['arms'][i]['head'],16384)
    with gzip.open(dp,'rb') as f:
        root=json.loads(f.readline(65537));require(H(J(root))==dense['root'],'dense root');run(root,iter(lambda:f.readline(65537),b''),prior[-1],dense['head'],65536)
    return dict(runs=results,totals=dict(units=sum(x['units'] for x in results),segments=sum(x['segments'] for x in results),suffixes=sum(x['suffixes'] for x in results),rawBytes=sum(x['rawBytes'] for x in results),gzipBytes=sum(x['gzipBytes'] for x in results),rejected=rejected,reclaimedCopies=sum(x['units'] for x in results)),machine_units=0,scope='actual local gzip streaming and durable publication on archived data only; existing trusted manifests and heads; test copies reclaimed; no new crash test, full tape, concurrent writer or machine restore')
if __name__=='__main__':print(json.dumps(main(Path(sys.argv[1]),Path(sys.argv[2])),indent=2))
