import json
import tempfile
import unittest
from pathlib import Path

from checkpoint import capture_checkpoint, restore_checkpoint, verify_checkpoint
from incremental_checkpoint import (
    DELTA_FIELDS, IncrementalCheckpointWriter, replay_from_manifest,
)
from test_checkpoint import MiniPool


class IncrementalCheckpointTests(unittest.TestCase):
    def test_segmented_deltas_replay_exactly_to_full_checkpoint(self):
        source = MiniPool()
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "incremental"
            writer = IncrementalCheckpointWriter(out, checkpoint_every=2, flush_every=1)
            writer.start(source, run_id="mini-run")
            for tick in range(5):
                source._next_tick += 1
                source.active_steps[0] += 1
                source.events.append(("STEP", tick, source.active_steps[0]))
                source.reg_source = {0: {"tick": tick, "value": tick % 3}}
                if tick in (1, 3, 4):
                    writer.record(source)
            writer.close()

            manifest = json.loads((out / "manifest.json").read_text())
            self.assertEqual([c["next_tick"] for c in manifest["checkpoints"]], [2, 4, 6])
            self.assertEqual([(s["from_next_tick"], s["to_next_tick"]) for s in manifest["segments"]],
                             [(2, 4), (4, 6), (6, 7)])
            for segment in manifest["segments"]:
                with (out / segment["file"]).open(encoding="utf-8-sig", newline="") as stream:
                    import csv
                    reader = csv.DictReader(stream)
                    self.assertEqual(tuple(reader.fieldnames), DELTA_FIELDS)
                    rows = list(reader)
                    self.assertTrue(rows)
                    self.assertTrue(any(row["op"] == "append" for row in rows))

            rebuilt = replay_from_manifest(out, checkpoint_index=0)
            rebuilt_from_middle = replay_from_manifest(out, checkpoint_index=1)
            expected = capture_checkpoint(source, run_id="mini-run")
            self.assertEqual(verify_checkpoint(rebuilt_from_middle), verify_checkpoint(expected))
            self.assertEqual(verify_checkpoint(rebuilt), verify_checkpoint(expected))

            target = MiniPool()
            restore_checkpoint(target, rebuilt)
            self.assertEqual(target._next_tick, source._next_tick)
            self.assertEqual(target.events, source.events)
            self.assertEqual(target.active_steps, source.active_steps)
            self.assertEqual(target.reg_source, source.reg_source)
            self.assertEqual(target.rng.getstate(), source.rng.getstate())

    def test_checkpoint_interval_bound_is_enforced(self):
        source = MiniPool()
        with tempfile.TemporaryDirectory() as tmp:
            writer = IncrementalCheckpointWriter(Path(tmp) / "bad", checkpoint_every=2)
            writer.start(source, run_id="mini-run")
            source._next_tick += 3
            with self.assertRaisesRegex(ValueError, "interval exceeded"):
                writer.record(source)
            source._next_tick -= 3
            writer.close()

    def test_delta_file_tampering_rejected(self):
        source = MiniPool()
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "tamper"
            writer = IncrementalCheckpointWriter(out, checkpoint_every=1)
            writer.start(source, run_id="mini-run")
            source._next_tick += 1
            source.events.append(("STEP", 1))
            writer.record(source)
            writer.close()
            manifest = json.loads((out / "manifest.json").read_text())
            segment = out / manifest["segments"][0]["file"]
            segment.write_text(segment.read_text() + "tamper\n")
            with self.assertRaisesRegex(ValueError, "SHA256"):
                replay_from_manifest(out)


class ManifestMetadataTamperTests(unittest.TestCase):
    """C9.delta: manifest advisory metadata must agree with SHA-bound file content.

    Each case mutates ONLY manifest.json (file SHAs stay valid) and asserts the
    replay is rejected. These reproduce the pre-fix acceptance gap recorded in
    artifacts/U1_FUTURE_STATE_CLOSURE/negatives/.
    """

    def _build(self, workdir):
        source = MiniPool()
        out = Path(workdir) / "inc"
        writer = IncrementalCheckpointWriter(out, checkpoint_every=2, flush_every=1)
        writer.start(source, run_id="mini-run")
        for tick in range(5):
            source._next_tick += 1
            source.active_steps[0] += 1
            source.events.append(("STEP", tick, source.active_steps[0]))
            source.reg_source = {0: {"tick": tick, "value": tick % 3}}
            if tick in (1, 3, 4):
                writer.record(source)
        writer.close()
        return out

    def _rewrite(self, out, manifest):
        (out / "manifest.json").write_text(
            json.dumps(manifest, ensure_ascii=False, sort_keys=True, indent=2) + "\n")

    def test_manifest_run_id_mismatch_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = self._build(tmp)
            manifest = json.loads((out / "manifest.json").read_text())
            manifest["run_id"] = "evil-run"
            self._rewrite(out, manifest)
            with self.assertRaisesRegex(ValueError, "run_id"):
                replay_from_manifest(out)

    def test_manifest_interior_endpoint_mismatch_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = self._build(tmp)
            manifest = json.loads((out / "manifest.json").read_text())
            manifest["segments"][1]["to_next_tick"] = 5
            manifest["segments"][2]["from_next_tick"] = 5
            self._rewrite(out, manifest)
            with self.assertRaisesRegex(ValueError, "endpoints disagree"):
                replay_from_manifest(out)

    def test_manifest_segment_rows_mismatch_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = self._build(tmp)
            manifest = json.loads((out / "manifest.json").read_text())
            manifest["segments"][0]["rows"] += 1
            self._rewrite(out, manifest)
            with self.assertRaisesRegex(ValueError, "row count disagrees"):
                replay_from_manifest(out)

    def test_manifest_final_boundary_mismatch_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = self._build(tmp)
            manifest = json.loads((out / "manifest.json").read_text())
            manifest["segments"][-1]["to_next_tick"] += 1
            manifest["current_next_tick"] += 1
            self._rewrite(out, manifest)
            with self.assertRaises(ValueError):
                replay_from_manifest(out)


if __name__ == "__main__":
    unittest.main()
