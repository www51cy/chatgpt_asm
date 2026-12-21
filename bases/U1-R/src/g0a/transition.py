"""Sole G0A state-transition authority; no observation dependency."""
from dataclasses import dataclass
from .state import World, S, GRANT
from .physics import input_one, age_one, gate_one
from .relations import derive, compose
from .resources import work_cost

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

def evolve(w,reverse=False):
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
    pre_rel=rows
    windows=range(48 if w.profile=='compat' else 0,92,4)
    rels=tuple(r for j in active for k in windows if (r:=derive(rows,j,k,t,occ,active)) is not None)
    if reverse:rels=tuple(reversed(rels))
    cost=work_cost(active,occ,token,windows)
    rows,accepted,conflict,status=compose(rows,rels,t)
    after=World(w.profile,rows,t+1,w.tape,w.cursor+1,GRANT-cost)
    return after,Trace(token,active,occ,after_input,tuple(releases),tuple(gates),pre_rel,rels,accepted,conflict,status,cost)

def advance_state(w,reverse=False):
    """Boundary transition without constructing an observation/event."""
    return evolve(w,reverse)[0]
