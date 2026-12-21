"""Shared G0/G1 state-transition authority; no observation dependency."""
from dataclasses import dataclass
from .state import S, E, M, C, GRANT
from .physics import input_one, age_one, gate_one
from .relations import derive, _compose_derived
from .resources import work_cost, arithmetic_usage

@dataclass(frozen=True)
class Trace:
    token:int
    active:tuple
    occupied:tuple
    after_input:tuple
    releases:tuple
    gates:tuple
    pre_rel:tuple
    offered:tuple
    accepted:tuple
    conflict:tuple
    status:str
    cost:int

def physical(w):
    if w.cursor==len(w.tape):raise EOFError('external EOF, no tick')
    if w.tick==2**64-1:raise ValueError('tick overflow')
    rows=w.rows;t=w.tick;token=w.tape[w.cursor]
    active=tuple(j for j,r in enumerate(rows) if r[S] in (2,3));occ=tuple(j for j,r in enumerate(rows) if r[S])
    for j in active:rows=input_one(rows,j,token,active)
    after_input=rows
    releases=[]
    for j in occ:
        rows,kill=age_one(rows,j,t,occ);releases.extend(kill)
    gates=[]
    for j in active:
        rows,e=gate_one(rows,j,active)
        if e is not None:gates.append(tuple(e))
    return rows,token,active,occ,after_input,tuple(releases),tuple(gates)

def prepare(w,reverse=False,*,dependencies=None):
    rows,token,active,occ,after_input,releases,gates=physical(w)
    windows=range(48 if w.profile=='compat' else 0,92,4)
    if dependencies is None:
        rels=tuple(r for j in active for k in windows if (r:=derive(rows,j,k,w.tick,occ,active)) is not None)
    else:
        found=[]
        for j in active:
            for k in windows:
                audit={}
                r=derive(rows,j,k,w.tick,occ,active,audit=audit)
                dependencies.append(audit)
                if r is not None:found.append(r)
        rels=tuple(found)
    if reverse:rels=tuple(reversed(rels))
    cost=work_cost(active,occ,token,windows)
    arithmetic_usage(active,token,releases)
    return rows,token,active,occ,after_input,releases,gates,rels,cost

def evolve(w,reverse=False):
    rows,token,active,occ,after_input,releases,gates,rels,cost=prepare(w,reverse)
    pre_rel=rows
    rows,accepted,conflict,status=_compose_derived(rows,rels,w.tick)
    after=w._successor(rows,GRANT-cost)
    return after,Trace(token,active,occ,after_input,tuple(releases),tuple(gates),pre_rel,rels,accepted,conflict,status,cost)

def advance_state(w,reverse=False):
    """Boundary transition without constructing an observation/event."""
    return evolve(w,reverse)[0]

FIXED_HISTORY_COST=2*C*102
# Candidate-only abstract credit reservation. Not a D04 word-level cost proof.
FORMATION_PER_OFFER=128

def _decoded_expression(word):
    if any(v not in (0,1,2) for v in word):return None
    op,arg=3*word[0]+word[1],3*word[2]+word[3]
    if op in (0,1,4,5):return op,0
    if op==2:return op,arg%2
    if op==3:return op,arg%3
    if op==6:return op,arg
    return None

def _formation_permit(w,X,after_input,gates,r):
    j,k=r.actor,r.address
    h,b,x,i=w.history[j],w.base.rows[j],X[j],after_input[j]
    if not h[E]==b[E]==x[E]:return False
    wh,wb,wx,wi=(a[M+k:M+k+4] for a in (h,b,x,i))
    if wx in (wh,wb):return True
    code=_decoded_expression(wx)
    if code is not None and code in (_decoded_expression(wh),_decoded_expression(wb)):return True
    for actor,p,old,v in gates:
        if actor!=j or old==v:continue
        if wi==wb and wi!=wx and k<=p<k+4:return True
        if i[S]==3 and x[S]==2 and p>=48:return True
    return False

def evolve_history(w,reverse=False,*,record=True,dependencies=None,consumed_trial=False,formation_trial=False):
    """G1 physical transition using exactly the same preparation and composition."""
    b=w.base; t=b.tick
    if consumed_trial and formation_trial:raise ValueError("distinct engineering trials")
    if consumed_trial and dependencies is None:dependencies=[]
    if dependencies is None:
        X,token,active,occ,after_input,releases,gates,rels,base_cost=prepare(b,reverse)
    else:
        X,token,active,occ,after_input,releases,gates,rels,base_cost=prepare(b,reverse,dependencies=dependencies)
    if consumed_trial:
        actual={(d['actor'],d['address']):d['consumed'] for d in dependencies}
    compare_cost=sum(1+len(r.reads) for r in rels)
    if formation_trial:compare_cost+=FORMATION_PER_OFFER*len(rels)
    delta={(j,k):(h,x) for j in range(C) for k,(h,x) in enumerate(zip(w.history[j],X[j])) if h!=x}
    support=[];eligible=[]
    if base_cost+FIXED_HISTORY_COST+compare_cost>GRANT:
        cost=base_cost+FIXED_HISTORY_COST
        if cost>GRANT:raise ValueError('G1 history envelope')
        rows=X;accepted=();conflict=();status='CREDIT_REJECT'
    else:
        cost=base_cost+FIXED_HISTORY_COST+compare_cost
        for r in rels:
            reads={k for k,_ in (actual[r.actor,r.address] if consumed_trial else r.reads)}|{(r.actor,E)}
            keys=reads.intersection(delta)
            decision=bool(r.writes and keys)
            if record:
                causes=tuple((key,*delta[key]) for key in sorted(keys))
                support.append((r.actor,r.address,causes,decision))
            if decision:eligible.append(r)
        if formation_trial:
            rows,accepted,conflict,status=_compose_derived(X,eligible,t,permit=lambda r:_formation_permit(w,X,after_input,gates,r))
        else:rows,accepted,conflict,status=_compose_derived(X,eligible,t)
    after=type(w)(b._successor(rows,GRANT-cost),X)
    if not record:return (after,)
    trace=Trace(token,active,occ,after_input,releases,gates,X,rels,accepted,conflict,status,cost)
    return after,trace,base_cost,compare_cost,delta,tuple(support),tuple(eligible)
