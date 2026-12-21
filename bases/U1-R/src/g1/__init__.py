"""G1 finite material-history differential activation. Inherit G0A physical primitives."""
from dataclasses import dataclass,asdict
from hashlib import sha256
import json
from g0a import state as st, physics as ph, relations as re, resources as rs

FIXED_HISTORY_COST=2*st.C*102

@dataclass(frozen=True)
class World:
    base:st.World
    history:tuple

    def __post_init__(self):
        if (not isinstance(self.base,st.World) or type(self.base.rows) is not tuple or any(type(r) is not tuple for r in self.base.rows)
            or type(self.base.tape) is not tuple or type(self.history) is not tuple
            or any(type(r) is not tuple for r in self.history) or not st.legal(self.history,self.base.tick)):
            raise ValueError('illegal G1 history domain')

    @classmethod
    def from_base(cls,base):
        return cls(base,base.rows)

    def image(self):
        return {'schema':'U1-R-G1/v1','base':self.base.image(),'history':self.history}

    def digest(self):return sha256(st.enc(self.image())).hexdigest()
    def checkpoint(self):return st.enc({'image':self.image(),'sha256':self.digest()})

    @classmethod
    def restore(cls,data):
        x=json.loads(data);img=x['image']
        if x['sha256']!=sha256(st.enc(img)).hexdigest() or img['schema']!='U1-R-G1/v1' or set(img)!=set(('schema','base','history')):
            raise ValueError('G1 checkpoint identity')
        s=img['base']
        base=st.World.restore(st.enc({'image':s,'sha256':sha256(st.enc(s)).hexdigest()}))
        return cls(base,tuple(map(tuple,img['history'])))

def physical(w):
    b=w.base; t=b.tick
    if b.cursor==len(b.tape):raise EOFError('external EOF, no tick')
    if t==2**64-1:raise ValueError('tick overflow')
    rows=b.rows;token=b.tape[b.cursor]
    active=tuple(j for j,r in enumerate(rows) if r[st.S] in (2,3))
    occ=tuple(j for j,r in enumerate(rows) if r[st.S])
    for j in active:rows=ph.input_one(rows,j,token,active)
    after_input=rows; releases=[];gates=[]
    for j in occ:
        rows,kill=ph.age_one(rows,j,t,occ);releases.extend(kill)
    for j in active:
        rows,e=ph.gate_one(rows,j,active)
        if e is not None:gates.append(e)
    return rows,token,active,occ,after_input,releases,gates

def transition(w,reverse=False):
    b=w.base; t=b.tick
    X,token,active,occ,after_input,releases,gates=physical(w)
    windows=range(48 if b.profile=='compat' else 0,92,4)
    rels=tuple(r for j in active for k in windows if (r:=re.derive(X,j,k,t,occ,active)) is not None)
    if reverse:rels=tuple(reversed(rels))
    base_cost=rs.work_cost(active,occ,token,windows)
    compare_cost=sum(1+len(r.reads) for r in rels)
    delta={(j,k):(h,x) for j in range(st.C) for k,(h,x) in enumerate(zip(w.history[j],X[j])) if h!=x}
    support=[];eligible=[]
    if base_cost+FIXED_HISTORY_COST+compare_cost>st.GRANT:
        cost=base_cost+FIXED_HISTORY_COST
        if cost>st.GRANT:raise ValueError('G1 history envelope')
        rows=X;accepted=();conflict=();status='CREDIT_REJECT'
    else:
        cost=base_cost+FIXED_HISTORY_COST+compare_cost
        for r in rels:
            reads={k for k,_ in r.reads}|{(r.actor,st.E)}
            causes=tuple((key,*delta[key]) for key in sorted(reads.intersection(delta)))
            decision=bool(r.writes and causes)
            support.append((r.actor,r.address,causes,decision))
            if decision:eligible.append(r)
        rows,accepted,conflict,status=re.compose(X,eligible,t)
    after=World(st.World(b.profile,rows,t+1,b.tape,b.cursor+1,st.GRANT-cost),X)
    fills=[(j,k,rows[j][st.M+k]) for j in range(st.C) if X[j][st.S]==1 and rows[j][st.E]==X[j][st.E] and rows[j][st.S]!=0 for k in range(92) if X[j][st.M+k]==3 and rows[j][st.M+k]!=3]
    changed=[((j,k),x,y) for j in range(st.C) for k,(x,y) in enumerate(zip(X[j],rows[j])) if x!=y]
    ledger={'profile':b.profile,'tick':t,'token':token,'before':w.digest(),'after':after.digest(),'cost':cost,'base_cost':base_cost,'history_fixed_cost':FIXED_HISTORY_COST,'compare_cost':compare_cost,
        'active':active,'occupied':occ,'history':w.history,'pre_rel':X,'delta':[(k,*v) for k,v in sorted(delta.items())],
        'input_changes':[(j,k,x,y) for j in range(st.C) for k,(x,y) in enumerate(zip(b.rows[j][st.M:st.M+48],after_input[j][st.M:st.M+48])) if x!=y],
        'age_releases':releases,'gate':gates,'offered':[asdict(r) for r in sorted(rels,key=lambda r:(r.actor,r.address))],
        'activation':sorted(support),'activated':[asdict(r) for r in sorted(eligible,key=lambda r:(r.actor,r.address))],
        'accepted':[asdict(r) for r in accepted],'conflict':conflict,'status':status,'firstfill':fills,'relation_changes':changed,
        'allocation':[j for j in range(st.C) if X[j][st.S]==0 and rows[j][st.S]==1],
        'seal':[j for j in range(st.C) if X[j][st.S]==1 and rows[j][st.S]==2 and rows[j][st.E]==X[j][st.E]],
        'released':[j for j in range(st.C) if X[j][st.S]!=0 and rows[j][st.S]==0],'image':after.image()}
    return after,ledger
