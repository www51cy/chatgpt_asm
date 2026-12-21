"""Historical G1 import compatibility; current implementation is u1r."""
from u1r import World, step as transition, advance_state
from u1r import state as st, physics as ph, relations as re, resources as rs
from u1r.transition import FIXED_HISTORY_COST, physical as physical_base, evolve_history
from u1r.observe import observe_history

def physical(w):
    rows,token,active,occ,after_input,releases,gates=physical_base(w.base)
    return rows,token,active,occ,after_input,list(releases),[list(e) for e in gates]
