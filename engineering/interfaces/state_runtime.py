"""Read-only export of U1-family global runtime state, relations and ledgers.

This module is separate from the 92-trit memory matrix adapter. It observes
existing runtime objects and never changes machine state or execution order.
"""
from __future__ import annotations

import hashlib
import json

from state_matrix import NULL, _int

RUNTIME_FIELDS = ("run_id", "tick", "field", "value_json")
RELATION_FIELDS = ("run_id", "tick", "relation_type", "source_uid", "target_uid", "attribute", "value_json")
LEDGER_FIELDS = ("run_id", "tick", "ledger_name", "ordinal", "key_json", "value_json")

_RUNTIME_SCALARS = (
    "capacity", "budget", "mode", "nextid", "ttl", "scheduler", "scheduler_seed",
    "arm", "gate_isa", "input_law", "reference", "release_on_full",
    "completion_entry", "exploration_entry", "local_next", "relative_flow",
    "normalize_operands", "boundary_flag", "pair_only", "soft_failures",
    "persistent", "protection", "wrap_missing", "_next_tick", "_ran",
    "_stepping", "founders", "max_nodes", "faults", "denials",
    "allocation_attempts", "reused", "generic_triggers", "generic_changed",
    "generic_program_changes", "checked", "pair_checked", "skipped_isa",
)
_LEDGER_SKIP = frozenset({
    "nodes", "parent_map", "validated", "leases", "reg_source",
    "rng", "_input_tape", "input_tape", "step_fn", "initial_state",
})


def _json_dump(value):
    return json.dumps(value, ensure_ascii=False, separators=(",", ":"), default=_json_default)


def _json_default(value):
    if isinstance(value, set):
        return sorted(value, key=repr)
    if isinstance(value, bytes):
        return {"__bytes_hex__": value.hex()}
    raise TypeError(f"unsupported value in lossless runtime export: {type(value).__name__}")



_CORE_ATTRS = frozenset({"nodes"})
_RELATION_ATTRS = frozenset({"parent_map", "validated", "leases", "reg_source"})
_SPECIAL_ATTRS = frozenset({
    "rng", "_input_tape", "input_tape", "step_fn", "initial_state",
    "input_tape_sha256",
})


def validate_pool_attribute_coverage(pool):
    """Fail closed if an instance field is not represented by an export table."""
    categories = {
        "node_state": [], "runtime": [], "relations": [],
        "ledgers": [], "special": [], "callables": [],
    }
    unknown = []
    for name, value in sorted(vars(pool).items()):
        if name in _CORE_ATTRS:
            categories["node_state"].append(name)
        elif name in _RUNTIME_SCALARS:
            categories["runtime"].append(name)
        elif name in _RELATION_ATTRS:
            categories["relations"].append(name)
        elif name in _SPECIAL_ATTRS:
            categories["special"].append(name)
        elif callable(value):
            categories["callables"].append(name)
        elif isinstance(value, (list, dict, set)):
            categories["ledgers"].append(name)
        else:
            unknown.append((name, type(value).__name__))
    if unknown:
        raise ValueError(f"unclassified pool attributes: {unknown}")
    return {key: tuple(value) for key, value in categories.items()}

def capture_runtime_rows(pool, *, run_id: str, tick: int):
    """Capture run configuration and global scalar/deterministic runtime state.

    The input tape itself is kept in inputs.csv; only its hashes/length/cursor
    are stored here. RNG state and the effective class MRO are explicit.
    """
    if not isinstance(run_id, str) or not run_id:
        raise ValueError("run_id must be a nonempty string")
    _int(tick, "tick")
    coverage = validate_pool_attribute_coverage(pool)
    rows = []

    def add(field, value):
        rows.append({
            "run_id": run_id, "tick": tick,
            "field": field, "value_json": _json_dump(value),
        })

    for name in _RUNTIME_SCALARS:
        if hasattr(pool, name):
            add(name, getattr(pool, name))

    tape = getattr(pool, "_input_tape", None)
    if tape is None:
        tape = getattr(pool, "input_tape", None)
    cursor = getattr(pool, "_next_tick", 0)
    add("input_cursor", cursor)
    add("input_tape_length", len(tape) if isinstance(tape, str) else None)
    if isinstance(tape, str):
        add("input_tape_sha256", hashlib.sha256(tape.encode("utf-8")).hexdigest())
        add("remaining_input_sha256", hashlib.sha256(tape[cursor:].encode("utf-8")).hexdigest())
    else:
        add("input_tape_sha256", getattr(pool, "input_tape_sha256", None))
        add("remaining_input_sha256", None)

    step_fn = getattr(pool, "step_fn", None)
    if callable(step_fn):
        add("step_fn_id", f"{getattr(step_fn, '__module__', '')}:{getattr(step_fn, '__qualname__', getattr(step_fn, '__name__', type(step_fn).__name__))}")
    else:
        add("step_fn_id", None)

    rng = getattr(pool, "rng", None)
    if rng is not None and callable(getattr(rng, "getstate", None)):
        add("scheduler_rng_state", rng.getstate())

    profile = getattr(pool, "profile_record", None)
    if callable(profile):
        add("profile_record", profile())

    add("effective_mro", [
        f"{cls.__module__}.{cls.__qualname__}" for cls in type(pool).mro()
    ])
    add("attribute_coverage", coverage)
    add("node_count", len(getattr(pool, "nodes", {})))
    return rows


def capture_relation_rows(pool, *, run_id: str, tick: int):
    """Capture sparse ancestry, child pointers, validation, lease and reg-source edges."""
    if not isinstance(run_id, str) or not run_id:
        raise ValueError("run_id must be a nonempty string")
    _int(tick, "tick")
    validate_pool_attribute_coverage(pool)
    rows = []

    def add(kind, source, target, attribute, value):
        rows.append({
            "run_id": run_id, "tick": tick, "relation_type": kind,
            "source_uid": source if source is not None else NULL,
            "target_uid": target if target is not None else NULL,
            "attribute": attribute, "value_json": _json_dump(value),
        })

    for child, info in sorted(getattr(pool, "parent_map", {}).items()):
        if len(info) != 3:
            raise ValueError(f"parent_map[{child}] must be (parent, founder, depth)")
        parent, founder, depth = info
        add("ancestry", parent, child, "founder_depth",
            {"founder_uid": founder, "depth": depth})

    for uid, node in sorted(getattr(pool, "nodes", {}).items()):
        child = getattr(node, "child", -1)
        if child >= 0:
            add("child_pointer", uid, child, "current_child", child in pool.nodes)

    for writer, recipient in sorted(getattr(pool, "validated", set())):
        add("validated_copy", writer, recipient, "validated", True)

    for (writer, recipient), addresses in sorted(getattr(pool, "leases", {}).items()):
        for address in sorted(addresses):
            add("program_lease", writer, recipient, "address", address)

    for uid, source in sorted(getattr(pool, "reg_source", {}).items()):
        add("register_source", uid, None, "source", source)

    return rows


def iter_ledger_rows(pool, *, run_id: str, tick: int):
    """Stream all list/dict/set ledgers not represented as core state or relations."""
    if not isinstance(run_id, str) or not run_id:
        raise ValueError("run_id must be a nonempty string")
    _int(tick, "tick")
    validate_pool_attribute_coverage(pool)
    for name, value in sorted(vars(pool).items()):
        if name in _LEDGER_SKIP:
            continue
        if isinstance(value, list):
            for ordinal, item in enumerate(value):
                yield {
                    "run_id": run_id, "tick": tick, "ledger_name": name,
                    "ordinal": ordinal, "key_json": NULL, "value_json": _json_dump(item),
                }
        elif isinstance(value, dict):
            for ordinal, (key, item) in enumerate(sorted(value.items(), key=lambda pair: repr(pair[0]))):
                yield {
                    "run_id": run_id, "tick": tick, "ledger_name": name,
                    "ordinal": ordinal, "key_json": _json_dump(key), "value_json": _json_dump(item),
                }
        elif isinstance(value, set):
            for ordinal, item in enumerate(sorted(value, key=repr)):
                yield {
                    "run_id": run_id, "tick": tick, "ledger_name": name,
                    "ordinal": ordinal, "key_json": _json_dump(item), "value_json": NULL,
                }
