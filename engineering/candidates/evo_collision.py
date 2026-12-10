"""One rejected trit proposal can be redirected into existing content."""
from hashlib import sha256


def collision_update(state, old, proposed):
    """Return (content address, replacement trit); no mutation of input."""
    if len(state) != 48 or any(type(v) is not int or v not in (0,1,2) for v in state):
        raise ValueError('expected 48 trits')
    if any(type(v) is not int or v not in (0,1,2) for v in (old, proposed)) or old == proposed:
        raise ValueError('expected unequal trits')
    addr = int.from_bytes(sha256(bytes(state)).digest()[24:32], 'big') % 48
    return addr, (state[addr] + proposed - old) % 3
