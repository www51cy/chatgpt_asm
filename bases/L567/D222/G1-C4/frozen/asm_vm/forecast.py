"""Replay the finite B117T tick-4 forecast on the frozen B103 machine."""
from __future__ import annotations

from collections.abc import Mapping, Sequence
from hashlib import sha256

from .world import run_observed_world


def _run_b117_world(founder, *, budget: int):
    cycle = "甲乙丙丁"
    tape = (cycle * ((budget + len(cycle) - 1) // len(cycle)))[:budget]
    return run_observed_world([founder], budget=budget, capacity=3, scheduler="uid",
                              ttl=340, scheduler_seed=960096, mode="repair", arm="default3",
                              snapshot_ticks=(4,), input_tape=tape)


def tick4_state(founder: tuple[Sequence[int], Sequence[int]]) -> tuple:
    """Return the frozen B103 pre-gate node snapshot at tick 4."""
    world = _run_b117_world(founder, budget=5)
    return world.pre_gate_states[4]


def pc4_next_outcome(world) -> tuple[int, int, int]:
    """Count founder PC4 advances, first advance tick, and later PC6 READs."""
    advances = [event for event in world.exec_states
                if event["uid"] == 0 and (event["pc"], event["op"], event["arg"]) == (4, 3, 0)
                and event["ptr_after"] == event["ptr_before"] + 1]
    first = advances[0]["tick"] if advances else -1
    pc6_reads = sum(first >= 0 and event["tick"] > first and event["uid"] == 0
                    and (event["pc"], event["op"]) == (6, 1) for event in world.exec_states)
    return len(advances), first, pc6_reads


def forecast_tick4(
    founder: tuple[Sequence[int], Sequence[int]],
    *,
    positive_h4: str,
    atlas: Mapping[str, tuple[int, int]],
) -> dict:
    """Classify one frozen founder using only its first five ticks.

    The atlas maps a node-state digest to the archived PC4 NEXT and subsequent
    PC6 READ labels. A missing state abstains in the atlas even though the
    separate single-class binary rule still emits a prediction.
    """
    canonical = repr(tick4_state(founder))
    h4 = sha256(canonical.encode()).hexdigest()
    known = atlas.get(h4)
    positive = h4 == positive_h4
    return dict(h4=h4, canonical_nodes_repr=canonical,
                binary_predict_pc4=int(positive),
                binary_predict_tick=313 if positive else -1,
                atlas_status="KNOWN" if known is not None else "ABSTAIN",
                atlas_predict_pc4=known[0] if known is not None else "",
                atlas_predict_pc6=known[1] if known is not None else "")
