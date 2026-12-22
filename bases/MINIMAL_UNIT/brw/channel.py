"""BR-W Pair Channel (PAIR_CHANNEL_FORMATION v0.1 / spec-sealed).

The dual-seeding relation materialized as an apparatus object:

  phase 1: an upstream pair of state tracks (rules rA, rB) is driven by a
           shared prefix word; readout is a pair of deltas in Z3^2, each
           taken against the phase-start reference state (v1.1 scalar
           readout, componentwise);
  seeding: tau_pair(a, b) = (a, b) injects the two components as the
           INITIAL states of the two downstream tracks;
  phase 2: the downstream pair (rules rC, rD) is driven by the shared
           continuation; output is a pair in Z3^2.

This is a two-phase relation, not a four-fold synchronous product:
upstream track states are not held by the downstream tracks, and seeding
is initial-state injection. Rules are identified by their index in the
sealed ordering of the 36 strong rules.

Terminology: "strong" is cell.strong (R(k<=2): all length-1..2 composites
injective). The sealed table below is constructed in the permutation-pair
form (S3 x S3) — a different but coextensive definition; the equivalence
is proven exhaustively by cell.verify_counts()["strong_iff_both_
permutations"] and cross-checked in tests/test_channel.py.

Pure stdlib, no RNG.
"""

from .cell import permutations

# Sealed rule table, built as S3 x S3 permutation pairs (= cell.strong's
# extension by the equivalence noted above). Index order is spec-sealed;
# do not reorder.
_PERM_PAIRS = [(p0, p1) for p0 in permutations() for p1 in permutations()]
NRULES = len(_PERM_PAIRS)


def strong_rules():
    """The 36 strong rules (cell.strong) in sealed index order."""
    return list(_PERM_PAIRS)


def rule(index):
    return _PERM_PAIRS[index]


def _drive(mapping_pair, word, h0):
    h = h0
    for b in word:
        h = mapping_pair[b][h]
    return h


def _canon(outs):
    labels, nxt = {}, 0
    out = []
    for o in outs:
        if o not in labels:
            labels[o] = nxt
            nxt += 1
        out.append(labels[o])
    return tuple(out)


def words(length):
    return [tuple((n >> (length - 1 - i)) & 1 for i in range(length))
            for n in range(2 ** length)]


class PairChannel:
    """Four tracks, two phases. Upstream/downstream are distinct objects."""

    __slots__ = ("ra", "rb", "rc", "rd", "_up", "_down", "_ref")

    def __init__(self, upstream, downstream):
        ra, rb = upstream
        rc, rd = downstream
        for r in (ra, rb, rc, rd):
            if not 0 <= r < NRULES:
                raise ValueError("rule index out of sealed range: %r" % r)
        self.ra, self.rb = ra, rb
        self.rc, self.rd = rc, rd
        self.reset()

    def reset(self):
        """Epoch reset: all tracks and phase-start references return to 0."""
        self._up = [0, 0]
        self._down = [0, 0]
        self._ref = [0, 0]

    # ---- phases ----------------------------------------------------------

    def phase1(self, prefix):
        """Drive both upstream tracks from the reference over the prefix."""
        self._up[0] = _drive(_PERM_PAIRS[self.ra], prefix, self._ref[0])
        self._up[1] = _drive(_PERM_PAIRS[self.rb], prefix, self._ref[1])
        return self

    def readout(self):
        """Pair of scalar deltas (h - phase-start reference) mod 3."""
        return ((self._up[0] - self._ref[0]) % 3,
                (self._up[1] - self._ref[1]) % 3)

    def phase2(self, continuation, seed=None):
        """Seed the two downstream tracks componentwise (initial-state
        injection), then drive both over the continuation."""
        if seed is None:
            seed = self.readout()
        self._down[0] = _drive(_PERM_PAIRS[self.rc], continuation, seed[0])
        self._down[1] = _drive(_PERM_PAIRS[self.rd], continuation, seed[1])
        return tuple(self._down)

    def run(self, word, p):
        """Full word with split at p; returns the output pair (reset first)."""
        if not 1 <= p <= 3:
            raise ValueError("split p must be 1..3")
        self.reset()
        prefix, continuation = word[:p], word[p:]
        self.phase1(prefix)
        return self.phase2(continuation)

    # ---- mechanical gates (A'/B') ---------------------------------------

    def contract_A(self):
        """A': every one of the 9 pair seeds gives total trajectories.

        Strong rules are permutation pairs, so the transition is total at
        every state; witness this over all seeds and words of length <= 3.
        """
        for length in (0, 1, 2, 3):
            for w in words(length):
                for a in (0, 1, 2):
                    for b in (0, 1, 2):
                        _drive(_PERM_PAIRS[self.rc], w, a)
                        _drive(_PERM_PAIRS[self.rd], w, b)
        return True

    def contract_B(self):
        """B': distinct pair seeds stay distinct through any continuation
        (length <= 2): the seed->output map is a permutation of Z3^2."""
        for length in (0, 1, 2):
            for w in words(length):
                seen = set()
                for a in (0, 1, 2):
                    ca = _drive(_PERM_PAIRS[self.rc], w, a)
                    for b in (0, 1, 2):
                        pair = (ca, _drive(_PERM_PAIRS[self.rd], w, b))
                        if pair in seen:
                            return False
                        seen.add(pair)
        return True

    # ---- C' over the 16 length-4 words ----------------------------------

    def output_partition(self, p):
        """Canonical partition Q over the 16 words at split p."""
        outs = [self.run(w, p) for w in words(4)]
        return _canon(outs), tuple(outs)

    def refines(self, canonical_partition, p):
        """C': Q refines the given canonical class partition P."""
        q, _ = self.output_partition(p)
        groups = {}
        for i, label in enumerate(q):
            g = groups.setdefault(label, set())
            g.add(canonical_partition[i])
            if len(g) > 1:
                return False
        return True
