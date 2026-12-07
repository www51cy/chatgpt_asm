"""NL55: extend the UID45 terminal with a fixed 丁 continuation.

NL53 ended at UID45 because the following ``二`` input produced no further
seal.  NL55 keeps the NL53 prefix through UID45 and replaces the suffix with a
fixed ``丁`` segment.  The new natural chain is:

    654439  44 -> 45   P16 (terminal in NL53)
    657686  44 -> 46   P17
    677089  45 -> 47   P18
    706591  47 -> 49   P19
    722683  49 -> 50   P20

The hard question is not merely a higher birth count.  P16, P17 and P19 are
tested separately against full-state snapshots.  The direct material link
P16 -> P17 is recorded separately from causal necessity.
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
    edge_chain, old_or_zero, product_edge, trace_usage,
)
from asm_core.experiments.nl53_uid42_continuation import (
    EXPECTED_CHAIN as NL53_CHAIN,
    TAPE as NL53_TAPE,
)
from asm_core.experiments.uid5_han_joint_program_drift import DriftProbe
from asm_core.tests.reproduce_d12 import repeat

PREFIX = "nl55_uid45_continuation_"
ROOT = Path(__file__).resolve().parents[1] / "tests"

S45 = 654_439
S17 = 657_686
S18 = 677_089
S19 = 706_591
S20 = 722_683
LIMIT = 1_100_000

EXPECTED_CHAIN = NL53_CHAIN + (
    (S17, 44, 46),
    (S18, 45, 47),
    (S19, 47, 49),
    (S20, 49, 50),
)

PRODUCT_SPECS = (
    ("P16", S45, 44, 45, 5),
    ("P17", S17, 44, 46, 9),
    ("P18", S18, 45, 47, 0),
    ("P19", S19, 47, 49, 9),
    ("P20", S20, 49, 50, 1),
)

USAGE_SPECS = (
    ("P16", 45, S45, S17),
    ("P17", 46, S17, S18),
    ("P18", 47, S18, S19),
    ("P19", 49, S19, S20),
    ("P20", 50, S20, LIMIT),
)

ARM_SPECS = (
    ("P16", S45, 45, "content"),
    ("P17", S17, 46, "content"),
    ("P19", S19, 49, "all"),
)

MATERIAL_LINK_COLUMNS = (
    "run_id", "tick", "uid", "from_label", "to_label",
    "source_address", "target_address", "source_tick", "source_value",
    "new_value", "source_uid", "source_parent", "target_parent",
    "version_survives",
)


def build_tape() -> str:
    tape = (
        NL53_TAPE[:S45 + 1]
        + repeat("丁", LIMIT - S45 - 1)
    )
    assert len(tape) == LIMIT
    return tape


TAPE = build_tape()
TAPE_SHA = sha256(TAPE.encode()).hexdigest()


def chain_text(seals: list[dict]) -> str:
    return "|".join(f"{row['tick']}:{row['parent']}>{row['child']}"
                    for row in seals)


def metrics(pool, run_id: str, start: int):
    seals, products = seal_rows(pool, run_id, start)
    chain = edge_chain(seals)
    row = dict(
        run_id=run_id,
        kind="natural_full_replay" if start == 0 else "snapshot_counterfactual",
        start_tick=start,
        observed_through=LIMIT - 1,
        tape_sha=pool.input_tape_sha256,
        birth_count=len(chain),
        chain=chain_text(seals),
        coverage_sequence="|".join(str(item["coverage"]) for item in seals),
        end_nodes=len(pool.nodes),
        end_live=sum(node.live for node in pool.nodes.values()),
        event_sha=sha256(json.dumps(chain).encode()).hexdigest(),
    )
    return row, seals, products


def _init_worker(states):
    global STATES
    STATES = states


def _run_arm(job):
    run_id, tick, edits = job
    state = deepcopy(STATES[tick])
    nodes = {row[0]: row for row in state["nodes"]}
    for uid, address, value in edits:
        nodes[uid][3][address] = value
    pool = restore_state(state, TAPE)
    for step_tick in range(tick + 1, LIMIT):
        pool.step(step_tick)
    row, seals, products = metrics(pool, run_id, tick)
    return row, seals, products


def _changed_writes(pool, uid: int, address: int,
                    after: int, through: int) -> list[tuple[str, int, int, int]]:
    writes = []
    for row in pool.selfwrites_all:
        if (row.get("writer") == uid and row.get("ptr") == address
                and row.get("changed") and after < row["tick"] <= through):
            writes.append(("self", row["tick"], row["old"], row["new"]))
    for row in pool.generic_writes:
        if (row.get("uid") == uid and row.get("address") == address
                and row.get("old") != row.get("new")
                and after < row["tick"] <= through):
            writes.append(("gate", row["tick"], row["old"], row["new"]))
    for row in pool.copy_writes:
        if (row.get("recipient") == uid and row.get("address") == address
                and row.get("old_value") != row.get("write_value")
                and after < row["tick"] <= through):
            writes.append(("copy_in", row["tick"],
                           row["old_value"], row["write_value"]))
    return writes


def direct_links(products: dict[str, list[dict]], pool) -> list[dict]:
    result = []
    labels = ("P16", "P17", "P18", "P19", "P20")
    for left, right in zip(labels, labels[1:]):
        for row in products[right]:
            candidates = [
                source for source in products[left]
                if source["child"] == row["parent"]
                and source["address"] == row["source"]
                and source["new_value"] == row["source_value"]
                and not _changed_writes(
                    pool, source["uid"], source["address"],
                    source["tick"], row["source_tick"],
                )
            ]
            for source in candidates:
                result.append(dict(
                    run_id="natural_full_replay",
                    tick=row["tick"],
                    uid=row["uid"],
                    from_label=left,
                    to_label=right,
                    source_address=source["address"],
                    target_address=row["address"],
                    source_tick=row["source_tick"],
                    source_value=row["source_value"],
                    new_value=row["new_value"],
                    source_uid=source["uid"],
                    source_parent=source["parent"],
                    target_parent=row["parent"],
                    version_survives=1,
                ))
    return result


def main() -> None:
    pool = DriftProbe(TAPE)
    snapshots = {}
    ticks = {S45, S17, S19}
    for tick in range(LIMIT):
        pool.step(tick)
        if tick in ticks:
            snapshots[tick] = json.loads(json.dumps(snapshot_state(pool)))

    natural, natural_seals, natural_products = metrics(
        pool, "natural_full_replay", 0)
    assert tuple(edge_chain(natural_seals)) == EXPECTED_CHAIN
    assert natural["end_nodes"] == 0
    assert natural["end_live"] == 0
    assert [row["tick"] for row in natural_seals[-5:]] == [S45, S17, S18, S19, S20]

    products = {}
    for label, tick, parent, child, expected in PRODUCT_SPECS:
        rows = product_edge(natural_products, tick, parent, child)
        assert len(rows) == expected, (label, len(rows), expected)
        products[label] = rows

    links = direct_links(products, pool)
    assert sum(row["from_label"] == "P16" for row in links) == 0
    assert sum(row["from_label"] == "P17" for row in links) == 0
    assert sum(row["from_label"] == "P18" for row in links) == 0
    assert sum(row["from_label"] == "P19" for row in links) == 0

    usage_rows, usage_summary = [], []
    for label, reader, after, before in USAGE_SPECS:
        summary, rows = trace_usage(
            pool, "natural_full_replay", reader, after, before,
            products[label], label,
        )
        usage_summary.append(summary)
        usage_rows.extend(rows)

    jobs = []
    arm_meta = {}
    for label, tick, uid, _ in ARM_SPECS:
        rows = products[label]
        for arm_kind in ("content", "program", "all", "restore"):
            if arm_kind == "content":
                selected = [row for row in rows if row["address"] < 48]
            elif arm_kind == "program":
                selected = [row for row in rows if row["address"] >= 48]
            elif arm_kind == "all":
                selected = rows
            else:
                selected = []
            run_id = (f"{label.lower()}_restore" if arm_kind == "restore"
                      else f"{label.lower()}_{arm_kind}_old")
            edits = [(uid, row["address"], old_or_zero(row)) for row in selected]
            jobs.append((run_id, tick, tuple(edits)))
            arm_meta[run_id] = dict(
                run_id=run_id,
                tick=tick,
                uid=uid,
                kind=("snapshot_counterfactual" if edits
                      else "snapshot_noop_restore"),
                changed_cells=len(edits),
                addresses="|".join(str(edit[1]) for edit in edits),
                values="|".join(str(edit[2]) for edit in edits),
                note=(f"{label} {arm_kind}"
                      + ("; restored to pre-write value" if edits
                         else "; no-edit snapshot restore")),
            )

    with ProcessPoolExecutor(max_workers=12, initializer=_init_worker,
                             initargs=(snapshots,)) as executor:
        results = list(executor.map(_run_arm, jobs))
    by_run = {row["run_id"]: (row, seals, prods)
              for row, seals, prods in results}

    natural_after = {
        label: [row for row in EXPECTED_CHAIN if row[0] > tick]
        for label, tick, _, _, _ in PRODUCT_SPECS
    }
    assert edge_chain(by_run["p16_content_old"][1]) == [
        (S17, 44, 46),
    ]
    assert edge_chain(by_run["p16_restore"][1]) == natural_after["P16"]
    assert edge_chain(by_run["p17_content_old"][1]) == [
        (S18, 45, 47),
    ]
    assert edge_chain(by_run["p17_restore"][1]) == natural_after["P17"]
    assert edge_chain(by_run["p19_content_old"][1]) == []
    assert edge_chain(by_run["p19_program_old"][1]) == natural_after["P19"]
    assert edge_chain(by_run["p19_all_old"][1]) == []
    assert edge_chain(by_run["p19_restore"][1]) == natural_after["P19"]

    restore_checks = []
    for label, tick, uid, _ in ARM_SPECS:
        run_id = f"{label.lower()}_restore"
        assert edge_chain(by_run[run_id][1]) == natural_after[label]
        restore_checks.append(dict(
            run_id=run_id,
            tick=tick,
            uid=uid,
            snapshot_sha=state_sha(snapshots[tick]),
            replay_chain=chain_text(by_run[run_id][1]),
            same=1,
        ))

    relay_rows = []
    for label, tick, parent, child, _ in PRODUCT_SPECS:
        rows = products[label]
        usage = next(row for row in usage_summary if row["phase"] == label)
        if label in ("P16", "P17", "P19"):
            if label == "P19":
                primary = ("p19_content_old", len(by_run["p19_content_old"][1]))
                secondary = ("p19_program_old", len(by_run["p19_program_old"][1]))
            else:
                primary = (f"{label.lower()}_content_old",
                           len(by_run[f"{label.lower()}_content_old"][1]))
                secondary = (f"{label.lower()}_program_old",
                             len(by_run[f"{label.lower()}_program_old"][1]))
            classification = "necessary_product"
        elif label == "P20":
            primary = ("none", 0)
            secondary = ("none", 0)
            classification = "terminal_product_without_successor"
        else:
            primary = ("none", 0)
            secondary = ("none", 0)
            classification = "productless_bridge"
        relay_rows.append(dict(
            run_id="natural_full_replay",
            tick=tick,
            uid=child,
            label=label,
            parent=parent,
            child=child,
            products=len(rows),
            content_cells=sum(row["address"] < 48 for row in rows),
            program_cells=sum(row["address"] >= 48 for row in rows),
            reader=usage["reader"],
            content_read_rows=usage["content_read_rows"],
            instruction_fetch_rows=usage["instruction_fetch_rows"],
            first_content_read_tick=usage["first_content_read_tick"] or 0,
            primary_restore_name=primary[0],
            primary_restore_birth_count=primary[1],
            secondary_restore_name=secondary[0],
            secondary_restore_birth_count=secondary[1],
            downstream_natural_count=len(natural_after[label]),
            direct_material_links=sum(row["from_label"] == label for row in links),
            classification=classification,
        ))

    run_rows = [natural] + [
        by_run[name][0] for name in by_run if name != "natural_full_replay"
    ]
    outcome = dict(
        experiment="NL55 fixed 丁 continuation beyond UID45",
        machine_modified=False,
        scope=(
            "NL53 tape prefix through UID45 plus a fixed 丁 suffix. U1, ISA, "
            "TTL, capacity, gate and lease are frozen. Counterfactual arms are "
            "diagnostic."
        ),
        tape=dict(
            length=len(TAPE),
            sha=TAPE_SHA,
            segments=[
                (0, S45, "NL53 prefix through UID45 birth"),
                (S45 + 1, LIMIT - 1, "丁"),
            ],
        ),
        natural_full_replay=natural,
        terminal=dict(
            last_birth=natural_seals[-1]["tick"],
            last_uid=natural_seals[-1]["child"],
            end_nodes=natural["end_nodes"],
            end_live=natural["end_live"],
            observed_through=LIMIT - 1,
        ),
        seal_chain=natural_seals,
        product_chain=natural_products,
        product_usage=usage_summary,
        product_reads=usage_rows,
        relays=relay_rows,
        material_links=links,
        snapshot_restore_checks=restore_checks,
        interventions=list(arm_meta.values()),
        arms={name: dict(
            chain=row["chain"],
            birth_count=row["birth_count"],
            coverage_sequence=row["coverage_sequence"],
            end_nodes=row["end_nodes"],
            end_live=row["end_live"],
        ) for name, (row, _, _) in by_run.items() if name != "natural_full_replay"},
        verdict=dict(
            uid45_terminal_broken=1,
            natural_chain_extended_to_uid50=1,
            births_after_uid45=4,
            new_necessary_relays=["P16", "P17", "P19"],
            p16_content_required=1,
            p17_content_required=1,
            p19_content_required=1,
            p19_program_not_required=1,
            direct_material_chain="none",
            direct_material_link_count=len(links),
            p16_to_p17_direct_links=0,
            p17_to_p18_direct_links=0,
            p18_to_p19_direct_links=0,
            p19_to_p20_direct_links=0,
            continuation_stage9a=1,
            stage9b_material_recursion_complete=0,
            stage10_open_evolution=0,
            reason=(
                "A fixed 丁 suffix breaks the UID45 terminal and produces four "
                "new natural seals through UID50. Restoring P16's five content "
                "cells leaves only UID44->46; restoring P17's nine content cells "
                "leaves only UID45->47; restoring P19's three content cells "
                "removes UID49->50. There are no valid direct material links: "
                "P16 products live in UID45 while P17's parent is UID44, and "
                "the remaining candidates do not preserve a product version "
                "in the next edge's parent. Full material recursion is not closed."
            ),
        ),
        evidence_boundary=[
            "丁 was selected from a fixed 32-character panel; this is historical, not universal.",
            "The natural chain is a full replay from tick zero, but the suffix character is selected in advance of causal arms.",
            "P16, P17 and P19 necessity is established under this chosen 丁 continuation, not for all continuations.",
            "P18 has no retained product cells; it is a productless bridge, not a material relay.",
            "Address equality alone is not a material link: the source must live in the next edge's parent and its version must survive to the read. No adjacent pair satisfies this.",
            "The chain ends at UID50 with no live node; stage9b and stage10 remain open.",
        ],
    )

    table_rows = {
        "seals": natural_seals,
        "products": natural_products,
        "product_reads": usage_rows,
        "relays": relay_rows,
        "material_links": links,
        "interventions": list(arm_meta.values()),
        "snapshot_restore": restore_checks,
    }
    tables = {
        name: dict(columns=list(rows[0]), rows=rows)
        for name, rows in table_rows.items() if rows
    }
    tables["material_links"] = dict(
        columns=list(links[0]) if links else list(MATERIAL_LINK_COLUMNS),
        rows=links,
    )
    write_bundle(
        ROOT,
        dict(runs=run_rows, tables=tables),
        prefix=PREFIX,
    )
    (ROOT / f"{PREFIX}outcome.json").write_text(
        json.dumps(outcome, ensure_ascii=False, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    print(json.dumps({
        "tape_sha": TAPE_SHA,
        "natural_chain": natural["chain"],
        "terminal": outcome["terminal"],
        "relays": [(row["label"], row["classification"],
                    row["primary_restore_name"],
                    row["primary_restore_birth_count"])
                   for row in relay_rows],
        "material_links": len(links),
        "verdict": outcome["verdict"],
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
