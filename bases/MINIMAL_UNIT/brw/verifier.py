"""BR-W Program Legality Verifier (PROGRAM_LEGALITY_VERIFIER_FORMATION v0.1).

Given a candidate two-rail chain and a target sub-instruction, mechanically
decide whether it is a legal staged program under the SEALED staged
correctness criterion (PROGRAM_COMPOSITION_FORMATION §4.2, per-rail honesty
convention), and on ACCEPT execute it.

Input object (contract §2): candidate X = (split, chain_a, chain_b, target,
walk?).  split is one of the 7 multi-cell splits of L=4; chains hold rule
indices (0-35, sealed strong_rules() order), cell i consuming segment i
(MSB first); target is a class index (0-25, sealed class order); walk is an
optional 4-bit word.

Verdict (contract §3, ordered, exhaustive, mutually exclusive):
  ACCEPT  — every boundary pair-honest set nonempty and target in T
  V-k     — smallest boundary k with empty pair-honest set
  V-T0    — boundaries pass but the joint terminal refines no class (T empty)
  V-T1    — boundaries pass, T nonempty, target not in T
  V-F0..4 — format rejections (bad split / chain length / rule index /
            target range / walk shape), checked before legality.

The 26 class partitions are supplied by the caller (the machine judges
relative to the sealed partitions; it carries no data of its own).
Pure stdlib, no RNG; the verdict is a pure function of input + partitions.
"""

from dataclasses import dataclass, field
from itertools import product

from .channel import strong_rules, words

_RULES = strong_rules()
_W16 = words(4)

SPLITS = ((1, 3), (2, 2), (3, 1), (1, 1, 2), (1, 2, 1), (2, 1, 1),
          (1, 1, 1, 1))
PAIRS120 = tuple((n, k) for n in range(16) for k in range(n + 1, 16))


@dataclass(frozen=True)
class Verdict:
    """code: 'ACCEPT' | 'V-1' | 'V-2' | 'V-3' | 'V-T0' | 'V-T1' |
    'V-F0'..'V-F4'.  certificate: canonical JSON-serializable dict."""
    code: str
    certificate: dict = field(default_factory=dict)

    @property
    def accepted(self):
        return self.code == "ACCEPT"


def _canon(labels):
    m, nxt, out = {}, 0, []
    for x in labels:
        if x not in m:
            m[x] = nxt
            nxt += 1
        out.append(m[x])
    return tuple(out)


def _rail_eval(chain, segs):
    """boundary carried values (raw, per prefix, lexicographic) + raw
    terminal values over the 16 words. Per-word reset h0=0, raw passing."""
    bounds, acc = [], 0
    for k in range(len(segs) - 1):
        acc += segs[k]
        vals = []
        for q in product((0, 1), repeat=acc):
            h = 0
            pos = 0
            for cell, seg in zip(chain[:k + 1], segs[:k + 1]):
                for b in q[pos:pos + seg]:
                    h = _RULES[cell][b][h]
                pos += seg
            vals.append(h)
        bounds.append(tuple(vals))
    term = []
    for w in _W16:
        h = 0
        pos = 0
        for cell, seg in zip(chain, segs):
            for b in w[pos:pos + seg]:
                h = _RULES[cell][b][h]
            pos += seg
        term.append(h)
    return tuple(bounds), tuple(term)


class _ClassData:
    """Sealed-partition derivatives: S_c prefix block sets, per-class
    distinguishable prefix pairs, and BAD word-pair masks."""

    def __init__(self, classes):
        if len(classes) != 26 or any(len(p) != 16 for p in classes):
            raise ValueError("classes must be 26 partitions of 16 words")
        self.classes = [tuple(p) for p in classes]
        self.bad = []
        for t in range(26):
            m = 0
            for idx, (n, k) in enumerate(PAIRS120):
                if classes[t][n] != classes[t][k]:
                    m |= 1 << idx
            self.bad.append(m)
        s = {}
        for c in range(26):
            for plen in (1, 2, 3):
                for q in product((0, 1), repeat=plen):
                    s[(c, plen, q)] = frozenset(
                        classes[c][n] for n, w in enumerate(_W16)
                        if w[:plen] == q)
        self.dist = {}
        for c in range(26):
            for plen in (1, 2, 3):
                prefs = list(product((0, 1), repeat=plen))
                self.dist[(c, plen)] = frozenset(
                    (i, j)
                    for i in range(len(prefs)) for j in range(i + 1, len(prefs))
                    if not (s[(c, plen, prefs[i])] & s[(c, plen, prefs[j])]))

    def honest(self, vals, plen):
        """classes c for which equal-carried prefixes are never
        c-distinguishable (per-rail honesty, contract sect.3)."""
        eq = frozenset(
            (i, j)
            for i in range(len(vals)) for j in range(i + 1, len(vals))
            if vals[i] == vals[j])
        mask = 0
        for c in range(26):
            if not (eq & self.dist[(c, plen)]):
                mask |= 1 << c
        return mask


def _eq_mask(part):
    m = 0
    for idx, (n, k) in enumerate(PAIRS120):
        if part[n] == part[k]:
            m |= 1 << idx
    return m


def _ss(mask):
    return [c for c in range(26) if mask >> c & 1]


def _format_check(split, chain_a, chain_b, target, walk):
    if tuple(split) not in SPLITS:
        return "V-F0"
    if len(chain_a) != len(split) or len(chain_b) != len(split):
        return "V-F1"
    if any(not isinstance(r, int) or r < 0 or r > 35
           for r in tuple(chain_a) + tuple(chain_b)):
        return "V-F2"
    if not isinstance(target, int) or target < 0 or target > 25:
        return "V-F3"
    if walk is not None and (len(walk) != 4
                             or any(b not in (0, 1) for b in walk)):
        return "V-F4"
    return None


def verify(split, chain_a, chain_b, target, classes, walk=None):
    """Judge candidate X against the sealed staged correctness criterion.

    split: one of SPLITS; chain_a/chain_b: rule-index tuples of len(split);
    target: class index 0..25; classes: the 26 sealed class partitions;
    walk: optional 4-bit word (iterable of 0/1) to execute on ACCEPT.
    Returns a Verdict with a canonical certificate dict.
    """
    split = tuple(split)
    chain_a, chain_b = tuple(chain_a), tuple(chain_b)
    fmt = _format_check(split, chain_a, chain_b, target, walk)
    base = {"split": list(split), "chain_a": list(chain_a),
            "chain_b": list(chain_b)}
    if fmt is not None:
        return Verdict(fmt, {**base, "verdict": fmt})

    data = _ClassData(classes)
    base["target"] = target
    b_a, t_a = _rail_eval(chain_a, split)
    b_b, t_b = _rail_eval(chain_b, split)

    honest_pair, honest_a, honest_b = [], [], []
    acc = 0
    for k in range(len(split) - 1):
        acc += split[k]
        ha = data.honest(b_a[k], acc)
        hb = data.honest(b_b[k], acc)
        honest_a.append(_ss(ha))
        honest_b.append(_ss(hb))
        hp = ha & hb
        honest_pair.append(_ss(hp))
        if not hp:
            return Verdict("V-%d" % (k + 1), {
                **base, "verdict": "V-%d" % (k + 1),
                "failing_boundary": k + 1,
                "honest_a": honest_a, "honest_b": honest_b})

    q = _canon([(t_a[n], t_b[n]) for n in range(16)])
    e = _eq_mask(q)
    targets = [c for c in range(26) if not (e & data.bad[c])]
    cert = {**base, "honest": honest_pair, "joint": list(q),
            "targets": targets}
    if not targets:
        return Verdict("V-T0", {**cert, "verdict": "V-T0"})
    if target not in targets:
        return Verdict("V-T1", {**cert, "verdict": "V-T1"})

    p_t = data.classes[target]
    q2p = {}
    for n in range(16):
        q2p[q[n]] = p_t[n]
    cert["verdict"] = "ACCEPT"
    cert["refinement"] = {str(k_): v for k_, v in sorted(q2p.items())}
    if split == (1, 1, 2):
        cert["edges"] = [[c2, target] for c2 in honest_pair[-1]]
    rows = []
    for n in range(16):
        rows.append({"word": list(_W16[n]), "values": [t_a[n], t_b[n]],
                     "q_block": q[n], "p_block": p_t[n]})
    if walk is not None:
        w = tuple(walk)
        n = _W16.index(w)
        cert["execution"] = rows[n]
    else:
        cert["execution"] = rows
    return Verdict("ACCEPT", cert)
