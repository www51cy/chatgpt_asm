"""M2 trusted exclusive-process cache. Persistent sources/transactions remain M1."""
import gzip,json,os,select,shutil,subprocess,tempfile
from pathlib import Path
from benchmark import Baseline, m1, H,J,name,now,counts,times,worker_calls,HERE
from authority import put,require,sync,LIMIT

class Resident(Baseline):
    def __init__(self,*a,**kw):
        super().__init__(*a,**kw)
        self.proc=None;self.tmp=None;self.hashes=[]
    def stop_worker(self):
        if self.proc is not None:
            if self.proc.poll() is None:
                self.proc.terminate()
                try:self.proc.wait(timeout=5)
                except subprocess.TimeoutExpired:self.proc.kill();self.proc.wait()
            self.proc.stdin.close();self.proc.stdout.close()
            self.proc=None
        if self.tmp is not None:self.tmp.cleanup();self.tmp=None
        self.hashes=[]
    def close(self):
        try:self.stop_worker()
        finally:super().close()
    def response(self):
        require(select.select([self.proc.stdout],[],[],30)[0],'worker timeout')
        raw=self.proc.stdout.readline()
        require(raw,'worker EOF')
        return json.loads(raw)
    def work(self,rows,hashes,u,t,go,stage):
        # Cache is neither recovery authority nor source. Real rows are re-read by inspect.
        if self.proc is not None and self.proc.poll() is not None:self.stop_worker()
        if self.proc is None:
            started=now()
            self.tmp=tempfile.TemporaryDirectory(prefix='m2-cache-',dir=self.w)
            cache=Path(self.tmp.name);units=cache/'units';side=cache/'side';units.mkdir();side.mkdir()
            for i,b in enumerate(rows,1):(units/name(i)).write_bytes(b)
            times['stage_prepare']+=now()-started;counts['stage_prepare']+=1
            started=now()
            self.proc=subprocess.Popen(['node',HERE/'resident_worker.js',units,side,self.w/'root',self.root,self.run,str(u),t['unit']],stdin=subprocess.PIPE,stdout=subprocess.PIPE)
            hello=self.response()
            expected={'index':len(rows),'digest':hashes[-1] if rows else self.root,'state':json.loads(rows[-1])['after'] if rows else self.root}
            require(hello['head']==expected,'recovery head')
            self.hashes=list(hashes)
            worker_calls.append(dict(hello['profile'],wall=now()-started))
        require(hashes==self.hashes,'cached prefix disagreement')
        q=dict(index=len(rows),digest=hashes[-1] if rows else self.root,state=json.loads(rows[-1])['after'] if rows else self.root,u=u,mode='advance' if go else 'check')
        started=now()
        self.proc.stdin.write(J(q)+b'\n');self.proc.stdin.flush()
        result=self.response()
        worker_calls.append(dict(result['profile'],wall=now()-started))
        if go:
            cache=Path(self.tmp.name)
            b=(cache/'units'/name(len(rows)+1)).read_bytes()
            require(H(b)==result['head']['digest'],'cache output')
            (stage/name(len(rows)+1)).write_bytes(b)
            token=result['token'];p=cache/'side'/token['file']
            shutil.copyfile(p,stage/token['file']);p.unlink()
            self.hashes.append(H(b))
        return result
    def inspect(self,go=False):
        # M1 guard: real current root, source files, ledger rows, observations and watermarks.
        l=self.l;t=l.state();u=t['u']
        require((self.w/'root').read_bytes()==m1.config(self.run),'wrong root')
        require(0<=t['a']<=u<=m1.BUDGET,'watermarks')
        if t['locked']: return 'CONFLICT'
        rows=l.history()
        expected={name(i) for i in range(1,u+2)}
        require({p.name for p in l.s.glob('*.unit')}<=expected,'gap')
        tail=l.s/name(u+1)
        if tail.exists(): rows.append(tail.read_bytes())
        d=len(rows)
        require(d<=m1.BUDGET and all(len(b)<=LIMIT for b in rows),'range')
        if self.stage.exists(): return 'PRESERVED_STAGE'
        require(l.one('select count(*) from issued')[0]==d,'lost issued unit')
        hashes=[H(b) for b in rows]
        for index,h in enumerate(hashes,1):
            require(l.one('select unit from issued where i=?',index)==(h,),'issued unit')
        free=os.statvfs(self.w)
        if free.f_bavail*free.f_frsize<2*m1.MAX_SIDE+(m1.BUDGET+2)*LIMIT or free.f_favail<m1.BUDGET+16:return 'RESOURCE_LIMIT'
        complete=True
        for i in range(1,u+1):
            try:
                if not l.observation(i):complete=False
            except (FileNotFoundError,ValueError):complete=False
        status=('PENDING_CONFIRM' if d>u else 'OBSERVATION_INCOMPLETE' if not complete
                else 'BUDGET_END' if u==m1.BUDGET else 'READY')
        if go:
            require(status=='READY','stopped '+status)
            require(not (l.o/name(u+1)).exists(),'orphan observation')
        stage=self.stage if go else None
        if go:stage.mkdir();sync(self.w)
        try:
            result=self.work(rows,hashes,u,t,go,stage)
            if go:
                self.timing=(result['ns'],result['rss'])
                token=result['token'];b=(stage/name(d+1)).read_bytes()
                with gzip.open(stage/token['file'],'rb') as f:raw=f.read(m1.MAX_SIDE+1)
                require(H(b)==token['unit'] and len(raw)<=m1.MAX_SIDE and H(raw)==token['sha256'],'publish')
                l.sql('insert into issued values(?,?,?)',(d+1,H(b),H(raw)))
                put(l.o/name(d+1),raw)
                self.authenticate(b)
                put(tail,b)
                rows.append(b);d+=1;status='PENDING_CONFIRM'
            require(result['head']['index']==d and result['head']['digest']==(H(rows[-1]) if rows else self.root),'head')
            if d>u:l.checked[d]=H(rows[-1])
        except Exception:
            self.stop_worker()
            # Keep any in-flight directory. No retry, publication or advancement on failure.
            raise
        if go:shutil.rmtree(stage);sync(self.w)
        return status
