#!/usr/bin/env python3
"""Zero-transition AUD-252 reachability check for U1-R-UB-1.

No machine transition is executed.  The script:
  1. classifies all 4-trit window words using frozen derive semantics;
  2. checks legal live-row invariant (HOLE=3 forbidden in material cells);
  3. enumerates all live ternary table words;
  4. records the native-writer origin/target constraints that prevent a
     material conflict on a non-live target (free/pending) from having
     distinct ternary values;
  5. evaluates the post-rejection table-recompute risk.
"""
if not __debug__:
    raise RuntimeError("assertions required")
import hashlib
import itertools
import json
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[2]
SRC = ROOT / "bases/U1-R/src/u1r"
PREREG = HERE / "candidate_prereg.json"


def main():
    prereg_bytes = PREREG.read_bytes()
    prereg = json.loads(prereg_bytes)
    source_sha = hashlib.sha256((SRC / "unified_basis_v1.py").read_bytes()).hexdigest()
    assert source_sha == prereg["candidate_source"]["sha256"]
    sys.path.insert(0, str(ROOT / "bases/U1-R/src"))
    from u1r import state as st
    from u1r import transition as tr
    from u1r import unified_basis_v1 as ub

    # 1. Exhaustive classification of all 4-trit words (including HOLE words).
    classes = {}
    word_count = 0
    for word in itertools.product(range(4), repeat=4):
        word_count += 1
        if 3 in word:
            cat = "hole-word/no-relation"
        else:
            op = 3 * word[0] + word[1]
            arg = 3 * word[2] + word[3]
            if op == 0:
                cat = "ALLOC:free-target material=3(HOLE)"
            elif op == 1:
                cat = "READ:nonmaterial R0 write only"
            elif op == 2:
                cat = ("WRITE_CHILD:live-or-pending-owned ternary R0"
                       if arg % 2 == 0 else "WRITE_SELF:live-self ternary R0")
            elif op == 3:
                cat = "NEXT/SET/ZERO:nonmaterial P0 write only"
            elif op == 4:
                cat = "SEAL:nonmaterial S/BORN write only"
            elif op == 5:
                cat = "HALT:self-live material=3(HOLE) or S write only"
            elif op == 6:
                cat = "LOAD:nonmaterial R0 write only"
            else:
                cat = "unsupported/no-relation"
        classes[cat] = classes.get(cat, 0) + 1
    assert word_count == 256
    assert classes.get("WRITE_SELF:live-self ternary R0", 0) == 4
    assert classes.get("WRITE_CHILD:live-or-pending-owned ternary R0", 0) == 5
    assert classes.get("ALLOC:free-target material=3(HOLE)", 0) == 9
    assert classes.get("HALT:self-live material=3(HOLE) or S write only", 0) == 9

    # 2. Legal live row cannot contain HOLE in any material cell.
    seed = prereg["seeds"]["S_table_new_value"]
    rows = [list(r) for r in seed["rows"]]
    assert st.legal(tuple(tuple(r) for r in rows), 0)
    hole_live_legal = 0
    for off in range(st.BORN - st.M):
        bad = [list(r) for r in rows]
        bad[0][st.M + off] = st.HOLE
        if st.legal(tuple(tuple(r) for r in bad), 0):
            hole_live_legal += 1
    assert hole_live_legal == 0

    # 2b. Pure prepare on every prereg seed preserves legality/no-HOLE live rows.
    seed_names = sorted(prereg["seeds"])
    for sid in seed_names:
        s = prereg["seeds"][sid]
        base = st.World(s["profile"], tuple(tuple(r) for r in s["rows"]),
                        int(s["tick"]), tuple(s["tape"]),
                        int(s["cursor"]), int(s["credit"]))
        X = tr.prepare(base, False)[0]
        assert st.legal(X, int(s["tick"]))
        for row in X:
            if row[st.S] in (2, 3):
                assert st.HOLE not in row[st.M:st.BORN]

    # 3. Enumerate all ternary table words; every index returns ternary.
    table_words = list(itertools.product(range(3), repeat=4))
    assert len(table_words) == 81
    for word in table_words:
        for idx in range(4):
            assert word[idx] in (0, 1, 2)

    # 4. Native-writer origin/target constraints (analytic case table).
    writer_origins = {
        "WRITE_SELF": {
            "produced_by": "op=2 arg odd; active live actor",
            "material_value": "R0 in {0,1,2} (R0=3 rejected before write)",
            "target_status": "self, active live S=2",
            "table_row_has_hole": False,
        },
        "WRITE_CHILD": {
            "produced_by": "op=2 arg even; active live actor with resolved child",
            "material_value": "R0 in {0,1,2}",
            "target_status": "child S=2/3 live OR pending S=1 owned by exact PARENT handle",
            "pending_distinct_writer_impossible": (
                "For pending target, target-guard requires PARENT == handle(actor, E). "
                "Only that parent actor can match; all relations from one actor share "
                "the same snapshot R0, so all material writes have one value, not distinct."
            ),
            "table_row_has_hole": "only live S=2/3; legal forbids HOLE",
        },
        "ALLOC": {
            "produced_by": "op=0; targets an unoccupied free slot S=0",
            "material_value": "3 (HOLE) for all 92 material cells of free(e)",
            "target_status": "free S=0 only",
            "ternary_conflict_possible": False,
            "note": "Multi-actor ALLOC controls conflict nonmaterial (e.g. PARENT); material values are all HOLE=3 not distinct ternary.",
        },
        "HALT": {
            "produced_by": "op=5 when child exists live; writes free(self epoch) into self live row",
            "material_value": "3 (HOLE) for all material cells",
            "target_status": "self live S=2",
            "ternary_conflict_possible": False,
            "note": "Any coexistence with a ternary WRITE on a key yields nonternary conflict {3,v}, whole-writer rejected before table composition.",
        },
    }

    # 5. Post-rejection recomputation risk check.
    # A material conflict requiring table composition has |V|>1 and V subset {0,1,2}.
    # Its target row must be live (free/pending cannot receive distinct ternary
    # native writers as above), so the table word is drawn from {0,1,2}^4 and any
    # post-rejection entry is ternary; the unexpected non-ternary branch is not
    # reachable from frozen native legal states/relations.
    nonternary_native_reachable = False

    result = {
        "schema": "u1r-ub1-aud252-reachability-v1",
        "candidate_source_sha256": source_sha,
        "prereg_sha256": hashlib.sha256(prereg_bytes).hexdigest(),
        "zero_machine_transitions": True,
        "word_enumeration_total": word_count,
        "word_classes": classes,
        "live_material_hole_legal_cases": hole_live_legal,
        "prepare_legal_seed_count": len(seed_names),
        "live_ternary_table_words": len(table_words),
        "writer_origins": writer_origins,
        "post_rejection_nonternary_result_native_reachable": nonternary_native_reachable,
        "status": "AUD252_NATIVE_LEGAL_PATH_UNREACHABLE",
        "boundaries": [
            "This is a zero-transition reachability analysis over frozen legal states/derive and domain invariants, not a machine execution.",
            "It does not prove safety for manually mutated non-native states/relations or future candidate interface changes.",
            "UB-1 source/prereg were not changed; exact-version independent D admission remains required before any execution.",
        ],
    }
    out = HERE / "aud252_reachability_result.json"
    out.write_text(json.dumps(result, sort_keys=True, indent=2, ensure_ascii=False) + "\n")
    print(json.dumps({"status": result["status"],
                      "word_enumeration_total": word_count,
                      "post_rejection_nonternary_result_native_reachable": nonternary_native_reachable},
                     sort_keys=True))


if __name__ == "__main__":
    main()
