#!/usr/bin/env python3
"""Finite algebra audit of CB-1's ternary distinct-set composition law.

Pure enumeration over 3^4=81 set laws; no U1-R state/transition is invoked.
"""
if not __debug__:
    raise RuntimeError("assertions required")
import csv
import itertools
import json
import pathlib

HERE = pathlib.Path(__file__).resolve().parent
V = (0, 1, 2)
PAIRS = ((0, 1), (0, 2), (1, 2))
ALL = (0, 1, 2)


def main():
    rows = []
    associative_count = 0
    nary_count = 0
    novel_count = 0
    for t in itertools.product(V, repeat=4):
        vals = {PAIRS[0]: t[0], PAIRS[1]: t[1], PAIRS[2]: t[2], ALL: t[3]}

        def C(s):
            s = tuple(sorted(set(s)))
            if not s:
                raise ValueError("empty set not in domain")
            return s[0] if len(s) == 1 else vals[s]

        def star(a, b):
            return a if a == b else C((a, b))

        assoc = all(star(star(a, b), c) == star(a, star(b, c))
                    for a in V for b in V for c in V)
        nary = all(star(star(a, b), c) == C((a, b, c))
                   for a in V for b in V for c in V)
        novel = [[a, b] for a, b in PAIRS if C((a, b)) not in (a, b)]
        novel_count += bool(novel)
        associative_count += assoc
        nary_count += assoc and nary
        rows.append({
            "law": {"01": t[0], "02": t[1], "12": t[2], "012": t[3]},
            "associative": assoc,
            "nary_consistent": assoc and nary,
            "novel_pairs": novel,
            "novel_pair_count": len(novel),
        })
    with (HERE / "composition_laws.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=[
            "law_01", "law_02", "law_12", "law_012", "associative",
            "nary_consistent", "novel_pair_count", "novel_pairs"])
        w.writeheader()
        for row in rows:
            l = row["law"]
            w.writerow({"law_01": l["01"], "law_02": l["02"],
                        "law_12": l["12"], "law_012": l["012"],
                        "associative": row["associative"],
                        "nary_consistent": row["nary_consistent"],
                        "novel_pair_count": row["novel_pair_count"],
                        "novel_pairs": json.dumps(row["novel_pairs"])})
    z3 = next(r for r in rows if r["law"] == {"01": 1, "02": 2, "12": 0, "012": 0})
    consistent = [r for r in rows if r["nary_consistent"]]
    result = {
        "schema": "u1r-cb1-ternary-composition-algebra-v1",
        "domain": {"values": list(V), "nonempty_subsets": 7,
                   "multi_value_subsets": 4, "possible_set_laws": 81},
        "z3_sum_law": {
            "law": z3["law"],
            "associative": z3["associative"],
            "nary_consistent": z3["nary_consistent"],
            "novel_pairs": z3["novel_pairs"],
            "associativity_witness": {
                "left": {"expression": "(1*1)*2", "value": 0},
                "right": {"expression": "1*(1*2)", "value": 1},
                "equal": False,
            },
        },
        "counts": {
            "binary_associative_commutative_idempotent_laws": associative_count,
            "fully_nary_consistent_associative_laws": nary_count,
            "laws_with_at_least_one_novel_pair": novel_count,
            "nary_consistent_with_novel_pair": sum(
                bool(r["novel_pairs"]) for r in consistent),
            "nary_consistent_without_novel_pair": sum(
                not r["novel_pairs"] for r in consistent),
        },
        "nary_consistent_laws": [
            {"law": r["law"], "novel_pairs": r["novel_pairs"]}
            for r in consistent],
        "conclusions": [
            "Z3 sum(V) mod 3 is one of 81 set laws; it is not associative when a*a=a and a*b=C({a,b}) is extended to self pairs.",
            "Among 81 laws, 9 are associative and fully n-ary consistent: 6 total-order semilattices (no novel pair) and 3 V-semilattices (top pair composes to a chosen bottom; one novel pair).",
            "Therefore non-associativity does not make CB-1 invalid as a one-step snapshot hypothesis, but forbids arbitrary regrouping/recursive algebra claims.",
            "Associativity plus novel binary complementarity requires selecting one of {0,1,2} as bottom/triple result, breaking value symmetry; Z3 sum is a distinct non-associative choice, not derived uniquely from the 3-value domain.",
        ],
        "boundary": "Pure finite algebra audit only; no machine transition or physical capability claim.",
    }
    (HERE / "composition_algebra_result.json").write_text(
        json.dumps(result, sort_keys=True, indent=2) + "\n")
    print(json.dumps(result, sort_keys=True, indent=2))


if __name__ == "__main__":
    main()
