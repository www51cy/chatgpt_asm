"""U1-R R0: finite, unfrozen material-derived data relation kernel.

Not a full machine. No PC, no scheduler queue, no host-supplied relation edges.
The inherited 92-cell layout is an engineering compatibility projection.
Lifecycle, control words, INPUT/GATE and physical micro-cost are not implemented.
"""
from dataclasses import dataclass
from hashlib import sha256
import json

# Exact data-word decoding from pinned D04_ARCHITECTURE_CONTRACT / composition.
READ = ("s00",)
WRITE = ("c00","s00")
FIELDS = ("epoch","status","p0","p1","r0","r1","parent","child","fault")
HOLE = 3

@dataclass(frozen=True)
class State:
    rows: tuple  # three slots; each row FIELDS then 92 ternary/HOLE cells
    credit: int
    revision: int = 0

    def __post_init__(self):
        if type(self.credit) is not int or self.credit < 0 or self.revision < 0:
            raise ValueError("invalid budget/revision")
        if not 1 <= len(self.rows) <= 3:
            raise ValueError("R0 capacity")
        for r in self.rows:
            if len(r) != 101 or not all(type(v) is int for v in r):
                raise ValueError("invalid row")
            if not (0 <= r[0] < 2**32 and 0 <= r[1] <= 3 and
                    all(0 <= v < 92 for v in r[2:4]) and
                    all(0 <= v <= 3 for v in r[4:6]) and
                    all(0 <= v < 2**41 for v in r[6:8]) and r[8] in (0,1)
                    and all(0 <= v <= 3 for v in r[9:])):
                raise ValueError("out of domain")

    def get(self, k):
        a,b = k
        return self.rows[a][b]

    def digest(self):
        return sha256(json.dumps((self.rows,self.credit,self.revision),
                         separators=(",",":")).encode()).hexdigest()

@dataclass(frozen=True)
class Relation:
    actor: int
    location: int  # material address, not instruction pointer
    word: tuple
    kind: str
    reads: tuple
    writes: tuple
    origin: str
    evidence: tuple = ()

    @property
    def cost(self):
        # abstract units only, not the D04 physical work-credit scale
        return 1 + len(self.reads) + len(self.writes)

    @property
    def read_keys(self): return frozenset(k for k,_ in self.reads)
    @property
    def write_keys(self): return frozenset(k for k,_ in self.writes)

def derive(s, actor, location):
    """Derive a possible data transformation from current material and binding.
    Return None on unsupported word or failed prerequisite; never invent input.
    """
    if not 0 <= actor < len(s.rows) or location not in range(48,92,4):
        raise ValueError("bad material location")
    reads, writes = {}, {}
    def get(a,b):
        k=(a,b); v=s.get(k); reads[k]=v; return v
    def field(a,k): return get(a,FIELDS.index(k))
    def cell(a,k): return get(a,9+k)
    def put(a,b,v): writes[a,b]=v
    def pf(a,k,v): put(a,FIELDS.index(k),v)
    def addr(a,begin,mod):
        n=0
        for i in reversed(range(begin,begin+5)): n=n*3+cell(a,i)
        return n%mod
    if field(actor,"status") != 2: return None
    word=tuple(cell(actor,i) for i in range(location,location+4))
    if HOLE in word: return None
    op=3*word[0]+word[1]; arg=3*word[2]+word[3]
    evidence=()
    if op in (1,2):
        if op==1: arg=0; route=READ[arg]
        else: arg%=2; route=WRITE[arg]
        mode,p,r=route
        j=actor; p=field(actor,"p"+p); reg="r"+r
        if mode=="c":
            h=field(actor,"child"); j=(h>>1)&255
            if not h&1 or j>=len(s.rows) or field(j,"epoch")!=h>>9:
                return None
        elif mode=="p": j=addr(actor,14,len(s.rows))
        status=field(j,"status")
        if status<2:
            if not (op==2 and mode=="c" and status==1): return None
            owner=(field(actor,"epoch")<<9)|(actor<<1)|1
            if field(j,"parent")!=owner: return None
        old=cell(j,p)
        if op==1:
            kind="READ"; pf(actor,reg,old); val=old
        else:
            kind="WRITE"; val=field(actor,reg)
            if val==HOLE: return None
            put(j,9+p,val)
            if status==3 and p>=48 and old!=val:
                pf(j,"status",2);pf(j,"fault",0)
        evidence=(j,p,reg,old,val)
    elif op==3:
        # The frozen normalization uses [0,2,3][arg mod 3].
        arg=(0,2,3)[arg%3]
        kind=("NEXT0" if arg==0 else "SET0" if arg==2 else "ZERO0")
        v=((field(actor,"p0")+1)%92 if arg==0 else addr(actor,0,92) if arg==2 else 0)
        pf(actor,"p0",v)
    elif op==6:
        kind="LOAD"; p=field(actor,"p0") if arg==8 else arg
        v=cell(actor,p);pf(actor,"r0",v);evidence=(actor,p,"r0",v,v)
    else:
        return None  # lifecycle/control not silently reinterpreted
    # Observe old destination too, so both no-op and changed effects are explicit.
    for k in writes:
        if k not in reads: reads[k]=s.get(k)
    return Relation(actor,location,word,kind,tuple(sorted(reads.items())),
                    tuple(sorted(writes.items())),s.digest(),evidence)

def discover(s):
    """No PC: scan every material word in the bounded resident projection."""
    return tuple(r for a in range(len(s.rows)) for k in range(48,92,4)
                 if (r:=derive(s,a,k)) is not None)

def conflict(a,b):
    return bool((a.write_keys & (b.read_keys|b.write_keys)) or
                (b.write_keys & (a.read_keys|a.write_keys)))

def execute(s, relations):
    """Commit a compatible, rediscovered batch atomically; reject stale or forged edges.
    A singleton selection is an explicit engineering intervention, not autonomous scheduling.
    """
    rs=tuple(relations)
    if not rs: raise ValueError("empty batch")
    if len({(r.actor,r.location) for r in rs})!=len(rs): raise ValueError("duplicate")
    for i,r in enumerate(rs):
        if r.origin!=s.digest() or derive(s,r.actor,r.location)!=r:
            raise ValueError("stale or forged relation")
        if any(conflict(r,q) for q in rs[:i]): raise ValueError("conflict")
    cost=sum(r.cost for r in rs)
    if cost>s.credit: raise ValueError("insufficient credit")
    rows=[list(r) for r in s.rows]
    for r in rs:
        for (a,b),v in r.writes: rows[a][b]=v
    return State(tuple(map(tuple,rows)),s.credit-cost,s.revision+1)

def isolated_round(s):
    """Conservative PC-free batch: charge bounded scan, commit only isolated relations.
    Conflicting relations are reported, not prioritized by address or desired output.
    This policy can deadlock; not a natural-run scheduler.
    """
    scan=len(s.rows)*11
    if s.credit<scan: raise ValueError("insufficient scan credit")
    offered=discover(s)
    chosen=tuple(r for r in offered if not any(conflict(r,q) for q in offered if q!=r))
    if not chosen or sum(r.cost for r in chosen)+scan>s.credit:
        return State(s.rows,s.credit-scan,s.revision+1),offered,()
    t=execute(s,chosen)
    return State(t.rows,t.credit-scan,t.revision),offered,chosen
