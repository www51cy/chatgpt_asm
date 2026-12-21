"""Single current U1-R machine; old implementations exist only in Git history."""
from .state import HistoryWorld as World, World as BaseWorld
from .transition import evolve_history
from .observe import observe_history
from .physics import MICRO as _MICRO, SHA_MICRO as _SHA_MICRO
from hashlib import sha256 as _sha256
from pathlib import Path as _Path

def _core_source_pins():
    folder=_Path(__file__).parent
    return tuple((name,_sha256((folder/name).read_bytes()).hexdigest())
        for name in ('__init__.py','state.py','physics.py','relations.py','resources.py','transition.py','observe.py')
        )+(('sha48_microprogram',_sha256(_SHA_MICRO.read_bytes()).hexdigest()),('microprogram',_sha256(_MICRO.read_bytes()).hexdigest()))

# Trusted-process startup pin, not runtime attestation. The physical core
# does not require the optional continuity adapter to exist or be imported.
_LOADED_CORE_PINS=_core_source_pins()

def step(w,reverse=False):
    """Advance the existing complete G1 law; preserve U1-R-G1/v1 checkpoint."""
    if type(w) is not World:raise ValueError("complete U1-R World required")
    after,*trace=evolve_history(w,reverse)
    return after,observe_history(w,after,trace)

def advance_state(w,reverse=False):
    """Same physical submission, without event observation."""
    if type(w) is not World:raise ValueError("complete U1-R World required")
    return evolve_history(w,reverse,record=False)[0]
