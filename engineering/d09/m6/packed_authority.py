"""Fixed M5 boundary: real M3 worker recovery from packed history only.
No advance or authority writes. No online publication implementation.
"""
import os,sys,io,gzip,json,inspect,textwrap,hashlib,types,shutil,resource,signal,time,sqlite3
from pathlib import Path
import pack16 as p
if not __debug__:raise RuntimeError("assertions must remain enabled")
PIN='1cab21daf71e35327754aa2b181da1c9c22c267c4aaea8dd158e7788fac31905'

def configure(repo):
    sys.path.insert(0,str(repo/'engineering/d09/m5'))
    import extend
    m1,m,base,_=extend.configure()
    import store
    def adapt(method,replacements):
        s=textwrap.dedent(inspect.getsource(method))
        for a,b in replacements:
            assert s.count(a)==1,(a,s.count(a));s=s.replace(a,b)
        ns=dict(m.__dict__,io=io);exec(compile(s,'<M6-B:'+method.__name__+'>','exec'),ns);return ns[method.__name__]
    auth=adapt(m.StreamingResident._full_auth,[
        ('self.seals.clear(); self.seals.reset_breaks()\n        self.root_bytes()', 'self.seals.clear(); self.seals.reset_breaks()\n        self.reader = p_reader(self)\n        self.seals = self.reader.s\n        self.root_bytes()'),
        ("try: msize = meta_path.stat().st_size\n            except OSError: msize = 0\n            self._add('manifest_bytes', msize)\n            self.seals.seal_bytes(meta_path, stored_h)\n            self._add('archive_manifest_seals')\n            fd, dev, ino, size = self.seals.open_sealed(body_path)\n            try:\n                hr = HashingReader(fd)","meta = self.packed(meta_path)\n            require(meta == mb and H(meta) == stored_h, 'packed manifest')\n            self._add('manifest_bytes', len(meta))\n            self._add('archive_manifest_seals')\n            body = self.packed(body_path); size = len(body); fd = None\n            try:\n                hr = io.BytesIO(body)"),
        ("require(hr.size == size, 'archive compressed size')\n                self._add('archive_body_reads'); self._add('archive_compressed_bytes', hr.size)\n                peak('archive_body_compressed_bytes', hr.size)","require(hr.tell() == size, 'archive compressed size')\n                self._add('archive_body_reads'); self._add('archive_compressed_bytes', size)\n                peak('archive_body_compressed_bytes', size)"),
        ("try:\n                    self.seals.register(body_path, fd, dev, ino, hr.h.hexdigest(), hr.size)\n                finally:\n                    fd = None", "self.reader.guard()"),
        ("try:\n                size = p.stat().st_size\n            except OSError:\n                self._add('confirmed_observation_missing')\n                continue", "raw = self.packed(p); size = len(raw)"),
        ("try:\n                self.seals.seal_bytes(p, h)\n            except (FileNotFoundError, Invalid, OSError):\n                self._add('confirmed_observation_bad')\n                continue", "require(H(raw) == h and l.one('select side,unit from issued where i=?',idx)==(h,snap_units[idx]), 'packed observation')")])
    auth.__globals__['p_reader']=lambda self:p.Reader(self.w.parent/'packs',PIN,store)
    boundary=adapt(m.StreamingResident._record_boundary,[
        ("paths(l.a, m)[0].stat().st_size", "len(self.packed(paths(l.a,m)[0]))"),
        ("obs_files = sorted(l.o.glob('*.unit'))\n    obs_bytes = sum(p.stat().st_size for p in obs_files)","obs_files = range(u)\n    obs_bytes = sum(self.packed_size(l.o / name(i)) for i in range(1,u+1))"),
        ("sealed['files'] == len(self.obs_sealed) + 2 * len(self.sealed_archives)","sealed['files'] == 8 and len(self.obs_sealed)==u and len(self.sealed_archives)==u//WIDTH")])
    class Packed(base):
        def __init__(self,home):
            if not home.is_dir() or home.name.endswith('.stage') or home.is_symlink():raise ValueError('not published')
            assert p.filehash(home/'authority/ledger.db')==p.DB
            super().__init__(home,extend.old.RUN,extend.old.EPOCH)
            self.reader=None; self.l.sql('pragma query_only=ON')
            assert self.l.one('pragma query_only')==(1,)
            self._orig.update(history=self.history_p,original=self.original_p,segment=self.segment_p,observation=self.observation_p)
        def stale_guard(self):
            if any(q!=self.active for q in self.w.glob('m3-active-*')):raise ValueError('PRESERVED_ACTIVE_RESIDUE')
            if self.stage.exists():raise ValueError('PRESERVED_STAGE')
            assert resource.getrlimit(resource.RLIMIT_NOFILE)[0]>=64
            assert shutil.disk_usage(self.w).free>=12*1024**3
            assert not list(self.l.o.iterdir()) and not list(self.l.a.iterdir()) and not list(self.l.s.iterdir()),'loose history or spool prohibited'
            t=self.l.state();assert (t['u'],t['a'],t['v'],t['locked'])==(2176,2176,4480,False)
            assert self.l.one('select count(*) from requests')==(4480,)
        def packed_key(self,path):
            n=str(path.relative_to(self.w));i=int(path.name[:12]);assert 1<=i<=2176
            return (i-1)//272,n
        def packed(self,path):
            g,n=self.packed_key(path);return self.reader.read(g,n)
        def packed_size(self,path):
            g,n=self.packed_key(path);self.reader.guard();return self.reader.index(g)[1][n][1]
        _full_auth=auth
        _record_boundary=boundary
        def _obs_complete(self):
            self.reader.guard();assert len(self.obs_sealed)==len(self.snap_obs)==2176
            return super()._obs_complete()
        def segment_p(self,manifest):
            l=self.l;body,meta=m.paths(l.a,manifest);raw=self.packed(meta)
            assert raw==m.J(manifest) and l.one('select m,h from archives where i=?',manifest['last'])==(raw,m.H(raw))
            s=m.Segment(l.root,l.anchor(manifest['first']-1),m.LIMIT)
            rows=[]
            with gzip.GzipFile(fileobj=io.BytesIO(self.packed(body))) as f:
                for i in range(manifest['first'],manifest['last']+1):
                    b=f.readline(m.LIMIT+1);s.add(b);x=json.loads(b);assert (m.H(b),x['before'],x['after'])==l.unit(i);rows.append(b)
                assert not f.read(1)
            mm,z=s.finish();assert mm==manifest and z==l.anchor(manifest['last']);return z
        def original_p(self,i):
            l=self.l;assert 1<=i<=2176;manifest=l.archived(l.one('select min(i) from archives where i>=?',i)[0]);self.segment_p(manifest)
            with gzip.GzipFile(fileobj=io.BytesIO(self.packed(m.paths(l.a,manifest)[0]))) as f:
                for j in range(manifest['first'],i+1):b=f.readline(m.LIMIT+1)
            assert m.H(b)==l.unit(i)[0];return b
        def history_p(self):
            l=self.l;out=[]
            for (i,) in l.sql('select i from archives where i>0 order by i'):
                mm=l.archived(i);assert mm['first']==len(out)+1 and self.segment_p(mm)==l.anchor(i)
                with gzip.GzipFile(fileobj=io.BytesIO(self.packed(m.paths(l.a,mm)[0]))) as f:out.extend(f)
            assert len(out)==2176;return out
        def observation_p(self,i):
            l=self.l;assert 1<=i<=2176;r=l.one('select h,unit,rev from obs where i=?',i);assert r and r[1]==l.unit(i)[0] and m.H(self.packed(l.o/m.name(i)))==r[0];return r
        def act(self,op,i=0,cut=None):
            assert op in ('recover','finish','receipt'),'zero-advance read-only protocol'
            return super().act(op,i,cut)
        def inspect(self,go=False):
            assert not go,'zero-advance read-only protocol';return super().inspect(go)
    return m,Packed

def install(source,packs,dest,cut='none'):
    assert not dest.exists() and not dest.name.endswith('.stage');stage=dest.with_name(dest.name+'.stage');assert not stage.exists();stage.mkdir()
    (stage/'writer').mkdir();(stage/'authority').mkdir();(stage/'packs').mkdir()
    for n in ('obs','segments','units','alternate'):(stage/'writer'/n).mkdir()
    for src,dst in [(source/'integrated/writer/root',stage/'writer/root'),(source/'integrated/authority/ledger.db',stage/'authority/ledger.db')]+[(packs/n,stage/'packs'/n) for n in ['catalog.json']+[p.PN(g) for g in range(8)]]:
        shutil.copyfile(src,dst)
        with dst.open('rb') as f:os.fsync(f.fileno())
        assert p.filehash(src)==p.filehash(dst)
    assert p.filehash(stage/'writer/root')==p.ROOT and p.filehash(stage/'authority/ledger.db')==p.DB and p.filehash(stage/'packs/catalog.json')==PIN
    catalog=json.loads((stage/'packs/catalog.json').read_bytes())
    for rec in catalog['groups']:assert p.filehash(stage/'packs'/rec['file'])==rec['sha256']
    for d in [*list((stage/'writer').iterdir())[:0],*(stage/'writer'/n for n in ('obs','segments','units','alternate')),stage/'writer',stage/'authority',stage/'packs',stage]:p.syncdir(d)
    p.syncdir(stage.parent)
    if cut=='before':os.kill(os.getpid(),signal.SIGKILL)
    os.rename(stage,dest)
    if cut=='after':os.kill(os.getpid(),signal.SIGKILL)
    p.syncdir(dest.parent)

def verify(repo,source,dest,mode):
    assert dest.is_dir() and not dest.name.endswith('.stage'),'not published'
    resource.setrlimit(resource.RLIMIT_NOFILE,(64,resource.getrlimit(resource.RLIMIT_NOFILE)[1]))
    m,cls=configure(repo);m.reset();a=cls(dest);start=time.monotonic()
    try:
        t=a.l.state();r=a.act('recover');assert r==dict(token=t,status='BUDGET_END');assert a.worker_head=={'index':2176,'digest':p.UNIT,'state':p.STATE}
        assert len(a.seals)==8 and m.FULL_AUTHS[-1]['rows_validated']==2176
        if mode=='full':
            rows=a.l.history();assert len(rows)==2176 and all(b==(source/'plain'/m.name(i)).read_bytes() for i,b in enumerate(rows,1));del rows
            for i in range(1,2177):assert a.l.observation(i)
            for i in (1,272,273,1088,2176):assert a.act('receipt',i)['digest']==p.H((source/'plain'/m.name(i)).read_bytes())
            assert a.act('finish')['status']=='BUDGET_END'
        assert a.l.state()==t and a.l.one('select count(*) from requests')==(4480,)
        try:a.act('advance',2177)
        except AssertionError:pass
        else:raise ValueError('unexpected advance')
        result=dict(mode=mode,status='PASS',state=t,head=a.worker_head,leases=len(a.seals),fd_limit=64,worker_calls=len(m.WORKER_CALLS),worker_validate_rows=sum(x['rows'] for x in m.WORKER_CALLS if x['kind']=='validate'),new_advances=sum(x['kind']=='advance' for x in m.WORKER_CALLS),auth=m.FULL_AUTHS,boundaries=m.BOUNDARIES,read_objects=a.reader.reads,elapsed=time.monotonic()-start)
    finally:a.close()
    assert p.filehash(dest/'authority/ledger.db')==p.DB
    print(json.dumps(result,indent=2))
if __name__=='__main__':
    op,*args=sys.argv[1:]
    if op=='install':install(*map(Path,args[:3]),args[3])
    elif op=='verify':verify(*map(Path,args[:3]),args[3])
