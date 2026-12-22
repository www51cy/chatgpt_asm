#!/usr/bin/env python3
"""Classification of the 36 strong BR-W cells by generated subgroup order.

Run from project root: python -B scripts/brw_classify.py
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from brw import cell  # noqa: E402


def main():
    order_dist, subgroups = cell.classify_strong()
    modes = {
        1: "trivial (no memory)",
        2: "toggle (parity/flip), S2",
        3: "counter (count), C3 = A3",
        6: "mixed (full S3): counter + toggle",
    }
    print("order  rules  subgroups  mode")
    for o in (1, 2, 3, 6):
        print(f"{o:>5}  {order_dist[o]:>5}  {len(subgroups[o]):>9}  {modes[o]}")
    total = sum(order_dist.values())
    print()
    print(f"total strong rules: {total}")

    ok = (
        total == 36
        and order_dist == {1: 1, 2: 9, 3: 8, 6: 18}
        and {o: len(s) for o, s in subgroups.items()}
        == {1: 1, 2: 3, 3: 1, 6: 1}
    )
    print("CLASSIFY:", "PASS" if ok else "FAIL")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
