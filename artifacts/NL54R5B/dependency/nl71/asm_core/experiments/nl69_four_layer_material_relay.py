"""NL69: four consecutive material relays in a frozen U1 history.

The tape extends NL68 with two fixed external pulses.  From tick zero and an
empty 44-cell program the natural chain is:

    51 -> 52 -> 53 -> 54 -> 56 -> 57

The branch 53 -> 55 is also present and is kept separate.  A program relay is
counted only when the target write reads a program value retained in the parent
at birth, with no changed write covering that cell before the read.

Program cells (addresses 48--91) are mutated only by logged writes, so a
same-value program read can be checked as a retained version.  Content cells
(addresses 0--47) are advanced by the state law every tick.  A content read is
therefore reported only as a birth-value recurrence or a causal input, never as
continuous retention.  The two relations are reported separately.

Two source-cell ablations test the new layers.  They restore/alter one cell in
a full-state snapshot and are diagnostics, not natural histories.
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
from asm_core.experiments.nl68_uid54_deadend_rescue import TAPE as NL68_TAPE
from asm_core.experiments.uid5_han_joint_program_drift import DriftProbe

ROOT = Path(__file__).resolve().parents[1] / "tests"
PREFIX = "nl69_four_layer_material_relay_"
LIMIT = 1_100_000
UID54_BIRTH = 741556
UID56_BIRTH = 774942
UID57_BIRTH = 776997
PULSES = ((770001, "1"), (776221, "壬"))
SNAPSHOT_TICKS = (738201, 739898, UID54_BIRTH, 765293, UID56_BIRTH)
SOURCE_SPECS = ((52, 738201), (53, 739898), (54, UID54_BIRTH),
                (55, 765293), (56, UID56_BIRTH))
SOURCE_EDGES = ((52, (738201, 51, 52)), (53, (739898, 52, 53)),
                (54, (741556, 53, 54)), (55, (765293, 53, 55)),
                (56, (774942, 54, 56)))


def build_tape() -> str:
    chars = list(NL68_TAPE)
    for tick, char in PULSES:
        chars[tick] = char
    return "".join(chars)


TAPE = build_tape()
TAPE_SHA = sha256(TAPE.encode()).hexdigest()


def grouped_products(products: list[dict]) -> dict:
    grouped: dict[tuple[int, int, int], list[dict]] = {}
    for row in products:
        grouped.setdefault((row["tick"], row["parent"], row["child"]), []).append(row)
    return grouped


def strict_links_for(pool, seals: list[dict], grouped: dict,
                     source_uid: int, source_edge: tuple[int, int, int],
                     run_id: str) -> list[dict]:
    sources = [row for row in grouped.get(source_edge, [])
               if row["uid"] == source_uid]
    result = []
    for right in edge_chain(seals):
        if right[1] != source_uid:
            continue
        for target in grouped.get(right, []):
            if target["source"] is None:
                continue
            for source in sources:
                if source["address"] < 48:
                    continue
                if (source["address"] != target["source"]
                        or source["new_value"] != target["source_value"]):
                    continue
                if _changed_writes(pool, source_uid, source["address"],
                                   source["tick"], target["source_tick"]):
                    continue
                result.append(dict(
                    run_id=run_id,
                    parent=source_uid,
                    target=right[2],
                    target_tick=right[0],
                    target_address=target["address"],
                    source_address=source["address"],
                    source_value=source["new_value"],
                    source_birth_tick=source_edge[0],
                    source_read_tick=target["source_tick"],
                ))
                break
    return result


def recurrence_links_for(pool, seals: list[dict], grouped: dict,
                         source_uid: int, source_tick: int,
                         memory: list[int], run_id: str) -> list[dict]:
    result = []
    for right in edge_chain(seals):
        if right[1] != source_uid:
            continue
        for target in grouped.get(right, []):
            if target["source"] is None:
                continue
            for address, value in enumerate(memory):
                if address != target["source"] or value != target["source_value"]:
                    continue
                result.append(dict(
                    run_id=run_id,
                    parent=source_uid,
                    target=right[2],
                    target_tick=right[0],
                    target_address=target["address"],
                    source_address=address,
                    source_value=value,
                    source_birth_tick=source_tick,
                    source_read_tick=target["source_tick"],
                ))
                break
    return result


def all_links(pool, seals: list[dict], products: list[dict],
              memories: dict[int, list[int]], run_id: str):
    grouped = grouped_products(products)
    strict = []
    recurrences = []
    for uid, source_edge in SOURCE_EDGES:
        strict.extend(strict_links_for(pool, seals, grouped, uid,
                                       source_edge, run_id))
    for uid, birth in SOURCE_SPECS:
        recurrences.extend(recurrence_links_for(
            pool, seals, grouped, uid, birth, memories[uid], run_id))
    return strict, recurrences


def link_counts(links: list[dict]) -> dict[str, int]:
    counts: dict[str, int] = {}
    for link in links:
        key = f"{link['parent']}->{link['target']}"
        counts[key] = counts.get(key, 0) + 1
    return counts


def node_memory(state: dict, uid: int) -> list[int]:
    return next(row[3] for row in state["nodes"] if row[0] == uid)


def metrics(pool, run_id: str, start: int,
            memories: dict[int, list[int]], compute_links: bool = True):
    seals, products = seal_rows(pool, run_id, start)
    if compute_links:
        strict, recurrences = all_links(
            pool, seals, products, memories, run_id)
    else:
        strict, recurrences = [], []
    chain = edge_chain(seals)
    strict_counts = link_counts(strict)
    recurrence_counts = link_counts(recurrences)
    row = dict(
        run_id=run_id,
        tick=start,
        uid=0,
        kind="natural_full_replay" if start == 0 else "snapshot_counterfactual",
        start_tick=start,
        observed_through=LIMIT - 1,
        tape_sha=sha256(pool.input_tape.encode()).hexdigest(),
        birth_count=len(seals),
        chain="|".join(f"{tick}:{parent}>{child}"
                       for tick, parent, child in chain),
        coverage_sequence="|".join(str(item["coverage"]) for item in seals),
        retained_sequence="|".join(
            str(item["retained_offaddress_writes"]) for item in seals),
        strict_program_link_counts=json.dumps(
            strict_counts, sort_keys=True, separators=(",", ":")),
        birth_value_recurrence_counts=json.dumps(
            recurrence_counts, sort_keys=True, separators=(",", ":")),
        strict_program_total_links=len(strict),
        birth_value_recurrence_links=len(recurrences),
        end_nodes=len(pool.nodes),
        end_live=sum(node.live for node in pool.nodes.values()),
    )
    return row, strict, recurrences


def init_worker(states, memories):
    global STATES, MEMORIES
    STATES, MEMORIES = states, memories


def run_arm(job):
    run_id, start, edits = job
    state = deepcopy(STATES[str(start)])
    nodes = {row[0]: row for row in state["nodes"]}
    for uid, address, value in edits:
        nodes[uid][3][address] = value
    pool = restore_state(state, TAPE)
    for tick in range(start + 1, LIMIT):
        pool.step(tick)
    return metrics(pool, run_id, start, MEMORIES, compute_links=False)


def main() -> None:
    pool = DriftProbe(TAPE)
    snapshots = {}
    for tick in range(LIMIT):
        pool.step(tick)
        if tick in SNAPSHOT_TICKS:
            snapshots[str(tick)] = snapshot_state(pool)
    assert set(snapshots) == {str(tick) for tick in SNAPSHOT_TICKS}

    memories = {uid: node_memory(snapshots[str(tick)], uid)
                for uid, tick in SOURCE_SPECS}
    natural, strict_links, recurrence_links = metrics(
        pool, "natural_full_replay", 0, memories)
    expected_tail = (
        "738201:51>52|739898:52>53|741556:53>54|765293:53>55|"
        "774942:54>56|776997:56>57"
    )
    assert natural["chain"].endswith(expected_tail), natural["chain"]
    assert natural["birth_count"] == 51
    assert natural["end_nodes"] == 0 and natural["end_live"] == 0
    strict_counts = json.loads(natural["strict_program_link_counts"])
    recurrence_counts = json.loads(natural["birth_value_recurrence_counts"])
    assert strict_counts.get("52->53") == 2, strict_counts
    assert strict_counts.get("53->54", 0) == 0, strict_counts
    assert strict_counts.get("54->56", 0) == 0, strict_counts
    assert strict_counts.get("56->57", 0) == 0, strict_counts
    assert recurrence_counts.get("53->54") == 91, recurrence_counts
    assert recurrence_counts.get("54->56") == 2, recurrence_counts
    assert recurrence_counts.get("56->57") == 18, recurrence_counts

    jobs = [
        ("restore54", UID54_BIRTH, ()),
        ("uid54_addr1_old", UID54_BIRTH, ((54, 1, 0),)),
        ("restore56", UID56_BIRTH, ()),
        ("uid56_addr7_alt1", UID56_BIRTH, ((56, 7, 1),)),
        ("uid56_addr7_alt2", UID56_BIRTH, ((56, 7, 2),)),
    ]
    with ProcessPoolExecutor(max_workers=5, initializer=init_worker,
                             initargs=(snapshots, memories)) as executor:
        results = list(executor.map(run_arm, jobs))
    by_run = {row["run_id"]: (row, strict, recurrences)
              for row, strict, recurrences in results}
    assert by_run["restore54"][0]["chain"].endswith(
        "765293:53>55|774942:54>56|776997:56>57")
    assert by_run["restore56"][0]["chain"].endswith("776997:56>57")
    assert by_run["uid54_addr1_old"][0]["birth_count"] == 1
    assert "54>56" not in by_run["uid54_addr1_old"][0]["chain"]
    assert by_run["uid56_addr7_alt1"][0]["birth_count"] == 0
    assert by_run["uid56_addr7_alt2"][0]["birth_count"] == 0

    outcome = {
        "experiment": "NL69 four-layer material relay",
        "machine_modified": False,
        "base_tape": "NL68 fixed tape",
        "pulses": [{"tick": tick, "char": char} for tick, char in PULSES],
        "tape": {"length": len(TAPE), "sha": TAPE_SHA},
        "snapshot_sha": {tick: state_sha(state)
                         for tick, state in snapshots.items()},
        "natural": natural,
        "strict_links": strict_links,
        "birth_value_recurrence_links": recurrence_links,
        "arms": {name: row for name, (row, _, _) in by_run.items()},
        "verdict": {
            "birth_count": natural["birth_count"],
            "tail": expected_tail,
            "four_consecutive_natural_births": 1,
            "strict_program_same_value_links": {
                "52->53": strict_counts.get("52->53", 0),
                "53->54": strict_counts.get("53->54", 0),
                "54->56": strict_counts.get("54->56", 0),
                "56->57": strict_counts.get("56->57", 0),
            },
            "birth_value_recurrences": {
                "53->54": recurrence_counts.get("53->54", 0),
                "54->56": recurrence_counts.get("54->56", 0),
                "56->57": recurrence_counts.get("56->57", 0),
            },
            "four_consecutive_strict_direct_edges": 0,
            "consecutive_program_direct_edges": 0,
            "uid54_addr1_old_birth_count": by_run["uid54_addr1_old"][0]["birth_count"],
            "uid56_addr7_alt_birth_count": by_run["uid56_addr7_alt1"][0]["birth_count"],
            "continuing_recursive_accumulation": 0,
            "stage9_upgrade": 0,
            "stage10_open_evolution": 0,
        },
    }
    (ROOT / f"{PREFIX}outcome.json").write_text(
        json.dumps(outcome, ensure_ascii=False, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    run_rows = [natural] + [row for row, _, _ in results]
    strict_rows = [dict(link, tick=link["target_tick"], uid=link["target"])
                   for link in strict_links]
    recurrence_rows = [dict(link, tick=link["target_tick"], uid=link["target"])
                       for link in recurrence_links]
    tables = {
        "strict_links": dict(
            columns=list(strict_rows[0]) if strict_rows else [
                "run_id", "parent", "target", "target_tick", "target_address",
                "source_address", "source_value", "source_birth_tick",
                "source_read_tick", "tick", "uid"],
            rows=strict_rows,
        ),
        "birth_value_recurrence_links": dict(
            columns=list(recurrence_rows[0]) if recurrence_rows else [
                "run_id", "parent", "target", "target_tick", "target_address",
                "source_address", "source_value", "source_birth_tick",
                "source_read_tick", "tick", "uid"],
            rows=recurrence_rows,
        ),
        "arms": dict(
            columns=list(run_rows[0]),
            rows=run_rows,
        ),
    }
    write_bundle(ROOT, dict(runs=run_rows, tables=tables), prefix=PREFIX)
    print(json.dumps({
        "tape_sha": TAPE_SHA,
        "natural": natural,
        "strict_links": strict_links,
        "birth_value_recurrence_links": recurrence_links,
        "arms": outcome["arms"],
        "verdict": outcome["verdict"],
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
