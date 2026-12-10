"""Read §103 checkpoints through the existing UID-aligned matrix interface."""

import csv
import json
from pathlib import Path
import sys

from checkpoint import capture_checkpoint, read_checkpoint, restore_checkpoint
from engineering.candidates.u1_full_coverage_cursor import FullCoverageCursorPool
from engineering.candidates.u1_verified_coverage_cursor import VerifiedCoverageCursorPool
from engineering.candidates.u1_verified_rule_carry import VerifiedRuleCarryPool
from state_matrix import capture_node_tables, memory_rows_to_matrix


def verify(root, destination):
    tasks = root / "artifacts/U1_FUTURE_STATE_CLOSURE"
    protocol = json.loads((tasks / "address_composition/protocol90.json").read_text())
    tape = (root / protocol["inputs"]["original"]["path"]).read_text()
    checkpoints = tasks / "full_coverage_cursor/run103"
    probes = (
        ("start", VerifiedRuleCarryPool, 4),
        ("control-end", VerifiedCoverageCursorPool, 4),
        ("full-end", FullCoverageCursorPool, 5),
    )
    with destination.open("w", newline="", encoding="utf-8") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(("checkpoint", "tick", "uid", "parent_uid", "content_filled",
                         "program_filled", "missing_content", "missing_program"))
        for name, cls, uid in probes:
            cp = read_checkpoint(checkpoints / f"{name}.json")
            pool = cls(protocol["shared"]["seed"], capacity=3, ttl=40000, budget=len(tape),
                       input_law="widened", input_tape=tape)
            restore_checkpoint(pool, cp)
            run_id = cp["payload"]["run_id"]
            tick = cp["payload"]["last_completed_tick"]
            mem, execution = capture_node_tables(pool, run_id=run_id, tick=tick)
            ids, matrix = memory_rows_to_matrix(mem)
            assert capture_checkpoint(pool, run_id=run_id) == cp
            row = matrix[ids.index(uid)]
            assert list(row) == pool.nodes[uid].mem
            node, = [record for record in execution if record["uid"] == uid]
            missing_content = [i for i in range(48) if row[i] is None]
            missing_program = [i for i in range(48, 92) if row[i] is None]
            writer.writerow((name, tick, uid, node["parent_uid"], 48 - len(missing_content),
                             44 - len(missing_program), json.dumps(missing_content),
                             json.dumps(missing_program)))


if __name__ == "__main__":
    verify(*(Path(arg).resolve() for arg in sys.argv[1:]))
