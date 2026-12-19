"""Extended pools: fair scheduling with TTL aging, and a birth-tracing variant."""
from __future__ import annotations

import random
from typing import List

from .pool import Pool

SCHEDULERS = ('uid', 'round_robin', 'shuffle')


class FairPool(Pool):
    def __init__(self, founders, capacity, budget, scheduler, ttl, scheduler_seed,
                 mode='disabled', step_fn=None, *, input_tape=None):
        if scheduler not in SCHEDULERS:
            raise ValueError(f"scheduler must be one of {SCHEDULERS}, got {scheduler!r}")
        if ttl is not None and (
                isinstance(ttl, bool) or not isinstance(ttl, int) or ttl < 0):
            raise ValueError(f"ttl must be None or an int >= 0, got {ttl!r}")
        if isinstance(scheduler_seed, bool) or not isinstance(scheduler_seed, int):
            raise ValueError(f"scheduler_seed must be an int, got {scheduler_seed!r}")
        super().__init__(founders, capacity=capacity, budget=budget, mode=mode,
                         step_fn=step_fn, input_tape=input_tape)
        self.scheduler = scheduler
        self.ttl = ttl
        self.scheduler_seed = scheduler_seed
        self.rng = random.Random(scheduler_seed)
        self.alloc_band = {}

    def instruction_order(self, t: int) -> List[int]:
        ids = sorted(self.nodes)
        if self.scheduler == 'uid':
            return ids
        if self.scheduler == 'round_robin':
            k = t % len(ids) if ids else 0
            return ids[k:] + ids[:k]
        if self.scheduler == 'shuffle':
            self.rng.shuffle(ids)
            return ids
        raise ValueError(self.scheduler)

    def _step(self, t: int) -> None:
        self._update_states(t)
        if self.ttl is not None:
            for uid in sorted(list(self.nodes)):
                u = self.nodes[uid]
                if t - u.born >= self.ttl:
                    self.removed.append((t, uid, u.gen, int(u.live), int(u.halt)))
                    del self.nodes[uid]
        self._instr_loop(t, self.instruction_order(t))


class TracePool(FairPool):
    def __init__(self, *a, **kw):
        super().__init__(*a, **kw)
        self.birth_detail: List[dict] = []

    def _step(self, t: int) -> None:
        before = {uid: tuple(n.mem[48:])
                  for uid, n in self.nodes.items() if n.live}
        ec = len(self.events)
        super()._step(t)
        for ev in self.events[ec:]:
            if ev[0] == 'BIRTH':
                _, tick, p, uid, gen, code = ev
                parent = before.get(p)
                self.birth_detail.append({
                    'uid': uid, 'parent': p, 'generation': gen, 'tick': tick,
                    'child_code': ''.join(map(str, code)),
                    'parent_code': ''.join(map(str, parent)) if parent else '',
                    'copy_diff': sum(x != y for x, y in zip(code, parent))
                    if parent else -1,
                    'child_state': tuple(self.nodes[uid].mem[:48])
                    if uid in self.nodes else None})
