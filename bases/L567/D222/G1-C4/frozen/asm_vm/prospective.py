"""Seal a B117-style forecast batch and replay it against the sealed ledger."""
from __future__ import annotations

import json
import os
from collections.abc import Mapping, Sequence
from hashlib import sha256
from pathlib import Path
from tempfile import NamedTemporaryFile

from .certificates import stage4
from .forecast import _run_b117_world, forecast_tick4, pc4_next_outcome
from .world import world_digest


_PROTOCOL = "B117T-frozen-b103-tick4-v1"
_HORIZON = 900
Founder = tuple[Sequence[int], Sequence[int]]


def _json_bytes(value: object) -> bytes:
    return (json.dumps(value, sort_keys=True, separators=(",", ":")) + "\n").encode()


def _is_digest(value: str) -> bool:
    return (isinstance(value, str) and len(value) == 64
            and all(c in "0123456789abcdef" for c in value))


def _forecasts(founders: Mapping[str, Founder], positive_h4: str,
               atlas: Mapping[str, tuple[int, int]]) -> list[dict]:
    if not _is_digest(positive_h4):
        raise ValueError("positive_h4 must be a lowercase SHA-256 digest")
    if not founders or any(not isinstance(case, str) or not case for case in founders):
        raise ValueError("founders require nonempty string case IDs")
    for key, labels in atlas.items():
        if (not _is_digest(key) or len(labels) != 2
                or any(type(label) is not int or label not in (0, 1) for label in labels)):
            raise ValueError("atlas entries must map a SHA-256 digest to two binary labels")
    if {key for key, labels in atlas.items() if labels[0]} != {positive_h4}:
        raise ValueError("the B117 rule requires exactly one positive atlas class")
    return [dict(case=case, **forecast_tick4(founder, positive_h4=positive_h4, atlas=atlas))
            for case, founder in sorted(founders.items())]


def seal_forecasts(path: Path, founders: Mapping[str, Founder], *,
                   positive_h4: str, atlas: Mapping[str, tuple[int, int]],
                   training_source_sha256: str | None = None) -> str:
    """Publish the prefix-only ledger once and return its external SHA-256 receipt."""
    if training_source_sha256 is not None and not _is_digest(training_source_sha256):
        raise ValueError("training source identity must be a lowercase SHA-256 digest")
    inputs = {case: (tuple(content), tuple(program))
              for case, (content, program) in founders.items()}
    training_atlas = {key: tuple(labels) for key, labels in atlas.items()}
    forecasts = _forecasts(inputs, positive_h4, training_atlas)
    data = _json_bytes(dict(protocol=_PROTOCOL, horizon=_HORIZON, founders=inputs,
                            positive_h4=positive_h4, atlas=training_atlas, forecasts=forecasts,
                            training_source_sha256=training_source_sha256))
    path = Path(path)
    # Publish a complete file atomically. A hard link fails if a ledger already
    # exists, including when another process seals the same destination first.
    with NamedTemporaryFile(dir=path.parent, prefix=f".{path.name}.") as staged:
        staged.write(data)
        staged.flush()
        os.fsync(staged.fileno())
        os.link(staged.name, path)
    return sha256(data).hexdigest()


def run_locked_forecasts(path: Path, *, expected_sha256: str) -> dict:
    """Verify the external receipt and every prediction before any full rollout."""
    data = Path(path).read_bytes()
    digest = sha256(data).hexdigest()
    if digest != expected_sha256:
        raise ValueError("forecast ledger SHA-256 does not match the external receipt")
    ledger = json.loads(data)
    if ledger.get("protocol") != _PROTOCOL or ledger.get("horizon") != _HORIZON:
        raise ValueError("unsupported forecast ledger protocol or horizon")
    source = ledger["training_source_sha256"]
    if source is not None and not _is_digest(source):
        raise ValueError("invalid training source identity in sealed ledger")
    founders = ledger["founders"]
    forecasts = _forecasts(founders, ledger["positive_h4"], ledger["atlas"])
    if forecasts != ledger["forecasts"]:
        raise ValueError("sealed forecasts diverge from the frozen prefixes")
    results = []
    for prediction in forecasts:
        case = prediction["case"]
        world = _run_b117_world(founders[case], budget=_HORIZON)
        if repr(world.pre_gate_states[4]) != prediction["canonical_nodes_repr"]:
            raise RuntimeError(f"{case}: full rollout diverged from the sealed prefix")
        advances, first, pc6_reads = pc4_next_outcome(world)
        actual = int(advances > 0)
        atlas_label = prediction["atlas_predict_pc4"]
        results.append(dict(
            case=case, h4=prediction["h4"], binary_prediction=prediction["binary_predict_pc4"],
            actual_pc4=actual, first_pc4_tick=first, post_next_pc6_reads=pc6_reads,
            atlas_status=prediction["atlas_status"],
            atlas_correct=None if atlas_label == "" else atlas_label == actual,
            strict_two_cell=len(stage4(world)["strict_windows"]),
            births=sum(event[0] == "BIRTH" for event in world.events),
            world_sha256=world_digest(world)))
    return dict(ledger_sha256=digest, training_source_sha256=source, results=results)
