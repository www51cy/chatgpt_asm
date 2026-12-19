"""Read-only negative shortcut for an authenticated prefix missing exactly its last observation."""
def require(ok,why):
    if not ok:raise ValueError(why)

def build(previous):
    def _obs_complete(self):
        u=self.snap_u
        if not (2176<u<=2448 and self.verified and len(self.obs_sealed)==len(self.snap_obs)==u-1
                and self.l.one('select 1 from obs where i=?',u) is None):
            return previous(self)
        l=self.l;r=self.reader
        def guard():
            r.guard()
            require(self.proc is not None and self.proc.poll() is None,'worker')
            require(l.one('pragma data_version')[0]==self.db_version,'authority changed')
            t=l.state()
            require(not t['locked'] and (t['u'],t['a'],t['unit'],t['archive'])==
                (u,self.snap_a,self.snap_digest,self.snap_manifest),'snapshot')
            require(t['a']%17==0 and 0<=u-t['a']<=17 and t['v']==2*u-1+t['a']//17,'revision')
            return t
        token=guard()
        require(r.a is self and r.s is self.seals and set(r.groups)==set(range(8)),'packs')
        require(len(self.snap_units)==u,'unit count')
        for g,h in r.groups.items():
            fd,start,index=r.cache[g]
            lease=self.seals.files[str(r.out/f'group-{g:02d}.pack')]
            require((fd,h)==(lease[0],lease[3]),'descriptor')
        q='''select n.i,n.h,o.h,o.unit,i.unit,i.side from units n
             left join obs o on n.i=o.i left join issued i on n.i=i.i
             where n.i between 1 and ? order by n.i'''
        count=0
        for count,(j,unit,h,bound,issued,side) in enumerate(l.db.execute(q,(u,)),1):
            require(j==count and unit==issued==self.snap_units[j],'unit')
            if j==u:
                require(h is None and bound is None and j not in self.obs_sealed and j not in self.snap_obs,'last')
                continue
            require(bound==unit and h==side==self.snap_obs[j] and j in self.obs_sealed,'binding')
            name=f'{j:012d}.unit'
            if j<=2176:
                require(r.cache[(j-1)//272][2]['obs/'+name][2]==h,'packed digest')
            else:require(self.seals.check_path(l.o/name,h),'loose seal')
        require(count==u and l.one('select count(*) from obs')==(u-1,) and guard()==token,'end')
        return False
    return _obs_complete
