"""Qualify the two successive retained fan-outs on the frozen 债 tape."""
from pathlib import Path

from asm_core._bootstrap.isa import decode_code
from asm_core.csv_export import write_bundle
from asm_core.experiments.nl13_content_contribution import DriftProbe, select_controls, summarize_edge
from asm_core.experiments.nl13_late_product_qualification import last_writes
from asm_core.experiments.nl13_product_followthrough import fixed_tape
from asm_core.experiments.nl18_recursive_reachability import recorded_content_writes
from asm_core.experiments.nl19_product_forward import HORIZON, pulse
from asm_core.state import flat, reference_step, unpack

ROOT = Path(__file__).resolve().parents[1] / "tests"
PREFIX = "nl19_recursive_witness_"
PULSE = 122577
EARLY = (122572, 10, 2, 11)
LATE = (124064, 11, 8, 12)
FIRST = (7, 8, 9, 11, 12)
EDGES = ((120351, 9, 10), (123211, 10, 11), (125246, 11, 12))


class Witness(DriftProbe):
    def __init__(self, operand=None):
        super().__init__(pulse(fixed_tape(), PULSE, "债"))
        self.operand = operand
        self.operands = {}
        self.birth_material = {}

    def _instr_loop(self, tick, order):
        for uid in order:
            target = next((r for r in (EARLY, LATE) if (tick, uid) == r[:2]), None)
            if target is None:
                super()._instr_loop(tick, [uid])
                continue
            node = self.nodes[uid]
            address = target[2]
            active = (node.live and not node.halt and not node.fault and 0 <= node.pc < 11
                      and decode_code(self._fetch_code(node, node.pc))[0] == 1
                      and node.ptr == address)
            if active:
                self.operands[tick] = tuple(node.mem[:48])
                if self.operand and self.operand[0] == tick:
                    original = node.mem[address]
                    node.mem[address] = self.operand[1]
                    super()._instr_loop(tick, [uid])
                    assert node.reg == self.operand[1]
                    node.mem[address] = original
                    continue
            super()._instr_loop(tick, [uid])


def run(operand=None):
    pool = Witness(operand)
    for tick in range(HORIZON):
        pool.step(tick)
        for birth, _, uid in EDGES:
            if tick == birth and uid in pool.nodes:
                pool.birth_material[uid] = tuple(pool.nodes[uid].mem[:48])
    return pool


def fanout(pool, link):
    read_tick, parent, origin, child = link
    event = next((e for e in pool.events if e[0] == "BIRTH" and e[2:4] == (parent, child)), None)
    terminal = last_writes(pool, parent, child, event[1]) if event else {}
    destinations = {a: w for a, w in terminal.items() if w["source_tick"] == read_tick
                    and w["source_op"] == 1 and w["source_address"] == origin}
    return event, destinations


def projections(pool):
    for uid, birth, product, target in ((10, 120351, (0, 1, 2), EARLY),
                                        (11, 123211, FIRST, LATE)):
        initial = pool.birth_material[uid]
        read_tick, _, address, _ = target
        operand = pool.operands[read_tick]
        others = select_controls(initial, product, set(product))
        writes = recorded_content_writes(pool, uid)
        cases = [("identity", None, None)]
        for role, cells in (("product", product), ("matched", others)):
            cases.extend((role, a, value) for a in cells for value in range(3) if value != initial[a])
        for role, edited, value in cases:
            content = list(initial)
            if edited is not None:
                content[edited] = value
            for tick in range(birth + 1, read_tick + 1):
                content = list(flat(reference_step(unpack(content), pool.input_tape[tick])))
                for writer, cell, trit in writes.get(tick, ()):
                    if tick < read_tick or writer < uid:
                        content[cell] = trit
            if role == "identity":
                assert tuple(content) == operand
            yield dict(run_id="natural", tick=read_tick, uid=uid, role=role, birth_tick=birth,
                       edited_address=edited, edited_value=value, read_address=address,
                       natural_value=operand[address], conditional_value=content[address])


def summarize(pool, name, link, edited):
    birth, writes = fanout(pool, link)
    tick, uid, origin, child = link
    natural = pool.operands[tick][origin] if tick in pool.operands else None
    return dict(run_id=name, tick=tick, uid=uid, child=child, read_address=origin,
                pre_edit_operand=natural, given_operand=edited, seal=birth[1] if birth else None,
                fanout=len(writes), destinations="|".join(map(str, sorted(writes))),
                nonidentity=sum(a != origin for a in writes))


def main():
    natural = run()
    assert [e[:4] for e in natural.events if e[0] == "BIRTH" and e[3] in (10, 11, 12)] == [
        ("BIRTH", *edge) for edge in EDGES]
    _, first = fanout(natural, EARLY)
    assert tuple(sorted(a for a, w in first.items() if a != 2
                        and w["old_value"] != w["write_value"])) == FIRST
    assert all(first[a]["write_value"] == 2 for a in FIRST)
    _, second = fanout(natural, LATE)
    assert len(second) == 17 and second[8]["write_value"] == 1
    cases = [("natural", None)]
    for link in (EARLY, LATE):
        read, _, address, _ = link
        natural_value = natural.operands[read][address]
        for value in range(3):
            if value != natural_value:
                cases.append((f"read_{read}_{value}", (read, value)))
    links = []
    runs = []
    for name, edit in cases:
        pool = run(edit) if edit else natural
        runs.append(dict(run_id=name, tape_sha=pool.input_tape_sha256,
                         observed_through=HORIZON - 1, direct_state_edits=int(edit is not None)))
        for link in (EARLY, LATE):
            edits = edit[1] if edit and edit[0] == link[0] else None
            links.append(summarize(pool, name, link, edits))
    births = {e[1:4]: e for e in natural.events if e[0] == "BIRTH"}
    allocs = {e[3]: e[1] for e in natural.events if e[0] == "ALLOC"}
    loads = {(e["uid"], e["tick"]): e for e in natural.trace if e["op"] == 6}
    edges = [summarize_edge(natural, "natural", births[e], allocs, loads)[0] for e in EDGES]
    projection_rows = list(projections(natural))
    cells = [dict(run_id="natural", tick=w["tick"], uid=w["writer"], child=w["recipient"],
                  address=a, read_tick=w["source_tick"], source_address=w["source_address"],
                  previous=w["old_value"], retained_value=w["write_value"])
             for group in (first, second) for a, w in sorted(group.items())]
    write_bundle(ROOT, dict(runs=runs, tables={
        name: dict(columns=list(rows[0]), rows=rows)
        for name, rows in (("links", links), ("births", edges), ("cells", cells),
                           ("conditional", projection_rows))
    }), prefix=PREFIX)


if __name__ == "__main__":
    main()
