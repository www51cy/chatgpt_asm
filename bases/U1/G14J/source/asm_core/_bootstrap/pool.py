"""The pool: a population of cells advanced by per-tick state updates then an
instruction-execution loop, with ALLOC/BIRTH/RECLAIM events and provenance.

``Pool`` is the deterministic core shared by every extended pool. It performs,
per tick:

  1. advance the 48-trit state of every live cell under ``LETTERS[t % 4]``;
  2. execute one instruction per live, non-halted, non-faulted cell (uid order);
  3. reconcile the parent map from emitted ALLOC events.

Public outputs: ``events`` (the world fingerprint source), ``provenance``,
``selfwrites_all``, ``seal_band``, ``removed``, counters.
"""
from __future__ import annotations

import collections
from hashlib import sha256
from typing import Callable, Dict, Iterable, List, Optional, Sequence, Tuple

from .constants import LETTERS, N
from .isa import decode_code
from .input_domain import utf8_bytes
from .node import Node
from .state import candidate_step, flat, unpack

MODES = ('disabled', 'repair', 'wrong_value')
STATE_TRITS: int = 48
PROGRAM_TRITS: int = N - STATE_TRITS


def _validate_trits(seq: Sequence[int], length: int, what: str) -> None:
    """Reject wrong length or non-ternary values before any tick runs."""
    if len(seq) != length:
        raise ValueError(f"{what} must be {length} trits, got {len(seq)}")
    for i, v in enumerate(seq):
        if isinstance(v, bool) or not isinstance(v, int) or not 0 <= v <= 2:
            raise ValueError(f"{what}[{i}] must be a trit in {{0,1,2}}, got {v!r}")


def _validate_founder(founder: Tuple[Sequence[int], Sequence[int]], idx: int) -> None:
    if len(founder) != 2:
        raise ValueError(f"founder {idx} must be (state48, program44)")
    state, program = founder
    _validate_trits(state, STATE_TRITS, f"founder {idx} state")
    _validate_trits(program, PROGRAM_TRITS, f"founder {idx} program")


class Pool:
    def __init__(self, founders: Sequence[Tuple[Sequence[int], Sequence[int]]],
                 capacity: int = 3, budget: int = 750, mode: str = 'disabled',
                 step_fn: Optional[Callable] = None, *,
                 input_tape: Iterable[str] | None = None):
        if not isinstance(capacity, int) or isinstance(capacity, bool) or capacity < 1:
            raise ValueError(f"capacity must be an int >= 1, got {capacity!r}")
        if not isinstance(budget, int) or isinstance(budget, bool) or budget < 0:
            raise ValueError(f"budget must be an int >= 0, got {budget!r}")
        if mode not in MODES:
            raise ValueError(f"mode must be one of {MODES}, got {mode!r}")
        founders = list(founders)
        if not founders:
            raise ValueError("at least one founder is required")
        if capacity < len(founders):
            raise ValueError(
                f"capacity {capacity} < number of founders {len(founders)}")
        for j, founder in enumerate(founders):
            _validate_founder(founder, j)

        if input_tape is not None:
            if isinstance(input_tape, str):
                input_tape.encode("utf-8")
                tape = input_tape
            else:
                tape = b"".join(utf8_bytes(ch) for ch in input_tape).decode("utf-8")
            if len(tape) < budget:
                raise ValueError(f"input tape has {len(tape)} scalars for {budget} ticks")
        else:
            tape = None
        self._input_tape = tape
        self.capacity = capacity
        self.budget = budget
        self.mode = mode
        self.step_fn = step_fn or candidate_step
        self._ran = False
        self._next_tick = 0
        self._stepping = False
        self.nodes: Dict[int, Node] = {
            j: Node(j, -1, 0, list(s) + list(p), 0)
            for j, (s, p) in enumerate(founders)
        }
        self.nextid = len(founders)
        self.founders = len(founders)
        self.parent_map: Dict[int, Tuple[int, int, int]] = {
            j: (-1, j, 0) for j in range(len(founders))
        }
        self.events: List[tuple] = []
        self.provenance: List[dict] = []
        self.branches: List[tuple] = []
        self.denials = 0
        self.faults = 0
        self.allocation_attempts = 0
        self.active_steps: collections.Counter = collections.Counter()
        self.max_nodes = 0
        self.removed: List[tuple] = []
        self.selfwrites_all: List[dict] = []
        self.seal_band: List[tuple] = []

    @property
    def input_tape(self) -> str | None:
        return self._input_tape

    @property
    def input_tape_sha256(self) -> str | None:
        """Fingerprint the complete explicit tape, including any unused suffix."""
        tape = self.input_tape
        return sha256(tape.encode("utf-8")).hexdigest() if tape is not None else None

    def _update_states(self, t: int) -> None:
        tape = self.input_tape
        ch = tape[t] if tape is not None else LETTERS[t % len(LETTERS)]
        for node in list(self.nodes.values()):
            if node.live:
                node.mem[:48] = list(flat(self.step_fn(unpack(node.mem[:48]), ch)))

    def _instr_loop(self, t: int, order: Iterable[int]) -> None:
        for uid in order:
            if uid not in self.nodes:
                continue
            u = self.nodes[uid]
            if not u.live or u.halt or u.fault:
                continue
            if not 0 <= u.pc < 11:
                u.fault = True
                self.faults += 1
                continue
            self.active_steps[uid] += 1
            opcell = 48 + 4 * u.pc
            code = self._fetch_code(u, u.pc) if hasattr(self, "_fetch_code") else tuple(u.mem[opcell:opcell + 4])
            op, arg = decode_code(code)
            if op == 0:  # ALLOC
                self.allocation_attempts += 1
                if len(self.nodes) >= self.capacity:
                    self.denials += 1
                    continue
                j = self.nextid
                self.nextid += 1
                self.nodes[j] = Node(j, uid, u.gen + 1, [None] * N, t, live=False)
                u.child = j
                u.pc += 1
                self.events.append(('ALLOC', t, uid, j))
                pa = self.parent_map[uid]
                self.parent_map[j] = (uid, pa[1], pa[2] + 1)
                if hasattr(self, 'alloc_band'):
                    self.alloc_band[j] = tuple(u.mem[48:])
            elif op == 1:  # READ
                if u.ptr >= N:
                    u.fault = True
                    self.faults += 1
                    continue
                u.reg = self._read_value(u) if hasattr(self, "_read_value") else u.mem[u.ptr]
                u.pc += 1
            elif op == 2:  # WRITE child(arg0) / self(arg1)
                if u.ptr >= N or u.reg is None:
                    u.fault = True
                    self.faults += 1
                    continue
                if arg == 0:
                    if u.child not in self.nodes:
                        u.fault = True
                        self.faults += 1
                        continue
                    target = self.nodes[u.child]
                elif arg == 1:
                    target = u
                else:
                    u.fault = True
                    self.faults += 1
                    continue
                before = target.mem[u.ptr]
                value = u.reg
                if arg == 1 and self.mode == 'disabled':
                    value = before
                if arg == 1 and self.mode == 'wrong_value':
                    value = (u.reg + 1) % 3
                target.mem[u.ptr] = value
                if arg == 1:
                    self.selfwrites_all.append({
                        'tick': t, 'writer': uid, 'ptr': u.ptr, 'old': before,
                        'new': value, 'changed': int(before != value),
                        'reg': u.reg, 'pc': u.pc,
                        'band': 'program' if u.ptr >= 48 else 'content'})
                if u.ptr >= 48:
                    self.provenance.append({
                        'tick': t, 'writer': uid, 'recipient': target.uid,
                        'generation': u.gen, 'ptr': u.ptr, 'old': before,
                        'new': value,
                        'source': 'TEST x5' if arg == 1 else 'READ at pointer',
                        'source_value': u.reg, 'instruction_pc': u.pc,
                        'selfwrite': int(arg == 1),
                        'changed': int(before != value)})
                u.pc += 1
            elif op == 3:  # NEXT
                if arg == 0:
                    u.ptr += 1
                    u.pc = 6 if u.ptr < N else 9
                elif arg == 2:
                    u.ptr = (sum(u.mem[i] * 3 ** i for i in range(5))) % N
                    u.pc += 1
                elif arg == 3:
                    u.ptr = 0
                    u.pc += 1
                else:
                    u.fault = True
                    self.faults += 1
            elif op == 4:  # SEAL
                ch = self.nodes.get(u.child)
                if ch is None or any(v is None for v in ch.mem):
                    u.fault = True
                    self.faults += 1
                    continue
                if ch.live:
                    self.events.append(('RESEAL_IGNORED', t, uid, ch.uid))
                    u.pc += 1
                    continue
                ch.live = True
                ch.born = t
                self.events.append(('BIRTH', t, uid, ch.uid, ch.gen,
                                    tuple(ch.mem[48:])))
                if hasattr(self, 'alloc_band') and ch.uid in self.alloc_band:
                    self.seal_band.append(
                        (ch.uid, self.alloc_band[ch.uid] == tuple(ch.mem[48:])))
                u.pc += 1
            elif op == 5:  # HALT
                u.halt = True
                if u.child in self.nodes and self.nodes[u.child].live:
                    self.events.append(('RECLAIM', t, uid))
                    del self.nodes[uid]
            elif op == 6:  # TEST/LOAD immediate address (arg<=7) or ptr
                address = arg if arg <= 7 else u.ptr
                if not 0 <= address < N:
                    u.fault = True
                    self.faults += 1
                    continue
                u.reg = u.mem[address]
                u.pc += 1
            elif op == 7:  # branch if reg==0 to arg
                hit = u.reg == 0
                self.branches.append((t, uid, hit, arg))
                u.pc = arg if hit else u.pc + 1
            elif op == 8:  # jump
                u.pc = arg
            else:
                u.fault = True
                self.faults += 1
        self.max_nodes = max(self.max_nodes, len(self.nodes))

    def step(self, t: int) -> None:
        """Advance a manually driven pool by its next consecutive tick."""
        if self._ran:
            raise RuntimeError("cannot step a pool after run() or a failed tick")
        if self._stepping:
            raise RuntimeError("cannot step while a tick is in progress")
        if type(t) is not int or t != self._next_tick:
            raise ValueError(f"expected tick {self._next_tick}, got {t!r}")
        if self.input_tape is not None and t >= len(self.input_tape):
            raise ValueError(f"input tape exhausted at tick {t}")
        self._stepping = True
        try:
            self._step(t)
        except Exception:
            self._ran = True
            raise
        else:
            self._next_tick += 1
        finally:
            self._stepping = False

    def _step(self, t: int) -> None:
        self._update_states(t)
        self._instr_loop(t, sorted(list(self.nodes)))
        # parent-map reconciliation from ALLOC events (values already set above;
        # kept for parity with the archived tape's defensive path)
        for e in self.events:
            if e[0] == 'ALLOC' and e[3] not in self.parent_map:
                pa = self.parent_map[e[2]]
                self.parent_map[e[3]] = (e[2], pa[1], pa[2] + 1)

    def run(self) -> 'Pool':
        if self._ran or self._stepping or self._next_tick:
            raise RuntimeError(
                "Pool.run() requires a fresh pool and can only be called once")
        if self.input_tape is not None and len(self.input_tape) < self.budget:
            raise ValueError("input tape is shorter than the current run budget")
        self._ran = True
        for t in range(self.budget):
            self._step(t)
        return self
