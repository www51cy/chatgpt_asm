"""Transient G0 material relations and atomic snapshot composition. No persistent relation network."""
from dataclasses import dataclass
from collections import defaultdict
from .state import C, E, S, P0, R0, PARENT, CHILD, FAULT, M, BORN, MAX_EPOCH, handle, free, patch, legal, field_key

@dataclass(frozen=True)
class Rel:
    actor:int
    address:int
    word:tuple
    kind:str
    reads:tuple
    writes:tuple

def derive(rows,j,k,t,occupied,active,*,audit=None):
    if type(j) is not int or not 0<=j<C or type(k) is not int or k not in range(0,92,4):raise ValueError("invalid actor or material window")
    reads={};w={};consumed={} if audit is not None else None;guards=[] if audit is not None else None
    def get(a,b):
        v=rows[a][b];reads[a,b]=v
        if audit is not None:consumed[a,b]=v
        return v
    def guard(name,key,value):
        if audit is not None:guards.append((name,key,value))
        return value
    def done(r,reason):
        if audit is not None:
            audit.update(actor=j,address=k,reason=reason,consumed=tuple(sorted(consumed.items())),
                         old_only=tuple(sorted((key,v) for key,v in reads.items() if key not in consumed)),
                         guards=tuple(guards),writes=tuple(sorted(w.items())))
        return r
    if not guard('active',j,j in active):return done(None,'inactive')
    if get(j,S)!=2:return done(None,'not-live')
    def put(a,b,v):w[a,b]=v
    def cell(a,b):return get(a,M+b)
    def addr(a,begin,mod):return sum(cell(a,begin+i)*3**i for i in range(5))%mod
    def child():
        h=get(j,CHILD);i=(h>>1)&255
        return i if h&1 and i<C and get(i,E)==h>>9 and get(i,S)!=0 else None
    get(j,S)
    word=tuple(cell(j,i) for i in range(k,k+4))
    if 3 in word:return done(None,"hole-word")
    op=3*word[0]+word[1];arg=3*word[2]+word[3]
    if op in (1,2):
        i=j;p=get(j,P0);reg=R0
        if op==2 and arg%2==0:
            i=child()
            if i is None:return done(None,"child-unavailable")
        status=get(i,S)
        if status<2:
            if not (op==2 and arg%2==0 and status==1 and get(i,PARENT)==handle(j,get(j,E))):return done(None,"target-guard")
        old=cell(i,p)
        if op==1:kind='READ';put(j,reg,old)
        else:
            kind='WRITE';v=get(j,reg)
            if v==3:return done(None,"hole-supply")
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
                if s!=1 or get(i,PARENT)!=handle(j,get(j,E)) or any(cell(i,b)==3 for b in range(92)):return done(None,"seal-guard")
                put(i,S,2);put(i,BORN,guard("tick",0,t))
        elif s!=1:
            for n in range(C):
                if guard("occupied",n,n in occupied) or get(n,S)!=0 or get(n,E)==MAX_EPOCH:continue
                e=get(n,E)+1
                new=list(free(e));new[S]=1;new[PARENT]=handle(j,get(j,E));new[BORN]=guard("tick",0,t)
                for b,v in enumerate(new):put(n,b,v)
                put(j,CHILD,handle(n,e));break
    else:return done(None,"unsupported-control") # BRANCH/JUMP require replacement, never silently emulate PC
    for a,b in w:
        if (a,b) not in reads:reads[a,b]=rows[a][b]
    return done(Rel(j,k,word,kind,tuple(sorted(reads.items())),tuple(sorted(w.items()))),"offered" if w else "empty-write")

def _exact_relation(r):
    # Python equality allows bool/float aliases for integers. Source identity
    # requires the exact immutable schema before equality or hashing.
    if (type(r) is not Rel or type(r.actor) is not int or
        type(r.address) is not int or type(r.kind) is not str or
        type(r.word) is not tuple or len(r.word)!=4 or
        any(type(v) is not int or v not in (0,1,2) for v in r.word)):
        return False
    return all(type(items) is tuple and all(
        type(item) is tuple and len(item)==2 and field_key(item[0]) and
        type(item[1]) is int for item in items) for items in (r.reads,r.writes))

def compose(rows,rels,t,*,base=None):
    """External low-level comparison; not a current-world submission API."""
    from .state import World
    from .transition import prepare
    if type(base) is not World or type(t) is not int or t!=base.tick:raise ValueError('authenticated preparation required')
    snapshot,*_,offered,_cost=prepare(base)
    if not legal(rows,t) or rows!=snapshot:raise ValueError('invalid preparation snapshot')
    try:rels=tuple(rels)
    except TypeError as e:raise ValueError('invalid relation collection') from e
    allowed=set(offered);seen=set()
    for r in rels:
        if not _exact_relation(r) or r not in allowed or r in seen:raise ValueError('unproven relation')
        seen.add(r)
    return _compose_derived(snapshot,rels,t)

def _compose_derived(rows,rels,t,*,permit=None):
    rels=tuple(sorted(rels,key=lambda r:(r.actor,r.address)))
    values=defaultdict(set)
    for r in rels:
        for k,v in r.reads:
            if not field_key(k) or type(v) is not int or rows[k[0]][k[1]]!=v:raise ValueError('invalid or stale relation read')
        for k,v in r.writes:
            if not field_key(k) or type(v) is not int:raise ValueError('invalid relation write')
            values[k].add(v)
    conflict={k for k,v in values.items() if len(v)>1}
    accepted=tuple(r for r in rels if not any(k in conflict for k,v in r.writes) and (permit is None or permit(r)))
    union={}
    for r in accepted:
        for k,v in r.writes:
            if k in union and union[k]!=v:raise ValueError('incompatible accepted writes')
            union[k]=v
    result=patch(rows,union)
    if not legal(result,t):return rows,(),tuple(sorted(conflict)),'Q_REJECT'
    return result,accepted,tuple(sorted(conflict)),'COMMIT'
