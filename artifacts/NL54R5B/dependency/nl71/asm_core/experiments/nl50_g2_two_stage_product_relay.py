"""NL50: a causal two-stage product relay in the frozen G2 history.

The machine is frozen.  A single external tape is replayed from tick zero and
the 44-cell program starts blank.  The experiment follows one product created
by UID9 -> UID10, then checks whether it is used to create a second product in
UID12 -> UID13, and whether that second product changes UID13's continuation.

The causal arms use full-state snapshots.  They are diagnostic interventions,
not claims that the edited snapshots are natural histories.  The natural
history itself is a blank-program replay of the fixed tape.
"""
from __future__ import annotations

import json
import tarfile
from concurrent.futures import ProcessPoolExecutor
from copy import deepcopy
from hashlib import sha256
from pathlib import Path

from asm_core.csv_export import write_bundle
from asm_core.experiments.nl15_full_state_panel_audit import (
    restore_state, snapshot_state, state_sha,
)
from asm_core.experiments.nl25_successor_ledger import committed_groups
from asm_core.experiments.uid5_han_joint_program_drift import DriftProbe
from asm_core.tests.reproduce_d12 import coverage, repeat

PREFIX = "nl50_g2_two_stage_product_relay_"
ROOT = Path(__file__).resolve().parents[1] / "tests"
G2_ARCHIVE = ROOT / "nl48_g2_followthrough.tar.gz"

CUT = 74_650
SPAN = 64
BIRTH8 = 85_757
BIRTH10 = 117_193
BIRTH12 = 152_850
BIRTH13 = 188_676
BIRTH14 = 201_750
BIRTH15 = 204_225
BIRTH16 = 237_476
END = 340_000
HELD_OUT = "雨停以后，河岸边的灯一盏一盏亮起。"

TARGET_CHAIN = (
    (108_811, 8, 9),
    (117_193, 9, 10),
    (152_850, 10, 12),
    (188_676, 12, 13),
    (201_750, 13, 14),
    (204_225, 13, 15),
    (237_476, 15, 16),
)

P2_ADDRESSES = (2, 7, 12, 35, 42, 43, 53, 54)


def source_tape() -> str:
    """Read the frozen G2 tape from the existing NL48 archive."""
    with tarfile.open(G2_ARCHIVE, "r:gz") as archive:
        member = archive.extractfile("quiet_tape.txt")
        if member is None:
            raise RuntimeError("quiet_tape.txt is missing from the G2 archive")
        return member.read().decode("utf-8")


def build_tape() -> str:
    original = source_tape()
    prefix = (
        original[:CUT]
        + repeat(HELD_OUT, SPAN)
        + original[CUT + SPAN:BIRTH8 + 1]
    )
    tape = (
        prefix
        + repeat("停", BIRTH10 - BIRTH8)
        + repeat("亮", BIRTH12 - BIRTH10)
        + repeat("一", END - BIRTH12 - 1)
    )
    assert len(prefix) == BIRTH8 + 1
    assert len(tape) == END
    assert tape[BIRTH8] != "停" and tape[BIRTH8 + 1] == "停"
    assert tape[BIRTH10] != "亮" and tape[BIRTH10 + 1] == "亮"
    assert tape[BIRTH12] != "一" and tape[BIRTH12 + 1] == "一"
    return tape


TAPE = build_tape()


def read_rows(pool) -> dict[tuple[int, int], dict]:
    return {(row["uid"], row["tick"]): row for row in pool.trace
            if row["op"] in (1, 6)}


def actual_address(row: dict) -> int:
    return row["arg"] if row["op"] == 6 and row["arg"] < 8 else row["ptr"]


def product_rows(pool, event, run_id: str) -> list[dict]:
    reads = read_rows(pool)
    loads = {key: row for key, row in reads.items() if row["op"] == 6}
    _, seal, parent, child, _, _ = event
    final, groups = committed_groups(pool, event, loads)
    rows = []
    for (source_tick, source, source_op), items in sorted(groups.items()):
        read = reads.get((parent, source_tick))
        for address, write in sorted(items):
            if address == source or write["old_value"] == write["write_value"]:
                continue
            rows.append(dict(
                run_id=run_id,
                tick=seal,
                uid=child,
                parent=parent,
                child=child,
                address=address,
                source=source,
                source_op=source_op,
                source_tick=source_tick,
                source_value=(write["source_value"] if source_op == 1
                              else (read["reg"] if read is not None else None)),
                source_pc=read["pc"] if read is not None else None,
                old_value=write["old_value"],
                new_value=write["write_value"],
                retained_to_seal=1,
            ))
    assert len(final) == 92
    return rows


def seal_rows(pool, run_id: str, start: int) -> tuple[list[dict], list[dict]]:
    seals, products = [], []
    rows_by_edge = {}
    for event in pool.events:
        if event[0] != "BIRTH" or event[1] < start:
            continue
        tick, parent, child, generation, program = event[1:6]
        items = product_rows(pool, event, run_id)
        rows_by_edge[(tick, parent, child)] = items
        products.extend(items)
        before = pool.uid_before.get((tick, parent))
        seals.append(dict(
            run_id=run_id,
            tick=tick,
            uid=child,
            parent=parent,
            child=child,
            generation=generation,
            coverage=coverage(pool, child, parent, tick, program),
            program_sha=sha256(bytes(program)).hexdigest(),
            parent_program_sha=(sha256(bytes(before)).hexdigest()
                                if before is not None and len(before) == 44 else None),
            parent_diff_at_seal=(sum(left != right
                                     for left, right in zip(before, program))
                                 if before is not None and len(before) == 44 else None),
            retained_offaddress_writes=len(items),
            retained_offaddress_addresses="|".join(str(row["address"]) for row in items),
        ))
    return seals, products


def arm_metrics(pool, run_id: str, start: int) -> dict:
    seals, products = seal_rows(pool, run_id, start)
    births = [(row["tick"], row["parent"], row["child"]) for row in seals]
    return dict(
        run_id=run_id,
        kind="natural_full_replay" if start == 0 else "snapshot_counterfactual",
        start_tick=start,
        observed_through=END - 1,
        tape_sha=pool.input_tape_sha256,
        birth_count=len(seals),
        birth_ticks="|".join(str(row["tick"]) for row in seals),
        birth_parents="|".join(str(row["parent"]) for row in seals),
        birth_uids="|".join(str(row["child"]) for row in seals),
        coverage_sequence="|".join(str(row["coverage"]) for row in seals),
        seals_44=sum(row["coverage"] == 44 for row in seals),
        end_nodes=len(pool.nodes),
        end_live=sum(node.live for node in pool.nodes.values()),
        chain="|".join(f"{tick}:{parent}>{child}" for tick, parent, child in births),
        event_sha=sha256(json.dumps(births).encode()).hexdigest(),
    ), seals, products


def mutate_state(state: dict, edits: tuple[tuple[int, int, int], ...]) -> dict:
    branch = deepcopy(state)
    nodes = {row[0]: row for row in branch["nodes"]}
    for uid, address, value in edits:
        nodes[uid][3][address] = value
    return branch


def branch(job):
    run_id, start, state, edits = job
    pool = restore_state(mutate_state(state, edits), TAPE)
    for tick in range(start + 1, END):
        pool.step(tick)
    return arm_metrics(pool, run_id, start)


def product_read_rows(pool, run_id: str, product_rows_by_edge: dict,
                      edge: tuple[int, int, int], reader: int,
                      after: int, before: int, label: str) -> list[dict]:
    addresses = {row["address"] for row in product_rows_by_edge[edge]}
    rows = []
    for event in pool.trace:
        if event["uid"] != reader or event["op"] not in (1, 6):
            continue
        if not (after < event["tick"] <= before):
            continue
        address = actual_address(event)
        if address not in addresses:
            continue
        rows.append(dict(
            run_id=run_id,
            tick=event["tick"],
            uid=reader,
            pc=event["pc"],
            op=event["op"],
            arg=event["arg"],
            ptr=event["ptr"],
            address=address,
            value=event["reg"],
            relation=label,
        ))
    return rows


def main() -> None:
    pool = DriftProbe(TAPE)
    snapshots = {}
    for tick in range(END):
        pool.step(tick)
        if tick in (BIRTH10, BIRTH12, BIRTH13):
            snapshots[tick] = json.loads(json.dumps(snapshot_state(pool)))

    natural, natural_seals, natural_products = arm_metrics(
        pool, "natural_full_replay", 0
    )
    actual_chain = [
        (row["tick"], row["parent"], row["child"])
        for row in natural_seals if row["tick"] > BIRTH8
    ]
    assert tuple(actual_chain) == TARGET_CHAIN, actual_chain
    assert not [event for event in pool.events
                if event[0] == "BIRTH" and event[1] > BIRTH16]

    by_edge = {}
    for row in natural_products:
        by_edge.setdefault((row["tick"], row["parent"], row["child"]), []).append(row)

    edge_9_10 = (117_193, 9, 10)
    edge_10_12 = (152_850, 10, 12)
    edge_12_13 = (188_676, 12, 13)
    edge_13_14 = (201_750, 13, 14)
    p1 = next(row for row in by_edge[edge_9_10] if row["address"] == 0)
    assert (p1["source"], p1["source_op"], p1["source_tick"],
            p1["source_value"], p1["old_value"], p1["new_value"]) == (
                87, 1, 114_611, 1, 2, 1), p1

    p2 = sorted(by_edge[edge_10_12], key=lambda row: row["address"])
    assert [(row["address"], row["source"], row["source_op"],
             row["source_tick"], row["old_value"], row["new_value"])
            for row in p2] == [
                (6, 0, 6, 149_421, 0, 1),
                (7, 0, 6, 149_365, None, 1),
            ]

    p3 = sorted((row for row in by_edge[edge_12_13] if row["source"] == 6),
                key=lambda row: row["address"])
    assert [row["address"] for row in p3] == list(P2_ADDRESSES)
    assert all(row["source_op"] == 6 for row in p3)

    p1_reads = product_read_rows(
        pool, "natural_full_replay", by_edge, edge_9_10, 10,
        BIRTH10, BIRTH12, "P1_used_by_UID10"
    )
    p2_reads = product_read_rows(
        pool, "natural_full_replay", by_edge, edge_10_12, 12,
        BIRTH12, BIRTH13, "P2_used_by_UID12"
    )
    p3_reads = product_read_rows(
        pool, "natural_full_replay", by_edge, edge_12_13, 13,
        BIRTH13, BIRTH14, "P3_used_by_UID13"
    )
    assert p1_reads and p2_reads and p3_reads
    assert any(row["op"] == 6 and row["address"] == 0 for row in p1_reads)
    assert any(row["op"] == 6 and row["address"] == 6 for row in p2_reads)

    # Natural continuation from the captured snapshots must reproduce the
    # full replay exactly.  This certifies that later arms start from real
    # machine states rather than from a lossy ledger.
    restore_checks = []
    for tick, label in ((BIRTH10, "s10"), (BIRTH12, "s12"), (BIRTH13, "s13")):
        branch_pool = restore_state(snapshots[tick], TAPE)
        for now in range(tick + 1, END):
            branch_pool.step(now)
        expected = [
            (row["tick"], row["parent"], row["child"])
            for row in natural_seals if row["tick"] > tick
        ]
        got = [
            (event[1], event[2], event[3]) for event in branch_pool.events
            if event[0] == "BIRTH" and event[1] > tick
        ]
        assert got == expected, (label, got, expected)
        restore_checks.append(dict(
            run_id="natural_full_replay",
            label=label,
            tick=tick,
            uid=0,
            snapshot_sha=state_sha(snapshots[tick]),
            replay_chain="|".join(f"{a}:{b}>{c}" for a, b, c in got),
            same=1,
        ))

    old_p3 = {row["address"]: row["old_value"] for row in p3}
    arms = [
        ("uid10_addr0_old", BIRTH10, ((10, 0, p1["old_value"]),)),
        ("uid12_addr6_old", BIRTH12, ((12, 6, p2[0]["old_value"]),)),
        ("uid12_addr7_old", BIRTH12, ((12, 7, 0),)),
        ("uid13_all_p2_old", BIRTH13,
         tuple((13, address, old_p3[address]) for address in P2_ADDRESSES)),
    ]
    for address in P2_ADDRESSES:
        arms.append((f"uid13_p2_{address}_old", BIRTH13,
                     ((13, address, old_p3[address]),)))

    with ProcessPoolExecutor(max_workers=12) as executor:
        results = list(executor.map(branch, [
            (run_id, start, snapshots[start], edits)
            for run_id, start, edits in arms
        ]))

    run_rows = [natural]
    seal_table = list(natural_seals)
    product_table = list(natural_products)
    for metrics, seals, products in results:
        run_rows.append(metrics)
        seal_table.extend(seals)
        product_table.extend(products)

    by_run = {row["run_id"]: row for row in run_rows}
    assert by_run["uid10_addr0_old"]["birth_count"] == 0
    assert by_run["uid12_addr6_old"]["birth_count"] == 0
    assert by_run["uid13_all_p2_old"]["birth_count"] == 0
    assert by_run["uid12_addr7_old"]["birth_count"] == 1
    assert by_run["uid12_addr7_old"]["birth_ticks"] == "184151"
    assert by_run["uid13_p2_43_old"]["birth_count"] == 0
    assert by_run["uid13_p2_42_old"]["birth_count"] == 3
    assert by_run["uid13_p2_53_old"]["birth_count"] == 3
    assert by_run["uid13_p2_54_old"]["birth_count"] == 3

    interventions = [
        dict(run_id=run_id, tick=start, uid=edits[0][0] if edits else 0,
             kind="snapshot_counterfactual" if edits else "natural",
             addresses="|".join(str(edit[1]) for edit in edits),
             values="|".join(str(edit[2]) for edit in edits),
             note=("Restore pre-product values at a natural birth snapshot; "
                   "the machine and tape are otherwise unchanged."))
        for run_id, start, edits in arms
    ]

    outcome = dict(
        experiment="NL50 G2 two-stage product relay",
        machine_modified=False,
        scope=(
            "One fixed external tape replayed from tick zero with a blank 44-cell "
            "program. U1, ISA, TTL, capacity, gate and lease are frozen. The only "
            "natural change is the external input; counterfactual arms restore "
            "pre-product cells in full-state birth snapshots."
        ),
        tape=dict(
            length=len(TAPE),
            sha=sha256(TAPE.encode()).hexdigest(),
            segments=[
                (0, CUT - 1, "G2 base prefix"),
                (CUT, CUT + SPAN - 1, HELD_OUT),
                (CUT + SPAN, BIRTH8, "G2 base suffix through UID8 birth"),
                (BIRTH8 + 1, BIRTH10, "停"),
                (BIRTH10 + 1, BIRTH12, "亮"),
                (BIRTH12 + 1, END - 1, "一"),
            ],
        ),
        natural_full_replay=natural,
        terminal=dict(end_nodes=natural["end_nodes"], end_live=natural["end_live"],
                      last_birth=BIRTH16, observed_through=END - 1),
        seal_chain=seal_table,
        product_chain=product_table,
        product_reads=p1_reads + p2_reads + p3_reads,
        snapshot_restore_checks=restore_checks,
        interventions=interventions,
        counterfactuals={row["run_id"]: row for row in run_rows[1:]},
        findings=dict(
            p1=dict(
                product="UID9 -> UID10 address 0, old 2 -> 1",
                source="READ address 87 at tick 114611, value 1",
                use="UID10 reads address 0 and writes addresses 6 and 7 of UID12",
            ),
            p2=dict(
                products="UID10 -> UID12 addresses 6 and 7, source address 0",
                use=("UID12 reads address 6 after birth and writes UID13 program "
                     "addresses 2, 7, 12, 35, 42, 43, 53 and 54"),
            ),
            p3=dict(
                products="UID12 -> UID13 program addresses 2, 7, 12, 35, 42, 43, 53 and 54",
                use=("UID13 reads those addresses before its UID14/U15 seals; "
                     "restoring all eight pre-product values removes all later seals"),
            ),
        ),
        verdict=dict(
            product_crosses_one_birth=1,
            product_used_to_form_new_product=1,
            new_product_retained_to_next_birth=1,
            new_product_read_by_next_generation=1,
            new_product_causally_required_for_next_production=1,
            continuous_recursive_accumulation=0,
            open_evolution=0,
            stage9_upgrade=0,
            reason=(
                "The fixed history now has a causal two-stage relay: an inherited "
                "product changes UID12 construction; the resulting program material "
                "is read by UID13 and is required for UID13's next production. The "
                "lineage nevertheless stops at UID16 and no later natural seal occurs "
                "through tick 339999, so this is finite recursive construction, not "
                "open-ended accumulation."
            ),
        ),
        evidence_boundary=[
            "The input tape changes at birth boundaries and is result-selected; it is not a claim about all inputs.",
            "Counterfactual arms edit a full-state birth snapshot and are diagnostic, not natural histories.",
            "Address 6 is modified by UID12 after birth; the causal result is about the inherited state path, not a static single-read value.",
            "Individual P2 cells are not all equally necessary: 42, 53 and 54 can be restored without changing this chain, while 2, 7, 12, 35 and 43 matter.",
            "The chain stops at UID16; continuous recursive accumulation and open evolution are not established.",
            "44/44 coverage is same-address source coverage, not task fitness.",
        ],
    )

    table_rows = {
        "seals": seal_table,
        "products": product_table,
        "product_reads": p1_reads + p2_reads + p3_reads,
        "interventions": interventions,
        "snapshot_restore": restore_checks,
    }
    write_bundle(ROOT, dict(runs=run_rows, tables={
        name: dict(columns=list(rows[0]), rows=rows)
        for name, rows in table_rows.items()
    }), prefix=PREFIX)
    (ROOT / f"{PREFIX}outcome.json").write_text(
        json.dumps(outcome, ensure_ascii=False, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    print(json.dumps({
        "tape_sha": outcome["tape"]["sha"],
        "natural_chain": natural["chain"],
        "counterfactuals": {
            key: value["chain"] for key, value in outcome["counterfactuals"].items()
        },
        "verdict": outcome["verdict"],
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
