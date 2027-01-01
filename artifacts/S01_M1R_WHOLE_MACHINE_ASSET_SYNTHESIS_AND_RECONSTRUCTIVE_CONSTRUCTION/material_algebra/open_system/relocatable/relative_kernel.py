"""Open bounded reference machine: ordinary trits, inherited input/gate ROM,
material-driven arithmetic and lifecycle. Not the frozen natural U1 machine.
"""
from dataclasses import dataclass, asdict
from pathlib import Path
import hashlib,json,sys
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[4]
sys.path.insert(0,str(ROOT/'bases/U1-R/src'))
from u1r.physics import widened,sha48,PROGRAM,SHA_OPS
sys.path.insert(0,str(HERE.parent.parent))
from material_kernel import encode,decode,HOLE

ABSENT=0x110000
MAX_TICK=2**64-1
MAX_EPOCH=2**32-1
FREE,PENDING,LIVE,HALTED=range(4)

@dataclass(frozen=True)
class Config:
    width:int=5
    fields:int=40
    slots:int=3
    ttl:int=40000
    credit:int=53248
    def __post_init__(self):
        if any(type(v) is not int for v in asdict(self).values()):raise ValueError('config')
        if not(1<=self.width<=8 and self.fields>=5 and self.fields%5==0 and
               self.fields*self.width>=48 and 1<=self.slots<=243 and
               self.slots*self.fields<=3**self.width and 1<=self.ttl<=MAX_TICK and 0<=self.credit<=2**32-1):
            raise ValueError('config bounds')
    @property
    def n(self):return self.width*self.fields
    @property
    def total(self):return self.fields*self.slots

@dataclass(frozen=True)
class Body:
    status:int
    epoch:int
    born:int
    parent:tuple|None
    trits:tuple

@dataclass(frozen=True)
class State:
    tick:int
    cursor:int
    bodies:tuple

def empty(c,e=0):return Body(FREE,e,0,None,(HOLE,)*c.n)
def fields(c,b):return tuple(decode(b.trits[i:i+c.width]) for i in range(0,c.n,c.width))
def patch_field(c,b,k,v):
    x=list(b.trits);i=k*c.width;x[i:i+c.width]=encode(v,c.width)
    return Body(b.status,b.epoch,b.born,b.parent,tuple(x))
def replace_body(b,**kw):return Body(**(vars(b)|kw))
def legal(c,s):
    if type(s.tick) is not int or type(s.cursor) is not int or not 0<=s.cursor<=s.tick<MAX_TICK or len(s.bodies)!=c.slots:return False
    for j,b in enumerate(s.bodies):
        if b.status not in range(4) or type(b.status)is not int or type(b.epoch)is not int or not 0<=b.epoch<=MAX_EPOCH or type(b.born)is not int or not 0<=b.born<=s.tick:return False
        if len(b.trits)!=c.n or any(type(x)is not int or x not in (0,1,2,3) for x in b.trits):return False
        if b.status==FREE:
            if b!=empty(c,b.epoch):return False
        elif b.epoch==0:return False
        if b.status in (LIVE,HALTED) and HOLE in b.trits:return False
        if b.parent is not None:
            k,e=b.parent
            if not (type(k)is int and type(e)is int and 0<=k<c.slots and k!=j and 1<=e<=s.bodies[k].epoch):return False
        if b.status==PENDING:
            if b.parent is None:return False
            k,e=b.parent
            if s.bodies[k].epoch!=e or s.bodies[k].status not in (LIVE,HALTED):return False
    pending=[b.parent for b in s.bodies if b.status==PENDING]
    return len(set(pending))==len(pending)
def state_image(s):return asdict(s)
def canon(x):return json.dumps(x,sort_keys=True,separators=(',',':'))
def checkpoint(c,s):
    if not legal(c,s):raise ValueError('state')
    x={'config':asdict(c),'state':state_image(s)}
    return canon({'payload':x,'sha256':hashlib.sha256(canon(x).encode()).hexdigest()})
def restore(raw):
    doc=json.loads(raw);x=doc['payload']
    if doc['sha256']!=hashlib.sha256(canon(x).encode()).hexdigest():raise ValueError('digest')
    c=Config(**x['config']);z=x['state']
    b=tuple(Body(v['status'],v['epoch'],v['born'],tuple(v['parent']) if v['parent'] is not None else None,tuple(v['trits'])) for v in z['bodies'])
    s=State(z['tick'],z['cursor'],b)
    if not legal(c,s) or checkpoint(c,s)!=raw:raise ValueError('illegal checkpoint')
    return c,s

def signature(c,trits,actor=0):
    f=tuple(decode(trits[i:i+c.width]) for i in range(0,c.n,c.width))
    def word(q):
        if None in q:return None
        raw,a,b,m,d=q;start=3**c.width-8
        if c.width>=3 and raw>=start:
            op=raw-start
            if op==7:return (7,0,0,0,0)
            rel=lambda v:(actor*c.fields+v)%c.total
            if op==6:return (6,rel(a),b,m%2,rel(d))
            return (op,rel(a),rel(b),rel(m),rel(d))
        return (raw%6,)+tuple(v%c.total for v in q[1:])
    return tuple(word(f[i:i+5]) for i in range(0,c.fields,5))

def address(c,k):return divmod(k,c.fields)
def allowed(c,bodies,actor,d):
    j,_=address(c,d);b=bodies[j]
    return b.status in (LIVE,HALTED) or b.status==PENDING and b.parent==(actor,bodies[actor].epoch)

def relations(c,bodies,engineering_arithmetic=False):
    # No reads from proposed state. Optional phase regression restricts the
    # law to prior complete fields/valid old op/address and is never used by advance.
    X=tuple(v for b in bodies for v in fields(c,b));offers=[];rejected=[];cost=0
    for j,b in enumerate(bodies):
        if b.status!=LIVE:continue
        cost+=c.n
        for wi,word in enumerate(signature(c,b.trits,j)):
            i=wi*5
            raw=X[j*c.fields+i:j*c.fields+i+5]
            if word is None:rejected.append([j,i,'hole']);continue
            op,a,v,m,d=word
            if engineering_arithmetic and (raw[0] not in (0,1,2) or any(k>=c.total for k in raw[1:])):
                rejected.append([j,i,'old_domain']);continue
            target,_=address(c,d)
            rec={'actor':j,'window':i,'raw':list(raw),'word':list(word)}
            if op==7:
                cost+=1;rejected.append([j,i,'identity']);continue
            if op==6:
                cost+=8
                if not 1<=v<=c.fields:
                    rejected.append([j,i,'span_length']);continue
                # Finite range over the same address ring. Each eligible
                # field is an ordinary proposal, never a special clone.
                for k in range(v):
                    src=(a+k)%c.total;dst=(d+k)%c.total
                    cost+=3*c.width+4
                    if X[src] is None or not allowed(c,bodies,j,src) or not allowed(c,bodies,j,dst):
                        rejected.append([j,i,'span_access',k]);continue
                    if m and X[dst] is not None:
                        rejected.append([j,i,'span_filled',k]);continue
                    offers.append(rec|dict(kind='WRITE',reads=[[src,X[src]]],target=dst,value=X[src],span_index=k))
                continue
            if op<=2:
                args=[a,m] if op==0 else [a,v,m];cost+=c.width*len(args)
                if any(X[k] is None or not allowed(c,bodies,j,k) for k in args) or not allowed(c,bodies,j,d):
                    rejected.append([j,i,'access_or_hole']);continue
                mod=X[m] or 3**c.width
                if engineering_arithmetic and not X[m]:rejected.append([j,i,'zero_mod']);continue
                val=(X[a] if op==0 else X[a]+X[v] if op==1 else X[a]-X[v])%mod
                cost+=4*c.width+2
                rec.update(kind='WRITE',reads=[[k,X[k]] for k in args],target=d,value=val)
            else:
                cost+=16
                t=bodies[target]
                if op==3 and t.status==FREE and t.epoch<MAX_EPOCH and not any(q.status==PENDING and q.parent==(j,b.epoch) for q in bodies):
                    rec.update(kind='ALLOC',target=target)
                elif op==4 and t.status==PENDING and t.parent==(j,b.epoch) and HOLE not in t.trits:
                    rec.update(kind='SEAL',target=target)
                elif op==5:
                    rec.update(kind='HALT',target=j)
                else:rejected.append([j,i,'lifecycle_guard']);continue
            offers.append(rec)
    return offers,rejected,cost

def commit(c,bodies,offers,tick):
    # Per-field conflicts reject all competing values; independent targets
    # proceed. Same-owner multi-allocation conflicts reject all of its targets.
    groups={}
    for e in offers:groups.setdefault((e['kind']=='WRITE',e['target']),[]).append(e)
    bad=set();alloc={}
    for k,es in groups.items():
        sig={(e['kind'],e.get('value') if k[0] else e['actor']) for e in es}
        if len(sig)>1:bad.add(k)
        for e in es:
            if e['kind']=='ALLOC':alloc.setdefault(e['actor'],set()).add(k)
    for ks in alloc.values():
        if len(ks)>1:bad.update(ks)
    accepted=[];arr=list(bodies)
    # Physical writes and lifecycle use snapshot decisions. Every target is
    # processed in canonical order; write and seal of full child are compatible.
    for k,es in sorted(groups.items(),key=lambda kv:(not kv[0][0],kv[0][1])):
        if k in bad:continue
        accepted.extend(es);e=es[0]
        if e['kind']=='WRITE':
            j,f=address(c,e['target']);arr[j]=patch_field(c,arr[j],f,e['value'])
        elif e['kind']=='ALLOC':
            j=e['target'];a=e['actor']
            arr[j]=Body(PENDING,bodies[j].epoch+1,tick,(a,bodies[a].epoch),(HOLE,)*c.n)
        elif e['kind']=='SEAL':arr[e['target']]=replace_body(arr[e['target']],status=LIVE,born=tick)
        else:arr[e['target']]=replace_body(arr[e['target']],status=HALTED)
    # An already halted body can recover if an actual externally supplied
    # material write changes its decoded word. No revival in its HALT tick.
    for j,b in enumerate(bodies):
        if b.status==HALTED and arr[j].status==HALTED and signature(c,b.trits,j)!=signature(c,arr[j].trits,j):
            arr[j]=replace_body(arr[j],status=LIVE)
    return tuple(arr),accepted,sorted(bad),len(groups)*c.width

def advance(c,s,token):
    if not legal(c,s):raise ValueError('illegal preimage')
    if token is None:raise EOFError('EOF is not ABSENT')
    if type(token)is not int or not(token==ABSENT or 0<=token<=0x10ffff and not 0xd800<=token<=0xdfff):raise ValueError('invalid Unicode scalar')
    if s.tick+1>=MAX_TICK:raise OverflowError('finite tick')
    t=s.tick;arr=list(s.bodies);input_changes=[];gate_changes=[];releases=[];revivals=[]
    cost=2048+32*c.slots+512*sum(b.status!=FREE for b in arr)
    # Same inherited widened ROM, spanning ordinary material on rotating origin.
    for j,b in enumerate(arr):
        if b.status not in (LIVE,HALTED) or token==ABSENT:continue
        anchor=t%c.n;ids=[(anchor+k)%c.n for k in range(48)]
        q=list(b.trits);z=widened([q[k] for k in ids],token);cost+=2048
        for k,v in zip(ids,z):
            if q[k]!=v:input_changes.append([j,k,q[k],v]);q[k]=v
        arr[j]=replace_body(b,trits=tuple(q))
    # Preserve parent expiry rule; a born child survives parent release.
    kill={j for j,b in enumerate(arr) if b.status!=FREE and t-b.born>=c.ttl}
    kill.update(j for j,b in enumerate(arr) if b.status==PENDING and b.parent[0] in kill)
    for j in sorted(kill):releases.append([j,arr[j].epoch]);arr[j]=empty(c,arr[j].epoch)
    for j,b in enumerate(arr):
        if b.status not in (LIVE,HALTED):continue
        anchor=t%c.n;ids=[(anchor+k)%c.n for k in range(48)]
        q=list(b.trits);_,(trigger,k,v)=sha48([q[i] for i in ids]);cost+=6144
        d=(anchor+k)%c.n
        if trigger==0:
            gate_changes.append([j,d,q[d],v]);q[d]=v
        b=replace_body(b,trits=tuple(q))
        if b.status==HALTED and signature(c,s.bodies[j].trits,j)!=signature(c,b.trits,j):
            b=replace_body(b,status=LIVE);revivals.append(j)
        arr[j]=b
    pre=tuple(arr);offers,rejected,work=relations(c,pre)
    final,accepted,conflicts,commit_cost=commit(c,pre,offers,t)
    cost+=work+commit_cost
    nxt=State(t+1,s.cursor+1,final)
    if cost>c.credit:return s,dict(status='CREDIT_NO_TICK',cost=cost,token=token)
    if not legal(c,nxt):raise AssertionError('Q closure')
    ev=dict(status='COMMIT',token=token,cost=cost,input_changes=input_changes,gate_changes=gate_changes,
            releases=releases,revivals=revivals,pre_rel=[asdict(b) for b in pre],offers=offers,
            accepted=accepted,rejected=rejected,conflicts=conflicts)
    return nxt,ev
