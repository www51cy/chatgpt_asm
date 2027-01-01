#!/usr/bin/env python3
"""Independent candidate U1-R-WPC-1: write-product-address-coupling-v1.

Only delta vs frozen U1-R: an accepted WRITE(op=2) relation additionally
proposes actor P0 := (P0 + written_material_value) mod 92.  The material
write, reads, G1 history-delta activation, conflict/composition, physics,
resources and observation are otherwise inherited read-only from frozen u1r.
Control mode 'zero' uses (P0 + 0) mod 92 as the matched counterfactual that
withdraws only the product-to-address contribution.

This module never imports or mutates the public transition; it is an
independent candidate implementation for the pre-registered U1H4 matrix.
"""
from __future__ import annotations

import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
SRC = ROOT / "bases/U1-R/src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from u1r import state as st
from u1r import physics as ph
from u1r import resources as rs
from u1r import transition as tr
from u1r.relations import Rel, _compose_derived
from u1r.observe import observe_history

CANDIDATE_ID = "U1-R-WPC-1"
LAW_NAME = "write-product-address-coupling-v1"
C = st.C
E, S, P0, P1, R0, R1, PARENT, CHILD, FAULT = (
    st.E, st.S, st.P0, st.P1, st.R0, st.R1, st.PARENT, st.CHILD, st.FAULT
)
M = st.M
BORN = st.BORN
MAX_EPOCH = st.MAX_EPOCH
GRANT = st.GRANT
FIXED_HISTORY_COST = tr.FIXED_HISTORY_COST


def derive_candidate(rows, j, k, t, occupied, active, mode="actual"):
    """Frozen derive semantics plus the single candidate WRITE->P0 rule."""
    if type(j) is not int or not 0 <= j < C or type(k) is not int or k not in range(0, 92, 4):
        raise ValueError("invalid actor or material window")
    reads = {}
    w = {}

    def get(a, b):
        v = rows[a][b]
        reads[a, b] = v
        return v

    def put(a, b, v):
        w[a, b] = v

    if j not in active:
        return None
    if get(j, S) != 2:
        return None

    def cell(a, b):
        return get(a, M + b)

    def addr(a, begin, mod):
        return sum(cell(a, begin + i) * 3 ** i for i in range(5)) % mod

    def child():
        h = get(j, CHILD)
        i = (h >> 1) & 255
        return i if h & 1 and i < C and get(i, E) == h >> 9 and get(i, S) != 0 else None

    get(j, S)
    word = tuple(cell(j, i) for i in range(k, k + 4))
    if 3 in word:
        return None
    op = 3 * word[0] + word[1]
    arg = 3 * word[2] + word[3]
    if op in (1, 2):
        i = j
        p = get(j, P0)
        reg = R0
        if op == 2 and arg % 2 == 0:
            i = child()
            if i is None:
                return None
        status = get(i, S)
        if status < 2:
            if not (op == 2 and arg % 2 == 0 and status == 1 and
                    get(i, PARENT) == st.handle(j, get(j, E))):
                return None
        old = cell(i, p)
        if op == 1:
            kind = "READ"
            put(j, reg, old)
        else:
            kind = "WRITE"
            v = get(j, reg)
            if v == 3:
                return None
            put(i, M + p, v)
            # Candidate-only single delta: product value modulates successor P0.
            contribution = v if mode == "actual" else 0
            put(j, P0, (p + contribution) % 92)
            if status == 3 and p >= 48 and old != v:
                put(i, S, 2)
                put(i, FAULT, 0)
    elif op == 3:
        a = (0, 2, 3)[arg % 3]
        kind = {0: "NEXT0", 2: "SET0", 3: "ZERO0"}[a]
        put(j, P0, (get(j, P0) + 1) % 92 if a == 0 else addr(j, 0, 92) if a == 2 else 0)
    elif op == 6:
        kind = "LOAD"
        p = get(j, P0) if arg == 8 else arg
        put(j, R0, cell(j, p))
    elif op in (0, 4, 5):
        kind = {0: "ALLOC", 4: "SEAL", 5: "HALT"}[op]
        i = child()
        s = 0 if i is None else get(i, S)
        if op == 5:
            if s < 2:
                put(j, S, 3)
            else:
                for b, v in enumerate(st.free(get(j, E))):
                    put(j, b, v)
        elif op == 4:
            if s < 2:
                if (s != 1 or get(i, PARENT) != st.handle(j, get(j, E)) or
                        any(cell(i, b) == 3 for b in range(92))):
                    return None
                put(i, S, 2)
                put(i, BORN, t)
        elif s != 1:
            for n in range(C):
                if n in occupied or get(n, S) != 0 or get(n, E) == MAX_EPOCH:
                    continue
                e = get(n, E) + 1
                new = list(st.free(e))
                new[S] = 1
                new[PARENT] = st.handle(j, get(j, E))
                new[BORN] = t
                for b, v in enumerate(new):
                    put(n, b, v)
                put(j, CHILD, st.handle(n, e))
                break
    else:
        return None
    for a, b in w:
        if (a, b) not in reads:
            reads[a, b] = rows[a][b]
    # Match frozen derive: empty-write relations remain offered with empty writes.
    return Rel(j, k, word, kind, tuple(sorted(reads.items())), tuple(sorted(w.items())))


def prepare_candidate(w, mode="actual", reverse=False):
    b = w.base
    rows, token, active, occ, after_input, releases, gates = tr.physical(b)
    windows = range(48 if b.profile == "compat" else 0, 92, 4)
    rels = tuple(r for j in active for k in windows
                 if (r := derive_candidate(rows, j, k, b.tick, occ, active, mode)) is not None)
    if reverse:
        rels = tuple(reversed(rels))
    cost = rs.work_cost(active, occ, token, windows)
    rs.arithmetic_usage(active, token, releases)
    return rows, token, active, occ, after_input, releases, gates, rels, cost


def evolve_candidate(w, *, mode="actual", reverse=False, record=True):
    if type(w) is not st.HistoryWorld:
        raise ValueError("complete U1-R HistoryWorld required")
    b = w.base
    t = b.tick
    X, token, active, occ, after_input, releases, gates, rels, base_cost = prepare_candidate(w, mode, reverse)
    compare_cost = sum(1 + len(r.reads) for r in rels)
    delta = {(j, k): (h, x) for j in range(C) for k, (h, x) in
             enumerate(zip(w.history[j], X[j])) if h != x}
    support = []
    eligible = []
    trace = None
    if base_cost + FIXED_HISTORY_COST + compare_cost > GRANT:
        cost = base_cost + FIXED_HISTORY_COST
        if cost > GRANT:
            raise ValueError("G1 history envelope")
        rows = X
        accepted = ()
        conflict = ()
        status = "CREDIT_REJECT"
    else:
        cost = base_cost + FIXED_HISTORY_COST + compare_cost
        for r in rels:
            reads = {k for k, _ in r.reads} | {(r.actor, E)}
            keys = reads.intersection(delta)
            decision = bool(r.writes and keys)
            if record:
                causes = tuple((key, *delta[key]) for key in sorted(keys))
                support.append((r.actor, r.address, causes, decision))
            if decision:
                eligible.append(r)
        rows, accepted, conflict, status = _compose_derived(X, eligible, t)
    after = st.HistoryWorld(b._successor(rows, GRANT - cost), X)
    if not record:
        return after, None
    trace = tr.Trace(token, active, occ, after_input, releases, gates, X, rels,
                     accepted, conflict, status, cost)
    event = observe_history(w, after, (trace, base_cost, compare_cost, delta,
                                       tuple(support), tuple(eligible)))
    event = dict(event)
    event["candidate_id"] = CANDIDATE_ID
    event["law"] = LAW_NAME
    event["coupling_mode"] = mode
    event["delta"] = [(k, *v) for k, v in sorted(delta.items())]
    return after, event


def step_candidate(w, mode="actual", reverse=False):
    return evolve_candidate(w, mode=mode, reverse=reverse, record=True)


def advance_candidate(w, mode="actual", reverse=False):
    return evolve_candidate(w, mode=mode, reverse=reverse, record=False)[0]
