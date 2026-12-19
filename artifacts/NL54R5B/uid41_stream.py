"""Reproduce the fixed UID41 window and verify restart from a sealed boundary."""

import argparse
import csv
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
from contextlib import ExitStack

from run import R, T52, compare, restore_state, snapshot_state, state_sha

sys.path.insert(0, str(R.parents[1] / "engineering/interfaces"))
from checkpoint import capture_checkpoint, restore_checkpoint
from incremental_checkpoint import IncrementalCheckpointWriter, replay_from_manifest
from state_matrix import EVENT_FIELDS, MEMORY_FIELDS, capture_node_tables
from streaming import CsvStreamWriter
from transitions import TRANSITION_FIELDS, capture_state_frame, iter_new_event_rows, iter_transitions

START, INTERRUPT, END = 608681, 608809, 608895
INTERVAL = 64
RUN_ID = "NL54-R5B-UID41"
TICK_FIELDS = ("tick", "projection_sha")
INPUT_SHA = "3087ba71f3a4f9654cca4aff8b50a546aec363f7dc9a0c98145ca8b5a375053a"


def file_sha(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def start_pool():
    state = json.loads((R / "UID41_checkpoint.json").read_text())
    pool = restore_state(state, T52)
    assert pool._next_tick == START
    assert state_sha(snapshot_state(pool)) == state_sha(state)
    # Initialize the frozen immutable-tape hash cache on every arm before comparison.
    assert pool.profile_record()["input_tape_sha256"] == INPUT_SHA
    return pool


def frame(pool):
    return capture_state_frame(pool, run_id=RUN_ID, tick=pool._next_tick - 1, phase="post_tick")


def worker(mode, directory, interrupted=None):
    pool = start_pool()
    control = start_pool() if mode == "continuous" else None
    if interrupted is not None:
        checkpoint = replay_from_manifest(interrupted / "checkpoints")
        assert checkpoint["payload"]["next_tick"] == INTERRUPT
        restore_checkpoint(pool, checkpoint)
    writer = IncrementalCheckpointWriter(directory / "checkpoints", checkpoint_every=INTERVAL)
    writer.start(pool, run_id=RUN_ID)
    stop = INTERRUPT + 1 if mode == "interrupt" else END

    # Use counts from sealed streams to continue sequence IDs after restarting.
    sequence = 0
    if interrupted is not None:
        for segment in sorted(interrupted.glob("csv_*")):
            if segment.suffix != ".open":
                sequence += len(read_rows(segment / "transitions.csv"))
    previous = frame(pool)
    event_cursor = len(pool.events)
    for first in range(pool._next_tick, stop, INTERVAL):
        last = min(first + INTERVAL, END)
        sealed = directory / f"csv_{first}_{last}"
        pending = sealed.with_suffix(".open")
        with ExitStack() as stack:
            memory = stack.enter_context(CsvStreamWriter(pending / "memory.csv", MEMORY_FIELDS))
            transitions = stack.enter_context(CsvStreamWriter(pending / "transitions.csv", TRANSITION_FIELDS))
            events = stack.enter_context(CsvStreamWriter(pending / "events.csv", EVENT_FIELDS))
            ticks = stack.enter_context(CsvStreamWriter(pending / "ticks.csv", TICK_FIELDS))
            for tick in range(first, min(last, stop)):
                pool.step(tick)
                memory.write_rows(capture_node_tables(pool, run_id=RUN_ID, tick=tick)[0])
                current = frame(pool)
                count_before = transitions.count
                transitions.write_rows(iter_transitions(previous, current, start_sequence=sequence))
                sequence += transitions.count - count_before
                previous = current
                events.write_rows(iter_new_event_rows(pool.events, run_id=RUN_ID, start_ordinal=event_cursor))
                event_cursor = len(pool.events)
                ticks.write({"tick": tick, "projection_sha": state_sha(snapshot_state(pool))})
                writer.record(pool)
                if control is not None:
                    control.step(tick)
                    compare(control, pool)
                if mode == "interrupt" and pool._next_tick == stop:
                    os._exit(75)  # Leave one written tick in the open segment, without closing writers.
        if last == END:
            writer.close()
        pending.rename(sealed)
    assert replay_from_manifest(directory / "checkpoints") == capture_checkpoint(pool, run_id=RUN_ID)


def read_rows(path):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def sealed_files(directory):
    files = {}
    for segment in directory.glob("csv_*"):
        if segment.suffix != ".open":
            files.update({path.relative_to(directory).as_posix(): file_sha(path)
                          for path in segment.iterdir()})
    return files


def sealed_checkpoints(directory):
    directory = directory / "checkpoints"
    return {path.name: file_sha(path) for path in directory.iterdir()
            if path.name != "manifest.json" and not path.name.endswith(".open.csv")}


def closeout(output):
    # The inherited ledger verifier checks the original source, both checkpoints and raw ledgers.
    subprocess.run([sys.executable, "-B", "-S", str(R / "verify.py")], check=True)
    subprocess.run(["sha256sum", "--strict", "--quiet", "-c", "SHA256SUMS"], cwd=R, check=True)
    output.mkdir(parents=True)
    continuous, interrupted, resumed = (output / name for name in ("continuous", "interrupted", "resumed"))
    command = [sys.executable, "-B", "-S", __file__]
    for mode, target, code in (("continuous", continuous, 0), ("interrupt", interrupted, 75),
                               ("resume", resumed, 0)):
        result = subprocess.run(command + [str(target), "--worker", mode, "--interrupted", str(interrupted)])
        assert result.returncode == code, (mode, result.returncode)

    pending = next(interrupted.glob("csv_*.open"))
    assert [int(row["tick"]) for row in read_rows(pending / "ticks.csv")] == [INTERRUPT]
    assert list((interrupted / "checkpoints").glob("*.open.csv"))
    expected = sealed_files(continuous)
    first, rest = sealed_files(interrupted), sealed_files(resumed)
    assert not first.keys() & rest.keys() and first | rest == expected
    recorded = sealed_checkpoints(continuous)
    initial, continued = sealed_checkpoints(interrupted), sealed_checkpoints(resumed)
    assert all(initial[name] == continued[name] for name in initial.keys() & continued.keys())
    assert initial | continued == recorded
    final_a = replay_from_manifest(continuous / "checkpoints")
    final_b = replay_from_manifest(resumed / "checkpoints")
    assert final_a == final_b and final_a["payload"]["next_tick"] == END

    historical = read_rows(R / "UID41_ticks.csv")
    actual = [row for path in sorted(continuous.glob("csv_*/ticks.csv")) for row in read_rows(path)]
    assert actual == [{field: row[field] for field in TICK_FIELDS} for row in historical]
    events = [row for path in sorted(continuous.glob("csv_*/events.csv")) for row in read_rows(path)]
    assert [(int(row["tick"]), row["event_type"], int(row["uid"])) for row in events] == [(608682, "RECLAIM", 39)]
    summary = {
        "start_next_tick": START, "interrupted_next_tick": INTERRUPT + 1,
        "resumed_next_tick": INTERRUPT, "end_next_tick": END,
        "historical_projection_matches": len(actual), "full_state_sha256": final_b["sha256"],
        "event_count": len(events), "sealed_csv_sha256": expected,
        "sealed_checkpoint_file_sha256": recorded,
        "checkpoint_manifest_sha256": {
            path.name: file_sha(path / "checkpoints/manifest.json")
            for path in (continuous, interrupted, resumed)
        },
    }
    (output / "verification.json").write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n")
    print(f"UID41 PASS: {len(actual)} historical ticks, {len(expected)} sealed CSV files, restart at {INTERRUPT}")


def main():
    if not __debug__:
        raise RuntimeError("UID41 evidence verification requires Python assertions")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=lambda value: Path(value).resolve())
    parser.add_argument("--worker", choices=("continuous", "interrupt", "resume"))
    parser.add_argument("--interrupted", type=Path)
    args = parser.parse_args()
    if args.worker:
        worker(args.worker, args.output, args.interrupted if args.worker == "resume" else None)
    else:
        closeout(args.output)


if __name__ == "__main__":
    main()
