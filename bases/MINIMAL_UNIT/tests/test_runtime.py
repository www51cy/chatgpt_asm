"""Protocol tests for the BR-W reference cell runtime.

Spec: docs/RUNTIME_SPEC_v1.0.md
Run from project root: python -B tests/test_runtime.py
Deterministic, no RNG.
"""

import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

import brw  # noqa: E402
from brw.runtime import Cell  # noqa: E402

FAILS = []


def check(name, cond):
    print(f"{'PASS' if cond else 'FAIL'}  {name}")
    if not cond:
        FAILS.append(name)


def reset_accepts_no_event():
    import inspect

    params = [p for p in inspect.signature(Cell.reset).parameters if p != "self"]
    return len(params) == 0


def protocol_trace():
    A, B = Cell(0), Cell(1)
    trace = []
    for o in (0, 1, 1, 0):          # identical events on both branches
        A.update(o)
        B.update(o)
        trace.append((A.h, B.h, A.delta(B)))
    return tuple(trace)


def expect_raises(name, fn, exc):
    try:
        fn()
        check(name, False)
    except exc:
        check(name, True)
    except Exception:  # noqa: BLE001
        check(name, False)


# 1. rule is R-valid: both permutations and phi0 != phi1
phi0, phi1 = brw.cell.counter_rule()
check("counter phi0 is permutation", brw.cell.is_permutation(phi0))
check("counter phi1 is permutation", brw.cell.is_permutation(phi1))
check("counter is R (not event-blind)", phi0 != phi1)
check("counter rule R-predicate strong", brw.cell.strong((phi0, phi1)))

# 2. construction/update invariants
expect_raises("h out of range rejected", lambda: Cell(5), AssertionError)
expect_raises("event not in {0,1} rejected", lambda: Cell().update(2), AssertionError)
check("initial h=0", Cell().h == 0)

# 3. update semantics: phi0 = id, phi1 = +1
c = Cell(0)
c.update(0)
check("phi0 keeps state", c.h == 0)
c.update(1)
check("phi1 adds one", c.h == 1)
c.update(1)
c.update(1)
check("phi1 wraps mod 3", c.h == 0)

# 4. delta semantics
check("delta diagonal = 0", Cell(2).delta(Cell(2)) == 0)
check("delta(Cell(0), Cell(1)) = 2", Cell(0).delta(Cell(1)) == 2)
check("delta(Cell(1), Cell(0)) = 1", Cell(1).delta(Cell(0)) == 1)

# 5. EXACT motion invariant: after a fork, both branches under identical
# continuation events satisfy delta(t) = delta(0) for all t (SPEC 2.3 table).
a, b = Cell(0), Cell(1)        # fork: branch A carried event 0, B event 1
d0 = a.delta(b)
check("fork delta(0) = 2", d0 == 2)
held = True
table = {  # continuation word -> expected (hA, hB), from CELL_SPEC 2.3
    (0, 0): (0, 1),
    (0, 1): (1, 2),
    (1, 0): (1, 2),
    (1, 1): (2, 0),
}
for word, expect_pair in table.items():
    x, y = Cell(0), Cell(1)
    for o in word:             # SAME events on both branches
        x.update(o)
        y.update(o)
    held = held and x.delta(y) == d0 and (x.h, y.h) == expect_pair
check("delta conserved under identical continuation (exact invariant)", held)

# 6. delta seeds next cell: three classes map to distinguishable end states
ends = set()
for cls in (0, 1, 2):
    nxt = Cell(cls)          # delta value seeds initial state
    for _ in range(3):       # evolve B for 3 steps
        nxt.update(1)
    ends.add(nxt.h)
check("three delta classes -> three distinct B end states", len(ends) == 3)

# 7. reset: only forgetting mechanism, no event parameter
r = Cell(2)
r.reset()
check("reset collapses to 0", r.h == 0)
check("reset takes no event arg", reset_accepts_no_event())
# reset then counter can record a fresh fork
r.update(1)
check("recording works after reset", r.h == 1)

# 8. full completion protocol: fork -> conserve -> seed -> clock reset -> round 2
def run_protocol():
    A, B = Cell(0), Cell(1)
    base = A.delta(B)
    for o in (0, 1, 1):          # identical continuation on both branches
        A.update(o)
        B.update(o)
        assert A.delta(B) == base
    seeded = Cell(A.delta(B))
    seeded.update(1)
    A.reset()
    B.reset()
    assert A.h == 0 and B.h == 0
    A2, B2 = Cell(0), Cell(1)   # second-round fork
    return A2.delta(B2) == 2 and seeded.h in (0, 1, 2)

check("completion protocol runs clean", run_protocol())

# 9. determinism: byte-identical rerun
check("protocol rerun byte-identical", protocol_trace() == protocol_trace())


print()
if FAILS:
    print(f"{len(FAILS)} FAILURES: {FAILS}")
    sys.exit(1)
print("ALL RUNTIME TESTS PASS")
