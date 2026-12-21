"""G0A state space and complete boundary identity. No transition or observation dependencies."""
from dataclasses import dataclass
from hashlib import sha256
import json

HOLE=3; C=3; TTL=40000; GRANT=53248; ABSENT=0x110000
E,S,P0,P1,R0,R1,PARENT,CHILD,FAULT=range(9); M=9; BORN=101
MAX_EPOCH=2**32-1

def enc(x):return json.dumps(x,separators=(',',':'),sort_keys=True).encode()

def valid_token(x):return type(x)is int and (x==ABSENT or 0<=x<=0x10ffff and not 0xd800<=x<=0xdfff)

def handle(j,e):return e<<9|j<<1|1

def free(e):return (e,0,0,0,0,0,0,0,0)+(3,)*92+(0,)

def resolve(rows,h):
    j=(h>>1)&255
    return j if h&1 and j<len(rows) and rows[j][E]==h>>9 and rows[j][S] else None

def legal(rows,t):
    if len(rows)!=C or type(t)is not int or not 0<=t<2**64:return False
    for j,r in enumerate(rows):
        if len(r)!=102 or any(type(x)is not int for x in r):return False
        if not (0<=r[E]<=MAX_EPOCH and r[S] in range(4) and all(0<=x<92 for x in r[P0:P1+1]) and all(x in range(4) for x in r[R0:R1+1]) and r[FAULT] in (0,1) and 0<=r[BORN]<=t and all(v in range(4) for v in r[M:BORN])):return False
        if r[S]==0:
            if r!=free(r[E]):return False
            continue
        if not r[E]:return False
        if r[S] in (2,3) and HOLE in r[M:BORN]:return False
        for h in (r[PARENT],r[CHILD]):
            if h and (h<0 or h>=2**41 or not h&1 or (h>>1)&255>=C or h>>9>rows[(h>>1)&255][E] or h>>9==0):return False
        if r[S]==1:
            owner=resolve(rows,r[PARENT])
            if owner is None or rows[owner][S] not in (2,3) or rows[owner][CHILD]!=handle(j,r[E]):return False
        k=resolve(rows,r[CHILD])
        if k is not None and rows[k][S]==1 and rows[k][PARENT]!=handle(j,r[E]):return False
    return True

def patch(rows,writes):
    r=[list(x) for x in rows]
    for (j,k),v in writes.items():r[j][k]=v
    return tuple(map(tuple,r))

@dataclass(frozen=True)
class World:
    profile:str
    rows:tuple
    tick:int
    tape:tuple
    cursor:int=0
    credit:int=0
    def __post_init__(self):
        if self.profile not in ('compat','unified') or not legal(self.rows,self.tick) or type(self.cursor)is not int or not 0<=self.cursor<=len(self.tape) or not all(valid_token(x) for x in self.tape) or type(self.credit)is not int or not 0<=self.credit<=GRANT:raise ValueError('illegal world')
    def image(self):return {'schema':'U1-R-G0/v1','profile':self.profile,'rows':self.rows,'tick':self.tick,'tape':self.tape,'cursor':self.cursor,'credit':self.credit}
    def digest(self):return sha256(enc(self.image())).hexdigest()
    def checkpoint(self):return enc({'image':self.image(),'sha256':self.digest()})
    @classmethod
    def restore(cls,b):
        x=json.loads(b);s=x['image']
        if x['sha256']!=sha256(enc(s)).hexdigest() or s['schema']!='U1-R-G0/v1' or set(s)!=set(('schema','profile','rows','tick','tape','cursor','credit')):raise ValueError('checkpoint identity')
        return cls(s['profile'],tuple(map(tuple,s['rows'])),s['tick'],tuple(s['tape']),s['cursor'],s['credit'])
