"""Screen additional natural tapes for inherited non-copy construction maps."""
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
from pathlib import Path
from random import Random

from asm_core import BootstrapPool
from asm_core.csv_export import write_bundle
from asm_core.experiments.rc3_natural_opportunities import SWITCH
from asm_core.experiments.rc3_natural_opportunities import semantic
from asm_core.tests.reproduce_d12 import SEED, TEXT, build_tape, coverage

SEEDS = (71, 97, 101, 131)
BUDGET = 130000


def replay(order_seed, split=SWITCH, *, tape_override=None, run_id=None, report_fanout=False,
           program_history_child=None):
    order = list(TEXT)
    Random(order_seed).shuffle(order)
    cycle = "".join(order)
    name = run_id or (f"permute{order_seed}" if split == SWITCH else f"cut{split}_permute{order_seed}")
    tape = (tape_override if tape_override is not None else
            build_tape()[:split] + "".join(cycle[(t - 2000) % len(cycle)] for t in range(split, BUDGET)))
    if tape_override is not None:
        cycle = None
    pool = BootstrapPool(SEED, input_tape=tape, budget=len(tape), capacity=3, ttl=40000,
                         input_law="widened")
    material = {}
    index = 0
    pending = None
    initial_fill = peak_fill = None
    for tick in range(min(BUDGET, len(tape))):
        if tick == split:
            pending = next((node.uid for node in pool.nodes.values() if not node.live), None)
            if pending is not None:
                initial_fill = peak_fill = sum(v is not None for v in pool.nodes[pending].mem)
        pool.step(tick)
        if pending is not None and pending in pool.nodes and not pool.nodes[pending].live:
            peak_fill = max(peak_fill, sum(v is not None for v in pool.nodes[pending].mem))
        for e in pool.events[index:]:
            if e[0] == "BIRTH":
                material[e[3]] = tuple(pool.nodes[e[3]].mem)
        index = len(pool.events)
        if not any(node.live for node in pool.nodes.values()):
            break
    births = [e for e in pool.events if e[0] == "BIRTH"]
    expected = [(2245, 0, 1), (3339, 1, 2), (20180, 1, 3), (58185, 3, 4)]
    assert [e[1:4] for e in births if e[1] < split] == [e for e in expected if e[0] < split]
    birth_by_child = {e[3]: e for e in births}
    final_writes = defaultdict(dict)
    write_history = defaultdict(list)
    register = {}
    program_changes = defaultdict(list)
    semantic_gate_changes = defaultdict(list)
    for gate in pool.generic_writes:
        if gate["changed"] and gate["address"] >= 48:
            pc = (gate["address"] - 48) // 4
            program_changes[gate["uid"], pc].append((gate["tick"], -1))
            before, after = (gate[k][4 * pc:4 * pc + 4] for k in ("program_before", "program_after"))
            if semantic(before) != semantic(after):
                semantic_gate_changes[gate["uid"], pc].append(gate["tick"])
    for write in pool.provenance:
        if write["changed"]:
            program_changes[write["recipient"], (write["ptr"] - 48) // 4].append(
                (write["tick"], write["writer"]))
    for e in pool.trace:
        uid, at, op, arg, ptr = (e[k] for k in ("uid", "tick", "op", "arg", "ptr"))
        if op in (1, 6):
            register[uid] = (at, op, ptr if op == 1 or arg == 8 else arg, e["pc"])
        child = e["child"]
        if (op, arg) == (2, 0) and child in birth_by_child and e["reg"] is not None:
            birth = birth_by_child[child]
            if uid == birth[2] and at < birth[1] and 0 <= ptr < 92:
                final_writes[child][ptr] = (at, e["reg"], register.get(uid), e["pc"])
                write_history[child].append((ptr, final_writes[child][ptr]))

    rows, cells = [], []
    maps, scores = {}, {}
    for _, at, parent, child, _, program in births:
        writes = final_writes[child]
        assert set(writes) == set(range(92))
        assert tuple(writes[a][1] for a in range(92)) == material[child]
        scores[child] = coverage(pool, child, parent, at, program)
        sources = [writes[a][2] for a in range(92)]
        source_groups = {}
        source_map = []
        processed = []
        nonidentity_write_ticks = []
        actor_birth = birth_by_child.get(parent)

        def unchanged(pc, instruction_tick):
            return actor_birth is not None and not any(
                (actor_birth[1], actor_birth[2]) < change < (instruction_tick, parent)
                for change in program_changes[parent, pc])

        for address, source in enumerate(sources):
            stamp, op, read_address, read_pc = source
            group = source_groups.setdefault(stamp, len(source_groups))
            source_map.append((op, read_address, group))
            nonidentity = op != 1 or read_address != address
            if nonidentity:
                nonidentity_write_ticks.append(writes[address][0])
            endpoints = unchanged(read_pc, stamp) and unchanged(writes[address][3], writes[address][0])
            if nonidentity and endpoints:
                processed.append(address)
            if at >= split:
                cells.append(dict(run_id=name, tick=at, uid=child, parent=parent, address=address,
                                  value=writes[address][1], source_tick=stamp, source_op=op,
                                  source_address=read_address, write_tick=writes[address][0],
                                  read_pc=read_pc, write_pc=writes[address][3],
                                  nonidentity=int(nonidentity), both_endpoint_words_unmodified=int(endpoints)))
        maps[child] = source_map
        first_source = min(source_groups)
        stable = not any(g["uid"] == parent and first_source <= g["tick"] <= at
                         and g["changed"] and g["address"] >= 48 for g in pool.generic_writes)
        stable &= not any(w["recipient"] == parent and first_source <= w["tick"] <= at and w["changed"]
                          for w in pool.provenance)
        identity = source_map == [(1, a, a) for a in range(92)]
        if at >= split:
            by_read = defaultdict(list)
            for address, item in write_history[child]:
                if address < 48 and item[2] is not None:
                    by_read[item[2]].append((address, item))
            surviving_reads = []
            for (read_tick, _, _, read_pc), linked in by_read.items():
                if len({address for address, _ in linked}) < 2:
                    continue
                change = next((t for t in semantic_gate_changes[parent, read_pc]
                               if read_tick < t < linked[-1][1][0]), None)
                if change is None:
                    continue
                after_change = [(a, w) for a, w in linked if w[0] > change]
                if len({a for a, _ in after_change}) >= 2:
                    surviving_reads.append(len({a for a, w in after_change if writes[a] == w}))
            valid_writes = {(c["ptr"], c["tick"]) for c in pool.copy_checks
                            if c["writer"] == parent and c["recipient"] == child and c["actual_read"]}
            snapshot, verified_now, lost = {}, set(), set()
            first_loss = None
            early_processing = {}
            repairs = 0
            for address, item in write_history[child]:
                snapshot[address] = item
                if address < 48:
                    continue
                if (address, item[0]) in valid_writes:
                    if address in lost:
                        repairs += 1
                        lost.remove(address)
                    verified_now.add(address)
                elif address in verified_now:
                    verified_now.remove(address)
                    lost.add(address)
                    if first_loss is None:
                        first_loss = item[0]
                        early_processing = {a: w for a, w in snapshot.items() if a < 48
                                            and w[2] and (w[2][1] != 1 or w[2][2] != a)}
            last_processing = max(nonidentity_write_ticks, default=None)
            faithful_late = {c["ptr"] for c in pool.copy_checks
                             if last_processing is not None and c["writer"] == parent
                             and c["recipient"] == child and c["actual_read"]
                             and c["tick"] == writes[c["ptr"]][0] and c["tick"] > last_processing}
            rows.append(dict(run_id=name, tick=at, uid=child, parent=parent, coverage=scores[child],
                             child_pc3_word="".join(map(str, program[12:16])),
                             child_pc4_word="".join(map(str, program[16:20])),
                             parent_birth_coverage=scores.get(parent), identity_source_map=int(identity),
                             distinct_source_events=len(source_groups), final_source_window_stable=int(stable),
                             source_map_sha256=sha256(repr(source_map).encode()).hexdigest(),
                             nonidentity_cells=sum(op != 1 or read_address != address
                                                   for address, (op, read_address, _) in enumerate(source_map)),
                             nonidentity_cells_with_inherited_endpoints=len(processed),
                             last_retained_nonidentity_write=last_processing,
                             final_verified_program_cells_written_after_processing=len(faithful_late),
                             first_program_provenance_loss=first_loss, repaired_program_losses=repairs,
                             processing_at_first_loss=len(early_processing),
                             earlier_processing_kept=sum(writes[a] == item
                                                         for a, item in early_processing.items()),
                             reads_writing_multiple_content_cells_after_gate_change=len(surviving_reads),
                             max_cells_from_surviving_read_at_birth=max(surviving_reads, default=0),
                             child_next_allocation=next((e[1] for e in pool.events
                                                         if e[0] == "ALLOC" and e[2] == child), None),
                             repeats_parent_map=int(maps.get(parent) == source_map),
                             parent_and_child_faithful=int(scores.get(parent) == scores[child] == 44)))
            if report_fanout:
                rows[-1]["attempted_content_fanout_groups"] = sum(
                    len({address for address, _ in linked}) >= 2 for linked in by_read.values())
                rows[-1]["parent_pc3_load8_fetches"] = sum(
                    e["uid"] == parent and (e["pc"], e["op"], e["arg"]) == (3, 6, 8)
                    and (actor_birth is None or actor_birth[1] < e["tick"]) and e["tick"] < at
                    for e in pool.trace)
    run = dict(run_id=name, seed=SEED, cycle=cycle, tape_sha=pool.input_tape_sha256,
               split_tick=split, budget=BUDGET, last_tick=tick, post_split_births=len(rows),
               pending_at_split=pending, pending_initial_fill=initial_fill, pending_peak_fill=peak_fill,
               faithful_births=sum(r["coverage"] == 44 for r in rows),
               faithful_births_with_nonidentity_and_inherited_endpoints=sum(
                   r["coverage"] == 44 and r["nonidentity_cells_with_inherited_endpoints"] > 0 for r in rows))
    if program_history_child is not None:
        parent = next(e[2] for e in pool.events if e[0] == "ALLOC" and e[3] == program_history_child)
        parent_birth = birth_by_child.get(parent)
        run["construction_parent_birth"] = (parent_birth[1], parent_birth[-1]) if parent_birth else None
        checked = {(c["tick"], c["ptr"]) for c in pool.copy_checks
                   if c["writer"] == parent and c["recipient"] == program_history_child and c["actual_read"]}
        run["program_history"] = [
            dict(tick=item[0], address=address, value=item[1], source=item[2], pc=item[3],
                 verified=(item[0], address) in checked)
            for address, item in write_history[program_history_child]]
        run["construction_program_writes"] = [
            dict(w, verified=(w["tick"], w["ptr"]) in checked)
            for w in pool.provenance if w["writer"] == parent and w["recipient"] == program_history_child
            and not w["selfwrite"]]
        run["construction_pc_moves"] = [
            e for e in pool.flow_events if e["uid"] == parent and e["tick"] >= split]
        run["construction_seals"] = [
            e for e in pool.trace if e["uid"] == parent and e["op"] == 4 and e["tick"] >= split]
        run["construction_parent_gate_writes"] = [
            e for e in pool.generic_writes if e["uid"] == parent and e["changed"] and e["address"] >= 48]
        run["construction_parent_isa_writes"] = [
            e for e in pool.provenance if e["recipient"] == parent and e["changed"]]
        target_birth = birth_by_child.get(program_history_child)
        if target_birth is not None:
            seal_tick = target_birth[1]
            run["construction_seal_path"] = sorted(
                (e for records in (pool.trace, pool.flow_events) for e in records
                 if e["uid"] == parent and seal_tick - 20 <= e["tick"] <= seal_tick),
                key=lambda e: e["tick"])
    if report_fanout and pending is not None:
        actor = next(e[2] for e in pool.events if e[0] == "ALLOC" and e[3] == pending)
        source_tick = None
        content_targets = defaultdict(set)
        for e in pool.trace:
            if e["uid"] != actor:
                continue
            if e["op"] in (1, 6):
                source_tick = e["tick"]
            elif ((e["op"], e["arg"], e["child"]) == (2, 0, pending)
                  and e["tick"] >= split and source_tick is not None
                  and 0 <= e["ptr"] < 48):
                content_targets[source_tick].add(e["ptr"])
        run["pending_multi_content_write_fetch_groups"] = sum(
            len(targets) >= 2 for targets in content_targets.values())
        run["pending_parent_first_pc3_load8"] = next((
            e["tick"] for e in pool.trace if e["uid"] == actor and e["tick"] >= split
            and (e["pc"], e["op"], e["arg"]) == (3, 6, 8)), None)
        run["pending_parent_first_gate_pc3_2022"] = next((
            e["tick"] for e in pool.generic_writes if e["uid"] == actor and e["tick"] >= split
            and 60 <= e["address"] < 64 and e["program_before"][12:16] != "2022"
            and e["program_after"][12:16] == "2022"), None)
    return run, rows, cells


def main():
    with ProcessPoolExecutor(max_workers=4) as workers:
        results = list(workers.map(replay, SEEDS))
    runs = [r[0] for r in results]
    tables = {"births": [row for r in results for row in r[1]],
              "cells": [row for r in results for row in r[2]]}
    write_bundle(Path(__file__).resolve().parents[1] / "tests", dict(runs=runs, tables={
        name: dict(columns=list(rows[0]) if rows else ["run_id", "tick", "uid"], rows=rows)
        for name, rows in tables.items()}), prefix="rc14_natural_replication_screen_")


if __name__ == "__main__":
    main()
