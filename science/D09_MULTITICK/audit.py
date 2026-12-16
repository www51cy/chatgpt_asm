"""M1 only. All archive checks precede one fixed uninstrumented replay."""
from pathlib import Path
import base64, gzip, hashlib, json, sqlite3, subprocess, tempfile
assert __debug__
repo=Path(__file__).resolve().parents[2]
d=repo/'artifacts/D09_MULTITICK'
H=lambda b:hashlib.sha256(b).hexdigest()
J=lambda o:json.dumps(o,separators=(',',':')).encode()
for line in (d/'SHA256SUMS').read_text().splitlines():
    h,f=line.split()
    assert H((repo/f).read_bytes())==h
raw={}
for line in (d/'raw/SHA256SUMS').read_text().splitlines():
    h,f=line.split()
    raw[f]=gzip.decompress((d/(f+'.gz')).read_bytes())
    assert H(raw[f])==h
units=[b for f in sorted(raw) if f.startswith('0') for b in raw[f].splitlines(True)]
sides=[b for f in sorted(raw) if f.startswith('obs') for b in raw[f].splitlines()]
assert len(units)==len(sides)==68
db=sqlite3.connect(':memory:')
db.deserialize(raw['ledger.db'])
q=db.execute
root=(d/'root.json').read_bytes()
identity=json.loads(root)['identity']
assert identity['tape21LE']==H(bytes(39998*3)+b''.join(i.to_bytes(3,'little') for i in [0x10ffff,0x4e2d,65,0x110000]))
spec=json.loads(q('select k from runs').fetchone()[0])['spec']
token=dict(u=0,a=0,v=0,unit=H(root),archive=H(root),locked=False)
def audit_request(op,key,payload,update):
    i=payload['i']
    rid=key+'-'+str(i)
    h=H(J([op,rid,token,payload]))
    token.update(update,v=token['v']+1)
    expected=dict(status='OK',i=i,token=token,request=h)
    if op=='obs': expected['binding']=[payload['h'],payload['unit'],token['v']]
    assert q('select h,result from requests where op=? and id=?',(op,rid)).fetchone()==(h,J(expected))
def bits(x,p,n):return x>>p & ((1<<n)-1)
def image(packet):return int.from_bytes(base64.b64decode(packet['state'],validate=True),'little')
def slot(x,i): return bits(x,2665+i*387,387)
def framed(x):return (x>>2665<<2665)|(bits(x,0,617)<<2048)|(bits(x,617,2048))
x=image(json.loads(root))
empty=((1<<184)-1)<<34
live=(2<<32)|1
zero=live|(80<<222)|(1<<236)|(2<<(34+53*2))
two=live|(39998<<323)
assert x==(39998<<3)|(zero<<2665)|(empty<<3052)|(two<<3439)
tick_cost=[];actions=words=0;states=[x]
for i,(b,side) in enumerate(zip(units,sides),1):
    a=json.loads(b);z=json.loads(side);y=image(a['state'])
    assert a['index']==z['index']==i and a['prev']==token['unit'] and z['unit']==H(b)
    audit_request('unit','confirmUnit',dict(i=i,h=H(b)),dict(u=i,unit=H(b)))
    audit_request('obs','observe',dict(i=i,unit=H(b),spec=spec,part='all',src='obs',h=H(side)),{})
    if i%17==0:
        m,h=q('select m,h from archives where i=?',(i,)).fetchone()
        assert H(m)==h and json.loads(m)['sha256']==H(b''.join(units[i-17:i]))
        audit_request('archive','confirmArchive',dict(i=i,m=json.loads(m)),dict(a=i,archive=h))
    if i%17==1: tick_cost.append(0)
    w=framed(x)
    for ip,op,c,trace in z['steps']:
        debit=0
        for e in trace:
            if e[0] not in ('rd','wr'):continue
            words+=1
            j=e[1]*64
            assert bits(w,j,64)==int(e[2])
            if e[0]=='wr':
                delta=int(e[3])-int(e[2])
                if j==37*64 and delta==-(1<<19):debit+=1
                w+=delta<<j
        assert debit==1 and 0<c<=32
        tick_cost[-1]+=1;actions+=c
    assert w==framed(y)
    assert bits(y,339,32)==(0 if i%17==0 else 53248-tick_cost[-1])
    assert bits(y,3,64)==39998+i//17
    states.append(y);x=y
assert len(list(q('select * from requests')))==token['v']==140
pending=empty|1|(1<<32)|(513<<240)|(39998<<323)
assert slot(states[13],1)==empty
for i in range(14,42):
    assert bits(slot(states[i],0),281,41)==515
    assert slot(states[i],1)==(pending if i<31 else pending-(2<<194))
for i in range(42,67):
    assert slot(states[i],0)==slot(states[i],1)==empty|1
assert bits(states[49],374,3)==7 and bits(states[66],374,3)==4
for i in (67,68):
    assert slot(states[i],0)==empty|2|(1<<32)|(517<<240)|(40001<<323)
    assert bits(slot(states[i],2),281,41)==1025
assert (words,sum(tick_cost),actions)==(259597,34812,742770)
with tempfile.TemporaryDirectory() as tmp:
    dst=Path(tmp)/'m1'
    subprocess.run(['node',repo/'engineering/d09/multi/fixture.js',dst],stdout=subprocess.PIPE,check=True)
    assert (dst/'root.json').read_bytes()==root
    for i,b in enumerate(units,1):assert (dst/'plain'/('%012d.unit'%i)).read_bytes()==b
print(json.dumps(dict(input='57aa0adcbc4f26e6fa8cfd16e721e3f72ad5dd59',plain=68,requests=140,words=words,
    actions=actions,cost=tick_cost,remaining_before_expire=[53248-c for c in tick_cost],head=token),indent=2))
