#!/usr/bin/env python3
"""Recompute staged witnesses; validate sealed PROGRAM_COMPOSITION numbers.
Convention (pinned by 105 + 3339 dual check): per-word reset, raw state
passing; staged signature = (RAW hop1 values over 2 prefixes, RAW hop2
values over 4 prefixes, canon terminal partition over the 16 words).
Honesty tests use value equality (raw vs canon indistinguishable there);
pair target test uses the joint equal-mask, likewise label-free.

Pair target test without canon: E_a & E_b & BAD_t == 0, where
E_x = 256-bit mask of word pairs (n,m) with x[n]==x[m],
BAD_t = 256-bit mask of word pairs with P_t[n]!=P_t[m].
"""
import json
import sys
from pathlib import Path
from collections import Counter
from itertools import product

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from brw.channel import strong_rules, words  # noqa: E402

RULES = strong_rules()
W16 = words(4)
P = [tuple(p) for p in json.load(open(Path(__file__).parent / "brw_behavior_merge_results.json"))["classes"]]


def canon(labels):
    m, nxt, out = {}, 0, []
    for x in labels:
        if x not in m:
            m[x] = nxt
            nxt += 1
        out.append(m[x])
    return tuple(out)


def rail_hops(chain):
    r1, r2, r3 = (RULES[c] for c in chain)
    h1 = [r1[b][0] for b in (0, 1)]
    h2 = [[r2[b][h1[q0]] for b in (0, 1)] for q0 in (0, 1)]
    term = []
    for w in W16:
        h = h2[w[0]][w[1]]
        h = r3[w[2]][h]
        h = r3[w[3]][h]
        term.append(h)
    return tuple(h1), tuple(h2[0] + h2[1]), tuple(term)


# ---- class data -------------------------------------------------------------
BAD = []
for t in range(26):
    m = 0
    for n in range(16):
        for k in range(16):
            if P[t][n] != P[t][k]:
                m |= 1 << (n * 16 + k)
    BAD.append(m)

S = {}
for c in range(26):
    for plen in (1, 2):
        for q in product((0, 1), repeat=plen):
            S[(c, plen, q)] = frozenset(
                P[c][n] for n, w in enumerate(W16) if w[:plen] == q)

PREF1 = [(0,), (1,)]
PREF2 = [(0, 0), (0, 1), (1, 0), (1, 1)]
PAIRS1 = [(0, 1)]
PAIRS2 = [(i, j) for i in range(4) for j in range(i + 1, 4)]


def honest_bitset(vals, prefs, plen, pairs):
    mask = 0
    for c in range(26):
        ok = True
        for i, j in pairs:
            if vals[i] == vals[j] and not (
                    S[(c, plen, prefs[i])] & S[(c, plen, prefs[j])]):
                ok = False
                break
        if ok:
            mask |= 1 << c
    return mask


# ---- signatures --------------------------------------------------------------
sig_index = {}
H1, H2, RAWT = [], [], []
for r1 in range(36):
    for r2 in range(36):
        for r3 in range(36):
            hop1, hop2, term = rail_hops((r1, r2, r3))
            sig = (hop1, hop2, canon(term))
            if sig not in sig_index:
                sig_index[sig] = len(H1)
                H1.append(honest_bitset(hop1, PREF1, 1, PAIRS1))
                H2.append(honest_bitset(hop2, PREF2, 2, PAIRS2))
                RAWT.append(term)

NS = len(H1)
print("distinct staged signatures:", NS)
assert NS == 3339, NS
assert all(h == (1 << 26) - 1 for h in H1), "hop-1 not all-honest"
print("hop-1 all-honest for 26 classes: True")
print("distinct terminal scalar partitions (canon):", len({canon(t) for t in RAWT}))

EA = []
for t in RAWT:
    m = 0
    for n in range(16):
        for k in range(n + 1, 16):
            if t[n] == t[k]:
                b = (1 << (n * 16 + k)) | (1 << (k * 16 + n))
                m |= b
    EA.append(m)

# ---- pair enumeration --------------------------------------------------------
witness = 0
count = Counter()
strict = 0
ex = None
for i in range(NS):
    hi2 = H2[i]
    ei = EA[i]
    hi1 = H1[i]
    for j in range(NS):
        h2 = hi2 & H2[j]
        if not h2:
            continue
        h1 = hi1 & H1[j]
        if not h1:
            continue
        e = ei & EA[j]
        t = 0
        for k in range(26):
            if not (e & BAD[k]):
                t |= 1 << k
        if not t:
            continue
        witness += 1
        strict |= t & h1 & h2
        m = t
        while m:
            b = m & (-m)
            count[b.bit_length() - 1] += 1
            m -= b
        if i == 0 and j == 41:
            ex = (h1, h2, t)

print("staged witness pairs:", witness)
assert witness == 268596, witness
if ex is not None:
    h1s, h2s, ts = ex
    print("example pair (0,41): c1=%s c2=%s T=%s" % (
        sorted(c for c in range(26) if h1s >> c & 1),
        sorted(c for c in range(26) if h2s >> c & 1),
        sorted(c for c in range(26) if ts >> c & 1)))
else:
    print("example pair (0,41): NOT a witness pair under this sig order")
print("per-target counts:", dict(sorted(count.items())))
print("count multiset:", dict(sorted(Counter(count.values()).items())))
print("strict pass:", sorted(c for c in range(26) if strict >> c & 1))
print("strict fail:", sorted(c for c in range(26) if not (strict >> c & 1)))

# sealed per-index pins (JSON is in sealed class order)
SEALED_COUNTS = {0: 11664, 1: 2592, 2: 11664, 3: 58320, 4: 58320, 5: 1296,
                 6: 2592, 7: 2592, 8: 2592, 9: 1296, 10: 2592, 11: 1296,
                 12: 2592, 13: 2592, 14: 1296, 15: 2592, 16: 2592, 17: 11664,
                 18: 11664, 19: 11664, 20: 14904, 21: 5508, 22: 11664,
                 23: 14904, 24: 11664, 25: 11664}
SEALED_FAIL = {17, 18, 19, 22, 24, 25}
assert dict(count) == SEALED_COUNTS, "per-target counts differ from sealed"
assert {c for c in range(26) if not (strict >> c & 1)} == SEALED_FAIL
print("sealed per-index pins: ALL PASS")

json.dump({
    "per_target_counts": {str(k): v for k, v in sorted(count.items())},
    "strict_pass": sorted(c for c in range(26) if strict >> c & 1),
}, open(Path(__file__).parent / "brw_regen_staged_results.json", "w"))
import pickle
pickle.dump({"H1": H1, "H2": H2, "RAWT": RAWT},
            open(Path(__file__).parent / "brw_staged_sigs.pkl", "wb"))
print("STAGED REGEN DONE")
