"""Private structural-inversion candidate SR-01: direct rule inheritance.

Trial-only 48-trit input-law variant inside the single u1r package.  It keeps
the 92-cell row format and original relation/Q engine so the experiment isolates
the T/rule role change: when a routing donor exists, the donor's rule trit is
always copied (instead of only when the local cell's snap[0] == 0).  No public
u1r.step, frozen source, GRANT, checkpoint format or natural authorization is
changed.
"""
from .physics import age_one, gate_one
from .relations import derive
from .resources import arithmetic_usage, work_cost
from .state import ABSENT, C, E, GRANT, M, S, valid_token, patch, resolve, handle

VERSION = 'SR-01-direct-rule-inheritance'


def _params(token):
    if not valid_token(token):
        raise ValueError('Unicode scalar/ABSENT')
    if token == ABSENT:
        return None, None
    raw = chr(token).encode('utf8')
    return int.from_bytes(raw, 'big'), 8 * len(raw)


def _local(c, w, n, b, k):
    """Frozen widened local law; n,b are UTF-8 integer/bit count."""
    q = c[c[0] % 7]
    mode = (c[1] + w[1]) % 3
    shift = 1 + c[2] % 3
    carry = 0
    nw = []
    scale = 3 ** (7 * k)
    shifted_input = n + q
    for i in range(7):
        digit = (shifted_input // scale) % 3
        scale *= 3
        x = (1 << b) * w[i] + digit + carry
        nw.append(x % 3)
        carry = x // 3
        if (i == 0 and mode == 1) or (i == 1 and mode == 2):
            carry = 0
    j = (n + w[0] + c[0]) % 3
    addr = (c[0] + c[2]) % 7
    nc = []
    for i in range(7):
        d = (nw[i] - w[i]) % 3
        fb = d if d and d == (c[i] - w[i]) % 3 else 0
        nc.append(
            (c[i] + ((1 + c[i] - w[i]) % 3) * c[(i - shift) % 7]
             + (j if i == addr else 0) + fb) % 3
        )
    return tuple(nc + nw)


def step_law(cells, token, *, direct_rule=False):
    """Advance 48 state trits under widened local law (or SR-01 variant)."""
    if len(cells) != 48 or any(type(v) is not int or v not in (0, 1, 2) for v in cells):
        raise ValueError('48 trit state required')
    n, b = _params(token)
    if n is None:
        return tuple(cells)
    sec = [tuple(cells[14 * k:14 * (k + 1)]) for k in range(3)]
    snap = [_local(list(v[:7]), list(v[7:]), n, b, k) for k, v in enumerate(sec)]
    out = [list(v) for v in snap]
    T = cells[42:45]
    rule = cells[45:48]
    newr = []
    for i in range(3):
        t, r = T[i], rule[i]
        donor = None
        if t and r != 2:
            if r == 0:
                donor = (i - 1) % 3 if t == 1 else (i + 1) % 3
            else:
                donor = (i + 1) % 3 if t == 1 else (i - 1) % 3
            out[i][6] = (out[i][6] + snap[donor][snap[donor][0] % 7]) % 3
        if donor is not None and (direct_rule or snap[i][0] == 0):
            newr.append(rule[donor])
        else:
            newr.append((r + snap[i][0] + snap[i][7]) % 3)
    nt = tuple((T[i] + snap[i][0] + snap[i][7] + out[i][6]) % 3 for i in range(3))
    return tuple(q for v in out for q in v) + nt + tuple(newr)


def baseline_widened(cells, token):
    return step_law(cells, token, direct_rule=False)


def candidate_widened(cells, token):
    return step_law(cells, token, direct_rule=True)


def _input_one(rows, j, token, active):
    if j not in active or token == ABSENT:
        return rows
    r = rows[j]
    n = candidate_widened(r[M:M + 48], token)
    return patch(rows, {(j, M + i): x for i, x in enumerate(n)})


def _physical(w):
    if w.cursor == len(w.tape):
        raise EOFError('external EOF, no tick')
    if w.tick == 2 ** 64 - 1:
        raise ValueError('tick overflow')
    rows = w.rows
    t = w.tick
    token = w.tape[w.cursor]
    active = tuple(j for j, r in enumerate(rows) if r[S] in (2, 3))
    occ = tuple(j for j, r in enumerate(rows) if r[S])
    for j in active:
        rows = _input_one(rows, j, token, active)
    after_input = rows
    releases = []
    for j in occ:
        rows, kill = age_one(rows, j, t, occ)
        releases.extend(kill)
    gates = []
    for j in active:
        rows, e = gate_one(rows, j, active)
        if e is not None:
            gates.append(tuple(e))
    return rows, token, active, occ, after_input, tuple(releases), tuple(gates)


def _prepare(w, reverse=False):
    rows, token, active, occ, after_input, releases, gates = _physical(w)
    windows = range(48 if w.profile == 'compat' else 0, 92, 4)
    rels = tuple(r for j in active for k in windows
                 if (r := derive(rows, j, k, w.tick, occ, active)) is not None)
    if reverse:
        rels = tuple(reversed(rels))
    cost = work_cost(active, occ, token, windows)
    arithmetic_usage(active, token, releases)
    return rows, token, active, occ, after_input, releases, gates, rels, cost


def evolve_history(w, reverse=False, *, formation_trial=False, record=True):
    """Private candidate transition using SR-01 law and original composition."""
    from . import transition as _tr
    b = w.base
    t = b.tick
    X, token, active, occ, after_input, releases, gates, rels, base_cost = _prepare(b, reverse)
    compare_cost = sum(1 + len(r.reads) for r in rels)
    if formation_trial:
        compare_cost += _tr.FORMATION_PER_OFFER * len(rels)
    delta = {(j, k): (h, x) for j in range(C)
             for k, (h, x) in enumerate(zip(w.history[j], X[j])) if h != x}
    support = []
    eligible = []
    if base_cost + _tr.FIXED_HISTORY_COST + compare_cost > GRANT:
        cost = base_cost + _tr.FIXED_HISTORY_COST
        if cost > GRANT:
            raise ValueError('G1 history envelope')
        rows = X
        accepted = ()
        conflict = ()
        status = 'CREDIT_REJECT'
    else:
        cost = base_cost + _tr.FIXED_HISTORY_COST + compare_cost
        for r in rels:
            reads = {k for k, _ in r.reads} | {(r.actor, E)}
            keys = reads.intersection(delta)
            decision = bool(r.writes and keys)
            if record:
                causes = tuple((key, *delta[key]) for key in sorted(keys))
                support.append((r.actor, r.address, causes, decision))
            if decision:
                eligible.append(r)
        permit = None
        if formation_trial:
            permit = lambda r: _tr._formation_permit(w, X, after_input, gates, r)
        rows, accepted, conflict, status = _tr._compose_derived(
            X, eligible, t, permit=permit)
    after = type(w)(b._successor(rows, GRANT - cost), X)
    if not record:
        return (after,)
    trace = _tr.Trace(token, active, occ, after_input, tuple(releases), tuple(gates),
                      X, tuple(rels), accepted, conflict, status, cost)
    return (after, trace, base_cost, compare_cost, delta,
            tuple(support), tuple(eligible))
