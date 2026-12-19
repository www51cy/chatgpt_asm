"""Reconstruct the witnessed §95 tick-2033 gate and instruction slot."""

import gzip
import hashlib
import json
from pathlib import Path
import sys

from asm_core._bootstrap.node import Node
from engineering.candidates.u1_address_composition import AddressCompositionPool
from engineering.candidates.u1_completion_dispatch import CompletionDispatchPool


def verify(directory):
    tick = 2033
    with gzip.open(directory / "states.jsonl.gz", "rt") as stream:
        rows = {}
        for line in stream:
            time, states = json.loads(line)
            if time in (tick - 1, tick, tick + 1):
                rows[time] = {node[0]: node for node in states}
            if time == tick + 1:
                break
    with gzip.open(directory / "events.json.gz", "rt") as stream:
        events = json.load(stream)
    gate, = (event for event in events["generic_writes"]
             if (event["tick"], event["uid"]) == (tick, 0))
    before = rows[tick - 1][0].copy()
    after = rows[tick][0]
    before[3] = after[3][:48] + before[3][48:]
    assert hashlib.sha256(bytes(before[3][:48])).hexdigest() == gate["state_sha256"]
    assert "".join(map(str, before[3][48:])) == gate["program_before"]
    child_state = rows[tick - 1][1]
    assert child_state == rows[tick][1] and None not in child_state[3]

    def arm(kind, incomplete=False):
        pool = kind(before[3][:48], input_law="widened", budget=1, input_tape="甲")
        parent, child = (Node(*row) for row in (before, child_state))
        parent.mem, child.mem = parent.mem.copy(), child.mem.copy()
        if incomplete:
            child.mem[-1] = None
        pool.nodes = {0: parent, 1: child}
        pool._gate_node(parent, tick)
        pool._instr_loop(tick, [0])
        return parent, pool

    base, native = arm(AddressCompositionPool)
    candidate, protected = arm(CompletionDispatchPool)
    incomplete, inactive = arm(CompletionDispatchPool, incomplete=True)
    assert [getattr(base, name) for name in Node.__slots__] == after
    assert native.generic_writes[-1] == inactive.generic_writes[-1] == gate
    assert not native.branches and not inactive.branches
    assert protected.branches == [(tick, 0, False, 3)]
    assert candidate.pc == base.pc == incomplete.pc == 8
    assert (base.reg, candidate.reg, incomplete.reg) == (1, 2, 1)
    assert candidate.mem[76] == 2 and protected.generic_writes[-1]["changed"] == 0
    assert not any(e["tick"] == tick + 1 for e in events["generic_writes"] + events["blocks"])
    writes = []
    for parent, pool in ((base, native), (candidate, protected), (incomplete, inactive)):
        # Feed the recorded next content as a fixed reconstruction boundary.
        # This is a second instruction dispatch, not a simulated whole tick.
        parent.mem[:48] = rows[tick + 1][0][3][:48]
        pool._instr_loop(tick + 1, [0])
        writes.append(pool.nodes[1].mem[6])
    assert [getattr(base, name) for name in Node.__slots__] == rows[tick + 1][0]
    assert [getattr(native.nodes[1], name) for name in Node.__slots__] == rows[tick + 1][1]
    assert writes == [1, 2, 1]
    return {
        "tick": tick, "gate_address": gate["address"],
        "instructions": ["READ", "BRANCH", "READ"],
        "registers": [base.reg, candidate.reg, incomplete.reg], "next_child_writes": writes,
        "isa_slots": 6, "whole_machine_steps": 0,
    }


if __name__ == "__main__":
    print(json.dumps(verify(Path(sys.argv[1])), sort_keys=True))
