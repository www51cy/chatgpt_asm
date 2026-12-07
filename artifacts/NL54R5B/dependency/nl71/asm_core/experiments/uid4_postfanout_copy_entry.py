"""Find a natural verified-copy entry after the retained UID4 fan-out exists."""
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor
from copy import deepcopy
from pathlib import Path

from asm_core.csv_export import write_bundle
from asm_core.experiments.uid4_fanout_copy_bottleneck import CUT, PULSE, PULSES
from asm_core.experiments.uid4_first_verified_copy_screen import matching, replace
from asm_core.experiments.uid4_joint_seal_product_followthrough import ProductProbe
from asm_core.experiments.uid4_natural_repair_order_screen import audit
from asm_core.tests.reproduce_d12 import build_tape

FANOUT, SOURCE, END = 62160, 61419, 92530
CUTS = (62177, 62183, 62189)


def follow(prefix, candidate):
    pulse, char, target = candidate
    name = f"pulse{pulse}_u{ord(char):04x}" if char else "control"
    pool = deepcopy(prefix)
    if char:
        replace(pool, pulse, char)
    for tick in range(CUTS[0], END + 1):
        pool.step(tick)
        if 4 not in pool.nodes:
            break
    early = next((c for c in pool.copy_checks if char and c["writer"] == 4 and c["recipient"] == 5
                  and c["tick"] == pulse + 1 and c["ptr"] == target and c["actual_read"]), None)
    if char:
        assert early and early["source"]["tick"] == pulse
    first_read = next((e for e in pool.trace if e["uid"] == 4 and e["tick"] > FANOUT
                       and e["op"] == 1 and 48 <= e["ptr"] < 92), None)
    outcome = audit(pool, tick)
    seal = outcome["seal"]
    writes = [w for w in pool.writes if w["uid"] == 5 and (seal is None or w["tick"] < seal)]
    final = {w["address"]: w for w in writes}
    kept = sorted(a for a, w in final.items() if a < 48 and w["source_tick"] == SOURCE)
    return dict(run_id=name, tape_sha=pool.input_tape_sha256, pulse=pulse, replacement=char,
                address_at_pulse=target, first_program_read_after_fanout=first_read["tick"] if first_read else None,
                observed_through=tick, read_write_pair_confirmed=bool(early),
                original_fanout_cells="|".join(map(str, kept)), **outcome)


def main():
    tape = list(build_tape())
    for t in PULSES:
        tape[t] = "β"
    tape[52005], tape[52065], tape[CUT], tape[PULSE] = "兛", "媟", "Η", "甲"
    prefix = ProductProbe("".join(tape))
    for tick in range(CUTS[0]):
        prefix.step(tick)
    original = deepcopy(prefix)
    sampled = defaultdict(set)
    for w in prefix.writes:
        if w["uid"] == 5 and w["address"] < 48:
            if w["source_tick"] == SOURCE:
                sampled[SOURCE].add(w["address"])
            else:
                sampled[SOURCE].discard(w["address"])
    assert len(sampled[SOURCE]) >= 2
    candidates = [(None, None, None)]
    for tick in range(CUTS[0], CUTS[-1] + 1):
        if tick in CUTS:
            actor = original.nodes[4]
            assert actor.pc == 3 and 48 <= actor.ptr < 92 and actor.mem[60:62] == [0, 2]
            candidates.extend((tick, c, actor.ptr) for c in matching(original, tick, 61, 1, limit=2))
        original.step(tick)
    assert len(candidates) > 1
    with ProcessPoolExecutor(max_workers=4) as workers:
        runs = list(workers.map(follow, [prefix] * len(candidates), candidates))
    assert runs[0]["first_program_read_after_fanout"] == 88898
    assert runs[0]["observed_program_sources"] == 0 and runs[0]["seal"] is None
    write_bundle(Path(__file__).resolve().parents[1] / "tests", dict(runs=runs, tables={}),
                 prefix="uid4_postfanout_copy_entry_")


if __name__ == "__main__":
    main()
