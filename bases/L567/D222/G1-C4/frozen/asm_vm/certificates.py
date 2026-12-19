"""Strict two-cell and construction/activation certificates for observed runs."""
from __future__ import annotations

from collections import defaultdict

from .isa import decode_code
from .observed import ObservedPool, digits


def _require_unmodified(world: ObservedPool) -> None:
    if not world.completed or world.intervened or not world.uses_frozen_law:
        raise ValueError("certificates require a completed, intervention-free run of the frozen law")


def _program_edits(world):
    return {f"content-rule:{event['tick']}:{event['uid']}:{ordinal}": event
            for ordinal, event in enumerate(world.generic_writes)
            if event["region"] == "program" and event["changed"] and event["committed"]}


def _executed_formation(event, edits):
    offset = 4 * event["pc"]
    formations = []
    for token in event["fetched_mutation_tokens"]:
        edit = edits.get(token)
        if (edit is None or edit["tick"] >= event["tick"] or edit["uid"] != event["uid"]
                or not offset <= edit["address"] - 48 < offset + 4):
            continue
        before = edit["program_before"][offset:offset + 4]
        after = edit["program_after"][offset:offset + 4]
        if (after == event["code"] and _opcode(after) == (event["op"], event["arg"])
                and _opcode(before) != _opcode(after)):
            formations.append(dict(token=token, tick=edit["tick"], pc=event["pc"],
                                   old_code=before, new_code=after))
    return formations


def _opcode(code):
    return decode_code(tuple(map(int, code)))


def _matched_fills(records, reads, writes):
    """Index first child fills whose most recent register setter is a matching READ."""
    matched = {}
    last_read = None
    for index, event in enumerate(records):
        key = event["tick"], event["uid"]
        if event["op"] in (1, 6):
            last_read = (event, reads.get(key)) if event["op"] == 1 else None
        write = writes.get(key)
        if write is None or not write["new_cell"] or last_read is None:
            continue
        fetch, read = last_read
        if (read is not None and fetch["child_before"] == write["recipient"]
                and read["tick"] < write["tick"]
                and read["address"] == write["address"] and read["value"] == write["value"]
                and read["origin"] is not None and read["origin"] == write["source_token"]):
            matched[index] = (read, write)
    return matched


def stage4(world: ObservedPool) -> dict:
    """Find B101 strict two-cell windows and the executed NEXT formation evidence."""
    _require_unmodified(world)
    windows = two_cell_windows(world)
    return dict(strict_windows=windows,
                formed_next_windows=sum(bool(w["next_formation"]) for w in windows))


def two_cell_windows(world: ObservedPool) -> list[dict]:
    """Measure strict two-cell windows in a trace, including diagnostic branches."""
    reads = {(r["tick"], r["uid"]): r for r in world.read_events}
    writes = {(w["tick"], w["writer"]): w for w in world.value_writes
              if w["writer"] != w["recipient"]}
    actors = defaultdict(list)
    for event in world.exec_states:
        actors[event["uid"]].append(event)
    edits = _program_edits(world)
    windows = []
    for uid, records in actors.items():
        matched = _matched_fills(records, reads, writes)
        for first_idx, (read1, write1) in matched.items():
            child, address = write1["recipient"], write1["address"]
            advance = next((event for event in records[first_idx + 1:]
                            if (event["op"], event["arg"]) == (3, 0)
                            and event["child_before"] == child
                            and event["ptr_before"] == address
                            and event["ptr_after"] == address + 1), None)
            if advance is None:
                continue
            for read2, write2 in matched.values():
                if (read2["tick"] > advance["tick"] and write2["recipient"] == child
                        and write2["address"] == address + 1):
                    windows.append(dict(writer=uid, child=child, read1_tick=read1["tick"],
                                        write1_tick=write1["tick"], next_tick=advance["tick"],
                                        read2_tick=read2["tick"], write2_tick=write2["tick"],
                                        address1=address, address2=address + 1,
                                        value1=write1["value"], value2=write2["value"],
                                        read1_source=read1["origin"], read2_source=read2["origin"],
                                        next_formation=_executed_formation(advance, edits)))
                    break
    return windows


TAPE_LENGTH = 92
PROGRAM_START = 48


def stage5(world: ObservedPool) -> dict:
    """Check full construction, formed instruction roles, SEAL and offspring fetch."""
    strict = stage4(world)["strict_windows"]
    edits = _program_edits(world)
    exec_at = {(e['uid'], e['tick']): e for e in world.exec_states}
    reports = []
    for birth in world.events:
        if birth[0] != 'BIRTH':
            continue
        _, tick, parent, child, generation, child_program = birth
        seal = exec_at.get((parent, tick))
        alloc_tick = world.hist[child]['alloc_tick']
        allocated = any(tuple(e) == ('ALLOC', alloc_tick, parent, child) for e in world.events)
        fills = {e['address'] for e in world.progress_events
                 if e['writer'] == parent and e['child'] == child and e['new_cell']
                 and alloc_tick < e['tick'] < tick}
        final_writes = {}
        for event in world.value_writes:
            if event['recipient'] == child and alloc_tick < event['tick'] < tick:
                final_writes[event['address']] = event
        program = digits(child_program)
        program_matches = len(program) == 44 and all(
            address in final_writes and final_writes[address]['writer'] == parent
            and str(final_writes[address]['value']) == program[address - PROGRAM_START]
            for address in range(PROGRAM_START, TAPE_LENGTH))
        sealed = bool(seal and seal['op'] == 4 and seal['child_before'] == child)
        first_exec = next((e for e in world.exec_states if e['uid'] == child
                           and e['tick'] >= tick), None)
        executed_birth_program = bool(first_exec and first_exec['gen'] == generation
                                      and digits(first_exec['program']) == program)
        formed_roles = {}
        if sealed:
            seal_program = digits(seal['program'])
            # Require a witnessed construction chain with all four roles formed
            # and still present together in the parent's tape at SEAL.
            for chain in strict:
                if chain['writer'] != parent or chain['child'] != child:
                    continue
                if not alloc_tick < chain['read1_tick'] < chain['write2_tick'] < tick:
                    continue
                roles = {'read': exec_at[parent, chain['read2_tick']],
                         'write': exec_at[parent, chain['write2_tick']],
                         'next': exec_at[parent, chain['next_tick']], 'seal': seal}
                role_witnesses = {}
                for role, event in roles.items():
                    start = 4 * event['pc']
                    code = seal_program[start:start+4]
                    if len(code) != 4 or _opcode(code) != (event['op'], event['arg']):
                        break
                    witnesses = _executed_formation(event, edits)
                    if not witnesses:
                        break
                    role_witnesses[role] = witnesses
                if len(role_witnesses) == 4:
                    formed_roles = role_witnesses
                    break
        checks = dict(parent_allocation=allocated, parent_filled_all_cells=fills == set(range(TAPE_LENGTH)),
                      child_program_matches_writes=program_matches, parent_seal=sealed,
                      offspring_executed_birth_program=executed_birth_program,
                      parent_formed_construction_roles=bool(formed_roles))
        reports.append(dict(parent=parent, child=child, birth_tick=tick,
                            first_fetch_tick=first_exec['tick'] if first_exec else None,
                            checks=checks, formed_roles=formed_roles, certified=all(checks.values())))
    return dict(births=reports, certificates=sum(b['certified'] for b in reports))
