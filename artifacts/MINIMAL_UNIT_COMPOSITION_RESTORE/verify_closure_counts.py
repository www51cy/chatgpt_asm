#!/usr/bin/env python3
"""Independent finite enumeration of the BR-W computational-unit closure probe.

Scope: frozen reference snapshot bases/MINIMAL_UNIT (36 strong rules, Z3 states,
2-node shared-word composition, binary-answer functions over L=3 or L=4 words).
No RNG, no writes except optional JSON output path, no natural/machine run.
"""
import hashlib
import itertools
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
SNAP = ROOT / "bases/MINIMAL_UNIT"
sys.path.insert(0, str(SNAP))
from brw.cell import permutations  # noqa: E402

EXPECTED = {
    3: {"total": 256, "single": 50, "pair": 256, "unsolved": 0, "b1_pairs": 672},
    4: {"total": 65536, "single": 52, "pair": 5390, "unsolved": 60146, "b1_pairs": 672},
}


def run_rule(rule, word):
    h = 0
    for b in word:
        h = rule[b][h]
    return h


def canonical(labels):
    m, out = {}, []
    for x in labels:
        if x not in m:
            m[x] = len(m)
        out.append(m[x])
    return tuple(out)


def function_masks(labels, nwords):
    k = max(labels) + 1
    out = set()
    for assign in range(1 << k):
        mask = 0
        for i, label in enumerate(labels):
            if (assign >> label) & 1:
                mask |= 1 << i
        out.add(mask)
    return out


def layer(L):
    rules = [(p0, p1) for p0 in permutations() for p1 in permutations()]
    assert len(rules) == 36
    words = [tuple((n >> (L - 1 - i)) & 1 for i in range(L)) for n in range(1 << L)]
    nwords = len(words)
    rule_labels = []
    single_sets = []
    single_union = set()
    for rule in rules:
        labels = canonical([run_rule(rule, w) for w in words])
        ms = function_masks(labels, nwords)
        rule_labels.append(labels)
        single_sets.append(ms)
        single_union.update(ms)
    pair_union = set()
    b1_pairs = 0
    for i, j in itertools.product(range(36), repeat=2):
        joint = canonical(list(zip(rule_labels[i], rule_labels[j])))
        pset = function_masks(joint, nwords)
        pair_union.update(pset)
        joint_only = pset - single_sets[i] - single_sets[j]
        if len(joint_only) >= 2:
            b1_pairs += 1
    total = 1 << nwords
    return {
        "L": L,
        "total": total,
        "single": len(single_union),
        "pair": len(pair_union),
        "unsolved": total - len(pair_union),
        "b1_pairs": b1_pairs,
    }


def main():
    out = {
        "schema": "brw-closure-recompute-v1",
        "snapshot": "bases/MINIMAL_UNIT",
        "snapshot_provenance_sha256": hashlib.sha256((SNAP / "PROVENANCE.md").read_bytes()).hexdigest(),
        "method": "36 strong rules from brw.cell.permutations; initial 0; shared-word product; binary-answer masks constant on canonical terminal partition; union over all rules/pairs; B1 counts pairs with >=2 pair-only functions.",
        "layers": {},
        "documented_pin_match": True,
        "boundary": "Finite BR-W Formation-only reference result; no machine/natural evidence.",
    }
    for L, exp in EXPECTED.items():
        got = layer(L)
        out["layers"][str(L)] = got
        if got != {"L": L, **exp}:
            out["documented_pin_match"] = False
            raise SystemExit(f"mismatch L={L}: {got} != {exp}")
    text = json.dumps(out, sort_keys=True, indent=2) + "\n"
    if len(sys.argv) == 2:
        pathlib.Path(sys.argv[1]).write_text(text)
    else:
        print(text, end="")


if __name__ == "__main__":
    main()
