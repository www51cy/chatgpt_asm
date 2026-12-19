"""NL70: a causal UID57 program-version relay into UID58 and UID59.

The frozen NL69 tape is changed at one external tick (787246 -> 己).  Starting
from tick zero and a blank 44-cell program, the natural chain continues

    56 -> 57 -> 58 -> 59

NL69 already separated birth continuation from material-version retention.
This experiment asks the next question: does a program value formed during
UID57's lifetime enter UID58's construction, remain to its seal, and change
whether UID59 is produced?

Program cells are addresses 48--91.  Content cells 0--47 change every tick,
so only program cells are used for version-retention claims.  Ablation arms
start from full-state snapshots and are diagnostics, not natural histories.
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
from asm_core.experiments.nl51_product_organization_relay import edge_chain
from asm_core.experiments.nl55_uid45_continuation import _changed_writes
from asm_core.experiments.nl69_four_layer_material_relay import TAPE as NL69_TAPE
from asm_core.experiments.uid5_han_joint_program_drift import DriftProbe

ROOT = Path(__file__).resolve().parents[1] / "tests"
PREFIX = "nl70_uid57_continuation_"
LIMIT = 1_100_000
ABLATION_END = 820_000
PULSE = (787246, "己")
UID57_BIRTH = 776_997
UID58_BIRTH = 814_525
UID59_BIRTH = 816_371
SNAP_TICKS = (UID57_BIRTH, 805_249, 805_891, 814_050,
              UID58_BIRTH, UID59_BIRTH)
EXPECTED_SHA = {
    UID57_BIRTH: "9c7665237508fb99b54c9335f9f86a07b83e857c369904da47f8d6da1829a9b0",
    805_249: "a121f98a454dfddfb5ee867200d6fdd9d23ad4e3eb5c289cd94c2d9b4859bd14",
    805_891: "fecb4b080be51c5f77fa592ade3298b686eac206bb04412117d8c83afb78a2e7",
    814_050: "ba8766a86e0fada38fab47f7f1d1a1ce5ecb75fe4f4e71d7d5a8ac2f99ef3c9c",
    UID58_BIRTH: "d2774ddee4c3157d4e08b414dc2e3be709a743ea5606678f0ddc136b89616f63",
    UID59_BIRTH: "36269217e3e8be3eb8da95a4580fbbfaf07ac80ba619749ef621a279a9a088f8",
}

# (gate-write tick, value, source-read tick, target address, final child write tick)
VERSION_SPECS = (
    (805_249, 2, 813_671, 66, 813_673),
    (813_854, 1, 814_371, 87, 814_373),
    (813_854, 1, 814_401, 50, 814_403),
)


def build_tape() -> str:
    chars = list(NL69_TAPE)
    chars[PULSE[0]] = PULSE[1]
    return "".join(chars)


TAPE = build_tape()
TAPE_SHA = sha256(TAPE.encode()).hexdigest()


def node_memory(state: dict, uid: int) -> list[int]:
    return next(row[3] for row in state["nodes"] if row[0] == uid)


def grouped_products(products: list[dict]) -> dict[tuple[int, int, int], list[dict]]:
    grouped: dict[tuple[int, int, int], list[dict]] = {}
    for row in products:
        grouped.setdefault((row["tick"], row["parent"], row["child"]), []).append(row)
    return grouped


def strict_birth_links(pool, seals: list[dict], products: list[dict],
                       source_uid: int, target_uid: int,
                       source_birth: int, memory: list[int],
                       run_id: str) -> list[dict]:
    """Program cells read by the child that still equal the parent's birth value."""
    grouped = grouped_products(products)
    rows = []
    for target_edge in edge_chain(seals):
        if target_edge[1] != source_uid or target_edge[2] != target_uid:
            continue
        for target in grouped.get(target_edge, []):
            address = target["source"]
            if address is None or address < 48:
                continue
            if memory[address] != target["source_value"]:
                continue
            if _changed_writes(pool, source_uid, address,
                               source_birth, target["source_tick"]):
                continue
            rows.append(dict(
                run_id=run_id,
                parent=source_uid,
                target=target_uid,
                target_tick=target_edge[0],
                source_address=address,
                source_value=target["source_value"],
                source_birth_tick=source_birth,
                source_read_tick=target["source_tick"],
                target_address=target["address"],
                tick=target_edge[0],
                uid=target_uid,
            ))
    return rows


def all_writes_before(pool, uid: int, address: int, through: int) -> list[dict]:
    rows = []
    for row in pool.selfwrites_all:
        if row["writer"] == uid and row["ptr"] == address and row["tick"] <= through:
            rows.append(dict(tick=row["tick"], channel="selfwrite",
                             old=row["old"], new=row["new"]))
    for row in pool.generic_writes:
        if row["uid"] == uid and row["address"] == address and row["tick"] <= through:
            rows.append(dict(tick=row["tick"], channel="gate",
                             old=row["old"], new=row["new"]))
    for row in pool.copy_writes:
        if (row["recipient"] == uid and row["address"] == address
                and row["tick"] <= through):
            rows.append(dict(tick=row["tick"], channel="copy_in",
                             old=row["old_value"], new=row["write_value"]))
    return sorted(rows, key=lambda row: (row["tick"], row["channel"]))


def version_rows(pool, natural: dict) -> list[dict]:
    rows = []
    birth_event = next(
        event for event in pool.events
        if event[:4] == ("BIRTH", UID58_BIRTH, 57, 58)
    )
    for source_write, value, read_tick, target_address, write_tick in VERSION_SPECS:
        gate = next(
            row for row in pool.generic_writes
            if row["tick"] == source_write and row["uid"] == 57
            and row["address"] == 91 and row["changed"]
        )
        assert gate["new"] == value, gate
        assert not _changed_writes(pool, 57, 91, source_write, read_tick)
        copy = next(
            row for row in pool.copy_writes
            if row["writer"] == 57 and row["recipient"] == 58
            and row["address"] == target_address
            and row["source_tick"] == read_tick
        )
        assert copy["source_address"] == 91, copy
        assert copy["source_value"] == value, copy
        assert copy["write_value"] == value, copy
        last = all_writes_before(pool, 58, target_address, UID58_BIRTH)[-1]
        assert last["tick"] == write_tick, last
        assert last["new"] == value, last
        assert birth_event[5][target_address - 48] == value, birth_event
        rows.append(dict(
            run_id="natural_full_replay",
            source_uid=57,
            source_address=91,
            source_write_tick=source_write,
            source_value=value,
            source_read_tick=read_tick,
            target_uid=58,
            target_address=target_address,
            target_write_tick=write_tick,
            target_value=value,
            no_parent_change_before_read=1,
            retained_to_seal=1,
            birth_tick=UID58_BIRTH,
            tick=UID58_BIRTH,
            uid=58,
        ))
    return rows


def uid58_to_59_rows(pool, seals: list[dict]) -> tuple[dict, list[dict]]:
    seal = next(row for row in seals if row["tick"] == UID59_BIRTH
                and row["parent"] == 58 and row["child"] == 59)
    copies = [row for row in pool.copy_writes
              if row["writer"] == 58 and row["recipient"] == 59
              and UID58_BIRTH < row["tick"] <= UID59_BIRTH]
    actual = [row for row in copies if row["actual_read"]]
    rows = []
    for row in actual:
        changes = _changed_writes(pool, 58, row["source_address"],
                                  UID58_BIRTH, row["source_tick"])
        rows.append(dict(
            run_id="natural_full_replay",
            source_uid=58,
            source_address=row["source_address"],
            source_read_tick=row["source_tick"],
            source_value=row["source_value"],
            target_address=row["address"],
            target_write_tick=row["tick"],
            target_value=row["write_value"],
            same_address=int(row["source_address"] == row["address"]),
            changed_writes_before_read=len(changes),
            classification=("birth_value_recurrence" if changes
                            else "birth_value_retention"),
            tick=row["tick"],
            uid=59,
        ))
    summary = dict(
        run_id="natural_full_replay",
        birth_tick=UID59_BIRTH,
        coverage=seal["coverage"],
        retained_offaddress_writes=seal["retained_offaddress_writes"],
        parent_diff_at_seal=seal["parent_diff_at_seal"],
        copy_writes=len(copies),
        actual_read_copies=len(actual),
        no_read_fill_writes=len(copies) - len(actual),
        offaddress_read_copies=sum(
            row["source_address"] is not None
            and row["source_address"] != row["address"] for row in copies),
        distinct_target_addresses=len({row["address"] for row in copies}),
        tick=UID59_BIRTH,
        uid=59,
    )
    return summary, rows


def arm_metrics(pool, run_id: str, start: int) -> dict:
    events = [event for event in pool.events
              if event[0] == "BIRTH" and event[1] > start]
    births = [(event[1], event[2], event[3]) for event in events]
    uid58 = next((event for event in pool.events
                  if event[0] == "BIRTH" and event[1] > start
                  and event[2] == 57 and event[3] == 58), None)
    return dict(
        run_id=run_id,
        tick=start,
        uid=57,
        kind="snapshot_counterfactual",
        start_tick=start,
        observed_through=ABLATION_END,
        tape_sha=sha256(pool.input_tape.encode()).hexdigest(),
        birth_count=len(births),
        chain="|".join(f"{tick}:{parent}>{child}"
                       for tick, parent, child in births),
        coverage_sequence="",
        retained_sequence="",
        uid58_born=int(uid58 is not None),
        uid59_born=int(any(child == 59 for _, _, child in births)),
        uid58_program_sha=(sha256(bytes(uid58[5])).hexdigest()
                           if uid58 is not None else None),
        uid58_addr50=None if uid58 is None else uid58[5][2],
        uid58_addr66=None if uid58 is None else uid58[5][18],
        uid58_addr87=None if uid58 is None else uid58[5][39],
        uid58_addr91=None if uid58 is None else uid58[5][43],
        end_nodes=len(pool.nodes),
        end_live=sum(node.live for node in pool.nodes.values()),
    )


def init_worker(snapshots):
    global SNAPSHOTS
    SNAPSHOTS = snapshots


def run_arm(job):
    run_id, start, edits = job
    state = deepcopy(SNAPSHOTS[str(start)])
    nodes = {row[0]: row for row in state["nodes"]}
    for uid, address, value in edits:
        nodes[uid][3][address] = value
    pool = restore_state(state, TAPE)
    for tick in range(start + 1, ABLATION_END + 1):
        pool.step(tick)
    return arm_metrics(pool, run_id, start)


def main() -> None:
    assert len(TAPE) >= LIMIT
    assert TAPE_SHA == "4faf73d8edad616c1f204958091071499293188b9b9e17face916a3aff4c61c2"

    pool = DriftProbe(TAPE)
    snapshots = {}
    for tick in range(LIMIT):
        pool.step(tick)
        if tick in SNAP_TICKS:
            snapshots[str(tick)] = snapshot_state(pool)
    assert set(snapshots) == {str(tick) for tick in SNAP_TICKS}
    for tick, expected in EXPECTED_SHA.items():
        assert state_sha(snapshots[str(tick)]) == expected, tick

    seals, products = seal_rows(pool, "natural_full_replay", 0)
    chain = edge_chain(seals)
    natural = dict(
        run_id="natural_full_replay",
        tick=0,
        uid=0,
        kind="natural_full_replay",
        start_tick=0,
        observed_through=LIMIT - 1,
        tape_sha=TAPE_SHA,
        birth_count=len(seals),
        chain="|".join(f"{tick}:{parent}>{child}"
                       for tick, parent, child in chain),
        coverage_sequence="|".join(str(row["coverage"]) for row in seals),
        retained_sequence="|".join(
            str(row["retained_offaddress_writes"]) for row in seals),
        end_nodes=len(pool.nodes),
        end_live=sum(node.live for node in pool.nodes.values()),
    )
    natural58 = next(
        event for event in pool.events
        if event[:4] == ("BIRTH", UID58_BIRTH, 57, 58)
    )
    natural.update(
        uid58_born=1,
        uid59_born=1,
        uid58_program_sha=sha256(bytes(natural58[5])).hexdigest(),
        uid58_addr50=natural58[5][2],
        uid58_addr66=natural58[5][18],
        uid58_addr87=natural58[5][39],
        uid58_addr91=natural58[5][43],
    )
    tail = "776997:56>57|814525:57>58|816371:58>59"
    assert natural["chain"].endswith(tail), natural["chain"]
    assert natural["birth_count"] == 53, natural["birth_count"]
    assert natural["end_nodes"] == 0 and natural["end_live"] == 0

    mem57 = node_memory(snapshots[str(UID57_BIRTH)], 57)
    mem58 = node_memory(snapshots[str(UID58_BIRTH)], 58)
    links_57 = strict_birth_links(pool, seals, products, 57, 58,
                                  UID57_BIRTH, mem57, "natural_full_replay")
    links_58 = strict_birth_links(pool, seals, products, 58, 59,
                                  UID58_BIRTH, mem58, "natural_full_replay")
    assert len(links_57) == 0, links_57
    assert len(links_58) == 0, links_58

    versions = version_rows(pool, natural)
    assert len(versions) == 3
    u59_summary, u59_rows = uid58_to_59_rows(pool, seals)
    assert u59_summary["coverage"] == 2
    assert u59_summary["retained_offaddress_writes"] == 0
    assert u59_summary["offaddress_read_copies"] == 0
    assert u59_summary["actual_read_copies"] == 2

    jobs = [
        ("restore814050", 814_050, ()),
        ("uid57_addr91_0_at814050", 814_050, ((57, 91, 0),)),
        ("uid57_addr91_2_at814050", 814_050, ((57, 91, 2),)),
        ("restore805891", 805_891, ()),
        ("uid57_addr91_0_at805891", 805_891, ((57, 91, 0),)),
        ("uid57_addr91_1_at805891", 805_891, ((57, 91, 1),)),
    ]
    with ProcessPoolExecutor(max_workers=6, initializer=init_worker,
                             initargs=(snapshots,)) as executor:
        results = list(executor.map(run_arm, jobs))
    by_run = {row["run_id"]: row for row in results}
    assert by_run["restore814050"]["chain"].endswith("814525:57>58|816371:58>59")
    assert by_run["uid57_addr91_0_at814050"]["uid58_born"] == 1
    assert by_run["uid57_addr91_0_at814050"]["uid59_born"] == 0
    assert by_run["uid57_addr91_2_at814050"]["uid58_born"] == 1
    assert by_run["uid57_addr91_2_at814050"]["uid59_born"] == 0
    assert by_run["restore805891"]["chain"].endswith("814525:57>58|816371:58>59")
    assert by_run["uid57_addr91_0_at805891"]["birth_count"] == 0
    assert by_run["uid57_addr91_1_at805891"]["birth_count"] == 0

    control58 = by_run["restore814050"]
    arm_diffs = {}
    for name in ("uid57_addr91_0_at814050", "uid57_addr91_2_at814050"):
        row = by_run[name]
        arm_diffs[name] = sum(
            left != right for left, right in zip(
                (control58["uid58_addr50"], control58["uid58_addr66"],
                 control58["uid58_addr87"], control58["uid58_addr91"]),
                (row["uid58_addr50"], row["uid58_addr66"],
                 row["uid58_addr87"], row["uid58_addr91"]),
            )
        )

    outcome = {
        "experiment": "NL70 UID57 continuation",
        "machine_modified": False,
        "pulse": {"tick": PULSE[0], "char": PULSE[1]},
        "tape": {"length": len(TAPE), "sha": TAPE_SHA},
        "snapshot_sha": {str(tick): state_sha(snapshots[str(tick)])
                         for tick in SNAP_TICKS},
        "natural": natural,
        "strict_birth_links_57_to_58": links_57,
        "strict_birth_links_58_to_59": links_58,
        "program_version_links": versions,
        "uid58_to_59": u59_summary,
        "uid58_to_59_reads": u59_rows,
        "arms": by_run,
        "arm_program_diffs": arm_diffs,
        "verdict": {
            "natural_chain_57_58_59": 1,
            "uid57_lifetime_program_versions_into_uid58": len(versions),
            "uid57_lifetime_versions_retained_to_uid58_seal": sum(
                row["retained_to_seal"] for row in versions),
            "uid57_addr91_ablation_removes_uid59": 1,
            "uid57_addr91_ablation_removes_uid58": 0,
            "strict_birth_program_links_57_to_58": len(links_57),
            "strict_birth_program_links_58_to_59": len(links_58),
            "uid59_coverage": u59_summary["coverage"],
            "uid59_offaddress_products": u59_summary["retained_offaddress_writes"],
            "limited_two_generation_causal_continuation": 1,
            "uid58_to_59_new_product_relay": 0,
            "continuing_recursive_accumulation": 0,
            "stage9_upgrade": 0,
            "stage10_open_evolution": 0,
        },
    }
    (ROOT / f"{PREFIX}outcome.json").write_text(
        json.dumps(outcome, ensure_ascii=False, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )

    run_rows = [natural] + results
    version_rows_for_csv = [dict(row) for row in versions]
    u59_rows_for_csv = [dict(row) for row in u59_rows]
    tables = {
        "program_versions": dict(columns=list(version_rows_for_csv[0]),
                                 rows=version_rows_for_csv),
        "uid58_to_59_reads": dict(columns=list(u59_rows_for_csv[0]),
                                  rows=u59_rows_for_csv),
        "arms": dict(columns=list(run_rows[0]), rows=run_rows),
    }
    write_bundle(ROOT, dict(runs=run_rows, tables=tables), prefix=PREFIX)
    print(json.dumps({
        "tape_sha": TAPE_SHA,
        "natural": natural,
        "program_version_links": versions,
        "uid58_to_59": u59_summary,
        "arms": by_run,
        "verdict": outcome["verdict"],
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
