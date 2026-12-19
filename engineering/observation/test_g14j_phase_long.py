"""160k real G14-J phase-hook test against frozen T3 baseline fingerprints."""
from __future__ import annotations

import hashlib
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SOURCE_ROOT = Path(os.environ.get("ASM_G14J_SOURCE_ROOT", ""))
if not (SOURCE_ROOT / "prior.py").is_file() or not (SOURCE_ROOT / "source" / "asm_core").is_dir():
    raise RuntimeError("Set ASM_G14J_SOURCE_ROOT to the exact extracted G14-J source root")
sys.path.insert(0, str(ROOT / "engineering" / "interfaces"))
sys.path.insert(0, str(SOURCE_ROOT / "source"))
sys.path.insert(0, str(SOURCE_ROOT))

from prior import DriftProbe
from run import tape
from phase_observer import PhaseObserverMixin, PHASES, attach_phase_sink, detach_phase_sink
from state_matrix import MEMORY_FIELDS, EXECUTION_FIELDS, write_table, capture_node_tables

HORIZON = 160000
EXPECTED = {
    "events": "be176676b8e818932c146d12b36fef6b4cee19b04975b32dfef19d5d614d58f4",
    "copy_writes": "5a414745dff69c764912af01c8f1c3eac0af31ff99b628d6c8394f25d7d8551a",
    "removed": "feff4b7455c71c746be22306fbbd46cba6fc8321844ba6e1a85eab3ab3d4b037",
}


class ObservedDriftProbe(PhaseObserverMixin, DriftProbe):
    pass


def digest(value):
    raw = json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()
    return hashlib.sha256(raw).hexdigest()


def read_rows(path):
    import csv
    with Path(path).open("r", encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def row_multiset(rows):
    return sorted(tuple(sorted(row.items())) for row in rows)


def matrix_diff(before_rows, after_rows):
    before = {r["uid"]: r for r in before_rows}
    after = {r["uid"]: r for r in after_rows}
    changes = []
    for uid, old_row in before.items():
        new_row = after[uid]
        for address in range(92):
            old, new = old_row[f"m{address:02d}"], new_row[f"m{address:02d}"]
            if old != new:
                changes.append((uid, address, old, new))
    return changes


class G14JPhaseLongTests(unittest.TestCase):
    def test_real_phase_hooks_cover_gate_and_ttl_on_full_t3(self):
        pool = ObservedDriftProbe(tape("T3"))
        callback_count = 0
        last_removed_count = 0
        gate_start = 0
        pre_gate_snapshot = None
        first_gate_tick = None
        first_ttl_tick = None
        snapshots = {"gate": {}, "ttl": {}}
        gate_write_rows = []
        ttl_rows = []

        def snap(tick, phase):
            memory, execution = capture_node_tables(
                pool, run_id="g14j-t3-full-phase", tick=tick, phase=phase
            )
            return memory, execution

        def sink(current, tick, phase):
            nonlocal callback_count, last_removed_count, gate_start
            nonlocal pre_gate_snapshot, first_gate_tick, first_ttl_tick
            expected_tick, phase_index = divmod(callback_count, len(PHASES))
            self.assertEqual((tick, phase), (expected_tick, PHASES[phase_index]))
            callback_count += 1

            if phase == "post_ttl":
                gate_start = len(current.generic_writes)
                pre_gate_snapshot = snap(tick, phase)
                if first_ttl_tick is None and len(current.removed) > last_removed_count:
                    first_ttl_tick = tick
                    snapshots["ttl"][phase] = snap(tick, phase)
                    ttl_rows.extend(r for r in current.removed if r[0] == tick)
                last_removed_count = len(current.removed)
            elif phase == "post_gate":
                new_writes = current.generic_writes[gate_start:]
                if first_gate_tick is None and any(w.get("changed") for w in new_writes):
                    first_gate_tick = tick
                    snapshots["gate"]["post_ttl"] = pre_gate_snapshot
                    snapshots["gate"][phase] = snap(tick, phase)
                    gate_write_rows.extend(new_writes)
                if first_ttl_tick == tick:
                    snapshots["ttl"][phase] = snap(tick, phase)
            elif phase in ("post_ISA", "post_tick"):
                if first_gate_tick == tick:
                    snapshots["gate"][phase] = snap(tick, phase)
                if first_ttl_tick == tick:
                    snapshots["ttl"][phase] = snap(tick, phase)

        attach_phase_sink(pool, sink)
        try:
            for tick in range(HORIZON):
                pool.step(tick)
        finally:
            detach_phase_sink(pool)

        self.assertEqual(callback_count, HORIZON * len(PHASES))
        self.assertEqual(digest(pool.events), EXPECTED["events"])
        self.assertEqual(digest(pool.copy_writes), EXPECTED["copy_writes"])
        self.assertEqual(digest(pool.removed), EXPECTED["removed"])
        self.assertEqual(len(pool.generic_writes), 3767)
        self.assertEqual([e[1] for e in pool.events if e[0] == "BIRTH"],
                         [24270, 31720, 38387])
        self.assertEqual([e[0] for e in pool.removed], [64270, 78387, 80715])
        self.assertEqual(first_gate_tick, 106)
        self.assertEqual(first_ttl_tick, 64270)
        self.assertEqual(gate_write_rows[0]["tick"], 106)
        self.assertEqual(gate_write_rows[0]["address"], 76)
        self.assertEqual((gate_write_rows[0]["old"], gate_write_rows[0]["new"]), (0, 1))
        self.assertEqual(
            matrix_diff(snapshots["gate"]["post_ttl"][0],
                        snapshots["gate"]["post_gate"][0]),
            [(0, 76, 0, 1)],
        )
        self.assertEqual([r[1] for r in ttl_rows], [1])
        ttl_exec = snapshots["ttl"]["post_ttl"][1]
        self.assertNotIn(1, {r["uid"] for r in ttl_exec})

        output_dir = os.environ.get("ASM_E5_PHASE_OUTPUT_DIR")
        if output_dir:
            out = Path(output_dir)
            out.mkdir(parents=True, exist_ok=True)
            self._write_phase_artifacts(out, snapshots, gate_write_rows, ttl_rows)
        else:
            with tempfile.TemporaryDirectory() as tmp:
                self._write_phase_artifacts(Path(tmp), snapshots, gate_write_rows, ttl_rows)

    @staticmethod
    def _write_phase_artifacts(out, snapshots, gate_write_rows, ttl_rows):
        for event in ("gate", "ttl"):
            for phase, (memory, execution) in snapshots[event].items():
                write_table(out / f"{event}_{phase}_memory.csv", memory, MEMORY_FIELDS)
                write_table(out / f"{event}_{phase}_execution.csv", execution, EXECUTION_FIELDS)
        write_table(out / "gate_writes.csv", gate_write_rows,
                    tuple(gate_write_rows[0].keys()))
        write_table(out / "ttl_removed.csv",
                    (dict(tick=r[0], uid=r[1], generation=r[2], live=r[3], halt=r[4])
                     for r in ttl_rows),
                    ("tick", "uid", "generation", "live", "halt"))
        reference = ROOT / "artifacts" / "E5" / "raw" / "gate_ttl"
        if reference.is_dir():
            for generated in out.glob("*.csv"):
                expected = reference / generated.name
                if expected.is_file():
                    if row_multiset(read_rows(generated)) != row_multiset(read_rows(expected)):
                        raise AssertionError(f"raw phase artifact mismatch: {generated.name}")


if __name__ == "__main__":
    unittest.main()
