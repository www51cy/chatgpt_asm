"""Trusted single writer. Stream full archive on cold open. Never advance origin."""
import gzip,json,hashlib,os,subprocess,sys,tempfile
from pathlib import Path
if not __debug__: raise RuntimeError("assertions required")
here=Path(__file__).resolve().parent
m=Path(os.getenv('M5_DESIGN',here.parents[2]/'m5/design')).resolve()
src=m.parent/'engineering/d09/authority.py'
H=lambda b:hashlib.sha256(b).hexdigest()
assert H(src.read_bytes())=='b7a63ddef61466e1ef6979e5598d7509da853783434f72f4fa3509043cba10a0'
assert H((m/'d04_stream_archive.py').read_bytes())=='c3b5ebbbf4ae0ac0f5f8c2577a1a66b124d7812815f633d870e7bb1c673f4586'
s=src.read_text();assert s.count('1<=i<=1217')==1
ns=dict(__file__=str(src))
exec(compile(s.replace('1<=i<=1217','1<=i<=MAX_UNIT'),str(src),'exec'),ns)
J,Ledger,name,put,Segment,publish,projection,paths,sync=[ns[k] for k in ('J','Ledger','name','put','Segment','publish','projection','paths','sync')]
N=68488*17
B=272
def ensure(p,b):
    if p.exists(): assert p.read_bytes()==b
    else: put(p,b)
class Run:
    def __init__(self,d,mode,create=False):
        self.mode=mode
        self.limit=N+1 if mode=='origin' else 4352
        self.p=subprocess.Popen(['node',os.environ['D09_DERIVED_BRIDGE_ENTRY'],mode],stdin=subprocess.PIPE,stdout=subprocess.PIPE)
        root=self.p.stdout.readline().rstrip()
        self.root=json.loads(root)
        assert J(self.root)==root
        if mode=='origin':assert root+b'\n'==(here/'origin.json').read_bytes()
        ns.update(ROOT=H(root),SPEC=H(b'I08-required-events-slots-receipt-v1'),MAX_UNIT=self.limit)
        if create:
            for k in ('authority','writer','writer/units','writer/segments','writer/obs','writer/alternate'):(d/k).mkdir()
            put(d/'writer/root',root)
        self.l=Ledger(d/'authority',d/'writer',mode,create)
        self.recover()
    def close(self):
        self.p.stdin.close();assert self.p.wait()==0
        self.l.db.close();self.l.lock.close()
    def obs(self,i,b,archived):
        l=self.l;r=l.one('select h,unit from obs where i=?',i)
        if not r:return False
        v=projection(b);assert r==(H(v),H(b))
        p=l.o/name(i)
        if not archived or p.exists():assert p.read_bytes()==v
        return True
    def recover(self):
        l=self.l;t=l.state();u=t['u'];a=t['a']
        assert not t['locked'] and 0<=a<=u<=self.limit and u-a<=B
        assert a==self.limit or a%B==0
        self.prior=self.root;self.missing=None
        z=ns['root_anchor'](self.root)
        for i, in l.sql('select i from archives where i>0 order by i'):
            r=l.archived(i);assert r['first']==z['index']+1 and i==min(z['index']+B,self.limit)
            z=l.segment(r);assert z==l.anchor(i)
            with gzip.open(paths(l.a,r)[0],'rb') as f:
                for k in range(r['first'],i+1):
                    b=f.readline(65537);assert self.obs(k,b,True)
                assert not f.read(1)
                self.prior=json.loads(b)['state']
        assert z==l.anchor(a)
        tail=Segment(self.root,z,65536)
        for i in range(a+1,u+1):
            b=l.original(i);tail.add(b);x=json.loads(b)
            assert (H(b),x['before'],x['after'])==l.unit(i)
            self.prior=x['state']
            if not self.obs(i,b,False):
                assert i==u;self.missing=b
        assert tail.head['digest']==t['unit'] and H(J(self.prior))==l.unit(u)[2]
        assert l.one('select count(*) from obs')[0]==u-int(self.missing is not None)
        assert t['v']==2*u-int(self.missing is not None)+((a+B-1)//B)
        for folder,top in [(l.s,min(u+1,self.limit)),(l.o,u)]:
            for p in folder.glob('*.unit'):
                i=int(p.stem);assert name(i)==p.name and 1<=i<=top
                if i<=a:p.unlink() # checked overlap and immutable archive above
        if self.missing:assert not (l.s/name(u+1)).exists()
        self.index=u
    def ack(self,op,i,**kw):
        r=self.l.confirm(op,str(i),self.l.state(),dict(i=i,**kw))
        assert r['status']=='OK'
    def flush(self):
        l=self.l;i=self.index
        if self.missing:
            b=self.missing;v=projection(b);ensure(l.o/name(i),v)
            self.ack('obs',i,h=H(v),spec=ns['SPEC'],part='all',unit=H(b),src='obs')
            self.missing=None
        a=l.state()['a']
        if i==a or (i-a<B and i!=self.limit):return
        z=l.anchor(a);seg=Segment(l.root,z,65536);rows=[]
        for k in range(a+1,i+1):
            b=l.original(k);assert self.obs(k,b,False);seg.add(b);rows.append(b)
        manifest,end=seg.finish()
        publish(l.a,l.root,z,65536,manifest,rows)
        self.ack('archive',i,m=manifest)
        assert l.anchor(i)==end
        l.reclaim(i)
        for k in range(a+1,i+1):(l.o/name(k)).unlink()
        sync(l.o)
    def advance(self,cut=None):
        assert (self.mode=='fixture' or (self.mode=='origin' and os.environ.get('D09_NATURAL_AUTHORIZATION')=='AUTHORIZED')) and self.index<self.limit
        self.flush()
        l=self.l;i=self.index+1
        self.p.stdin.write(J(dict(index=i,prior=self.prior,prev=l.state()['unit']))+b'\n');self.p.stdin.flush()
        b=self.p.stdout.readline();x=json.loads(b);assert J(x)+b'\n'==b
        ensure(l.s/name(i),b)
        if cut=='pending':return
        l.checked[i]=H(b);self.ack('unit',i,h=H(b));del l.checked[i]
        self.prior=x['state'];self.index=i;self.missing=b
        if cut!='observation':self.flush()
        return b
def test():
    result=dict(segments=N//B,tail=N%B,units=N,interruptions=[],naturalUnits=0)
    with tempfile.TemporaryDirectory() as tmp:
        d=Path(tmp)
        for create in (True,False):
            r=Run(d,'origin',create);assert r.index==0
            result['origin']=r.l.state();r.close()
    with tempfile.TemporaryDirectory() as tmp,gzip.open(here/'../metered/d05.jsonl.gz') as old,gzip.GzipFile('verified.jsonl.gz','wb',mtime=0) as raw:
        d=Path(tmp);r=Run(d,'fixture',True)
        for i,b in enumerate(old,1):
            if i==48:
                r.advance('pending');r.close();r=Run(d,'fixture')
                assert r.index==47;result['interruptions'].append([i,'pending'])
            q=r.advance('observation' if i==3585 else None)
            if i==3585:
                r.close();r=Run(d,'fixture');assert r.missing==q
                result['interruptions'].append([i,'observation']);r.flush()
            x=json.loads(q);y=json.loads(b)
            assert x['state']['image']==y['state']['image'] and x['events'][:-1]==y['events'] and x['receipt']==y['receipt']
            raw.write(q)
            if i in [272,3536,4352]:
                r.close();r=Run(d,'fixture')
                assert r.prior==x['state'] and r.index==i and not list(r.l.o.glob('*.unit')) and not list(r.l.s.glob('*.unit'))
                result['interruptions'].append([i,'archive'])
        assert i==4352
        result['fixture']=r.l.state();result['last']=r.prior['digest']
        Path('fixture.json').write_bytes(J(r.root))
        Path('segments.json').write_bytes(J([r.l.archived(k) for k in range(B,i+1,B)]))
        p=paths(r.l.a,r.l.archived(B))[0];original=p.read_bytes()
        p.write_bytes(original[:-20])
        try:r.recover()
        except Exception as e:result['truncated']=type(e).__name__
        else:raise AssertionError
        p.write_bytes(original);r.recover();r.close()
    print(json.dumps(result,indent=2))
if __name__=='__main__':test()
