"""A cell (node) in the pool: 92-trit memory plus execution registers."""
from __future__ import annotations

from typing import List, Optional

from .constants import N


class Node:
    __slots__ = ('uid', 'parent', 'gen', 'mem', 'born', 'live', 'pc', 'ptr',
                 'reg', 'child', 'halt', 'fault')

    def __init__(self, uid: int, parent: int, gen: int, mem: List[Optional[int]],
                 born: int, live: bool = True, pc: int = 0, ptr: int = 0,
                 reg: Optional[int] = 0, child: int = -1, halt: bool = False,
                 fault: bool = False):
        if len(mem) != N:
            raise ValueError(f"cell memory must be {N} trits, got {len(mem)}")
        self.uid = uid
        self.parent = parent
        self.gen = gen
        self.mem = mem
        self.born = born
        self.live = live
        self.pc = pc
        self.ptr = ptr
        self.reg = reg
        self.child = child
        self.halt = halt
        self.fault = fault
