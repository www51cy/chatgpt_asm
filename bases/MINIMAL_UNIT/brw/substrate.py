"""BR-W substrate graph universe.

Four stochastic cells per n: (directed/undirected) x (loops on/off).
B-box legality filters:
  A1   edge density |E| / E_max <= s_bar (0.5)
  N1'  no isolated vertex
Pure stdlib, no RNG.
"""

from itertools import product

S_BAR = 0.5


def possible_pairs(n, directed, loop_on):
    if directed:
        pairs = [(i, j) for i in range(n) for j in range(n)]
    else:
        pairs = [(i, j) for i in range(n) for j in range(i, n)]
    if not loop_on:
        pairs = [p for p in pairs if p[0] != p[1]]
    return pairs


def all_graphs(n, directed, loop_on):
    pairs = possible_pairs(n, directed, loop_on)
    for bits in product((0, 1), repeat=len(pairs)):
        yield frozenset(p for p, b in zip(pairs, bits) if b)


def successors(graph, n, directed):
    succ = [set() for _ in range(n)]
    for i, j in graph:
        succ[i].add(j)
        if not directed:
            succ[j].add(i)
    return [frozenset(s) for s in succ]


def density(graph, n, directed, loop_on):
    emax = {
        (True, False): n * (n - 1),
        (False, False): n * (n - 1) // 2,
        (True, True): n * n,
        (False, True): n * (n + 1) // 2,
    }[(directed, loop_on)]
    return (len(graph) / emax) if emax else 0.0


def density_ok(graph, n, directed, loop_on, s_bar=S_BAR):
    return density(graph, n, directed, loop_on) <= s_bar


def no_isolate(graph, n):
    for i in range(n):
        if any((i, j) in graph for j in range(n)):
            continue
        if any((j, i) in graph for j in range(n)):
            continue
        return False
    return True


def g_outcome(src, dst, succ):
    """Sealed naming convention: smallest successor -> 0, others -> 1."""
    return 0 if dst == min(succ[src]) else 1


def enumerate_paths(start, length, succ):
    """All state-tuples of length length+1 reachable from start."""
    paths = [(start,)]
    for _ in range(length):
        paths = [p + (s,) for p in paths for s in sorted(succ[p[-1]])]
    return paths


def reaches(succ, starts):
    seen = set(starts)
    frontier = list(seen)
    while frontier:
        x = frontier.pop()
        for y in succ[x]:
            if y not in seen:
                seen.add(y)
                frontier.append(y)
    return seen


def legal_substrates(n, s_bar=S_BAR, k_max=3, require_brw=True):
    """Scan all four cells for n-state legal substrates.

    Returns list of dicts: {n, directed, loop_on, graph, succ, brw}
    brw present only when require_brw=True; otherwise set on demand.
    """
    from .witness import br_w_witnesses  # lazy: avoid import cycle

    out = []
    for directed in (True, False):
        for loop_on in (True, False):
            for graph in all_graphs(n, directed, loop_on):
                if not density_ok(graph, n, directed, loop_on, s_bar):
                    continue
                if not no_isolate(graph, n):
                    continue
                succ = successors(graph, n, directed)
                brw = br_w_witnesses(succ, k_max) if require_brw else []
                if require_brw and not brw:
                    continue
                out.append({
                    "n": n, "directed": directed, "loop_on": loop_on,
                    "graph": graph, "succ": succ, "brw": brw,
                })
    return out
