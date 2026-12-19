"""Follow a retained LOAD product into formation of a successor's LOAD."""
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256

from asm_core.csv_export import write_bundle
from asm_core.experiments.nl13_content_contribution import (
    EXPECTED_SHA, HORIZON, JOINT_CHAR, PULSE, ROOT, DriftProbe, build_tape,
    first_child, summarize_edge,
)
from asm_core.state import candidate_step, flat, unpack

PREFIX = "nl13_product_followthrough_"
UID, BORN = 5, 64287
PRODUCT = (14, 36)
GATES = {67525: (52, 1, 2), 68045: (55, 2, 0)}
DESTINATIONS = (35, 36, 37, 38, 39, 41)
CASES = (
    ("natural", None, False),
    ("opcode_block", 67525, False),
    ("opcode_restore", 67525, True),
    ("operand_block", 68045, False),
    ("operand_restore", 68045, True),
)


def fixed_tape():
    tape = build_tape()
    return tape[:PULSE] + JOINT_CHAR + tape[PULSE + 1:]


class Followthrough(DriftProbe):
    def __init__(self, tape):
        super().__init__(tape)
        self.block_at = None
        self.restore = False
        self.reached = False
        self.capture = False
        self.gate_inputs = {}

    def _gate_node(self, node, tick):
        if self.capture and node.uid == UID and tick in GATES:
            self.gate_inputs[tick] = tuple(node.mem[:48])
        return super()._gate_node(node, tick)

    def _veto_gate(self, ordinal, tick, uid, pc, address, old, val, digest, would_commit):
        if uid == UID and tick == self.block_at:
            assert (address, old, val) == GATES[tick] and would_commit
            self.reached = True
            return True
        return super()._veto_gate(ordinal, tick, uid, pc, address, old, val, digest, would_commit)

    def _step(self, tick):
        if self.restore and tick == self.block_at + 1:
            address, old, new = GATES[self.block_at]
            assert self.nodes[UID].mem[address] == old
            self.nodes[UID].mem[address] = new
        super()._step(tick)


def content_writes(pool):
    writes = defaultdict(list)
    for event in pool.generic_writes:
        if event["uid"] == UID and event["address"] < 48 and event.get("committed", True):
            writes[event["tick"]].append((-1, event["address"], event["new"]))
    for event in pool.selfwrites_all:
        if event["writer"] == UID and event["ptr"] < 48:
            writes[event["tick"]].append((UID, event["ptr"], event["new"]))
    for event in pool.copy_writes:
        if event["recipient"] == UID and event["address"] < 48:
            writes[event["tick"]].append((event["writer"], event["address"], event["write_value"]))
    return writes


def proposal(state):
    digest = sha256(bytes(state)).digest()
    fires = int.from_bytes(digest[:8], "big") % 27 == 0
    address = int.from_bytes(digest[8:16], "big") % 92 if fires else None
    value = int.from_bytes(digest[16:24], "big") % 3 if fires else None
    return digest.hex(), address, value


def project():
    pool = Followthrough(fixed_tape())
    pool.capture = True
    assert pool.input_tape_sha256 == EXPECTED_SHA
    observed = {}
    for tick in range(max(GATES) + 1):
        pool.step(tick)
        if tick >= BORN:
            observed[tick] = tuple(pool.nodes[UID].mem[:48])
    born = next(event for event in pool.events if event[:4] == ("BIRTH", BORN, 4, UID))
    last = {w["address"]: w for w in pool.copy_writes if w["recipient"] == UID and w["tick"] < BORN}
    assert all((last[a]["writer"], last[a]["source_tick"], last[a]["source_op"],
                observed[BORN][a]) == (4, 61419, 6, 2) for a in PRODUCT)
    baseline_word = "".join(map(str, born[-1][4:8]))
    assert baseline_word == "1021"

    source = observed[BORN]
    controls = tuple(a for a, value in enumerate(source) if value == 2 and a not in PRODUCT)[:2]
    mutations = content_writes(pool)
    variants = [
        ("natural", (), 0),
        ("product_to_0", PRODUCT, 0),
        ("product_to_1", PRODUCT, 1),
        ("cell_14_to_0", (14,), 0),
        ("cell_36_to_0", (36,), 0),
        ("other_to_0", controls, 0),
    ]
    rows = []
    for name, addresses, value in variants:
        state = list(source)
        for address in addresses:
            state[address] = value
        for tick in range(BORN + 1, max(GATES) + 1):
            state = list(flat(candidate_step(unpack(state), pool.input_tape[tick])))
            if tick in GATES:
                digest, address, proposed_value = proposal(state)
                original_address, _, original_value = GATES[tick]
                same = (address, proposed_value) == (original_address, original_value)
                if name == "natural":
                    assert tuple(state) == pool.gate_inputs[tick] and same
                rows.append(dict(run_id=name, tick=tick, uid=UID,
                                 changed_addresses="|".join(map(str, addresses)), new_birth_value=value,
                                 gate_digest=digest, proposed_address=address, proposed_value=proposed_value,
                                 same_program_proposal=same))
            for _, address, written in sorted(mutations[tick]):
                state[address] = written
            if name == "natural":
                assert tuple(state) == observed[tick], tick
    return rows, baseline_word


def replay(case):
    name, block_at, restore = case
    pool = Followthrough(fixed_tape())
    assert pool.input_tape_sha256 == EXPECTED_SHA
    pool.block_at, pool.restore = block_at, restore
    for tick in range(HORIZON):
        pool.step(tick)
    assert block_at is None or pool.reached
    loads = {(e["uid"], e["tick"]): e for e in pool.trace if e["op"] == 6}
    births = [event for event in pool.events if event[0] == "BIRTH"]
    allocations = {event[3]: event[1] for event in pool.events if event[0] == "ALLOC"}
    event = first_child(births, UID)
    row, products = summarize_edge(pool, name, event, allocations, loads) if event else ({}, [])
    selected = [r for r in products if r["source_op"] == 6 and r["source_address"] == 6
                and r["retained_addresses"] in {str(address) for address in DESTINATIONS}]
    target_writes = {int(r["retained_addresses"]) for r in selected}
    return dict(run_id=name, tape_sha=pool.input_tape_sha256, blocked_at=block_at,
                restored_at=block_at + 1 if restore else None, observed_through=HORIZON - 1,
                successor_tick=row.get("tick"), program_coverage=row.get("coverage"),
                retained_target_destinations="|".join(map(str, sorted(target_writes))),
                target_count=len(target_writes)), selected


def main():
    projections, birth_word = project()
    with ProcessPoolExecutor(max_workers=3) as executor:
        results = list(executor.map(replay, CASES))
    runs = [r[0] for r in results]
    assert (runs[0]["successor_tick"], runs[0]["program_coverage"], runs[0]["target_count"]) == (70462, 42, 6)
    products = [r for _, rows in results for r in rows]
    write_bundle(ROOT, dict(runs=runs, tables=dict(
        products=dict(columns=list(products[0]), rows=products),
    )), prefix=PREFIX)
    projection_runs = [dict(run_id=name, tape_sha=EXPECTED_SHA, birth_word=birth_word,
                            method="fixed_natural_content_writes")
                       for name in dict.fromkeys(r["run_id"] for r in projections)]
    write_bundle(ROOT, dict(runs=projection_runs, tables=dict(
        gates=dict(columns=list(projections[0]), rows=projections),
    )), prefix=PREFIX + "projected_")


if __name__ == "__main__":
    main()
