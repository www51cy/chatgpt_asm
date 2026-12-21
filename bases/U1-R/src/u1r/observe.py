"""Observation of a completed transition; no authority to alter machine state."""
from .state import C, E, S, M

def _relation_image(r):
    # All fields of a derived Rel are immutable tuples, integers or strings.
    # Return a fresh dict without recursive deep copies of immutable leaves.
    return {'actor':r.actor,'address':r.address,'word':r.word,'kind':r.kind,
            'reads':r.reads,'writes':r.writes}

def observe(w,after,trace):
    rows=after.rows;pre_rel=trace.pre_rel
    fills=[(j,k,rows[j][M+k]) for j in range(C) if pre_rel[j][S]==1 and rows[j][E]==pre_rel[j][E] and rows[j][S]!=0 for k in range(92) if pre_rel[j][M+k]==3 and rows[j][M+k]!=3]
    return {'profile':w.profile,'tick':w.tick,'token':trace.token,'before':w.digest(),'after':after.digest(),'cost':trace.cost,'active':trace.active,'occupied':trace.occupied,
           'input_changes':[(j,k,b,a) for j in range(C) for k,(b,a) in enumerate(zip(w.rows[j][M:M+48],trace.after_input[j][M:M+48])) if a!=b],
           'age_releases':list(trace.releases),'gate':[list(e) for e in trace.gates],'pre_rel':pre_rel,'offered':[_relation_image(r) for r in sorted(trace.offered,key=lambda r:(r.actor,r.address))],
           'accepted':[_relation_image(r) for r in trace.accepted],'conflict':trace.conflict,'status':trace.status,'firstfill':fills,
           'allocation':[j for j in range(C) if pre_rel[j][S]==0 and rows[j][S]==1],
           'seal':[j for j in range(C) if pre_rel[j][S]==1 and rows[j][S]==2 and rows[j][E]==pre_rel[j][E]],
           'released':[j for j in range(C) if pre_rel[j][S]!=0 and rows[j][S]==0],
           'image':after.image()}


from . import state as st
from .transition import FIXED_HISTORY_COST

def observe_history(w,after,trace,*,compact=False):
    physical,base_cost,compare_cost,delta,support,eligible=trace
    b=w.base;t=b.tick; rows=after.base.rows;X=physical.pre_rel
    token,active,occ,after_input=physical.token,physical.active,physical.occupied,physical.after_input
    releases,gates,rels,accepted,conflict,status,cost=list(physical.releases),[list(e) for e in physical.gates],physical.offered,physical.accepted,physical.conflict,physical.status,physical.cost
    fills=[(j,k,rows[j][st.M+k]) for j in range(st.C) if X[j][st.S]==1 and rows[j][st.E]==X[j][st.E] and rows[j][st.S]!=0 for k in range(92) if X[j][st.M+k]==3 and rows[j][st.M+k]!=3]
    changed=[((j,k),x,y) for j in range(st.C) for k,(x,y) in enumerate(zip(X[j],rows[j])) if x!=y]
    ledger={'profile':b.profile,'tick':t,'token':token,'before':None if compact else w.digest(),'after':None if compact else after.digest(),'cost':cost,'base_cost':base_cost,'history_fixed_cost':FIXED_HISTORY_COST,'compare_cost':compare_cost,
        'active':active,'occupied':occ,'history':w.history,'pre_rel':X,'delta':[(k,*v) for k,v in sorted(delta.items())],
        'input_changes':[(j,k,x,y) for j in range(st.C) for k,(x,y) in enumerate(zip(b.rows[j][st.M:st.M+48],after_input[j][st.M:st.M+48])) if x!=y],
        'age_releases':releases,'gate':gates,'offered':[_relation_image(r) for r in sorted(rels,key=lambda r:(r.actor,r.address))],
        'activation':sorted(support),'activated':[_relation_image(r) for r in sorted(eligible,key=lambda r:(r.actor,r.address))],
        'accepted':[_relation_image(r) for r in accepted],'conflict':conflict,'status':status,'firstfill':fills,'relation_changes':changed,
        'allocation':[j for j in range(st.C) if X[j][st.S]==0 and rows[j][st.S]==1],
        'seal':[j for j in range(st.C) if X[j][st.S]==1 and rows[j][st.S]==2 and rows[j][st.E]==X[j][st.E]],
        'released':[j for j in range(st.C) if X[j][st.S]!=0 and rows[j][st.S]==0],'image':None if compact else after.image()}
    return ledger
