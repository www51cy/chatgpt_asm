"""Cross-check the two naturally productive joint-seal witnesses."""
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
import json
from pathlib import Path

from asm_core import BootstrapPool
from asm_core.csv_export import write_bundle
from asm_core.experiments.uid3_joint_window_seal_screen import PULSES
from asm_core.tests.reproduce_d12 import SEED, build_tape, coverage

WITNESSES = ((52530, "Η"), (52532, "匱"))
END = 66000


def run(case):
    (cut, char), reference = case
    tape = list(build_tape())
    for t in PULSES:
        tape[t] = "β"
    tape[52005], tape[52065], tape[cut] = "兛", "媟", char
    pool = BootstrapPool(SEED, input_tape="".join(tape), budget=len(tape), capacity=3,
                         ttl=40000, input_law="widened", reference=reference)
    cursor = 0
    materials = []
    for tick in range(END + 1):
        pool.step(tick)
        for e in pool.events[cursor:]:
            if e[0] == "BIRTH":
                materials.append((e[1], e[2], e[3], tuple(pool.nodes[e[3]].mem)))
        cursor = len(pool.events)
    births = [e for e in pool.events if e[0] == "BIRTH"]
    seal = next(e for e in births if e[1:4] == (cut, 3, 4))
    descendant = next(e for e in births if e[2] == 4)
    assert coverage(pool, 4, 3, cut, seal[-1]) == coverage(
        pool, descendant[3], 4, descendant[1], descendant[-1]) == 44
    digest = sha256(json.dumps((pool.events, materials, pool.provenance, pool.copy_checks,
                                pool.generic_writes, pool.trace, pool.flow_events),
                               sort_keys=True, separators=(",", ":")).encode()).hexdigest()
    return dict(run_id=f"pulse{cut}_u{ord(char):04x}", tape_sha=pool.input_tape_sha256,
                joint_birth=cut, faithful_next_birth=descendant[1], checked_through=END,
                ledger_sha256=digest)


def main():
    with ProcessPoolExecutor(max_workers=4) as workers:
        rows = list(workers.map(run, [(w, ref) for w in WITNESSES for ref in (False, True)]))
    runs = []
    for actual, reference in zip(rows[::2], rows[1::2]):
        assert actual == reference
        runs.append(dict(actual, formulas_match=True))
    write_bundle(Path(__file__).resolve().parents[1] / "tests", dict(runs=runs, tables={}),
                 prefix="uid3_joint_seal_formula_check_")


if __name__ == "__main__":
    main()
