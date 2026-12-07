"""Read-only U1-family node-state snapshots and matrix/CSV conversion.

This module observes an already-constructed pool. It never steps the pool,
writes to node memory, changes scheduler state, or modifies the physical law.
Snapshot phases include the pre-run initial boundary and five observed tick boundaries.
"""
from __future__ import annotations

import csv
import json
from pathlib import Path
from typing import Iterable, Mapping, Sequence

MEMORY_WIDTH = 92
OBSERVED_PHASES = frozenset({"initial", "post_state_law", "post_ttl", "post_gate", "post_ISA", "post_tick"})
NULL = r"\N"
MEMORY_COLUMNS = tuple(f"m{i:02d}" for i in range(MEMORY_WIDTH))
MEMORY_FIELDS = ("run_id", "tick", "phase", "uid", *MEMORY_COLUMNS)
INPUT_FIELDS = ("run_id", "tick", "character", "codepoint", "utf8_hex")
EVENT_FIELDS = ("run_id", "tick", "ordinal", "event_type", "uid", "related_uid", "payload_json")
EXECUTION_FIELDS = (
    "run_id", "tick", "phase", "uid", "parent_uid", "generation",
    "born_tick", "live", "pc", "ptr", "reg", "child_uid", "halt", "fault",
)


def _int(value, name: str, *, minimum: int = 0) -> int:
    if type(value) is not int or value < minimum:
        raise ValueError(f"{name} must be an integer >= {minimum}")
    return value


def _trit_or_none(value, name: str):
    if value is None:
        return None
    if type(value) is not int or value not in (0, 1, 2):
        raise ValueError(f"{name} must be None or a trit in {{0,1,2}}")
    return value


def capture_node_tables(pool, *, run_id: str, tick: int, phase: str = "post_tick"):
    """Return (memory_rows, execution_rows) for the pool's current node state.

    UID, not storage order or slot number, is the row identity. Pending child
    cells retain None in memory; None is never coerced to trit zero.
    """
    if not isinstance(run_id, str) or not run_id:
        raise ValueError("run_id must be a nonempty string")
    _int(tick, "tick")
    if phase not in OBSERVED_PHASES:
        raise ValueError(f"unsupported/uninstrumented phase: {phase}")

    memory_rows, execution_rows = [], []
    for uid, node in sorted(pool.nodes.items()):
        _int(uid, "uid")
        if node.uid != uid:
            raise ValueError(f"node key/uid mismatch: {uid} != {node.uid}")
        mem = list(node.mem)
        if len(mem) != MEMORY_WIDTH:
            raise ValueError(f"uid {uid}: memory width {len(mem)} != {MEMORY_WIDTH}")
        mem = [_trit_or_none(v, f"uid {uid} mem[{i}]") for i, v in enumerate(mem)]
        mrow = {"run_id": run_id, "tick": tick, "phase": phase, "uid": uid}
        mrow.update({col: (NULL if value is None else value)
                     for col, value in zip(MEMORY_COLUMNS, mem)})
        memory_rows.append(mrow)

        reg = _trit_or_none(node.reg, f"uid {uid} reg")
        erow = {
            "run_id": run_id, "tick": tick, "phase": phase, "uid": uid,
            "parent_uid": node.parent, "generation": node.gen,
            "born_tick": node.born, "live": int(bool(node.live)),
            "pc": node.pc, "ptr": node.ptr,
            "reg": NULL if reg is None else reg,
            "child_uid": node.child, "halt": int(bool(node.halt)),
            "fault": int(bool(node.fault)),
        }
        execution_rows.append(erow)
    return memory_rows, execution_rows


def memory_rows_to_matrix(rows: Sequence[Mapping[str, object]]):
    """Decode memory CSV rows to (uids, matrix); validate one snapshot only."""
    if not rows:
        return (), ()
    keys = set(rows[0])
    required = set(MEMORY_FIELDS)
    if keys != required:
        raise ValueError("memory rows must have exactly the declared memory fields")
    identity = (rows[0]["run_id"], rows[0]["tick"], rows[0]["phase"])
    if identity[2] not in OBSERVED_PHASES:
        raise ValueError(f"unsupported/uninstrumented phase: {identity[2]}")
    uids, matrix = [], []
    seen = set()
    for index, row in enumerate(rows):
        if set(row) != required:
            raise ValueError(f"row {index} has a different schema")
        if (row["run_id"], row["tick"], row["phase"]) != identity:
            raise ValueError("rows span multiple runs, ticks, or phases")
        uid = row["uid"]
        uid = int(uid) if isinstance(uid, str) else uid
        _int(uid, f"row {index} uid")
        if uid in seen:
            raise ValueError(f"duplicate uid {uid}")
        seen.add(uid)
        values = []
        for col in MEMORY_COLUMNS:
            value = row[col]
            if value == NULL or value is None:
                values.append(None)
            else:
                value = int(value) if isinstance(value, str) else value
                values.append(_trit_or_none(value, f"row {index} {col}"))
        uids.append(uid)
        matrix.append(tuple(values))
    order = sorted(range(len(uids)), key=uids.__getitem__)
    return tuple(uids[i] for i in order), tuple(matrix[i] for i in order)



def iter_input_rows(tape: str, *, run_id: str, start_tick: int = 0):
    """Yield one lossless Unicode-scalar input record per tick."""
    if not isinstance(tape, str):
        raise TypeError("tape must be a string of Unicode scalars")
    if not isinstance(run_id, str) or not run_id:
        raise ValueError("run_id must be a nonempty string")
    _int(start_tick, "start_tick")
    for offset, character in enumerate(tape):
        codepoint = ord(character)
        if 0xD800 <= codepoint <= 0xDFFF:
            raise ValueError(f"surrogate code point at input tick {start_tick + offset}")
        raw = character.encode("utf-8")
        yield {
            "run_id": run_id, "tick": start_tick + offset,
            "character": character, "codepoint": codepoint,
            "utf8_hex": raw.hex(),
        }


def input_rows(tape: str, *, run_id: str, start_tick: int = 0):
    """Convenience list wrapper around iter_input_rows."""
    return list(iter_input_rows(tape, run_id=run_id, start_tick=start_tick))


def iter_event_rows(events: Iterable[tuple], *, run_id: str, start_ordinal: int = 0):
    """Yield normalized event rows while retaining exact event payload."""
    if not isinstance(run_id, str) or not run_id:
        raise ValueError("run_id must be a nonempty string")
    _int(start_ordinal, "start_ordinal")
    for offset, event in enumerate(events):
        if not isinstance(event, (tuple, list)) or len(event) < 2:
            raise ValueError(f"event {offset} must contain type and tick")
        event_type, tick = event[0], event[1]
        if not isinstance(event_type, str) or not event_type:
            raise ValueError(f"event {offset} has invalid type")
        _int(tick, f"event {offset} tick")
        uid = related_uid = NULL
        payload = list(event[2:])
        if event_type == "ALLOC" and len(event) >= 4:
            uid, related_uid = event[2], event[3]
        elif event_type == "BIRTH" and len(event) >= 6:
            uid, related_uid = event[2], event[3]
        elif event_type == "RECLAIM" and len(event) >= 3:
            uid = event[2]
        elif event_type == "RESEAL_IGNORED" and len(event) >= 4:
            uid, related_uid = event[2], event[3]
        yield {
            "run_id": run_id, "tick": tick, "ordinal": start_ordinal + offset,
            "event_type": event_type, "uid": uid, "related_uid": related_uid,
            "payload_json": json.dumps(payload, ensure_ascii=False, separators=(",", ":")),
        }


def event_rows(events: Sequence[tuple], *, run_id: str, start_ordinal: int = 0):
    """Convenience list wrapper around iter_event_rows."""
    return list(iter_event_rows(events, run_id=run_id, start_ordinal=start_ordinal))

def write_table(path: str | Path, rows: Iterable[Mapping[str, object]], fields: Sequence[str]):
    """Stream a CSV table with fixed column order and explicit null sentinel."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    fields = tuple(fields)
    if len(set(fields)) != len(fields):
        raise ValueError("CSV fields must be unique")
    with path.open("w", newline="", encoding="utf-8-sig") as stream:
        writer = csv.DictWriter(stream, fieldnames=fields, extrasaction="raise")
        writer.writeheader()
        for index, row in enumerate(rows):
            if set(row) != set(fields):
                raise ValueError(f"row {index} does not match declared fields")
            writer.writerow(row)

def read_memory_csv(path: str | Path):
    with Path(path).open("r", newline="", encoding="utf-8-sig") as stream:
        return memory_rows_to_matrix(list(csv.DictReader(stream)))
