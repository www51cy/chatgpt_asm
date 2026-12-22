"""Mechanical tests for the brw package.

Run from project root: python -B tests/test_brw.py
Deterministic, no RNG.
"""

import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

import brw  # noqa: E402

FAILS = []


def check(name, cond):
    if cond:
        print(f"PASS  {name}")
    else:
        print(f"FAIL  {name}")
        FAILS.append(name)


# 1. primary witness exact fields
succ, w = brw.primary_witness()
h0, detail = w
k, pa, pb, oa, ob, ha, hb, common = detail
check("primary h0=1", h0 == 1)
check("primary k=2", k == 2)
check("primary paths", pa == (2, 0, 2) and pb == (2, 1, 2))
check("primary outcomes", oa == (0, 0) and ob == (1, 0))
check("primary final h distinguishable", (ha, hb) == (1, 0))
check("primary common readout site=2", common == 2)

# 2. campaign counts reproduce D282 certificate
legal, pairs, witnesses = brw.campaign()
check("campaign legal substrates=61", len(legal) == 61)
check("campaign pairs=610", pairs == 610)
check("campaign H-MS3 witnesses=374", witnesses == 374)

# 3. legal per n under B-box
check("n=1 legal=0", len(brw.legal_substrates(1)) == 0)
check("n=2 legal=0", len(brw.legal_substrates(2)) == 0)
check("n=3 legal=61", len(brw.legal_substrates(3)) == 61)

# 4. n=2: 11 substrates pass A1+N1' but every BRW empty
pre_pass = 0
brw_nonempty = 0
for directed in (True, False):
    for loop_on in (True, False):
        for graph in brw.all_graphs(2, directed, loop_on):
            if brw.density_ok(graph, 2, directed, loop_on) and brw.no_isolate(graph, 2):
                pre_pass += 1
                s = brw.successors(graph, 2, directed)
                if brw.br_w_witnesses(s):
                    brw_nonempty += 1
check("n=2 A1+N1' passers=11", pre_pass == 11)
check("n=2 BRW graph witnesses=0 under B-box", brw_nonempty == 0)

# 5. boundary: relaxing density admits n=2 witnesses
relaxed = brw.boundary_demo_n2()
check("n=2 witnesses exist with density relaxed", len(relaxed) > 0)

# 6. history modes
tt = brw.MODES["and_latch"]
check("and_latch: (h=1,o=1)->0", brw.phi(tt, 1, 1) == 0)
check("and_latch: (h=1,o=0)->1", brw.phi(tt, 1, 0) == 1)
check("and_latch: zero stays zero", brw.phi(tt, 0, 0) == 0 and brw.phi(tt, 0, 1) == 0)
check("latch OR semantics",
      brw.phi(brw.MODES["latch"], 0, 1) == 1 and brw.phi(brw.MODES["latch"], 1, 0) == 1)
check("toggle XOR semantics",
      brw.phi(brw.MODES["toggle"], 0, 1) == 1 and brw.phi(brw.MODES["toggle"], 1, 1) == 0)
check("10 bi-essential truth tables", len(brw.biessential_tables()) == 10)
check("counter accumulates with cap",
      brw.counter_step(2, 1, cap=8) == 3 and brw.counter_step(8, 1, cap=8) == 8)

# 7. structural: hms3 returns None when no brw
check("hms3 None on empty brw list", brw.hms3(tt, succ, []) is None)

# 8. package identity
check("package import name is brw", brw.__name__ == "brw")

# 9. Cell algebra v1.0
rec = brw.cell.verify_counts()
check("cell 729 rules scanned", rec["n_rules"] == 729)
check("cell strong = 36", rec["strong"] == 36)
check("cell weak = 252", rec["weak"] == 252)
check("cell weak nonstrong = 216", rec["weak_nonstrong"] == 216)
check("cell strong iff both permutations",
      rec["strong_iff_both_permutations"] is True)
check("cell subgroup dist {1:1,2:9,3:8,6:18}",
      rec["subgroup_order_dist"] == {1: 1, 2: 9, 3: 8, 6: 18})
check("cell distinct subgroups {1:1,2:3,3:1,6:1}",
      rec["distinct_subgroups"] == {1: 1, 2: 3, 3: 1, 6: 1})

# 9b. delta quotient table
check("delta diagonal = 0",
      all(brw.cell.delta(h, h) == 0 for h in (0, 1, 2)))
check("delta(0,1)=2 and delta(1,0)=1",
      brw.cell.delta(0, 1) == 2 and brw.cell.delta(1, 0) == 1)
check("delta image = 3", len({brw.cell.delta(a, b)
                              for a in (0, 1, 2) for b in (0, 1, 2)}) == 3)

# 9c. counter mode: delta is a motion invariant
p0, p1 = brw.cell.counter_rule()
check("counter phi0=id phi1=+1", p0 == (0, 1, 2) and p1 == (1, 2, 0))
check("counter rule strong", brw.cell.strong((p0, p1)))

# 9d. reset is constant non-invertible
check("reset collapses to h0",
      brw.cell.reset(0) == 0 and brw.cell.reset(2, h0=1) == 1)

# 9e. absorption never strong
check("absorption map with permutation never strong",
      all(not brw.cell.strong(((0, 0, 0), q))
          for q in brw.cell.permutations()))

# 9f. documented weak example
f0, f1 = (0, 1, 0), (1, 2, 0)
check("documented example weak nonstrong",
      brw.cell.weak((f0, f1)) and not brw.cell.strong((f0, f1)))

print()
if FAILS:
    print(f"{len(FAILS)} FAILURES: {FAILS}")
    sys.exit(1)
print("ALL TESTS PASS")
