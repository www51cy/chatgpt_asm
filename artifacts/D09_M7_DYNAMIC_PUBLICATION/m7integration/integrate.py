"""M7 zero-advance integration of dynamic publication into real M3/M5 authority copy.
Not a live advance adapter; no frozen source edits. Exclusive local namespace.
"""
import gzip, io, inspect, json, os, shutil, struct, sys, textwrap
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path[:0]=[str(HERE.parent/'m7'),str(HERE.parent/'m6a')]
import dynamic_publish as d
p=d.p
PIN='1cab21daf71e35327754aa2b181da1c9c22c267c4aaea8dd158e7788fac31905'
BASE=7; WIDTH=272
need=d.need

def adapt(fn, replacements, extras=None):
    s=textwrap.dedent(inspect.getsource(fn))
    for a,b in replacements:
        need(s.count(a)==1,'exact adapter '+a[:90]);s=s.replace(a,b)
    ns=dict(fn.__globals__,**(extras or {}));exec(compile(s,'<M7 '+fn.__name__+'>','exec'),ns);return ns[fn.__name__]

class PackedBody(io.BytesIO):
    @property
    def size(self):return self.tell()

class Mixed:
    def __init__(self,a):
        self.a=a;self.w=a.w;self.out=a.w.parent/'packs';self.s=a.seals;self.cache={}
        raw=(self.out/'catalog.json').read_bytes();need(p.H(raw)==PIN,'catalog identity');cat=json.loads(raw)
        need(p.J(cat)==raw and cat['root']==p.ROOT,'catalog canonical')
        self.commits={};self.groups={g:cat['groups'][g]['sha256'] for g in range(BASE)}
        db=a.l.db;need(db.execute('select g,pin from publication_base').fetchall()==[(BASE-1,self.groups[BASE-1])],'base pin')
        previous=self.groups[BASE-1]
        for g,raw,h in db.execute('select g,record,digest from publication order by g'):
            r=json.loads(raw);need(g==len(self.groups) and p.J(r)==raw and p.H(raw)==h and r['prior']==previous,'commit chain');self.groups[g]=r['pack_sha256'];self.commits[g]=(raw,h);previous=h
        need(set(self.groups) in (set(range(7)),set(range(8))),'fixed qualification extent')
        for g,h in self.groups.items():
            q=self.out/p.PN(g);self.s.seal_bytes(q,h);fd=self.s.files[str(q)][0];prefix=os.pread(fd,16,0)
            need(len(prefix)==16 and prefix[:8]==p.MAGIC,'pack magic');n=struct.unpack('>Q',prefix[8:])[0];need(0<n<=p.HEADER,'header size')
            head=os.pread(fd,n,16);idx=json.loads(head);need(p.J(idx)==head and idx['group']==g and [r[0] for r in idx['rows']]==list(p.names(g)),'index coverage')
            off=0;rows={}
            for name,o,size,h in idx['rows']:
                need(o==off and 0<size<=p.MAX and len(h)==64,'object extent');rows[name]=(o,size,h);off+=size
            need(16+n+off==self.s.files[str(q)][4],'pack extent');self.cache[g]=(fd,16+n,rows)
            if g in self.commits:
                r=json.loads(self.commits[g][0]);need(p.H(head)==r['index_sha256'] and r['bytes']==16+n+off,'committed index')
        self.guard()
        # Bind every reopened record to the current trusted logical authority, not just its self-hash.
        import d04_stream_archive as seg
        rec=adapt(d.record,[("(home/'root')","(home/'writer/root')")])
        for g,(raw,h) in self.commits.items():
            r,data=rec(db,self.w.parent,self.out/p.PN(g),g,seg,json.loads(raw)['confirmed'])
            need(p.J(r)==raw,'commit authority binding')
            self.guard()
            # This first adapter deliberately locks on interrupted publication residues.
            # Recovery must be added before any advance is authorized.
            need(not any((self.w/n).exists() or (self.w/n).is_symlink() for n in data),'PRESERVED_COMMITTED_LOOSE')
        expected={'catalog.json'}|{p.PN(g) for g in self.groups}
        need({q.name for q in self.out.iterdir()}==expected,'PRESERVED_PACK_RESIDUE')
    def guard(self):need(self.s.valid(),'lease/path identity')
    def packed(self,path):return (int(path.name[:12])-1)//WIDTH in self.groups
    def read(self,path):
        self.guard();g=(int(path.name[:12])-1)//WIDTH;fd,start,rows=self.cache[g];o,n,h=rows[str(path.relative_to(self.w))];b=os.pread(fd,n,start+o);need(len(b)==n and p.H(b)==h,'object identity');self.guard();return b
    def size(self,path):
        if not self.packed(path):return path.stat().st_size
        self.guard();return self.cache[(int(path.name[:12])-1)//WIDTH][2][str(path.relative_to(self.w))][1]

def configure(repo):
    sys.path.insert(0,str(repo/'engineering/d09/m5'));import extend
    m1,m,base,_=extend.configure()
    import d04_stream_archive as seg
    rec=adapt(d.record,[("(home/'root')","(home/'writer/root')")])
    auth=adapt(m.StreamingResident._full_auth,[
        ('self.seals.clear(); self.seals.reset_breaks()\n        self.root_bytes()', 'self.seals.clear(); self.seals.reset_breaks()\n        self.reader=Mixed(self)\n        self.root_bytes()'),
        ('''try: msize = meta_path.stat().st_size
            except OSError: msize = 0
            self._add('manifest_bytes', msize)
            self.seals.seal_bytes(meta_path, stored_h)
            self._add('archive_manifest_seals')
            fd, dev, ino, size = self.seals.open_sealed(body_path)
            try:
                hr = HashingReader(fd)''','''packed = self.reader.packed(meta_path)
            if packed:
                raw=self.reader.read(meta_path);require(raw==mb and H(raw)==stored_h,'packed manifest');msize=len(raw)
                body=self.reader.read(body_path);size=len(body);fd=None
            else:
                try: msize = meta_path.stat().st_size
                except OSError: msize = 0
                self.seals.seal_bytes(meta_path, stored_h)
                fd, dev, ino, size = self.seals.open_sealed(body_path)
            self._add('manifest_bytes', msize)
            self._add('archive_manifest_seals')
            try:
                hr = PackedBody(body) if packed else HashingReader(fd)'''),
        ('''try:
                    self.seals.register(body_path, fd, dev, ino, hr.h.hexdigest(), hr.size)
                finally:
                    fd = None''','''if packed:self.reader.guard()
                else:
                    try:
                        self.seals.register(body_path, fd, dev, ino, hr.h.hexdigest(), hr.size)
                    finally:
                        fd = None'''),
        ('''p = l.o / name(idx)
            try:''','''p = l.o / name(idx)
            if self.reader.packed(p):
                raw=self.reader.read(p);require(H(raw)==h and l.one('select side,unit from issued where i=?',idx)==(h,snap_units[idx]),'packed observation')
                self.obs_sealed.add(idx);self.snap_obs[idx]=h;continue
            try:''')],dict(Mixed=Mixed,PackedBody=PackedBody))
    boundary=adapt(m.StreamingResident._record_boundary,[
        ('paths(l.a, m)[0].stat().st_size','self.reader.size(paths(l.a,m)[0])'),
        ("obs_files = sorted(l.o.glob('*.unit'))\n    obs_bytes = sum(p.stat().st_size for p in obs_files)","obs_files = [l.o / name(i) for i in range(1,u+1)]\n    obs_bytes = sum(self.reader.size(p) for p in obs_files)"),
        ("sealed['files'] == len(self.obs_sealed) + 2 * len(self.sealed_archives)","sealed['files'] == len(self.reader.groups) + u - len(self.reader.groups)*272 + 2*(len(self.sealed_archives)-len(self.reader.groups)*16)")])
    class Integrated(base):
        def __init__(self,home):
            super().__init__(home,extend.old.RUN,extend.old.EPOCH)
            self.reader=None;self._orig.update(history=self.history_m,original=self.original_m,segment=self.segment_m,observation=self.observation_m)
        def stale_guard(self):
            # Retain resource and residue constraints, but count packed groups + actual loose files.
            import resource
            need(not any(q!=self.active for q in self.w.glob('m3-active-*')),'PRESERVED_ACTIVE_RESIDUE')
            need(not self.stage.exists(),'PRESERVED_STAGE')
            need(resource.getrlimit(resource.RLIMIT_NOFILE)[0]>=512 and shutil.disk_usage(self.w).free>=12*1024**3,'resource guard')
        _full_auth=auth;_record_boundary=boundary
        def act(self,op,i=0,cut=None):
            need(op in ('recover','finish','receipt'),'zero-advance qualification only');return super().act(op,i,cut)
        def inspect(self,go=False):
            need(not go,'zero-advance qualification only');return super().inspect(go)
        def segment_m(self,manifest):
            l=self.l;body,meta=m.paths(l.a,manifest)
            if not self.reader.packed(meta):return type(l).segment(l,manifest)
            raw=self.reader.read(meta);need(raw==m.J(manifest) and l.one('select m,h from archives where i=?',manifest['last'])==(raw,m.H(raw)),'manifest authority')
            s=m.Segment(l.root,l.anchor(manifest['first']-1),m.LIMIT)
            with gzip.GzipFile(fileobj=io.BytesIO(self.reader.read(body))) as f:
                for i in range(manifest['first'],manifest['last']+1):
                    b=f.readline(m.LIMIT+1);s.add(b);x=json.loads(b);need((m.H(b),x['before'],x['after'])==l.unit(i),'unit authority');q=l.s/m.name(i);need(not q.exists() or q.read_bytes()==b,'overlap')
                need(not f.read(1),'trailing rows')
            mm,z=s.finish();need(mm==manifest and z==l.anchor(manifest['last']),'segment chain');return z
        def original_m(self,i):
            l=self.l
            if i>l.state()['a'] or not self.reader.packed(l.o/m.name(i)):return type(l).original(l,i)
            manifest=l.archived(l.one('select min(i) from archives where i>=?',i)[0]);self.segment_m(manifest)
            with gzip.GzipFile(fileobj=io.BytesIO(self.reader.read(m.paths(l.a,manifest)[0]))) as f:
                for j in range(manifest['first'],i+1):b=f.readline(m.LIMIT+1)
            need(m.H(b)==l.unit(i)[0],'original hash');return b
        def history_m(self):
            l=self.l;out=[]
            for (i,) in l.sql('select i from archives where i>0 order by i'):
                mm=l.archived(i);need(mm['first']==len(out)+1 and self.segment_m(mm)==l.anchor(i),'history chain');body=m.paths(l.a,mm)[0]
                with gzip.GzipFile(fileobj=io.BytesIO(self.reader.read(body))) if self.reader.packed(body) else gzip.open(body,'rb') as f:out.extend(f)
            need(len(out)==l.state()['a'],'archive gap')
            for i in range(len(out)+1,l.state()['u']+1):out.append(self.original_m(i))
            return out
        def observation_m(self,i):
            l=self.l;q=l.o/m.name(i)
            if not self.reader.packed(q):return type(l).observation(l,i)
            r=l.one('select h,unit,rev from obs where i=?',i);need(r and r[1]==l.unit(i)[0] and m.H(self.reader.read(q))==r[0],'observation');return r
        def publish(self):
            need(self.verified and len(self.reader.groups)==7,'prepublication authority');self.reader.guard();t=self.l.state();need(t['u']==t['a']==2176,'fixed boundary')
            db=self.l.db;home=self.w.parent;out=home/'packs';g=7;target=out/p.PN(g);stage=target.with_suffix('.stage');need(not target.exists() and not stage.exists(),'unexpected residue')
            # Same lock and authority connection as the live worker; no second publisher.
            self.reader.guard();d.build(self.w,stage,g);r,data=rec(db,home,stage,g,seg)
            need(all(self.seals.check_path(self.w/n,p.H(b)) and (self.w/n).read_bytes()==b for n,b in data.items()),'sealed source bytes');self.reader.guard()
            os.rename(stage,target);p.syncdir(out);self.seals.seal_bytes(target,r['pack_sha256']);self.reader.guard()
            raw=p.J(r);h=p.H(raw);db.execute('begin immediate')
            try:db.execute('insert into publication values(?,?,?)',(g,raw,h));db.execute('commit')
            except BaseException:db.execute('rollback');raise
            # Reauthenticate bytes and ledger commitment before reclaim under held leases.
            rr,dd=rec(db,home,target,g,seg,r['confirmed']);need(p.J(rr)==raw and self.seals.valid(),'commit reauth');need(all(self.seals.check_path(self.w/n,p.H(b)) and (self.w/n).read_bytes()==b for n,b in dd.items()),'duplicate preflight')
            for n in sorted(dd):q=self.w/n;q.unlink();self.seals.unseal(q)
            p.syncdir(self.l.o);p.syncdir(self.l.a);self._full_auth('dynamic_publication');need(self.l.state()==t,'authority state changed');return h
    return m,Integrated
