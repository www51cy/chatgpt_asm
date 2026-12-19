"""NL52: seven necessary content-product relays in one frozen natural history.

The machine and all U1 physics are frozen.  One external tape is replayed from
tick zero with a blank 44-cell program.  NL51 established three necessary
content-product relays (P3, P5, P7) and ended at UID32.  NL52 extends the same
fixed history with three additional input segments and tests whether the
product-relay organization continues:

    P8  UID32 -> 33
    P9  UID33 -> 35   (path-changing control)
    P10 UID36 -> 38
    P11 UID38 -> 39
    P12 UID39 -> 41
    P13 UID41 -> 42   (terminal product, no successor)

The hard question is not whether more seals occur.  It is whether later
generations actually express the inherited content products and whether
restoring those product cells removes the later production chain.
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
from asm_core.experiments.nl50_g2_two_stage_product_relay import BIRTH16, seal_rows
from asm_core.experiments.nl51_product_organization_relay import (
    EXPECTED_CHAIN as NL51_CHAIN,
    TAPE as NL51_TAPE,
    edge_chain,
    old_or_zero,
    product_edge,
    trace_usage,
)
from asm_core.experiments.uid5_han_joint_program_drift import DriftProbe
from asm_core.tests.reproduce_d12 import repeat

PREFIX = "nl52_stage9_product_relay_"
ROOT = Path(__file__).resolve().parents[1] / "tests"

S32 = 459_136
S33 = 492_152
S35 = 517_903
S36 = 534_436
S37 = 535_472
S38 = 561_305
S39 = 591_019
S41 = 608_680
S42 = 620_112
LIMIT = 900_000

TAPE_SHA = "3087ba71f3a4f9654cca4aff8b50a546aec363f7dc9a0c98145ca8b5a375053a"

EXPECTED_CHAIN = NL51_CHAIN + (
    (S33, 32, 33),
    (S35, 33, 35),
    (S36, 35, 36),
    (S37, 35, 37),
    (S38, 36, 38),
    (S39, 38, 39),
    (S41, 39, 41),
    (S42, 41, 42),
)

PRODUCT_SPECS = (
    ("P3", 255_213, 16, 18, 83),
    ("P4", 324_962, 21, 22, 12),
    ("P5", 389_900, 23, 24, 17),
    ("P6", 398_727, 24, 26, 9),
    ("P7", 424_613, 27, 28, 51),
    ("P8", S33, 32, 33, 7),
    ("P9", S35, 33, 35, 91),
    ("P10", S38, 36, 38, 85),
    ("P11", S39, 38, 39, 3),
    ("P12", S41, 39, 41, 35),
    ("P13", S42, 41, 42, 90),
)

# (label, reader uid, after edge tick, before next production seal)
USAGE_SPECS = (
    ("P3", 18, 255_213, 285_613),
    ("P4", 22, 324_962, 353_010),
    ("P5", 24, 389_900, 398_727),
    ("P6", 26, 398_727, 415_626),
    ("P7", 28, 424_613, 445_255),
    ("P8", 33, S33, S35),
    ("P9", 35, S35, S36),
    ("P10", 38, S38, S39),
    ("P11", 39, S39, S41),
    ("P12", 41, S41, S42),
    ("P13", 42, S42, LIMIT),
)

ARM_SPECS = (
    ("P8", S33, 33),
    ("P9", S35, 35),
    ("P10", S38, 38),
    ("P11", S39, 39),
    ("P12", S41, 41),
)

NECESSARY_RELAYS = ("P3", "P5", "P7", "P8", "P10", "P11", "P12")
PATH_CHANGING_CONTROLS = ("P4", "P6", "P9")
TERMINAL_PRODUCT = "P13"


def build_tape() -> str:
    tape = (
        NL51_TAPE[:S32 + 1]
        + repeat("四", S37 - S32)
        + repeat("八", S39 - S37)
        + repeat("往", LIMIT - S39 - 1)
    )
    assert len(tape) == LIMIT
    assert sha256(tape.encode()).hexdigest() == TAPE_SHA
    return tape


TAPE = build_tape()

NL51_OUTCOME = json.loads(
    (ROOT / "nl51_product_organization_relay_outcome.json").read_text(
        encoding="utf-8"
    )
)


def event_sha(chain) -> str:
    return sha256(json.dumps(chain, sort_keys=True).encode()).hexdigest()


def chain_text(seals: list[dict]) -> str:
    return "|".join(f"{row['tick']}:{row['parent']}>{row['child']}"
                    for row in seals)


def arm_metrics(pool, run_id: str, start: int) -> tuple[dict, list[dict], list[dict]]:
    seals, products = seal_rows(pool, run_id, start)
    chain = edge_chain(seals)
    metrics = dict(
        run_id=run_id,
        kind="natural_full_replay" if start == 0 else "snapshot_counterfactual",
        start_tick=start,
        observed_through=LIMIT - 1,
        tape_sha=pool.input_tape_sha256,
        birth_count=len(chain),
        chain=chain_text(seals),
        coverage_sequence="|".join(str(row["coverage"]) for row in seals),
        end_nodes=len(pool.nodes),
        end_live=sum(node.live for node in pool.nodes.values()),
        event_sha=event_sha(chain),
    )
    return metrics, seals, products


def arm_record(metrics: dict) -> dict:
    return dict(
        chain=metrics["chain"],
        birth_count=metrics["birth_count"],
        coverage_sequence=metrics["coverage_sequence"],
        end_nodes=metrics["end_nodes"],
        end_live=metrics["end_live"],
    )


def run_counterfactual(job):
    run_id, start, edits = job
    state = deepcopy(STATES[start])
    nodes = {row[0]: row for row in state["nodes"]}
    for uid, address, value in edits:
        nodes[uid][3][address] = value
    pool = restore_state(state, TAPE)
    for tick in range(start + 1, LIMIT):
        pool.step(tick)
    metrics, seals, products = arm_metrics(pool, run_id, start)
    return metrics, seals, products


def _init_worker(states):
    global STATES
    STATES = states


def classify_relay(label: str, content_chain: list[tuple[int, int, int]],
                   program_chain: list[tuple[int, int, int]],
                   natural_after: list[tuple[int, int, int]]) -> str:
    if label in NECESSARY_RELAYS:
        assert content_chain == [], (label, content_chain)
        return "necessary_content_product"
    if label in PATH_CHANGING_CONTROLS:
        assert content_chain != natural_after, (label, content_chain, natural_after)
        return "path_changing_control"
    if label == TERMINAL_PRODUCT:
        assert natural_after == [], (label, natural_after)
        return "terminal_product_without_successor"
    raise AssertionError(label)


def parse_chain(text: str) -> list[tuple[int, int, int]]:
    if not text:
        return []
    rows = []
    for item in text.split("|"):
        tick, edge = item.split(":")
        parent, child = edge.split(">")
        rows.append((int(tick), int(parent), int(child)))
    return rows


def main() -> None:
    pool = DriftProbe(TAPE)
    snapshots = {}
    snapshot_ticks = {S33, S35, S38, S39, S41}
    for tick in range(LIMIT):
        pool.step(tick)
        if tick in snapshot_ticks:
            snapshots[tick] = json.loads(json.dumps(snapshot_state(pool)))

    natural, natural_seals, natural_products = arm_metrics(
        pool, "natural_full_replay", 0
    )
    assert tuple(edge_chain(natural_seals)) == EXPECTED_CHAIN, (
        edge_chain(natural_seals), EXPECTED_CHAIN
    )
    assert natural["end_nodes"] == 0
    assert natural["end_live"] == 0
    assert natural_seals[-1]["tick"] == S42
    assert natural["birth_count"] == len(EXPECTED_CHAIN)

    products = {}
    for label, tick, parent, child, expected in PRODUCT_SPECS:
        rows = product_edge(natural_products, tick, parent, child)
        assert len(rows) == expected, (label, len(rows), expected)
        products[label] = rows

    material_links = []
    for index, (label, tick, parent, child, _) in enumerate(PRODUCT_SPECS[:-1]):
        next_label, next_tick, next_parent, next_child, _ = PRODUCT_SPECS[index + 1]
        if next_parent != child:
            continue
        source_addresses = {row["address"] for row in products[label]
                            if row["address"] < 48}
        for row in products[next_label]:
            if row["source"] not in source_addresses:
                continue
            material_links.append(dict(
                run_id="natural_full_replay",
                tick=next_tick,
                uid=next_child,
                from_label=label,
                to_label=next_label,
                source_address=row["source"],
                target_address=row["address"],
                source_tick=row["source_tick"],
                source_value=row["source_value"],
                new_value=row["new_value"],
            ))

    usage_rows = []
    usage_summary = []
    for label, reader, after, before in USAGE_SPECS:
        summary, rows = trace_usage(
            pool, "natural_full_replay", reader, after, before,
            products[label], label,
        )
        usage_summary.append(summary)
        usage_rows.extend(rows)

    for label in ("P3", "P5", "P7", "P8", "P10", "P11", "P12"):
        summary = next(row for row in usage_summary if row["phase"] == label)
        assert summary["content_read_rows"] > 0, (label, summary)

    jobs = []
    arm_meta = {}

    def add_arm(run_id: str, start: int, uid: int, edits, note: str) -> None:
        edits = tuple(edits)
        jobs.append((run_id, start, edits))
        arm_meta[run_id] = dict(
            run_id=run_id,
            tick=start,
            uid=uid,
            kind="snapshot_counterfactual" if edits else "snapshot_noop_restore",
            changed_cells=len(edits),
            addresses="|".join(str(edit[1]) for edit in edits),
            values="|".join(str(edit[2]) for edit in edits),
            note=note,
        )

    for label, start, uid in ARM_SPECS:
        content = [row for row in products[label] if row["address"] < 48]
        program = [row for row in products[label] if row["address"] >= 48]
        add_arm(f"{label.lower()}_content_old", start, uid,
                ((uid, row["address"], old_or_zero(row)) for row in content),
                "Restore the content-cell product to its pre-write value (blank=0).")
        add_arm(f"{label.lower()}_program_old", start, uid,
                ((uid, row["address"], old_or_zero(row)) for row in program),
                "Restore the program-cell product to its pre-write value.")
        add_arm(f"{label.lower()}_all_old", start, uid,
                ((uid, row["address"], old_or_zero(row)) for row in products[label]),
                "Restore every retained off-address product cell for this edge.")
        add_arm(f"{label.lower()}_restore", start, uid, (),
                "No-edit full-state snapshot restore; must reproduce the natural chain.")

    with ProcessPoolExecutor(max_workers=12, initializer=_init_worker,
                             initargs=(snapshots,)) as executor:
        results = list(executor.map(run_counterfactual, jobs))
    result_by_run = {metrics["run_id"]: (metrics, seals, arm_products)
                     for metrics, seals, arm_products in results}

    restore_checks = []
    for label, start, uid in ARM_SPECS:
        run_id = f"{label.lower()}_restore"
        got = edge_chain(result_by_run[run_id][1])
        expected = [row for row in EXPECTED_CHAIN if row[0] > start]
        assert got == expected, (run_id, got, expected)
        restore_checks.append(dict(
            run_id=run_id,
            tick=start,
            uid=uid,
            snapshot_sha=state_sha(snapshots[start]),
            replay_chain=chain_text(result_by_run[run_id][1]),
            same=1,
        ))

    def arm_chain(name: str) -> list[tuple[int, int, int]]:
        return edge_chain(result_by_run[name][1])

    # These are the primary counterfactual assertions.  The exact natural chain
    # after the edge is used as the reference for path-changing controls.
    natural_after = {
        label: [row for row in EXPECTED_CHAIN if row[0] > tick]
        for label, tick, _, _, _ in PRODUCT_SPECS
    }

    assert arm_chain("p8_content_old") == []
    assert arm_chain("p9_content_old") == [
        (536_691, 35, 36), (542_807, 35, 37), (557_326, 36, 38),
    ]
    assert arm_chain("p9_program_old") == natural_after["P9"]
    assert arm_chain("p10_content_old") == []
    assert arm_chain("p11_content_old") == []
    assert arm_chain("p11_program_old") == natural_after["P11"]
    assert arm_chain("p12_content_old") == []
    assert arm_chain("p12_program_old") == natural_after["P12"]

    relay_rows = []
    for label, tick, parent, child, _ in PRODUCT_SPECS:
        content = [row for row in products[label] if row["address"] < 48]
        program = [row for row in products[label] if row["address"] >= 48]
        if label in {spec[0] for spec in ARM_SPECS}:
            source = "NL52"
            primary_name = "content_old"
            secondary_name = "program_old"
            content_chain = arm_chain(f"{label.lower()}_content_old")
            program_chain = arm_chain(f"{label.lower()}_program_old")
            content_old_chain = chain_text(
                result_by_run[f"{label.lower()}_content_old"][1]
            )
            program_old_chain = chain_text(
                result_by_run[f"{label.lower()}_program_old"][1]
            )
            content_old_count = len(content_chain)
            program_old_count = len(program_chain)
        elif label in ("P3", "P4", "P5", "P6", "P7"):
            source = "NL51 prefix"
            arm_names = {
                "P3": ("content_parent", "program_parent"),
                "P4": ("old_zero", "parent_values"),
                "P5": ("content_old", "program_old"),
                "P6": ("content_old", "program_old"),
                "P7": ("content_old", "program_old"),
            }[label]
            finding = NL51_OUTCOME["findings"][label.lower()]
            primary_name, secondary_name = arm_names
            content_arm = finding[arm_names[0]]
            program_arm = finding[arm_names[1]]
            content_chain = parse_chain(content_arm["chain"])
            program_chain = parse_chain(program_arm["chain"])
            content_old_chain = content_arm["chain"]
            program_old_chain = program_arm["chain"]
            content_old_count = content_arm["birth_count"]
            program_old_count = program_arm["birth_count"]
        else:
            assert label == TERMINAL_PRODUCT
            source = "NL52"
            primary_name = "none"
            secondary_name = "none"
            content_chain = []
            program_chain = []
            content_old_chain = ""
            program_old_chain = ""
            content_old_count = 0
            program_old_count = 0
        classification = classify_relay(
            label, content_chain, program_chain, natural_after[label]
        )
        summary = next(row for row in usage_summary if row["phase"] == label)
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
            primary_restore_name=primary_name,
            primary_restore_birth_count=content_old_count,
            primary_restore_chain=content_old_chain,
            secondary_restore_name=secondary_name,
            secondary_restore_birth_count=program_old_count,
            secondary_restore_chain=program_old_chain,
            downstream_natural_count=len(natural_after[label]),
            direct_material_links=sum(
                row["from_label"] == label for row in material_links
            ),
            direct_material_addresses="|".join(sorted({
                str(row["source_address"]) for row in material_links
                if row["from_label"] == label
            })),
            classification=classification,
            source=source,
        ))

    run_rows = [natural] + [
        result_by_run[name][0] for name in result_by_run
        if name != "natural_full_replay"
    ]

    outcome = dict(
        experiment="NL52 seven necessary content-product relays in a fixed G2 history",
        machine_modified=False,
        scope=(
            "One fixed external tape replayed from tick zero with a blank 44-cell "
            "program. U1, ISA, TTL, capacity, gate and lease are frozen. The only "
            "natural change is the external input; counterfactual arms edit full "
            "state snapshots and are diagnostic, not natural histories."
        ),
        tape=dict(
            length=len(TAPE),
            sha=sha256(TAPE.encode()).hexdigest(),
            segments=[
                (0, S32, "NL51 fixed tape through UID32 birth"),
                (S32 + 1, S37, "四"),
                (S37 + 1, S39, "八"),
                (S39 + 1, LIMIT - 1, "往"),
            ],
        ),
        natural_full_replay=natural,
        terminal=dict(
            last_birth=natural_seals[-1]["tick"],
            last_uid=natural_seals[-1]["child"],
            end_nodes=natural["end_nodes"],
            end_live=natural["end_live"],
            observed_through=LIMIT - 1,
            post_last_birth_seals=sum(row["tick"] > S42 for row in natural_seals),
        ),
        seal_chain=natural_seals,
        product_chain=natural_products,
        product_usage=usage_summary,
        product_reads=usage_rows,
        relays=relay_rows,
        material_links=material_links,
        snapshot_restore_checks=restore_checks,
        interventions=list(arm_meta.values()),
        arms={name: arm_record(result_by_run[name][0])
              for name in result_by_run if name != "natural_full_replay"},
        verdict=dict(
            necessary_content_relay_count=7,
            necessary_content_relays=list(NECESSARY_RELAYS),
            path_changing_controls=list(PATH_CHANGING_CONTROLS),
            terminal_product_without_successor=TERMINAL_PRODUCT,
            seven_sequential_causal_relays=1,
            direct_material_relay_links=len(material_links),
            direct_material_relays=[
                f"{label}->{next_label}"
                for label, next_label in (("P10", "P11"), ("P11", "P12"))
                if any(row["from_label"] == label and row["to_label"] == next_label
                       for row in material_links)
            ],
            stage9_status="limited_established",
            stage9_upgrade=1,
            stage9_scope=(
                "One fixed deterministic history. The seven necessary relay "
                "edges form a finite recursive organization, not a universal "
                "over all inputs and not an open-ended process."
            ),
            stage9_independent_history_reproduction=0,
            stage10_open_evolution=0,
            chain_terminates_after_uid42=1,
            reason=(
                "P3, P5, P7, P8, P10, P11 and P12 each retain a content product "
                "in the next generation, the child actually reads product cells, "
                "and restoring the content cells removes the later production "
                "chain. P4, P6 and P9 are path-changing controls, not necessary "
                "relays. P13 is a product with no successor. The resulting seven "
                "necessary relays are a limited recursive accumulation witness. "
                "The natural chain still ends at UID42 and has no live node at "
                "899999, so this does not establish open evolution."
            ),
        ),
        evidence_boundary=[
            "The tape was extended by fixed external segments after UID32; it is historical, not universal over all inputs.",
            "The P3/P5/P7 arms were established in NL51 and their no-live end states there were checked before extension; NL52 recomputes their product usage in the full history.",
            "P4, P6 and P9 are path-changing controls; their counterfactual branches can still produce seals.",
            "P9's content restoration produces a different three-seal path rather than the natural chain, so it is not counted as a necessary relay.",
            "P13's products are read but have no later seal; it is not a relay to a successor.",
            "Counterfactual arms edit full-state snapshots and are diagnostic interventions, not natural histories.",
            "44/44 coverage is same-address source coverage, not fitness.",
            "The stage-9 upgrade is limited to this fixed history; independent-history reproduction and open evolution remain open.",
        ],
    )

    tables = {
        "seals": natural_seals,
        "products": natural_products,
        "product_reads": usage_rows,
        "relays": relay_rows,
        "material_links": material_links,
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
        "relays": [
            (row["label"], row["classification"],
             row["primary_restore_name"], row["primary_restore_birth_count"])
            for row in relay_rows
        ],
        "verdict": outcome["verdict"],
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
