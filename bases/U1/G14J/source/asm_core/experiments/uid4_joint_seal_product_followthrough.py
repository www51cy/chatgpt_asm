"""Track the two inherited products through the next faithful construction."""
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

from asm_core.csv_export import write_bundle
from asm_core.experiments.uid1_joint_seal_successor import Probe
from asm_core.experiments.uid3_joint_seal_formula_check import WITNESSES
from asm_core.experiments.uid3_joint_window_seal_screen import PULSES
from asm_core.tests.reproduce_d12 import build_tape, coverage

CELLS = (0, 11)
EXPECTED = {52530: 63158, 52532: 60698}


class ProductProbe(Probe):
    actor = 4
    track_start = 52530

    def __init__(self, tape):
        super().__init__(tape)
        self.pre_gate = {}
        self.pre_execute = {}

    def _gate_node(self, node, tick):
        if node.uid == self.actor:
            self.pre_gate[tick] = tuple(node.mem[a] for a in CELLS)
        return super()._gate_node(node, tick)

    def _instr_loop(self, tick, order):
        if tick >= self.track_start and self.actor in self.nodes:
            node = self.nodes[self.actor]
            if node.live:
                self.pre_execute[tick] = tuple(node.mem[a] for a in CELLS)
        return super()._instr_loop(tick, order)


def branch(witness):
    cut, char = witness
    name = f"pulse{cut}_u{ord(char):04x}"
    tape = list(build_tape())
    for t in PULSES:
        tape[t] = "β"
    tape[52005], tape[52065], tape[cut] = "兛", "媟", char
    pool = ProductProbe("".join(tape))
    for tick in range(EXPECTED[cut] + 1):
        pool.step(tick)
        if tick == cut:
            newborn_values = tuple(pool.nodes[4].mem[a] for a in CELLS)
    origin = next(e for e in pool.events if e[1:4] == (cut, 3, 4) and e[0] == "BIRTH")
    seal, parent, child = EXPECTED[cut], 4, 5
    birth = next(e for e in pool.events if e[1:4] == (seal, parent, child) and e[0] == "BIRTH")
    assert coverage(pool, 4, 3, cut, origin[-1]) == coverage(pool, child, parent, seal, birth[-1]) == 44
    assert newborn_values == (0, 0)
    writes = [w for w in pool.writes if w["uid"] == child and w["tick"] < seal]
    final = {w["address"]: w for w in writes}
    assert tuple(final[a]["value"] for a in range(92)) == tuple(pool.nodes[child].mem)
    reads = [e for e in pool.trace if e["uid"] == parent and cut < e["tick"] < seal
             and e["op"] in (1, 6)]

    def effective(e):
        return e["arg"] if e["op"] == 6 and e["arg"] < 8 else e["ptr"]

    rows = []
    for index, address in enumerate(CELLS):
        matching = [r for r in reads if effective(r) == address]
        read_ticks = {r["tick"] for r in matching}
        used = [w for w in writes if w["source_tick"] in read_ticks]
        first_change = next((t for t, snapshot in pool.pre_gate.items()
                             if snapshot[index] != newborn_values[index]), None)
        first_read = matching[0]["tick"] if matching else None
        first_use = [w for w in used if w["source_tick"] == first_read]
        rows.append(dict(run_id=name, tick=cut, uid=parent, address=address,
                         birth_value=newborn_values[index], first_post_input_difference=first_change,
                         first_read=first_read,
                         value_before_first_read=pool.pre_execute[first_read][index] if first_read else None,
                         writes_from_first_read=len(first_use),
                         final_cells_from_first_read="|".join(map(str, sorted(
                             {w["address"] for w in first_use if w == final[w["address"]]}))),
                         reads=len(matching), sourced_writes=len(used),
                         final_material_cells="|".join(map(str, sorted(
                             {w["address"] for w in used if w == final[w["address"]]})))))

    groups = defaultdict(set)
    active = {}
    first_multi = None
    for w in writes:
        a = w["address"]
        if a >= 48:
            continue
        if a in active:
            groups[active.pop(a)].discard(a)
        if w["source_tick"] is not None and w["source_op"] in (1, 6):
            source = w["source_tick"]
            active[a] = source
            groups[source].add(a)
            if len(groups[source]) >= 2 and first_multi is None:
                first_multi = w["tick"]
    attempted = defaultdict(set)
    for w in writes:
        if w["address"] < 48 and w["source_op"] in (1, 6):
            attempted[w["source_tick"]].add(w["address"])
    multi = [dict(run_id=name, tick=t, uid=child, destinations="|".join(map(str, sorted(addresses))),
                  retained="|".join(map(str, sorted(groups[t]))))
             for t, addresses in sorted(attempted.items()) if len(addresses) >= 2]
    return dict(run_id=name, tape_sha=pool.input_tape_sha256, joint_birth=cut, next_birth=seal,
                next_program_coverage=44, actual_content_writes=sum(w["address"] < 48 for w in writes),
                fanout_groups_attempted=len(multi), first_simultaneous_fanout=first_multi,
                fanout_groups_retained=sum(len(a) >= 2 for a in groups.values())), rows, multi


def main():
    with ProcessPoolExecutor(max_workers=2) as workers:
        results = list(workers.map(branch, WITNESSES))
    runs = [r for r, _, _ in results]
    products = [row for _, rows, _ in results for row in rows]
    fanout = [row for _, _, rows in results for row in rows]
    write_bundle(Path(__file__).resolve().parents[1] / "tests", dict(runs=runs, tables={
        "products": dict(columns=list(products[0]), rows=products),
        "fanout": dict(columns=list(fanout[0]) if fanout else ["run_id", "tick", "uid"], rows=fanout)}),
                 prefix="uid4_joint_seal_product_followthrough_")


if __name__ == "__main__":
    main()
