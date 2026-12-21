"""G0 abstract per-tick envelope, NOT full physical cost/stock refinement."""
from .state import C, GRANT, ABSENT

def work_cost(active, occupied, token, windows):
    cost=2048+32*C+len(active)*6144+len(occupied)*512+(2048*len(active) if token!=ABSENT else 0)+C*len(windows)*256
    if cost>GRANT:raise ValueError('credit envelope')
    return cost
