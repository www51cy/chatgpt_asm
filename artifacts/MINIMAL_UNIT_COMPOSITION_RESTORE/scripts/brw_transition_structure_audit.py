#!/usr/bin/env python3
"""INDEPENDENT AUDIT of PROGRAM_TRANSITION_STRUCTURE_FORMATION_v0.1.

Zero-import: does NOT import the brw package or any probe/regen script.
Alien code form, self-contained: regenerates the 36 strong rules as raw
permutation pairs (itertools order, NOT the sealed channel order), words as
plain integers with shift-based bit extraction, signatures rebuilt from
scratch, honesty tested with frozenset algebra, refinement tested with a
per-(equal-mask) memoized equivalence-pair test, edges as dict-of-sets.

Sole input: brw_behavior_merge_results.json (26 sealed class partitions).

Checks every sealed number of the Formation (graph facts, bridge, M1-M3
lemma chain, clustering) plus cross-Formation pins (268,596 witnesses,
26 per-target counts, 3,339 signatures), then adversarial injections:
  A  tampered class partition must break the witness count;
  B  inverted honesty gate must break the witness count;
  C  misplaced prefix level (hop-2 honesty against 1-bit sets) must break;
  F  consistent label permutation of all class partitions must leave the
     entire transition graph invariant.
"""
import itertools
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
P26 = [tuple(r) for r in json.load(open(HERE / "brw_behavior_merge_results.json"))["classes"]]

PERMS = list(itertools.permutations((0, 1, 2)))          # 6, alien order
RULES = [(a, b) for a in PERMS for b in PERMS]           # 36
assert len(RULES) == 36

CORE = frozenset([0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16,
                  20, 21, 23])
REST = frozenset([17, 18, 19, 22, 24, 25])
COREM = sum(1 << c for c in CORE)
RESTM = sum(1 << c for c in REST)
FULL = (1 << 26) - 1
M134 = (1 << 1) | (1 << 3) | (1 << 4)

SEALED_COUNTS = {0: 11664, 1: 2592, 2: 11664, 3: 58320, 4: 58320, 5: 1296,
                 6: 2592, 7: 2592, 8: 2592, 9: 1296, 10: 2592, 11: 1296,
                 12: 2592, 13: 2592, 14: 1296, 15: 2592, 16: 2592, 17: 11664,
                 18: 11664, 19: 11664, 20: 14904, 21: 5508, 22: 11664,
                 23: 14904, 24: 11664, 25: 11664}


def relabel_canon(seq):
    """First-occurrence relabeling (canonical partition form)."""
    tab, nxt, out = {}, 0, []
    for x in seq:
        if x not in tab:
            tab[x] = nxt
            nxt += 1
        out.append(tab[x])
    return tuple(out)


def signatures():
    """All distinct staged signatures over 36^3 rail chains, split (1,1,2),
    per-word reset at h=0, raw state passing."""
    seen = {}
    sigs = []
    for r1 in range(36):
        a1 = RULES[r1]
        v1 = (a1[0][0], a1[1][0])
        for r2 in range(36):
            a2 = RULES[r2]
            v2 = tuple(a2[b1][v1[b0]] for b0 in (0, 1) for b1 in (0, 1))
            for r3 in range(36):
                a3 = RULES[r3]
                term = []
                for n in range(16):
                    b0, b1, b2, b3 = (n >> 3) & 1, (n >> 2) & 1, (n >> 1) & 1, n & 1
                    term.append(a3[b3][a3[b2][v2[b0 * 2 + b1]]])
                sig = (v1, v2, relabel_canon(term))
                if sig not in seen:
                    seen[sig] = len(sigs)
                    sigs.append(sig)
    return sigs


def bit_iter(m):
    while m:
        b = m & (-m)
        yield b.bit_length() - 1
        m -= b


def compute_all(partitions, mode="normal", light=False):
    """Full staged-witness + transition computation. mode selects the
    hop-2 honesty gate: normal / inverted / misplaced (1-bit sets)."""
    k_of = [len(set(p)) for p in partitions]
    # prefix block sets
    s1 = [[frozenset(p[n] for n in range(16) if (n >> 3) & 1 == b)
           for b in (0, 1)] for p in partitions]
    s2 = [[frozenset(p[n] for n in range(16)
                     if ((n >> 3) & 1) * 2 + ((n >> 2) & 1) == q)
           for q in range(4)] for p in partitions]
    # BAD masks: unequal-label word pairs (bit n*16+k, n<k)
    bad = []
    for p in partitions:
        m = 0
        for n in range(16):
            for kk in range(n + 1, 16):
                if p[n] != p[kk]:
                    m |= 1 << (n * 16 + kk)
        bad.append(m)

    sigs = signatures()
    ns = len(sigs)
    assert ns == 3339, ns

    h1_all, h2_all, eq_all = [], [], []
    for v1, v2, term in sigs:
        m1 = 0
        for c in range(26):
            if v1[0] != v1[1] or (s1[c][0] & s1[c][1]):
                m1 |= 1 << c
        m2 = 0
        for c in range(26):
            conf = [(q, qq) for q in range(4) for qq in range(q + 1, 4)
                    if v2[q] == v2[qq]]
            if mode == "normal":
                ok = all(s2[c][q] & s2[c][qq] for q, qq in conf)
            elif mode == "inverted":
                ok = any(not (s2[c][q] & s2[c][qq]) for q, qq in conf)
            elif mode == "misplaced":
                # object misplacement: test hop-2 honesty against TERMINAL
                # word-level labels instead of prefix block sets — words
                # whose 2-bit prefixes carry equal hop-2 values must share
                # the class label (wrong object at the intermediate hop).
                ok = True
                for n in range(16):
                    pn = ((n >> 3) & 1) * 2 + ((n >> 2) & 1)
                    for kk in range(n + 1, 16):
                        pk = ((kk >> 3) & 1) * 2 + ((kk >> 2) & 1)
                        if v2[pn] == v2[pk] and partitions[c][n] != partitions[c][kk]:
                            ok = False
                            break
                    if not ok:
                        break
            else:
                raise ValueError(mode)
            if ok:
                m2 |= 1 << c
        e = 0
        for n in range(16):
            for kk in range(n + 1, 16):
                if term[n] == term[kk]:
                    e |= 1 << (n * 16 + kk)
        h1_all.append(m1)
        h2_all.append(m2)
        eq_all.append(e)
    if mode == "normal":
        assert all(m == FULL for m in h1_all), "hop-1 not all-honest"

    witness = 0
    counts = Counter()
    shapes = Counter()
    edges = defaultdict(set)
    pred = {t: 0 for t in range(26)}
    mand = {t: FULL for t in range(26)}
    m1_viol = 0          # witness pairs whose h2 misses a core class
    m2_rest_pairs = 0    # witness pairs whose h2 contains a restricted class
    m2_rest_notfull = 0
    m3_full_pairs = 0    # witness pairs with h2 == FULL
    m3_viol = 0          # full-honest pairs targeting outside {1,3,4}
    cache = {}
    for i in range(ns):
        h2i, ei = h2_all[i], eq_all[i]
        for j in range(ns):
            h2 = h2i & h2_all[j]
            if not h2:
                continue
            e = ei & eq_all[j]
            tm = cache.get(e)
            if tm is None:
                tm = 0
                for t in range(26):
                    if not (e & bad[t]):
                        tm |= 1 << t
                cache[e] = tm
            if not tm:
                continue
            witness += 1
            shapes[h2] += 1
            if h2 & COREM != COREM:
                m1_viol += 1
            if h2 & RESTM:
                m2_rest_pairs += 1
                if h2 != FULL:
                    m2_rest_notfull += 1
            if h2 == FULL:
                m3_full_pairs += 1
                if tm & ~M134:
                    m3_viol += 1
            if light:
                continue
            for t in bit_iter(tm):
                counts[t] += 1
                pred[t] |= h2
                mand[t] &= h2
                for c in bit_iter(h2):
                    edges[c].add(t)
    return {
        "ns": ns, "witness": witness, "counts": counts, "shapes": shapes,
        "edges": edges, "pred": pred, "mand": mand, "k_of": k_of,
        "m1_viol": m1_viol, "m2_rest_pairs": m2_rest_pairs,
        "m2_rest_notfull": m2_rest_notfull, "m3_full_pairs": m3_full_pairs,
        "m3_viol": m3_viol, "h2_individual_core": all(
            (m & COREM) == COREM for m in h2_all),
        "s2": s2,
    }


def refines(x, y):
    g = {}
    for i, lx in enumerate(x):
        s = g.setdefault(lx, set())
        s.add(y[i])
        if len(s) > 1:
            return False
    return True


print("=== [0] input integrity pins (sealed 26 classes, sealed order) ===")
assert len(P26) == 26 and all(len(p) == 16 for p in P26)
for p in P26:
    labs = sorted(set(p))
    assert labs == list(range(len(labs))), "labels not contiguous from 0"
kd = Counter(len(set(p)) for p in P26)
assert kd == Counter({9: 15, 8: 4, 6: 5, 5: 2}), kd
blk0 = Counter(P26[0])
assert len(blk0) == 6 and min(blk0.values()) == 2
assert len(set(P26[1])) == 9
assert len(set(P26[3])) == 5 and len(set(P26[4])) == 5
assert any(sum(1 for x in P26[3] if x == lab) == 1 and P26[3][0] == lab
           for lab in set(P26[3])), "class3 singleton {0000} missing"
covers = {(i, j) for i in range(26) for j in range(26)
          if i != j and refines(P26[i], P26[j])}
assert covers == {(1, 3), (1, 4)}, covers
print("26 classes, len 16, contiguous labels; k dist {9:15,8:4,6:5,5:2}; "
      "class0 k=6 min-block 2; class1 k=9; class3 singleton {0000}; "
      "covers {(1,3),(1,4)}: ALL PASS")

print("\n=== [1] main computation (normal gates) ===")
R = compute_all(P26)
print("distinct staged signatures:", R["ns"])
assert R["ns"] == 3339
print("staged witness pairs:", R["witness"])
assert R["witness"] == 268596
assert dict(R["counts"]) == SEALED_COUNTS, "per-target counts differ"
print("per-target counts: 26/26 match PROGRAM_COMPOSITION sealed values")

print("\n=== [2] Formation section 2: transition graph facts ===")
shapes = R["shapes"]
assert len(shapes) == 2, shapes
assert shapes[FULL] == 95904 and shapes[COREM] == 172692
assert 95904 + 172692 == 268596
print("hop-2 honest-set shapes: exactly two — all-26 x95904, "
      "core-20 x172692: PASS")
edges = R["edges"]
total_edges = sum(len(v) for v in edges.values())
assert total_edges == 538, total_edges
print("edges: 538/676 PASS")
outdeg = {c: len(edges.get(c, ())) for c in range(26)}
assert all(outdeg[c] == 26 for c in CORE)
assert all(outdeg[c] == 3 and edges[c] == {1, 3, 4} for c in REST)
selfloops = {c for c in range(26) if c in edges.get(c, ())}
assert selfloops == CORE
print("out-degree: 20 core x26 (self-looped), 6 restricted x3 -> {1,3,4} "
      "exactly, no restricted self-loop: PASS")
indeg = Counter()
for c, ts in edges.items():
    for t in ts:
        indeg[t] += 1
assert all(indeg[t] == 26 for t in (1, 3, 4))
assert all(indeg[t] == 20 for t in range(26) if t not in (1, 3, 4))
print("in-degree: targets {1,3,4}=26, other 23 targets=20 "
      "(26/26 reachable): PASS")
pred, mand = R["pred"], R["mand"]
assert pred[1] == FULL and mand[1] == FULL
assert pred[3] == FULL and pred[4] == FULL
assert mand[3] == COREM and mand[4] == COREM
for t in range(26):
    if t not in (1, 3, 4):
        assert pred[t] == COREM and mand[t] == COREM, t
print("pred/mand: t=1 full/full; t=3,4 full/core; other 23 core/core: PASS")

print("\n=== [3] Formation section 3: no special bridge ===")
for t in sorted(REST):
    assert pred[t] == COREM and not (pred[t] & RESTM)
for c in sorted(CORE):
    assert all(c in bit_iter(0) or (pred[t] >> c) & 1 for t in REST)
print("every one of the 20 core classes individually bridges ALL 6 "
      "restricted targets; no restricted class appears in any restricted "
      "target's pred: PASS")
print("minimum bridge cover = 1 (constructive: any single core class)")

print("\n=== [4] Formation section 4: mechanism compression ===")
s2 = R["s2"]
dgraph = {}
for c in range(26):
    dgraph[c] = frozenset(
        (q, qq) for q in range(4) for qq in range(q + 1, 4)
        if not (s2[c][q] & s2[c][qq]))
CYCLE = frozenset({(0, 1), (0, 2), (1, 3), (2, 3)})
for c in sorted(CORE):
    assert dgraph[c] == frozenset(), c
for c in sorted(REST):
    assert dgraph[c] == CYCLE, (c, dgraph[c])
def unlabeled(g):
    best = None
    for perm in itertools.permutations(range(4)):
        gg = tuple(sorted((perm[a], perm[b]) for a, b in g))
        if best is None or gg < best:
            best = gg
    return best
clusters = defaultdict(set)
for c in range(26):
    clusters[unlabeled(dgraph[c])].add(c)
assert len(clusters) == 2
assert frozenset(clusters[()]) == CORE or frozenset(
    clusters[unlabeled(frozenset())]) == CORE
assert clusters[unlabeled(frozenset())] == CORE
assert clusters[unlabeled(CYCLE)] == REST
print("level-2 distinguishability graphs: 20 core classes EMPTY, "
      "6 restricted classes the SAME labeled 4-edge cycle "
      "{(0,1),(0,2),(1,3),(2,3)} over prefixes [00,01,10,11]; "
      "exactly 2 unlabeled clusters: PASS")
assert R["h2_individual_core"], "some signature individually dishonest to core"
assert R["m1_viol"] == 0
print("M1: every core class honest in EVERY one of 268,596 witness pairs "
      "(and in every individual signature's hop-2 honest set): PASS")
assert R["m2_rest_pairs"] == 95904 and R["m2_rest_notfull"] == 0
print("M2: restricted classes appear in exactly 95,904 witness pairs, "
      "ALL of them all-26 honest shape: PASS")
assert R["m3_full_pairs"] == 95904 and R["m3_viol"] == 0
print("M3: all 95,904 all-26-shape witness pairs target only {1,3,4}: PASS")
assert all(R["k_of"][c] == 9 for c in REST)
print("registered property: 6 restricted classes all k=9: PASS")
print("corollary chain M2+M3 => restricted out-edges subset {1,3,4}, "
      "no self-loop, strict self-failure: mechanically closed")

print("\n=== [5] known positive / negative controls ===")
assert edges[17] == {1, 3, 4} and 1 in edges[17]      # positive edge
for neg in ((17, 17), (17, 0), (24, 25), (22, 22), (25, 4 - 4)):
    assert neg[1] not in edges.get(neg[0], ()), neg
print("positive: edge 17->1 witnessed; negatives: 17->17, 17->0, 24->25, "
      "22->22, 25->0 all absent: PASS")

print("\n=== [6] adversarial injections ===")
tampered = [list(p) for p in P26]
tampered[17][5] = max(tampered[17]) + 1
RA = compute_all([tuple(p) for p in tampered], light=True)
print("A tampered class-17 partition: witness", RA["witness"],
      "(sealed 268596)")
assert RA["witness"] != 268596
RB = compute_all(P26, mode="inverted", light=True)
print("B inverted honesty gate: witness", RB["witness"])
assert RB["witness"] != 268596
RC = compute_all(P26, mode="misplaced", light=True)
print("C misplaced prefix level: witness", RC["witness"])
assert RC["witness"] != 268596
PI = [0, 2, 1, 3, 4, 5, 6, 7, 8, 9]                      # swap labels 1<->2
perm_p = [tuple(PI[x] for x in p) for p in P26]
RF = compute_all(perm_p)
assert RF["witness"] == 268596
assert {c: set(ts) for c, ts in RF["edges"].items()} == \
       {c: set(ts) for c, ts in edges.items()}
print("F label permutation of all class partitions: witness unchanged, "
      "edge set identical (partition-intrinsic): PASS")

print("\nTRANSITION STRUCTURE AUDIT: ALL CHECKS PASS")
