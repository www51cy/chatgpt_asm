"""Real G14-J incremental checkpoint/replay test on the frozen T3 path.

Set ASM_G14J_SOURCE_ROOT to the exact extracted G14-J frozen source root.
"""
from __future__ import annotations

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
sys.path.insert(0, str(SOURCE_ROOT / "source"))
sys.path.insert(0, str(SOURCE_ROOT))

from prior import DriftProbe
from run import tape
from phase_observer import PhaseObserverMixin
from checkpoint import capture_checkpoint, restore_checkpoint, verify_checkpoint
from incremental_checkpoint import IncrementalCheckpointWriter, replay_from_manifest


class ObservedDriftProbe(PhaseObserverMixin, DriftProbe):
    pass


def compare_state(test, left, right, tick):
    test.assertEqual(type(left).mro(), type(right).mro())
    test.assertEqual(set(vars(left)), set(vars(right)))
    for key, value in vars(left).items():
        other = getattr(right, key)
        if key == "nodes":
            test.assertEqual(
                [(uid, tuple(getattr(n, f) for f in n.__slots__)) for uid, n in value.items()],
                [(uid, tuple(getattr(n, f) for f in n.__slots__)) for uid, n in other.items()],
                (tick, key),
            )
        elif key == "rng":
            test.assertEqual(value.getstate(), other.getstate(), (tick, key))
        elif key == "step_fn":
            test.assertIs(value, other)
        else:
            test.assertEqual(type(value), type(other), (tick, key))
            test.assertEqual(value, other, (tick, key))


class G14JIncrementalCheckpointTests(unittest.TestCase):
    def test_real_machine_checkpoint_delta_replay_and_continuation(self):
        source_tape = tape("T3")
        source = ObservedDriftProbe(source_tape)
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "g14j-incremental"
            writer = IncrementalCheckpointWriter(out, checkpoint_every=25, flush_every=1)
            writer.start(source, run_id="g14j-t3-incremental")
            for tick in range(80):
                source.step(tick)
                if (tick + 1) % 25 == 0 or tick == 79:
                    writer.record(source)
            writer.close()

            rebuilt = replay_from_manifest(out, checkpoint_index=0)
            expected = capture_checkpoint(source, run_id="g14j-t3-incremental")
            self.assertEqual(verify_checkpoint(rebuilt), verify_checkpoint(expected))

            restored = ObservedDriftProbe(source_tape)
            restore_checkpoint(restored, rebuilt)
            compare_state(self, source, restored, "restore@80")

            for tick in range(80, 120):
                source.step(tick)
                restored.step(tick)
                compare_state(self, source, restored, tick)


if __name__ == "__main__":
    unittest.main()
