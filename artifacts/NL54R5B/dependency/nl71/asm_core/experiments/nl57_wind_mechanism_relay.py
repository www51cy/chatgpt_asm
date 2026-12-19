"""Causal test of the ``风`` continuation after the NL56 UID50 state.

The fixed prefix creates UID50 with P20 products inherited from UID49.  The
``风`` suffix then creates a new UID51 organization and four later seals.
Full-state snapshot arms restore P20 (UID50) or P21 (UID51) products to their
pre-write values.  These arms are diagnostic counterfactuals.
"""
from __future__ import annotations

import json
from concurrent.futures import ProcessPoolExecutor
from copy import deepcopy
from hashlib import sha256
from pathlib import Path

from asm_core.csv_export import write_bundle
from asm_core.experiments.nl15_full_state_panel_audit import (
    restore_state, snapshot_state, state_sha,
)
from asm_core.experiments.nl50_g2_two_stage_product_relay import seal_rows
from asm_core.experiments.nl51_product_organization_relay import (
    edge_chain, old_or_zero, product_edge,
)
from asm_core.experiments.nl55_uid45_continuation import _changed_writes
from asm_core.experiments.nl56_mechanism_substrate import TAPE as NL56_TAPE, LIMIT
from asm_core.experiments.uid5_han_joint_program_drift import DriftProbe
from asm_core.tests.reproduce_d12 import repeat

S20 = 723_515
S21 = 728_953
S22 = 739_517
S23 = 748_204
S24 = 752_160
S25 = 766_954
TAPE = NL56_TAPE[:S20 + 1] + repeat("风", LIMIT - S20 - 1)
TAPE_SHA = sha256(TAPE.encode()).hexdigest()
PREFIX = "nl57_wind_mechanism_relay_"
ROOT = Path(__file__).resolve().parents[1] / "tests"
EXPECTED_TAIL = [
    (S21, 50, 51),
    (S22, 51, 52),
    (S23, 52, 53),
    (S24, 53, 54),
    (S25, 53, 55),
]


def arm_metrics(pool, run_id: str, start: int):
    seals, products = seal_rows(pool, run_id, start)
    chain = edge_chain(seals)
    row = dict(
        run_id=run_id,
        start_tick=start,
        birth_count=len(chain),
        chain="|".join(f"{tick}:{parent}>{child}"
                       for tick, parent, child in chain),
        coverage_sequence="|".join(str(item["coverage"]) for item in seals),
        retained_sequence="|".join(
            str(item["retained_offaddress_writes"]) for item in seals),
        end_nodes=len(pool.nodes),
        end_live=sum(node.live for node in pool.nodes.values()),
    )
    return row, seals, products


def direct_links(products_by_edge: dict[tuple[int, int, int], list[dict]],
                 pool) -> list[dict]:
    result = []
    edges = sorted(products_by_edge)
    for left in edges:
        left_rows = products_by_edge[left]
        for right in edges:
            if right[1] != left[2]:
                continue
            for target in products_by_edge[right]:
                if target["source"] is None:
                    continue
                for source in left_rows:
                    if (source["address"] != target["source"]
                            or source["new_value"] != target["source_value"]):
                        continue
                    if _changed_writes(
                        pool, source["uid"], source["address"],
                        source["tick"], target["source_tick"],
                    ):
                        continue
                    result.append(dict(
                        from_edge=left,
                        to_edge=right,
                        source_uid=source["uid"],
                        source_address=source["address"],
                        source_tick=source["tick"],
                        source_value=source["new_value"],
                        target_uid=target["uid"],
                        target_address=target["address"],
                        target_tick=target["tick"],
                    ))
    return result


def init_worker(states):
    global STATES
    STATES = states


def run_arm(job):
    run_id, start, edits = job
    state = deepcopy(STATES[start])
    nodes = {row[0]: row for row in state["nodes"]}
    for uid, address, value in edits:
        nodes[uid][3][address] = value
    pool = restore_state(state, TAPE)
    for tick in range(start + 1, LIMIT):
        pool.step(tick)
    return arm_metrics(pool, run_id, start)


def products_for_edges(products: list[dict], edges) -> dict:
    return {edge: product_edge(products, *edge) for edge in edges}


def main() -> None:
    pool = DriftProbe(TAPE)
    snapshots = {}
    for tick in range(LIMIT):
        pool.step(tick)
        if tick in (S20, S21, S23):
            snapshots[tick] = snapshot_state(pool)
    assert set(snapshots) == {S20, S21, S23}

    natural, natural_seals, natural_products = arm_metrics(
        pool, "natural_full_replay", 0)
    assert edge_chain(natural_seals)[-5:] == EXPECTED_TAIL, edge_chain(natural_seals)
    edges = [(S20, 49, 50), (S21, 50, 51), (S22, 51, 52),
             (S23, 52, 53), (S24, 53, 54), (S25, 53, 55)]
    products = products_for_edges(natural_products, edges)
    assert [len(products[edge]) for edge in edges] == [13, 7, 0, 1, 0, 0]

    p20 = products[edges[0]]
    p21 = products[edges[1]]
    p23 = products[edges[3]]
    jobs = []
    arm_meta = {}
    for label, tick, rows in (("p20", S20, p20), ("p21", S21, p21),
                              ("p23", S23, p23)):
        kinds = ("content", "program", "all", "restore")
        seen = set()
        for kind in kinds:
            if kind == "content":
                selected = [row for row in rows if row["address"] < 48]
            elif kind == "program":
                selected = [row for row in rows if row["address"] >= 48]
            elif kind == "all":
                selected = rows
            else:
                selected = []
            run_id = f"{label}_{kind}_old" if selected else f"{label}_restore"
            if run_id in seen:
                continue
            seen.add(run_id)
            edits = [(row["uid"], row["address"], old_or_zero(row))
                     for row in selected]
            jobs.append((run_id, tick, tuple(edits)))
            arm_meta[run_id] = dict(
                run_id=run_id,
                tick=tick,
                uid=max((row["uid"] for row in rows), default=0),
                kind=("snapshot_counterfactual" if edits
                      else "snapshot_noop_restore"),
                changed_cells=len(edits),
                addresses="|".join(str(edit[1]) for edit in edits),
                values="|".join(str(edit[2]) for edit in edits),
                note=(f"{label} {kind}"
                      + ("; restored to pre-write value" if edits
                         else "; no-edit snapshot restore")),
            )
    with ProcessPoolExecutor(max_workers=8, initializer=init_worker,
                             initargs=(snapshots,)) as executor:
        results = list(executor.map(run_arm, jobs))
    by_run = {row["run_id"]: (row, seals, prods)
              for row, seals, prods in results}

    assert edge_chain(by_run["p20_restore"][1]) == EXPECTED_TAIL
    assert edge_chain(by_run["p21_restore"][1]) == EXPECTED_TAIL[1:]
    assert edge_chain(by_run["p23_restore"][1]) == EXPECTED_TAIL[3:]
    natural_links = direct_links(products, pool)

    restore_checks = []
    for name, tick, uid in (("p20_restore", S20, 50),
                            ("p21_restore", S21, 51),
                            ("p23_restore", S23, 53)):
        restore_checks.append(dict(
            run_id="natural_full_replay",
            tick=tick,
            uid=uid,
            snapshot_sha=state_sha(snapshots[tick]),
            replay_chain=by_run[name][0]["chain"],
            same=int(edge_chain(by_run[name][1])
                     == [row for row in EXPECTED_TAIL if row[0] > tick]),
        ))

    outcome = {
        "experiment": "NL57 wind continuation after the NL56 UID50 organization",
        "machine_modified": False,
        "scope": (
            "NL55 prefix through P19, fixed 庚 to UID50, then fixed 风. U1, "
            "ISA, TTL, capacity, gate and lease are frozen. Snapshot arms are "
            "diagnostic counterfactuals."
        ),
        "tape": {
            "length": len(TAPE),
            "sha": TAPE_SHA,
            "segments": [
                (0, S20, "NL55 prefix + 庚 through UID50 birth"),
                (S20 + 1, LIMIT - 1, "风"),
            ],
        },
        "snapshot_sha": {str(tick): state_sha(state)
                         for tick, state in snapshots.items()},
        "natural": natural,
        "products": {
            f"{edge[0]}:{edge[1]}>{edge[2]}": rows
            for edge, rows in products.items()
        },
        "direct_links": natural_links,
        "interventions": list(arm_meta.values()),
        "snapshot_restore_checks": restore_checks,
        "arms": {
            name: {
                **by_run[name][0],
                "tail": edge_chain(by_run[name][1]),
                "products": len(by_run[name][2]),
            } for name in by_run if name != "natural_full_replay"
        },
        "verdict": {
            "p20_new_organization": 1,
            "p20_coverage": 35,
            "p20_products": len(p20),
            "p20_required_for_p21": 1,
            "p21_new_organization": 1,
            "p21_coverage": 33,
            "p21_products": len(p21),
            "p21_products_required_for_downstream": 1,
            "p23_product_causally_required": 0,
            "direct_material_link_count": len(natural_links),
            "finite_two_level_mechanism_substrate": 1,
            "stage9b_continuing_recursive_accumulation_complete": 0,
            "stage10_open_evolution": 0,
            "reason": (
                "P20 content or program restoration removes the entire 风 "
                "birth chain. P21 content or program restoration leaves only "
                "one seal instead of the natural four seals after UID51. "
                "Thus P20 is a causal substrate for the new UID51 "
                "organization, and P21 is a causal substrate for the later "
                "production. However, no P20/P21 product survives as a "
                "version-preserving read into a child write, and restoring "
                "the UID53 single-cell product leaves the same two seals. "
                "This is a finite two-level causal substrate, not continuing "
                "recursive material accumulation."
            ),
        },
        "evidence_boundary": [
            "风 was selected from a fixed 18-character panel after UID50; the result is historical, not universal.",
            "The natural arm is a full replay from tick zero with a blank 44-cell program.",
            "Snapshot arms are diagnostic edits, not natural histories.",
            "Causal necessity is not direct material inheritance; the direct-link count is zero.",
            "The chain ends at UID55 with no live node; stage9b and stage10 remain open.",
        ],
    }
    (ROOT / f"{PREFIX}outcome.json").write_text(
        json.dumps(outcome, ensure_ascii=False, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    table_rows = {
        "seals": natural_seals,
        "products": natural_products,
        "interventions": list(arm_meta.values()),
        "snapshot_restore": restore_checks,
    }
    tables = {
        name: dict(columns=list(rows[0]), rows=rows)
        for name, rows in table_rows.items() if rows
    }
    tables["direct_links"] = dict(
        columns=["run_id", "tick", "uid", "from_edge", "to_edge",
                 "source_uid", "source_address", "source_tick",
                 "source_value", "target_uid", "target_address", "target_tick"],
        rows=natural_links,
    )
    write_bundle(ROOT, dict(runs=[natural] + [
        by_run[name][0] for name in by_run if name != "natural_full_replay"
    ], tables=tables), prefix=PREFIX)

    print(json.dumps({
        "tape_sha": TAPE_SHA,
        "snapshot_sha": {
            str(tick): state_sha(state) for tick, state in snapshots.items()
        },
        "natural": natural,
        "products": {
            f"{edge[0]}:{edge[1]}>{edge[2]}": {
                "count": len(rows),
                "content": sum(row["address"] < 48 for row in rows),
                "program": sum(row["address"] >= 48 for row in rows),
                "addresses": "|".join(str(row["address"]) for row in rows),
            } for edge, rows in products.items()
        },
        "direct_links": natural_links,
        "arms": outcome["arms"],
        "verdict": outcome["verdict"],
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
