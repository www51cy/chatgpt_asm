"""Bound the existing D09 Ledger to one synthetic machine. No natural root is accepted."""
import base64,hashlib,sys,os,json,subprocess,gzip,tempfile,signal
from pathlib import Path
if not __debug__:raise RuntimeError('assertions required')
here=Path(__file__).resolve().parent
m=Path(os.getenv('M5_DESIGN',here.parents[2]/'m5/design')).resolve()
src=m.parent/'engineering/d09/authority.py'
H=lambda b:hashlib.sha256(b).hexdigest()
assert H(src.read_bytes())=='b7a63ddef61466e1ef6979e5598d7509da853783434f72f4fa3509043cba10a0'
assert H((m/'d04_stream_archive.py').read_bytes())=='c3b5ebbbf4ae0ac0f5f8c2577a1a66b124d7812815f633d870e7bb1c673f4586'
s=src.read_text();assert s.count('1<=i<=1217')==1
ns=dict(__file__=str(src))
exec(compile(s.replace('1<=i<=1217','1<=i<=4352'),str(src),'exec'),ns)
J,Ledger,name,put,Segment,publish,projection=[ns[k] for k in ('J','Ledger','name','put','Segment','publish','projection')]
def worker():
    p=subprocess.Popen(['node',here/'worker.js'],stdin=subprocess.PIPE,stdout=subprocess.PIPE)
    root=p.stdout.readline().rstrip()
    assert json.loads(root)['digest']=='e823e277bcec547d8e177e049deecdf7c890c60d5af18478f136ae43a3f7f2ae'
    return p,root
def calc(p,prior,index,prev):
    p.stdin.write(J(dict(prior=prior,index=index,prev=prev))+b'\n');p.stdin.flush()
    b=p.stdout.readline()
    assert b and J(json.loads(b))+b'\n'==b
    return b
def stop(p):
    p.stdin.close();assert p.wait()==0
def close(l):
    l.db.close();l.lock.close()
def open_db(d,root,create=False):
    w=d/'writer'
    ns['ROOT']=H(root);ns['SPEC']=H(b'I08-mounted-required-state-events-v1')
    if create:
        for k in ('authority','writer','writer/units','writer/segments','writer/obs','writer/alternate'):(d/k).mkdir()
        put(w/'root',root)
    assert (w/'root').read_bytes()==root
    return Ledger(d/'authority',w,'synthetic256',create)
def request(l,op,i,payload,cut=None):
    t=l.state()
    return l.confirm(op,str(i),t,payload,cut)
def recover(l,root):
    t=l.state();assert not t['locked']
    rows=l.history();assert len(rows)==t['u']
    prior=json.loads(root);seg=Segment(prior,ns['root_anchor'](prior),65536)
    for i,b in enumerate(rows,1):
        seg.add(b)
        if not l.observation(i):return 'OBSERVATION_INCOMPLETE',None
        assert (l.o/name(i)).read_bytes()==projection(b)
        prior=json.loads(b)['state']
    assert seg.head['digest']==t['unit'] and H(J(prior))==l.unit(t['u'])[2]
    names={p.name for p in l.s.glob('*.unit')}
    assert names<={name(i) for i in range(1,t['u']+2)}
    return ('PENDING' if name(t['u']+1) in names else 'READY'),prior
def segment(l,i):
    start=l.anchor(l.state()['a']);s=Segment(l.root,start,65536)
    rows=[]
    for k in range(start['index']+1,i+1):
        b=l.original(k);s.add(b);rows.append(b)
    m,z=s.finish()
    publish(l.a,l.root,start,65536,m,rows)
    request(l,'archive',i,dict(i=i,m=m))
    assert l.anchor(i)==z
    l.reclaim(i);return m
def crash(d,root,t,op,i,payload,cut):
    # A fresh process opens the durable store. Only the already checked request is retried.
    pid=os.fork()
    if not pid:
        try:
            l=open_db(d,root)
            if op=='unit':
                p,b=worker();assert b==root
                mode,prior=recover(l,root);assert mode=='PENDING'
                row=calc(p,prior,i,t['unit']);stop(p)
                assert row==(l.s/name(i)).read_bytes()
                l.checked[i]=H(row)
            l.confirm(op,str(i),t,payload,cut)
        finally:os._exit(101)
    assert os.waitpid(pid,0)[1]==signal.SIGKILL
def test(d):
    p,root=worker();l=open_db(d,root,True)
    prior=json.loads(root);manifest=[];faults=[];resumes=[];receipts=[]
    raw=gzip.GzipFile('d05.jsonl.gz','wb',mtime=0)
    for i in range(1,4353):
        t=l.state();b=calc(p,prior,i,t['unit']);row=json.loads(b)
        put(l.s/name(i),b);l.checked[i]=H(b)
        for op in ['unit','obs']:
            t=l.state();pay=dict(i=i,h=H(b))
            if op=='obs':
                v=projection(b);put(l.o/name(i),v)
                pay=dict(i=i,h=H(v),spec=ns['SPEC'],part='all',unit=H(b),src='obs')
            if i in (48,3585):
                cut='before' if i==48 else 'after'
                close(l);stop(p);crash(d,root,t,op,i,pay,cut)
                p,r=worker();assert r==root
                l=open_db(d,root);mode,x=recover(l,root)
                expected={('before','unit'):'PENDING',('after','unit'):'OBSERVATION_INCOMPLETE',('before','obs'):'OBSERVATION_INCOMPLETE',('after','obs'):'READY'}
                assert mode==expected[cut,op]
                if mode=='PENDING':
                    assert calc(p,x,i,t['unit'])==b;l.checked[i]=H(b)
                faults.append([i,op,cut,mode])
            ack=l.confirm(op,str(i),t,pay);assert ack['status']=='OK'
            if i in (48,3585):
                assert l.confirm(op,str(i),t,pay)==ack
                if op=='unit':assert recover(l,root)[0]=='OBSERVATION_INCOMPLETE'
            receipts.append(ack['request'])
        raw.write(b);prior=row['state']
        if i%272==0:
            manifest.append(segment(l,i))
            if i in (272,3536,4352):
                close(l);stop(p);p,r=worker();assert r==root
                l=open_db(d,root);mode,prior=recover(l,root)
                assert mode=='READY' and prior==row['state'];resumes.append(i)
    raw.close();stop(p)
    assert not list(l.s.glob('*.unit'))
    assert l.state()['u']==l.state()['a']==4352
    # Immutable fault probes on disposable copies of individual files in this temp store.
    bad=[]
    for file in [l.o/name(48),ns['paths'](l.a,manifest[0])[0]]:
        original=file.read_bytes();buf=bytearray(original);buf[len(buf)//2]^=1
        file.write_bytes(buf)
        try:recover(l,root)
        except Exception as e:bad.append(type(e).__name__)
        else:raise RuntimeError('accepted changed record')
        finally:file.write_bytes(original)
    assert recover(l,root)[1]==prior
    summary=dict(final=l.state(),root=H(root),faults=faults,reopens=resumes,segments=len(manifest),bad=bad,requests=len(receipts),binding=H(J(receipts)),image=prior['digest'])
    close(l)
    Path('d05-root.json').write_bytes(root);Path('segments.json').write_bytes(J(manifest))
    print(json.dumps(summary,indent=2))
with tempfile.TemporaryDirectory() as tmp:test(Path(tmp))
