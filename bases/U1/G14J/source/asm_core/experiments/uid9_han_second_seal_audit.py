"""Audit the quiet-95372 second seal, its joint content, and UID10 continuation."""
from collections import Counter

from asm_core.csv_export import write_bundle
from asm_core.experiments.uid7_han_seal_lineage_audit import ROOT, FollowProbe, tape_for
from asm_core.tests.reproduce_d12 import coverage

PULSE, FIRST_SEAL, SECOND_SEAL = 95372, 90132, 120730
CHILD = 10
HORIZON = 200000


def build_tape():
    text = list(tape_for("write_avoidance"))
    text[PULSE] = "!"
    base = "".join(text)
    if len(base) < HORIZON:
        unit = base[-4096:]
        base += (unit * ((HORIZON - len(base) + len(unit) - 1) // len(unit)))[:HORIZON - len(base)]
    assert len(base) == HORIZON
    return base


def fetch_events(pool, uid, start):
    events = {event["tick"]: event for event in pool.trace
              if event["uid"] == uid and event["tick"] > start}
    events.update({event["tick"]: event for event in pool.flow_events
                   if event["uid"] == uid and event["tick"] > start})
    return events


def final_content(writes, child, seal):
    final = {}
    for write in writes:
        if write["uid"] == child and write["address"] < 48 and write["tick"] < seal:
            final[write["address"]] = write
    groups = Counter((write["source_tick"], write["source_address"])
                     for write in final.values()
                     if write.get("source_op") == 1 and write.get("source_tick") is not None)
    return final, groups


def main():
    tape = build_tape()
    pool = FollowProbe(tape)
    first = second = None
    parent_before = None
    parent_after = parent_at_second = child_at_second = None
    observed_through = -1
    for tick in range(HORIZON):
        parent_before = tuple(pool.nodes[9].mem[48:]) if 9 in pool.nodes else None
        start = len(pool.events)
        pool.step(tick)
        observed_through = tick
        for event in pool.events[start:]:
            if event[0] == "BIRTH" and event[2:4] == (7, 9):
                first = event
                pool.actor = 9
            elif event[0] == "BIRTH" and event[2:4] == (9, CHILD):
                second = event
                parent_at_second = parent_before
                child_at_second = event[-1]
                pool.actor = CHILD
        if second is not None and parent_after is None and 9 in pool.nodes:
            parent_after = tuple(pool.nodes[9].mem[48:])
        if second is not None and CHILD not in pool.nodes:
            break
    assert first is not None and first[1] == FIRST_SEAL
    assert second is not None and second[1] == SECOND_SEAL
    assert parent_at_second is not None and child_at_second is not None

    first_cov = coverage(pool, 9, 7, first[1], first[-1])
    second_cov = coverage(pool, CHILD, 9, second[1], second[-1])
    program_diff = sum(left != right for left, right in zip(parent_at_second, child_at_second))
    after_diff = (sum(left != right for left, right in zip(parent_after, child_at_second))
                  if parent_after is not None else None)
    final, groups = final_content(pool.writes, CHILD, second[1])
    checks = {(check["tick"], check["ptr"]) for check in pool.copy_checks
              if check["writer"] == 9 and check["recipient"] == CHILD and check["actual_read"]}
    program_final = {}
    for write in pool.writes:
        if write["uid"] == CHILD and 48 <= write["address"] < 92 and write["tick"] < second[1]:
            program_final[write["address"]] = write
    last = {}
    for address in range(48, 92):
        write = program_final.get(address)
        last[address] = (write, bool(write and (write["tick"], address) in checks))

    trace = fetch_events(pool, CHILD, second[1])
    allocations = [event for event in pool.events
                   if event[0] == "ALLOC" and event[2] == CHILD and event[1] > second[1]]
    births = [event for event in pool.events
              if event[0] == "BIRTH" and event[2] == CHILD and event[1] > second[1]]
    child_cov = [(event, coverage(pool, event[3], CHILD, event[1], event[-1])) for event in births]
    max_child_cov = max((cov for _, cov in child_cov), default=None)

    max_fanout = max(groups.values(), default=0)
    accepted = bool(second_cov == 44 and program_diff == 0 and max_fanout >= 2
                    and trace and (allocations or births))
    row = dict(run_id="quiet_95372", uid=CHILD, seal=second[1],
               first_seal=first[1], first_coverage=first_cov,
               second_coverage=second_cov, child_program_diff=program_diff,
               program_equal=program_diff == 0,
               parent_after_diff=after_diff,
               program_equal_after=after_diff == 0 if after_diff is not None else None,
               final_content_cells=len(final), content_read_groups=len(groups),
               program_cells=len(program_final),
               program_verified_cells=sum(verified for _, verified in last.values()),
               seal_read_fanout_max=max_fanout,
               joint_seal=second_cov == 44 and max_fanout >= 2,
               uid10_fetches=len(trace), uid10_alloc_attempts=len(allocations),
               uid10_allocations=len({event[3] for event in allocations}),
               uid10_births=len(births), uid10_max_child_coverage=max_child_cov,
               uid10_present_at_end=CHILD in pool.nodes,
               window_after_birth=observed_through - second[1],
               observed_through=observed_through,
               tape_sha=pool.input_tape_sha256,
               accepted=accepted, from_boot=True)

    content_rows = []
    for address, write in sorted(final.items()):
        content_rows.append(dict(run_id="quiet_95372", tick=write["tick"], uid=CHILD,
                                 address=address, value=write["value"],
                                 source_tick=write.get("source_tick"),
                                 source_op=write.get("source_op"),
                                 source_address=write.get("source_address"),
                                 fanout=groups.get((write.get("source_tick"),
                                                   write.get("source_address")), 0)))
    program_rows = []
    for address in range(48, 92):
        write, verified = last[address]
        program_rows.append(dict(run_id="quiet_95372", tick=second[1], uid=CHILD,
                                 address=address, parent_value=parent_at_second[address - 48],
                                 parent_after_value=(parent_after[address - 48]
                                                     if parent_after is not None else None),
                                 child_value=child_at_second[address - 48],
                                 equal=parent_at_second[address - 48] == child_at_second[address - 48],
                                 equal_after=(parent_after[address - 48] == child_at_second[address - 48]
                                              if parent_after is not None else None),
                                 final_write=write["tick"] if write else None,
                                 final_verified=verified))
    event_rows = [dict(run_id="quiet_95372", tick=event["tick"], uid=CHILD,
                       kind="fetch", pc=event["pc"], op=event["op"],
                       arg=event["arg"], ptr=event["ptr"]) for event in trace.values()]
    event_rows += [dict(run_id="quiet_95372", tick=event[1], uid=CHILD,
                        kind="alloc", pc=None, op=None, arg=None, ptr=None,
                        child=event[3]) for event in allocations]
    event_rows += [dict(run_id="quiet_95372", tick=event[1], uid=CHILD,
                        kind="birth", pc=None, op=None, arg=None, ptr=None,
                        child=event[3], coverage=cov) for event, cov in child_cov]

    assert first_cov == 19 and second_cov == 44
    write_bundle(ROOT, dict(runs=[row], tables={
        "content": dict(columns=list(content_rows[0]) if content_rows else
                        ["run_id", "tick", "uid", "address"], rows=content_rows),
        "program": dict(columns=list(program_rows[0]), rows=program_rows),
        "uid10_events": dict(columns=["run_id", "tick", "uid", "kind", "pc",
                                      "op", "arg", "ptr", "child", "coverage"],
                             rows=event_rows),
    }), prefix="uid9_han_second_seal_audit_")


if __name__ == "__main__":
    main()
