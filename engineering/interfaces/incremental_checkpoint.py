"""Bounded-memory, exact-version checkpoints plus interval JSON delta segments.

The engine is never modified. Capture is allowed only at completed-tick
boundaries by the existing checkpoint contract. RAM use is bounded by the two
adjacent serialized payloads; disk history is split at a fixed tick interval.
"""
from __future__ import annotations

import csv
import hashlib
import itertools
import json
import os
import sys
from pathlib import Path

from checkpoint import capture_checkpoint, read_checkpoint, verify_checkpoint, write_checkpoint
from streaming import CsvStreamWriter

SCHEMA = "asm-incremental-checkpoint-v1"
DELTA_FIELDS = (
    "run_id", "from_next_tick", "to_next_tick", "ordinal", "op", "path",
    "before_json", "after_json",
)


def canonical_json(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True,
                      separators=(",", ":"), allow_nan=False)


def checkpoint_sha256(payload):
    return hashlib.sha256(canonical_json(payload).encode("utf-8")).hexdigest()


def _pointer(path, key):
    token = str(key).replace("~", "~0").replace("/", "~1")
    return path + "/" + token


def _diff(before, after, path=""):
    """Yield add/replace/remove JSON-Pointer operations in deterministic order."""
    if type(before) is not type(after):
        yield "replace", path, before, after
        return
    if isinstance(before, dict):
        for key in sorted(set(before) | set(after)):
            if key not in before:
                yield "add", _pointer(path, key), None, after[key]
            elif key not in after:
                yield "remove", _pointer(path, key), before[key], None
            else:
                yield from _diff(before[key], after[key], _pointer(path, key))
        return
    if isinstance(before, list):
        if len(after) > len(before) and all(
            type(left) is type(right) and left == right
            for left, right in zip(before, after[:len(before)])
        ):
            yield "append", path, len(before), after[len(before):]
        elif len(before) != len(after):
            yield "replace", path, before, after
        else:
            for index, (left, right) in enumerate(zip(before, after)):
                yield from _diff(left, right, _pointer(path, index))
        return
    if before != after:
        yield "replace", path, before, after


def _tokens(pointer):
    if pointer == "":
        return []
    if not pointer.startswith("/"):
        raise ValueError("delta path must be an RFC6901 JSON pointer")
    return [part.replace("~1", "/").replace("~0", "~")
            for part in pointer[1:].split("/")]


def _get(root, tokens):
    current = root
    for token in tokens:
        current = current[int(token)] if isinstance(current, list) else current[token]
    return current


def _set(root, tokens, value, *, add=False):
    if not tokens:
        return value
    parent = _get(root, tokens[:-1])
    key = tokens[-1]
    if isinstance(parent, list):
        index = int(key)
        if add:
            raise ValueError("list insertion is not encoded; list length changes use replace")
        parent[index] = value
    else:
        if add and key in parent:
            raise ValueError("delta add targets an existing key")
        if not add and key not in parent:
            raise ValueError("delta replace targets a missing key")
        parent[key] = value
    return root


def apply_delta(payload, row):
    op, pointer = row["op"], row["path"]
    if op == "noop":
        if pointer or row["before_json"] or row["after_json"]:
            raise ValueError("malformed noop delta")
        return payload
    tokens = _tokens(pointer)
    if op == "add":
        if row["before_json"]:
            raise ValueError("add delta must have an empty before value")
        value = json.loads(row["after_json"])
        return _set(payload, tokens, value, add=True)
    if op == "append":
        current = _get(payload, tokens)
        expected_length = json.loads(row["before_json"])
        suffix = json.loads(row["after_json"])
        if not isinstance(current, list) or len(current) != expected_length or not isinstance(suffix, list):
            raise ValueError(f"delta append precondition mismatch at {pointer}")
        current.extend(suffix)
        return payload
    if op == "replace":
        before = json.loads(row["before_json"])
        if _get(payload, tokens) != before or type(_get(payload, tokens)) is not type(before):
            raise ValueError(f"delta before-value mismatch at {pointer}")
        value = json.loads(row["after_json"])
        return _set(payload, tokens, value)
    if op == "remove":
        before = json.loads(row["before_json"])
        if _get(payload, tokens) != before or type(_get(payload, tokens)) is not type(before):
            raise ValueError(f"delta before-value mismatch at {pointer}")
        parent, key = _get(payload, tokens[:-1]), tokens[-1]
        if isinstance(parent, list):
            raise ValueError("list deletion is not encoded; list length changes use replace")
        del parent[key]
        return payload
    raise ValueError(f"unknown delta operation: {op}")


def _atomic_checkpoint(path, checkpoint):
    path = Path(path)
    tmp = path.with_suffix(path.suffix + ".tmp")
    write_checkpoint(tmp, checkpoint)
    os.replace(tmp, path)


def _file_sha(path):
    h = hashlib.sha256()
    with Path(path).open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def _segment_row_stats(path):
    """Return ((first_from, last_to), row_count) for a multi-group delta segment.

    A segment file legally packs several per-tick diff groups (each group is one
    completed-tick advance, ordinals restarting at 0 per group) until
    ``checkpoint_every`` ticks elapse. This validates that structure: within a
    group ordinals are contiguous from 0; each group advances strictly forward
    (to > from); consecutive groups are forward-contiguous (next.from == prev.to);
    and the header is exactly DELTA_FIELDS. It then returns the first group's
    start, the last group's end, and the total row count so ``replay_from_manifest``
    can cross-check declared segment endpoints/rows against SHA-bound content.
    """
    groups = []
    current = None
    expected_ordinal = 0
    count = 0
    old_limit = csv.field_size_limit()
    csv.field_size_limit(min(sys.maxsize, 256 * 1024 * 1024))
    try:
        with Path(path).open("r", encoding="utf-8-sig", newline="") as stream:
            reader = csv.DictReader(stream)
            if tuple(reader.fieldnames or ()) != DELTA_FIELDS:
                raise ValueError(f"delta schema mismatch: {path}")
            for row in reader:
                pair = (int(row["from_next_tick"]), int(row["to_next_tick"]))
                ordinal = int(row["ordinal"])
                if current is None:
                    current = pair
                    groups.append(pair)
                elif pair != current:
                    if pair[0] != current[1]:
                        raise ValueError(
                            f"delta segment tick groups are not forward-contiguous: {path}")
                    current = pair
                    groups.append(pair)
                    expected_ordinal = 0
                if ordinal != expected_ordinal:
                    raise ValueError(
                        f"delta segment ordinals are not contiguous within a group: {path}")
                expected_ordinal += 1
                count += 1
    finally:
        csv.field_size_limit(old_limit)
    if not groups:
        raise ValueError(f"delta segment has no rows: {path}")
    for from_tick, to_tick in groups:
        if to_tick <= from_tick:
            raise ValueError(f"delta segment group does not advance: {path}")
    return (groups[0][0], groups[-1][1]), count


class IncrementalCheckpointWriter:
    """Write one full checkpoint per interval and bounded delta CSV segments."""
    def __init__(self, directory, *, checkpoint_every: int = 1000, flush_every: int = 1):
        if type(checkpoint_every) is not int or checkpoint_every < 1:
            raise ValueError("checkpoint_every must be an integer >= 1")
        self.directory = Path(directory)
        self.checkpoint_every = checkpoint_every
        self.flush_every = flush_every
        self._previous = None
        self._delta_writer = None
        self._open_path = None
        self._segment_start = None
        self._segment_rows = 0
        self._manifest = None
        self._pool = None
        self._closed = False

    def start(self, pool, *, run_id: str):
        if self._previous is not None or self._closed:
            raise RuntimeError("incremental checkpoint writer cannot be restarted")
        checkpoint = capture_checkpoint(pool, run_id=run_id)
        payload = verify_checkpoint(checkpoint)
        self.directory.mkdir(parents=True, exist_ok=False)
        self._previous = payload
        self._pool = pool
        self._manifest = {
            "schema": SCHEMA, "run_id": run_id,
            "checkpoint_every": self.checkpoint_every,
            "start_next_tick": payload["next_tick"],
            "current_next_tick": payload["next_tick"],
            "checkpoints": [], "segments": [],
        }
        self._save_checkpoint(checkpoint)
        self._open_segment(payload["next_tick"])
        self._write_manifest()
        return self

    def _save_checkpoint(self, checkpoint):
        payload = verify_checkpoint(checkpoint)
        next_tick = payload["next_tick"]
        name = f"checkpoint_next_{next_tick:012d}.json"
        path = self.directory / name
        _atomic_checkpoint(path, checkpoint)
        self._manifest["checkpoints"].append({
            "next_tick": next_tick, "file": name, "sha256": _file_sha(path),
        })

    def _open_segment(self, start_next_tick):
        self._segment_start = start_next_tick
        self._segment_rows = 0
        self._open_path = self.directory / f"delta_{start_next_tick:012d}.open.csv"
        self._delta_writer = CsvStreamWriter(self._open_path, DELTA_FIELDS,
                                             flush_every=self.flush_every)

    def record(self, pool):
        if self._previous is None or self._closed:
            raise RuntimeError("start() must be called before record()")
        if pool is not self._pool:
            raise ValueError("incremental checkpoint writer is pinned to its original pool instance")
        current_next_hint = getattr(pool, "_next_tick", None)
        previous_next_hint = self._previous["next_tick"]
        if type(current_next_hint) is not int or current_next_hint <= previous_next_hint:
            raise ValueError("pool has not advanced to a new completed-tick boundary")
        if current_next_hint - previous_next_hint > self.checkpoint_every:
            raise ValueError(f"checkpoint interval exceeded: {previous_next_hint} -> {current_next_hint} > {self.checkpoint_every}")
        current = capture_checkpoint(pool, run_id=self._manifest["run_id"])
        payload = verify_checkpoint(current)
        previous_next = self._previous["next_tick"]
        current_next = payload["next_tick"]
        if current_next <= previous_next:
            raise ValueError(f"checkpoint boundary did not advance: {previous_next} -> {current_next}")
        if current_next - previous_next > self.checkpoint_every:
            raise ValueError(f"checkpoint interval exceeded: {previous_next} -> {current_next} > {self.checkpoint_every}")
        if payload["run_id"] != self._manifest["run_id"]:
            raise ValueError("run identity changed during incremental checkpoint")

        operations = iter(_diff(self._previous, payload))
        first = next(operations, None)
        if first is None:
            operations = iter([("noop", "", None, None)])
        else:
            operations = itertools.chain((first,), operations)
        for ordinal, (op, path, before, after) in enumerate(operations):
            self._delta_writer.write({
                "run_id": self._manifest["run_id"],
                "from_next_tick": previous_next,
                "to_next_tick": current_next,
                "ordinal": ordinal, "op": op, "path": path,
                "before_json": "" if op in ("add", "noop") else canonical_json(before),
                "after_json": "" if op in ("remove", "noop") else canonical_json(after),
            })
            self._segment_rows += 1

        self._previous = payload
        self._manifest["current_next_tick"] = current_next
        if current_next - self._segment_start >= self.checkpoint_every:
            self._close_segment(current_next)
            self._save_checkpoint(current)
            self._open_segment(current_next)
            self._write_manifest()
        return current_next

    def _close_segment(self, end_next_tick):
        self._delta_writer.close()
        if self._segment_rows:
            final_name = f"delta_{self._segment_start:012d}_{end_next_tick:012d}.csv"
            final_path = self.directory / final_name
            os.replace(self._open_path, final_path)
            self._manifest["segments"].append({
                "from_next_tick": self._segment_start,
                "to_next_tick": end_next_tick,
                "file": final_name,
                "rows": self._segment_rows,
                "sha256": _file_sha(final_path),
            })
        else:
            self._open_path.unlink(missing_ok=True)
        self._delta_writer = None
        self._open_path = None

    def _write_manifest(self):
        path = self.directory / "manifest.json"
        tmp = self.directory / "manifest.json.tmp"
        tmp.write_text(json.dumps(self._manifest, ensure_ascii=False,
                                  sort_keys=True, indent=2) + "\n", encoding="utf-8")
        os.replace(tmp, path)

    def close(self, *, require_current_boundary: bool = True):
        if self._closed:
            return
        if self._previous is None:
            self._closed = True
            return
        pool_tick = getattr(self._pool, "_next_tick", self._previous["next_tick"])
        if require_current_boundary and pool_tick != self._previous["next_tick"]:
            raise RuntimeError(
                f"final pool boundary {pool_tick} was not recorded; "
                f"last recorded boundary is {self._previous['next_tick']}"
            )
        if self._delta_writer is not None:
            self._close_segment(self._previous["next_tick"])
        self._write_manifest()
        self._closed = True
        self._pool = None

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, tb):
        self.close(require_current_boundary=(exc_type is None))
        return False


def replay_incremental(checkpoint_path, delta_paths):
    """Reconstruct and verify a checkpoint payload from a full checkpoint + deltas."""
    envelope = read_checkpoint(checkpoint_path)
    payload = dict(envelope["payload"])
    old_limit = csv.field_size_limit()
    csv.field_size_limit(min(sys.maxsize, 256 * 1024 * 1024))
    try:
        current_pair = None
        expected_ordinal = 0
        for path in delta_paths:
            with Path(path).open("r", encoding="utf-8-sig", newline="") as stream:
                reader = csv.DictReader(stream)
                if tuple(reader.fieldnames or ()) != DELTA_FIELDS:
                    raise ValueError(f"delta schema mismatch: {path}")
                for row in reader:
                    pair = (int(row["from_next_tick"]), int(row["to_next_tick"]))
                    if current_pair is None:
                        current_pair = pair
                        if payload["next_tick"] != pair[0] or pair[1] <= pair[0]:
                            raise ValueError(f"delta tick gap/overlap: checkpoint={payload['next_tick']}, segment={pair}")
                    elif pair != current_pair:
                        if payload["next_tick"] != current_pair[1]:
                            raise ValueError("previous delta group did not reach its declared boundary")
                        current_pair = pair
                        expected_ordinal = 0
                        if payload["next_tick"] != pair[0] or pair[1] <= pair[0]:
                            raise ValueError(f"delta tick gap/overlap: checkpoint={payload['next_tick']}, segment={pair}")
                    if int(row["ordinal"]) != expected_ordinal:
                        raise ValueError("delta ordinals are not contiguous")
                    if row["run_id"] != payload["run_id"]:
                        raise ValueError("delta run identity mismatch")
                    payload = apply_delta(payload, row)
                    expected_ordinal += 1
        if current_pair is not None and payload["next_tick"] != current_pair[1]:
            raise ValueError("delta replay did not reach its declared next_tick")
    finally:
        csv.field_size_limit(old_limit)
    result = {"payload": payload, "sha256": checkpoint_sha256(payload)}
    verify_checkpoint(result)
    return result


def replay_from_manifest(directory, *, checkpoint_index: int = 0):
    """Replay all complete delta segments after a manifest checkpoint index."""
    directory = Path(directory)
    manifest = json.loads((directory / "manifest.json").read_text(encoding="utf-8"))
    if manifest.get("schema") != SCHEMA:
        raise ValueError("unsupported incremental manifest schema")
    checkpoints = manifest["checkpoints"]
    if type(checkpoint_index) is not int or not 0 <= checkpoint_index < len(checkpoints):
        raise ValueError("checkpoint_index is out of range")
    checkpoint = checkpoints[checkpoint_index]
    checkpoint_path = directory / checkpoint["file"]
    if _file_sha(checkpoint_path) != checkpoint["sha256"]:
        raise ValueError("checkpoint file SHA256 mismatch")
    checkpoint_envelope = read_checkpoint(checkpoint_path)
    if checkpoint_envelope["payload"]["next_tick"] != checkpoint["next_tick"]:
        raise ValueError("manifest checkpoint boundary does not match checkpoint payload")
    if checkpoint_envelope["payload"].get("run_id") != manifest.get("run_id"):
        raise ValueError("manifest run_id does not match checkpoint payload run_id")
    segments = [item for item in manifest["segments"]
                if item["from_next_tick"] >= checkpoint["next_tick"]]
    segments.sort(key=lambda item: item["from_next_tick"])
    paths = []
    expected_start = checkpoint["next_tick"]
    for item in segments:
        if item["from_next_tick"] != expected_start:
            raise ValueError("incremental delta segments are not contiguous")
        if item["to_next_tick"] <= item["from_next_tick"] or item["to_next_tick"] - item["from_next_tick"] > manifest["checkpoint_every"]:
            raise ValueError("incremental delta segment exceeds the configured tick bound")
        path = directory / item["file"]
        if _file_sha(path) != item["sha256"]:
            raise ValueError("delta segment SHA256 mismatch")
        pair, rows = _segment_row_stats(path)
        if pair != (item["from_next_tick"], item["to_next_tick"]):
            raise ValueError("manifest segment endpoints disagree with delta file content")
        if rows != item["rows"]:
            raise ValueError("manifest segment row count disagrees with delta file content")
        paths.append(path)
        expected_start = item["to_next_tick"]
    if expected_start != manifest["current_next_tick"]:
        raise ValueError("manifest current boundary does not match complete checkpoint/delta history")
    result = replay_incremental(checkpoint_path, paths)
    if result["payload"]["next_tick"] != manifest["current_next_tick"]:
        raise ValueError("reconstructed final boundary does not match manifest current_next_tick")
    return result
