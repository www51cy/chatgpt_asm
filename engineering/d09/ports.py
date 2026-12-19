"""Read-only replay of aligned 64-bit word accesses, plus a local synthetic evidence gate."""
import base64,gzip,hashlib,json,sqlite3,sys
from pathlib import Path
assert __debug__
H=lambda b:hashlib.sha256(b).hexdigest()
J=lambda x:json.dumps(x,separators=(',',':')).encode()
SCHEMA='D09-rom-word-v1'
ADAPTER=H(Path(__file__).with_name('observe.js').read_bytes())
def image(packet):
    raw=base64.b64decode(packet['state'],validate=True)
    x=int.from_bytes(raw,'little')
    y=(x>>2665<<2665)|((x&((1<<617)-1))<<2048)|((x>>617)&((1<<2048)-1))
    return [(y>>i)&((1<<64)-1) for i in range(0,len(raw)*8,64)]
def check(d,t,b,pre,root,kind):
    x=json.loads(b)
    assert t['file']==f"{x['run']}-{x['index']}.gz"
    raw=gzip.decompress((d/t['file']).read_bytes())
    assert H(raw)==t['sha256']
    z=json.loads(raw)
    for k,v in dict(schema=SCHEMA,adapter=ADAPTER,root=root,run=x['run'],kind=kind,
                    index=x['index'],unit=H(b),before=H(J(pre)),after=H(J(x['state'])),part='all').items():
        assert z[k]==t[k]==v
    assert x['before']==z['before'] and x['after']==z['after']
    w=image(pre)
    steps=z['steps']
    assert len(steps)==t['steps']==x['receipt']['cost']
    assert sum(s[2] for s in steps)==x['receipt']['actions']
    assert max(s[2] for s in steps)==x['receipt']['peak']<=32
    ports=[]
    def field(q,n):
        i=q//64
        return ((w[i]|((w[i+1] if i+1<len(w) else 0)<<64))>>(q%64))&((1<<n)-1)
    words=0
    for k,(ip,op,cost,access) in enumerate(steps):
        target=steps[k+1][0] if k+1<len(steps) else 0
        assert (op=='END')==(k==len(steps)-1)
        debit=False
        writes=[]
        assert [e[1] for e in access if e[0]=='next']==[target]
        assert next(e for e in access if e[0]=='rd')==['rd',30,str(ip)]
        for j,e in enumerate(access):
            tag=e[0]
            if tag in ('rd','wr'):
                words+=1
                i=e[1]
                assert 0<=i<len(w) and int(e[2])==w[i]
                if tag=='wr':
                    if i==37 and w[i]-int(e[3])==1<<19: debit=True
                    w[i]=int(e[3])
                    assert 0<=w[i]<1<<64
            elif tag in ('ld','put','fix','bit'):
                q=int(e[1]); n=1 if tag=='bit' else int(e[2]); v=int(e[-1])
                if tag=='ld': assert field(q,n)==v
                else: writes.append((q,n,v))
                ports.append([k,j,tag,q,n,v])
            elif tag=='r': assert w[e[1]]==int(e[2])
            elif tag=='external': assert int(e[2])=={'word':0x10ffff,'length':1}[e[1]]
            else: assert tag in ('w','expire','next','base')
        assert debit and w[30]==target
        for q,n,v in writes: assert field(q,n)==v
    assert w==image(x['state'])
    # A journal event may name an input group or several reads. No extra physical consumption.
    links=[]
    for ev in x['events']:
        op=ev['op']
        if op=='INPUT': items=[('put',ev['to'][0],k,v) for k,old,v in ev['cells']]
        elif op=='FETCH': items=[('ld',ev['actor'][0],k,int(v)) for k,v in zip(ev['cells'],ev['word'])]
        elif op=='GATE': items=[('ld',i,k,v) for i,k,v in ev['inputs']]
        elif op=='WRITE':
            # ISA stages the field inside scratch, then flushes the entire record.
            assert x['run'] in ('d3-sham','d3-cf') and ev['to']==[0,1] and ev['cell']==80
            match=[p for p in ports if p[2:] == ['put',1218,2,ev['value']]]
            assert len(match)==1 and field(2665+34+160,2)==ev['value']
            links.append([ev['ordinal'],0,*match[0][:2]])
            continue
        else: raise ValueError('unmapped event')
        for sub,(tag,i,cell,v) in enumerate(items):
            found=[p for p in ports if p[2:]==[tag,2665+387*i+34+2*cell,2,v]]
            assert len(found)==1,(op,cell,found)
            links.append([ev['ordinal'],sub,*found[0][:2]])
    assert len({tuple(l[2:]) for l in links})==len(links)
    return dict(words=words,ports=len(ports),links=links)

def gate(d):
    # Fixed-arm regression only. Original controller owns the exclusive directory.
    req=json.load(sys.stdin)
    root=req['root']
    pre=json.loads(req['packet'])
    assert H(J(pre))==root
    run=pre['identity']['run']
    assert run in ('d3-sham','d3-cf') and len(req['parts'])==req['index']<=7
    db=sqlite3.connect(d/'confirm.db')
    db.execute('pragma synchronous=extra')
    db.execute('create table if not exists history(run text,i integer,root text,unit text,h text,primary key(run,i))')
    db.execute('create table if not exists stop(run text primary key)')
    assert not db.execute('select * from stop where run=?',(run,)).fetchone()
    prev=root
    n=db.execute('select count(*) from history where run=?',(run,)).fetchone()[0]
    assert n in (req['index'],req['index']-1)
    for i,t in enumerate(req['parts'],1):
        b=(d/(run+'-on')/f'{i:012d}.unit').read_bytes()
        x=json.loads(b)
        assert x['index']==i and x['prev']==prev and x['run']==run
        binding=(root,H(b),t['sha256'])
        old=db.execute('select root,unit,h from history where run=? and i=?',(run,i)).fetchone()
        if old and old!=binding:
            db.execute('insert into stop values(?)',(run,))
            db.commit()
            raise ValueError('conflicting binding')
        check(d,t,b,pre,root,'SYNTHETIC_LIVE')
        if i<=n: assert old==binding
        else: db.execute('insert into history values(?,?,?,?,?)',(run,i,*binding))
        prev=H(b);pre=x['state']
    db.commit()
    db.close()
if __name__=='__main__': gate(Path(sys.argv[1]))
