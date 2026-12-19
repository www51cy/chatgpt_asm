"""NL56: test whether the P19 organization is a substrate for a new organization.

The fixed prefix is the NL55 tape through P19's birth.  The suffix is a fixed
``庚`` segment.  The full replay is checked first; then complete snapshot arms
restore P19 content, program, or all P19 product cells and rerun the same tape.
"""
from __future__ import annotations

import json
from concurrent.futures import ProcessPoolExecutor
from copy import deepcopy
from hashlib import sha256
from pathlib import Path

from asm_core.experiments.nl15_full_state_panel_audit import (
    restore_state, snapshot_state, state_sha,
)
from asm_core.experiments.nl50_g2_two_stage_product_relay import seal_rows
from asm_core.experiments.nl51_product_organization_relay import (
    edge_chain, old_or_zero, product_edge,
)
from asm_core.experiments.nl55_uid45_continuation import (
    LIMIT, S19, TAPE as NL55_TAPE,
)
from asm_core.experiments.uid5_han_joint_program_drift import DriftProbe
from asm_core.tests.reproduce_d12 import repeat

S19_AFTER = S19 + 1
TAPE = NL55_TAPE[:S19_AFTER] + repeat("庚", LIMIT - S19_AFTER)
TAPE_SHA = sha256(TAPE.encode()).hexdigest()
EXPECTED_TAIL = [
    (723_515, 49, 50),
    (732_676, 50, 51),
    (739_650, 50, 52),
]


def metrics(pool, run_id: str, start: int) -> tuple[dict, list[dict], list[dict]]:
    seals, products = seal_rows(pool, run_id, start)
    chain = edge_chain(seals)
    row = dict(
        run_id=run_id,
        kind="natural_full_replay" if start == 0 else "snapshot_counterfactual",
        start_tick=start,
        observed_through=LIMIT - 1,
        tape_sha=pool.input_tape_sha256,
        birth_count=len(chain),
        chain="|".join(f"{tick}:{parent}>{child}"
                       for tick, parent, child in chain),
        coverage_sequence="|".join(str(item["coverage"]) for item in seals),
        end_nodes=len(pool.nodes),
        end_live=sum(node.live for node in pool.nodes.values()),
        event_sha=sha256(json.dumps(chain).encode()).hexdigest(),
    )
    return row, seals, products


def init_worker(state):
    global STATE
    STATE = state


def run_arm(job):
    run_id, edits = job
    state = deepcopy(STATE)
    nodes = {row[0]: row for row in state["nodes"]}
    for uid, address, value in edits:
        nodes[uid][3][address] = value
    pool = restore_state(state, TAPE)
    for tick in range(S19_AFTER, LIMIT):
        pool.step(tick)
    return metrics(pool, run_id, S19_AFTER)


def main() -> None:
    pool = DriftProbe(TAPE)
    state = None
    for tick in range(LIMIT):
        pool.step(tick)
        if tick == S19:
            state = snapshot_state(pool)
    assert state is not None
    natural, seals, products = metrics(pool, "natural_full_replay", 0)
    tail = [row for row in seals if row["tick"] > S19]
    assert edge_chain(tail) == EXPECTED_TAIL, edge_chain(tail)
    assert tail[0]["coverage"] < 44
    assert tail[0]["retained_offaddress_writes"] > 0

    p19 = product_edge(products, S19, 47, 49)
    content = [row for row in p19 if row["address"] < 48]
    program = [row for row in p19 if row["address"] >= 48]
    edits = {
        "p19_content_old": [(row["uid"], row["address"], old_or_zero(row))
                            for row in content],
        "p19_program_old": [(row["uid"], row["address"], old_or_zero(row))
                            for row in program],
        "p19_all_old": [(row["uid"], row["address"], old_or_zero(row))
                        for row in p19],
        "p19_restore": [],
    }
    jobs = list(edits.items())
    with ProcessPoolExecutor(max_workers=4, initializer=init_worker,
                             initargs=(state,)) as executor:
        results = list(executor.map(run_arm, jobs))
    by_run = {row["run_id"]: (row, arms_seals, arm_products)
              for row, arms_seals, arm_products in results}

    tail_by_run = {
        name: edge_chain([row for row in seals_ if row["tick"] > S19])
        for name, (_, seals_, _) in by_run.items()
    }
    print(json.dumps({
        "tape_sha": TAPE_SHA,
        "snapshot_sha": state_sha(state),
        "natural": natural,
        "natural_tail": [
            {key: row[key] for key in (
                "tick", "parent", "child", "coverage", "program_sha",
                "parent_program_sha", "parent_diff_at_seal",
                "retained_offaddress_writes", "retained_offaddress_addresses",
            )}
            for row in tail
        ],
        "p19_products": [
            {key: row[key] for key in (
                "uid", "address", "source", "source_value", "new_value",
            )} for row in p19
        ],
        "arms": {
            name: {
                "chain": row["chain"],
                "birth_count": row["birth_count"],
                "tail": tail_by_run[name],
                "end_nodes": row["end_nodes"],
                "end_live": row["end_live"],
            } for name, (row, _, _) in by_run.items()
        },
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
