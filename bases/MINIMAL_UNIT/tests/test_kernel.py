"""Tests for the general-n kernel and its contact points.

Run from project root: python -B tests/test_kernel.py
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import brw  # noqa: E402

FAILS = []


def check(name, cond):
    print(f"{'PASS' if cond else 'FAIL'}  {name}")
    if not cond:
        FAILS.append(name)


# 1. derangement numbers
check("D_1=0", brw.kernel.derangement_number(1) == 0)
check("D_2=1", brw.kernel.derangement_number(2) == 1)
check("D_3=2", brw.kernel.derangement_number(3) == 2)
check("D_4=9", brw.kernel.derangement_number(4) == 9)

# 2. enumeration matches closed form at every n tested
for n, expect in {1: (1, 0, 0), 2: (4, 2, 2), 3: (36, 30, 12), 4: (576, 552, 216)}.items():
    rec = brw.kernel.verify(n)
    check(f"n={n} counts {expect}, enum matches formula",
          rec["match"] and rec["P"][0] == expect[0]
          and rec["R"][0] == expect[1] and rec["U"][0] == expect[2])

# 3. event-blind count is n! on each layer
for n in (2, 3, 4):
    p, r, _ = brw.kernel.counts_formula(n)
    check(f"n={n} event-blind = P-R = n!", p - r == (p and len(brw.kernel.permutation_list(n))))

# 4. contact: kernel n=3 == cell.py 36/252/30
cell_rec = brw.cell.verify_counts()
p3, r3, u3, _ = brw.kernel.counts_enumerated(3)
check("kernel P=36 matches cell strong=36", p3 == cell_rec["strong"])
check("kernel R=30", r3 == 30)
check("kernel U=12", u3 == 12)

# 5. contact: kernel n=2 R truth tables = {XOR, XNOR} subset of v0.1 10-set
_, _, _, sets2 = brw.kernel.counts_enumerated(2)
tts = {(a[0], b[0], a[1], b[1]) for a, b in sets2["R"]}
biessential = set()
from itertools import product as iproduct  # noqa: E402
for bits in iproduct((0, 1), repeat=4):
    h_ess = bits[0] != bits[2] or bits[1] != bits[3]
    o_ess = bits[0] != bits[1] or bits[2] != bits[3]
    if h_ess and o_ess:
        biessential.add(bits)
check("Z2 R = {XOR, XNOR}", tts == {(0, 1, 1, 0), (1, 0, 0, 1)})
check("Z2 R subset of v0.1 10 essential", tts <= biessential)

# 6. contact: runtime counter rule is kernel R at n=3
counter = brw.cell.counter_rule()
check("counter rule is kernel R at n=3", brw.kernel.is_R(counter))
check("counter rule is also U (h != h+1 everywhere)", brw.kernel.is_U(counter))

# 7. predicates reject non-permutations
check("non-permutation pair not P", not brw.kernel.is_P(((0, 0, 1), (1, 2, 0))))
check("event-blind pair not R", not brw.kernel.is_R((brw.cell.IDENTITY, brw.cell.IDENTITY)))

print()
if FAILS:
    print(f"{len(FAILS)} FAILURES: {FAILS}")
    sys.exit(1)
print("ALL KERNEL TESTS PASS")
