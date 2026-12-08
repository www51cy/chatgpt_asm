#!/usr/bin/env python3
"""P0 matrix: multi-group compatibility + tampered-metadata rejection cases.

Each case is selected with ``--case NAME`` so the driver (run_p0_cases.py) can run
it as its own process and record a real exit code. A case prints one JSON object
and exits 0 only when its expected outcome is achieved.

Groups:
  pos_*  legitimate multi-group segments must ACCEPT and reconstruct to the full
         checkpoint payload, replaying from the start checkpoint AND from a
         middle checkpoint (suffix semantics; not full-history certification).
  neg_single_*  the four original single-group metadata tampers (N1..N4). Each
         must be REJECTED; the actual ValueError message is recorded.
  mal_*  malicious multi-group tampers where the segment file is mutated and its
         SHA256 is recomputed into the manifest (so the declared SHA always
         matches the file): rejection must therefore come from the intended
         structure/metadata guard, never from the outer file-hash check.

Every case is MiniPool-only: zero real-machine steps.

Run:
    PYTHONPATH=engineering/interfaces python3 \
        artifacts/U1_FUTURE_STATE_CLOSURE/corrective_round_29/p0_matrix.py --case pos_multi_group_from_start
"""
from __future__ import annotations

import argparse
import csv
import json
import pathlib
import sys
import tempfile

ROOT = pathlib.Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "engineering" / "interfaces"))

from checkpoint import capture_checkpoint, verify_checkpoint  # noqa: E402
from incremental_checkpoint import (  # noqa: E402
    DELTA_FIELDS, IncrementalCheckpointWriter, _file_sha, replay_from_manifest,
)
from test_checkpoint import MiniPool  # noqa: E402

csv.field_size_limit(min(sys.maxsize, 256 * 1024 * 1024))


# --------------------------------------------------------------------------- builds
def build_multi_group(workdir):
    """checkpoint_every=4, record every tick for 9 ticks.

    Segments: (2,6),(6,10),(10,11). The first two are multi-group (4 groups each);
    the last is single-group. Checkpoints: [2,6,10].
    """
    source = MiniPool()
    out = pathlib.Path(workdir) / "inc"
    writer = IncrementalCheckpointWriter(out, checkpoint_every=4, flush_every=1)
    writer.start(source, run_id="multi-run")
    for tick in range(9):
        source._next_tick += 1
        source.active_steps[0] += 1
        source.events.append(("STEP", tick, source.active_steps[0]))
        source.reg_source = {0: {"tick": tick, "value": tick % 3}}
        writer.record(source)
    writer.close()
    return out, source


def build_single_group(workdir):
    """checkpoint_every=2, record at ticks 1,3,4 -> segments [(2,4),(4,6),(6,7)]."""
    source = MiniPool()
    out = pathlib.Path(workdir) / "inc"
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
    return out, source


# --------------------------------------------------------------------------- helpers
def _manifest(out):
    return json.loads((out / "manifest.json").read_text(encoding="utf-8"))


def _write_manifest(out, manifest):
    (out / "manifest.json").write_text(
        json.dumps(manifest, ensure_ascii=False, sort_keys=True, indent=2) + "\n",
        encoding="utf-8")


def _read_rows(path):
    with pathlib.Path(path).open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def _write_rows(path, rows):
    with pathlib.Path(path).open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(DELTA_FIELDS))
        writer.writeheader()
        writer.writerows(rows)


def _segment_path(out, manifest, index):
    return out / manifest["segments"][index]["file"]


def _rehash(out, manifest, index, *, rows=None):
    """Recompute the segment file SHA256 (and optionally rows) into the manifest."""
    seg = manifest["segments"][index]
    seg["sha256"] = _file_sha(out / seg["file"])
    if rows is not None:
        seg["rows"] = rows
    _write_manifest(out, manifest)


def _try_replay(out, index=0):
    try:
        rebuilt = replay_from_manifest(out, checkpoint_index=index)
    except Exception as exc:  # noqa: BLE001 - record any rejection reason
        return "REJECTED", "%s: %s" % (type(exc).__name__, exc), None
    return "ACCEPTED", "next_tick=%s" % rebuilt["payload"]["next_tick"], rebuilt


# --------------------------------------------------------------------------- cases
def pos_multi_group(workdir, index, label):
    out, source = build_multi_group(workdir)
    full = verify_checkpoint(capture_checkpoint(source, run_id="multi-run"))
    outcome, message, rebuilt = _try_replay(out, index=index)
    equal = rebuilt is not None and verify_checkpoint(rebuilt) == full
    ok = outcome == "ACCEPTED" and equal
    return {"case": label, "expected": "ACCEPTED and payload==full",
            "checkpoint_index": index, "outcome": outcome, "message": message,
            "payload_equals_full_checkpoint": equal, "ok": ok}


def neg_single(workdir, label, mutate, expected_substr):
    out, _ = build_single_group(workdir)
    manifest = _manifest(out)
    mutate(manifest)
    _write_manifest(out, manifest)
    outcome, message, _ = _try_replay(out)
    ok = outcome == "REJECTED" and (expected_substr in message)
    return {"case": label, "expected": "REJECTED containing %r" % expected_substr,
            "outcome": outcome, "message": message, "ok": ok}


def mal_multi(workdir, label, mutate, expected_substr):
    out, _ = build_multi_group(workdir)
    manifest = _manifest(out)
    rows_hint = mutate(out, manifest)  # may rewrite a file; returns new rows or None
    # The mutator recomputes SHA; assert the outer hash matches before replay.
    _rehash(out, manifest, 0, rows=rows_hint)
    sha_matches = _file_sha(_segment_path(out, manifest, 0)) == \
        _manifest(out)["segments"][0]["sha256"]
    outcome, message, _ = _try_replay(out)
    ok = outcome == "REJECTED" and (expected_substr in message) and sha_matches
    return {"case": label, "expected": "REJECTED containing %r (SHA recomputed)" % expected_substr,
            "sha_matches_after_tamper": sha_matches, "outcome": outcome,
            "message": message, "ok": ok}


# --- single-group mutators (N1..N4) -------------------------------------------------
def _n1_run_id(m):
    m["run_id"] = "evil-run"


def _n2_interior_endpoint(m):
    m["segments"][1]["to_next_tick"] = 5
    m["segments"][2]["from_next_tick"] = 5


def _n3_segment_rows(m):
    m["segments"][0]["rows"] += 1


def _n4_final_boundary(m):
    m["segments"][-1]["to_next_tick"] += 1
    m["current_next_tick"] += 1


# --- multi-group malicious mutators (segment 0 = groups (2,3),(3,4),(4,5),(5,6)) ----
def _mal_group_gap(out, m):
    path = _segment_path(out, m, 0)
    rows = _read_rows(path)
    kept = [r for r in rows if (int(r["from_next_tick"]), int(r["to_next_tick"])) != (3, 4)]
    _write_rows(path, kept)
    return len(kept)


def _mal_group_overlap(out, m):
    path = _segment_path(out, m, 0)
    rows = _read_rows(path)
    for r in rows:
        if (int(r["from_next_tick"]), int(r["to_next_tick"])) == (3, 4):
            r["from_next_tick"] = "2"   # overlaps previous group (2,3)
    _write_rows(path, rows)
    return len(rows)


def _mal_ordinal(out, m):
    path = _segment_path(out, m, 0)
    rows = _read_rows(path)
    # First group (2,3): force ordinals 0,5,... -> non-contiguous within group.
    first_seen = 0
    for r in rows:
        if (int(r["from_next_tick"]), int(r["to_next_tick"])) == (2, 3):
            if first_seen == 1:
                r["ordinal"] = "5"
            first_seen += 1
    _write_rows(path, rows)
    return len(rows)


def _mal_endpoint_file(out, m):
    path = _segment_path(out, m, 0)
    rows = _read_rows(path)
    for r in rows:
        if (int(r["from_next_tick"]), int(r["to_next_tick"])) == (5, 6):
            r["to_next_tick"] = "7"     # last group now ends at 7, declared is 6
    _write_rows(path, rows)
    return len(rows)


def _mal_run_id_file(out, m):
    path = _segment_path(out, m, 0)
    rows = _read_rows(path)
    rows[0]["run_id"] = "evil-run"      # pass structure/endpoints; fail replay run-id
    _write_rows(path, rows)
    return len(rows)


CASES = {
    # positives
    "pos_multi_group_from_start": lambda w: pos_multi_group(w, 0, "pos_multi_group_from_start"),
    "pos_multi_group_from_middle": lambda w: pos_multi_group(w, 1, "pos_multi_group_from_middle"),
    # single-group originals (N1..N4)
    "neg_single_run_id": lambda w: neg_single(w, "neg_single_run_id", _n1_run_id, "run_id"),
    "neg_single_interior_endpoint": lambda w: neg_single(
        w, "neg_single_interior_endpoint", _n2_interior_endpoint, "endpoints disagree"),
    "neg_single_segment_rows": lambda w: neg_single(
        w, "neg_single_segment_rows", _n3_segment_rows, "row count disagrees"),
    "neg_single_final_boundary": lambda w: neg_single(
        w, "neg_single_final_boundary", _n4_final_boundary, "endpoints disagree"),
    # malicious multi-group tampers with recomputed SHA
    "mal_group_gap": lambda w: mal_multi(
        w, "mal_group_gap", _mal_group_gap, "not forward-contiguous"),
    "mal_group_overlap": lambda w: mal_multi(
        w, "mal_group_overlap", _mal_group_overlap, "not forward-contiguous"),
    "mal_ordinal": lambda w: mal_multi(
        w, "mal_ordinal", _mal_ordinal, "ordinals are not contiguous"),
    "mal_rows_manifest": lambda w: _mal_rows_manifest(w),
    "mal_endpoint_file": lambda w: mal_multi(
        w, "mal_endpoint_file", _mal_endpoint_file, "endpoints disagree"),
    "mal_run_id_file": lambda w: mal_multi(
        w, "mal_run_id_file", _mal_run_id_file, "run identity mismatch"),
}


def _mal_rows_manifest(workdir):
    """Manifest row count wrong while the file (and its SHA) stay intact."""
    out, _ = build_multi_group(workdir)
    m = _manifest(out)
    m["segments"][0]["rows"] += 1
    _write_manifest(out, m)
    sha_matches = _file_sha(_segment_path(out, m, 0)) == m["segments"][0]["sha256"]
    outcome, message, _ = _try_replay(out)
    ok = outcome == "REJECTED" and "row count disagrees" in message and sha_matches
    return {"case": "mal_rows_manifest",
            "expected": "REJECTED containing 'row count disagrees' (file SHA intact)",
            "sha_matches_after_tamper": sha_matches, "outcome": outcome,
            "message": message, "ok": ok}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--case", required=True, choices=sorted(CASES))
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as tmp:
        result = CASES[args.case](tmp)
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
