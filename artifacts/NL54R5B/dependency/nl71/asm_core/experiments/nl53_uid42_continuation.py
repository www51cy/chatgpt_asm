"""NL53: break the UID42 terminal with a fixed, causally tested continuation.

NL52 ended at UID42.  This experiment keeps the same frozen U1 physics and
adds a fixed continuation tape:

    NL52 prefix through UID42
    -> ``乙`` to the UID43 birth
    -> ``二`` to the UID45 birth and horizon

The new chain is UID42 -> 43 -> 44 -> 45.  P13 (UID41 -> 42) is no longer a
terminal product: restoring its content or program now removes the whole
continuation.  P14 and P15 are path-changing controls rather than existential
necessities.  The direct material links P13 -> P14 -> P15 are recorded
separately from causal necessity.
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
from asm_core.experiments.nl52_stage9_product_relay import (
    EXPECTED_CHAIN as NL52_CHAIN,
    TAPE as NL52_TAPE,
)
from asm_core.experiments.uid5_han_joint_program_drift import DriftProbe
from asm_core.tests.reproduce_d12 import repeat

PREFIX = "nl53_uid42_continuation_"
ROOT = Path(__file__).resolve().parents[1] / "tests"

S42 = 620_112
S43 = 636_499
S44 = 647_382
S45 = 654_439
LIMIT = 1_100_000

TAPE_SHA = "777dfffa79812b71d419925c114fb75c33447bc8a561dc178e8cb218ec3e40e3"
EXPECTED_CHAIN = NL52_CHAIN + (
    (S43, 42, 43),
    (S44, 43, 44),
    (S45, 44, 45),
)

PRODUCT_SPECS = (
    ("P13", S42, 41, 42, 90),
    ("P14", S43, 42, 43, 6),
    ("P15", S44, 43, 44, 1),
    ("P16", S45, 44, 45, 5),
)

USAGE_SPECS = (
    ("P13", 42, S42, S43),
    ("P14", 43, S43, S44),
    ("P15", 44, S44, S45),
    ("P16", 45, S45, LIMIT),
)

ARM_SPECS = (
    ("P13", S42, 42),
    ("P14", S43, 43),
    ("P15", S44, 44),
)


def build_tape() -> str:
    tape = (
        NL52_TAPE[:S42 + 1]
        + repeat("乙", S43 - S42)
        + repeat("二", LIMIT - S43 - 1)
    )
    assert len(tape) == LIMIT
    assert sha256(tape.encode()).hexdigest() == TAPE_SHA
    return tape


TAPE = build_tape()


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


def arm_record(row: dict) -> dict:
    return dict(
        chain=row["chain"],
        birth_count=row["birth_count"],
        coverage_sequence=row["coverage_sequence"],
        end_nodes=row["end_nodes"],
        end_live=row["end_live"],
    )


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


def _init_worker(states):
    global STATES
    STATES = states


def direct_links(products: dict[str, list[dict]]) -> list[dict]:
    result = []
    edges = ("P13", "P14", "P15", "P16")
    for left, right in zip(edges, edges[1:]):
        sources = {row["address"] for row in products[left]
                   if row["address"] < 48}
        for row in products[right]:
            if row["source"] in sources:
                result.append(dict(
                    run_id="natural_full_replay",
                    tick=row["tick"],
                    uid=row["uid"],
                    from_label=left,
                    to_label=right,
                    source_address=row["source"],
                    target_address=row["address"],
                    source_tick=row["source_tick"],
                    source_value=row["source_value"],
                    new_value=row["new_value"],
                ))
    return result


def main() -> None:
    pool = DriftProbe(TAPE)
    snapshots = {}
    ticks = {S42, S43, S44}
    for tick in range(LIMIT):
        pool.step(tick)
        if tick in ticks:
            snapshots[tick] = json.loads(json.dumps(snapshot_state(pool)))

    natural, natural_seals, natural_products = metrics(pool, "natural_full_replay", 0)
    assert tuple(edge_chain(natural_seals)) == EXPECTED_CHAIN
    assert natural["end_nodes"] == 0
    assert natural["end_live"] == 0
    assert [row["tick"] for row in natural_seals[-3:]] == [S43, S44, S45]

    products = {}
    for label, tick, parent, child, expected in PRODUCT_SPECS:
        rows = product_edge(natural_products, tick, parent, child)
        assert len(rows) == expected, (label, len(rows), expected)
        products[label] = rows

    links = direct_links(products)
    assert sum(row["from_label"] == "P13" for row in links) == 5
    assert sum(row["from_label"] == "P14" for row in links) == 1
    assert sum(row["from_label"] == "P15" for row in links) == 0

    usage_rows, usage_summary = [], []
    for label, reader, after, before in USAGE_SPECS:
        summary, rows = trace_usage(
            pool, "natural_full_replay", reader, after, before,
            products[label], label,
        )
        usage_summary.append(summary)
        usage_rows.extend(rows)
    assert next(row for row in usage_summary if row["phase"] == "P13")[
        "content_read_rows"
    ] > 0

    jobs = []
    arm_meta = {}
    for label, tick, uid in ARM_SPECS:
        content = [row for row in products[label] if row["address"] < 48]
        program = [row for row in products[label] if row["address"] >= 48]

        def add(run_id, edits, note):
            edits = tuple(edits)
            jobs.append((run_id, tick, edits))
            arm_meta[run_id] = dict(
                run_id=run_id,
                tick=tick,
                uid=uid,
                kind=("snapshot_counterfactual" if edits
                      else "snapshot_noop_restore"),
                changed_cells=len(edits),
                addresses="|".join(str(edit[1]) for edit in edits),
                values="|".join(str(edit[2]) for edit in edits),
                note=note,
            )

        add(f"{label.lower()}_content_old", (
            (uid, row["address"], old_or_zero(row)) for row in content
        ), "Restore the content product to its pre-write value.")
        add(f"{label.lower()}_program_old", (
            (uid, row["address"], old_or_zero(row)) for row in program
        ), "Restore the program product to its pre-write value.")
        add(f"{label.lower()}_all_old", (
            (uid, row["address"], old_or_zero(row)) for row in products[label]
        ), "Restore every product cell for this edge.")
        add(f"{label.lower()}_restore", (),
            "No-edit snapshot restore; must reproduce the natural continuation.")

    with ProcessPoolExecutor(max_workers=12, initializer=_init_worker,
                             initargs=(snapshots,)) as executor:
        results = list(executor.map(_run_arm, jobs))
    by_run = {row["run_id"]: (row, seals, prods)
              for row, seals, prods in results}

    def arm_chain(name):
        return edge_chain(by_run[name][1])

    natural_after = {
        label: [row for row in EXPECTED_CHAIN if row[0] > tick]
        for label, tick, _, _, _ in PRODUCT_SPECS
    }
    assert arm_chain("p13_content_old") == []
    assert arm_chain("p13_program_old") == []
    assert arm_chain("p13_all_old") == []
    assert arm_chain("p13_restore") == natural_after["P13"]
    assert arm_chain("p14_content_old") == [
        (650_209, 43, 44), (651_037, 43, 45),
    ]
    assert arm_chain("p14_program_old") == natural_after["P14"]
    assert arm_chain("p14_restore") == natural_after["P14"]
    assert arm_chain("p15_content_old") == [
        (654_734, 44, 45), (660_487, 45, 46), (671_868, 46, 47),
    ]
    assert arm_chain("p15_program_old") == natural_after["P15"]
    assert arm_chain("p15_restore") == natural_after["P15"]

    restore_checks = []
    for label, tick, uid in ARM_SPECS:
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
        content = [row for row in products[label] if row["address"] < 48]
        program = [row for row in products[label] if row["address"] >= 48]
        summary = next(row for row in usage_summary if row["phase"] == label)
        if label == "P13":
            classification = "necessary_product_both_channels"
            primary = ("content_old", len(arm_chain("p13_content_old")))
            secondary = ("program_old", len(arm_chain("p13_program_old")))
        elif label in ("P14", "P15"):
            classification = "path_changing_control"
            primary = (f"{label.lower()}_content_old",
                       len(arm_chain(f"{label.lower()}_content_old")))
            secondary = (f"{label.lower()}_program_old",
                         len(arm_chain(f"{label.lower()}_program_old")))
        else:
            classification = "terminal_product_without_successor"
            primary = ("none", 0)
            secondary = ("none", 0)
        relay_rows.append(dict(
            run_id="natural_full_replay",
            tick=tick,
            uid=child,
            label=label,
            parent=parent,
            child=child,
            products=len(products[label]),
            content_cells=len(content),
            program_cells=len(program),
            reader=summary["reader"],
            content_read_rows=summary["content_read_rows"],
            instruction_fetch_rows=summary["instruction_fetch_rows"],
            first_content_read_tick=summary["first_content_read_tick"] or 0,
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
        experiment="NL53 causal continuation beyond the UID42 terminal",
        machine_modified=False,
        scope=(
            "The NL52 fixed tape is extended with a fixed ``乙`` segment to "
            "UID43 and a fixed ``二`` segment to UID45. U1, ISA, TTL, capacity, "
            "gate and lease are frozen. Counterfactual arms are diagnostic."
        ),
        tape=dict(
            length=len(TAPE),
            sha=sha256(TAPE.encode()).hexdigest(),
            segments=[
                (0, S42, "NL52 prefix through UID42 birth"),
                (S42 + 1, S43, "乙"),
                (S43 + 1, LIMIT - 1, "二"),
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
        arms={name: arm_record(by_run[name][0]) for name in by_run
              if name != "natural_full_replay"},
        verdict=dict(
            uid42_terminal_broken=1,
            natural_chain_extended_to_uid45=1,
            new_necessary_relay_count=1,
            new_necessary_relays=["P13"],
            p13_content_and_program_each_required=1,
            p14_path_changing=1,
            p15_path_changing=1,
            direct_material_chain="P13->P14->P15",
            direct_material_link_count=len(links),
            continuation_stage9a=1,
            stage9b_material_recursion_complete=0,
            stage10_open_evolution=0,
            reason=(
                "The fixed 乙→二 continuation breaks the UID42 terminal and "
                "extends the natural chain to UID45. P13 is now a necessary "
                "product: restoring its content cells or its program cells "
                "removes the entire continuation. P13→P14 has five direct "
                "source writes and P14→P15 has one, so the material chain is "
                "directly observed for two steps. P14 and P15 are path-changing "
                "controls, not existential necessities. The chain still ends "
                "at UID45 and does not close full material recursion."
            ),
        ),
        evidence_boundary=[
            "The continuation characters 乙 and 二 were selected from a fixed 32-character panel; this is historical, not universal.",
            "P13's necessity is established under this chosen continuation, not for all continuations.",
            "P14 and P15 can produce different seals after restoration; they are not counted as necessary relays.",
            "P13→P14 and P14→P15 are direct source links; P12→P13 is not established as a direct source link.",
            "Counterfactual arms edit full-state snapshots; they are diagnostic interventions, not natural histories.",
            "The chain reaches UID45 but not open-ended continuation; stage9b and stage10 remain open.",
        ],
    )

    tables = {
        "seals": natural_seals,
        "products": natural_products,
        "product_reads": usage_rows,
        "relays": relay_rows,
        "material_links": links,
        "interventions": list(arm_meta.values()),
        "snapshot_restore": restore_checks,
    }
    write_bundle(
        ROOT,
        dict(runs=run_rows, tables={
            name: dict(columns=list(rows[0]), rows=rows)
            for name, rows in tables.items() if rows
        }),
        prefix=PREFIX,
    )
    (ROOT / f"{PREFIX}outcome.json").write_text(
        json.dumps(outcome, ensure_ascii=False, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    print(json.dumps({
        "tape_sha": outcome["tape"]["sha"],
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
