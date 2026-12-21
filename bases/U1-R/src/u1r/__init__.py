"""Single current U1-R machine. G0/G0A/G1 are historical regression interfaces."""
from .state import HistoryWorld as World, World as BaseWorld
from .transition import evolve_history
from .observe import observe_history

def step(w,reverse=False):
    """Advance the existing complete G1 law; preserve U1-R-G1/v1 checkpoint."""
    if type(w) is not World:raise ValueError("complete U1-R World required")
    after,*trace=evolve_history(w,reverse)
    return after,observe_history(w,after,trace)

def advance_state(w,reverse=False):
    """Same physical submission, without event observation."""
    if type(w) is not World:raise ValueError("complete U1-R World required")
    return evolve_history(w,reverse,record=False)[0]
