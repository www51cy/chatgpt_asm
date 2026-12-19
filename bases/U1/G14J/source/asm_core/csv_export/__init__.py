"""Export structured records as CSV without running an experiment."""

import csv
from collections import defaultdict
from hashlib import sha256
from pathlib import Path


def state_transition_fields(pre_input, post_input, *, input_state=None) -> dict:
    """Return full state and selector fields using the input-law stage convention."""
    def pack(trits):
        state = trits if isinstance(trits, str) else "".join(map(str, trits))
        if len(state) != 48 or any(trit not in "012" for trit in state):
            raise ValueError("state must contain exactly 48 trits")
        return state

    before = pack(pre_input)
    consumed = before if input_state is None else pack(input_state)
    after = pack(post_input)
    return dict(pre_input=before, input_state=consumed, post_input=after,
                pre_T=consumed[42:45], post_T=after[42:45],
                pre_rule=consumed[45:48], post_rule=after[45:48])


def write_rows(path: Path, rows: list[dict]) -> None:
    """Write uniformly shaped records in first-record column order."""
    if not rows:
        raise ValueError("at least one record is required to determine the CSV columns")
    fields = tuple(rows[0])
    expected = set(fields)
    for index, row in enumerate(rows, 1):
        if row.keys() != expected:
            raise ValueError(f"record {index} has different columns")
    with path.open("w", newline="", encoding="utf-8-sig") as stream:
        writer = csv.DictWriter(stream, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)


def _validate_input(rows, runs):
    tapes = {key: [] for key in runs}
    for row in rows:
        text, end = row.get("text"), row.get("end_tick")
        if not isinstance(text, str) or not text or type(end) is not int:
            raise ValueError("inputs: each row must carry text and an integer end_tick")
        if end - row["tick"] + 1 != len(text):
            raise ValueError("inputs: text length must match the inclusive tick range")
        tapes[row["run_id"]].append((row["tick"], end, text))
    for key, chunks in tapes.items():
        next_tick = 0
        digest = sha256()
        for start, end, text in sorted(chunks):
            if start != next_tick:
                raise ValueError(f"inputs: {key} has a gap or overlap at tick {next_tick}")
            digest.update(text.encode("utf-8"))
            next_tick = end + 1
        run = runs[key]
        if run.get("budget") is not None and next_tick != run["budget"]:
            raise ValueError(f"inputs: {key} does not cover the declared budget")
        if run.get("tape_sha") and digest.hexdigest() != run["tape_sha"]:
            raise ValueError(f"inputs: {key} does not match its tape_sha")


def _validate_collection(rows, runs):
    intervals = defaultdict(list)
    for row in rows:
        status, count = row.get("status"), row.get("event_count")
        if not row.get("stream"):
            raise ValueError("collection: stream is required")
        end = row.get("end_tick")
        last = runs[row["run_id"]].get("last_tick")
        if type(end) is not int or end < row["tick"] or (last is not None and end > last):
            raise ValueError("collection: invalid tick range")
        intervals[row["run_id"], row["uid"], row["stream"]].append((row["tick"], end))
        if status in ("not_collected", "not_applicable") and count is None:
            continue
        if status == "no_event" and type(count) is int and count == 0:
            continue
        if status == "collected" and type(count) is int and count > 0:
            continue
        raise ValueError("collection: status does not match event_count")
    for key, spans in intervals.items():
        spans.sort()
        if any(right[0] <= left[1] for left, right in zip(spans, spans[1:])):
            raise ValueError(f"collection: overlapping ranges for {key}")


def write_bundle(directory: Path, bundle: dict, *, prefix: str = "") -> None:
    """Export named tables with explicit columns and shared run identities."""
    runs, tables = bundle["runs"], bundle["tables"]
    run_ids = [row["run_id"] for row in runs]
    if not runs or any(not isinstance(key, str) or not key for key in run_ids):
        raise ValueError("run_id must be a nonempty string")
    if len(set(run_ids)) != len(run_ids):
        raise ValueError("run_id must be unique in the run table")
    known_runs = dict(zip(run_ids, runs))
    if prefix and not prefix.replace("_", "").isalnum():
        raise ValueError("invalid output prefix")
    prepared = []
    for name, table in tables.items():
        if name == "runs" or not name.replace("_", "").isalnum():
            raise ValueError(f"invalid table name {name!r}")
        columns, rows = table["columns"], table["rows"]
        expected = set(columns)
        required = {"run_id", "tick", "uid"}
        if name == "inputs":
            required = {"run_id", "tick", "end_tick", "text"}
        elif name == "collection":
            required |= {"end_tick", "stream", "status", "event_count"}
        if len(expected) != len(columns) or not required <= expected:
            raise ValueError(f"{name}: columns must be unique and include {', '.join(sorted(required))}")
        for index, row in enumerate(rows, 1):
            if not row.keys() <= expected or row.get("run_id") not in known_runs:
                raise ValueError(f"{name} record {index}: unknown columns or run_id")
            if any(type(row.get(key)) is not int or row[key] < 0 for key in (("tick",) if name == "inputs" else ("tick", "uid"))):
                raise ValueError(f"{name} record {index}: tick and uid must be nonnegative integers")
        if name == "inputs":
            _validate_input(rows, known_runs)
        elif name == "collection":
            _validate_collection(rows, known_runs)
        prepared.append((name, columns, rows))
    if any(row.keys() != runs[0].keys() for row in runs):
        raise ValueError("run records must have the same columns")
    directory.mkdir(parents=True, exist_ok=True)
    write_rows(directory / f"{prefix}runs.csv", runs)
    for name, columns, rows in prepared:
        with (directory / f"{prefix}{name}.csv").open("w", newline="", encoding="utf-8-sig") as stream:
            writer = csv.DictWriter(stream, fieldnames=columns)
            writer.writeheader()
            writer.writerows(rows)
