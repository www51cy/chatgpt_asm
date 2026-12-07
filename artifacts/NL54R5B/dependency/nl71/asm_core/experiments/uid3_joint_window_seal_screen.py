"""Find input-only seals within the observed 44/44 plus fan-out window."""
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
from pathlib import Path

from asm_core import BootstrapPool
from asm_core._bootstrap.state import flat, unpack
from asm_core.csv_export import write_bundle
from asm_core.experiments.rc14_natural_replication_screen import replay
from asm_core.experiments.uid3_postfill_joint_window import PULSES, SOURCE
from asm_core.experiments.uid3_terminal_formula_screen import ALPHABET
from asm_core.tests.reproduce_d12 import SEED, build_tape

FIRST, LAST = 52529, 52899
LIMIT = 4


def follow(tape, candidate):
    tick, char, pc, address = candidate
    name = f"pulse{tick}_u{ord(char):04x}"
    altered = tape[:tick] + char + tape[tick + 1:]
    run, births, cells = replay(0, PULSES[0], tape_override=altered, run_id=name,
                                program_history_child=4)
    birth = next(b for b in births if b["uid"] == 4 and b["parent"] == 3)
    assert birth["tick"] == tick
    assert any(e["tick"] == tick and e["pc"] == pc for e in run["construction_seals"])
    assert any(e["tick"] == tick and e["address"] == address
               for e in run["construction_parent_gate_writes"])
    products = [c for c in cells if c["uid"] == 4 and c["address"] < 48
                and c["source_tick"] == SOURCE]
    offspring = [b for b in births if b["parent"] == 4]
    groups = Counter((c["uid"], c["source_tick"]) for c in cells if c["parent"] == 4
                     and c["address"] < 48 and c["source_op"] in (1, 6))
    return dict(run_id=name, tape_sha=run["tape_sha"], pulse=tick, replacement=char, seal_pc=pc,
                gate_address=address, seal=birth["tick"], coverage=birth["coverage"],
                retained_products=len(products), joint_seal=birth["coverage"] == 44 and len(products) >= 2,
                last_tick=run["last_tick"], descendant_births=len(offspring),
                faithful_descendant_births=sum(b["coverage"] == 44 for b in offspring),
                faithful_descendants_with_fanout=sum(b["coverage"] == 44 and any(
                    uid == b["uid"] and n >= 2 for (uid, _), n in groups.items()) for b in offspring)), products


def main():
    chars = list(build_tape())
    for t in PULSES:
        chars[t] = "β"
    chars[52005], chars[52065] = "兛", "媟"
    tape = "".join(chars)
    pool = BootstrapPool(SEED, input_tape=tape, budget=len(tape), capacity=3,
                         ttl=40000, input_law="widened")
    candidates, scanned = [], 0
    for tick in range(LAST + 1):
        if tick >= FIRST and len(candidates) < LIMIT:
            node = pool.nodes[3]
            if node.live and not node.halt and not node.fault and 0 <= node.pc < 11:
                base = 48 + node.pc * 4
                word = node.mem[base:base + 2]
                if sum(x != 1 for x in word) == 1:
                    address = base + word.index(next(x for x in word if x != 1))
                    state = unpack(node.mem[:48])
                    scanned += 1
                    for char in ALPHABET:
                        if char == tape[tick]:
                            continue
                        d = sha256(bytes(flat(pool.step_fn(state, char)))).digest()
                        if (int.from_bytes(d[:8], "big") % 27 == 0
                                and int.from_bytes(d[8:16], "big") % 92 == address
                                and int.from_bytes(d[16:24], "big") % 3 == 1):
                            candidates.append((tick, char, node.pc, address))
                            break
        pool.step(tick)
    assert not any(e[0] == "BIRTH" and e[2:4] == (3, 4) for e in pool.events)
    with ProcessPoolExecutor(max_workers=4) as workers:
        results = list(workers.map(follow, [tape] * len(candidates), candidates))
    runs = [dict(r, eligible_ticks_screened=scanned) for r, _ in results]
    assert runs
    rows = [r for _, cells in results for r in cells]
    write_bundle(Path(__file__).resolve().parents[1] / "tests", dict(runs=runs, tables={
        "products": dict(columns=list(rows[0]) if rows else ["run_id", "tick", "uid"], rows=rows)}),
                 prefix="uid3_joint_window_seal_screen_")


if __name__ == "__main__":
    main()
