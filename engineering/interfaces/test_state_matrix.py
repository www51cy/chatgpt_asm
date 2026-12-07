import json
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace

from state_matrix import (
    EVENT_FIELDS, EXECUTION_FIELDS, INPUT_FIELDS, MEMORY_FIELDS,
    capture_node_tables, event_rows, input_rows, iter_event_rows, iter_input_rows, memory_rows_to_matrix,
    read_memory_csv, write_table,
)


def node(uid, mem):
    return SimpleNamespace(
        uid=uid, parent=-1, gen=0, mem=mem, born=0, live=True,
        pc=0, ptr=0, reg=0, child=-1, halt=False, fault=False,
    )


class StateMatrixTests(unittest.TestCase):
    def test_uid_order_and_92_trit_matrix(self):
        pool = SimpleNamespace(nodes={
            9: node(9, [2] * 92),
            2: node(2, [0] * 92),
        })
        memory, execution = capture_node_tables(
            pool, run_id="r1", tick=7, phase="post_tick"
        )
        self.assertEqual(tuple(row["uid"] for row in memory), (2, 9))
        self.assertEqual(len(MEMORY_FIELDS), 96)
        self.assertEqual(len(execution), 2)
        uids, matrix = memory_rows_to_matrix(memory)
        self.assertEqual(uids, (2, 9))
        self.assertEqual(matrix, (tuple([0] * 92), tuple([2] * 92)))

    def test_pending_none_is_not_zero_and_csv_roundtrip(self):
        values = [None] * 92
        values[0] = 0
        values[91] = 2
        pool = SimpleNamespace(nodes={4: node(4, values)})
        memory, _ = capture_node_tables(pool, run_id="r2", tick=0)
        self.assertEqual(memory[0]["m00"], 0)
        self.assertEqual(memory[0]["m01"], r"\N")
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "memory.csv"
            write_table(path, memory, MEMORY_FIELDS)
            uids, matrix = read_memory_csv(path)
        self.assertEqual(uids, (4,))
        self.assertIsNone(matrix[0][1])
        self.assertEqual(matrix[0][0], 0)
        self.assertEqual(matrix[0][91], 2)

    def test_mixed_ticks_rejected(self):
        pool = SimpleNamespace(nodes={0: node(0, [1] * 92)})
        a, _ = capture_node_tables(pool, run_id="r", tick=1)
        b, _ = capture_node_tables(pool, run_id="r", tick=2)
        with self.assertRaises(ValueError):
            memory_rows_to_matrix(a + b)

    def test_invalid_trit_rejected(self):
        values = [0] * 92
        values[3] = True
        pool = SimpleNamespace(nodes={0: node(0, values)})
        with self.assertRaises(ValueError):
            capture_node_tables(pool, run_id="r", tick=0)

    def test_node_key_uid_mismatch_rejected(self):
        pool = SimpleNamespace(nodes={0: node(1, [0] * 92)})
        with self.assertRaises(ValueError):
            capture_node_tables(pool, run_id="r", tick=0)

    def test_uninstrumented_phase_rejected(self):
        pool = SimpleNamespace(nodes={0: node(0, [0] * 92)})
        with self.assertRaises(ValueError):
            capture_node_tables(pool, run_id="r", tick=0, phase="post_gate")

    def test_unicode_input_is_one_scalar_per_tick(self):
        rows = input_rows("纸带A", run_id="r3")
        self.assertEqual(tuple(row["tick"] for row in rows), (0, 1, 2))
        self.assertEqual(rows[0]["codepoint"], ord("纸"))
        self.assertEqual(rows[0]["utf8_hex"], "e7bab8")
        self.assertEqual(set(rows[0]), set(INPUT_FIELDS))
        with self.assertRaises(ValueError):
            input_rows(chr(0xD800), run_id="bad")

    def test_engine_events_keep_event_identity_and_payload(self):
        rows = event_rows([
            ("ALLOC", 0, 3, 4),
            ("BIRTH", 8, 3, 4, 1, tuple([0, 1, 2] * 14 + [0, 1])),
            ("RECLAIM", 9, 3),
        ], run_id="r4")
        self.assertEqual(rows[0]["uid"], 3)
        self.assertEqual(rows[0]["related_uid"], 4)
        self.assertEqual(rows[1]["event_type"], "BIRTH")
        payload = json.loads(rows[1]["payload_json"])
        self.assertEqual(payload[:3], [3, 4, 1])
        self.assertEqual(len(payload[3]), 44)
        self.assertEqual(set(rows[0]), set(EVENT_FIELDS))

    def test_streamed_input_and_event_csv(self):
        with tempfile.TemporaryDirectory() as tmp:
            ip = Path(tmp) / "inputs.csv"
            ep = Path(tmp) / "events.csv"
            write_table(ip, iter_input_rows("纸带", run_id="r5"), INPUT_FIELDS)
            write_table(ep, iter_event_rows([("ALLOC", 0, 1, 2)], run_id="r5"), EVENT_FIELDS)
            with ip.open("r", encoding="utf-8-sig", newline="") as stream:
                rows = list(__import__("csv").DictReader(stream))
            self.assertEqual([r["character"] for r in rows], ["纸", "带"])
            with ep.open("r", encoding="utf-8-sig", newline="") as stream:
                event = next(__import__("csv").DictReader(stream))
            self.assertEqual(event["event_type"], "ALLOC")
            self.assertEqual(event["uid"], "1")


if __name__ == "__main__":
    unittest.main()
