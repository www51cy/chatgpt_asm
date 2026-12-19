"""48-trit cell state and its per-tick advance under the frozen local law.

A cell's 48 state trits are three 14-trit sections plus a 3-trit selector ``T``:

    S(sec=(v0, v1, v2), T=(t0, t1, t2))      each vi is 14 trits, each ti a trit

plus a 3-trit ``rule`` carried in ``Extended``. One tick advances the whole
48-trit state with the input character (see ``law.local``) and mixes rule/selector
trits across sections. ``candidate_step`` and ``reference_step`` are the two
archived formulations; they must agree bit-for-bit (asserted by the runner).
"""
from __future__ import annotations

from typing import NamedTuple, Tuple

from .input_domain import encode_char
from .law import ref_local, local


class S(NamedTuple):
    sec: Tuple[Tuple[int, ...], ...]   # three 14-trit sections
    T: Tuple[int, int, int]            # selector trits


class Extended(NamedTuple):
    base: S
    rule: Tuple[int, int, int]


def candidate_step(z: Extended, ch: str) -> Extended:
    """Advance ``z`` one tick under ``ch`` (archived formulation)."""
    s = z.base
    snap = [local(list(v[:7]), list(v[7:]), ch) for v in s.sec]
    out = [list(v) for v in snap]
    newr = []
    for i in range(3):
        t = s.T[i]
        r = z.rule[i]
        donor = None
        if t and r != 2:
            if r == 0:
                donor = (i - 1) % 3 if t == 1 else (i + 1) % 3
            else:
                donor = (i + 1) % 3 if t == 1 else (i - 1) % 3
            out[i][6] = (out[i][6] + snap[donor][snap[donor][0] % 7]) % 3
        if donor is not None and snap[i][0] == 0:
            newr.append(z.rule[donor])
        else:
            newr.append((r + snap[i][0] + snap[i][7]) % 3)
    nt = tuple((s.T[i] + snap[i][0] + snap[i][7] + out[i][6]) % 3 for i in range(3))
    return Extended(S(tuple(tuple(v) for v in out), nt), tuple(newr))


def reference_step(z: Extended, ch: str) -> Extended:
    """Independent statement order of ``candidate_step``; must agree."""
    s = z.base
    sn = [ref_local(list(v[:7]), list(v[7:]), ch) for v in s.sec]
    result = []
    nr = []
    tt = []
    for i in range(3):
        t = s.T[i]
        r = z.rule[i]
        v = list(sn[i])
        donor = -1
        if t != 0 and r != 2:
            donor = (i + 2) % 3 if (t == 1) ^ (r == 1) else (i + 1) % 3
            v[6] = (v[6] + sn[donor][sn[donor][0] % 7]) % 3
        nr.append(z.rule[donor] if donor >= 0 and sn[i][0] == 0
                  else (r + sn[i][0] + sn[i][7]) % 3)
        tt.append((t + sn[i][0] + sn[i][7] + v[6]) % 3)
        result.append(tuple(v))
    return Extended(S(tuple(result), tuple(tt)), tuple(nr))


def randstate(rng) -> S:
    """A random ``S`` (14 trits per section, 3 selector trits)."""
    return S(tuple(tuple(rng.randrange(3) for _ in range(14)) for _ in range(3)),
             tuple(rng.randrange(3) for _ in range(3)))


def flat(z: Extended) -> Tuple[int, ...]:
    """Flatten ``z`` to its 48 state trits."""
    return (tuple(q for sec in z.base.sec for q in sec)
            + tuple(z.base.T) + tuple(z.rule))


def unpack(t) -> Extended:
    """Rebuild ``Extended`` from 48 state trits."""
    if len(t) != 48:
        raise ValueError(f"state must be 48 trits, got {len(t)}")
    return Extended(S(tuple(tuple(t[i * 14:(i + 1) * 14]) for i in range(3)),
                      tuple(t[42:45])), tuple(t[45:48]))
