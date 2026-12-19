"""Isolated M2-T candidate; original Resident and authority are unchanged."""
import gzip, os
from resident import Resident, m1, H, name, require, sync, LIMIT

class TailResident(Resident):
    def recover_published_tail(self):
        l=self.l; t=l.state(); u=t['u']; i=u+1
        require(not t['locked'] and 0<=t['a']<=u<m1.BUDGET,'watermarks or lock')
        require((self.w/'root').read_bytes()==m1.config(self.run),'root')
        require(self.stage.is_dir() and not self.stage.is_symlink(),'stage type')
        unit=name(i); side=f'{self.run}-{i}.gz'
        kept=self.w/f'recovered-stage-{i:012d}'
        require(not os.path.lexists(kept),'retained stage exists')
        require({p.name for p in self.stage.iterdir()}=={unit,side},'stage inventory')
        p,q=self.stage/unit,self.stage/side
        tail,obs=l.s/unit,l.o/unit
        require(all(x.is_file() and not x.is_symlink() for x in (p,q,tail,obs)),'incomplete publication')
        rows=l.history(); require(len(rows)==u,'prefix count')
        require({x.name for x in l.s.glob('*.unit')}<={name(j) for j in range(1,i+1)},'spool gap')
        b=tail.read_bytes(); raw=obs.read_bytes()
        require(len(b)<=LIMIT and len(raw)<=m1.MAX_SIDE,'size')
        require(p.read_bytes()==b,'stage unit mismatch')
        with gzip.open(q,'rb') as f: require(f.read(m1.MAX_SIDE+1)==raw,'stage observation mismatch')
        rows.append(b); hashes=[H(x) for x in rows]
        require(l.one('select count(*) from issued')==(i,),'issued count')
        for j,h in enumerate(hashes,1):
            require(l.one('select unit from issued where i=?',j)==(h,),'issued unit')
        require(l.one('select unit,side from issued where i=?',i)==(H(b),H(raw)),'issued observation')
        for j in range(1,u+1): require(l.observation(j),'missing prior observation')
        free=os.statvfs(self.w)
        require(free.f_bavail*free.f_frsize>=2*m1.MAX_SIDE+(m1.BUDGET+2)*LIMIT and free.f_favail>=m1.BUDGET+16,'resource')
        self.stop_worker()
        try:
            result=self.work(rows,hashes,u,t,False,None)
            require(result['head']['index']==i and result['head']['digest']==H(b),'tail head')
            require(self.authenticate(b)==raw,'observation authentication')
            require(l.state()==t,'authority changed')
            # Under the original exclusive authority lock, move, never delete, evidence.
            os.rename(self.stage,kept); sync(self.w)
        except Exception:
            self.stop_worker(); raise
        return kept

    def act(self,op,i=0,cut=None):
        if op=='recover' and i==0 and self.stage.exists() and not self.l.state()['locked']:
            self.recover_published_tail()
        return super().act(op,i,cut)
