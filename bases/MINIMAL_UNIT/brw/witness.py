"""BR-W witness predicates and campaign enumeration.

Stage-1 graph witness conditions:
  (i)   last outcomes equal under sealed g;
  (ii)  paths diverge at some j < k-1 at a shared source, distinct
        support successors;
  (iii) both path endpoints are readout sites in Q_W = {x: |r(x)|>=2}.
Stage-3 H-MS3: for h0 in {0,1}, iterating a BR-W outcome pair gives
  distinct endpoint h, and the endpoints admit a later common reachable
  readout site in Q_W.
"""

from .substrate import (
    S_BAR,
    enumerate_paths,
    g_outcome,
    legal_substrates,
    reaches,
)
from .history import MODES, biessential_tables, phi

K_MIN, K_MAX = 2, 3


def readout_sites(succ):
    return [x for x in range(len(succ)) if len(succ[x]) >= 2]


def br_w_witnesses(succ, k_max=K_MAX):
    """Return list of (k, path_a, path_b, outcomes_a, outcomes_b)."""
    qset = set(readout_sites(succ))
    out = []
    for q in readout_sites(succ):
        for k in range(K_MIN, k_max + 1):
            paths = enumerate_paths(q, k, succ)
            for ai in range(len(paths)):
                for bi in range(ai + 1, len(paths)):
                    pa, pb = paths[ai], paths[bi]
                    oa = tuple(g_outcome(pa[j], pa[j + 1], succ)
                               for j in range(k))
                    ob = tuple(g_outcome(pb[j], pb[j + 1], succ)
                               for j in range(k))
                    if oa[-1] != ob[-1]:
                        continue  # (i)
                    div = [j for j in range(k - 1)
                           if pa[j] == pb[j] and pa[j + 1] != pb[j + 1]]
                    if not div:
                        continue  # (ii)
                    if pa[-1] not in qset or pb[-1] not in qset:
                        continue  # (iii)
                    out.append((k, pa, pb, oa, ob))
    return out


def _final_h(tt, h0, outcomes):
    h = h0
    for o in outcomes:
        h = phi(tt, h, o)
    return h


def hms3(tt, succ, brw_list):
    """Stage-3 H-MS3: return (h0, witness tuple) or None."""
    qset = set(readout_sites(succ))
    for h0 in (0, 1):
        for (k, pa, pb, oa, ob) in brw_list:
            ha = _final_h(tt, h0, oa)
            hb = _final_h(tt, h0, ob)
            if ha == hb:
                continue
            e0, e1 = pa[-1], pb[-1]
            if e0 == e1:
                common = qset & {e0}
            else:
                common = qset & reaches(succ, [e0]) & reaches(succ, [e1])
            if common:
                return h0, (k, pa, pb, oa, ob, ha, hb, min(common))
    return None


def campaign(n_values=(1, 2, 3)):
    """Full B-box campaign: legal substrates, pairs checked, H-MS3 count."""
    tables = biessential_tables()
    assert len(tables) == 10
    legal = []
    pairs = 0
    witnesses = 0
    for n in n_values:
        legal.extend(legal_substrates(n))
    for sub in legal:
        for tt in tables:
            pairs += 1
            if hms3(tt, sub["succ"], sub["brw"]) is not None:
                witnesses += 1
    return legal, pairs, witnesses


def primary_witness():
    """SPEC section 2.4: n=3 W_ms* (r(2)={0,1}, r(0)=r(1)={2}),
    Phi = h AND NOT o, h0=1, k=2."""
    from .substrate import successors
    graph = frozenset({(2, 0), (2, 1), (0, 2), (1, 2)})
    succ = successors(graph, 3, directed=True)
    tt = MODES["and_latch"]
    w = hms3(tt, succ, br_w_witnesses(succ))
    return succ, w


def boundary_demo_n2(s_bar=1.0):
    """Relax density filter at n=2: exhibit BR-W + H-MS3.

    Shows the 'minimum cost n=3' statement is B-box-relative.
    """
    tables = biessential_tables()
    found = []
    for sub in legal_substrates(2, s_bar=s_bar, k_max=K_MAX):
        for tt in tables:
            w = hms3(tt, sub["succ"], sub["brw"])
            if w is not None:
                found.append((sub["directed"], sub["loop_on"],
                              sorted(sub["graph"]), tt))
    return found


if __name__ == "__main__":
    succ, w = primary_witness()
    print("primary:", w)
    legal, pairs, witnesses = campaign()
    print(f"campaign: legal={len(legal)}, pairs={pairs}, H-MS3={witnesses}")
    relaxed = boundary_demo_n2()
    print(f"n=2 with density relaxed: {len(relaxed)} witness pairs")
