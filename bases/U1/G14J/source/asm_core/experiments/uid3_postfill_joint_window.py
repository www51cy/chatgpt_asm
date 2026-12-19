"""Locate coexistence and provenance loss in the post-fill fan-out witness."""
from collections import defaultdict
from pathlib import Path

from asm_core.csv_export import write_bundle
from asm_core.experiments.rc14_natural_replication_screen import replay
from asm_core.experiments.uid3_beta_fanout_overlap import PULSES
from asm_core.tests.reproduce_d12 import build_tape

NAME = "pulse52065_u5a9f"
SOURCE, FULL, SEAL = 52187, 52001, 53063


def main():
    tape = list(build_tape())
    for tick in PULSES:
        tape[tick] = "β"
    tape[52005], tape[52065] = "兛", "媟"
    run, births, cells = replay(0, PULSES[0], tape_override="".join(tape), run_id=NAME,
                                program_history_child=4)
    target = next(b for b in births if b["uid"] == 4 and b["parent"] == 3)
    assert (target["tick"], target["coverage"]) == (SEAL, 33)
    retained = {c["address"] for c in cells if c["uid"] == 4 and c["address"] < 48
                and c["source_tick"] == SOURCE}
    assert len(retained) == 13
    proven, products, last = set(), set(), {}
    losses = defaultdict(list)
    writes, windows = [], []
    first_full = first_two = first_loss = start = None
    for w in run["program_history"]:
        address, tick, source = w["address"], w["tick"], w["source"]
        last[address] = w
        event = None
        if address >= 48:
            if w["verified"]:
                if address not in proven:
                    event = "verify"
                proven.add(address)
                if len(proven) == 44 and first_full is None:
                    first_full = tick
            elif address in proven:
                proven.remove(address)
                event = "lose"
                if tick > FULL:
                    losses[address].append(w)
                    if first_loss is None:
                        first_loss = tick
        elif source and source[0] == SOURCE:
            products.add(address)
            event = "product_write"
            if len(products) >= 2 and first_two is None:
                first_two = tick
        elif address in products:
            products.remove(address)
            event = "product_overwrite"

        joint = len(proven) == 44 and len(products) >= 2
        if joint and start is None:
            start = tick
        elif not joint and start is not None:
            windows.append((start, tick - 1))
            start = None
        if event and tick >= FULL:
            writes.append(dict(run_id=NAME, tick=tick, uid=4, address=address, event=event,
                               program_sources=len(proven), product_cells=len(products),
                               source_tick=source[0] if source else None, write_pc=w["pc"]))
    if start is not None:
        windows.append((start, SEAL))
    assert first_full == FULL and products == retained and len(proven) == 33
    missing = []
    for address in sorted(set(range(48, 92)) - proven):
        w = last[address]
        assert losses[address]
        source = w["source"]
        missing.append(dict(run_id=NAME, tick=SEAL, uid=4, address=address,
                            first_loss=losses[address][0]["tick"], loss_transitions=len(losses[address]),
                            final_write=w["tick"], final_write_pc=w["pc"], final_value=w["value"],
                            final_source_tick=source[0], source_op=source[1], source_address=source[2],
                            source_pc=source[3]))
    faithful = [b for b in births if b["parent"] == 4 and b["coverage"] == 44]
    assert len(faithful) == 1
    run_row = dict(run_id=NAME, tape_sha=run["tape_sha"], seal=SEAL, first_44=first_full,
                   first_two_products=first_two, first_program_loss=first_loss,
                   joint_windows=len(windows), joint_ticks=sum(b - a + 1 for a, b in windows),
                   first_joint_tick=windows[0][0] if windows else None,
                   final_joint_tick=windows[-1][1] if windows else None,
                   coverage_at_seal=len(proven), retained_products=len(products),
                   first_faithful_successor=faithful[0]["tick"])
    write_bundle(Path(__file__).resolve().parents[1] / "tests", dict(runs=[run_row], tables={
        "writes": dict(columns=list(writes[0]), rows=writes),
        "missing": dict(columns=list(missing[0]), rows=missing),
        "windows": dict(columns=["run_id", "tick", "uid", "end"], rows=[
            dict(run_id=NAME, tick=start, uid=4, end=end) for start, end in windows])}),
                 prefix="uid3_postfill_joint_window_")


if __name__ == "__main__":
    main()
