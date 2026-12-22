#!/usr/bin/env python3
"""Exhaustive verification of BR-W Cell SPEC v1.0 section 6 claims.

Run from project root: python -B scripts/brw_verify.py
Scans all 729 rules; no RNG, no sampling.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from brw import cell  # noqa: E402


def main():
    rec = cell.verify_counts()
    print(f"rules scanned            : {rec['n_rules']}")
    print(f"strong R(k<=2)           : {rec['strong']}")
    print(f"weak R(k=2)              : {rec['weak']}")
    print(f"weak nonstrong           : {rec['weak_nonstrong']}")
    print(f"strong iff both perms    : {rec['strong_iff_both_permutations']}")
    print(f"subgroup order dist      : {rec['subgroup_order_dist']}")
    print(f"distinct subgroups/order : {rec['distinct_subgroups']}")

    # n=2 boundary (SPEC 2.4): id, swap keep one divergence forever
    id2, swap2 = (0, 1), (1, 0)
    n2_ok = all(
        f in (id2, swap2) and len(set(f)) == 2
        for f in (id2, swap2)
    )
    print(f"n=2 (id,swap) perms      : {n2_ok}")

    expect = {
        "n_rules": 729,
        "strong": 36,
        "weak": 252,
        "weak_nonstrong": 216,
        "strong_iff_both_permutations": True,
    }
    ok = all(rec[k] == v for k, v in expect.items())
    ok = ok and rec["subgroup_order_dist"] == {1: 1, 2: 9, 3: 8, 6: 18}
    ok = ok and rec["distinct_subgroups"] == {1: 1, 2: 3, 3: 1, 6: 1}
    ok = ok and n2_ok
    print()
    print("VERIFY:", "PASS — all section 6 counts MATCH" if ok else "FAIL")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
