"""M6-C fixed audited boundary only: seven packed groups plus last loose group.
No machine advance or ledger mutation; trusted exclusive local namespace.
"""
import os, sys, json, shutil, struct, signal, resource, types
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import packed_authority as b
import pack16 as p
if not __debug__: raise RuntimeError('assertions required')
PIN=b.PIN
B_SHA='939fa4a8a1aaf7c0734796fe6e855dc34237696c26ac24b34c735e72e6721d6c'
INDEX_SHA='9308559429a595e7546932c42b0b976ee371849cbd1b75e28306674ec3075d22'
LAST_SHA='10c490ba7438a3d315c8ef30e6343023c4a6304154b512236b7a7a8a03a62bf0'
LAST=p.PN(7); STAGE=LAST+'.stage'; MARK='group-07.commit'; MSTAGE=MARK+'.stage'; INDEX='last-index.json'
NAMES=set(p.names(7)); assert len(NAMES)==304
MARK_BYTES=p.J(dict(schema='M6-C-fixed-boundary-v1',catalog=PIN,group=7,sha256=LAST_SHA))

def need(ok, msg):
    if not ok: raise ValueError(msg)

def loose_inventory(w):
    return {str(q.relative_to(w)) for d in ('obs','segments') for q in (w/d).iterdir()}

def copy_sync(src,dst):
    shutil.copyfile(src,dst)
    with dst.open('rb') as f: os.fsync(f.fileno())
    need(p.filehash(src)==p.filehash(dst),'copy identity')

def last_index(pack):
    with pack.open('rb') as f:
        raw=f.read(16); need(raw[:8]==p.MAGIC,'magic'); head=f.read(struct.unpack('>Q',raw[8:])[0])
    need(p.H(head)==INDEX_SHA,'index pin'); return head

def marker(out):
    m=out/MARK
    if not m.exists():
        need(not m.is_symlink(),'marker symlink'); return False
    need(m.is_file() and not m.is_symlink() and m.read_bytes()==MARK_BYTES,'commit marker'); return True

class MixedReader(p.Reader):
    def __init__(self,out,pin,store):
        self.out=out; self.w=out.parent/'writer'; self.s=store.Sealed(); self.cache=None; self.reads=0; self.payload=0
        try:
            raw=(out/'catalog.json').read_bytes(); need(p.H(raw)==pin==PIN,'catalog pin'); c=json.loads(raw); need(p.J(c)==raw,'canonical catalog')
            self.groups=c['groups']; self.pin=pin; need(len(self.groups)==8 and self.groups[7]['sha256']==LAST_SHA,'groups')
            head=(out/INDEX).read_bytes(); need(p.H(head)==INDEX_SHA,'index pin'); idx=json.loads(head)
            need(p.J(idx)==head and idx['group']==7 and [x[0] for x in idx['rows']]==list(p.names(7)),'index coverage')
            self.rows={n:(off,size,h) for n,off,size,h in idx['rows']}; self.index_raw=head
            self.committed=marker(out); self.loose=loose_inventory(self.w)
            need(self.loose<=NAMES and (self.committed or self.loose==NAMES),'loose coverage')
            if not self.committed:
                for n in (LAST,STAGE):
                    q=out/n
                    if q.exists() or q.is_symlink():need(q.is_file() and not q.is_symlink() and p.filehash(q)==LAST_SHA,'uncommitted group bytes')
            else: need(not (out/STAGE).exists(),'unexpected stage after commit')
            for g,rec in enumerate(self.groups[:8 if self.committed else 7]):
                q=out/p.PN(g); need(rec['group']==g and rec['file']==q.name and not q.is_symlink() and q.stat().st_size==rec['size'],'group identity')
                self.s.seal_bytes(q,rec['sha256']); self.index(g)
            for n in sorted(self.loose):
                q=self.w/n; _,size,h=self.rows[n]; need(not q.is_symlink() and q.stat().st_size==size,'loose identity'); self.s.seal_bytes(q,h)
            self.guard()
        except BaseException:self.close(); raise
    @property
    def expected_leases(self): return (8 if self.committed else 7)+len(self.loose)
    def guard(self):
        need(marker(self.out)==self.committed and len(self.s)==self.expected_leases and self.s.valid(),'mixed lease or publication identity')
    def index(self,g):
        if g==7 and not self.committed:return 0,self.rows
        return super().index(g)
    def read(self,g,n):
        if g!=7 or self.committed:return super().read(g,n)
        self.guard(); need(n in self.loose,'missing loose'); _,size,h=self.rows[n]; fd=self.s.files[str(self.w/n)][0]
        raw=os.pread(fd,size,0); need(len(raw)==size and p.H(raw)==h,'loose bytes'); self.guard(); self.reads+=1; self.payload+=len(raw); return raw

def configure(repo):
    src=Path(b.__file__).read_bytes(); need(p.H(src)==B_SHA,'M6-B source pin'); s=src.decode()
    substitutions=[('lambda self:p.Reader(self.w.parent/', 'lambda self:MixedReader(self.w.parent/'),
      ("sealed['files'] == 8 and len(self.obs_sealed)==u", "sealed['files'] == self.reader.expected_leases and len(self.obs_sealed)==u"),
      ("assert not list(self.l.o.iterdir()) and not list(self.l.a.iterdir()) and not list(self.l.s.iterdir()),'loose history or spool prohibited'", "assert not list(self.l.s.iterdir()) and loose_inventory(self.w)<=NAMES,'unexpected loose history or spool'\n            if self.verified: assert loose_inventory(self.w)==self.reader.loose,'loose inventory changed'")]
    for a,z in substitutions: need(s.count(a)==1,'exact adapter'); s=s.replace(a,z)
    ns=dict(__name__='m6c_bound',__file__=b.__file__,MixedReader=MixedReader,loose_inventory=loose_inventory,NAMES=NAMES)
    exec(compile(s,b.__file__,'exec'),ns);return ns['configure'](repo)

def prepare(repo,packs,home):
    need(not home.exists(),'destination exists'); stage=home.with_name(home.name+'.stage');need(not stage.exists(),'stage exists');stage.mkdir()
    for d in ('writer','authority','packs','writer/obs','writer/segments','writer/units','writer/alternate'):(stage/d).mkdir()
    src=repo/'run/integrated'; w=stage/'writer'; out=stage/'packs'
    copy_sync(src/'writer/root',w/'root'); copy_sync(src/'authority/ledger.db',stage/'authority/ledger.db')
    need(p.filehash(w/'root')==p.ROOT and p.filehash(stage/'authority/ledger.db')==p.DB,'authority pin')
    copy_sync(packs/'catalog.json',out/'catalog.json');need(p.filehash(out/'catalog.json')==PIN,'catalog')
    c=json.loads((out/'catalog.json').read_bytes()); need(p.filehash(packs/LAST)==LAST_SHA,'last source group')
    raw=last_index(packs/LAST); p.durable(out/INDEX,raw)
    for rec in c['groups'][:7]:copy_sync(packs/rec['file'],out/rec['file']);need(p.filehash(out/rec['file'])==rec['sha256'],'group hash')
    for n,off,size,h in json.loads(raw)['rows']:copy_sync(src/'writer'/n,w/n);need(p.filehash(w/n)==h and (w/n).stat().st_size==size,'loose original')
    for d in ('writer/obs','writer/segments','writer/units','writer/alternate','writer','authority','packs') :p.syncdir(stage/d)
    p.syncdir(stage);p.syncdir(stage.parent);os.rename(stage,home);p.syncdir(home.parent)

def check(a,m):
    t=a.l.state();r=a.act('recover');need(r==dict(token=t,status='BUDGET_END'),'recover');need(a.worker_head==dict(index=2176,digest=p.UNIT,state=p.STATE),'worker head')
    need(m.FULL_AUTHS[-1]['rows_validated']==2176 and len(a.snap_obs)==2176 and len(a.sealed_archives)==128,'full auth')
    need(a.l.one('select count(*) from requests')==(4480,) and a.l.one('pragma query_only')==(1,),'old ledger');return t

def snapshot(a,m):
    return dict(committed=a.reader.committed,loose=len(a.reader.loose),leases=len(a.seals),validated=m.FULL_AUTHS[-1]['rows_validated'],observations=len(a.snap_obs),segments=len(a.sealed_archives),state=a.l.state(),worker_head=a.worker_head,advance_calls=sum(x['kind']=='advance' for x in m.WORKER_CALLS),fd_limit=resource.getrlimit(resource.RLIMIT_NOFILE)[0])

def kill(cut,where):
    if cut==where:os.kill(os.getpid(),signal.SIGKILL)

def publish(a,m,cut):
    out=a.w.parent/'packs'; r=a.reader; t=a.l.state()
    if not r.committed:
        a.stop_worker(); r.guard(); target=out/LAST; stage=out/STAGE
        if not target.exists():
            if not stage.exists():
                with stage.open('xb') as f:
                    f.write(p.MAGIC+struct.pack('>Q',len(r.index_raw))+r.index_raw)
                    for n in p.names(7):f.write(r.read(7,n))
                    f.flush();os.fsync(f.fileno())
                p.syncdir(out)
            need(p.filehash(stage)==LAST_SHA,'staged group hash');r.guard();kill(cut,'stage');os.rename(stage,target);p.syncdir(out)
        need(p.filehash(target)==LAST_SHA,'published group hash');kill(cut,'pack')
        r.guard();tmp=out/MSTAGE
        if not tmp.exists():p.durable(tmp,MARK_BYTES)
        need(tmp.read_bytes()==MARK_BYTES and not marker(out),'marker stage');os.rename(tmp,out/MARK);p.syncdir(out);kill(cut,'commit')
        a._full_auth('group_commit');need(a.verified,'commit authentication');r=a.reader
    need(r.committed and marker(out),'reclaim before commit');a.stop_worker();r.guard();removed=0
    for n in sorted(r.loose):
        q=a.w/n; _,size,h=r.rows[n]; need(r.s.check_path(q,h),'duplicate identity'); fd=r.s.files[str(q)][0]
        raw=os.pread(fd,size,0);need(len(raw)==size and p.H(raw)==h and raw==r.read(7,n),'duplicate bytes')
        q.unlink();r.s.unseal(q);r.loose.remove(n);removed+=1
        if removed==152:p.syncdir(a.l.o);p.syncdir(a.l.a);kill(cut,'half')
    p.syncdir(a.l.o);p.syncdir(a.l.a);need(not loose_inventory(a.w),'reclaim completeness');r.guard()
    a._full_auth('group_reclaim');need(a.verified and len(a.seals)==8 and a.l.state()==t,'final authority');return removed

def run(repo,home,mode,cut='none'):
    resource.setrlimit(resource.RLIMIT_NOFILE,(64 if mode=='final' else 512,resource.getrlimit(resource.RLIMIT_NOFILE)[1]))
    m,cls=configure(repo);m.reset();a=cls(home)
    try:
        t=check(a,m);before=snapshot(a,m);removed=publish(a,m,cut) if mode=='publish' else 0
        after=snapshot(a,m);need(a.l.state()==t and after['advance_calls']==0,'no advance');need(p.filehash(home/'authority/ledger.db')==p.DB,'ledger bytes')
        return dict(status='PASS',before=before,after=after,removed=removed)
    finally:a.close()
if __name__=='__main__':
    mode,*args=sys.argv[1:]
    if mode=='prepare':prepare(*map(lambda s:Path(s).resolve(),args))
    else: print(json.dumps(run(Path(args[0]).resolve(),Path(args[1]).resolve(),mode,args[2] if len(args)>2 else 'none'),indent=2))
