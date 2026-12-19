"""Compare the 4th-generation construction before the A->X->A stall.

The A->B->A run reaches 85/92 and then enters a PC5->PC6->PC7->PC5 write loop
at 44,654.  This audit freezes several alternative middle texts, replays each
run once from tick 0, and compares the pre-loop construction.  It answers
whether the loop is specific to B or a control-flow/protection attractor that
also appears under other natural histories.
"""
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256

from asm_core.csv_export import write_bundle
from asm_core.experiments.han_switch_return_audit import B_TEXT, FIRST, RETURN
from asm_core.experiments.uid4_guarded_input_tape import ROOT
from asm_core.experiments.uid5_han_joint_program_drift import DriftProbe
from asm_core.experiments.uid5_han_zero_edit_baseline_audit import pure_sentence_tape

RUN = "preloop_compare"
PARENT, CHILD = 3, 4
MIDDLES = {
    "A": None,
    "B": B_TEXT,
    "C": "春风吹过河岸，燕子飞向田野。",
    "D": "山高水长，日月星辰。",
    "E": "天地玄黄，宇宙洪荒。日月盈昃，辰宿列张。",
    "F": "你好，世界！ABC😀",
    "G": "春风吹过田野，种子如何生长？",
}


def pack(values):
    return "".join("." if value is None else str(value) for value in values)


def tape_for(middle):
    base = pure_sentence_tape()
    if middle is None:
        return base
    length = RETURN - FIRST
    segment = (middle * (length // len(middle) + 1))[:length]
    return base[:FIRST] + segment + base[RETURN:]


def snapshot(pool):
    parent = pool.nodes.get(PARENT)
    child = pool.nodes.get(CHILD)
    if parent is None:
        return None
    source = pool.reg_source.get(PARENT) or {}
    return dict(
        pc=parent.pc, ptr=parent.ptr, reg=parent.reg,
        fault=parent.fault, halt=parent.halt,
        state=pack(parent.mem[:48]), program=pack(parent.mem[48:]),
        child_state=pack(child.mem) if child is not None else "",
        child_live=child.live if child is not None else None,
        child_pc=child.pc if child is not None else None,
        child_ptr=child.ptr if child is not None else None,
        lease="|".join(map(str, sorted(pool.leases.get((PARENT, CHILD), set())))),
        source_tick=source.get("tick"), source_address=source.get("ptr"),
        source_value=source.get("value"),
    )


def detect_cycle(pool, start, end):
    if start is None:
        return None, 0
    events = {event["tick"]: event for event in pool.trace
              if event["uid"] == PARENT and start <= event["tick"] <= end}
    events.update({event["tick"]: event for event in pool.flow_events
                   if event["uid"] == PARENT and start <= event["tick"] <= end})
    ordered = [events[tick] for tick in sorted(events)]
    counts = Counter()
    for index in range(len(ordered) - 2):
        first, second, third = ordered[index:index + 3]
        if second["tick"] != first["tick"] + 1 or third["tick"] != second["tick"] + 1:
            continue
        key = (first["pc"], first["op"], first["arg"], first["ptr"],
               second["pc"], second["op"], second["arg"], second["ptr"],
               third["pc"], third["op"], third["arg"], third["ptr"],
               third.get("next_pc"), third.get("next_ptr"))
        counts[key] += 1
    if not counts:
        return None, 0
    return counts.most_common(1)[0]


def signature(write):
    return (write["address"], write.get("source_tick"),
            write.get("source_op"), write.get("source_address"))


def run(name, middle):
    tape = tape_for(middle)
    pool = DriftProbe(tape)
    boundary = None
    snapshots = {}
    for tick in range(len(tape)):
        if tick == FIRST:
            boundary = snapshot(pool)
        if FIRST <= tick <= RETURN:
            snapshots[tick] = snapshot(pool)
        pool.step(tick)

    allocation = next((event for event in pool.events
                       if event[0] == "ALLOC" and event[2:4] == (PARENT, CHILD)), None)
    birth = next((event for event in pool.events
                  if event[0] == "BIRTH" and event[2:4] == (PARENT, CHILD)), None)
    grandchild_births = [event for event in pool.events
                         if event[0] == "BIRTH" and event[2] == CHILD]
    writes = [write for write in pool.copy_writes
              if write["writer"] == PARENT and write["recipient"] == CHILD]
    writes.sort(key=lambda write: write["tick"])

    common = dict(
        run_id=name, middle="A" if middle is None else middle,
        tape_sha=sha256(tape.encode("utf-8")).hexdigest(),
        allocation=allocation[1] if allocation else None,
        writes=len(writes), child_birth=birth[1] if birth else None,
        grandchild_birth=grandchild_births[0][1] if grandchild_births else None,
        observed_through=len(tape) - 1)

    if allocation is None:
        common.update(status="no_allocation", distinct_addresses=0,
                      content_addresses=0, program_addresses=0,
                      missing_addresses="", last_new_tick=None, last_new_address=None,
                      tail_writes=0, tail_same_signature=0, repeated_address=None,
                      repeated_source=None, loop_detected=False, loop_start=None,
                      loop_read_tick=None, loop_cycle_count=0, loop_pc_sequence="",
                      loop_op_sequence="", loop_arg_sequence="", loop_ptr_sequence="",
                      loop_program="", loop_slots="", loop_ptr=None, loop_reg=None,
                      loop_source_tick=None, loop_source_address=None, loop_lease="")
        return common, [], [], [], boundary
    if not writes:
        common.update(status="no_writes", distinct_addresses=0,
                      content_addresses=0, program_addresses=0,
                      missing_addresses="|".join(map(str, range(92))),
                      last_new_tick=None, last_new_address=None,
                      tail_writes=0, tail_same_signature=0, repeated_address=None,
                      repeated_source=None, loop_detected=False, loop_start=None,
                      loop_read_tick=None, loop_cycle_count=0, loop_pc_sequence="",
                      loop_op_sequence="", loop_arg_sequence="", loop_ptr_sequence="",
                      loop_program="", loop_slots="", loop_ptr=None, loop_reg=None,
                      loop_source_tick=None, loop_source_address=None, loop_lease="")
        return common, [], [], [], boundary

    seen, growth = set(), []
    for write in writes:
        if write["address"] not in seen:
            seen.add(write["address"])
            growth.append(write)
    last_new = growth[-1]
    tail = [write for write in writes if write["tick"] > last_new["tick"]]
    last_signature = signature(writes[-1])
    same_tail = 0
    for write in reversed(writes):
        if signature(write) != last_signature:
            break
        same_tail += 1
    loop_write_start = writes[-same_tail]["tick"] if same_tail else None
    loop_read_tick = writes[-1].get("source_tick")
    loop_end = len(tape) - 1
    cycle, cycle_count = detect_cycle(pool, loop_write_start, loop_end)
    loop_detected = bool(same_tail >= 10 and cycle_count >= 5)

    last_snapshot = snapshots.get(last_new["tick"])
    loop_snapshot = snapshots.get(loop_write_start) if loop_write_start is not None else None
    loop_program = loop_snapshot["program"] if loop_snapshot else ""
    loop_slots = ("|".join(loop_program[4 * pc:4 * pc + 4] for pc in (5, 6, 7))
                  if len(loop_program) >= 44 else "")
    if cycle is None:
        pc_sequence = op_sequence = arg_sequence = ptr_sequence = ""
    else:
        pc_sequence = "|".join(str(cycle[index]) for index in (0, 4, 8))
        op_sequence = "|".join(str(cycle[index]) for index in (1, 5, 9))
        arg_sequence = "|".join(str(cycle[index]) for index in (2, 6, 10))
        ptr_sequence = "|".join(str(cycle[index]) for index in (3, 7, 11))

    common.update(
        status="observed", distinct_addresses=len(seen),
        content_addresses=len([address for address in seen if address < 48]),
        program_addresses=len([address for address in seen if address >= 48]),
        missing_addresses="|".join(map(str, sorted(set(range(92)) - seen))),
        last_new_tick=last_new["tick"], last_new_address=last_new["address"],
        tail_writes=len(tail), tail_same_signature=same_tail,
        repeated_address=writes[-1]["address"], repeated_source=writes[-1].get("source_tick"),
        loop_detected=loop_detected, loop_start=loop_write_start,
        loop_read_tick=loop_read_tick, loop_cycle_count=cycle_count,
        loop_pc_sequence=pc_sequence, loop_op_sequence=op_sequence,
        loop_arg_sequence=arg_sequence, loop_ptr_sequence=ptr_sequence,
        loop_program=loop_program, loop_slots=loop_slots,
        loop_ptr=loop_snapshot["ptr"] if loop_snapshot else None,
        loop_reg=loop_snapshot["reg"] if loop_snapshot else None,
        loop_source_tick=loop_snapshot["source_tick"] if loop_snapshot else None,
        loop_source_address=loop_snapshot["source_address"] if loop_snapshot else None,
        loop_lease=loop_snapshot["lease"] if loop_snapshot else "")

    growth_rows = [dict(
        run_id=name, tick=write["tick"], uid=CHILD, address=write["address"],
        cumulative=index + 1, source_tick=write.get("source_tick"),
        source_op=write.get("source_op"), source_address=write.get("source_address"))
        for index, write in enumerate(growth)]
    loop_rows = [dict(
        run_id=name, tick=loop_write_start, uid=PARENT,
        cycle_length=3 if cycle else 0, cycle_count=cycle_count,
        pc_sequence=pc_sequence, op_sequence=op_sequence,
        arg_sequence=arg_sequence, ptr_sequence=ptr_sequence,
        program=loop_program, slots=loop_slots,
        ptr=loop_snapshot["ptr"] if loop_snapshot else None,
        reg=loop_snapshot["reg"] if loop_snapshot else None,
        source_tick=loop_snapshot["source_tick"] if loop_snapshot else None,
        source_address=loop_snapshot["source_address"] if loop_snapshot else None,
        lease=loop_snapshot["lease"] if loop_snapshot else "")]
    program_rows = []
    for phase, snapshot_row in (("last_new", last_snapshot), ("loop", loop_snapshot)):
        if snapshot_row is None:
            continue
        program_rows.append(dict(
            run_id=name, tick=(last_new["tick"] if phase == "last_new"
                               else loop_write_start),
            uid=PARENT, phase=phase, program=snapshot_row["program"],
            state48=snapshot_row["state"], child_state=snapshot_row["child_state"],
            pc=snapshot_row["pc"], ptr=snapshot_row["ptr"], reg=snapshot_row["reg"],
            source_tick=snapshot_row["source_tick"],
            source_address=snapshot_row["source_address"],
            lease=snapshot_row["lease"]))
    return common, growth_rows, loop_rows, program_rows, boundary


def main():
    arms = list(MIDDLES.items())
    with ProcessPoolExecutor(max_workers=4) as workers:
        outcomes = list(workers.map(run, [name for name, _ in arms],
                                    [middle for _, middle in arms]))
    control = outcomes[0][-1]
    for (name, _), outcome in zip(arms, outcomes):
        if name != "A":
            assert outcome[-1] == control, f"boundary mismatch: {name}"
        else:
            assert outcome[-1] == control

    runs = [outcome[0] for outcome in outcomes]
    tables = {
        "growth": [row for outcome in outcomes for row in outcome[1]],
        "loops": [row for outcome in outcomes for row in outcome[2]],
        "programs": [row for outcome in outcomes for row in outcome[3]],
        "boundaries": [dict(run_id=name, tick=FIRST, uid=PARENT, **boundary)
                       for (name, _), outcome in zip(arms, outcomes)
                       for boundary in [outcome[-1]] if boundary is not None],
    }
    write_bundle(ROOT, dict(runs=runs, tables={
        name: dict(columns=list(rows[0]) if rows else ["run_id", "tick", "uid"], rows=rows)
        for name, rows in tables.items()
    }), prefix="han_switch_preloop_compare_")


if __name__ == "__main__":
    main()
