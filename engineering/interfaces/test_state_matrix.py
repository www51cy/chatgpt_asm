import json
import random
import hashlib
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace

from state_matrix import (
    EVENT_FIELDS, EXECUTION_FIELDS, INPUT_FIELDS, MEMORY_FIELDS, OBSERVED_PHASES,
    capture_node_tables, event_rows, input_rows, iter_event_rows, iter_input_rows,
    memory_rows_to_matrix, read_memory_csv, write_table,
)
from state_runtime import (
    LEDGER_FIELDS, RELATION_FIELDS, RUNTIME_FIELDS, capture_relation_rows,
    capture_runtime_rows, iter_ledger_rows, validate_pool_attribute_coverage,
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
            capture_node_tables(pool, run_id="r", tick=0, phase="pre_gate_guess")

    def test_only_declared_instrumented_phases_are_accepted(self):
        pool = SimpleNamespace(nodes={0: node(0, [0] * 92)})
        self.assertEqual(
            OBSERVED_PHASES,
            frozenset({"initial", "post_state_law", "post_ttl", "post_gate", "post_ISA", "post_tick"}),
        )
        for phase in OBSERVED_PHASES:
            rows, _ = capture_node_tables(pool, run_id="r-phase", tick=0, phase=phase)
            self.assertEqual(rows[0]["phase"], phase)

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

    def test_runtime_state_exports_config_cursor_hash_and_rng(self):
        tape = "纸带输入"
        pool = SimpleNamespace(
            capacity=3, budget=100, mode="repair", nextid=2, ttl=40000,
            scheduler="uid", scheduler_seed=960096, arm="default3",
            gate_isa="simultaneous", input_law="widened", reference=False,
            _next_tick=2, _input_tape=tape, _ran=False, _stepping=False,
            nodes={0: node(0, [0] * 92)}, rng=random.Random(7),
            step_fn=lambda x, ch: x,
            profile_record=lambda: {"profile": "path-b", "source_pin": "test-pin"},
        )
        rows = capture_runtime_rows(pool, run_id="r6", tick=1)
        values = {r["field"]: json.loads(r["value_json"]) for r in rows}
        self.assertEqual(len(RUNTIME_FIELDS), 4)
        self.assertEqual(values["input_cursor"], 2)
        self.assertEqual(values["input_tape_sha256"], hashlib.sha256(tape.encode()).hexdigest())
        self.assertEqual(values["remaining_input_sha256"], hashlib.sha256(tape[2:].encode()).hexdigest())
        self.assertEqual(values["profile_record"]["source_pin"], "test-pin")
        self.assertIn("scheduler_rng_state", values)
        self.assertEqual(values["node_count"], 1)

    def test_sparse_relations_export_ancestry_validation_lease_and_source(self):
        parent = node(0, [0] * 92)
        parent.child = 1
        child = node(1, [None] * 92)
        pool = SimpleNamespace(
            nodes={0: parent, 1: child},
            parent_map={0: (-1, 0, 0), 1: (0, 0, 1)},
            validated={(0, 1)}, leases={(0, 1): {48, 49}},
            reg_source={0: {"tick": 1, "op": 1, "ptr": 4, "value": 2}},
        )
        rows = capture_relation_rows(pool, run_id="r7", tick=2)
        kinds = [r["relation_type"] for r in rows]
        self.assertEqual(kinds.count("ancestry"), 2)
        self.assertEqual(kinds.count("child_pointer"), 1)
        self.assertEqual(kinds.count("validated_copy"), 1)
        self.assertEqual(kinds.count("program_lease"), 2)
        self.assertEqual(kinds.count("register_source"), 1)
        self.assertEqual(set(rows[0]), set(RELATION_FIELDS))

    def test_dynamic_ledgers_export_without_mutation(self):
        pool = SimpleNamespace(
            events=[("ALLOC", 0, 0, 1)],
            alloc_band={1: (0, 1, 2)},
            full_seen={1},
            nodes={}, parent_map={}, validated=set(), leases={}, reg_source={},
        )
        before = (list(pool.events), dict(pool.alloc_band), set(pool.full_seen))
        rows = list(iter_ledger_rows(pool, run_id="r8", tick=4))
        after = (list(pool.events), dict(pool.alloc_band), set(pool.full_seen))
        self.assertEqual(before, after)
        self.assertEqual({r["ledger_name"] for r in rows}, {"events", "alloc_band", "full_seen"})
        self.assertEqual(set(rows[0]), set(LEDGER_FIELDS))

    def test_unclassified_pool_attribute_fails_closed(self):
        pool = SimpleNamespace(nodes={}, unexpected_state=7)
        with self.assertRaisesRegex(ValueError, "unclassified pool attributes"):
            validate_pool_attribute_coverage(pool)

    def test_unsupported_ledger_value_fails_closed(self):
        pool = SimpleNamespace(
            nodes={}, parent_map={}, validated=set(), leases={}, reg_source={},
            events=[object()],
        )
        with self.assertRaisesRegex(TypeError, "unsupported value"):
            list(iter_ledger_rows(pool, run_id="r9", tick=0))


if __name__ == "__main__":
    unittest.main()
