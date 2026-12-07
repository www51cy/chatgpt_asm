"""Qualify a retained nonidentity product and its later natural processing."""
from collections import defaultdict

from asm_core.csv_export import write_bundle
from asm_core.experiments.nl13_content_contribution import ROOT, DriftProbe
from asm_core.experiments.nl13_product_followthrough import EXPECTED_SHA, fixed_tape
from asm_core.state import candidate_step, flat, unpack

PREFIX = "nl13_late_product_qualification_"
ACTOR, CHILD, GRANDCHILD = 5, 6, 7
BORN, READ, NEXT, SEAL = 70462, 75092, 76248, 76254
PRODUCT = (35, 36, 37, 38, 39, 41)


class LateProductProbe(DriftProbe):
    def __init__(self, tape):
        super().__init__(tape)
        self.operands = {}

    def _instr_loop(self, tick, order):
        for uid in order:
            if uid == CHILD and tick in (READ, NEXT):
                self.operands[tick] = tuple(self.nodes[uid].mem[:48])
            super()._instr_loop(tick, [uid])


def last_writes(pool, writer, recipient, seal):
    return {w["address"]: w for w in pool.copy_writes if w["writer"] == writer
            and w["recipient"] == recipient and w["tick"] < seal}


def align_controls(initial):
    excluded = set(PRODUCT)
    result = []
    for address in PRODUCT:
        peer = next(i for i, value in enumerate(initial)
                    if i not in excluded and value == initial[address])
        excluded.add(peer)
        result.append(peer)
    return tuple(result)


def measure(tick, content):
    if tick == READ:
        return "READ", content[1]
    return "NEXT", sum(value * 3 ** i for i, value in enumerate(content[:5])) % 92


def qualify():
    pool = LateProductProbe(fixed_tape())
    assert pool.input_tape_sha256 == EXPECTED_SHA
    observed = {}
    for tick in range(SEAL + 1):
        pool.step(tick)
        if BORN <= tick <= NEXT:
            observed[tick] = tuple(pool.nodes[CHILD].mem[:48])
    born = next(e for e in pool.events if e[:4] == ("BIRTH", BORN, ACTOR, CHILD))
    seal = next(e for e in pool.events if e[:4] == ("BIRTH", SEAL, CHILD, GRANDCHILD))
    assert born and seal
    operands = {(e["uid"], e["tick"]): e for e in pool.trace if e["op"] in (1, 6)}
    final = last_writes(pool, ACTOR, CHILD, BORN)
    assert all(operands[ACTOR, final[a]["source_tick"]]["arg"] == 6 and final[a]["source_op"] == 6
               for a in PRODUCT)
    later = last_writes(pool, CHILD, GRANDCHILD, SEAL)
    assert operands[CHILD, READ]["ptr"] == 1 and operands[CHILD, READ]["op"] == 1
    assert {a for a, w in later.items() if w["source_tick"] == READ} == {1, 15}
    assert pool.operands[READ][1] == later[15]["write_value"] == 0
    next_event = next(e for e in pool.flow_events if e["tick"] == NEXT and e["uid"] == CHILD)
    assert (next_event["op"], next_event["arg"], next_event["next_ptr"]) == (3, 2, 15)
    assert measure(NEXT, pool.operands[NEXT]) == ("NEXT", 15)

    mutations = defaultdict(list)
    for event in pool.generic_writes:
        if event["uid"] == CHILD and event["address"] < 48 and event.get("committed", True):
            mutations[event["tick"]].append((-1, event["address"], event["new"]))
    for event in pool.selfwrites_all:
        if event["writer"] == CHILD and event["ptr"] < 48:
            mutations[event["tick"]].append((CHILD, event["ptr"], event["new"]))
    for write in pool.copy_writes:
        if write["recipient"] == CHILD and write["address"] < 48:
            mutations[write["tick"]].append((write["writer"], write["address"], write["write_value"]))

    initial = observed[BORN]
    controls = align_controls(initial)
    rows = []
    cases = (("control", (), 0), ("product_plus_1", PRODUCT, 1),
             ("product_plus_2", PRODUCT, 2), ("other_plus_1", controls, 1),
             ("other_plus_2", controls, 2))
    for name, addresses, delta in cases:
        state = list(initial)
        for address in addresses:
            state[address] = (state[address] + delta) % 3
        for tick in range(BORN + 1, NEXT + 1):
            state = list(flat(candidate_step(unpack(state), pool.input_tape[tick])))
            writes = sorted(mutations[tick])
            if tick in pool.operands:
                for writer, address, value in writes:
                    if writer < CHILD:
                        state[address] = value
                original = pool.operands[tick]
                if name == "control":
                    assert tuple(state) == original, tick
                operator, natural = measure(tick, original)
                _, projected = measure(tick, state)
                rows.append(dict(run_id=name, tick=tick, uid=CHILD, operation=operator,
                                 edited_addresses="|".join(map(str, addresses)), delta=delta,
                                 natural_result=natural, projected_result=projected,
                                 differs=natural != projected))
                writes = [write for write in writes if write[0] >= CHILD]
            for _, address, value in writes:
                state[address] = value
            if name == "control":
                assert tuple(state) == observed[tick], tick
    return rows


if __name__ == "__main__":
    rows = qualify()
    write_bundle(ROOT, dict(
        runs=[dict(run_id=name, tape_sha=EXPECTED_SHA, method="fixed_natural_content_writes")
              for name in dict.fromkeys(r["run_id"] for r in rows)],
        tables=dict(operands=dict(columns=list(rows[0]), rows=rows)),
    ), prefix=PREFIX)
