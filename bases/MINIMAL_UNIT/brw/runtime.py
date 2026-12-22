"""BR-W reference cell runtime (counter mode).

Spec: docs/RUNTIME_SPEC_v1.0.md

One object, four methods. update is the counter permutation pair
(phi0 = id, phi1 = +1 mod 3); delta is the readout quotient; reset is
the sole forgetting mechanism, on an orthogonal epoch line and with no
event parameter, so it cannot be invoked as an update.

Pure stdlib, no RNG.
"""


class Cell:
    __slots__ = ("_h",)

    def __init__(self, h=0):
        assert 0 <= h <= 2, "h must be in Z3"
        self._h = h

    @property
    def h(self):
        return self._h

    def update(self, o):
        """phi_o: o=0 identity, o=1 add one mod 3. Both are permutations."""
        assert o in (0, 1), "o must be a binary event"
        self._h = (self._h + o) % 3
        return self._h

    def delta(self, other):
        """Readout quotient (h - other.h) mod 3.

        For two cells under identical updates this is an exact motion
        invariant; it never decays.
        """
        return (self._h - other._h) % 3

    def reset(self):
        """Epoch reset: collapse to h0=0. Counter's only return path.

        Deliberately takes no event argument, so it is mechanically
        distinct from update(); it is driven by the epoch clock, not by
        an event.
        """
        self._h = 0
        return self._h
