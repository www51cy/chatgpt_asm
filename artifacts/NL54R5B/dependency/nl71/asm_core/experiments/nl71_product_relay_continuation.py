"""NL71: a retained program product from UID58 changes UID59 and production.

NL70 ended with a finite 57 -> 58 -> 59 chain but no UID58 -> UID59
off-address program product.  NL71 changes only the external tape after the
UID58 birth snapshot:

    814526..816048  妉
    816049..end     夂

Starting at tick zero with a blank 44-cell program, UID58 constructs UID59
using seven off-address program writes at addresses 85--91.  UID59 reads two
of those retained values before it seals UID60, and the same fixed tape then
continues through UID61 and UID62.

The strict read rule uses the post-instruction register value.  This matters:
``TraceCombined.trace['reg']`` is the pre-instruction register, not the value
loaded by READ or LOAD.  A read counts only when its post-instruction value
equals the retained product value and no changed write to that address occurs
between the child's birth and the read.

Snapshot ablations are diagnostics, not natural histories.  Addresses 48--91
are program cells; an edited cell can affect both data reads and instruction
fetch.  The ablation establishes cell-level causal dependence, not a pure
data-read effect.
"""
from __future__ import annotations

import json
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from copy import deepcopy
from hashlib import sha256
from pathlib import Path

from asm_core.csv_export import write_bundle
from asm_core.experiments.nl15_full_state_panel_audit import (
    restore_state, snapshot_state, state_sha,
)
from asm_core.experiments.nl50_g2_two_stage_product_relay import seal_rows
from asm_core.experiments.nl51_product_organization_relay import edge_chain
from asm_core.experiments.nl55_uid45_continuation import _changed_writes
from asm_core.experiments.nl70_uid57_continuation import TAPE as NL70_TAPE
from asm_core.experiments.uid5_han_joint_program_drift import DriftProbe

ROOT = Path(__file__).resolve().parents[1] / "tests"
PREFIX = "nl71_product_relay_continuation_"
LIMIT = 1_100_000
PREFIX_START = 814_526
UID58_BIRTH = 814_525
UID59_BIRTH = 816_048
UID59_AFTER = UID59_BIRTH + 1
SNAP_TICKS = (UID58_BIRTH, UID59_BIRTH)

EXPECTED_TAIL = (
    (814_525, 57, 58),
    (816_048, 58, 59),
    (829_810, 59, 60),
    (835_728, 59, 61),
    (859_532, 60, 62),
)
EXPECTED_CONTROL = "829810:59>60|835728:59>61|859532:60>62"
EXPECTED_PRODUCT_ADDRESSES = tuple(range(85, 92))
EXPECTED_STRICT_READS = 49
EXPECTED_READ_ADDRESSES = {89: 29, 90: 20}
EXPECTED_SNAPSHOT_SHA = {
    UID58_BIRTH: "d2774ddee4c3157d4e08b414dc2e3be709a743ea5606678f0ddc136b89616f63",
    UID59_BIRTH: "a987906836771bc8e0c2588e501733d2b4a5b088d5200966ca5ac35f092601d3",
}


class StrictReadProbe(DriftProbe):
    """DriftProbe that records the post-instruction value of READ and LOAD."""

    def _instr_loop(self, tick, order):
        for uid in order:
            before = len(self.trace)
            super()._instr_loop(tick, [uid])
            if len(self.trace) <= before:
                continue
            event = self.trace[-1]
            if event["op"] not in (1, 6):
                continue
            node = self.nodes.get(uid)
            event["read_value"] = node.reg if node is not None else None


def build_tape() -> str:
    chars = list(NL70_TAPE)
    chars[PREFIX_START:UID59_AFTER] = "妉" * (UID59_AFTER - PREFIX_START)
    chars[UID59_AFTER:LIMIT] = "夂" * (LIMIT - UID59_AFTER)
    return "".join(chars)


TAPE = build_tape()
TAPE_SHA = sha256(TAPE.encode()).hexdigest()


def actual_address(event: dict) -> int:
    if event["op"] == 6 and event["arg"] < 8:
        return event["arg"]
    return event["ptr"]


def node_memory(state: dict, uid: int) -> list[int]:
    return next(row[3] for row in state["nodes"] if row[0] == uid)


def program_products(products: list[dict], parent: int, child: int) -> list[dict]:
    return [
        row for row in products
        if row["parent"] == parent and row["child"] == child
        and row["address"] >= 48 and row["source"] != row["address"]
    ]


def address_reads(pool, reader: int, after: int, through: int,
                  product_values: dict[int, int], run_id: str) -> list[dict]:
    """All reads of product addresses, labelled by the strict retention rule."""
    rows = []
    for event in pool.trace:
        if event["uid"] != reader or not (after < event["tick"] <= through):
            continue
        if event["op"] not in (1, 6):
            continue
        address = actual_address(event)
        if address not in product_values:
            continue
        changes = _changed_writes(pool, reader, address, after, event["tick"])
        read_value = event.get("read_value")
        product_value = product_values[address]
        value_matches = int(read_value == product_value)
        strict = int(value_matches and not changes)
        rows.append(dict(
            run_id=run_id,
            tick=event["tick"],
            uid=reader,
            pc=event["pc"],
            op=event["op"],
            arg=event["arg"],
            ptr=event["ptr"],
            address=address,
            pre_reg=event["reg"],
            read_value=read_value,
            product_value=product_value,
            value_matches=value_matches,
            changed_writes_before_read=len(changes),
            strict_product_read=strict,
        ))
    return rows


def aggregated_product_rows(products: list[dict], reads: list[dict],
                            run_id: str) -> list[dict]:
    by_address: dict[int, list[dict]] = {}
    for row in reads:
        by_address.setdefault(row["address"], []).append(row)
    result = []
    for row in products:
        hits = sorted(by_address.get(row["address"], []),
                      key=lambda item: item["tick"])
        strict = [hit for hit in hits if hit["strict_product_read"]]
        first = hits[0] if hits else None
        first_strict = strict[0] if strict else None
        result.append(dict(
            run_id=run_id,
            tick=row["tick"],
            uid=row["uid"],
            parent=row["parent"],
            child=row["child"],
            address=row["address"],
            source=row["source"],
            source_op=row["source_op"],
            source_tick=row["source_tick"],
            source_value=row["source_value"],
            old_value=row["old_value"],
            new_value=row["new_value"],
            retained_to_seal=row["retained_to_seal"],
            address_read_hits=len(hits),
            strict_product_reads=len(strict),
            first_read_tick=first["tick"] if first else None,
            first_read_pc=first["pc"] if first else None,
            first_read_value=first["read_value"] if first else None,
            first_strict_read_tick=first_strict["tick"] if first_strict else None,
            first_strict_read_pc=first_strict["pc"] if first_strict else None,
            first_strict_read_value=(first_strict["read_value"]
                                     if first_strict else None),
        ))
    return result


def run_row(pool, run_id: str, start: int, kind: str,
            ablation: str = "") -> dict:
    seals, _ = seal_rows(pool, run_id, start)
    births = edge_chain(seals)
    return dict(
        run_id=run_id,
        tick=start,
        uid=59,
        kind=kind,
        start_tick=start,
        observed_through=LIMIT - 1,
        tape_sha=sha256(pool.input_tape.encode()).hexdigest(),
        birth_count=len(births),
        chain="|".join(f"{tick}:{parent}>{child}"
                       for tick, parent, child in births),
        coverage_sequence="|".join(str(row["coverage"]) for row in seals),
        retained_sequence="|".join(
            str(row["retained_offaddress_writes"]) for row in seals),
        uid60_born=sum(child == 60 for _, _, child in births),
        uid61_born=sum(child == 61 for _, _, child in births),
        uid62_born=sum(child == 62 for _, _, child in births),
        seals_44=sum(row["coverage"] == 44 for row in seals),
        end_nodes=len(pool.nodes),
        end_live=sum(node.live for node in pool.nodes.values()),
        ablation=ablation,
    )


def next_seal_for(chain: list[tuple[int, int, int]], uid: int,
                  after: int) -> int | None:
    ticks = [tick for tick, parent, _ in chain
             if parent == uid and tick > after]
    return min(ticks) if ticks else None


def relay_layer_rows(pool, products: list[dict],
                     chain: list[tuple[int, int, int]]) -> list[dict]:
    rows = []
    for tick, parent, child in chain:
        if parent < 58:
            continue
        edge_products = program_products(products, parent, child)
        values = {row["address"]: row["new_value"] for row in edge_products}
        next_seal = next_seal_for(chain, child, tick)
        through = next_seal if next_seal is not None else LIMIT - 1
        reads = address_reads(pool, child, tick, through, values,
                              "natural_full_replay")
        strict = [row for row in reads if row["strict_product_read"]]
        addresses = Counter(row["address"] for row in strict)
        rows.append(dict(
            run_id="natural_full_replay",
            tick=tick,
            uid=child,
            parent=parent,
            child=child,
            product_count=len(edge_products),
            products_retained=sum(row["retained_to_seal"]
                                  for row in edge_products),
            product_addresses="|".join(str(row["address"])
                                       for row in edge_products),
            read_window_end=through,
            next_seal_tick=next_seal,
            address_read_hits=len(reads),
            strict_product_reads=len(strict),
            strict_read_addresses="|".join(
                f"{address}:{count}" for address, count in sorted(addresses.items())),
        ))
    return rows


def init_worker(snapshot: dict) -> None:
    global SNAPSHOT
    SNAPSHOT = snapshot


def run_arm(job) -> dict:
    run_id, edits = job
    state = deepcopy(SNAPSHOT)
    nodes = {row[0]: row for row in state["nodes"]}
    for address, value in edits:
        nodes[59][3][address] = value
    pool = restore_state(state, TAPE)
    for tick in range(UID59_AFTER, LIMIT):
        pool.step(tick)
    return run_row(pool, run_id, UID59_AFTER,
                   "snapshot_counterfactual", run_id)


def main() -> None:
    assert len(TAPE) == LIMIT
    pool = StrictReadProbe(TAPE)
    snapshots: dict[str, dict] = {}
    for tick in range(LIMIT):
        pool.step(tick)
        if tick in SNAP_TICKS:
            snapshots[str(tick)] = snapshot_state(pool)
    assert set(snapshots) == {str(tick) for tick in SNAP_TICKS}
    actual_snapshot_sha = {tick: state_sha(snapshots[str(tick)])
                           for tick in SNAP_TICKS}
    assert actual_snapshot_sha == EXPECTED_SNAPSHOT_SHA, actual_snapshot_sha

    natural = run_row(pool, "natural_full_replay", 0, "natural_full_replay")
    seals, products = seal_rows(pool, "natural_full_replay", 0)
    chain = edge_chain(seals)
    assert tuple(chain[-len(EXPECTED_TAIL):]) == EXPECTED_TAIL, chain[-8:]
    assert natural["end_nodes"] == 0 and natural["end_live"] == 0

    b58 = next(tick for tick, parent, child in chain
               if parent == 57 and child == 58)
    b59 = next(tick for tick, parent, child in chain
               if parent == 58 and child == 59)
    s59 = next(tick for tick, parent, child in chain
               if parent == 59 and child == 60)
    assert (b58, b59, s59) == (UID58_BIRTH, UID59_BIRTH, 829_810)

    uid59_products = program_products(products, 58, 59)
    addresses = tuple(row["address"] for row in uid59_products)
    assert addresses == EXPECTED_PRODUCT_ADDRESSES, addresses
    assert all(row["retained_to_seal"] == 1 for row in uid59_products)
    assert all(row["source"] == 0 for row in uid59_products)
    assert all(row["source_value"] == 0 for row in uid59_products)
    assert all(row["new_value"] == 0 for row in uid59_products)

    mem59_at_birth = node_memory(snapshots[str(UID59_BIRTH)], 59)
    assert all(mem59_at_birth[address] == 0 for address in addresses)

    product_values = {row["address"]: row["new_value"]
                      for row in uid59_products}
    reads = address_reads(pool, 59, b59, s59, product_values,
                          "natural_full_replay")
    strict_reads = [row for row in reads if row["strict_product_read"]]
    strict_addresses = Counter(row["address"] for row in strict_reads)
    products_csv = aggregated_product_rows(
        uid59_products, reads, "natural_full_replay")
    assert len(reads) == 131, len(reads)
    assert len(strict_reads) == EXPECTED_STRICT_READS, len(strict_reads)
    assert dict(strict_addresses) == EXPECTED_READ_ADDRESSES, strict_addresses
    assert all(row["value_matches"] == 1 for row in strict_reads)
    assert all(row["changed_writes_before_read"] == 0 for row in strict_reads)
    assert sum(row["strict_product_reads"] for row in products_csv) == 49
    assert sum(row["address_read_hits"] for row in products_csv) == 131

    layers = relay_layer_rows(pool, products, chain)
    layers_by_edge = {(row["parent"], row["child"]): row for row in layers}
    first_layer = layers_by_edge[(58, 59)]
    assert first_layer["strict_product_reads"] == 49
    assert first_layer["product_count"] == 7
    second_layer_reads = sum(
        row["strict_product_reads"] for row in layers
        if row["parent"] != 58)
    assert second_layer_reads == 0, layers

    jobs = [("control", ())]
    jobs.extend(
        (f"uid59_addr{address}_{value}", ((address, value),))
        for address in EXPECTED_PRODUCT_ADDRESSES for value in (1, 2)
    )
    jobs.extend((
        ("all_products_1", tuple((address, 1)
                                 for address in EXPECTED_PRODUCT_ADDRESSES)),
        ("all_products_2", tuple((address, 2)
                                 for address in EXPECTED_PRODUCT_ADDRESSES)),
    ))
    with ProcessPoolExecutor(max_workers=12, initializer=init_worker,
                             initargs=(snapshots[str(UID59_BIRTH)],)) as executor:
        arms = list(executor.map(run_arm, jobs))
    by_run = {row["run_id"]: row for row in arms}

    control = by_run["control"]
    assert control["chain"] == EXPECTED_CONTROL, control
    assert control["coverage_sequence"] == "44|44|44", control
    assert control["retained_sequence"] == "0|0|0", control
    preserve = (
        "uid59_addr85_2", "uid59_addr86_1", "uid59_addr86_2",
        "uid59_addr87_1", "uid59_addr87_2", "uid59_addr89_1",
        "uid59_addr89_2", "uid59_addr91_1",
    )
    remove = (
        "uid59_addr85_1", "uid59_addr88_1", "uid59_addr88_2",
        "uid59_addr90_1", "uid59_addr90_2", "uid59_addr91_2",
    )
    assert all(by_run[name]["chain"] == EXPECTED_CONTROL for name in preserve)
    assert all(by_run[name]["birth_count"] == 0 for name in remove)
    assert by_run["all_products_1"]["chain"] == "817570:59>60"
    assert by_run["all_products_1"]["birth_count"] == 1
    assert by_run["all_products_2"]["birth_count"] == 0
    assert all(row["end_live"] == 0 for row in arms)

    outcome = dict(
        experiment="NL71 retained UID58 product relay and continuation",
        machine_modified=False,
        tape=dict(
            length=len(TAPE),
            sha=TAPE_SHA,
            segments=[
                (0, PREFIX_START - 1, "NL70 prefix"),
                (PREFIX_START, UID59_BIRTH, "妉"),
                (UID59_AFTER, LIMIT - 1, "夂"),
            ],
        ),
        snapshot_sha={str(tick): value
                      for tick, value in actual_snapshot_sha.items()},
        natural=natural,
        uid58_to_uid59_products=products_csv,
        uid59_product_reads=reads,
        relay_layers=layers,
        arms=by_run,
        verdict=dict(
            natural_chain_57_to_62=1,
            uid58_to_uid59_program_products=len(uid59_products),
            uid58_to_uid59_products_retained=sum(
                row["retained_to_seal"] for row in uid59_products),
            product_address_read_hits=len(reads),
            strict_product_reads=len(strict_reads),
            strict_product_read_addresses=dict(strict_addresses),
            product_cell_ablation_changes_continuation=1,
            data_read_effect_isolated=0,
            natural_continuation_through_uid60=1,
            natural_continuation_through_uid61=1,
            natural_continuation_through_uid62=1,
            second_layer_strict_product_reads=second_layer_reads,
            finite_causal_product_relay=1,
            continuing_recursive_accumulation=0,
            stage9_upgrade=0,
            stage10_open_evolution=0,
        ),
        evidence_boundary=[
            "The 妉/夂 tape is a fixed finite candidate, not a universal input property.",
            "The natural arm starts at tick zero with an empty 44-cell program and runs to tick 1,099,999.",
            "Strict reads use the post-instruction register; trace['reg'] is the pre-instruction register and is not used as the read value.",
            "A product read counts only when its post-instruction value equals the product value and no changed write to that address occurs before the read.",
            "Program products are addresses 48--91; content cells 0--47 are excluded from retention claims.",
            "Snapshot ablation edits program cells 85--91 at UID59 birth; it proves cell-level causal dependence, not a pure data-read effect.",
            "The chain ends at UID62 with no live nodes; no second-layer program product or continuing recursive accumulation is established.",
            "The fixed input was selected under prior history; this is a conditional natural witness, not evidence of universal evolvability.",
        ],
    )
    (ROOT / f"{PREFIX}outcome.json").write_text(
        json.dumps(outcome, ensure_ascii=False, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )

    run_rows = [natural] + arms
    tables = {
        "seals": dict(columns=list(seals[0]), rows=seals),
        "products": dict(columns=list(products_csv[0]), rows=products_csv),
        "product_reads": dict(columns=list(reads[0]), rows=reads),
        "relay_layers": dict(columns=list(layers[0]), rows=layers),
        "arms": dict(columns=list(run_rows[0]), rows=run_rows),
    }
    write_bundle(ROOT, dict(runs=run_rows, tables=tables), prefix=PREFIX)
    print(json.dumps({
        "tape_sha": TAPE_SHA,
        "natural": natural,
        "products": len(uid59_products),
        "address_read_hits": len(reads),
        "strict_reads": len(strict_reads),
        "strict_read_addresses": dict(strict_addresses),
        "relay_layers": layers,
        "arms": {
            name: {"chain": row["chain"], "birth_count": row["birth_count"]}
            for name, row in by_run.items()
        },
        "verdict": outcome["verdict"],
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
