"""General-n three-predicate kernel (KERNEL_SPEC_v1.0.md).

Rules are ordered pairs (phi0, phi1) of permutations of H = {0..n-1}.
  P preservation : both permutations              -> n!^2
  R recording    : P and phi0 != phi1              -> n!^2 - n!
  U divergence   : phi0(h) != phi1(h) for all h    -> n! * D_n

Pure stdlib, no RNG.
"""

from itertools import permutations


def states(n):
    return tuple(range(n))


def permutation_list(n):
    """All n! permutations, each a tuple (p(0), ..., p(n-1))."""
    return [tuple(p) for p in permutations(states(n))]


def all_rules(n):
    """P universe: ordered permutation pairs."""
    perms = permutation_list(n)
    return [(a, b) for a in perms for b in perms]


def is_P(rule):
    a, b = rule
    return len(set(a)) == len(a) and len(set(b)) == len(b)


def is_R(rule):
    a, b = rule
    return is_P(rule) and a != b


def is_U(rule):
    a, b = rule
    return len(a) == len(b) and all(a[h] != b[h] for h in range(len(a)))


def derangement_number(n):
    """D_n via D_n = (n-1)(D_{n-1} + D_{n-2}); D_0=1, D_1=0."""
    d0, d1 = 1, 0
    if n == 0:
        return d0
    for k in range(2, n + 1):
        d0, d1 = d1, (k - 1) * (d1 + d0)
    return d1


def enumerate_predicates(n):
    """Actual enumeration; returns dict of rule sets keyed P/R/U."""
    rules = all_rules(n)
    return {
        "P": [r for r in rules if is_P(r)],
        "R": [r for r in rules if is_R(r)],
        "U": [r for r in rules if is_U(r)],
    }


def counts_formula(n):
    """Closed-form counts: (P, R, U)."""
    fact = 1
    for k in range(2, n + 1):
        fact *= k
    return fact * fact, fact * fact - fact, fact * derangement_number(n)


def counts_enumerated(n):
    sets = enumerate_predicates(n)
    return len(sets["P"]), len(sets["R"]), len(sets["U"]), sets


def verify(n):
    """Enumerated counts must match closed form. Returns record dict."""
    p_f, r_f, u_f = counts_formula(n)
    p_e, r_e, u_e, sets = counts_enumerated(n)
    return {
        "n": n,
        "P": (p_f, p_e),
        "R": (r_f, r_e),
        "U": (u_f, u_e),
        "match": (p_f, r_f, u_f) == (p_e, r_e, u_e),
    }
