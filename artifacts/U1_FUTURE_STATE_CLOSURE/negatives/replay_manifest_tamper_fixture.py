#!/usr/bin/env python3
"""C9.delta negative fixtures: manifest metadata forged while file SHAs stay valid.

The gap under test (decisions/U1_FUTURE_STATE_CLOSURE.md sec.27 step 3, and
science/U1_FUTURE_STATE_CLOSURE_AUDIT.md sec.2 C9.delta): ``replay_from_manifest``
validated file SHAs but never cross-checked the SHA-bound CSV *content* or the
checkpoint *payload* against the manifest's advisory metadata (run_id, per-file
endpoints, per-file row counts, reconstructed final boundary). A manifest whose
declared metadata disagrees with the intact files was therefore accepted.

Each case builds a fresh incremental directory, mutates ONLY manifest.json
(never a SHA-bound file), then calls the original ``replay_from_manifest``.
Pre-fix every tamper is ACCEPTED; post-fix every tamper must be REJECTED.

Run (canonical interface PYTHONPATH):
    PYTHONPATH=engineering/interfaces python3 \
        artifacts/U1_FUTURE_STATE_CLOSURE/negatives/replay_manifest_tamper_fixture.py
"""
from __future__ import annotations

import csv
import json
import pathlib
import sys
import tempfile

ROOT = pathlib.Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "engineering" / "interfaces"))

from incremental_checkpoint import IncrementalCheckpointWriter, replay_from_manifest  # noqa: E402
from test_checkpoint import MiniPool  # noqa: E402


def _build(workdir, *, checkpoint_every):
    """Create a valid, fully written incremental directory; return its Path."""
    source = MiniPool()
    out = pathlib.Path(workdir) / "inc"
    writer = IncrementalCheckpointWriter(out, checkpoint_every=checkpoint_every, flush_every=1)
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


def _manifest(out):
    return json.loads((out / "manifest.json").read_text(encoding="utf-8"))


def _write_manifest(out, manifest):
    (out / "manifest.json").write_text(
        json.dumps(manifest, ensure_ascii=False, sort_keys=True, indent=2) + "\n",
        encoding="utf-8")


def _csv_rows(out, name):
    with (out / name).open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def _run(out):
    """Return 'ACCEPTED' or 'REJECTED:<msg>' for one tampered directory."""
    try:
        rebuilt = replay_from_manifest(out, checkpoint_index=0)
    except Exception as exc:  # noqa: BLE001 - fixture records any rejection reason
        return "REJECTED:%s: %s" % (type(exc).__name__, exc)
    return "ACCEPTED next_tick=%s" % rebuilt["payload"]["next_tick"]


def tamper_run_id(out):
    m = _manifest(out)
    m["run_id"] = "evil-run"
    _write_manifest(out, m)


def tamper_interior_endpoint(out):
    # Self-consistent declared chain: seg[1] shortened to (4,5); seg[2].from -> 5,
    # final stays 7. Only manifest metadata moves; the CSVs are untouched.
    m = _manifest(out)
    m["segments"][1]["to_next_tick"] = 5
    m["segments"][2]["from_next_tick"] = 5
    _write_manifest(out, m)


def tamper_segment_rows(out):
    m = _manifest(out)
    m["segments"][0]["rows"] = m["segments"][0]["rows"] + 1
    _write_manifest(out, m)


def tamper_final_boundary(out):
    # Stretch the last declared segment by +1 and follow it in current_next_tick;
    # the intact CSV still reconstructs to the true (shorter) final tick.
    m = _manifest(out)
    last = m["segments"][-1]
    last["to_next_tick"] = last["to_next_tick"] + 1
    m["current_next_tick"] = m["current_next_tick"] + 1
    _write_manifest(out, m)


CASES = [
    ("N1_run_id", tamper_run_id),
    ("N2_interior_endpoint", tamper_interior_endpoint),
    ("N3_segment_rows", tamper_segment_rows),
    ("N4_final_boundary", tamper_final_boundary),
]


def main():
    results = {}
    with tempfile.TemporaryDirectory() as tmp:
        for name, tamper in CASES:
            case_dir = pathlib.Path(tmp) / name
            case_dir.mkdir()
            out = _build(case_dir, checkpoint_every=2)
            tamper(out)
            results[name] = _run(out)
    print(json.dumps(results, ensure_ascii=False, indent=2))
    rejected = sum(1 for v in results.values() if v.startswith("REJECTED"))
    accepted = sum(1 for v in results.values() if v.startswith("ACCEPTED"))
    print("SUMMARY accepted=%d rejected=%d of %d" % (accepted, rejected, len(results)),
          file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
