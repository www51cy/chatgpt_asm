#!/usr/bin/env python3
"""P0 pre-fix reproduction: a legitimate multi-group delta CSV is rejected.

decisions/U1_FUTURE_STATE_CLOSURE.md sec.29 P0: on the 4d073ec interface, first
reproduce that a *legal* multi-tick CSV segment -- one segment file that carries
several per-tick diff groups (ordinals restarting per group) -- is rejected by
``replay_from_manifest``.

Root cause (pre-fix ``_segment_row_stats``): it remembers the FIRST row's
(from_next_tick, to_next_tick) and raises ``delta segment mixes tick groups`` the
first time any later row carries a different tick pair. But the writer packs many
per-tick groups into one segment file until ``checkpoint_every`` ticks elapse, so
a correct multi-group file is mis-classified as corrupt.

This script is MiniPool-only: zero real-machine steps.

Run:
    PYTHONPATH=engineering/interfaces python3 \
        artifacts/U1_FUTURE_STATE_CLOSURE/corrective_round_29/p0_repro_multi_group.py
"""
from __future__ import annotations

import csv
import json
import pathlib
import sys
import tempfile

ROOT = pathlib.Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "engineering" / "interfaces"))

from incremental_checkpoint import (  # noqa: E402
    DELTA_FIELDS, IncrementalCheckpointWriter, replay_from_manifest,
)
from test_checkpoint import MiniPool  # noqa: E402


def build_multi_group(workdir):
    """checkpoint_every=4 + record every tick -> one file has 4 groups (2,3)..(5,6)."""
    source = MiniPool()                      # _next_tick starts at 2
    out = pathlib.Path(workdir) / "inc"
    writer = IncrementalCheckpointWriter(out, checkpoint_every=4, flush_every=1)
    writer.start(source, run_id="multi-run")
    for tick in range(9):                    # next_tick 3..11
        source._next_tick += 1
        source.active_steps[0] += 1
        source.events.append(("STEP", tick, source.active_steps[0]))
        source.reg_source = {0: {"tick": tick, "value": tick % 3}}
        writer.record(source)
    writer.close()
    return out


def segment_group_shapes(out):
    manifest = json.loads((out / "manifest.json").read_text(encoding="utf-8"))
    shapes = []
    for seg in manifest["segments"]:
        with (out / seg["file"]).open(encoding="utf-8-sig", newline="") as stream:
            reader = csv.DictReader(stream)
            assert tuple(reader.fieldnames) == DELTA_FIELDS
            pairs = []
            for row in reader:
                pair = (int(row["from_next_tick"]), int(row["to_next_tick"]))
                if not pairs or pairs[-1] != pair:
                    pairs.append(pair)
        shapes.append({"file": seg["file"],
                       "declared": [seg["from_next_tick"], seg["to_next_tick"]],
                       "groups": pairs})
    return manifest, shapes


def main():
    with tempfile.TemporaryDirectory() as tmp:
        out = build_multi_group(tmp)
        manifest, shapes = segment_group_shapes(out)
        try:
            rebuilt = replay_from_manifest(out, checkpoint_index=0)
        except Exception as exc:  # noqa: BLE001 - pre-fix expectation: rejection
            outcome = "REJECTED"
            reason = "%s: %s" % (type(exc).__name__, exc)
        else:
            outcome = "ACCEPTED"
            reason = "next_tick=%s" % rebuilt["payload"]["next_tick"]
        report = {
            "fixture": "P0_REPRO_MULTI_GROUP",
            "manifest_checkpoints": [c["next_tick"] for c in manifest["checkpoints"]],
            "segment_shapes": shapes,
            "multi_group_files": [s["file"] for s in shapes if len(s["groups"]) > 1],
            "outcome": outcome,
            "reason": reason,
        }
        print(json.dumps(report, ensure_ascii=False, indent=2))
        return 0


if __name__ == "__main__":
    raise SystemExit(main())
