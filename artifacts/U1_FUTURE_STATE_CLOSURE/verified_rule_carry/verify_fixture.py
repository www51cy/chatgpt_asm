"""Execute the sealed §95 validation slot and one pure widened law evaluation."""

import csv
import gzip
import hashlib
import json
from pathlib import Path
import sys

from asm_core._bootstrap.node import Node
from asm_core.state import candidate_step, flat, reference_step, unpack
from engineering.candidates.u1_address_composition import AddressCompositionPool
from engineering.candidates.u1_verified_rule_carry import VerifiedRuleCarryPool


def verify(directory, csv_path=None):
    tick = 1462
    raw = gzip.decompress((directory / "events.json.gz").read_bytes())
    assert hashlib.sha256(raw).hexdigest() == "dfc8e3750da6c8ccb2ad219e6baab738e8727a6fc5c24c6a10102fb28ec1ecc8"
    logs = json.loads(raw)
    check, = [row for row in logs["copy_checks"] if row["tick"] == tick]
    assert check["actual_read"] and check["ptr"] == 48
    states = {}
    with gzip.open(directory / "states.jsonl.gz", "rb") as stream:
        digest = hashlib.sha256()
        for line in stream:
            digest.update(line)
            time, rows = json.loads(line)
            if time in (tick - 1, tick):
                states[time] = rows
    assert digest.hexdigest() == "6d0ebd1bf9dd432f9a18ccab3e23d2fadc55812169a5323bd16bfac880281be1"
    parent, child = states[tick - 1]
    parent = parent.copy()
    parent[3] = states[tick][0][3][:48] + parent[3][48:]

    def execute(cls):
        pool = cls(parent[3][:48], budget=1, input_tape="甲", input_law="widened")
        pool.nodes = {row[0]: Node(*row) for row in (parent, child)}
        for node in pool.nodes.values():
            node.mem = node.mem.copy()
        pool.reg_source[0] = check["source"].copy()
        pool._instr_loop(tick, [0])
        return pool

    native = execute(AddressCompositionPool)
    candidate = execute(VerifiedRuleCarryPool)
    def snapshot(pool):
        return [[getattr(node, field) for field in Node.__slots__] for node in pool.nodes.values()]
    assert snapshot(native) == states[tick]
    assert native.copy_checks == candidate.copy_checks == [check]
    assert native.address_token == candidate.address_token == {(0, 1): (1462, 48)}
    assert candidate.rule_carries == [(1462, (0, 1), (1462, 48), 45, 1, 2)]
    restored = snapshot(candidate)
    restored[1][3] = restored[1][3].copy()
    restored[1][3][45] = 1
    assert restored == snapshot(native)

    effects = {}
    differences = []
    for symbol in "甲乙丙丁":
        outputs = []
        for pool in (native, candidate):
            state = unpack(pool.nodes[1].mem[:48])
            derived = candidate_step(state, symbol)
            assert derived == reference_step(state, symbol)
            outputs.append(flat(derived))
        effects[symbol] = [i for i, pair in enumerate(zip(*outputs)) if pair[0] != pair[1]]
        differences.extend(
            (tick, 1, symbol, index, outputs[0][index], outputs[1][index],
             (outputs[1][index] - outputs[0][index]) % 3)
            for index in effects[symbol]
        )
    assert any(index < 45 for indexes in effects.values() for index in indexes)
    if csv_path is not None:
        with csv_path.open("w", newline="", encoding="utf-8") as stream:
            writer = csv.writer(stream, lineterminator="\n")
            writer.writerow(("source_tick", "child_uid", "input", "output_cell", "control", "carry", "delta_mod3"))
            writer.writerows(differences)
    return {"tick": tick, "rule": [1, 2], "slot_count": 2,
            "state_law_difference_cells": effects, "whole_machine_steps": 0}


if __name__ == "__main__":
    destination = Path(sys.argv[2]) if len(sys.argv) > 2 else None
    print(json.dumps(verify(Path(sys.argv[1]), destination), ensure_ascii=False, sort_keys=True))
