"""G0 integrated finite world, two fixed relation-window profiles.
Inherited D04 input/ SHA/AGE and normalized operations; PC-free synchronous R1
composition. Not D04 physical equivalence or a frozen natural-run candidate.
"""
from dataclasses import dataclass,replace,asdict
from hashlib import sha256,sha1
from pathlib import Path
import json
from collections import defaultdict
HOLE=3; C=3; TTL=40000; GRANT=53248; ABSENT=0x110000
E,S,P0,P1,R0,R1,PARENT,CHILD,FAULT=range(9); M=9; BORN=101
MAX_EPOCH=2**32-1
ROOT=Path(__file__).resolve().parents[3]
MICRO=ROOT/'artifacts/D09_I08_ORIGIN144/unified/candidate/D04_MICROPROGRAM_CONTRACT.json'
raw=MICRO.read_bytes()
assert sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()=='5776cf95941466cc0756a1f049eb2acc02afcfea'
PROGRAM=json.loads(raw)['input_program']['allocated'];assert len(PROGRAM)==1283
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
def widened(cells,token):
    if not valid_token(token):raise ValueError('Unicode scalar/ABSENT')
    if token==ABSENT:return tuple(cells)
    if len(cells)!=48 or any(x not in (0,1,2) for x in cells):raise ValueError('input material')
    a={'old':[0]*48,'snap':[0]*42,'new':[0]*48,'content':list(cells)};reg=[0]*16
    for op in PROGRAM:
        k,d=op['op'],op.get('dst');v=[reg[x['word']] if isinstance(x,dict) else x for x in op['args']]
        if k=='STORE':a[v[0]][v[1]]=v[2];continue
        if k=='LOAD':z=token if v[0]=='input_scalar' else a[v[0]][v[1]]
        elif k=='EQ':z=int(v[0]==v[1])
        elif k=='LT':z=int(v[0]<v[1])
        elif k=='SELECT':z=v[1] if v[0] else v[2]
        elif k=='ADD':z=v[0]+v[1]
        elif k=='SUB':z=v[0]-v[1]
        elif k=='MUL':z=v[0]*v[1]
        elif k=='DIV':z=v[0]//v[1]
        elif k=='MOD':z=v[0]%v[1]
        elif k in ('AND','BAND'):z=v[0]&v[1]
        elif k=='OR':z=v[0]|v[1]
        elif k=='SHL':z=v[0]<<v[1]
        elif k=='SHR':z=v[0]>>v[1]
        else:raise ValueError(k)
        reg[d]=z&((1<<64)-1)
    assert all(x in (0,1,2) for x in a['new'])
    return tuple(a['new'])
def input_one(rows,j,token,active):
    if j not in active or token==ABSENT:return rows
    r=rows[j];n=widened(r[M:M+48],token)
    return patch(rows,{(j,M+i):x for i,x in enumerate(n)})
def gate_one(rows,j,active):
    if j not in active or rows[j][S] not in (2,3):return rows,None
    d=sha256(bytes(rows[j][M:M+48])).digest()
    if int.from_bytes(d[0:8],'big')%27:return rows,None
    k=int.from_bytes(d[8:16],'big')%92;v=int.from_bytes(d[16:24],'big')%3
    r=rows[j];w={(j,M+k):v}
    if r[S]==3 and k>=48 and r[M+k]!=v:w[(j,S)]=2;w[(j,FAULT)]=0
    return patch(rows,w),[j,k,r[M+k],v]
def age_one(rows,j,t,occupied):
    r=rows[j]
    if j not in occupied or not r[S] or t-r[BORN]<TTL:return rows,()
    k=resolve(rows,r[CHILD]);kill=[j]
    if k is not None and rows[k][S]==1 and rows[k][PARENT]==handle(j,r[E]):kill.append(k)
    a=list(rows)
    for k in kill:a[k]=free(a[k][E])
    return tuple(a),tuple(kill)
@dataclass(frozen=True)
class Rel:
    actor:int
    address:int
    word:tuple
    kind:str
    reads:tuple
    writes:tuple

def derive(rows,j,k,t,occupied,active):
    if j not in active or rows[j][S]!=2:return None
    reads={};w={}
    def get(a,b):v=rows[a][b];reads[a,b]=v;return v
    def put(a,b,v):w[a,b]=v
    def cell(a,b):return get(a,M+b)
    def addr(a,begin,mod):return sum(cell(a,begin+i)*3**i for i in range(5))%mod
    def child():
        h=get(j,CHILD);i=(h>>1)&255
        return i if h&1 and i<C and get(i,E)==h>>9 and get(i,S)!=0 else None
    get(j,S)
    word=tuple(cell(j,i) for i in range(k,k+4))
    if 3 in word:return None
    op=3*word[0]+word[1];arg=3*word[2]+word[3]
    if op in (1,2):
        i=j;p=get(j,P0);reg=R0
        if op==2 and arg%2==0:
            i=child()
            if i is None:return None
        status=get(i,S)
        if status<2:
            if not (op==2 and arg%2==0 and status==1 and get(i,PARENT)==handle(j,get(j,E))):return None
        old=cell(i,p)
        if op==1:kind='READ';put(j,reg,old)
        else:
            kind='WRITE';v=get(j,reg)
            if v==3:return None
            put(i,M+p,v)
            if status==3 and p>=48 and old!=v:put(i,S,2);put(i,FAULT,0)
    elif op==3:
        a=(0,2,3)[arg%3];kind={0:'NEXT0',2:'SET0',3:'ZERO0'}[a]
        put(j,P0,(get(j,P0)+1)%92 if a==0 else addr(j,0,92) if a==2 else 0)
    elif op==6:
        kind='LOAD';p=get(j,P0) if arg==8 else arg;put(j,R0,cell(j,p))
    elif op in (0,4,5):
        kind={0:'ALLOC',4:'SEAL',5:'HALT'}[op];i=child();s=0 if i is None else get(i,S)
        if op==5:
            if s<2:put(j,S,3)
            else:
                for b,v in enumerate(free(get(j,E))):put(j,b,v)
        elif op==4:
            if s<2:
                if s!=1 or get(i,PARENT)!=handle(j,get(j,E)) or any(cell(i,b)==3 for b in range(92)):return None
                put(i,S,2);put(i,BORN,t)
        elif s!=1:
            for n in range(C):
                if n in occupied or get(n,S)!=0 or get(n,E)==MAX_EPOCH:continue
                e=get(n,E)+1
                new=list(free(e));new[S]=1;new[PARENT]=handle(j,get(j,E));new[BORN]=t
                for b,v in enumerate(new):put(n,b,v)
                put(j,CHILD,handle(n,e));break
    else:return None # BRANCH/JUMP require replacement, never silently emulate PC
    for a,b in w:
        if (a,b) not in reads:get(a,b)
    return Rel(j,k,word,kind,tuple(sorted(reads.items())),tuple(sorted(w.items())))
def compose(rows,rels,t):
    rels=tuple(sorted(rels,key=lambda r:(r.actor,r.address)))
    values=defaultdict(set)
    for r in rels:
        for k,v in r.reads:assert rows[k[0]][k[1]]==v
        for k,v in r.writes:values[k].add(v)
    conflict={k for k,v in values.items() if len(v)>1}
    accepted=tuple(r for r in rels if not any(k in conflict for k,v in r.writes))
    union={}
    for r in accepted:
        for k,v in r.writes:
            if k in union:assert union[k]==v
            union[k]=v
    result=patch(rows,union)
    if not legal(result,t):return rows,(),tuple(sorted(conflict)),'Q_REJECT'
    return result,accepted,tuple(sorted(conflict)),'COMMIT'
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
def advance(w,reverse=False):
    if w.cursor==len(w.tape):raise EOFError('external EOF, no tick')
    if w.tick==2**64-1:raise ValueError('tick overflow')
    rows=w.rows;t=w.tick;token=w.tape[w.cursor]
    active=tuple(j for j,r in enumerate(rows) if r[S] in (2,3));occ=tuple(j for j,r in enumerate(rows) if r[S])
    before=rows
    for j in active:rows=input_one(rows,j,token,active)
    after_input=rows
    releases=[]
    for j in occ:
        rows,kill=age_one(rows,j,t,occ);releases.extend(kill)
    after_age=rows
    gates=[]
    for j in active:
        rows,e=gate_one(rows,j,active)
        if e is not None:gates.append(e)
    pre_rel=rows
    windows=range(48 if w.profile=='compat' else 0,92,4)
    rels=tuple(r for j in active for k in windows if (r:=derive(rows,j,k,t,occ,active)) is not None)
    if reverse:rels=tuple(reversed(rels))
    cost=2048+32*C+len(active)*6144+len(occ)*512+(2048*len(active) if token!=ABSENT else 0)+C*len(windows)*256
    if cost>GRANT:raise ValueError('credit envelope')
    rows,accepted,conflict,status=compose(rows,rels,t)
    after=World(w.profile,rows,t+1,w.tape,w.cursor+1,GRANT-cost)
    fills=[(j,k,rows[j][M+k]) for j in range(C) if pre_rel[j][S]==1 and rows[j][E]==pre_rel[j][E] and rows[j][S]!=0 for k in range(92) if pre_rel[j][M+k]==3 and rows[j][M+k]!=3]
    event={'profile':w.profile,'tick':t,'token':token,'before':w.digest(),'after':after.digest(),'cost':cost,'active':active,'occupied':occ,
           'input_changes':[(j,k,b,a) for j in range(C) for k,(b,a) in enumerate(zip(before[j][M:M+48],after_input[j][M:M+48])) if a!=b],
           'age_releases':releases,'gate':gates,'pre_rel':pre_rel,'offered':[asdict(r) for r in sorted(rels,key=lambda r:(r.actor,r.address))],
           'accepted':[asdict(r) for r in accepted],'conflict':conflict,'status':status,'firstfill':fills,
           'allocation':[j for j in range(C) if pre_rel[j][S]==0 and rows[j][S]==1],
           'seal':[j for j in range(C) if pre_rel[j][S]==1 and rows[j][S]==2 and rows[j][E]==pre_rel[j][E]],
           'released':[j for j in range(C) if pre_rel[j][S]!=0 and rows[j][S]==0],
           'image':after.image()}
    return after,event
