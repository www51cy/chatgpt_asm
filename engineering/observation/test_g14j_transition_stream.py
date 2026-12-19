"""Real G14-J transition export at the first changed gate-write boundary."""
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
sys.path.insert(0, str(ROOT / "repo" / "engineering" / "interfaces"))
sys.path.insert(0, str(ROOT / "engineering" / "interfaces"))
sys.path.insert(0, str(ROOT / "engineering" / "observation"))
sys.path.insert(0, str(SOURCE_ROOT / "source"))
sys.path.insert(0, str(SOURCE_ROOT))

from prior import DriftProbe
from run import tape
from phase_observer import PhaseObserverMixin, attach_phase_sink, detach_phase_sink
from streaming import CsvStreamWriter
from transitions import TRANSITION_FIELDS, capture_state_frame, iter_transitions


class ObservedDriftProbe(PhaseObserverMixin, DriftProbe):
    pass


class G14JTransitionStreamTests(unittest.TestCase):
    def test_real_gate_write_exports_typed_transition_rows(self):
        pool = ObservedDriftProbe(tape("T3"))
        frames = {}

        def sink(current, tick, phase):
            if tick == 106 and phase in ("post_ttl", "post_gate"):
                frames[phase] = capture_state_frame(
                    current, run_id="g14j-t3-transition", tick=tick, phase=phase
                )

        attach_phase_sink(pool, sink)
        try:
            for tick in range(107):
                pool.step(tick)
        finally:
            detach_phase_sink(pool)

        self.assertEqual(set(frames), {"post_ttl", "post_gate"})
        rows = list(iter_transitions(frames["post_ttl"], frames["post_gate"]))
        memory = [r for r in rows if r["entity_type"] == "memory" and r["attribute"] == "m76"]
        self.assertEqual(len(memory), 1)
        self.assertEqual((memory[0]["before_json"], memory[0]["after_json"], memory[0]["change_kind"]),
                         ("0", "1", "changed"))
        fault = [r for r in rows if r["entity_type"] == "execution" and r["attribute"] == "fault"]
        self.assertEqual(len(fault), 1)
        self.assertEqual((fault[0]["before_json"], fault[0]["after_json"]), ("1", "0"))
        pc = [r for r in rows if r["entity_type"] == "execution" and r["attribute"] == "pc"]
        self.assertEqual((pc[0]["before_json"], pc[0]["after_json"]), ("11", "0"))

        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "transitions.csv"
            with CsvStreamWriter(path, TRANSITION_FIELDS, flush_every=1) as writer:
                writer.write_rows(rows)
            with path.open(encoding="utf-8-sig", newline="") as stream:
                saved = list(csv.DictReader(stream))
        self.assertEqual(len(saved), len(rows))
        self.assertEqual([r["sequence"] for r in saved], [str(i) for i in range(len(rows))])


if __name__ == "__main__":
    unittest.main()
