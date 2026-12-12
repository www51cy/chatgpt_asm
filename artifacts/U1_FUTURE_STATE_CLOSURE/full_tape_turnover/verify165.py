"""Reconcile native lifetime, resource use and productive relation use."""

import csv
import json
from collections import Counter, defaultdict
from pathlib import Path
import sys

from asm_core._bootstrap.isa import decode_instruction
from run165 import OUT, assert_restore, load, ns, prepare
from verify_run163 import frames, validate_files
from engineering.candidates.u1_effective_source_inheritance import effective_source_address


def material_at_birth(birth, states, pool):
    _, tick, producer, child, _, program = birth
    node = next(row for row in states[tick] if row[0] == child)
    assert node[3][48:] == program and all(x is not None for x in node[3])
    final = {x["ptr"]: x for x in pool.copy_checks if x["writer"] == producer
             and x["recipient"] == child and x["tick"] <= tick}
    source_backed = 0
    same_address = 0
    for target, row in final.items():
        address = effective_source_address(row, pool.trace)
        if address is None or row["source"]["value"] != node[3][target]:
            continue
        matching = [x for x in pool.trace if (x["tick"], x["uid"], x["child"], x["op"], x["ptr"], x["reg"])
                    == (row["tick"], producer, child, 2, target, row["source"]["value"])]
        assert matching
        source_backed += 1
        same_address += address == target
    return dict(birth=birth[:5], program_source_backed=source_backed, program_same_address=same_address)


def verify(destination):
    original, initial, start, plan = prepare()
    assert load(OUT / "start.json.gz") == start
    checks = validate_files(OUT)
    end = load(OUT / "end.json.gz")
    pool = assert_restore(end, original["fresh"])
    report = json.loads((OUT / "status.json").read_text())
    states = frames(OUT, plan["first"], report["last"])
    assert report["done"] == len(states) <= plan["max_steps"]
    assert pool._next_tick == report["last"] + 1 and ns(pool) == states[report["last"]]
    if report["status"] == "NO_LIVE":
        assert not any(n.live for n in pool.nodes.values())
    else:
        assert report["status"] == "TAPE_COMPLETE" and report["last"] == plan["last_input"]

    events = load(OUT / "events.json.gz")
    original_offsets = {k: len(v) for k, v in vars(initial).items() if isinstance(v, list)}
    assert set(events) == set(original_offsets)
    for name, offset in original_offsets.items():
        assert json.loads(json.dumps(getattr(pool, name)[offset:])) == events[name], name
    tick_slots = Counter(x["tick"] for key in ("trace", "flow_events") for x in events[key])
    assert max(tick_slots.values(), default=0) <= pool.capacity
    assert max(map(len, states.values()), default=len(initial.nodes)) <= pool.capacity

    start_rows = ns(initial)
    old_grant = plan["inherited_unused_grant"]
    source_uid = old_grant["uid"]
    refusals = [row for row in events["refusal_events"] if row["uid"] == source_uid]
    allocations = [x for x in events["events"] if x[0] == "ALLOC"]
    births = [x for x in events["events"] if x[0] == "BIRTH"]
    reclaims = [x for x in events["events"] if x[0] == "RECLAIM"]
    ttl = events["removed"]
    assert ttl == report["ttl_removals"]
    for tick, uid, gen, live, halt in ttl:
        previous = start_rows if tick == plan["first"] else states[tick - 1]
        node = next(x for x in previous if x[0] == uid)
        assert tick - node[4] == pool.ttl and node[2] == gen
        assert uid not in {x[0] for x in states[tick]}
    free = [t for t, nodes in states.items() if len(nodes) < pool.capacity]

    by_slot = defaultdict(list)
    for row in events["trace"]:
        by_slot[row["uid"], row["tick"]].append(row)
    for _, tick, uid in reclaims:
        assert any(row["op"] == 5 for row in by_slot[uid, tick])
    advances = [row for row in events["delivery_events"] if row["kind"] == "advance"]
    scope_slots = {}
    for row in advances:
        producer, child = row["pair"]
        slot, = [x for x in by_slot[producer, row["tick"]]
                 if (x["op"], x["arg"], x["child"], x["ptr"], x["reg"])
                 == (2, 0, child, row["address"], row["source"]["value"])]
        scope_slots[producer, row["tick"], child] = slot["pc"]
        assert effective_source_address(dict(writer=producer, source=row["source"]), pool.trace) is not None
    old_uses = [x for x in advances if x["pair"][0] == source_uid and x["stride"] == old_grant["stride"]]
    old_transaction = [[t, child] for _, t, producer, child in allocations if producer == source_uid]
    old_births = [x[:5] for x in births if x[2] == source_uid]
    next_grants = [x for x in events["delivery_events"] if x["kind"] == "grant"]
    next_uses = [x for x in advances if any(g["uid"] == x["pair"][0] and g["stride"] == x["stride"]
                                           and g["tick"] <= x["tick"] for g in next_grants)]

    transactions = []
    for _, tick, producer, child in allocations:
        scoped = [x for x in advances if x["pair"] == [producer, child]]
        child_slots = [x for x in events["trace"] if x["uid"] == producer and x["tick"] > tick
                       and x["child"] == child]
        end_node = next((x for x in states[report["last"]] if x[0] == child), None)
        transactions.append(dict(
            pair=[producer, child], allocation=tick,
            actual_child_writes=sum((x["op"], x["arg"]) == (2, 0) for x in child_slots),
            scoped_advances=len(scoped), scoped_distinct_cells=len({x["address"] for x in scoped}),
            first_advance=scoped[0] if scoped else None,
            scoped_pcs=dict(Counter(scope_slots[producer, x["tick"], child] for x in scoped)),
            end_content_filled=sum(value is not None for value in end_node[3][:48]) if end_node else None,
            end_program_filled=sum(value is not None for value in end_node[3][48:]) if end_node else None,
        ))
    inherited_pc = original["witness"]["writer_pc"]
    base = original["witness"]["base"]
    expression = next((x for x in old_uses if scope_slots[source_uid, x["tick"], x["pair"][1]] == inherited_pc), None)
    allocated_memory = next((x[3] for x in states[old_transaction[0][0]] if x[0] == source_uid), None) if old_transaction else None
    expression_memory = next((x[3] for x in states[expression["tick"]] if x[0] == source_uid), None) if expression else None

    chronology = []
    for tick, uid, _, _, _ in ttl:
        chronology.append((tick, "TTL", uid, "", ""))
    for name, tick, *ids in allocations + births + reclaims:
        chronology.append((tick, name, ids[0], ids[1] if len(ids) > 1 else "", ""))
    for grant in next_grants:
        chronology.append((grant["tick"], "GRANT", grant["uid"], grant["producer"], grant["stride"]))
    for advance in advances:
        chronology.append((advance["tick"], "ADVANCE", *advance["pair"], advance["stride"]))
    with destination.with_suffix(".csv").open("w", newline="") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(("tick", "event", "uid", "related_uid", "stride"))
        writer.writerows(sorted(chronology, key=lambda x: x[0]))

    old_soft_writes = [x for x in events["trace"] if x["uid"] == source_uid
                       and (x["op"], x["arg"], x["child"]) == (2, 0, -1)]
    result = dict(
        done=len(states), last=report["last"], stop=report["status"], raw_checks=checks,
        actual_step_function=end["payload"]["step_fn_id"], previous_checkpoint=start["sha256"],
        peak_slots=max(tick_slots.values(), default=0), peak_resident=max(map(len, states.values())),
        first_end_tick_with_room=free[0] if free else None,
        ttl_removals=ttl, halt_reclaims=reclaims, exchange_events=events["exchange_events"],
        allocations=allocations, births=[material_at_birth(x, states, pool) for x in births],
        old_grant=old_grant, old_grant_full_refusals=len(refusals),
        old_grant_childless_write_expressions=len(old_soft_writes),
        old_grant_actual_allocations=old_transaction, old_grant_production_births=old_births,
        old_grant_advance_count=len(old_uses),
        transactions=transactions, old_grant_inherited_writer_pc=inherited_pc,
        old_grant_writer_at_allocation=decode_instruction(allocated_memory, inherited_pc) if allocated_memory else None,
        old_grant_first_advance_at_inherited_pc=expression,
        old_grant_first_advance_word=expression_memory[base:base+4] if expression_memory else None,
        old_grant_distinct_addresses_by_child=[
            dict(child=child, cells=len({x["address"] for x in old_uses if x["pair"][1] == child}))
            for child in sorted({x["pair"][1] for x in old_uses})
        ],
        new_grants=next_grants, new_grant_advance_count=len(next_uses),
        first_new_grant_advance=next_uses[0] if next_uses else None,
    )
    destination.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")


if __name__ == "__main__":
    assert __debug__
    verify(Path(sys.argv[1]))
