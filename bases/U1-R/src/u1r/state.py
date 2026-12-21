"""U1-R state space and complete boundary identity. No transition or observation dependencies."""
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
    # Validate the entire shape before following any cross-slot reference.
    if type(rows) is not tuple or len(rows)!=C or type(t)is not int or not 0<=t<2**64:return False
    for r in rows:
        if type(r) is not tuple or len(r)!=102 or any(type(x)is not int for x in r):return False
        if not (0<=r[E]<=MAX_EPOCH and r[S] in range(4) and all(0<=x<92 for x in r[P0:P1+1]) and all(x in range(4) for x in r[R0:R1+1]) and r[FAULT] in (0,1) and 0<=r[BORN]<=t and all(v in range(4) for v in r[M:BORN])):return False
    for j,r in enumerate(rows):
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

def field_key(key):
    return (type(key) is tuple and len(key)==2 and
            type(key[0]) is int and 0<=key[0]<C and
            type(key[1]) is int and 0<=key[1]<=BORN)

def patch(rows,writes):
    # Copy only affected rows; no-op returns the immutable input.
    changed={}
    for key,v in writes.items():
        if not field_key(key) or type(v) is not int:raise ValueError('invalid field write')
        j,k=key
        if rows[j][k]==v:continue
        if j not in changed:changed[j]=list(rows[j])
        changed[j][k]=v
    if not changed:return rows
    return tuple(tuple(changed[j]) if j in changed else r for j,r in enumerate(rows))

def _unique_object(pairs):
    result={}
    for k,v in pairs:
        if k in result:raise ValueError('duplicate checkpoint key')
        result[k]=v
    return result

def _checkpoint_image(data):
    try:
        if type(data) not in (bytes,str,bytearray):raise ValueError('checkpoint type')
        doc=json.loads(data,object_pairs_hook=_unique_object)
        if type(doc) is not dict or set(doc)!= {'image','sha256'}:raise ValueError('checkpoint envelope')
        img=doc['image']
        if type(img) is not dict or type(doc['sha256']) is not str or doc['sha256']!=sha256(enc(img)).hexdigest():raise ValueError('checkpoint identity')
        return img
    except (TypeError,KeyError,UnicodeError,RecursionError) as e:
        raise ValueError('invalid checkpoint') from e

def _rows_from_image(rows):
    if type(rows) is not list or any(type(r) is not list for r in rows):
        raise ValueError('checkpoint rows')
    return tuple(map(tuple,rows))

def _checkpoint(img):
    payload=enc(img)
    # Exact canonical envelope: keys image then sha256.
    return b'{"image":'+payload+b',"sha256":"'+sha256(payload).hexdigest().encode()+b'"}'


@dataclass(frozen=True)
class World:
    profile:str
    rows:tuple
    tick:int
    tape:tuple
    cursor:int=0
    credit:int=0
    def _validate_boundary(self):
        if type(self.profile) is not str or self.profile not in ('compat','unified') or not legal(self.rows,self.tick) or type(self.cursor)is not int or not 0<=self.cursor<=len(self.tape) or type(self.credit)is not int or not 0<=self.credit<=GRANT:raise ValueError('illegal world')

    def __post_init__(self):
        if type(self.tape) is not tuple or not all(valid_token(x) for x in self.tape):raise ValueError('illegal input tape')
        self._validate_boundary()

    def _successor(self,rows,credit):
        """Internal successor keeps the exact, already validated immutable tape."""
        result=object.__new__(World)
        for key,value in (('profile',self.profile),('rows',rows),('tick',self.tick+1),
                          ('tape',self.tape),('cursor',self.cursor+1),('credit',credit)):
            object.__setattr__(result,key,value)
        result._validate_boundary()
        return result

    def image(self):return {'schema':'U1-R-G0/v1','profile':self.profile,'rows':self.rows,'tick':self.tick,'tape':self.tape,'cursor':self.cursor,'credit':self.credit}
    def digest(self):return sha256(enc(self.image())).hexdigest()
    def checkpoint(self):return _checkpoint(self.image())
    @classmethod
    def _from_image(cls,s):
        if type(s) is not dict or set(s)!= {'schema','profile','rows','tick','tape','cursor','credit'} or s['schema']!='U1-R-G0/v1' or type(s['tape']) is not list:raise ValueError('G0 checkpoint image')
        return cls(s['profile'],_rows_from_image(s['rows']),s['tick'],tuple(s['tape']),s['cursor'],s['credit'])
    @classmethod
    def restore(cls,b):
        return cls._from_image(_checkpoint_image(b))


@dataclass(frozen=True)
class HistoryWorld:
    base:World
    history:tuple

    def __post_init__(self):
        if type(self.base) is not World or not legal(self.history,self.base.tick):
            raise ValueError('illegal G1 history domain')
        if any(not 0<=r[E]-h[E]<=1 for r,h in zip(self.base.rows,self.history)):
            raise ValueError('history epoch incompatible with boundary')

    @classmethod
    def from_base(cls,base):
        if type(base) is not World:raise ValueError("complete base World required")
        return cls(base,base.rows)

    def image(self):
        return {'schema':'U1-R-G1/v1','base':self.base.image(),'history':self.history}

    def digest(self):return sha256(enc(self.image())).hexdigest()
    def checkpoint(self):return _checkpoint(self.image())

    @classmethod
    def restore(cls,data):
        img=_checkpoint_image(data)
        if set(img)!= {'schema','base','history'} or img['schema']!='U1-R-G1/v1':raise ValueError('G1 checkpoint image')
        return cls(World._from_image(img['base']),_rows_from_image(img['history']))
