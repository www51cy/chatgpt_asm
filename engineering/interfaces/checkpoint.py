"""JSON checkpoint capture/restore for a pinned U1-family pool instance.

The checkpoint is tied to an exact pool class/MRO, step function, node class,
and profile record. It is not a portable cross-version migration format.
"""
from __future__ import annotations

import hashlib
import json
from collections import Counter, defaultdict
from pathlib import Path

from state_runtime import validate_pool_attribute_coverage

FORMAT = "asm-pool-checkpoint"
FORMAT_VERSION = 1
NODE_FIELDS = (
    "uid", "parent", "gen", "mem", "born", "live", "pc", "ptr",
    "reg", "child", "halt", "fault",
)


def _class_id(cls):
    return f"{cls.__module__}:{cls.__qualname__}"


def _callable_id(fn):
    if not callable(fn):
        return None
    return f"{getattr(fn, '__module__', '')}:{getattr(fn, '__qualname__', getattr(fn, '__name__', type(fn).__name__))}"


def _factory_id(factory):
    if factory is None:
        return None
    builtins = {int: "int", float: "float", str: "str", list: "list", set: "set", dict: "dict", bool: "bool"}
    if factory in builtins:
        return builtins[factory]
    raise TypeError(f"unsupported defaultdict factory: {factory!r}")


def _factory_from_id(name):
    factories = {None: None, "int": int, "float": float, "str": str,
                 "list": list, "set": set, "dict": dict, "bool": bool}
    if name not in factories:
        raise ValueError(f"unsupported defaultdict factory id: {name}")
    return factories[name]


def _encode(value):
    if value is None or type(value) in (bool, int, float, str):
        return value
    if type(value) is bytes:
        return {"__asm_type__": "bytes", "hex": value.hex()}
    if isinstance(value, Counter):
        return {"__asm_type__": "counter", "items": [[_encode(k), _encode(v)] for k, v in value.items()]}
    if isinstance(value, defaultdict):
        return {"__asm_type__": "defaultdict", "factory": _factory_id(value.default_factory),
                "items": [[_encode(k), _encode(v)] for k, v in value.items()]}
    if type(value) is tuple:
        return {"__asm_type__": "tuple", "items": [_encode(v) for v in value]}
    if type(value) is list:
        return {"__asm_type__": "list", "items": [_encode(v) for v in value]}
    if type(value) is set:
        return {"__asm_type__": "set", "items": [_encode(v) for v in sorted(value, key=repr)]}
    if type(value) is dict:
        return {"__asm_type__": "dict", "items": [[_encode(k), _encode(v)] for k, v in value.items()]}
    raise TypeError(f"unsupported checkpoint value: {type(value).__name__}")


def _decode(value):
    if isinstance(value, list):
        # Checkpoint payload arrays are only used for the outer envelope.
        return [_decode(v) for v in value]
    if not isinstance(value, dict) or "__asm_type__" not in value:
        return value
    kind = value["__asm_type__"]
    if kind == "bytes":
        return bytes.fromhex(value["hex"])
    items = value.get("items", [])
    if kind == "counter":
        return Counter({_decode(k): _decode(v) for k, v in items})
    if kind == "defaultdict":
        result = defaultdict(_factory_from_id(value.get("factory")))
        for k, v in items:
            result[_decode(k)] = _decode(v)
        return result
    if kind == "tuple":
        return tuple(_decode(v) for v in items)
    if kind == "list":
        return [_decode(v) for v in items]
    if kind == "set":
        return set(_decode(v) for v in items)
    if kind == "dict":
        return {_decode(k): _decode(v) for k, v in items}
    raise ValueError(f"unknown checkpoint value type: {kind}")


def _canonical_bytes(payload):
    return json.dumps(payload, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")


def _checkpoint_sha256(payload):
    return hashlib.sha256(_canonical_bytes(payload)).hexdigest()


def capture_checkpoint(pool, *, run_id: str):
    """Capture a restartable boundary; only allowed between completed ticks."""
    if not isinstance(run_id, str) or not run_id:
        raise ValueError("run_id must be a nonempty string")
    if getattr(pool, "_stepping", False):
        raise RuntimeError("cannot checkpoint during a tick")
    if getattr(pool, "_ran", False):
        raise RuntimeError("cannot checkpoint a pool after run() or a failed tick")
    if not hasattr(pool, "__dict__"):
        raise TypeError("pool must expose an instance state dictionary")
    validate_pool_attribute_coverage(pool)

    step_fn = getattr(pool, "step_fn", None)
    rng = getattr(pool, "rng", None)
    profile_fn = getattr(pool, "profile_record", None)
    if not callable(step_fn) or not callable(getattr(rng, "getstate", None)) or not callable(profile_fn):
        raise TypeError("pool lacks the pinned step function, RNG state, or profile record")

    nodes = []
    node_class_id = None
    for uid, node in sorted(pool.nodes.items()):
        if node.uid != uid:
            raise ValueError(f"node key/uid mismatch: {uid} != {node.uid}")
        fields = {name: getattr(node, name) for name in NODE_FIELDS}
        if len(fields["mem"]) != 92:
            raise ValueError(f"uid {uid}: expected 92 memory trits")
        node_class_id = _class_id(type(node)) if node_class_id is None else node_class_id
        if _class_id(type(node)) != node_class_id:
            raise TypeError("mixed Node classes are not supported in one checkpoint")
        nodes.append(_encode(fields))

    reserved = {"nodes", "rng", "step_fn"}
    pool_state = {key: value for key, value in vars(pool).items() if key not in reserved}
    profile = profile_fn()
    tape = getattr(pool, "_input_tape", None)
    next_tick = getattr(pool, "_next_tick", None)
    if type(next_tick) is not int or next_tick < 0:
        raise ValueError("pool has an invalid next-tick cursor")
    if tape is not None and not isinstance(tape, str):
        raise TypeError("input tape must be a Unicode string for checkpointing")

    payload = {
        "format": FORMAT,
        "format_version": FORMAT_VERSION,
        "run_id": run_id,
        "pool_class": _class_id(type(pool)),
        "pool_mro": [_class_id(cls) for cls in type(pool).mro()],
        "node_class": node_class_id,
        "rng_class": _class_id(type(rng)),
        "step_fn_id": _callable_id(step_fn),
        "profile_record": _encode(profile),
        "next_tick": next_tick,
        "last_completed_tick": next_tick - 1,
        "input_tape_sha256": hashlib.sha256(tape.encode("utf-8")).hexdigest() if tape is not None else None,
        "pool_state": _encode(pool_state),
        "nodes": nodes,
        "rng_state": _encode(rng.getstate()),
    }
    return {"payload": payload, "sha256": _checkpoint_sha256(payload)}


def verify_checkpoint(checkpoint):
    if not isinstance(checkpoint, dict) or set(checkpoint) != {"payload", "sha256"}:
        raise ValueError("invalid checkpoint envelope")
    payload = checkpoint["payload"]
    if not isinstance(payload, dict) or payload.get("format") != FORMAT:
        raise ValueError("invalid checkpoint format")
    if payload.get("format_version") != FORMAT_VERSION:
        raise ValueError("unsupported checkpoint version")
    actual = _checkpoint_sha256(payload)
    if actual != checkpoint["sha256"]:
        raise ValueError("checkpoint SHA256 mismatch")
    return payload


def write_checkpoint(path: str | Path, checkpoint):
    verify_checkpoint(checkpoint)
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(checkpoint, ensure_ascii=False, sort_keys=True, indent=2), encoding="utf-8")


def read_checkpoint(path: str | Path):
    checkpoint = json.loads(Path(path).read_text(encoding="utf-8"))
    verify_checkpoint(checkpoint)
    return checkpoint


def restore_checkpoint(pool, checkpoint, *, node_factory=None, rng_factory=None):
    """Restore into a fresh, identically configured pool of the exact same code."""
    payload = verify_checkpoint(checkpoint)
    if getattr(pool, "_stepping", False) or getattr(pool, "_ran", False):
        raise RuntimeError("restore target must be fresh and between ticks")
    if _class_id(type(pool)) != payload["pool_class"]:
        raise TypeError("pool class does not match checkpoint")
    if [_class_id(cls) for cls in type(pool).mro()] != payload["pool_mro"]:
        raise TypeError("pool MRO does not match checkpoint")
    step_fn = getattr(pool, "step_fn", None)
    if _callable_id(step_fn) != payload["step_fn_id"]:
        raise TypeError("step function does not match checkpoint")
    profile_fn = getattr(pool, "profile_record", None)
    if not callable(profile_fn) or _encode(profile_fn()) != payload["profile_record"]:
        raise ValueError("target profile/configuration does not match checkpoint")

    current_nodes = getattr(pool, "nodes", {})
    if node_factory is None:
        if not current_nodes:
            raise ValueError("node_factory is required when restore target has no nodes")
        node_factory = type(next(iter(current_nodes.values())))
    if payload["node_class"] is not None and _class_id(node_factory) != payload["node_class"]:
        raise TypeError("Node class does not match checkpoint")

    current_rng = getattr(pool, "rng", None)
    if current_rng is None or _class_id(type(current_rng)) != payload["rng_class"]:
        raise TypeError("RNG class does not match checkpoint")
    if rng_factory is None:
        rng_factory = type(current_rng)
    new_rng = rng_factory()
    if _class_id(type(new_rng)) != payload["rng_class"] or not callable(getattr(new_rng, "setstate", None)):
        raise TypeError("RNG factory does not recreate the checkpoint RNG class")
    new_rng.setstate(_decode(payload["rng_state"]))

    decoded_state = _decode(payload["pool_state"])
    if not isinstance(decoded_state, dict):
        raise ValueError("checkpoint pool_state is not a dictionary")
    new_nodes = {}
    for encoded_fields in payload["nodes"]:
        fields = _decode(encoded_fields)
        if set(fields) != set(NODE_FIELDS):
            raise ValueError("checkpoint Node field schema mismatch")
        node = node_factory(**fields)
        if node.uid in new_nodes:
            raise ValueError(f"duplicate checkpoint UID {node.uid}")
        new_nodes[node.uid] = node

    tape = decoded_state.get("_input_tape")
    if tape is not None:
        tape_hash = hashlib.sha256(tape.encode("utf-8")).hexdigest()
        if tape_hash != payload["input_tape_sha256"]:
            raise ValueError("checkpoint input tape hash mismatch")
    if decoded_state.get("_next_tick") != payload["next_tick"]:
        raise ValueError("checkpoint next-tick cursor mismatch")

    decoded_state["nodes"] = new_nodes
    decoded_state["rng"] = new_rng
    decoded_state["step_fn"] = step_fn
    pool.__dict__.clear()
    pool.__dict__.update(decoded_state)

    if _encode(pool.profile_record()) != payload["profile_record"]:
        raise ValueError("restored profile differs from checkpoint")
    if pool._next_tick != payload["next_tick"] or pool._stepping:
        raise ValueError("restored execution cursor/phase mismatch")
    return pool
