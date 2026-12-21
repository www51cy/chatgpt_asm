"""G0A executable architecture; identical G0 physics, not a new natural candidate."""
from .state import World, E,S,P0,P1,R0,R1,PARENT,CHILD,FAULT,M,BORN, C, TTL, GRANT, ABSENT, HOLE, MAX_EPOCH, enc, valid_token, handle, free, resolve, legal, patch
from .physics import widened, input_one, age_one, gate_one
from .relations import Rel, derive, compose
from .transition import advance_state,evolve
from .observe import observe

def advance(w,reverse=False):
    after,trace=evolve(w,reverse)
    return after,observe(w,after,trace)
