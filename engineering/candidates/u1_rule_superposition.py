"""Pure, uninstalled extension of one native coupling response (not a Pool)."""
from asm_core.law import local
from asm_core.state import candidate_step, flat


def route(i, t, r):
    if t == 0 or r == 2:
        return None
    return (i + (-1 if (t == 1) == (r == 0) else 1)) % 3


def response(z, ch, i, extra, keep_old=True, keep_extra=True):
    """Union distinct actual donor routes; retain native rule-update semantics.

    This is a pure response map, not a learned rule or a physical token store.
    Ablating a route changes only the two coordinates fed by that coupling.
    """
    snap = [local(list(v[:7]), list(v[7:]), ch, k)
            for k, v in enumerate(z.base.sec)]
    old = route(i, z.base.T[i], z.rule[i])
    new = route(i, z.base.T[i], extra)
    terms = [v[v[0] % 7] for v in snap]
    use = set(x for x in (old if keep_old else None,
                          new if keep_extra else None) if x is not None)
    delta = (sum(terms[x] for x in use) -
             (terms[old] if old is not None else 0)) % 3
    out = list(flat(candidate_step(z, ch)))
    for a in (14*i + 6, 42+i):
        out[a] = (out[a] + delta) % 3
    return tuple(out), old, new, tuple(terms)
