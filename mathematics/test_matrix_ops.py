import unittest

from matrix_ops import (
    compare_memory_snapshots, gf3_matvec, gf3_nullspace, gf3_rank,
    gf3_rref, relation_adjacency, trit_delta_matrix,
)


def row(uid, values, tick=0, phase="post_tick"):
    result = {"run_id":"r", "tick":tick, "phase":phase, "uid":uid}
    result.update({f"m{i:02d}": values[i] for i in range(92)})
    return result


class MatrixMathTests(unittest.TestCase):
    def test_transition_separates_fill_clear_value_and_node_changes(self):
        before = [
            row(0, [None, 0, 1] + [0] * 89, tick=1),
            row(1, [2] * 92, tick=1),
        ]
        after = [
            row(0, [2, 2, None] + [0] * 89, tick=2),
            row(2, [1] * 92, tick=2),
        ]
        result = compare_memory_snapshots(before, after, start=0, stop=3)
        self.assertEqual(result["added_uids"], (2,))
        self.assertEqual(result["removed_uids"], (1,))
        self.assertEqual(result["changes"], (
            {"uid":0,"address":0,"before":None,"after":2,"kind":"filled","delta_mod3":None},
            {"uid":0,"address":1,"before":0,"after":2,"kind":"changed","delta_mod3":2},
            {"uid":0,"address":2,"before":1,"after":None,"kind":"cleared","delta_mod3":None},
        ))

    def test_delta_matrix_keeps_structural_cells_out_of_gf3(self):
        before=[row(0,[None,0,1]+[0]*89)]
        after=[row(0,[2,2,2]+[0]*89,tick=1)]
        result=trit_delta_matrix(before,after,start=0,stop=3)
        self.assertEqual(result["matrix"],((None,2,1),))
        self.assertEqual(result["structural_cells"],((0,0),))
        with self.assertRaises(ValueError):
            gf3_rank(result["matrix"])

    def test_gf3_rank_rref_and_nullspace(self):
        matrix=[[1,2,0],[2,1,0]]
        rref,pivots=gf3_rref(matrix)
        self.assertEqual(pivots,(0,))
        self.assertEqual(gf3_rank(matrix),1)
        basis=gf3_nullspace(matrix)
        self.assertEqual(len(basis),2)
        for vector in basis:
            self.assertEqual(gf3_matvec(matrix,vector),(0,0))

    def test_relation_adjacency_is_directed_and_type_specific(self):
        rows=[
            {"relation_type":"ancestry","source_uid":0,"target_uid":1},
            {"relation_type":"validated_copy","source_uid":1,"target_uid":2},
            {"relation_type":"ancestry","source_uid":-1,"target_uid":0},
        ]
        self.assertEqual(
            relation_adjacency(rows,(0,1,2),relation_type="ancestry"),
            ((0,1,0),(0,0,0),(0,0,0)),
        )

    def test_invalid_trits_and_ragged_gf3_matrix_rejected(self):
        bad=row(0,[3]+[0]*91)
        with self.assertRaises(ValueError):
            compare_memory_snapshots([bad],[bad])
        with self.assertRaises(ValueError):
            gf3_rank([[1,2],[0]])


if __name__ == "__main__":
    unittest.main()
