#!/usr/bin/env python3
"""Independent adversarial checker for BR-W component v0.1.

Zero project imports: graph universe, predicates and counts are all
re-derived here from scratch. Verifies:
  A. primary witness (W_ms*, Phi=h AND NOT o, h0=1, k=2)
  B. B-box campaign counts: 61 legal substrates, 610 pairs, 374 witnesses
  C. n=2 boundary under B-box: zero legal; positive when density relaxed

Stdlib only, no RNG. Evidence stays in this container.
"""

from itertools import product as iproduct

K_MIN, K_MAX = 2, 3
S_BAR = 0.5


# ---- graph universe (independent re-derivation) ---------------------------
def pairs_for(n, directed, loop_on):
    if directed:
        p = [(i, j) for i in range(n) for j in range(n)]
    else:
        p = [(i, j) for i in range(n) for j in range(i, n)]
    if not loop_on:
        p = [q for q in p if q[0] != q[1]]
    return p


def graphs(n, directed, loop_on):
    p = pairs_for(n, directed, loop_on)
    for bits in iproduct((0, 1), repeat=len(p)):
        yield frozenset(e for e, b in zip(p, bits) if b)


def succ_of(graph, n, directed):
    s = [set() for _ in range(n)]
    for i, j in graph:
        s[i].add(j)
        if not directed:
            s[j].add(i)
    return [frozenset(x) for x in s]


def edge_density_ok(graph, n, directed, loop_on, s_bar=S_BAR):
    emax = {
        (True, False): n * (n - 1),
        (False, False): n * (n - 1) // 2,
        (True, True): n * n,
        (False, True): n * (n + 1) // 2,
    }[(directed, loop_on)]
    d = len(graph) / emax if emax else 0.0
    return d <= s_bar


def no_isolated(graph, n):
    for i in range(n):
        if any((i, j) in graph for j in range(n)):
            continue
        if any((j, i) in graph for j in range(n)):
            continue
        return False
    return True


def golabel(src, dst, s):
    return 0 if dst == min(s[src]) else 1


def paths_from(start, length, s):
    out = [(start,)]
    for _ in range(length):
        out = [p + (v,) for p in out for v in sorted(s[p[-1]])]
    return out


def reachable(s, starts):
    seen = set(starts)
    stack = list(seen)
    while stack:
        x = stack.pop()
        for y in s[x]:
            if y not in seen:
                seen.add(y)
                stack.append(y)
    return seen


# ---- predicates ------------------------------------------------------------
def q_sites(s):
    return {x for x in range(len(s)) if len(s[x]) >= 2}


def graph_witnesses(s, k_max=K_MAX):
    qs = q_sites(s)
    res = []
    for q in qs:
        for k in range(K_MIN, k_max + 1):
            ps = paths_from(q, k, s)
            for ai in range(len(ps)):
                for bi in range(ai + 1, len(ps)):
                    a, b = ps[ai], ps[bi]
                    oa = tuple(golabel(a[j], a[j + 1], s) for j in range(k))
                    ob = tuple(golabel(b[j], b[j + 1], s) for j in range(k))
                    if oa[-1] != ob[-1]:
                        continue
                    if not any(a[j] == b[j] and a[j + 1] != b[j + 1]
                               for j in range(k - 1)):
                        continue
                    if a[-1] not in qs or b[-1] not in qs:
                        continue
                    res.append((k, a, b, oa, ob))
    return res


def essential_phi():
    out = []
    for tt in range(16):
        f = lambda h, o, tt=tt: (tt >> (2 * h + o)) & 1
        h_ess = any(f(0, o) != f(1, o) for o in (0, 1))
        o_ess = any(f(h, 0) != f(h, 1) for h in (0, 1))
        if h_ess and o_ess:
            out.append(tt)
    return out


def apply_tt(tt, h0, outcomes):
    h = h0
    for o in outcomes:
        h = (tt >> (2 * h + o)) & 1
    return h


def hms3(tt, s, gw):
    qs = q_sites(s)
    for h0 in (0, 1):
        for k, a, b, oa, ob in gw:
            ha, hb = apply_tt(tt, h0, oa), apply_tt(tt, h0, ob)
            if ha == hb:
                continue
            if a[-1] == b[-1]:
                common = qs & {a[-1]}
            else:
                common = qs & reachable(s, [a[-1]]) & reachable(s, [b[-1]])
            if common:
                return h0, (k, a, b, oa, ob, ha, hb, min(common))
    return None


def legal_for_n(n, s_bar=S_BAR):
    out = []
    for directed in (True, False):
        for loop_on in (True, False):
            for g in graphs(n, directed, loop_on):
                if not edge_density_ok(g, n, directed, loop_on, s_bar):
                    continue
                if not no_isolated(g, n):
                    continue
                s = succ_of(g, n, directed)
                gw = graph_witnesses(s)
                if gw:
                    out.append((s, gw))
    return out


def main():
    results = []

    # A. primary witness, independently constructed
    g = frozenset({(2, 0), (2, 1), (0, 2), (1, 2)})
    s = succ_of(g, 3, True)
    and_not_o = 0b0100
    w = hms3(and_not_o, s, graph_witnesses(s))
    h0, d = w
    k, a, b, oa, ob, ha, hb, common = d
    expect_a = (h0 == 1 and k == 2
                and a == (2, 0, 2) and b == (2, 1, 2)
                and oa == (0, 0) and ob == (1, 0)
                and (ha, hb) == (1, 0) and common == 2)
    results.append(("A primary witness independently reproduced", expect_a))

    # B. campaign counts
    tts = essential_phi()
    results.append(("B0 10 essential phi", len(tts) == 10))
    legal = []
    for n in (1, 2, 3):
        legal.extend(legal_for_n(n))
    pairs = 0
    witnesses = 0
    for s, gw in legal:
        for tt in tts:
            pairs += 1
            if hms3(tt, s, gw) is not None:
                witnesses += 1
    results.append(("B1 legal substrates = 61", len(legal) == 61))
    results.append(("B2 pairs checked = 610", pairs == 610))
    results.append(("B3 H-MS3 witnesses = 374", witnesses == 374))

    # C. n=2 boundary
    results.append(("C1 n=2 legal = 0 under B-box",
                    len(legal_for_n(2)) == 0))
    relaxed = legal_for_n(2, s_bar=1.0)
    n_relaxed_pairs = sum(
        1 for s, gw in relaxed for tt in tts
        if hms3(tt, s, gw) is not None)
    results.append(("C2 n=2 positive with density relaxed",
                    n_relaxed_pairs > 0))
    results.append(("C3 relaxed pair count = 40", n_relaxed_pairs == 40))

    ok_all = True
    for name, ok in results:
        print(f"{'MATCH   ' if ok else 'MISMATCH'} {name}")
        ok_all = ok_all and ok
    print()
    print("INDEPENDENT AUDIT:", "PASS" if ok_all else "FAIL")
    return 0 if ok_all else 1


if __name__ == "__main__":
    raise SystemExit(main())
