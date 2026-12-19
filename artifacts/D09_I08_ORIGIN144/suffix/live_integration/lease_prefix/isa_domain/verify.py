"""Independent, finite decoder for this archived domain. No JS imports."""
import json,gzip,csv,base64,hashlib,collections,io
from pathlib import Path
if not __debug__:raise RuntimeError('assertions required')
def H(b):return hashlib.sha256(b).hexdigest()
for line in Path('SHA256SUMS').read_text().splitlines():
    digest,name=line.split()
    assert H(gzip.decompress(Path(name+'.gz').read_bytes()))==digest
states=json.loads(Path('states.json').read_bytes())
def bits(s):return int.from_bytes(base64.b64decode(s),'little')
def slot(a,j,p,n):return (a>>(2665+387*j+p))&((1<<n)-1)
def cells(a,j):return [slot(a,j,34+2*k,2) for k in range(92)]
def word(w):return ''.join(str(w//v%3) for v in (27,9,3,1))
def expected(w,m):
    c,d=divmod(w,9)
    peer=sum(m[14+i]*3**i for i in range(5))%3
    if c==0 or w==46:return 'refuse',2,1,0,-1,-1
    if w==45:return 'halt',3,1,0,-1,-1
    if c in (4,5) or (peer!=0 and (w in (11,12,15,16,22,23,25))):return 'fault',3,1,1,-1,-1
    put=w in (18,20,26)
    return 'advance',2,(2+d if c in (7,8) else 2)%11,0,0 if put else -1,0 if put else -1
r=csv.reader(io.StringIO(gzip.decompress(Path('rows.csv.gz').read_bytes()).decode()))
next(r)
counts={k:collections.Counter() for k in ('actual','cell','word')}
words=set();peers=collections.Counter();costs=[];gate=[]
def test(t,k,i,w,out):
    a,b,c,d,e,*rest=next(r)
    assert (int(a),b,int(c),d)==(t,k,i,word(w))
    assert (e,*map(int,rest[:-1]))==out,(t,k,i,w,out,e,rest)
    costs.append(int(rest[-1]))
    counts[k][e]+=1
    if out[-2]>=0:
        counts[k]['fills']+=1;words.add(word(w))
for t,p in enumerate(states['pairs']):
    assert p['t']==t
    a=bits(p['pre']);m=cells(a,0)
    assert set(m)<={0,1,2} and cells(a,1)==[3]*92
    ev=p['gate'][0]
    if ev['attempt']:gate.append([t,ev['attempt']])
    if not t:
        test(0,'actual',0,0,('advance',2,1,0,-1,-1));continue
    assert slot(a,0,218,22)==1 and slot(a,0,281,41)==515 and slot(a,1,240,41)==513
    assert [slot(a,j,32,2) for j in range(3)]==[2,1,0] and m[52:60]==[0]*8
    peers[sum(m[14+i]*3**i for i in range(5))%3]+=1
    test(t,'actual',0,0,expected(0,m))
    for i in range(92):
        for v in range(3):
            if m[i]==v:continue
            q=m.copy();q[i]=v
            w=sum(x*y for x,y in zip(q[52:56],(27,9,3,1)))
            test(t,'cell',3*i+v,w,expected(w,q))
    for w in range(81):test(t,'word',w,w,expected(w,m))
assert next(r,None) is None and len(costs)==38039 and max(costs)<=1072
z=bits(states['end'])
assert cells(z,0)==m and cells(z,1)==[3]*92 and slot(z,0,218,22)==1
assert states['head']=='9af729c8b918b137bceed1ba5e33d15e2a2f2d953a76bdbacf6a2a29d4f68331'
print(json.dumps(dict(counts=counts,words=sorted(words),peer=peers,gate=gate,rows=len(costs),max_cost=max(costs),end_sha=H(base64.b64decode(states['end'])),terminal_program=''.join(map(str,m[48:]))),indent=2))
