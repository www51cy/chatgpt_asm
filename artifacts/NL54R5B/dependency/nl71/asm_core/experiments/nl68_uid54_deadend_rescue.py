"""NL68: rescue the UID54 dead end with a fixed external-input pulse.

NL67 found a two-edge direct relay ending at UID54.  UID54 allocates UID56 at
769421 but reaches its TTL before UID56 seals.  This experiment keeps the
machine frozen and changes only one external character, then replays the
entire tape from tick zero.  A 20-arm finite snapshot screen is included to
show that the rescue is a selected input candidate, not a universal property.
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
    edge_chain, product_edge,
)
from asm_core.experiments.nl55_uid45_continuation import _changed_writes
from asm_core.experiments.nl67_two_layer_direct_causality import (
    TAPE as NL67_TAPE, LIMIT,
)
from asm_core.experiments.uid5_han_joint_program_drift import DriftProbe

ROOT = Path(__file__).resolve().parents[1] / "tests"
PREFIX = "nl68_uid54_deadend_rescue_"
UID54_BIRTH = 741556
UID56_ALLOC = 769421
UID54_DEATH = 781556
PULSE = (769406, "1")
SCREEN_TICKS = (769401, 769406, 769411, 769416, 769420)
SCREEN_CHARS = ("丁", "己", "0", "1")


def build_tape() -> str:
    chars = list(NL67_TAPE)
    chars[PULSE[0]] = PULSE[1]
    return "".join(chars)


TAPE = build_tape()
TAPE_SHA = sha256(TAPE.encode()).hexdigest()


def grouped_products(products: list[dict]) -> dict:
    grouped: dict[tuple[int, int, int], list[dict]] = {}
    for row in products:
        grouped.setdefault((row["tick"], row["parent"], row["child"]), []).append(row)
    return grouped


def direct_links(pool, seals: list[dict], grouped: dict,
                 source_edge: tuple[int, int, int], run_id: str) -> list[dict]:
    source_uid = source_edge[2]
    sources = [row for row in grouped.get(source_edge, []) if row["uid"] == source_uid]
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
                    parent_edge=f"{source_edge[0]}:{source_edge[1]}>{source_edge[2]}",
                    target_edge=f"{right[0]}:{right[1]}>{right[2]}",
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


def tail_links(pool, seals: list[dict], products: list[dict],
               run_id: str) -> tuple[list[dict], list[dict]]:
    grouped = grouped_products(products)
    edges = edge_chain(seals)
    tail_edges = [edge for edge in edges if edge[2] >= 52]
    links = []
    for edge in tail_edges:
        links.extend(direct_links(pool, seals, grouped, edge, run_id))
    return links, tail_edges


def metrics(pool, run_id: str, start: int) -> tuple[dict, list[dict]]:
    seals, products = seal_rows(pool, run_id, start)
    links, tail_edges = tail_links(pool, seals, products, run_id)
    chain = edge_chain(seals)
    uid56 = next((row for row in chain if row[2] == 56), None)
    uid57 = next((row for row in chain if row[2] == 57), None)
    row = dict(
        run_id=run_id,
        kind="natural_full_replay" if start == 0 else "snapshot_screen",
        start_tick=start,
        observed_through=LIMIT - 1,
        tape_sha=sha256(pool.input_tape.encode()).hexdigest(),
        birth_count=len(seals),
        chain="|".join(f"{tick}:{parent}>{child}"
                       for tick, parent, child in chain),
        coverage_sequence="|".join(str(item["coverage"]) for item in seals),
        retained_sequence="|".join(
            str(item["retained_offaddress_writes"]) for item in seals),
        uid56_parent=None if uid56 is None else uid56[1],
        uid56_birth=None if uid56 is None else uid56[0],
        uid57_parent=None if uid57 is None else uid57[1],
        uid57_birth=None if uid57 is None else uid57[0],
        tail_edge_count=len(tail_edges),
        tail_direct_links=len(links),
        pulse_tick=0,
        pulse_char="",
        end_nodes=len(pool.nodes),
        end_live=sum(node.live for node in pool.nodes.values()),
    )
    return row, links


def init_worker(state):
    global SNAPSHOT
    SNAPSHOT = state


def screen_arm(job):
    tick, char = job
    chars = list(NL67_TAPE)
    chars[tick] = char
    tape = "".join(chars)
    pool = restore_state(deepcopy(SNAPSHOT), tape)
    for now in range(UID54_BIRTH + 1, LIMIT):
        pool.step(now)
    run_id = f"nl68_{tick}_{ord(char):04x}"
    row, links = metrics(pool, run_id, UID54_BIRTH)
    row.update(pulse_tick=tick, pulse_char=char)
    return row, links


def main() -> None:
    pool = DriftProbe(TAPE)
    snapshot = None
    for tick in range(LIMIT):
        pool.step(tick)
        if tick == UID54_BIRTH:
            snapshot = snapshot_state(pool)
    assert snapshot is not None

    natural, natural_links = metrics(pool, "natural_full_replay", 0)
    expected_tail = (
        "738201:51>52|739898:52>53|741556:53>54|"
        "765293:53>55|777906:54>56|783662:56>57"
    )
    assert natural["chain"].endswith(expected_tail), natural["chain"]
    assert natural["birth_count"] == 51
    assert (natural["uid56_parent"], natural["uid56_birth"]) == (54, 777906)
    assert (natural["uid57_parent"], natural["uid57_birth"]) == (56, 783662)
    assert natural["end_nodes"] == 0 and natural["end_live"] == 0
    assert natural["tail_direct_links"] == 97

    with ProcessPoolExecutor(max_workers=12, initializer=init_worker,
                             initargs=(snapshot,)) as executor:
        results = list(executor.map(
            screen_arm, [(tick, char) for tick in SCREEN_TICKS
                         for char in SCREEN_CHARS]))
    screen = [row for row, _ in results]
    screen_links = [item for _, links in results for item in links]
    screen.sort(key=lambda row: (-int(row["uid56_parent"] == 54),
                                 -row["birth_count"], row["pulse_tick"],
                                 row["pulse_char"]))
    uid54_uid56_links = sum(
        link["parent_edge"] == "741556:53>54" for link in natural_links)
    uid56_uid57_links = sum(
        link["parent_edge"] == "777906:54>56" for link in natural_links)
    p22_links = sum(link["parent_edge"] == "738201:51>52"
                    for link in natural_links)
    p23_links = sum(link["parent_edge"] == "739898:52>53"
                    for link in natural_links)

    outcome = {
        "experiment": "NL68 UID54 dead-end rescue",
        "machine_modified": False,
        "base_tape": {
            "source": "NL67 fixed tape",
            "sha": sha256(NL67_TAPE.encode()).hexdigest(),
        },
        "pulse": {"tick": PULSE[0], "char": PULSE[1]},
        "tape": {"length": len(TAPE), "sha": TAPE_SHA},
        "snapshot_tick": UID54_BIRTH,
        "snapshot_sha": state_sha(snapshot),
        "timing": {
            "uid54_birth": UID54_BIRTH,
            "uid56_alloc": UID56_ALLOC,
            "uid54_death": UID54_DEATH,
        },
        "natural": natural,
        "natural_tail_links": natural_links,
        "screen": screen,
        "screen_links": screen_links,
        "verdict": {
            "full_replay_birth_count": natural["birth_count"],
            "uid54_to_uid56": int(natural["uid56_parent"] == 54),
            "uid56_to_uid57": int(natural["uid57_parent"] == 56),
            "three_generation_birth_chain": 1,
            "two_edge_direct_material_recursion": int(
                p22_links > 0 and p23_links > 0),
            "p22_links": p22_links,
            "p23_links": p23_links,
            "uid54_uid56_direct_links": uid54_uid56_links,
            "uid56_uid57_direct_links": uid56_uid57_links,
            "three_edge_direct_material_recursion": int(
                uid54_uid56_links > 0 and uid56_uid57_links > 0),
            "screen_arms": len(screen),
            "screen_uid56_from_54": sum(
                row["uid56_parent"] == 54 for row in screen),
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
        "links": dict(
            columns=list(natural_links[0]) if natural_links else [
                "run_id", "parent_edge", "target_edge", "tick", "uid",
                "parent", "target_address", "source_uid", "source_address",
                "source_value", "source_product_tick", "source_read_tick"],
            rows=natural_links,
        ),
        "screen": dict(
            columns=list(dict(screen[0], tick=screen[0]["pulse_tick"], uid=54))
            if screen else ["run_id", "pulse_tick", "tick", "uid"],
            rows=[dict(row, tick=row["pulse_tick"], uid=54) for row in screen],
        ),
        "screen_links": dict(
            columns=list(screen_links[0]) if screen_links else [
                "run_id", "parent_edge", "target_edge", "tick", "uid",
                "parent", "target_address", "source_uid", "source_address",
                "source_value", "source_product_tick", "source_read_tick"],
            rows=screen_links,
        ),
    }
    write_bundle(ROOT, dict(runs=[natural] + screen, tables=tables), prefix=PREFIX)
    print(json.dumps({
        "tape_sha": TAPE_SHA,
        "natural": natural,
        "natural_links": natural_links,
        "screen_top": screen[:8],
        "verdict": outcome["verdict"],
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
