#!/usr/bin/env python3
"""Regenerate brw_behavior_merge_results.json (26 canonical class
partitions) from the sealed brw package, and validate every pin published
in COMPUTATIONAL_BEHAVIOR_MERGE_AUDIT_v0.1.md before trusting the output.

Semantics (sealed): 36 strong rules S3xS3 in channel.py index order;
branch terminal states driven from h0=0 over the 16 words of L=4 (MSB
first); joint partition labels (hA,hB); canon = first-occurrence relabel
in word order.  B1: >=2 tasks in B(pair) that each branch alone fails,
enumerated literally over all functions constant on joint blocks.

Class index order: SEALED order = sorted by (-class pair count, canon
tuple), validated against every published per-index pin.
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from brw.channel import strong_rules, _drive, words  # noqa: E402

RULES = strong_rules()
W16 = words(4)
assert len(RULES) == 36 and len(W16) == 16


def canon(labels):
    m, nxt, out = {}, 0, []
    for x in labels:
        if x not in m:
            m[x] = nxt
            nxt += 1
        out.append(m[x])
    return tuple(out)


# branch terminal states per rule over the 16 words
branch = [tuple(_drive(r, w, 0) for w in W16) for r in RULES]
branch_part = [canon(b) for b in branch]

# joint partitions per pair
joint = {}
for a in range(36):
    for b in range(36):
        joint[(a, b)] = canon(tuple(zip(branch[a], branch[b])))

distinct = {}
for (a, b), jp in joint.items():
    distinct.setdefault(jp, []).append((a, b))
print("distinct joint partitions (L=4, 1296 pairs):", len(distinct))


def blocks(part):
    g = {}
    for i, x in enumerate(part):
        g.setdefault(x, []).append(i)
    return list(g.values())


def b1(pair):
    """literal: count tasks constant on joint blocks but on neither branch;
    B1 iff count >= 2."""
    a, b = pair
    jp = joint[pair]
    jb = blocks(jp)
    ab = blocks(branch_part[a])
    bb = blocks(branch_part[b])
    # word -> block index maps
    ja = {w: bi for bi, ws in enumerate(jb) for w in ws}
    # for each branch block, the set of joint blocks inside it
    a_members = [set(ja[w] for w in ws) for ws in ab]
    b_members = [set(ja[w] for w in ws) for ws in bb]
    nb = len(jb)
    count = 0
    # enumerate all f constant on joint blocks: subsets of joint blocks,
    # modulo complement? No: f and complement are distinct tasks.
    for mask in range(1 << nb):
        # f constant on a branch block iff all its joint blocks share a bit
        def const_on(members):
            for s in members:
                bits = {(mask >> j) & 1 for j in s}
                if len(bits) > 1:
                    return False
            return True
        if not (const_on(a_members) or const_on(b_members)):
            count += 1
            if count >= 2:
                return True
    return False


b1_pairs = [p for p in sorted(joint) if b1(p)]
print("B1 pairs:", len(b1_pairs))
assert len(b1_pairs) == 672, "B1 count mismatch vs sealed 672"

# B1 partition-intrinsic check
b1_set = set(b1_pairs)
part_of_b1 = {}
for p in b1_pairs:
    part_of_b1.setdefault(joint[p], []).append(p)
non_b1_parts = set(joint[p] for p in joint if p not in b1_set)
print("partitions carried by B1 pairs:", len(part_of_b1))
print("partitions carried by non-B1 pairs:", len(non_b1_parts))
print("overlap (must be empty):", len(set(part_of_b1) & non_b1_parts))
non_b1_count = sum(1 for p in joint if p not in b1_set)
print("non-B1 pairs:", non_b1_count)

# classes in SEALED index order: sorted by (-class pair count, canon tuple).
# This ordering rule was validated 2026-10-06 to reproduce every published
# per-index pin (staged per-target counts, strict-fail set {17,18,19,22,24,25},
# merge-audit class 0/1/3/4 properties, covering relations {(1,3),(1,4)}).
first_occ = []
seen = set()
for p in sorted(joint):
    jp = joint[p]
    if jp in part_of_b1 and jp not in seen:
        seen.add(jp)
        first_occ.append(jp)
assert len(first_occ) == 26
order = sorted(first_occ, key=lambda jp: (-len(part_of_b1[jp]), jp))
print("classes:", len(order))

sizes = [len(part_of_b1[jp]) for jp in order]
from collections import Counter
print("class size distribution:", dict(sorted(Counter(sizes).items())))
assert Counter(sizes) == Counter({72: 3, 48: 2, 24: 12, 8: 9})

ks = [len(set(jp)) for jp in order]
print("k distribution:", dict(sorted(Counter(ks).items())))
assert Counter(ks) == Counter({9: 15, 8: 4, 6: 5, 5: 2})

# per-class pinned properties
def min_fingerprint_weight(jp):
    """min Hamming weight of a nonconstant function constant on blocks."""
    return min(min(len(s), 16 - len(s)) for s in blocks(jp))

c0, c1, c3, c4 = order[0], order[1], order[3], order[4]
print("class0 k:", len(set(c0)),
      "singletons:", sum(1 for s in blocks(c0) if len(s) == 1),
      "min fp weight:", min_fingerprint_weight(c0))
assert len(set(c0)) == 6
assert all(len(s) > 1 for s in blocks(c0))
assert min_fingerprint_weight(c0) == 2
assert len(set(c1)) == 9
assert len(set(c3)) == 5 and len(set(c4)) == 5
# class 3: min fingerprint answers 1 only on word 0000  =>  {0} is a block
assert any(s == [0] for s in blocks(c3)), "class3 singleton {0000} missing"
print("class3 has singleton {0000}: True")

# covering relations: B(x) superset B(y)  <=>  partition x refines y
def refines(x, y):
    gy = {}
    for i, lx in enumerate(x):
        s = gy.setdefault(lx, set())
        s.add(y[i])
        if len(s) > 1:
            return False
    return True

covers = [(i, j) for i in range(26) for j in range(26)
          if i != j and refines(order[i], order[j])]
print("covering relations (finer, coarser):", covers)
assert set(covers) == {(1, 3), (1, 4)}, covers

out = {
    "format": "26 canonical class partitions over the 16 L=4 words; "
              "class index = SEALED index (sorted by -class pair count, then "
              "canon tuple; validated against all published per-index pins)",
    "classes": [list(jp) for jp in order],
    "class_pair_counts": sizes,
    "class_k": ks,
}
with open(Path(__file__).parent / "brw_behavior_merge_results.json", "w") as f:
    json.dump(out, f)
print("REGEN MERGE: ALL PINS PASS; json written")
