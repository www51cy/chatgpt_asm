"""NL51: a finite, causal content-product relay in the frozen G2 history.

The machine is frozen.  One external tape is replayed from tick zero with a
blank 44-cell program.  The tape contains fixed segments selected by a
predeclared finite panel.  The experiment follows three content products:

* P3, made by UID16 and inherited by UID18;
* P6, made by UID24 and inherited by UID26;
* P7, made by UID27 and inherited by UID28.

The point is not another birth count.  It is to test whether a product is
expressed by the next generation and whether restoring the product's content
cells changes or removes that generation's production.  P4 and P5 are kept as
controls: they change the successor path without being necessary for the
existence of a seal.
"""
from __future__ import annotations

import json
import tarfile
from copy import deepcopy
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
from pathlib import Path

from asm_core.csv_export import write_bundle
from asm_core.experiments.nl15_full_state_panel_audit import (
    restore_state, snapshot_state, state_sha,
)
from asm_core.experiments.nl50_g2_two_stage_product_relay import (
    TAPE as NL50_TAPE, BIRTH16, seal_rows,
)
from asm_core.experiments.uid5_han_joint_program_drift import DriftProbe
from asm_core.tests.reproduce_d12 import repeat

PREFIX = "nl51_product_organization_relay_"
ROOT = Path(__file__).resolve().parents[1] / "tests"

S18 = 255_213
S21 = 310_213
S22 = 324_962
S23 = 353_010
S24 = 389_900
S26 = 398_727
S27 = 415_626
S28 = 424_613
LIMIT = 700_000

TAPE_SHA = "af22be77a66e4ccb474013c4a71e02611b60244f481ed8896af18ceecd6f7456"

EXPECTED_CHAIN = (
    (2_245, 0, 1),
    (3_339, 1, 2),
    (15_170, 1, 3),
    (52_530, 3, 4),
    (64_287, 4, 5),
    (70_462, 5, 6),
    (76_942, 6, 7),
    (85_757, 7, 8),
    (108_811, 8, 9),
    (117_193, 9, 10),
    (152_850, 10, 12),
    (188_676, 12, 13),
    (201_750, 13, 14),
    (204_225, 13, 15),
    (237_476, 15, 16),
    (255_213, 16, 18),
    (285_613, 18, 19),
    (289_357, 18, 20),
    (310_213, 20, 21),
    (324_962, 21, 22),
    (353_010, 22, 23),
    (389_900, 23, 24),
    (398_727, 24, 26),
    (415_626, 26, 27),
    (424_613, 27, 28),
    (445_255, 28, 29),
    (446_092, 29, 30),
    (446_929, 29, 31),
    (459_136, 30, 32),
)


def build_tape() -> str:
    tape = (
        NL50_TAPE[:BIRTH16 + 1]
        + repeat("七", S21 - BIRTH16)
        + repeat("甲", S23 - S21)
        + repeat("三", S24 - S23)
        + repeat("丁", S27 - S24)
        + repeat("二", LIMIT - S27 - 1)
    )
    assert len(tape) == LIMIT
    assert sha256(tape.encode()).hexdigest() == TAPE_SHA
    return tape


TAPE = build_tape()


def node_mem(state: dict, uid: int) -> list[int]:
    return next(row[3] for row in state["nodes"] if row[0] == uid)


def old_or_zero(row: dict) -> int:
    return 0 if row["old_value"] is None else row["old_value"]


def product_edge(products: list[dict], tick: int, parent: int,
                 child: int) -> list[dict]:
    return [row for row in products
            if (row["tick"], row["parent"], row["child"]) == (tick, parent, child)]


def edge_chain(seals: list[dict]) -> list[tuple[int, int, int]]:
    return [(row["tick"], row["parent"], row["child"]) for row in seals]


def arm_metrics(pool, run_id: str, start: int):
    seals, products = seal_rows(pool, run_id, start)
    births = edge_chain(seals)
    metrics = dict(
        run_id=run_id,
        kind="natural_full_replay" if start == 0 else "snapshot_counterfactual",
        start_tick=start,
        observed_through=LIMIT - 1,
        tape_sha=pool.input_tape_sha256,
        birth_count=len(births),
        birth_ticks="|".join(str(tick) for tick, _, _ in births),
        birth_parents="|".join(str(parent) for _, parent, _ in births),
        birth_uids="|".join(str(child) for _, _, child in births),
        coverage_sequence="|".join(str(row["coverage"]) for row in seals),
        seals_44=sum(row["coverage"] == 44 for row in seals),
        end_nodes=len(pool.nodes),
        end_live=sum(node.live for node in pool.nodes.values()),
        chain="|".join(f"{tick}:{parent}>{child}" for tick, parent, child in births),
        event_sha=sha256(json.dumps(births).encode()).hexdigest(),
    )
    return metrics, seals, products


def branch(job):
    run_id, start, state, edits = job
    branch_state = deepcopy(state)
    nodes = {row[0]: row for row in branch_state["nodes"]}
    for uid, address, value in edits:
        nodes[uid][3][address] = value
    pool = restore_state(branch_state, TAPE)
    for tick in range(start + 1, LIMIT):
        pool.step(tick)
    return arm_metrics(pool, run_id, start)


def actual_address(event: dict) -> int:
    if event["op"] == 6:
        return event["arg"] if event["arg"] < 8 else event["ptr"]
    return event["ptr"]


def trace_usage(pool, run_id: str, reader: int, after: int, before: int,
                products: list[dict], label: str):
    program_addresses = {row["address"] for row in products
                         if row["address"] >= 48}
    content_addresses = {row["address"] for row in products
                         if row["address"] < 48}
    trace = [event for event in pool.trace
             if event["uid"] == reader and after < event["tick"] <= before]
    fetch_rows = []
    read_rows = []
    for event in trace:
        span = set(range(48 + 4 * event["pc"], 52 + 4 * event["pc"]))
        touched = sorted(span & program_addresses)
        if touched:
            fetch_rows.append(dict(
                run_id=run_id, uid=reader, reader=reader, phase=label,
                tick=event["tick"], pc=event["pc"], op="fetch",
                arg=None, ptr=None, address=touched[0], value=None,
                relation=f"{label}_instruction_cell",
            ))
        if event["op"] in (1, 6):
            address = actual_address(event)
            if address in content_addresses:
                read_rows.append(dict(
                    run_id=run_id, uid=reader, reader=reader, phase=label,
                    tick=event["tick"], pc=event["pc"], op=event["op"],
                    arg=event["arg"], ptr=event["ptr"], address=address,
                    value=event["reg"], relation=f"{label}_content_read",
                ))
    summary = dict(
        run_id=run_id, reader=reader, phase=label,
        trace_rows=len(trace),
        program_product_addresses=len(program_addresses),
        content_product_addresses=len(content_addresses),
        instruction_fetch_rows=len(fetch_rows),
        content_read_rows=len(read_rows),
        unique_pcs=len({event["pc"] for event in trace}),
        first_fetch_tick=fetch_rows[0]["tick"] if fetch_rows else None,
        first_content_read_tick=read_rows[0]["tick"] if read_rows else None,
    )
    return summary, fetch_rows + read_rows


def main() -> None:
    pool = DriftProbe(TAPE)
    snapshots = {}
    for tick in range(LIMIT):
        pool.step(tick)
        if tick in (S18, S22, S24, S26, S28):
            snapshots[tick] = json.loads(json.dumps(snapshot_state(pool)))

    natural, natural_seals, natural_products = arm_metrics(
        pool, "natural_full_replay", 0
    )
    assert tuple(edge_chain(natural_seals)) == EXPECTED_CHAIN
    assert natural["end_nodes"] == 0
    assert natural["end_live"] == 0
    assert natural_seals[-1]["tick"] == 459_136

    p3 = product_edge(natural_products, S18, 16, 18)
    p4 = product_edge(natural_products, S22, 21, 22)
    p5 = product_edge(natural_products, S24, 23, 24)
    p6 = product_edge(natural_products, S26, 24, 26)
    p7 = product_edge(natural_products, S28, 27, 28)
    assert [len(rows) for rows in (p3, p4, p5, p6, p7)] == [83, 12, 17, 9, 51]

    p3_content = [row for row in p3 if row["address"] < 48]
    p3_program = [row for row in p3 if row["address"] >= 48]
    p4_program = [row for row in p4 if row["address"] >= 48]
    p5_content = [row for row in p5 if row["address"] < 48]
    p5_program = [row for row in p5 if row["address"] >= 48]
    p6_content = [row for row in p6 if row["address"] < 48]
    p6_program = [row for row in p6 if row["address"] >= 48]
    p7_content = [row for row in p7 if row["address"] < 48]
    p7_program = [row for row in p7 if row["address"] >= 48]

    usage_rows = []
    usage_summary = []
    for reader, after, before, rows, label in (
        (18, S18, 285_613, p3, "P3_UID18"),
        (22, S22, 353_010, p4, "P4_UID22"),
        (24, S24, S26, p5, "P5_UID24"),
        (26, S26, S27, p6, "P6_UID26"),
        (28, S28, 445_255, p7, "P7_UID28"),
    ):
        summary, rows_out = trace_usage(
            pool, "natural_full_replay", reader, after, before, rows, label
        )
        usage_summary.append(summary)
        usage_rows.extend(rows_out)

    p3_parent = node_mem(snapshots[S18], 16)
    p4_parent = node_mem(snapshots[S22], 21)
    p7_parent = node_mem(snapshots[S28], 27)

    jobs = []
    arm_meta = {}

    def add_arm(run_id: str, start: int, edits, note: str) -> None:
        edits = tuple(edits)
        jobs.append((run_id, start, snapshots[start], edits))
        arm_meta[run_id] = dict(
            run_id=run_id,
            tick=start,
            uid=edits[0][0] if edits else 0,
            kind="snapshot_counterfactual" if edits else "snapshot_noop_restore",
            addresses="|".join(str(edit[1]) for edit in edits),
            values="|".join(str(edit[2]) for edit in edits),
            note=note,
        )

    add_arm("p3_content_parent", S18,
            ((18, row["address"], p3_parent[row["address"]])
             for row in p3_content),
            "Replace the 47-cell P3 content organization with UID16's content.")
    add_arm("p3_content_zero", S18,
            ((18, row["address"], 0) for row in p3_content),
            "Set the 47-cell P3 content organization to zero.")
    add_arm("p3_content_half1_zero", S18,
            ((18, row["address"], 0) for row in p3_content
             if row["address"] <= 24),
            "Set content cells 1..24 of P3 to zero.")
    add_arm("p3_content_half2_zero", S18,
            ((18, row["address"], 0) for row in p3_content
             if row["address"] >= 25),
            "Set content cells 25..47 of P3 to zero.")
    add_arm("p3_program_parent", S18,
            ((18, row["address"], p3_parent[row["address"]])
             for row in p3_program),
            "Replace P3's 36 changed program cells with UID16's values.")
    add_arm("p3_full_parent", S18,
            ((18, address, p3_parent[address]) for address in range(92)),
            "Replace UID18's full 92-cell memory with UID16's memory.")

    add_arm("p4_old_zero", S22,
            ((22, row["address"], 0) for row in p4_program),
            "Restore P4's 12 program cells to their pre-product value 0.")
    add_arm("p4_parent", S22,
            ((22, row["address"], p4_parent[row["address"]])
             for row in p4_program),
            "Replace P4's 12 program cells with UID21's values.")
    add_arm("p4_full_program_parent", S22,
            ((22, 48 + index, p4_parent[48 + index]) for index in range(44)),
            "Replace UID22's whole program with UID21's program.")

    add_arm("p5_content_old", S24,
            ((24, row["address"], old_or_zero(row)) for row in p5_content),
            "Restore P5's content cells to their pre-product values.")
    add_arm("p5_program_old", S24,
            ((24, row["address"], old_or_zero(row)) for row in p5_program),
            "Restore P5's program cells to their pre-product values.")

    add_arm("p6_content_old", S26,
            ((26, row["address"], old_or_zero(row)) for row in p6_content),
            "Restore P6's six content cells to their exact old values.")
    add_arm("p6_program_old", S26,
            ((26, row["address"], old_or_zero(row)) for row in p6_program),
            "Restore P6's program cells to their pre-product values.")
    add_arm("p6_all_old", S26,
            ((26, row["address"], old_or_zero(row)) for row in p6),
            "Restore all nine P6 product cells.")

    add_arm("p7_content_old", S28,
            ((28, row["address"], old_or_zero(row)) for row in p7_content),
            "Restore P7's content cells to their pre-product values (blank=0).")
    add_arm("p7_program_old", S28,
            ((28, row["address"], old_or_zero(row)) for row in p7_program),
            "Restore P7's program cells to their pre-product values.")
    add_arm("p7_content_parent", S28,
            ((28, row["address"], p7_parent[row["address"]])
             for row in p7_content),
            "Replace P7's content cells with UID27's values.")

    for tick in (S18, S22, S24, S26, S28):
        add_arm(f"restore_{tick}", tick, (),
                "No-edit snapshot restore; must reproduce the natural chain.")

    with ProcessPoolExecutor(max_workers=12) as executor:
        results = list(executor.map(branch, jobs))
    result_by_run = {metrics["run_id"]: (metrics, seals, products)
                     for metrics, seals, products in results}

    restore_checks = []
    for tick in (S18, S22, S24, S26, S28):
        got = edge_chain(result_by_run[f"restore_{tick}"][1])
        expected = [row for row in EXPECTED_CHAIN if row[0] > tick]
        assert got == expected, (tick, got, expected)
        restore_checks.append(dict(
            run_id=f"restore_{tick}",
            label=f"s{tick}",
            tick=tick,
            uid=0,
            snapshot_sha=state_sha(snapshots[tick]),
            replay_chain="|".join(f"{a}:{b}>{c}" for a, b, c in got),
            same=1,
        ))

    def arm_chain(name: str) -> list[tuple[int, int, int]]:
        return edge_chain(result_by_run[name][1])

    assert arm_chain("p3_content_parent") == []
    assert arm_chain("p3_content_zero") == [(287_490, 18, 19)]
    assert arm_chain("p3_content_half1_zero") == [(271_868, 18, 19)]
    assert arm_chain("p3_content_half2_zero") == []
    assert arm_chain("p3_program_parent") == [row for row in EXPECTED_CHAIN
                                              if row[0] > S18]
    assert arm_chain("p3_full_parent") == [(259_108, 18, 19)]

    assert arm_chain("p4_old_zero") == [
        (357_393, 22, 23), (362_111, 23, 24), (367_067, 24, 25)
    ]
    assert arm_chain("p4_parent") == []
    assert arm_chain("p4_full_program_parent") == [
        (343_492, 22, 24), (351_213, 24, 25)
    ]

    assert arm_chain("p5_content_old") == []
    assert arm_chain("p5_program_old") == [
        (398_727, 24, 26), (415_626, 26, 27), (424_613, 27, 28),
        (445_255, 28, 29), (446_092, 29, 30), (446_929, 29, 31),
        (459_136, 30, 32),
    ]

    assert arm_chain("p6_content_old") == [
        (425_501, 26, 27), (430_273, 26, 28)
    ]
    assert arm_chain("p6_program_old") == [
        (415_626, 26, 27), (424_613, 27, 28), (445_255, 28, 29),
        (446_092, 29, 30), (446_929, 29, 31), (459_136, 30, 32),
    ]
    assert arm_chain("p6_all_old") == []

    assert arm_chain("p7_content_old") == []
    assert arm_chain("p7_program_old") == [
        (445_255, 28, 29), (446_092, 29, 30), (446_929, 29, 31),
        (459_136, 30, 32),
    ]
    assert arm_chain("p7_content_parent") == []

    run_rows = [natural] + [result_by_run[name][0] for name in result_by_run
                            if name != "natural_full_replay"]
    seal_table = list(natural_seals)
    product_table = list(natural_products)
    for name in result_by_run:
        if name == "natural_full_replay":
            continue
        seal_table.extend(result_by_run[name][1])
        product_table.extend(result_by_run[name][2])

    def arm_record(name: str) -> dict:
        metrics = result_by_run[name][0]
        return dict(
            chain=metrics["chain"],
            birth_count=metrics["birth_count"],
            coverage_sequence=metrics["coverage_sequence"],
            end_nodes=metrics["end_nodes"],
            end_live=metrics["end_live"],
        )

    findings = dict(
        p3=dict(
            edge="255213:16>18",
            products=len(p3),
            content_cells=len(p3_content),
            program_cells=len(p3_program),
            usage=next(row for row in usage_summary if row["phase"] == "P3_UID18"),
            content_parent=arm_record("p3_content_parent"),
            content_zero=arm_record("p3_content_zero"),
            content_half1_zero=arm_record("p3_content_half1_zero"),
            content_half2_zero=arm_record("p3_content_half2_zero"),
            program_parent=arm_record("p3_program_parent"),
            full_parent=arm_record("p3_full_parent"),
        ),
        p4=dict(
            edge="324962:21>22",
            products=len(p4),
            usage=next(row for row in usage_summary if row["phase"] == "P4_UID22"),
            old_zero=arm_record("p4_old_zero"),
            parent_values=arm_record("p4_parent"),
            full_program_parent=arm_record("p4_full_program_parent"),
        ),
        p5=dict(
            edge="389900:23>24",
            products=len(p5),
            usage=next(row for row in usage_summary if row["phase"] == "P5_UID24"),
            content_old=arm_record("p5_content_old"),
            program_old=arm_record("p5_program_old"),
        ),
        p6=dict(
            edge="398727:24>26",
            products=len(p6),
            content_cells=len(p6_content),
            program_cells=len(p6_program),
            content_addresses="|".join(str(row["address"]) for row in p6_content),
            usage=next(row for row in usage_summary if row["phase"] == "P6_UID26"),
            content_old=arm_record("p6_content_old"),
            program_old=arm_record("p6_program_old"),
            all_old=arm_record("p6_all_old"),
        ),
        p7=dict(
            edge="424613:27>28",
            products=len(p7),
            content_cells=len(p7_content),
            program_cells=len(p7_program),
            usage=next(row for row in usage_summary if row["phase"] == "P7_UID28"),
            content_old=arm_record("p7_content_old"),
            program_old=arm_record("p7_program_old"),
            content_parent=arm_record("p7_content_parent"),
        ),
    )

    outcome = dict(
        experiment="NL51 causal content-product relay in a fixed G2 history",
        machine_modified=False,
        scope=(
            "One fixed external tape replayed from tick zero with a blank 44-cell "
            "program. U1, ISA, TTL, capacity, gate and lease are frozen. The only "
            "natural change is the external input; counterfactual arms edit full "
            "state birth snapshots and are diagnostic, not natural histories."
        ),
        tape=dict(
            length=len(TAPE),
            sha=sha256(TAPE.encode()).hexdigest(),
            segments=[
                (0, BIRTH16, "NL50 prefix through UID16 birth"),
                (BIRTH16 + 1, S21, "七"),
                (S21 + 1, S23, "甲"),
                (S23 + 1, S24, "三"),
                (S24 + 1, S27, "丁"),
                (S27 + 1, LIMIT - 1, "二"),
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
        snapshot_restore_checks=restore_checks,
        interventions=list(arm_meta.values()),
        arms={name: arm_record(name) for name in result_by_run
              if name != "natural_full_replay"},
        findings=findings,
        verdict=dict(
            content_product_transitions=3,
            p3_content_organization_required=1,
            p5_exact_content_old_values_required=1,
            p7_content_old_baseline_required=1,
            p4_path_changing_not_required=1,
            p6_path_changing_not_required=1,
            finite_recursive_product_relay=1,
            continuous_recursive_accumulation=0,
            stage8_strengthened=1,
            stage9_upgrade=0,
            open_evolution=0,
            reason=(
                "The fixed natural history now contains three content-product "
                "transitions. P3's content organization replacement removes "
                "UID19-UID21, while its program replacement has no effect. P5's "
                "exact content old-value restoration removes every later seal. "
                "P7's content-cell restoration removes UID28-UID32, while restoring "
                "P7's program cells has no effect. P4 and P6 are path-changing "
                "controls: their old-value arms still produce seals, so they are "
                "not counted as necessary products. "
                "The lineage still terminates at UID32; no birth occurs after "
                "459136 through 699999 and the end live count is zero. This is a "
                "finite recursive product relay, not continuous open-ended accumulation."
            ),
        ),
        evidence_boundary=[
            "The tape segments were selected by a finite character panel; the result is historical, not universal over all inputs.",
            "P3 and P7 contain cells whose pre-write value was empty; their old-value arms use zero as a blank baseline.",
            "P6 is the cleanest exact old-value case because all six content cells had explicit pre-product values.",
            "Counterfactual arms edit full-state birth snapshots; they are diagnostic interventions, not natural histories.",
            "P4 and P5 are path-changing controls, not necessary-product claims.",
            "44/44 coverage is same-address source coverage, not fitness.",
            "The chain ends at UID32; continuous recursive accumulation and open evolution are not established.",
        ],
    )

    table_rows = {
        "seals": seal_table,
        "products": product_table,
        "product_reads": usage_rows,
        "interventions": list(arm_meta.values()),
        "snapshot_restore": restore_checks,
    }
    write_bundle(ROOT, dict(runs=run_rows, tables={
        name: dict(columns=list(rows[0]), rows=rows)
        for name, rows in table_rows.items() if rows
    }), prefix=PREFIX)
    (ROOT / f"{PREFIX}outcome.json").write_text(
        json.dumps(outcome, ensure_ascii=False, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    print(json.dumps({
        "tape_sha": outcome["tape"]["sha"],
        "natural_chain": natural["chain"],
        "terminal": outcome["terminal"],
        "findings": {
            key: {
                "products": value["products"],
                "arms": {name: arm["chain"] for name, arm in value.items()
                         if isinstance(arm, dict) and "chain" in arm},
            }
            for key, value in findings.items()
        },
        "verdict": outcome["verdict"],
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()

