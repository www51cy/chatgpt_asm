"""Align the Han suffix's retained fan-out with its verified program sources."""
from bisect import bisect_left
from pathlib import Path

from asm_core.csv_export import write_bundle
from asm_core.experiments.rc14_natural_replication_screen import replay
from asm_core.experiments.uid4_guarded_input_tape import ROOT
from asm_core.experiments.uid5_heldout_suffix_screen import CUT, PANELS
from asm_core.experiments.uid5_han_suffix_recovery_audit import CASES

SOURCE = 75092
NAME = "han_uid7"


def han_tape():
    tape = (ROOT / "uid4_guarded_input_tape_rank1.txt").read_text(encoding="utf-8")
    cycle = dict(PANELS)["han_phrases"]
    length = len(tape) - CUT
    return tape[:CUT] + (cycle * ((length + len(cycle) - 1) // len(cycle)))[:length]


def main():
    child, seal, expected = CASES[0]
    run, births, _ = replay(0, 15146, tape_override=han_tape(), run_id=NAME,
                            program_history_child=child)
    birth = next(b for b in births if b["uid"] == child)
    assert (birth["tick"], birth["coverage"]) == (seal, expected)
    moves = [e for e in run["construction_pc_moves"] if e["op"] == 3]
    move_ticks = [e["tick"] for e in moves]
    proven, products = set(), set()
    rows, windows = [], []
    start = first44 = first_loss = first_two = None
    for w in run["program_history"]:
        t, a, source = w["tick"], w["address"], w["source"]
        shared = bool(source and source[0] == SOURCE)
        change = None
        if a >= 48:
            if w["verified"]:
                proven.add(a)
                if len(proven) == 44 and first44 is None:
                    first44 = t
            elif a in proven:
                proven.remove(a)
                change = "program_source_lost"
                if first44 is not None and first_loss is None:
                    first_loss = t
        elif shared:
            products.add(a)
            change = "product_written"
            if len(products) >= 2 and first_two is None:
                first_two = t
        elif a in products:
            products.remove(a)
            change = "product_overwritten"
        simultaneous = len(proven) == 44 and len(products) >= 2
        if simultaneous and start is None:
            start = t
        elif not simultaneous and start is not None:
            windows.append((start, t - 1))
            start = None
        if change is None or t < SOURCE:
            continue
        i = bisect_left(move_ticks, t) - 1
        move = moves[i] if i >= 0 else {}
        rows.append(dict(run_id=NAME, tick=t, uid=child, address=a, event=change,
                         program_sources=len(proven), same_read_content_cells=len(products),
                         source_tick=source[0] if source else None, source_op=source[1] if source else None,
                         source_address=source[2] if source else None, write_pc=w["pc"],
                         last_next_tick=move.get("tick"), last_next_pc=move.get("pc"),
                         last_next_mode=move.get("arg"), last_next_target=move.get("next_ptr")))
    if start is not None:
        windows.append((start, seal))
    assert first44 == 74649 and len(proven) == expected and len(products) == 15
    second = next(r for r in rows if r["tick"] == first_two)
    summary = dict(run_id=NAME, tape_sha=run["tape_sha"], first_44=first44, read=SOURCE,
                   first_program_loss_after_44=first_loss, first_two_products=first_two,
                   program_sources_when_two_products_formed=second["program_sources"],
                   joint_windows=len(windows), joint_ticks=sum(b - a + 1 for a, b in windows),
                   seal=seal, coverage=expected, retained_products=len(products))
    write_bundle(Path(ROOT), dict(runs=[summary], tables={
        "timeline": dict(columns=list(rows[0]), rows=rows),
        "windows": dict(columns=["run_id", "tick", "uid", "end"], rows=[
            dict(run_id=NAME, tick=a, uid=child, end=b) for a, b in windows])}),
                 prefix="uid5_han_joint_window_")


if __name__ == "__main__":
    main()
