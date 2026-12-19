"""World runner and summary helpers around the extended pools."""
from __future__ import annotations

import hashlib
from typing import Iterable, List, Sequence, Tuple

from .constants import end_hash
from .fairpool import TracePool
from .observed import ContentPatch, GateVeto, ObservedPool


def run_world(founders: Sequence[Tuple[Sequence[int], Sequence[int]]], *,
              capacity: int = 3, budget: int = 750, scheduler: str = 'uid',
              ttl: int = 340, scheduler_seed: int = 0, mode: str = 'disabled',
              pool_cls=TracePool, input_tape: Iterable[str] | None = None) -> TracePool:
    """Run one world to ``budget`` ticks and return the populated pool."""
    options = {} if input_tape is None else {"input_tape": input_tape}
    return pool_cls(founders, capacity=capacity, budget=budget,
                    scheduler=scheduler, ttl=ttl,
                    scheduler_seed=scheduler_seed, mode=mode, **options).run()


def run_observed_world(founders: Sequence[Tuple[Sequence[int], Sequence[int]]], *,
                       arm: str = 'default3', capacity: int = 3, budget: int = 900,
                       scheduler: str = 'uid', ttl: int | None = 340, scheduler_seed: int = 960096,
                       mode: str = 'repair', patch: ContentPatch | None = None,
                       veto: GateVeto | None = None, snapshot_ticks: Iterable[int] = (),
                       step_fn=None, input_tape: Iterable[str] | None = None) -> ObservedPool:
    """Run a B103 world with per-fetch and value-provenance records."""
    return ObservedPool(founders, arm=arm, capacity=capacity, budget=budget, scheduler=scheduler,
                        ttl=ttl, scheduler_seed=scheduler_seed, mode=mode, patch=patch, veto=veto,
                        snapshot_ticks=snapshot_ticks, step_fn=step_fn, input_tape=input_tape).run()


def summarize(w) -> List[dict]:
    """Extract unique birth records (uid, parent, founder, generation, tick, code)."""
    births = [e for e in w.events if e[0] == 'BIRTH']
    keys = [e[3] for e in births]
    assert len(set(keys)) == len(keys), "duplicate birth uid"
    entries = []
    for e in births:
        _, tick, parent, uid, gen, code = e
        assert gen == w.parent_map[uid][2], "generation != parent_map depth"
        entries.append({'uid': uid, 'parent': parent,
                        'founder': w.parent_map[uid][1], 'generation': gen,
                        'tick': tick, 'code': ''.join(map(str, code))})
    assert len(births) == len(entries)
    return entries


def world_hash(w) -> str:
    """Archival-compatible fingerprint ``sha256(repr(events))`` (events only)."""
    return end_hash(w.events)


def _node_snapshot(w) -> tuple:
    return tuple(
        (uid, n.parent, n.gen, n.live, n.born, n.pc, n.ptr, n.reg, n.child,
         n.halt, n.fault, tuple(n.mem))
        for uid, n in sorted(w.nodes.items())
    )


def world_digest(w) -> str:
    """Full acceptance digest: events + final node memory/registers + removals.

    ``world_hash`` alone cannot distinguish two event-free worlds with different
    final memory; this digest is the one to compare in whole-machine acceptance.
    """
    payload = (tuple(w.events), _node_snapshot(w), tuple(w.removed),
               w.denials, w.faults)
    return hashlib.sha256(repr(payload).encode()).hexdigest()
