import csv
import json
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace

from state_matrix import MEMORY_FIELDS, capture_node_tables
from streaming import CsvStreamWriter
from transitions import (
    TRANSITION_FIELDS, iter_new_event_rows, iter_transitions, snapshot_from_rows,
)


def node(uid, mem, *, pc=0, ptr=0, reg=0, live=True, child=-1):
    return SimpleNamespace(uid=uid, parent=-1, gen=0, mem=mem, born=0,
                           live=live, pc=pc, ptr=ptr, reg=reg, child=child,
                           halt=False, fault=False)


class StreamingAndTransitionTests(unittest.TestCase):
    def test_stream_writer_is_incremental_and_checks_append_header(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "rows.csv"
            fields = ("tick", "value")
            with CsvStreamWriter(path, fields, flush_every=1) as writer:
                writer.write_rows(({"tick": i, "value": str(i)} for i in range(3)))
                self.assertEqual(writer.count, 3)
            with CsvStreamWriter(path, fields, append=True) as writer:
                writer.write({"tick": 3, "value": "3"})
            with path.open(encoding="utf-8-sig", newline="") as stream:
                rows = list(csv.DictReader(stream))
            self.assertEqual([r["tick"] for r in rows], ["0", "1", "2", "3"])
            with self.assertRaises(ValueError):
                CsvStreamWriter(path, ("wrong",), append=True)

    def test_stream_writer_rejects_schema_and_nested_values(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "rows.csv"
            with CsvStreamWriter(path, ("a", "b")) as writer:
                with self.assertRaises(ValueError):
                    writer.write({"a": 1})
                with self.assertRaises(TypeError):
                    writer.write({"a": 1, "b": {"nested": 1}})

    def test_transition_matrix_distinguishes_fill_clear_and_mod3(self):
        before_mem = [None] * 92
        before_mem[0], before_mem[1], before_mem[2] = 0, 1, 2
        before_pool = SimpleNamespace(nodes={0: node(0, before_mem, pc=0, reg=0)})
        after_mem = [None] * 92
        after_mem[0], after_mem[2], after_mem[3] = 2, 0, 1
        after_pool = SimpleNamespace(nodes={0: node(0, after_mem, pc=1, reg=2)})
        bm, be = capture_node_tables(before_pool, run_id="r", tick=0, phase="post_tick")
        am, ae = capture_node_tables(after_pool, run_id="r", tick=1, phase="post_tick")
        before = snapshot_from_rows(bm, be)
        after = snapshot_from_rows(am, ae)
        changes = list(iter_transitions(before, after))
        by_key = {(r["entity_type"], r["attribute"]): r for r in changes}
        self.assertEqual(by_key[("memory", "m00")]["change_kind"], "changed")
        self.assertEqual(by_key[("memory", "m00")]["delta_mod3"], 2)
        self.assertEqual(by_key[("memory", "m01")]["change_kind"], "cleared")
        self.assertEqual(by_key[("memory", "m02")]["delta_mod3"], 1)
        self.assertEqual(by_key[("memory", "m03")]["change_kind"], "filled")
        self.assertEqual(by_key[("execution", "pc")]["change_kind"], "changed")
        self.assertEqual(by_key[("execution", "reg")]["delta_mod3"], 2)
        self.assertTrue(all(set(row) == set(TRANSITION_FIELDS) for row in changes))

    def test_node_birth_and_death_are_structural_not_trit_arithmetic(self):
        before_pool = SimpleNamespace(nodes={0: node(0, [0] * 92)})
        after_pool = SimpleNamespace(nodes={0: node(0, [0] * 92), 1: node(1, [None] * 92)})
        bm, be = capture_node_tables(before_pool, run_id="r", tick=0)
        am, ae = capture_node_tables(after_pool, run_id="r", tick=1)
        changes = list(iter_transitions(snapshot_from_rows(bm, be), snapshot_from_rows(am, ae)))
        born = [r for r in changes if r["entity_type"] == "node" and r["entity_id"] == "1"]
        self.assertEqual(len(born), 1)
        self.assertEqual(born[0]["change_kind"], "created")
        self.assertEqual(born[0]["delta_mod3"], "")


    def test_event_suffix_stream_preserves_absolute_ordinals(self):
        events = [("ALLOC", 0, 0, -1), ("BIRTH", 4, 1, 0, 1, (0, 1, 2))]
        rows = list(iter_new_event_rows(events, run_id="r", start_ordinal=1))
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["ordinal"], 1)
        self.assertEqual(rows[0]["event_type"], "BIRTH")
        self.assertEqual(json.loads(rows[0]["payload_json"]), [1, 0, 1, [0, 1, 2]])

    def test_program_leases_are_distinguished_by_address(self):
        def frame(tick, addresses):
            rows = [
                {"run_id": "r", "tick": tick, "relation_type": "program_lease",
                 "source_uid": 0, "target_uid": 1, "attribute": "address",
                 "value_json": str(address)}
                for address in addresses
            ]
            return snapshot_from_rows((), (), relation_rows=rows)

        before = frame(0, [49, 82])
        after = frame(1, [82, 90])
        self.assertEqual(set(before["relations"].values()), {49, 82})
        self.assertEqual(
            [(row["entity_id"], row["change_kind"]) for row in iter_transitions(before, after)],
            [("program_lease|0|1|address|49", "deleted"),
             ("program_lease|0|1|address|90", "created")],
        )
        with self.assertRaisesRegex(ValueError, "duplicate relation key"):
            frame(0, [49, 49])

    def test_runtime_and_relation_changes_are_explicit(self):
        bm, be = capture_node_tables(SimpleNamespace(nodes={0: node(0, [0] * 92)}), run_id="r", tick=0)
        am, ae = capture_node_tables(SimpleNamespace(nodes={0: node(0, [0] * 92)}), run_id="r", tick=1)
        before = snapshot_from_rows(
            bm, be,
            [{"run_id":"r","tick":0,"field":"capacity","value_json":"3"}],
            [{"run_id":"r","tick":0,"relation_type":"ancestry","source_uid":"0","target_uid":"1","attribute":"depth","value_json":"1"}],
        )
        after = snapshot_from_rows(
            am, ae,
            [{"run_id":"r","tick":1,"field":"capacity","value_json":"4"}],
            [{"run_id":"r","tick":1,"relation_type":"ancestry","source_uid":"0","target_uid":"2","attribute":"depth","value_json":"1"}],
        )
        changes = list(iter_transitions(before, after))
        self.assertTrue(any(r["entity_type"] == "runtime" and r["attribute"] == "capacity" for r in changes))
        self.assertEqual(sum(r["entity_type"] == "relation" for r in changes), 2)


if __name__ == "__main__":
    unittest.main()
