#!/usr/bin/env python3
"""Regenerate PROGRAM_COMPOSITION_FORMATION §3 terminal-layer facts and
validate against the sealed numbers before trusting the output.

Convention (same dual-pinned one as brw_regen_staged.py): per-word reset,
raw state passing; scalar partition = canon of one rail's terminal values
over the 16 L=4 words; coverage = for each target class, exists a pair of
scalar partitions whose common refinement refines the class partition.

Sealed pins: split (1,1,2) -> 105 distinct scalar partitions, 26/26
coverage; split (1,1,1,1) -> 260 distinct, 26/26 coverage.
"""
import json
import sys
from itertools import product
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from brw.channel import strong_rules, words  # noqa: E402

RULES = strong_rules()
W16 = words(4)
P = [tuple(p) for p in json.load(open(Path(__file__).parent / "brw_behavior_merge_results.json"))["classes"]]


def canon(labels):
    m, nxt, out = {}, 0, []
    for x in labels:
        if x not in m:
            m[x] = nxt
            nxt += 1
        out.append(m[x])
    return tuple(out)


def scalar_partitions(split):
    parts = set()
    for chain in product(range(36), repeat=len(split)):
        terms = []
        for w in W16:
            h = 0
            pos = 0
            for cell, seg in zip(chain, split):
                for b in w[pos:pos + seg]:
                    h = RULES[cell][b][h]
                pos += seg
            terms.append(h)
        parts.add(canon(terms))
    return sorted(parts)


def refines(x, y):
    g = {}
    for i, lx in enumerate(x):
        s = g.setdefault(lx, set())
        s.add(y[i])
        if len(s) > 1:
            return False
    return True


def coverage(parts):
    covered = set()
    for i in range(len(parts)):
        for j in range(len(parts)):
            joint = tuple(zip(parts[i], parts[j]))
            for t in range(26):
                if t not in covered and refines(joint, P[t]):
                    covered.add(t)
        if len(covered) == 26:
            break
    return covered


for split, pin in (((1, 1, 2), 105), ((1, 1, 1, 1), 260)):
    parts = scalar_partitions(split)
    cov = coverage(parts)
    print("split %s: distinct scalar partitions %d (pin %d), coverage %d/26"
          % (split, len(parts), pin, len(cov)))
    assert len(parts) == pin, (split, len(parts))
    assert len(cov) == 26, (split, sorted(set(range(26)) - cov))

print("TERMINAL REGEN: ALL PINS PASS")
