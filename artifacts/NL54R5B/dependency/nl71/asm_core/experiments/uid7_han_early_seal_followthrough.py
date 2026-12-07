"""Locate the first blocked construction stage after each early Han seal."""
from collections import Counter
from concurrent.futures import ProcessPoolExecutor

from asm_core.csv_export import write_bundle
from asm_core.experiments.uid1_joint_seal_successor import Probe
from asm_core.experiments.uid4_guarded_input_tape import ROOT
from asm_core.experiments.uid5_han_joint_window import han_tape
from asm_core.tests.reproduce_d12 import coverage

ARMS = (("control", None, None), ("early76252", 76252, "鯙"), ("early76254", 76254, "笍"),
        ("early76258", 76258, "倰"), ("early76260", 76260, "峽"))


class FollowProbe(Probe):
    actor = 7
    track_start = 76252

    def __init__(self, tape):
        super().__init__(tape)
        self.allocations = []

    def _instr_loop(self, tick, order):
        for uid in order:
            if uid != self.actor:
                super()._instr_loop(tick, [uid])
                continue
            node = self.nodes[uid]
            can_fetch = node.live and not node.halt and not node.fault and 0 <= node.pc < 11
            if can_fetch and node.mem[48 + 4 * node.pc:50 + 4 * node.pc] == [0, 0]:
                occupied = "|".join(f"{n.uid}:{'live' if n.live else 'pending'}"
                                    for n in sorted(self.nodes.values(), key=lambda n: n.uid))
                prior = len(self.events)
                pc = node.pc
                super()._instr_loop(tick, [uid])
                allocated = next((e[3] for e in self.events[prior:]
                                  if e[0] == "ALLOC" and e[2] == uid), None)
                self.allocations.append((tick, pc, occupied, allocated))
            else:
                super()._instr_loop(tick, [uid])


def branch(arm):
    name, pulse, char = arm
    tape = han_tape()
    if pulse is not None:
        tape = tape[:pulse] + char + tape[pulse + 1:]
    pool = FollowProbe(tape)
    birth = None
    material = None
    until = (pulse or 76450) + 40000
    for tick in range(until + 1):
        cursor = len(pool.events)
        pool.step(tick)
        for e in pool.events[cursor:]:
            if e[0] == "BIRTH" and e[3] == 7:
                birth = e
                material = tuple(pool.nodes[7].mem)
        if birth is not None and 7 not in pool.nodes:
            break
    assert birth[1] == (pulse or 76450)
    births = [e for e in pool.events if e[0] == "BIRTH" and e[2] == 7]
    child_ids = {e[3] for e in pool.events if e[0] == "ALLOC" and e[2] == 7}
    traces = [e for e in pool.trace if e["uid"] == 7 and e["tick"] > birth[1]]
    program_checks = [c for c in pool.copy_checks if c["writer"] == 7 and c["actual_read"]
                      and c["recipient"] in child_ids]
    written = Counter(w["uid"] for w in pool.writes)
    fill = {child: len({w["address"] for w in pool.writes if w["uid"] == child})
            for child in written}
    alloc_rows = [dict(run_id=name, tick=t, uid=7, pc=pc, occupied=occupied, child=child)
                  for t, pc, occupied, child in pool.allocations]
    assert sum(a["child"] is not None for a in alloc_rows) == len(child_ids)
    return dict(run_id=name, tape_sha=pool.input_tape_sha256, birth=birth[1],
                birth_coverage=coverage(pool, 7, 6, birth[1], birth[-1]),
                observed_through=tick, alloc_fetches=len(alloc_rows),
                alloc_denials=sum(a["child"] is None for a in alloc_rows),
                successful_allocations=len(child_ids),
                peak_distinct_addresses_written=max(fill.values(), default=0),
                program_same_address_writes=len(program_checks),
                seal_fetches=sum(e["op"] == 4 for e in traces),
                direct_births=len(births),
                first_child_birth=births[0][1] if births else None,
                first_child_coverage=coverage(pool, births[0][3], 7, births[0][1], births[0][-1])
                if births else None), alloc_rows, material


def main():
    with ProcessPoolExecutor(max_workers=4) as workers:
        results = list(workers.map(branch, ARMS))
    control = results[0][2]
    runs = [dict(row, birth_content_changes=sum(a != b for a, b in zip(control[:48], mem[:48])),
                 birth_program_changes=sum(a != b for a, b in zip(control[48:], mem[48:])))
            for row, _, mem in results]
    assert (runs[0]["first_child_birth"], runs[0]["first_child_coverage"]) == (84046, 44)
    assert all(r["birth_coverage"] == 44 and r["direct_births"] == 0 for r in runs[1:])
    alloc = [e for _, rows, _ in results for e in rows]
    write_bundle(ROOT, dict(runs=runs, tables={
        "allocations": dict(columns=list(alloc[0]), rows=alloc)}),
                 prefix="uid7_han_early_seal_followthrough_")


if __name__ == "__main__":
    main()
