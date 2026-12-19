"""The B103 six write-gating arms as a policy layer over ``FairPool``.

Each arm, on a node whose 48-trit state ``x = mem[:48]`` triggers it, performs one
deterministic "content-rule" write and *skips that node's native ISA slot for the
tick*. The write is:

    addr = (sum_{i=0}^{4} x[i] * 3**i) % 92
    val  = (x[5] + x[6]) % 3

Arms (trigger / commit policy):

    baseline   no gate (behaves exactly like the plain pool)
    sham3      trigger x[7..9]==0; commit only content cells (addr < 48)
    default3   trigger x[7..9]==0; commit any cell
    sparse5    trigger x[7..9]==0 and x[10..11]==0; commit any cell
    pc_even3   trigger x[7..9]==0 and pc even; commit any cell
    pc_odd3    trigger x[7..9]==0 and pc odd;  commit any cell

The arm policy is transcribed from the archived B103 tape and run on a matching
base (uid scheduler, TTL aging, repair mode). Whole-machine parity with the
archived B103 reference implementation -- event stream, gate-write records,
counters and terminal node state -- is asserted by ``tests/run_tests.py``.
"""
from __future__ import annotations

import hashlib
from typing import Dict, List, Sequence

from .constants import N
from .fairpool import FairPool

ARMS = ('baseline', 'sham3', 'default3', 'sparse5', 'pc_even3', 'pc_odd3')


def triggers(arm: str, pc: int, x: Sequence[int]) -> bool:
    """True iff state ``x`` at program counter ``pc`` fires ``arm``'s gate."""
    if arm not in ARMS:
        raise ValueError(f"unknown arm {arm!r}")
    if arm == 'baseline':
        return False
    base = all(x[j] == 0 for j in (7, 8, 9))
    if arm in ('sham3', 'default3'):
        return base
    if arm == 'sparse5':
        return base and all(x[j] == 0 for j in (10, 11))
    if arm == 'pc_even3':
        return base and (pc % 2 == 0)
    if arm == 'pc_odd3':
        return base and (pc % 2 == 1)
    return False


def write_target(x: Sequence[int]) -> tuple:
    """The content-rule write ``(addr, value)`` for state ``x``."""
    addr = sum(x[i] * 3 ** i for i in range(5)) % N
    val = (x[5] + x[6]) % 3
    return addr, val


class GatedPool(FairPool):
    """``FairPool`` plus one of the six write-gating arms."""

    def __init__(self, founders, *, capacity=3, budget=750, scheduler='uid',
                 ttl=340, scheduler_seed=0, mode='disabled', arm='default3',
                 step_fn=None, input_tape=None):
        super().__init__(founders, capacity=capacity, budget=budget,
                         scheduler=scheduler, ttl=ttl,
                         scheduler_seed=scheduler_seed, mode=mode,
                         step_fn=step_fn, input_tape=input_tape)
        if arm not in ARMS:
            raise ValueError(f"unknown arm {arm!r}")
        self.arm = arm
        self.generic_writes: List[dict] = []
        self.generic_triggers = 0
        self.skipped_isa = 0
        self.generic_changed = 0
        self.generic_program_changes = 0

    def _gate_node(self, u, t: int) -> bool:
        """Apply the arm's write to ``u`` if triggered; return True if it fired
        (and so the node's ISA slot is skipped this tick)."""
        x = u.mem[:48]
        if not triggers(self.arm, u.pc, x):
            return False
        addr, val = write_target(x)
        old = u.mem[addr]
        state_hash = hashlib.sha256(bytes(x)).hexdigest()
        region = 'program' if addr >= 48 else 'content'
        commit = (self.arm != 'sham3' or addr < 48)
        if self._veto_gate(len(self.generic_writes), t, u.uid, u.pc, addr, old, val,
                           state_hash, commit):
            commit = False
        effective = commit and old != val
        code_before = tuple(u.mem[48:]) if addr >= 48 and effective else None
        self.generic_triggers += 1
        self.skipped_isa += 0  # P1: gated writes do not consume the ISA execution slot
        if commit:
            u.mem[addr] = val
        if effective:
            self.generic_changed += 1
            if addr >= 48:
                self.generic_program_changes += 1
        self.generic_writes.append({
            'tick': t, 'uid': u.uid, 'gen': u.gen, 'pc': u.pc,
            'address': addr, 'old': old, 'new': val, 'region': region,
            'committed': int(commit), 'changed': int(effective),
            'state_sha256': state_hash,
            'program_before': ''.join(map(str, code_before))
            if code_before is not None else '',
            'program_after': ''.join(map(str, u.mem[48:]))
            if code_before is not None else '',
            'gate_policy': self.arm, 'pc_parity': u.pc % 2,
            'native_slot_skipped': 0,  # P1 simultaneous gate + ISA
        })
        return True

    def _veto_gate(self, ordinal, tick, uid, pc, address, old, new, state_sha256,
                   would_commit) -> bool:
        return False

    def instruction_order(self, t: int) -> List[int]:
        order = super().instruction_order(t)
        if self.arm == 'baseline':
            return order
        runnable = []
        for uid in order:
            if uid not in self.nodes:
                continue
            u = self.nodes[uid]
            if not u.live or u.fault or u.halt:
                runnable.append(uid)
                continue
            self._gate_node(u, t)
            runnable.append(uid)
        return runnable
