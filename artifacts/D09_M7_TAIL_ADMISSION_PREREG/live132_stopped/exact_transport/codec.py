"""Reversible transport of existing bytes. No ASM engine, reference or observer execution."""
import collections, gzip, hashlib, json, lzma, pathlib, struct, sys
H=lambda b:hashlib.sha256(b).hexdigest()
J=lambda v:json.dumps(v,ensure_ascii=False,separators=(',',':')).encode()
def need(ok,msg):
    if not ok:raise ValueError(msg)
def leaves(v):
    if isinstance(v,dict):
        for x in v.values():yield from leaves(x)
    elif isinstance(v,list):
        for x in v:yield from leaves(x)
    else:yield v
def shape(v):
    if isinstance(v,dict):return {k:shape(x) for k,x in v.items()}
    if isinstance(v,list):return [shape(x) for x in v]
    return 0
def key(v):return type(v).__name__,v
def vb(n):
    need(n>=0,'negative varint');b=bytearray()
    while n>=128:b.append((n&127)|128);n>>=7
    b.append(n);return b
def zig(n):return n*2 if n>=0 else -2*n-1
class Reader:
    def __init__(self,b):self.b=b;self.p=0
    def take(self,n):
        need(0<=n<=len(self.b)-self.p,'short patch');v=self.b[self.p:self.p+n];self.p+=n;return v
    def var(self):
        n=s=0
        while True:
            c=self.take(1)[0];n|=(c&127)<<s
            if not c&128:return n
            s+=7;need(s<=128,'oversize integer')
    def done(self):need(self.p==len(self.b),'trailing patch bytes')
def encode_obs(old,new):
    a,b=json.loads(old),json.loads(new);need(J(a)==old and J(b)==new and shape(a)==shape(b),'nonmatching JSON shape/serialization')
    x,y=list(map(key,leaves(a))),list(map(key,leaves(b)));pairs=collections.defaultdict(collections.Counter)
    for u,v in zip(x,y):pairs[u][v]+=1
    keys=list(pairs);oldidx={v:i for i,v in enumerate(keys)};newidx={}
    mapping={u:c.most_common(1)[0][0] for u,c in pairs.items()}
    def value(v):
        if v in oldidx:return b'\0'+vb(oldidx[v])
        if v in newidx:return b'\1'+vb(newidx[v])
        newidx[v]=len(newidx);t,x=v
        if t=='str' and x.isascii() and x.isdecimal() and str(int(x))==x:return b'\2'+vb(int(x))
        if t=='int':return b'\3'+vb(zig(x))
        b=J(x);return b'\4'+vb(len(b))+b
    def edits(seq):
        p=-1;out=bytearray();count=0
        for i,u,v in seq:
            if u!=v:out.extend(vb(i-p));out.extend(value(v));p=i;count+=1
        return vb(count)+out
    e1=edits((i,u,mapping[u]) for i,u in enumerate(keys));e2=edits((i,mapping[u],v) for i,(u,v) in enumerate(zip(x,y)))
    return bytes(e1+e2)
def decode_obs(old,patch):
    a=json.loads(old);need(J(a)==old,'base observation serialization');x=list(leaves(a));keys=list(dict.fromkeys(map(key,x)));new=[];r=Reader(patch)
    def value():
        t=r.take(1)[0]
        if t==0:return keys[r.var()][1]
        if t==1:return new[r.var()]
        if t==2:v=str(r.var())
        elif t==3:
            n=r.var();v=n//2 if n%2==0 else -(n//2)-1
        elif t==4:v=json.loads(r.take(r.var()))
        else:raise ValueError('invalid value tag')
        new.append(v);return v
    m={};p=-1
    for _ in range(r.var()):p+=r.var();m[keys[p]]=value()
    y=[m.get(key(v),v) for v in x];p=-1
    for _ in range(r.var()):p+=r.var();y[p]=value()
    r.done();it=iter(y)
    def replace(v):
        if isinstance(v,dict):return {k:replace(w) for k,w in v.items()}
        if isinstance(v,list):return [replace(w) for w in v]
        return next(it)
    b=J(replace(a));need(next(it,None) is None,'excess leaves');return b
def encode_db(old,new):
    ps=4096;need(len(old)%ps==len(new)%ps==0,'page alignment');parts=[]
    for i in range(0,len(new),ps):
        x=bytes(a^b for a,b in zip(old[i:i+ps].ljust(ps,b'\0'),new[i:i+ps]))
        if any(x):parts.append(struct.pack('<I',i//ps)+x)
    return struct.pack('<II',len(new),len(parts))+b''.join(parts)
def decode_db(old,patch):
    r=Reader(patch);size,n=struct.unpack('<II',r.take(8));need(size%4096==0,'page alignment');out=bytearray(old[:size].ljust(size,b'\0'));seen=set()
    for _ in range(n):
        i=struct.unpack('<I',r.take(4))[0];need(i not in seen and i*4096<size,'bad page');seen.add(i);p=i*4096;x=r.take(4096);out[p:p+4096]=bytes(a^b for a,b in zip(out[p:p+4096],x))
    r.done();return bytes(out)
def framed(parts):return b''.join(struct.pack('<I',len(b))+b for b in parts)
def unframe(data,n):
    r=Reader(data);out=[r.take(struct.unpack('<I',r.take(4))[0]) for _ in range(n)];r.done();return out
