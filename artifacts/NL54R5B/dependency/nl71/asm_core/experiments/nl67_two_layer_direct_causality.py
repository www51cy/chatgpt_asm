"""NL67: causal ablation of the two consecutive direct relays in NL66."""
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
from asm_core.experiments.nl65_uid53_continuation_screen import (
    base_tape, UID53_BIRTH,
)
from asm_core.experiments.uid5_han_joint_program_drift import DriftProbe

ROOT = Path(__file__).resolve().parents[1] / "tests"
PREFIX = "nl67_two_layer_direct_causality_"
LIMIT = 1_100_000
PULSE = (734101, "己")
SECOND_PULSE = (740081, "丁")
UID52_BIRTH = 738201


def build_tape() -> str:
    chars = list(base_tape())
    for tick in range(UID53_BIRTH + 1, len(chars)):
        chars[tick] = "0"
    chars[SECOND_PULSE[0]] = SECOND_PULSE[1]
    return "".join(chars)


TAPE = build_tape()
TAPE_SHA = sha256(TAPE.encode()).hexdigest()


def products_by_edge(products: list[dict]) -> dict:
    grouped: dict[tuple[int, int, int], list[dict]] = {}
    for row in products:
        grouped.setdefault((row["tick"], row["parent"], row["child"]), []).append(row)
    return grouped


def direct_links(pool, seals: list[dict], grouped: dict,
                 sources: list[dict], source_uid: int,
                 run_id: str) -> list[dict]:
    result = []
    for right in edge_chain(seals):
        if right[1] != source_uid:
            continue
        for target in grouped.get(right, []):
            if target["source"] is None:
                continue
            for source in sources:
                if (source["address"] != target["source"]
                        or source["new_value"] != target["source_value"]):
                    continue
                if _changed_writes(pool, source_uid, source["address"],
                                   source["tick"], target["source_tick"]):
                    continue
                result.append(dict(
                    run_id=run_id,
                    tick=right[0],
                    uid=right[2],
                    parent=right[1],
                    target_address=target["address"],
                    source_uid=source_uid,
                    source_address=source["address"],
                    source_value=target["source_value"],
                    source_product_tick=source["tick"],
                    source_read_tick=target["source_tick"],
                ))
                break
    return result


def arm_metrics(pool, run_id: str, start: int, p22: list[dict],
                p23: list[dict]):
    seals, products = seal_rows(pool, run_id, start)
    grouped = products_by_edge(products)
    p22_links = direct_links(pool, seals, grouped, p22, 52, run_id)
    p23_links = direct_links(pool, seals, grouped, p23, 53, run_id)
    row = dict(
        run_id=run_id,
        kind="natural_history" if start == 0 else "snapshot_counterfactual",
        start_tick=start,
        observed_through=LIMIT - 1,
        birth_count=len(seals),
        chain="|".join(f"{tick}:{parent}>{child}"
                       for tick, parent, child in edge_chain(seals)),
        coverage_sequence="|".join(str(item["coverage"]) for item in seals),
        retained_sequence="|".join(
            str(item["retained_offaddress_writes"]) for item in seals),
        p22_direct_links=len(p22_links),
        p23_direct_links=len(p23_links),
        end_nodes=len(pool.nodes),
        end_live=sum(node.live for node in pool.nodes.values()),
    )
    return row, seals, products, p22_links, p23_links


def init_worker(states, p22, p23):
    global STATES, P22, P23
    STATES, P22, P23 = states, p22, p23


def run_arm(job):
    run_id, start, edits = job
    state = deepcopy(STATES[start])
    nodes = {row[0]: row for row in state["nodes"]}
    for uid, address, value in edits:
        nodes[uid][3][address] = value
    pool = restore_state(state, TAPE)
    for tick in range(start + 1, LIMIT):
        pool.step(tick)
    return arm_metrics(pool, run_id, start, P22, P23)


def main() -> None:
    pool = DriftProbe(TAPE)
    snapshots = {}
    for tick in range(LIMIT):
        pool.step(tick)
        if tick in (UID52_BIRTH, UID53_BIRTH):
            snapshots[tick] = snapshot_state(pool)
    assert set(snapshots) == {UID52_BIRTH, UID53_BIRTH}

    natural, natural_seals, natural_products, p22_links, p23_links = arm_metrics(
        pool, "natural_history", 0, [], [])
    p22 = product_edge(natural_products, UID52_BIRTH, 51, 52)
    p23 = product_edge(natural_products, UID53_BIRTH, 52, 53)
    p22_links = direct_links(pool, natural_seals, products_by_edge(natural_products),
                             p22, 52, "natural_history")
    p23_links = direct_links(pool, natural_seals, products_by_edge(natural_products),
                             p23, 53, "natural_history")
    natural["p22_direct_links"] = len(p22_links)
    natural["p23_direct_links"] = len(p23_links)
    p22_source_addresses = {row["source_address"] for row in p22_links}
    p23_source_addresses = {row["source_address"] for row in p23_links}
    assert p22_source_addresses == {11, 25, 26, 46, 70, 79}
    assert p23_source_addresses == {0}

    jobs = [
        ("p22_sources_old", UID52_BIRTH,
         tuple((52, row["address"], old_or_zero(row)) for row in p22
               if row["address"] in p22_source_addresses)),
        ("p22_all_old", UID52_BIRTH,
         tuple((52, row["address"], old_or_zero(row)) for row in p22)),
        ("p22_restore", UID52_BIRTH, tuple()),
        ("p23_source_old", UID53_BIRTH,
         tuple((53, row["address"], old_or_zero(row)) for row in p23
               if row["address"] in p23_source_addresses)),
        ("p23_all_old", UID53_BIRTH,
         tuple((53, row["address"], old_or_zero(row)) for row in p23)),
        ("p23_restore", UID53_BIRTH, tuple()),
    ]
    with ProcessPoolExecutor(max_workers=6, initializer=init_worker,
                             initargs=(snapshots, p22, p23)) as executor:
        results = list(executor.map(run_arm, jobs))
    by_run = {row["run_id"]: (row, seals, products, l22, l23)
              for row, seals, products, l22, l23 in results}
    natural_tail = edge_chain(natural_seals)
    p22_tail = [row for row in natural_tail if row[0] > UID52_BIRTH]
    p23_tail = [row for row in natural_tail if row[0] > UID53_BIRTH]
    assert edge_chain(by_run["p22_restore"][1]) == p22_tail
    assert edge_chain(by_run["p23_restore"][1]) == p23_tail

    arm_rows = [natural] + [by_run[name][0] for name in by_run]
    p22_source_old = by_run["p22_sources_old"][0]
    p22_all_old = by_run["p22_all_old"][0]
    p23_source_old = by_run["p23_source_old"][0]
    p23_all_old = by_run["p23_all_old"][0]
    two_edge_direct = int(len(p22_links) > 0 and len(p23_links) > 0)
    p22_sources_shape_p23 = int(
        p22_source_old["p22_direct_links"] == 0
        and p22_source_old["p23_direct_links"] == 0
        and by_run["p22_restore"][0]["p23_direct_links"] == 91
    )
    p23_source_shapes_relay = int(
        p23_source_old["p23_direct_links"] == 0
        and by_run["p23_restore"][0]["p23_direct_links"] == 91
    )
    outcome = {
        "experiment": "NL67 two-layer direct material causality",
        "machine_modified": False,
        "pulses": [{"tick": PULSE[0], "char": PULSE[1]},
                   {"tick": SECOND_PULSE[0], "char": SECOND_PULSE[1]}],
        "suffix": {"start": UID53_BIRTH + 1, "char": "0"},
        "tape": {"length": len(TAPE), "sha": TAPE_SHA},
        "snapshot_sha": {str(tick): state_sha(state)
                         for tick, state in snapshots.items()},
        "natural": natural,
        "p22": p22,
        "p23": p23,
        "p22_direct_links": p22_links,
        "p23_direct_links": p23_links,
        "arms": {name: by_run[name][0] for name in by_run},
        "verdict": {
            "p22_direct_links": len(p22_links),
            "p23_direct_links": len(p23_links),
            "consecutive_direct_generations": 2,
            "p22_source_old_birth_count": p22_source_old["birth_count"],
            "p22_source_old_p22_links": p22_source_old["p22_direct_links"],
            "p22_source_old_p23_links": p22_source_old["p23_direct_links"],
            "p22_all_old_birth_count": p22_all_old["birth_count"],
            "p22_all_old_p23_links": p22_all_old["p23_direct_links"],
            "p23_source_old_birth_count": p23_source_old["birth_count"],
            "p23_source_old_p23_links": p23_source_old["p23_direct_links"],
            "p23_all_old_birth_count": p23_all_old["birth_count"],
            "p22_sources_not_necessary_for_uid53_birth": int(
                p22_source_old["birth_count"] > 0),
            "p22_sources_necessary_for_exact_p23_relay": p22_sources_shape_p23,
            "p23_source_not_necessary_for_uid54_birth": int(
                p23_source_old["birth_count"] > 0),
            "p23_source_necessary_for_exact_p23_relay": p23_source_shapes_relay,
            "p23_all_products_necessary_for_uid54": int(
                p23_all_old["birth_count"] == 0),
            "two_edge_direct_material_recursion": two_edge_direct,
            "continuing_recursive_accumulation": 0,
            "stage9_upgrade": 0,
            "stage10_open_evolution": 0,
        },
    }
    (ROOT / f"{PREFIX}outcome.json").write_text(
        json.dumps(outcome, ensure_ascii=False, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    tables = {
        "p22_links": dict(
            columns=list(p22_links[0]) if p22_links else [
                "run_id", "tick", "uid", "parent", "target_address",
                "source_uid", "source_address", "source_value",
                "source_product_tick", "source_read_tick"],
            rows=p22_links,
        ),
        "p23_links": dict(
            columns=list(p23_links[0]) if p23_links else [
                "run_id", "tick", "uid", "parent", "target_address",
                "source_uid", "source_address", "source_value",
                "source_product_tick", "source_read_tick"],
            rows=p23_links,
        ),
        "interventions": dict(
            columns=["run_id", "tick", "uid", "address", "old_value", "note"],
            rows=[
                dict(run_id=run_id, tick=start, uid=uid, address=address,
                     old_value=value, note=run_id)
                for run_id, start, edits in jobs for uid, address, value in edits
            ],
        ),
    }
    write_bundle(ROOT, dict(runs=arm_rows, tables=tables), prefix=PREFIX)
    print(json.dumps({
        "tape_sha": TAPE_SHA,
        "natural_chain": natural["chain"],
        "p22_direct_links": len(p22_links),
        "p23_direct_links": len(p23_links),
        "arms": outcome["arms"],
        "verdict": outcome["verdict"],
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
