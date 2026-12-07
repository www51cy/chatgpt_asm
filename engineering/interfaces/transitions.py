"""Canonical state-frame and typed transition records for U1-family observation.

The transition table is an audit/change representation, not a replacement for
raw memory, execution, runtime, relation or event tables. Trit arithmetic is
reported only for trit-to-trit changes; structural and nullable changes are
kept distinct.
"""
from __future__ import annotations

import json
from itertools import islice
from typing import Iterable, Mapping, Sequence

from state_matrix import (
    MEMORY_COLUMNS, MEMORY_FIELDS, EXECUTION_FIELDS, NULL,
    capture_node_tables, iter_event_rows,
)
from state_runtime import capture_relation_rows, capture_runtime_rows

TRANSITION_FIELDS = (
    "run_id", "sequence", "tick_before", "phase_before", "tick_after",
    "phase_after", "entity_type", "entity_id", "attribute", "change_kind",
    "before_json", "after_json", "delta_mod3",
)


def _json(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True,
                      separators=(",", ":"), allow_nan=False)


def _decode(value):
    if value == NULL or value is None:
        return None
    if isinstance(value, str):
        return value
    return value


def _identity(rows, table_name, *, phase_required=True):
    if not rows:
        return None
    first = rows[0]
    required = ("run_id", "tick") + (("phase",) if phase_required else ())
    for key in required:
        if key not in first:
            raise ValueError(f"{table_name} row missing {key}")
    identity = tuple(first[k] for k in required)
    for index, row in enumerate(rows):
        if tuple(row.get(k) for k in required) != identity:
            raise ValueError(f"{table_name} rows span multiple observation boundaries")
    return identity


def snapshot_from_rows(memory_rows, execution_rows, runtime_rows=(), relation_rows=()):
    """Normalize the four raw tables into one UID/field-keyed state frame."""
    memory_rows, execution_rows = list(memory_rows), list(execution_rows)
    runtime_rows, relation_rows = list(runtime_rows), list(relation_rows)
    identities = [
        _identity(memory_rows, "memory"),
        _identity(execution_rows, "execution"),
        _identity(runtime_rows, "runtime", phase_required=False),
        _identity(relation_rows, "relations", phase_required=False),
    ]
    nonempty = [item for item in identities if item is not None]
    if not nonempty:
        raise ValueError("a state frame must contain at least one table row")
    run_id, tick = nonempty[0][0], nonempty[0][1]
    phase = nonempty[0][2] if len(nonempty[0]) == 3 else "post_tick"
    for identity in nonempty:
        if identity[0] != run_id or identity[1] != tick:
            raise ValueError("state-frame tables span different run/tick boundaries")
        if len(identity) == 3 and identity[2] != phase:
            raise ValueError("memory and execution phases differ")

    nodes = {}
    for row in memory_rows:
        uid = str(row["uid"])
        if uid in nodes:
            raise ValueError(f"duplicate memory UID {uid}")
        if set(row) != set(MEMORY_FIELDS):
            raise ValueError("memory row schema mismatch")
        memory = {}
        for col in MEMORY_COLUMNS:
            value = row[col]
            if value == NULL or value is None:
                memory[col] = None
            else:
                value = int(value) if isinstance(value, str) else value
                if type(value) is not int or value not in (0, 1, 2):
                    raise ValueError(f"invalid trit in {uid}.{col}: {value!r}")
                memory[col] = value
        nodes[uid] = {"memory": memory}
    for row in execution_rows:
        uid = str(row["uid"])
        if set(row) != set(EXECUTION_FIELDS):
            raise ValueError("execution row schema mismatch")
        if uid not in nodes:
            nodes[uid] = {"memory": {col: None for col in MEMORY_COLUMNS}}
        if "execution" in nodes[uid]:
            raise ValueError(f"duplicate execution UID {uid}")
        execution = {}
        integer_fields = {"parent_uid", "generation", "born_tick", "live", "pc", "ptr", "child_uid", "halt", "fault"}
        for key, value in row.items():
            if key in ("run_id", "tick", "phase", "uid"):
                continue
            if key == "reg":
                execution[key] = None if value == NULL or value is None else int(value)
            elif key in integer_fields:
                execution[key] = int(value)
            else:
                execution[key] = _decode(value)
        nodes[uid]["execution"] = execution
    for uid, record in nodes.items():
        if "execution" not in record:
            raise ValueError(f"UID {uid} has memory but no execution row")

    runtime = {}
    for row in runtime_rows:
        if set(row) != {"run_id", "tick", "field", "value_json"}:
            raise ValueError("runtime row schema mismatch")
        field = row["field"]
        if field in runtime:
            raise ValueError(f"duplicate runtime field {field}")
        runtime[field] = json.loads(row["value_json"])

    relations = {}
    for row in relation_rows:
        expected = {"run_id", "tick", "relation_type", "source_uid", "target_uid", "attribute", "value_json"}
        if set(row) != expected:
            raise ValueError("relation row schema mismatch")
        key = "|".join(str(row[k]) for k in ("relation_type", "source_uid", "target_uid", "attribute"))
        value = json.loads(row["value_json"])
        if (row["relation_type"], row["attribute"]) == ("program_lease", "address"):
            # A writer/recipient pair can hold a lease for each program address.
            key = f"{key}|{_json(value)}"
        if key in relations:
            raise ValueError(f"duplicate relation key {key}")
        relations[key] = value

    return {"run_id": run_id, "tick": int(tick), "phase": phase,
            "nodes": nodes, "runtime": runtime, "relations": relations}


def capture_state_frame(pool, *, run_id: str, tick: int, phase: str):
    """Capture a phase frame using the real observer-approved read-only exporters."""
    memory, execution = capture_node_tables(pool, run_id=run_id, tick=tick, phase=phase)
    runtime = capture_runtime_rows(pool, run_id=run_id, tick=tick)
    relations = capture_relation_rows(pool, run_id=run_id, tick=tick)
    return snapshot_from_rows(memory, execution, runtime, relations)


def _row(run_id, sequence, before, after, entity_type, entity_id, attribute,
         change_kind, old, new, delta_mod3=None):
    return {
        "run_id": run_id, "sequence": sequence,
        "tick_before": before["tick"], "phase_before": before["phase"],
        "tick_after": after["tick"], "phase_after": after["phase"],
        "entity_type": entity_type, "entity_id": str(entity_id),
        "attribute": str(attribute), "change_kind": change_kind,
        "before_json": _json(old), "after_json": _json(new),
        "delta_mod3": "" if delta_mod3 is None else delta_mod3,
    }


def iter_transitions(before: Mapping, after: Mapping, *, start_sequence: int = 0):
    """Yield deterministic, typed changes between two captured state frames."""
    if before["run_id"] != after["run_id"]:
        raise ValueError("cannot diff frames from different runs")
    if type(start_sequence) is not int or start_sequence < 0:
        raise ValueError("start_sequence must be an integer >= 0")
    if after["tick"] < before["tick"]:
        raise ValueError("state frame time moved backwards")
    run_id, seq = before["run_id"], start_sequence

    old_nodes, new_nodes = before["nodes"], after["nodes"]
    for uid in sorted(set(old_nodes) | set(new_nodes), key=int):
        old, new = old_nodes.get(uid), new_nodes.get(uid)
        if old is None:
            yield _row(run_id, seq, before, after, "node", uid, "presence", "created", None, new); seq += 1
            continue
        if new is None:
            yield _row(run_id, seq, before, after, "node", uid, "presence", "deleted", old, None); seq += 1
            continue
        old_mem, new_mem = old["memory"], new["memory"]
        for address in MEMORY_COLUMNS:
            a, b = old_mem[address], new_mem[address]
            if a == b:
                continue
            kind, delta = ("filled", None) if a is None else (("cleared", None) if b is None else ("changed", (b-a) % 3))
            yield _row(run_id, seq, before, after, "memory", uid, address, kind, a, b, delta); seq += 1
        old_exec, new_exec = old["execution"], new["execution"]
        for attribute in sorted(set(old_exec) | set(new_exec)):
            a, b = old_exec.get(attribute), new_exec.get(attribute)
            if a == b:
                continue
            delta = (b-a) % 3 if attribute == "reg" and type(a) is int and type(b) is int and a in (0,1,2) and b in (0,1,2) else None
            kind = "changed" if delta is not None else ("filled" if a is None and b is not None else ("cleared" if b is None and a is not None else "changed"))
            yield _row(run_id, seq, before, after, "execution", uid, attribute, kind, a, b, delta); seq += 1

    for field in sorted(set(before["runtime"]) | set(after["runtime"])):
        a, b = before["runtime"].get(field), after["runtime"].get(field)
        if a != b:
            kind = "created" if field not in before["runtime"] else ("deleted" if field not in after["runtime"] else "changed")
            yield _row(run_id, seq, before, after, "runtime", "global", field, kind, a, b); seq += 1

    for key in sorted(set(before["relations"]) | set(after["relations"])):
        a, b = before["relations"].get(key), after["relations"].get(key)
        if a != b:
            kind = "created" if key not in before["relations"] else ("deleted" if key not in after["relations"] else "changed")
            yield _row(run_id, seq, before, after, "relation", key, "value", kind, a, b); seq += 1


def iter_new_event_rows(events: Sequence[tuple] | Iterable[tuple], *, run_id: str, start_ordinal: int = 0):
    """Stream only the append-only event suffix since the previous observation."""
    if type(start_ordinal) is not int or start_ordinal < 0:
        raise ValueError("event cursor must be an integer >= 0")
    if hasattr(events, "__len__") and start_ordinal > len(events):
        raise ValueError("event cursor is outside the event ledger")
    yield from iter_event_rows(islice(events, start_ordinal, None), run_id=run_id,
                               start_ordinal=start_ordinal)
