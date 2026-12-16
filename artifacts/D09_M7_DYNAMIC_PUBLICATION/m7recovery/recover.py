"""M7-R: recover publication cuts in the real M7-I authority/worker.
Fixed M5 boundary, trusted exclusive local namespace; zero machine advances.
"""
import os, sys, json
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'m7integration'))
import integrate as x
p=x.p; d=x.d; need=x.need
G=7; NAMES=set(p.names(G)); TARGET=p.PN(G); STAGE=Path(TARGET).with_suffix('.stage').name
I_SHA='9d3d5da6a4dc7378e475ebdf9d762e4cbafe167ae8e86118aa337196efda8203'

def inventory(w):
    return {str(q.relative_to(w)) for folder in ('obs','segments') for q in (w/folder).iterdir()}

def exists(q):return os.path.lexists(q)

def residue(self,expected):
    found={q.name for q in self.out.iterdir()}; loose=inventory(self.w)
    need(loose<=NAMES,'unexpected loose inventory')
    if G in self.commits:
        need(found==expected,'PRESERVED_PACK_RESIDUE')
    else:
        need(loose==NAMES,'uncommitted loose coverage')
        need(expected<=found and found-expected in (set(),{STAGE},{TARGET}),'PRESERVED_PACK_RESIDUE')
    self.pending=bool(found-expected or (G in self.commits and loose))

class Mixed(x.Mixed):
    _residue=residue

# Authenticate committed bytes/authority exactly as M7-I; defer duplicate deletion
# until the real worker has authenticated the complete logical prefix.
Mixed.__init__=x.adapt(x.Mixed.__init__,[
    ("need(not any((self.w/n).exists() or (self.w/n).is_symlink() for n in data),'PRESERVED_COMMITTED_LOOSE')", "need(set(data)==NAMES,'committed coverage')"),
    ("need({q.name for q in self.out.iterdir()}==expected,'PRESERVED_PACK_RESIDUE')", "self._residue(expected)")],dict(NAMES=NAMES))

def configure(repo):
    need(p.filehash(Path(x.__file__))==I_SHA,'M7-I source pin')
    m,base=x.configure(repo)
    base._full_auth.__globals__['Mixed']=Mixed
    import d04_stream_archive as seg
    rec=x.adapt(d.record,[("(home/'root')","(home/'writer/root')")])
    class Recovering(base):
        def act(self,op,i=0,cut=None):
            out=super().act(op,i,cut)
            if op=='recover' and self.reader.pending:
                self.publish()
                out=super().act(op,i,cut)
            return out
        def publish(self,cut='none'):
            need(self.verified and self._obs_complete(),'prepublication full authority')
            t=self.l.state();need((t['u'],t['a'],t['v'],t['locked'])==(2176,2176,4480,False),'fixed boundary')
            self.reader.guard();db=self.l.db;home=self.w.parent;out=home/'packs'
            target=out/TARGET;stage=out/STAGE;loose=inventory(self.w)
            need(loose<=NAMES,'unexpected loose')
            # No orphan active worker directory at publication cut. Keep original
            # authority lock and leases while stopping only the authenticated worker.
            self.stop_worker();self.reader.guard()
            old=db.execute('select record,digest from publication where g=?',(G,)).fetchone()
            if old is None:
                need(loose==NAMES and not (exists(stage) and exists(target)),'uncommitted coverage')
                if not exists(target):
                    if not exists(stage):d.build(self.w,stage,G)
                    self.seals.seal_bytes(stage)
                    r,data=rec(db,home,stage,G,seg)
                    need(self.seals.check_path(stage,r['pack_sha256']) and all(self.seals.check_path(self.w/n,p.H(b)) and (self.w/n).read_bytes()==b for n,b in data.items()),'staged source identity')
                    self.reader.guard();os.fsync(self.seals.files[str(stage)][0]);d.kill(cut,'stage')
                    self.seals.unseal(stage);os.rename(stage,target);p.syncdir(out)
                self.seals.seal_bytes(target)
                r,data=rec(db,home,target,G,seg)
                need(self.seals.check_path(target,r['pack_sha256']) and all(self.seals.check_path(self.w/n,p.H(b)) and (self.w/n).read_bytes()==b for n,b in data.items()),'published source identity')
                self.reader.guard();os.fsync(self.seals.files[str(target)][0]);p.syncdir(out);d.kill(cut,'rename')
                raw=p.J(r);h=p.H(raw);db.execute('begin immediate')
                try:
                    db.execute('insert into publication values(?,?,?)',(G,raw,h));d.kill(cut,'before_commit');db.execute('commit')
                except BaseException:db.execute('rollback');raise
                d.kill(cut,'after_commit')
            else:
                raw,h=old;need(not exists(stage) and p.H(raw)==h,'commit identity')
            need(db.execute('select record,digest from publication where g=?',(G,)).fetchone()==(raw,h),'commit readback')
            rr,data=rec(db,home,target,G,seg,json.loads(raw)['confirmed'])
            need(p.J(rr)==raw and self.seals.check_path(target,rr['pack_sha256']),'commit reauthentication')
            # Seal ALL residual copies and compare their exact bytes before the first unlink.
            for n in sorted(loose):self.seals.seal_bytes(self.w/n,p.H(data[n]))
            need(self.seals.valid() and all(self.seals.check_path(self.w/n,p.H(data[n])) and (self.w/n).read_bytes()==data[n] for n in loose),'duplicate conflict')
            for i,n in enumerate(sorted(loose),1):
                q=self.w/n;need(self.seals.valid(),'reclaim lease');q.unlink();self.seals.unseal(q)
                if i==152:p.syncdir(self.l.o);p.syncdir(self.l.a);d.kill(cut,'half')
            p.syncdir(self.l.o);p.syncdir(self.l.a);need(not inventory(self.w),'reclaim completeness')
            self._full_auth('dynamic_publication_recovery');need(self.l.state()==t and self.verified and len(self.seals)==8,'final authority')
            return h
    return m,Recovering
