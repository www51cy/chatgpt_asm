"""D09 I-04/05. One trusted local client, one dense-word DB per externally pinned epoch.
Not a production deployment. Private inherited pipe, no network or arbitrary run selection.
"""
import fcntl, gzip, json, os, signal, sqlite3, subprocess, sys, tempfile
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / 'design'))
from d04_stream_archive import (Segment,H,J,sync,paths,root_anchor,read_segment,
                                publish,reclaim_copies,require)
ROOT = 'c7776520bdfeb393827ee0c638520ad5658cf68a8b8ac2aa2aacbe99a70bd6cf'
SPEC = H(b'dense-word/required/original-events+receipt/v1/all')
LIMIT = 65536
def name(i): return f'{i:012d}.unit'

def put(p,b):
    fd,tmp=tempfile.mkstemp(dir=p.parent,prefix='.tmp-')
    try:
        with os.fdopen(fd,'wb') as f:
            f.write(b)
            f.flush()
            os.fsync(f.fileno())
        os.link(tmp,p)
        sync(p.parent)
        require(p.read_bytes()==b,'readback')
    finally:
        os.unlink(tmp)

def projection(b):
    x=json.loads(b)
    return J(dict(spec=SPEC,part='all',source='ORIGINAL_UNIT',index=x['index'],
                  unit=H(b),events=x['events'],receipt=x['receipt']))

def worker(stage,root,u,digest,mode):
    return json.loads(subprocess.check_output(['node',HERE/'resume.js',stage,root,
                                               str(u),digest,mode]))

class Ledger:
    def __init__(self,home,w,epoch,create):
        self.lock=open(home/'lock','a')
        fcntl.flock(self.lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        self.w=w
        self.s=w/'units'
        self.a=w/'segments'
        self.o=w/'obs'
        self.root=json.loads((w/'root').read_bytes())
        require(H(J(self.root))==ROOT,'root')
        self.key=J(dict(epoch=epoch,root=ROOT,identity=self.root['identity'],spec=SPEC))
        db=home/'ledger.db'
        if create: db.touch(exist_ok=False)
        self.db=sqlite3.connect(db.as_uri()+'?mode=rw',uri=True,isolation_level=None)
        self.sql=self.db.execute
        require(self.one('pragma journal_mode=delete')[0]=='delete','journal')
        self.sql('pragma synchronous=extra')
        require(self.one('pragma synchronous')[0]==3,'sync')
        if create:
            self.db.executescript("""
            BEGIN IMMEDIATE;
            CREATE TABLE runs(k BLOB PRIMARY KEY,u INTEGER,a INTEGER,rev INTEGER);
            CREATE TABLE units(i INTEGER PRIMARY KEY,h TEXT,b TEXT,z TEXT,rev INTEGER);
            CREATE TABLE archives(i INTEGER PRIMARY KEY,m BLOB,h TEXT,rev INTEGER);
            CREATE TABLE obs(i INTEGER PRIMARY KEY,h TEXT,unit TEXT,rev INTEGER);
            CREATE TABLE conflicts(i INTEGER,old TEXT,new TEXT,src TEXT,rev INTEGER);
            CREATE TABLE requests(op TEXT,id TEXT,h TEXT,result BLOB,PRIMARY KEY(op,id));
            """)
            self.sql('insert into runs values(?,0,0,0)',(self.key,))
            self.sql('insert into units values(0,?,?,?,0)',(ROOT,ROOT,ROOT))
            self.sql('insert into archives values(0,?,?,0)',(J(root_anchor(self.root)),ROOT))
            self.sql('commit')
            sync(home)
        require(self.one('select k from runs')==(self.key,),'epoch')
        self.checked={}
    def one(self,s,*args): return self.sql(s,args).fetchone()
    def state(self):
        u,a,v=self.one('select u,a,rev from runs')
        return dict(u=u,a=a,v=v,unit=self.unit(u)[0],archive=self.anchor(a)['manifest'],
                    locked=bool(self.one('select 1 from conflicts')))
    def unit(self,i):
        r=self.one('select h,b,z from units where i=?',i)
        require(r,'unconfirmed unit')
        return r
    def anchor(self,i):
        h,_,z=self.unit(i)
        return dict(index=i,digest=h,state=z,manifest=self.one('select h from archives where i=?',i)[0])
    def segment(self,m):
        start=self.anchor(m['first']-1)
        end=read_segment(self.a,self.root,start,LIMIT,m)[0]
        with gzip.open(paths(self.a,m)[0],'rb') as f:
            for i in range(m['first'],m['last']+1):
                b=f.readline(LIMIT+1)
                x=json.loads(b)
                require((H(b),x['before'],x['after'])==self.unit(i),'history')
                p=self.s/name(i)
                if p.exists(): require(p.read_bytes()==b,'overlap')
        return end
    def archived(self,i):
        r=self.one('select m,h from archives where i=? and i>0',i)
        require(r and H(r[0])==r[1],'unconfirmed archive')
        return json.loads(r[0])
    def reclaim(self,i):
        m=self.archived(i)
        self.segment(m)
        reclaim_copies(self.a,self.root,self.anchor(m['first']-1),LIMIT,m,self.anchor(i),self.s)
    def original(self,i):
        require(i>0,'index')
        h=self.unit(i)[0]
        if i<=self.state()['a']:
            m=self.archived(self.one('select min(i) from archives where i>=?',i)[0])
            self.segment(m)
            with gzip.open(paths(self.a,m)[0],'rb') as f:
                for _ in range(m['first'],i+1): b=f.readline(LIMIT+1)
        else: b=(self.s/name(i)).read_bytes()
        require(H(b)==h,'receipt')
        return b
    def observation(self,i):
        r=self.one('select h,unit,rev from obs where i=?',i)
        if r:
            require(r[1]==self.unit(i)[0] and H((self.o/name(i)).read_bytes())==r[0],'observation')
        return r
    def confirm(self,op,rid,expected,payload,cut=None):
        # Private channel fixes authority, run, policy and all source paths.
        digest=H(J([op,rid,expected,payload]))
        self.sql('begin immediate')
        try:
            old=self.one('select h,result from requests where op=? and id=?',op,rid)
            if old:
                require(old[0]==digest,'request conflict')
                self.sql('rollback')
                return json.loads(old[1])
            t=self.state()
            require(not t['locked'],'locked')
            require(J(t)==J(expected),'stale')
            u,a,v=t['u'],t['a'],t['v']+1
            i=payload['i']
            require(type(i) is int and 1<=i<=1217,'index')
            status='OK'
            if op=='unit':
                require(i==u+1,'sequence')
                b=(self.s/name(i)).read_bytes()
                require(H(b)==payload['h']==self.checked.get(i),'unchecked')
                s=Segment(self.root,dict(index=u,digest=t['unit'],state=self.unit(u)[2]),LIMIT)
                s.add(b)
                x=json.loads(b)
                self.sql('insert into units values(?,?,?,?,?)',(i,H(b),x['before'],x['after'],v))
                u=i
            elif op=='archive':
                m=payload['m']
                require(m['first']==a+1 and m['last']==i<=u,'archive order')
                z=self.segment(m)
                self.sql('insert into archives values(?,?,?,?)',(i,J(m),z['manifest'],v))
                a=i
            elif op=='obs':
                require(payload['spec']==SPEC and payload['part']=='all' and
                        payload['unit']==self.unit(i)[0],'binding')
                src=payload['src']
                require(src in ('obs','alternate'),'location')
                b=(self.w/src/name(i)).read_bytes()
                h=H(b)
                require(h==payload['h'],'body')
                r=self.one('select h,rev from obs where i=?',i)
                if r and h!=r[0]:
                    self.sql('insert into conflicts values(?,?,?,?,?)',(i,r[0],h,src,v))
                    status='CONFLICT'
                else:
                    require(src=='obs' and b==projection(self.original(i)),'coverage')
                    if not r: self.sql('insert into obs values(?,?,?,?)',(i,h,payload['unit'],v))
            else: raise ValueError('operation')
            self.sql('update runs set u=?,a=?,rev=?',(u,a,v))
            out=dict(status=status,i=i,token=self.state(),request=digest)
            if op=='obs' and status=='OK': out['binding']=self.observation(i)
            self.sql('insert into requests values(?,?,?,?)',(op,rid,digest,J(out)))
            if cut=='before': os.kill(os.getpid(),signal.SIGKILL)
            self.sql('commit')
            if cut=='after': os.kill(os.getpid(),signal.SIGKILL)
            return json.loads(J(out))
        except Exception:
            if self.db.in_transaction: self.sql('rollback')
            raise
    def history(self):
        t=self.state()
        out=[]
        for (last,) in self.sql('select i from archives where i>0 order by i'):
            m=self.archived(last)
            require(m['first']==len(out)+1 and self.segment(m)==self.anchor(last),'archive chain')
            with gzip.open(paths(self.a,m)[0],'rb') as f: out.extend(f)
        require(len(out)==t['a'],'archive gap')
        for i in range(t['a']+1,t['u']+1):
            b=(self.s/name(i)).read_bytes()
            require(H(b)==self.unit(i)[0],'source')
            out.append(b)
        return out
    def recover(self,advance=False):
        t=self.state()
        u=t['u']
        if t['locked']: return dict(status='CONFLICT')
        rows=self.history()
        names={p.name for p in self.s.glob('*.unit')}
        require(names<={name(i) for i in range(1,u+2)},'gap')
        if name(u+1) in names: rows.append((self.s/name(u+1)).read_bytes())
        d=len(rows)
        require(d<=1217 and all(len(b)<=LIMIT for b in rows),'limit')
        space=os.statvfs(self.w)
        require(space.f_bavail*space.f_frsize>=(d+1)*LIMIT and space.f_favail>d+3,'resource')
        complete=True
        for i in range(1,u+1):
            try:
                if not self.observation(i): complete=False
            except (FileNotFoundError,ValueError): complete=False
        status=('RECOVERY_REQUIRED' if d>u else 'OBSERVATION_INCOMPLETE' if not complete
                else 'BUDGET_END' if u==1217 else 'READY')
        go=advance and status=='READY' and u>=1215
        # Preserve failed stages. Only the authenticated spool is a published source.
        stage=Path(tempfile.mkdtemp(dir=self.w,prefix='stage-'))
        for i,b in enumerate(rows,1): (stage/name(i)).write_bytes(b)
        z=worker(stage,self.w/'root',u,t['unit'],'advance' if go else 'check')
        if go:
            p=stage/name(d+1)
            require(z['index']==d+1 and H(p.read_bytes())==z['digest'],'stage')
            os.link(p,self.s/p.name)
            sync(self.s)
            d+=1
            status='RECOVERY_REQUIRED'
        if d>u:
            require(z['index']==d and H((self.s/name(d)).read_bytes())==z['digest'],'tail')
            self.checked[d]=z['digest']
        if z['phase']>=7 and d==u: status='TERMINATED' if complete else 'TERMINATED_INCOMPLETE'
        if u<1215 and status=='READY': status='IMPORT_ONLY'
        for p in stage.iterdir(): p.unlink()
        stage.rmdir()
        return dict(status=status,u=u,d=d,head=z,stageBytes=sum(map(len,rows)))
    def prepare(self):
        # Offline read-only prefix, never a recovery source or a future-output oracle.
        require(self.state()['u']==0,'import closed')
        src=self.w/'import'
        z=worker(src,self.w/'root',1215,H((src/name(1215)).read_bytes()),'check')
        require(z['index']==1215,'import size')
        self.checked={i:H((src/name(i)).read_bytes()) for i in range(1,1216)}
        return z

def serve(conn,home,w,epoch,create):
    ledger=Ledger(home,w,epoch,create)
    ops={k:getattr(ledger,k) for k in ('prepare','confirm','history','original','recover',
                                        'observation','state','reclaim')}
    conn.send(ledger.state())
    while True:
        try: msg=conn.recv()
        except EOFError: break
        if not msg: break
        try: conn.send((True,ops[msg[0]](*msg[1:])))
        except Exception as e: conn.send((False,type(e).__name__+': '+str(e)))
    ledger.db.close()
