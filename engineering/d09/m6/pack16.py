"""M6 PACK16: storage-only qualification against the audited M5 boundary.
No machine or authority writes. Catalog hash is supplied out of band on reopen.
The old M5 runtime remains authoritative; no online migration is implemented.
"""
import argparse, fcntl, gzip, hashlib, importlib.util, io, json, os, shutil, sqlite3, stat, struct, sys, tempfile, time
from pathlib import Path
H=lambda b:hashlib.sha256(b).hexdigest()
J=lambda o:json.dumps(o,sort_keys=True,separators=(',',':')).encode()
DB='a5e78b405bc3c2c98d0f97eb9fff9d0104e10e0b660e04ce04a5a98bdbfb8931'
ROOT='a13d7ab292472a052714c68fcac44728dc0649da00778eabc036463579219636'
STATE='219220b48973addb30a2d962581b12c1178beebbe7ca5f0b75b7c4deec391972'
UNIT='70c4edc3b09c7cad85b0424f0555b8426029376856bb414c78b9406926bce6ee'
U=2176; W=17; G=16; GROUPS=8; MAX=4*1024*1024; HEADER=131072
MAGIC=b'ASMPACK1'; PN=lambda g:f'group-{g:02d}.pack'
def require(ok,msg):
    if not ok: raise ValueError(msg)
def filehash(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def syncdir(p):
    fd=os.open(p,os.O_RDONLY|os.O_DIRECTORY)
    try:os.fsync(fd)
    finally:os.close(fd)
def durable(p,b):
    with p.open('xb') as f:f.write(b);f.flush();os.fsync(f.fileno())
    syncdir(p.parent)
def names(g):
    for tick in range(g*G,(g+1)*G):
        lo=tick*W+1;hi=lo+W-1
        for i in range(lo,hi+1):yield f'obs/{i:012d}.unit'
        stem=f'segments/{lo:012d}-{hi:012d}'
        yield stem+'.json';yield stem+'.jsonl.gz'
def load(repo):
    p=repo/'engineering/d09/m3/store.py';require(filehash(p)=='39d8d3e5ae835972782791ff68b70725bf3f2f8f3ce947ae468f484c21cdcc03','store pin')
    spec=importlib.util.spec_from_file_location('m3_seal',p);s=importlib.util.module_from_spec(spec);spec.loader.exec_module(s)
    sys.path.insert(0,str(repo/'design'));import d04_stream_archive as seg
    return s,seg

def create(source,out):
    w=source/'integrated/writer';db=source/'integrated/authority/ledger.db'
    require(filehash(db)==DB,'source ledger');require(H((w/'root').read_bytes())==ROOT,'root')
    require(not out.exists(),'output exists');out.mkdir();groups=[];source_hashes={}
    expected=set(n for g in range(GROUPS) for n in names(g))
    require(expected=={str(p.relative_to(w)) for folder in ('obs','segments') for p in (w/folder).iterdir() if p.is_file()},'source inventory')
    for g in range(GROUPS):
        rows=[];offset=0
        for n in names(g):
            p=w/n;require(p.is_file() and not p.is_symlink(),'source regular file');size=p.stat().st_size;require(0<size<=MAX,'source size')
            h=filehash(p);source_hashes[n]=h;rows.append([n,offset,size,h]);offset+=size
        head=J({'group':g,'rows':rows});require(len(head)<=HEADER,'header size')
        p=out/PN(g)
        with p.open('xb') as f:
            f.write(MAGIC+struct.pack('>Q',len(head))+head)
            for n,_,size,h in rows:
                b=(w/n).read_bytes();require(len(b)==size and H(b)==h,'source changed');f.write(b)
            f.flush();os.fsync(f.fileno())
        syncdir(out);groups.append({'group':g,'file':p.name,'sha256':filehash(p),'size':p.stat().st_size,'payload':offset,'index_bytes':len(head)})
    catalog=J({'schema':'ASM-PACK16-v1','ledger_sha256':DB,'root':ROOT,'head':{'u':U,'a':U,'v':4480,'unit':UNIT,'state':STATE},'groups':groups})
    durable(out/'catalog.json',catalog);return H(catalog),source_hashes

class Reader:
    def __init__(self,out,pin,store):
        self.out=out;self.s=store.Sealed();self.cache=None;self.reads=0;self.payload=0
        try:
            raw=(out/'catalog.json').read_bytes();require(H(raw)==pin,'catalog pin');c=json.loads(raw);require(J(c)==raw,'catalog canonical')
            require(c['schema']=='ASM-PACK16-v1' and c['ledger_sha256']==DB and c['root']==ROOT and c['head']=={'u':U,'a':U,'v':4480,'unit':UNIT,'state':STATE},'authority identity')
            require(len(c['groups'])==GROUPS,'group count');self.groups=c['groups'];self.pin=pin
            for g,rec in enumerate(self.groups):
                require(rec['group']==g and rec['file']==PN(g),'group identity');p=out/PN(g)
                require(not p.is_symlink() and p.stat().st_size==rec['size'],'group size/type')
                self.s.seal_bytes(p,rec['sha256']);self.index(g)
            self.guard()
        except BaseException:self.close();raise
    def close(self):self.s.clear();self.cache=None
    def guard(self):
        require(self.s.valid(),'lease/path identity');require(all(stat.S_ISREG(os.lstat(self.out/r['file']).st_mode) for r in self.groups),'path type')
    def index(self,g):
        if self.cache is not None and self.cache[0]==g:return self.cache[1:]
        p=self.out/PN(g);fd=self.s.files[str(p)][0];prefix=os.pread(fd,16,0)
        require(prefix[:8]==MAGIC and len(prefix)==16,'magic');n=struct.unpack('>Q',prefix[8:])[0];require(0<n<=HEADER,'index size')
        b=os.pread(fd,n,16);require(len(b)==n,'index short');head=json.loads(b);require(J(head)==b and head['group']==g,'index canonical')
        rows=head['rows'];require([r[0] for r in rows]==list(names(g)),'exact ordered paths');off=0
        for name,offset,size,h in rows:
            require(offset==off and 0<size<=MAX and len(h)==64,'index bounds');off+=size
        rec=self.groups[g];require(16+n+off==rec['size'] and n==rec['index_bytes'] and off==rec['payload'],'index extent')
        self.cache=(g,16+n,{r[0]:r[1:] for r in rows});return self.cache[1:]
    def read(self,g,name):
        self.guard();start,rows=self.index(g);require(name in rows,'unknown object');off,size,h=rows[name]
        fd=self.s.files[str(self.out/PN(g))][0];b=os.pread(fd,size,start+off)
        require(len(b)==size and H(b)==h,'object hash');self.guard();self.reads+=1;self.payload+=len(b);return b

def verify(source,out,pin,store,seg):
    w=source/'integrated/writer';dbp=source/'integrated/authority/ledger.db';require(filehash(dbp)==DB,'source ledger');root=json.loads((w/'root').read_bytes());anchor=seg.root_anchor(root);require(anchor['digest']==ROOT,'source root')
    r=Reader(out,pin,store);t=time.monotonic();obs=units=segments=0;max_bytes=0;head=None
    try:
        with sqlite3.connect(dbp.as_uri()+'?mode=ro',uri=True) as db:
            one=lambda s,*p:db.execute(s,p).fetchone();require(one('pragma integrity_check')==('ok',),'db integrity');require(one('select u,a,rev from runs')==(U,U,4480),'watermark');require(one('select count(*) from requests')==(4480,),'receipts');require(one('select count(*) from conflicts')==(0,),'conflicts')
            for tick in range(128):
                g=tick//G;lo=tick*W+1;hi=lo+W-1;stem=f'segments/{lo:012d}-{hi:012d}'
                for i in range(lo,hi+1):
                    n=f'obs/{i:012d}.unit';b=r.read(g,n);require(b==(w/n).read_bytes(),'source observation bytes');max_bytes=max(max_bytes,len(b));h=H(b);unit=one('select h from units where i=?',i)[0]
                    require(one('select h,unit from obs where i=?',i)==(h,unit) and one('select side,unit from issued where i=?',i)==(h,unit),'observation authority');obs+=1
                mb=r.read(g,stem+'.json');body=r.read(g,stem+'.jsonl.gz');require(mb==(w/(stem+'.json')).read_bytes() and body==(w/(stem+'.jsonl.gz')).read_bytes(),'archive original bytes')
                require(one('select m,h from archives where i=?',hi)==(mb,H(mb)),'manifest authority');s=seg.Segment(root,anchor,65536)
                with gzip.GzipFile(fileobj=io.BytesIO(body),mode='rb') as f:
                    for i in range(lo,hi+1):
                        b=f.readline(65537);s.add(b);x=json.loads(b);require(b==(source/'plain'/f'{i:012d}.unit').read_bytes(),'reference row');require(one('select h,b,z from units where i=?',i)==(H(b),x['before'],x['after']),'unit authority');units+=1
                    require(f.read(1)==b'','trailing rows')
                m,anchor=s.finish();require(seg.J(m)==mb,'segment chain');segments+=1
            require(anchor['index']==U and anchor['digest']==UNIT and anchor['state']==STATE,'terminal state');head=anchor
        require((r.reads,obs,units,segments)==(2432,2176,2176,128),'coverage')
        return {'logical_objects':r.reads,'observations':obs,'units':units,'segments':segments,'receipts':4480,'head':head,'group_leases':len(r.s),'payload_bytes':r.payload,'max_object_bytes':max_bytes,'seconds':time.monotonic()-t,'metadata_checks':r.s.checks,'group_index_cache_limit':304}
    finally:r.close()

def negative(out,pin,store):
    results={}
    def rejects(label,fn):
        try:fn()
        except (ValueError,OSError,KeyError,TypeError) as e:results[label]=type(e).__name__+': '+str(e);return
        raise RuntimeError('accepted '+label)
    def reopen(p):
        r=Reader(p,pin,store);r.close()
    rejects('wrong_external_pin',lambda: Reader(out,'0'*64,store))
    with tempfile.TemporaryDirectory(dir=out.parent) as td:
        t=Path(td)
        # Hard link the untouched groups only; all mutations apply to independent group-00 copies.
        for p in out.iterdir():
            if p.name=='group-00.pack' or p.name=='catalog.json':shutil.copyfile(p,t/p.name)
            else:os.link(p,t/p.name)
        p=t/'group-00.pack';orig=out/p.name;cat=t/'catalog.json';raw=cat.read_bytes()
        cat.write_bytes(raw+b' ');rejects('catalog_mutation',lambda:reopen(t));cat.write_bytes(raw)
        p.unlink();rejects('missing_group',lambda:reopen(t));shutil.copyfile(orig,p)
        with p.open('r+b') as f:f.seek(-1,2);b=f.read(1);f.seek(-1,2);f.write(bytes([b[0]^1]))
        rejects('same_length_payload_mutation',lambda:reopen(t));shutil.copyfile(orig,p)
        with p.open('r+b') as f:f.truncate(p.stat().st_size-1)
        rejects('truncation',lambda:reopen(t));shutil.copyfile(orig,p)
        with p.open('r+b') as f:f.seek(20);b=f.read(1);f.seek(20);f.write(bytes([b[0]^1]))
        rejects('index_mutation',lambda:reopen(t));shutil.copyfile(orig,p)
        # Post-auth path replacement: same bytes and length, different inode.
        r=Reader(t,pin,store)
        try:
            tmp=t/'replacement';shutil.copyfile(orig,tmp);os.replace(tmp,p);rejects('live_identical_replacement',r.guard)
        finally:r.close()
        r=Reader(t,pin,store)
        try:
            p.unlink();rejects('live_unlink',r.guard)
        finally:r.close()
        shutil.copyfile(orig,p);r=Reader(t,pin,store)
        try:
            # Actual kernel lease break request, not simulated signal.
            before=store.breaks()
            try:fd=os.open(p,os.O_WRONLY|os.O_NONBLOCK)
            except BlockingIOError as e:results['writer_open_blocked']=str(e)
            else:os.close(fd);raise RuntimeError('writer opened leased group')
            deadline=time.monotonic()+1
            while store.breaks()==before and time.monotonic()<deadline:time.sleep(.01)
            require(store.breaks()>before,'no actual SIGIO lease-break signal');rejects('live_kernel_lease_break',r.guard)
        finally:r.close()
    return results

def main(repo,source,out):
    store,seg=load(repo);w=source/'integrated/writer';start=time.monotonic();source_before={str(p.relative_to(source)):filehash(p) for p in source.rglob('*') if p.is_file()}
    pin,hashes=create(source,out);created=time.monotonic()-start
    first=verify(source,out,pin,store,seg);neg=negative(out,pin,store);second=verify(source,out,pin,store,seg)
    after={str(p.relative_to(source)):filehash(p) for p in source.rglob('*') if p.is_file()};require(source_before==after,'source run mutated');require(len(neg)==10,'negative coverage')
    result={'status':'PACK_STORAGE_ONLY_PASS','catalog_sha256':pin,'source_db_sha256':DB,'source_files_unchanged':len(after),'source_object_hashes':len(hashes),'group_count':GROUPS,'group_ticks':G,'first':first,'reopen':second,'negative_tests':neg,'create_seconds':created,'pack_bytes':sum((out/PN(g)).stat().st_size for g in range(GROUPS)),'new_machine_advances':0,'authority_writes':0,'m5_runtime_guard_changed':False,'formal_D':False}
    durable(out/'result.json',json.dumps(result,indent=2).encode()+b'\n');print(json.dumps(result,indent=2))
if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('repo',type=Path);ap.add_argument('source',type=Path);ap.add_argument('out',type=Path);a=ap.parse_args();main(a.repo.resolve(),a.source.resolve(),a.out.resolve())
