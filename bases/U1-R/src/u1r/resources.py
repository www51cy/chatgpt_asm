"""G0 abstract per-tick envelope, NOT full physical cost/stock refinement."""
from .state import C, GRANT, ABSENT

def work_cost(active, occupied, token, windows):
    cost=2048+32*C+len(active)*6144+len(occupied)*512+(2048*len(active) if token!=ABSENT else 0)+C*len(windows)*256
    if cost>GRANT:raise ValueError('credit envelope')
    return cost

def arithmetic_usage(active,token,releases):
    """Actual fixed ROM operation counts and reserved residual, not full cost.

    INPUT executes once for each originally active slot when input is present;
    GATE executes once for each such slot not released during AGE. The
    arithmetic counts are literal program lengths. Remaining reserved credit
    is explicitly unrefined, NOT evidence that control costs fit.
    """
    from .physics import PROGRAM,SHA_OPS
    input_reserved=2048*len(active) if token!=ABSENT else 0
    gate_reserved=6144*len(active)
    consumed_input=len(PROGRAM)*len(active) if token!=ABSENT else 0
    consumed_gate=SHA_OPS*sum(j not in releases for j in active)
    if consumed_input>input_reserved or consumed_gate>gate_reserved:raise ValueError('arithmetic resource envelope')
    return {'input_arithmetic':consumed_input,'gate_arithmetic':consumed_gate,
            'input_reserved':input_reserved,'gate_reserved':gate_reserved,
            'unrefined_input_tail':input_reserved-consumed_input,'unrefined_gate_tail':gate_reserved-consumed_gate}
