"""Protocol tests for the BR-W Pair Channel.

Spec: docs/PAIR_CHANNEL_FORMATION_v0.1.md
Run from project root: python -B tests/test_channel.py
Deterministic, no RNG, self-contained.
"""

import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from brw.channel import PairChannel, strong_rules, words  # noqa: E402
from brw.cell import all_rules, permutations, strong as cell_strong  # noqa: E402

FAILS = []


def check(name, cond):
    print(f"{'PASS' if cond else 'FAIL'}  {name}")
    if not cond:
        FAILS.append(name)


def expect_raises(name, fn, exc):
    try:
        fn()
        check(name, False)
    except exc:
        check(name, True)
    except Exception:  # noqa: BLE001
        check(name, False)


# sealed analytic witness for behavior class 1: upstream (2,2),
# downstream (3,8), split p=1
ANALYTIC_Q = [(0, 0), (1, 1), (1, 2), (2, 0), (1, 1), (2, 2), (2, 0),
              (0, 1), (1, 2), (2, 0), (2, 1), (0, 2), (2, 0), (0, 1),
              (0, 2), (1, 0)]

# 0. definitional cross-check: the sealed table is exactly the extension
# of cell.strong (R(k<=2)) over all 729 rules, and its index order is
# exactly permutations x permutations (the two coextensive definitions
# of "strong" must not drift apart)
check("sealed table == cell.strong extension (set)",
      set(strong_rules()) == {r for r in all_rules() if cell_strong(r)})
check("sealed table order == permutations x permutations",
      strong_rules() == [(p0, p1) for p0 in permutations()
                         for p1 in permutations()])

# 1. construction rejects indices outside the sealed 36-rule universe
expect_raises("bad upstream index rejected",
              lambda: PairChannel((36, 0), (0, 0)), ValueError)
expect_raises("bad split p rejected",
              lambda: PairChannel((0, 0), (0, 0)).run((0, 0, 0, 0), 4),
              ValueError)

# 2. phase 1 readout: pair of scalar deltas; tau_pair initial-state injection
ch = PairChannel((2, 2), (3, 8))
ch.phase1((0,))
check("readout after prefix 0", ch.readout() == (0, 0))
ch.phase1((1,))
check("readout after prefix 1", ch.readout() == (1, 1))

# 3. bit-for-bit reproduction of the analytic witness
app_q = [ch.run(w, 1) for w in words(4)]
check("apparatus q == analytic q", app_q == ANALYTIC_Q)
qpart, _ = ch.output_partition(1)
check("Q has 9 blocks", len(set(app_q)) == 9)

# canonical labels follow first appearance: 0,1,2,3,1,4,3,5,...
EXPECTED_QPART = (0, 1, 2, 3, 1, 4, 3, 5, 2, 3, 6, 7, 3, 5, 7, 8)
check("Q is the canonical 9-block partition", qpart == EXPECTED_QPART)

# 4. every function on the partition has a single context-free decoder:
# test the nine block point functions (answer 1 on one Q block)
def point_decoder_unique(block):
    decoder = {}
    for i, q in enumerate(app_q):
        a = 1 if qpart[i] == block else 0
        if q in decoder and decoder[q] != a:
            return False
        decoder[q] = a
    return 1 in decoder.values()


check("all block point functions single-decoder",
      all(point_decoder_unique(b) for b in range(9)))

# 5. C' gate: refines itself; an incompatible partition is rejected
check("refines own partition", ch.refines(qpart, 1))
check("refines a coarser partition", ch.refines((0,) * 16, 1))
bad = list(qpart)
bad[4] = 8                   # split words 1 and 4, which share one Q block
check("non-refinement rejected", not ch.refines(tuple(bad), 1))

# 6. A'/B' apparatus gates
check("contract A' (total trajectories)", ch.contract_A())
check("contract B' (9->9 through continuations)", ch.contract_B())

# 7. two-phase ownership: downstream holds only the phase-2 pair; a reset
# returns every track and reference to the epoch origin
ch.run(words(4)[15], 1)
ch.reset()
check("reset clears all tracks and refs",
      ch._up == [0, 0] and ch._down == [0, 0] and ch._ref == [0, 0])

# 8. determinism: byte-identical reruns
def trace():
    return [PairChannel((2, 2), (3, 8)).run(w, 1) for w in words(4)]


check("reruns byte-identical", trace() == trace())


print()
if FAILS:
    print(f"{len(FAILS)} FAILURES: {FAILS}")
    sys.exit(1)
print("ALL PAIR CHANNEL TESTS PASS")
