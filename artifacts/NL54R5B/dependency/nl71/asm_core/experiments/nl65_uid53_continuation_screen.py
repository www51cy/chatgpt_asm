"""NL65: extend the NL63 P22-positive history beyond UID53 with fixed suffixes."""
from __future__ import annotations

import json
from concurrent.futures import ProcessPoolExecutor
from copy import deepcopy
from hashlib import sha256
from pathlib import Path

from asm_core.experiments.nl15_full_state_panel_audit import (
    restore_state, snapshot_state, state_sha,
)
from asm_core.experiments.nl50_g2_two_stage_product_relay import seal_rows
from asm_core.experiments.nl51_product_organization_relay import (
    edge_chain, product_edge,
)
from asm_core.experiments.nl55_uid45_continuation import _changed_writes
from asm_core.experiments.nl57_wind_mechanism_relay import TAPE as NL57_TAPE
from asm_core.experiments.uid5_han_joint_program_drift import DriftProbe

ROOT = Path(__file__).resolve().parents[1] / "tests"
OUTPUT = ROOT / "nl65_uid53_continuation_screen_outcome.json"
PULSE = (734101, "己")
UID53_BIRTH = 739898
HORIZON = 1_000_000
PANEL = ("甲", "乙", "丙", "丁", "戊", "己", "庚", "辛", "壬", "癸",
         "春", "风", "化", "雨", "0", "1", "2", "3")


def base_tape() -> str:
    chars = list(NL57_TAPE)
    chars[PULSE[0]] = PULSE[1]
    return "".join(chars)


def grouped_products(products: list[dict]) -> dict:
    grouped: dict[tuple[int, int, int], list[dict]] = {}
    for row in products:
        grouped.setdefault((row["tick"], row["parent"], row["child"]), []).append(row)
    return grouped


def links_from_sources(pool, grouped: dict, seals: list[dict],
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
                    source_address=source["address"],
                    source_value=target["source_value"],
                    source_product_tick=source["tick"],
                    source_read_tick=target["source_tick"],
                ))
                break
    return result


def init_worker(state, p23):
    global SNAPSHOT, P23
    SNAPSHOT, P23 = state, p23


def run_arm(char: str):
    run_id = f"nl65_{ord(char):04x}"
    chars = list(base_tape())
    for tick in range(UID53_BIRTH + 1, HORIZON):
        chars[tick] = char
    tape = "".join(chars)
    pool = restore_state(deepcopy(SNAPSHOT), tape)
    for tick in range(UID53_BIRTH + 1, HORIZON):
        pool.step(tick)
    seals, products = seal_rows(pool, run_id, UID53_BIRTH)
    grouped = grouped_products(products)
    links = links_from_sources(pool, grouped, seals, P23, 53, run_id)
    return dict(
        run_id=run_id,
        suffix_char=char,
        tape_sha=sha256(tape.encode()).hexdigest(),
        birth_count=len(seals),
        chain="|".join(f"{tick}:{parent}>{child}"
                       for tick, parent, child in edge_chain(seals)),
        coverage_sequence="|".join(str(row["coverage"]) for row in seals),
        retained_sequence="|".join(
            str(row["retained_offaddress_writes"]) for row in seals),
        direct_link_count=len(links),
        direct_links=links,
        end_nodes=len(pool.nodes),
        end_live=sum(node.live for node in pool.nodes.values()),
    )


def main() -> None:
    tape = base_tape()
    natural = DriftProbe(tape)
    snapshot = None
    for tick in range(UID53_BIRTH + 1):
        natural.step(tick)
        if tick == UID53_BIRTH:
            snapshot = snapshot_state(natural)
    assert snapshot is not None
    _, products = seal_rows(natural, "natural", UID53_BIRTH)
    p23 = product_edge(products, UID53_BIRTH, 52, 53)
    assert p23
    with ProcessPoolExecutor(max_workers=12, initializer=init_worker,
                             initargs=(snapshot, p23)) as executor:
        rows = list(executor.map(run_arm, PANEL))
    rows.sort(key=lambda row: (-row["direct_link_count"],
                               -row["birth_count"], row["run_id"]))
    positives = [row for row in rows if row["direct_link_count"] > 0]
    outcome = {
        "experiment": "NL65 UID53 fixed-suffix continuation screen",
        "machine_modified": False,
        "pulse": {"tick": PULSE[0], "char": PULSE[1]},
        "snapshot_tick": UID53_BIRTH,
        "snapshot_sha": state_sha(snapshot),
        "horizon": HORIZON,
        "p23": p23,
        "panel": PANEL,
        "results": rows,
        "positives": positives,
        "verdict": {
            "arms": len(rows),
            "with_uid54_birth": sum(any(edge.endswith(f":53>54") for edge in row["chain"].split("|"))
                                    for row in rows if row["chain"]),
            "with_p23_direct_link": len(positives),
            "max_direct_links": max(row["direct_link_count"] for row in rows),
            "direct_continuation_found": int(bool(positives)),
        },
    }
    OUTPUT.write_text(
        json.dumps(outcome, ensure_ascii=False, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    print(json.dumps({
        "output": str(OUTPUT),
        "verdict": outcome["verdict"],
        "positives": positives,
        "top": [
            {key: row[key] for key in (
                "run_id", "suffix_char", "birth_count", "chain",
                "retained_sequence", "direct_link_count", "end_live",
            )} for row in rows[:18]
        ],
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
