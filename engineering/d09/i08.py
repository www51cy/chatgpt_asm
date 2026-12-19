"""I-08 single-run command process. Only two fixed engineering arms are admitted."""
import argparse, gzip, importlib.util, json, os, shutil, subprocess, sys, tempfile
from pathlib import Path
import ports
from authority import H,J,Segment,put,publish,require,name,sync,LIMIT
HERE=Path(__file__).resolve().parent
REPO=HERE.parents[1]
D3=REPO/'artifacts/D09_DELIVERY3'
SPEC=H(J(['I08-v1',ports.SCHEMA,ports.ADAPTER,'SYNTHETIC_LIVE','REQUIRED','all']))
MAX_SIDE=4*1024*1024

def config(run):
    require(run in ('d3-sham','d3-cf'),'not a registered synthetic run')
    idx=(D3/'index.json').read_bytes()
    require(H(idx)=='15a0dc843e0ce01568e8614682bdce0952e9cb1d86ed8512775b67facc71775c','index')
    arm=next(x for x in json.loads(idx)['runs'] if x['identity']['run']==run)
    with gzip.open(D3/(run+'.jsonl.gz'),'rb') as f: root=f.readline(LIMIT).removesuffix(b'\n')
    require(H(root)==arm['root'] and json.loads(root)['identity']==arm['identity'],'root')
    return root

class System:
    def __init__(self,path,run,epoch,create=False):
        require(epoch.isascii() and epoch.isalnum() and 8<=len(epoch)<=64,'epoch')
        root=config(run)
        self.run=run
        self.w=path/'writer'
        self.home=path/'authority'
        if create:
            path.mkdir(mode=0o700)
            for p in [self.home,self.w]+[self.w/x for x in ('units','segments','obs','alternate')]: p.mkdir()
            put(self.w/'root',root)
            for p in (self.w,path,path.parent): sync(p)
        require((self.w/'root').read_bytes()==root,'wrong root')
        # Isolate D2's run constants per instance. Keep the original transaction code.
        src=HERE/'authority.py'
        require(H(src.read_bytes())=='b7a63ddef61466e1ef6979e5598d7509da853783434f72f4fa3509043cba10a0','authority')
        spec=importlib.util.spec_from_file_location('bound_authority',src)
        mod=importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        self.root=mod.ROOT=H(root)
        mod.SPEC=SPEC
        mod.projection=self.authenticate
        self.l=mod.Ledger(self.home,self.w,epoch,create)
        if create:
            self.l.sql('create table issued(i integer primary key,unit text,side text)')
        self.stage=self.w/'inflight'
    def close(self):
        self.l.db.close()
        self.l.lock.close()
    def authenticate(self,b):
        x=json.loads(b);i=x['index']
        raw=(self.l.o/name(i)).read_bytes()
        require(len(raw)<=MAX_SIDE,'observation size')
        pin=self.l.one('select unit,side from issued where i=?',i)
        require(pin==(H(b),H(raw)),'issued identity')
        meta=json.loads(raw)
        require(raw==J(meta),'noncanonical observation')
        prev=self.l.root if i==1 else json.loads(self.l.original(i-1))['state']
        f=f'{self.run}-{i}.gz'
        token=dict(meta,file=f,sha256=H(raw),steps=len(meta['steps']))
        with tempfile.TemporaryDirectory(dir=self.w) as tmp:
            d=Path(tmp)
            (d/f).write_bytes(gzip.compress(raw,compresslevel=1,mtime=0))
            ports.check(d,token,b,prev,self.root,'SYNTHETIC_LIVE')
        return raw
    def inspect(self,go=False):
        l=self.l;t=l.state();u=t['u']
        require(0<=t['a']<=u<=7,'watermarks')
        if t['locked']: return 'CONFLICT'
        rows=l.history()
        expected={name(i) for i in range(1,u+2)}
        require({p.name for p in l.s.glob('*.unit')}<=expected,'gap')
        tail=l.s/name(u+1)
        if tail.exists(): rows.append(tail.read_bytes())
        d=len(rows)
        require(d<=7 and all(len(b)<=LIMIT for b in rows),'range')
        if self.stage.exists(): return 'PRESERVED_STAGE'
        require(l.one('select count(*) from issued')[0]==d,'lost issued unit')
        for index,b in enumerate(rows,1):
            require(l.one('select unit from issued where i=?',index)==(H(b),),'issued unit')
        free=os.statvfs(self.w)
        if free.f_bavail*free.f_frsize<2*MAX_SIDE+16*LIMIT or free.f_favail<32: return 'RESOURCE_LIMIT'
        complete=True
        for i in range(1,u+1):
            try:
                if not l.observation(i): complete=False
            except (FileNotFoundError,ValueError): complete=False
        status=('PENDING_CONFIRM' if d>u else 'OBSERVATION_INCOMPLETE' if not complete
                else 'BUDGET_END' if u==7 else 'READY')
        if go:
            require(status=='READY','stopped '+status)
            require(not (l.o/name(u+1)).exists(),'orphan observation')
        stage=self.stage if go else Path(tempfile.mkdtemp(dir=self.w))
        if go: stage.mkdir();sync(self.w)
        try:
            for i,b in enumerate(rows,1): (stage/name(i)).write_bytes(b)
            result=json.loads(subprocess.check_output(['node',HERE/'i08_worker.js',stage,self.w/'root',
                self.root,self.run,str(u),t['unit'],'advance' if go else 'check']))
            if go:
                token=result['token']
                b=(stage/name(d+1)).read_bytes()
                with gzip.open(stage/token['file'],'rb') as f: raw=f.read(MAX_SIDE+1)
                require(H(b)==token['unit'] and len(raw)<=MAX_SIDE and H(raw)==token['sha256'],'publish')
                l.sql('insert into issued values(?,?,?)',(d+1,H(b),H(raw)))
                put(l.o/name(d+1),raw)
                self.authenticate(b)
                put(tail,b)
                rows.append(b);d+=1
                status='PENDING_CONFIRM'
            require(result['head']['index']==d and result['head']['digest']==(H(rows[-1]) if rows else self.root),'head')
            if d>u: l.checked[d]=H(rows[-1])
        except Exception:
            if not go: shutil.rmtree(stage)
            raise
        shutil.rmtree(stage);sync(self.w)
        return status
    def act(self,op,i=0,cut=None):
        l=self.l;t=l.state();u=t['u'];a=t['a']
        require(type(i) is int and 0<=i<=7,'index')
        if op=='advance':
            require(i==u+1,'sequence')
            result=self.inspect(True)
            require(result=="PENDING_CONFIRM","stopped "+result)
        elif op in ('configure','recover','finish'):
            require(i==0,'index')
        elif op=='receipt':
            require(i>0,'receipt')
            return dict(row=json.loads(l.original(i)),digest=l.unit(i)[0],token=t,status=self.inspect())
        else:
            require(i>0,'index')
            key=op+'-'+str(i)
            tag={'confirmUnit':'unit','observe':'obs','confirmArchive':'archive','conflict':'obs'}.get(op)
            old=l.one('select result from requests where op=? and id=?',tag,key) if tag else None
            if old and op=='observe':
                p=l.o/name(i)
                if p.exists() and H(p.read_bytes())!=l.one('select h from obs where i=?',i)[0] and not t['locked']:
                    op='conflict-current'
                    key=op+'-'+str(i)
                    old=None
            if old:
                return dict(receipt=json.loads(old[0]),token=t,status=self.inspect())
            status=self.inspect()
            require(status not in ('CONFLICT','RESOURCE_LIMIT','PRESERVED_STAGE'),status)
            if op=='confirmUnit':
                require(i==u+1 and status=='PENDING_CONFIRM','no verified tail')
                data=dict(i=i,h=l.checked[i])
            elif op in ('observe','conflict','conflict-current'):
                require(i<=u,'unconfirmed')
                src='alternate' if op=='conflict' else 'obs'
                if src=='alternate': require(l.one('select h from obs where i=?',i),'no binding')
                data=dict(i=i,unit=l.unit(i)[0],spec=SPEC,part='all',src=src,h=H((self.w/src/name(i)).read_bytes()))
            elif op in ('packSegment','confirmArchive'):
                require(a<i<=u,'archive order')
                anchor=l.anchor(a)
                rows=[l.original(n) for n in range(a+1,i+1)]
                seg=Segment(l.root,anchor,LIMIT)
                for b in rows: seg.add(b)
                m,z=seg.finish()
                if op=='packSegment':
                    require(publish(l.a,l.root,anchor,LIMIT,m,rows)==z,'archive')
                    return dict(manifest=m,token=t,status=self.inspect())
                data=dict(i=i,m=m)
            elif op=='reclaim':
                l.reclaim(i)
                return dict(token=t,status=self.inspect())
            else: raise ValueError('command')
            result=l.confirm(tag,key,t,data,cut)
            return dict(receipt=result,token=l.state(),status=self.inspect())
        status=self.inspect()
        if op=='finish': require(status=='BUDGET_END' and a==7,'incomplete')
        return dict(token=l.state(),status=status)

def cli():
    p=argparse.ArgumentParser()
    p.add_argument('path',type=Path);p.add_argument('run');p.add_argument('epoch')
    p.add_argument('op',choices='configure advance confirmUnit observe packSegment confirmArchive reclaim recover receipt finish'.split())
    p.add_argument('index',type=int,nargs='?',default=0)
    a=p.parse_args()
    try:
        app=System(a.path.resolve(),a.run,a.epoch,a.op=='configure')
        try: print(json.dumps(app.act(a.op,a.index)))
        finally: app.close()
    except Exception as e:
        print(json.dumps(dict(status='STOP',error=type(e).__name__,detail=str(e))))
        sys.exit(1)
if __name__=='__main__': cli()
