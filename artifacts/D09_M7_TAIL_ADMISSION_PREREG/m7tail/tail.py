"""M7-T bounded successor candidate; default zero-advance qualification.
Uses M7-R publication and M3 original live transaction paths. No physics edits.
Not authorized to advance by this module's CLI (there is no live CLI).
"""
import os,sys,inspect,textwrap,types,resource,shutil
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'m7recovery'))
import recover as r
x=r.x;p=r.p;d=r.d;need=r.need
START=2176;END=2448;G=8;NAMES=set(p.names(G));TARGET=p.PN(G);STAGE=Path(TARGET).with_suffix('.stage').name

def residue(self,expected):
    # The only unsealed region is the ninth group. Unknown files fail closed.
    found={q.name for q in self.out.iterdir()};loose=r.inventory(self.w)
    t=self.a.l.state();need(START<=t['a']<=t['u']<=END,'extension watermarks')
    need(loose<=NAMES,'unexpected loose inventory')
    extra=found-expected;need(expected<=found,'missing group')
    if G in self.commits:
        need(t['u']==t['a']==END and not extra,'committed extent')
    else:
        need(extra in (set(),{STAGE},{TARGET}),'PRESERVED_PACK_RESIDUE')
        if extra:need(t['a']==t['u']==END and loose==NAMES,'uncommitted publication coverage')
    self.pending=bool(extra or (G in self.commits and loose))

class Mixed(x.Mixed):
    _residue=residue
Mixed.__init__=x.adapt(x.Mixed.__init__,[
    ("need(set(self.groups) in (set(range(7)),set(range(8))),'fixed qualification extent')", "need(set(self.groups) in (set(range(8)),set(range(9))),'extension group extent')"),
    ("need(not any((self.w/n).exists() or (self.w/n).is_symlink() for n in data),'PRESERVED_COMMITTED_LOOSE')", "need(g==G or not any(os.path.lexists(self.w/n) for n in data),'old packed duplicate')"),
    ("need({q.name for q in self.out.iterdir()}==expected,'PRESERVED_PACK_RESIDUE')", "self._residue(expected)")],dict(G=G))

def configure(repo,allow_advance=False):
    need(p.filehash(Path(r.__file__))=='b8d69dcbd363a7b4e57e43576fcb7c68bccbef906a2d44ed1c60dfc8d0e44d23','M7-R source pin')
    m,base=r.configure(repo);m.BUDGET=m.m1.BUDGET=END;m.HERE=HERE;m.BOUNDARY_POINTS=(START,END)
    base._full_auth.__globals__['Mixed']=Mixed
    import d04_stream_archive as seg
    rec=x.adapt(d.record,[("(home/'root')","(home/'writer/root')")])
    publication=x.adapt(base.publish,[("(2176,2176,4480,False)","(2448,2448,5040,False)"),("len(self.seals)==8","len(self.seals)==9")],dict(G=G,NAMES=NAMES,TARGET=TARGET,STAGE=STAGE,rec=rec,seg=seg))
    # During an incomplete new observation, the original fallback must not read reclaimed old files.
    obs=x.adapt(m.StreamingResident._obs_complete,[("if i in self.obs_sealed and self.seals.check_path(p, h):", "if i in self.obs_sealed and self.reader.packed(p):\n            require(H(self.reader.read(p))==h,'packed observation identity');continue\n        if i in self.obs_sealed and self.seals.check_path(p, h):")])
    class Tail(base):
        def __init__(self,home):
            super().__init__(home)
            original=type(self.l).confirm
            bound=x.adapt(original,[("1<=i<=1217","1<=i<=2448")])
            self._orig['confirm']=types.MethodType(bound,self.l)
        _obs_complete=obs
        def inspect(self,go=False):
            self.stale_guard();need(not go or allow_advance,'NO_ADVANCE_AUTHORIZATION')
            return m.StreamingResident.inspect(self,go)
        def act(self,op,i=0,cut=None):
            self.stale_guard();need(type(i) is int and 0<=i<=END,'bounded index')
            if op not in ('recover','receipt','finish'):
                need(allow_advance,'NO_ADVANCE_AUTHORIZATION');need(START<i<=END,'extension only')
            result=m.StreamingResident.act(self,op,i,cut)
            if op=='recover' and self.reader.pending:
                need(allow_advance,'NO_PUBLICATION_AUTHORIZATION');self.publish();result=m.StreamingResident.act(self,op,i,cut)
            return result
        def publish(self,cut='none'):
            need(allow_advance,'NO_PUBLICATION_AUTHORIZATION');return publication(self,cut)
    return m,Tail
