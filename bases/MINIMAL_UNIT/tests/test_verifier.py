"""Tests for the BR-W Program Legality Verifier.

Spec: docs/PROGRAM_LEGALITY_VERIFIER_FORMATION_v0.1.md (pinned controls P1-P3,
N1-N6, format rejections, (1,3) census row from the Formation audit).
Run from project root: python -B tests/test_verifier.py
Deterministic, no RNG; sealed class partitions loaded from the committed
tmp/brw_behavior_merge_results.json.
"""

import json
import sys
from itertools import product
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from brw.verifier import verify, _canon, _rail_eval  # noqa: E402

CLASSES = [tuple(p) for p in json.load(
    open(PROJECT_ROOT / "tmp" / "brw_behavior_merge_results.json"))["classes"]]
FULL = list(range(26))
CORE20 = [c for c in range(26) if c not in (17, 18, 19, 22, 24, 25)]

FAILS = []


def check(name, cond):
    print(f"{'PASS' if cond else 'FAIL'}  {name}")
    if not cond:
        FAILS.append(name)


# ---- format rejections (contract sect.3, V-F0..V-F4) ------------------------
check("V-F0 bad split", verify((4,), (0,), (0,), 0, CLASSES).code == "V-F0")
check("V-F1 chain length", verify((1, 3), (2, 3, 1), (2, 8), 1, CLASSES).code == "V-F1")
check("V-F2 rule index", verify((1, 3), (2, 36), (2, 8), 1, CLASSES).code == "V-F2")
check("V-F3 target range", verify((1, 3), (2, 3), (2, 8), 26, CLASSES).code == "V-F3")
check("V-F4 walk shape", verify((1, 3), (2, 3), (2, 8), 1, CLASSES,
                                walk=(0, 1, 0)).code == "V-F4")

# ---- P1: sealed (1,3) class-1 witness ---------------------------------------
v = verify((1, 3), (2, 3), (2, 8), 1, CLASSES)
c = v.certificate
check("P1 ACCEPT", v.code == "ACCEPT")
check("P1 honest == [full]", c["honest"] == [FULL])
check("P1 targets == {1,3,4}", c["targets"] == [1, 3, 4])
check("P1 joint == P_1 (canon)", tuple(c["joint"]) == _canon(CLASSES[1]))
EXP_WALK_P1 = [(0, 0, 0, 0), (1, 1, 1, 1), (1, 2, 2, 2), (2, 0, 3, 3),
               (1, 1, 1, 1), (2, 2, 4, 4), (2, 0, 3, 3), (0, 1, 5, 5),
               (1, 2, 2, 2), (2, 0, 3, 3), (2, 1, 6, 6), (0, 2, 7, 7),
               (2, 0, 3, 3), (0, 1, 5, 5), (0, 2, 7, 7), (1, 0, 8, 8)]
got = [(r["values"][0], r["values"][1], r["q_block"], r["p_block"])
       for r in c["execution"]]
check("P1 execution table (16 words) == contract", got == EXP_WALK_P1)
vw = verify((1, 3), (2, 3), (2, 8), 1, CLASSES, walk=(0, 1, 0, 1))
check("P1 walk=0101 selects row 5",
      vw.certificate["execution"]["values"] == [2, 2]
      and vw.certificate["execution"]["q_block"] == 4)
check("P1 no edges key on (1,3)", "edges" not in c)

# ---- P2: (1,1,2) ACCEPT with edge registration ------------------------------
v = verify((1, 1, 2), (0, 0, 2), (0, 2, 10), 21, CLASSES)
c = v.certificate
check("P2 ACCEPT", v.code == "ACCEPT")
check("P2 honest == [full, core20]", c["honest"] == [FULL, CORE20])
check("P2 targets == {21}", c["targets"] == [21])
check("P2 edges == {(c2,21) : c2 in H2}",
      c["edges"] == [[c2, 21] for c2 in CORE20])
check("P2 joint blocks == contract",
      c["joint"] == [0, 1, 2, 3, 3, 2, 4, 5, 0, 1, 2, 3, 3, 2, 4, 5])
check("P2 refinement maps 6 q-blocks into P_21",
      len(c["refinement"]) == 6)

# ---- P3: (2,2) ACCEPT --------------------------------------------------------
v = verify((2, 2), (0, 2), (9, 9), 23, CLASSES)
check("P3 ACCEPT", v.code == "ACCEPT"
      and v.certificate["honest"] == [CORE20]
      and v.certificate["targets"] == [23])

# ---- N1..N6: REJECT taxonomy -------------------------------------------------
v = verify((3, 1), (0, 0), (0, 0), 0, CLASSES)
check("N1 V-1", v.code == "V-1" and v.certificate["failing_boundary"] == 1
      and v.certificate["honest_a"] == [[]] and v.certificate["honest_b"] == [[]])
v = verify((1, 2, 1), (0, 0, 0), (0, 8, 0), 0, CLASSES)
check("N2 V-2", v.code == "V-2" and v.certificate["honest_a"][1] == []
      and v.certificate["honest_b"][1] == [4])
v = verify((2, 1, 1), (0, 0, 0), (3, 0, 0), 0, CLASSES)
check("N3 V-2 (boundary 1 = core20 passes)", v.code == "V-2"
      and v.certificate["honest_a"][0] == CORE20)
v = verify((1, 1, 1, 1), (0, 0, 0, 0), (2, 3, 0, 0), 0, CLASSES)
check("N4 V-3 (boundaries 1,2 pass)", v.code == "V-3"
      and v.certificate["failing_boundary"] == 3)
v = verify((1, 1, 2), (0, 0, 0), (0, 0, 0), 0, CLASSES)
check("N5 V-T0", v.code == "V-T0" and v.certificate["targets"] == []
      and v.certificate["honest"] == [FULL, CORE20])
v = verify((1, 3), (2, 3), (2, 8), 5, CLASSES)
check("N6 V-T1 with targets == {1,3,4}",
      v.code == "V-T1" and v.certificate["targets"] == [1, 3, 4])

# ---- determinism (pure function of input + partitions) ----------------------
a = verify((1, 1, 2), (0, 0, 2), (0, 2, 10), 21, CLASSES)
b = verify((1, 1, 2), (0, 0, 2), (0, 2, 10), 21, CLASSES)
check("determinism (byte-identical certificates)",
      json.dumps(a.certificate, sort_keys=True)
      == json.dumps(b.certificate, sort_keys=True))

# ---- (1,3) census row (Formation audit sect.2): 72 ACCEPT / 828 V-T0 --------
sigs = {}
for chain in product(range(36), repeat=2):
    bounds, term = _rail_eval(chain, (1, 3))
    sig = (tuple(_canon(x) for x in bounds), _canon(term))
    sigs.setdefault(sig, chain)
chains = list(sigs.values())
# census categories are target-agnostic: a pair is ACCEPT-capable iff its T
# is nonempty (then any t in T ACCEPTs), otherwise V-T0 (V-1 never fires on
# (1,3): R1 vacuous).
cap = 0
for ca in chains:
    for cb in chains:
        if verify((1, 3), ca, cb, 0, CLASSES).certificate.get("targets"):
            cap += 1
check("(1,3) census: 30 sigs, 72 ACCEPT-capable / 828 V-T0 pairs",
      len(chains) == 30 and cap == 72
      and len(chains) ** 2 - cap == 828)

print(f"\n=== {'ALL PASS' if not FAILS else 'FAILURES: %s' % FAILS} ===")
sys.exit(1 if FAILS else 0)
