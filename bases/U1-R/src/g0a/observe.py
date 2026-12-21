"""Observation of a completed transition; no authority to alter machine state."""
from dataclasses import asdict
from .state import C, E, S, M, BORN

def observe(w,after,trace):
    rows=after.rows;pre_rel=trace.pre_rel
    fills=[(j,k,rows[j][M+k]) for j in range(C) if pre_rel[j][S]==1 and rows[j][E]==pre_rel[j][E] and rows[j][S]!=0 for k in range(92) if pre_rel[j][M+k]==3 and rows[j][M+k]!=3]
    return {'profile':w.profile,'tick':w.tick,'token':trace.token,'before':w.digest(),'after':after.digest(),'cost':trace.cost,'active':trace.active,'occupied':trace.occupied,
           'input_changes':[(j,k,b,a) for j in range(C) for k,(b,a) in enumerate(zip(w.rows[j][M:M+48],trace.after_input[j][M:M+48])) if a!=b],
           'age_releases':list(trace.releases),'gate':[list(e) for e in trace.gates],'pre_rel':pre_rel,'offered':[asdict(r) for r in sorted(trace.offered,key=lambda r:(r.actor,r.address))],
           'accepted':[asdict(r) for r in trace.accepted],'conflict':trace.conflict,'status':trace.status,'firstfill':fills,
           'allocation':[j for j in range(C) if pre_rel[j][S]==0 and rows[j][S]==1],
           'seal':[j for j in range(C) if pre_rel[j][S]==1 and rows[j][S]==2 and rows[j][E]==pre_rel[j][E]],
           'released':[j for j in range(C) if pre_rel[j][S]!=0 and rows[j][S]==0],
           'image':after.image()}
