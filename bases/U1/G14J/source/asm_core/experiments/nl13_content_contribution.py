"""Follow two linked retained content products in the fixed quiet history."""
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256

from asm_core.csv_export import write_bundle
from asm_core.experiments.uid4_guarded_input_tape import ROOT
from asm_core.experiments.uid5_han_joint_118359_next_link_audit import (
    EXPECTED_SHA, JOINT_CHAR, PULSE, build_tape,
)
from asm_core.experiments.uid5_han_joint_program_drift import DriftProbe, HORIZON
from asm_core.state import flat, unpack
from asm_core.tests.reproduce_d12 import coverage

PREFIX = "nl13_content_contribution_"
PRODUCTS = {3: (15170, tuple(range(27, 40))), 4: (52530, (0, 11))}
CASES = (
    ("natural", None, 0, False, None),
    ("uid3_product_1", 3, 1, False, None),
    ("uid3_product_2", 3, 2, False, None),
    ("uid3_product_subset_1", 3, 1, False, 11),
    ("uid3_other_1", 3, 1, True, 11),
    ("uid4_product_1", 4, 1, False, None),
    ("uid4_product_2", 4, 2, False, None),
    ("uid4_other_1", 4, 1, True, None),
)


def select_controls(content, addresses, excluded):
    """Match the number and birth values at addresses outside the product."""
    values = defaultdict(list)
    for address, value in reversed(list(enumerate(content))):
        if address not in excluded:
            values[value].append(address)
    if any(len(values[value]) < sum(content[a] == value for a in addresses)
           for value in {content[a] for a in addresses}):
        raise ValueError("insufficient disjoint birth cells of the same values")
    return tuple(values[content[address]].pop() for address in addresses)


def first_child(births, parent):
    return next((birth for birth in births if birth[2] == parent), None)


def summarize_edge(pool, name, event, allocations, loads):
    _, tick, parent, child, generation, program = event
    writes = [w for w in pool.copy_writes if w["writer"] == parent and w["recipient"] == child
              and w["tick"] < tick]
    final = {w["address"]: w for w in writes}
    assert set(final) == set(range(92))
    before = pool.uid_before[tick, parent]
    groups = defaultdict(list)
    load_groups = defaultdict(list)
    for address, w in final.items():
        if address < 48 and w["source_op"] == 1:
            groups[w["source_tick"], w["source_address"], w["source_value"]].append(address)
        if address < 48 and w["source_op"] == 6:
            load = loads[parent, w["source_tick"]]
            source_address = load["arg"] if load["arg"] <= 7 else load["ptr"]
            load_groups[w["source_tick"], source_address, w["write_value"]].append(address)
    relation_rows = [
        dict(run_id=name, tick=source_tick, uid=parent, child=child, seal=tick,
             source_op=op, source_address=source_address, source_value=source_value,
             retained_addresses="|".join(map(str, sorted(addresses))), destinations=len(addresses))
        for op, by_source in ((1, groups), (6, load_groups))
        for (source_tick, source_address, source_value), addresses in sorted(by_source.items())
        if len(addresses) > 1 or source_address not in addresses
    ]
    allocation = allocations[child]
    row = dict(run_id=name, tick=tick, uid=child, parent=parent, generation=generation,
               allocation=allocation, coverage=coverage(pool, child, parent, tick, program),
               program_diff=sum(a != b for a, b in zip(before, program)),
               retained_fanout=max(map(len, groups.values()), default=0),
               retained_load_fanout=max(map(len, load_groups.values()), default=0),
               retained_transfers=len(relation_rows),
               both_0_and_11_from_read_0=any(
                   source == 0 and {0, 11} <= set(addresses)
                   for (_, source, _), addresses in groups.items()),
               both_14_and_36_from_load_7=any(
                   source == 7 and {14, 36} <= set(addresses)
                   for (_, source, _), addresses in load_groups.items()))
    return row, relation_rows


def replay(case):
    name, target, delta, matched, count = case
    original = build_tape()
    tape = original[:PULSE] + JOINT_CHAR + original[PULSE + 1:]
    assert sha256(tape.encode()).hexdigest() == EXPECTED_SHA
    pool = DriftProbe(tape)
    cut, edit_row, first_step = None, None, None
    if target is not None:
        cut, product_addresses = PRODUCTS[target]
        addresses = product_addresses[:count]
    for tick in range(HORIZON):
        gate_start = len(pool.generic_writes)
        pool.step(tick)
        if tick == cut:
            node = pool.nodes[target]
            assert node.live and node.born == cut
            original_content = tuple(node.mem[:48])
            assert {original_content[address] for address in addresses} == {0}
            if matched:
                addresses = select_controls(original_content, addresses, product_addresses)
            for address in addresses:
                node.mem[address] = (node.mem[address] + delta) % 3
            state_before = tuple(node.mem[:48])
            first_step = tuple(flat(pool.step_fn(unpack(state_before), tape[tick + 1])))
            natural_first_step = tuple(flat(pool.step_fn(unpack(original_content), tape[tick + 1])))
            edit_row = dict(
                run_id=name, tick=tick, uid=target, matched_other_cells=matched, delta=delta,
                addresses="|".join(map(str, addresses)), natural_birth_content="".join(map(str, original_content)),
                diagnostic_birth_content="".join(map(str, state_before)),
                next_input=tape[tick + 1], natural_after_input="".join(map(str, natural_first_step)),
                diagnostic_after_input="".join(map(str, first_step)),
                changed_after_input="|".join(str(a) for a, (x, y) in enumerate(
                    zip(natural_first_step, first_step)) if x != y),
                natural_next_gate_digest=sha256(bytes(natural_first_step)).hexdigest(),
                diagnostic_next_gate_digest=sha256(bytes(first_step)).hexdigest(),
                next_gate_address=None, next_gate_changed=None)
        if cut is not None and tick == cut + 1:
            gate = next((w for w in pool.generic_writes[gate_start:] if w["uid"] == target), None)
            if gate is not None:
                assert gate["state_sha256"] == sha256(bytes(first_step)).hexdigest()
                edit_row.update(next_gate_address=gate["address"], next_gate_changed=gate["changed"])

    births = [event for event in pool.events if event[0] == "BIRTH"]
    allocations = {event[3]: event[1] for event in pool.events if event[0] == "ALLOC"}
    loads = {(event["uid"], event["tick"]): event for event in pool.trace if event["op"] == 6}
    edges, relations = [], []
    parent = 3
    for _ in range(3):
        event = first_child(births, parent)
        if event is None:
            break
        row, events = summarize_edge(pool, name, event, allocations, loads)
        edges.append(row)
        relations.extend(events)
        parent = row["uid"]
    summary = dict(
        run_id=name, input_class="designed_tape", tape_sha=pool.input_tape_sha256,
        observed_through=HORIZON - 1, intervention_target=target,
        matched_other_cells=matched, delta=delta, global_births=len(births),
        first_successor_tick=edges[0]["tick"] if edges else None,
        first_successor_fanout=edges[0]["retained_fanout"] if edges else None,
        next_successor_tick=edges[1]["tick"] if len(edges) > 1 else None,
        next_successor_fanout=edges[1]["retained_fanout"] if len(edges) > 1 else None,
        next_successor_load_fanout=edges[1]["retained_load_fanout"] if len(edges) > 1 else None,
        third_successor_tick=edges[2]["tick"] if len(edges) > 2 else None,
        third_successor_fanout=edges[2]["retained_fanout"] if len(edges) > 2 else None,
    )
    return summary, edges, relations, [edit_row] if edit_row is not None else []


def main():
    with ProcessPoolExecutor(max_workers=4) as executor:
        results = list(executor.map(replay, CASES))
    natural = results[0][1]
    assert [(row["tick"], row["uid"], row["coverage"], row["retained_fanout"])
            for row in natural[:2]] == [(52530, 4, 44, 2), (64287, 5, 44, 1)]
    assert natural[0]["both_0_and_11_from_read_0"]
    assert natural[1]["both_14_and_36_from_load_7"]
    tables = {}
    for index, name in enumerate(("births", "relations", "interventions"), 1):
        rows = [row for result in results for row in result[index]]
        columns = list(rows[0]) if rows else ["run_id", "tick", "uid"]
        tables[name] = dict(columns=columns, rows=rows)
    write_bundle(ROOT, dict(runs=[r[0] for r in results], tables=tables), prefix=PREFIX)


if __name__ == "__main__":
    main()
