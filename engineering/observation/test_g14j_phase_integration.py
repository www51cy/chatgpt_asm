"""Real G14-J phase-hook integration test; no frozen engine source is modified.

Set ASM_G14J_SOURCE_ROOT to the exact extracted G14-J source root containing
prior.py, run.py, and source/asm_core/. Run from the repository root with unittest.
"""
from __future__ import annotations

import csv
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
from state_matrix import (
    MEMORY_FIELDS, EXECUTION_FIELDS, EVENT_FIELDS,
    capture_node_tables, iter_event_rows, write_table,
)

RUN_ID = "g14j-t3-phase"
CUT = 24270
HORIZON = CUT + 1
REFERENCE = ROOT / "artifacts" / "E5" / "raw"


class ObservedDriftProbe(PhaseObserverMixin, DriftProbe):
    """Observer-only subclass; frozen DriftProbe and its source remain untouched."""


def node_state(pool):
    return tuple((uid, tuple(getattr(node, field) for field in node.__slots__))
                 for uid, node in pool.nodes.items())


def assert_pool_equal(test: unittest.TestCase, control, observed):
    test.assertEqual(set(vars(control)), set(vars(observed)))
    test.assertEqual(type(control).mro()[1:], type(observed).mro()[3:])
    for name, left in vars(control).items():
        right = getattr(observed, name)
        if name == "nodes":
            test.assertEqual(node_state(control), node_state(observed))
        elif name == "rng":
            test.assertEqual(left.getstate(), right.getstate())
        elif name == "step_fn":
            test.assertEqual((left.__module__, left.__qualname__),
                             (right.__module__, right.__qualname__))
        else:
            test.assertEqual(type(left), type(right), name)
            test.assertEqual(left, right, name)


def read_rows(path):
    with Path(path).open("r", encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def row_multiset(rows):
    return sorted(tuple(sorted(row.items())) for row in rows)


class G14JPhaseIntegrationTests(unittest.TestCase):
    def test_real_tick_hooks_noninterference_and_phase_csv_replay(self):
        source_tape = tape("T3")
        control = DriftProbe(source_tape)
        observed = ObservedDriftProbe(source_tape)
        callbacks = []
        memory_rows, execution_rows = [], []

        def sink(pool, tick, phase):
            callbacks.append((tick, phase))
            if (tick == CUT - 1 and phase == "post_tick") or tick == CUT:
                memory, execution = capture_node_tables(
                    pool, run_id=RUN_ID, tick=tick, phase=phase
                )
                memory_rows.extend(memory)
                execution_rows.extend(execution)

        attach_phase_sink(observed, sink)
        try:
            for tick in range(HORIZON):
                control.step(tick)
                observed.step(tick)
                self.assertEqual(node_state(control), node_state(observed), tick)
                for field in ("parent_map", "leases", "validated", "reg_source",
                              "nextid", "events", "removed", "_next_tick"):
                    self.assertEqual(getattr(control, field), getattr(observed, field),
                                     (tick, field))
        finally:
            detach_phase_sink(observed)

        # Five callbacks are emitted in real method order for every completed tick.
        self.assertEqual(len(callbacks), HORIZON * len(PHASES))
        for index, (tick, phase) in enumerate(callbacks):
            expected_tick, phase_index = divmod(index, len(PHASES))
            self.assertEqual(tick, expected_tick)
            self.assertEqual(phase, PHASES[phase_index])

        # The observer adds no instance fields and leaves the complete terminal state equal.
        assert_pool_equal(self, control, observed)
        births_control = [event for event in control.events if event[0] == "BIRTH"]
        births_observed = [event for event in observed.events if event[0] == "BIRTH"]
        self.assertEqual(births_control, births_observed)
        self.assertEqual([event[1] for event in births_observed], [CUT])

        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp)
            write_table(out / "phase_memory.csv", memory_rows, MEMORY_FIELDS)
            write_table(out / "phase_execution.csv", execution_rows, EXECUTION_FIELDS)
            birth_rows = [event for event in observed.events
                          if event[0] == "BIRTH" and event[1] == CUT]
            write_table(out / "phase_events.csv",
                        iter_event_rows(birth_rows, run_id=RUN_ID), EVENT_FIELDS)

            # 27 content-trit changes occurred in the state-law update from the previous
            # completed tick to post_state_law; later phases do not alter memory at this tick.
            by_key = {(int(row["tick"]), row["phase"], int(row["uid"])): row
                      for row in memory_rows}
            before = by_key[(CUT - 1, "post_tick", 0)]
            after = by_key[(CUT, "post_state_law", 0)]
            delta = []
            for address in range(48):
                old, new = before[f"m{address:02d}"], after[f"m{address:02d}"]
                if old != new:
                    delta.append({
                        "tick_before": CUT - 1, "tick_after": CUT, "uid": 0,
                        "address": address, "before": old, "after": new,
                        "change_kind": "changed",
                        "delta_mod3": (int(new) - int(old)) % 3,
                    })
            write_table(out / "phase_delta.csv", delta,
                        ("tick_before", "tick_after", "uid", "address",
                         "before", "after", "change_kind", "delta_mod3"))

            for name in ("phase_memory.csv", "phase_execution.csv",
                         "phase_events.csv", "phase_delta.csv"):
                self.assertEqual(
                    row_multiset(read_rows(out / name)),
                    row_multiset(read_rows(REFERENCE / name)), name
                )

        self.assertEqual(len(delta), 27)
        self.assertEqual(len(memory_rows), 12)
        self.assertEqual(len(execution_rows), 12)
        self.assertEqual(len(births_observed), 1)
        self.assertEqual(len(vars(control)), len(vars(observed)))


if __name__ == "__main__":
    unittest.main()
