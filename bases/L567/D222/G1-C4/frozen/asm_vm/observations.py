"""Finite research measurements over the observed machine or archived streams."""
from __future__ import annotations

from collections import Counter, defaultdict
from collections.abc import Iterable, Mapping
from hashlib import sha256


def source_matched_child_writes(world, *, uid: int = 0) -> list[dict]:
    """Return child writes with an earlier READ of the same address, value and origin."""
    reads = {(r["address"], r["value"], r["origin"]): r["tick"]
             for r in reversed(world.read_events) if r["uid"] == uid and r["kind"] == "READ"}
    return [w for w in world.value_writes if w["writer"] == uid and w["recipient"] != uid
            and reads.get((w["address"], w["value"], w["source_token"]), w["tick"]) < w["tick"]]


def gate_formation_intervals(world, *, uid: int, pc: int, code: str, end_tick: int) -> list[dict]:
    """Measure gate-formed instructions until overwrite or the exclusive observation end."""
    offset = 4 * pc
    latest = None
    intervals = []
    for gate in world.generic_writes:
        if (gate["uid"] != uid or gate["tick"] >= end_tick or gate["region"] != "program"
                or not gate["changed"] or not gate["committed"]):
            continue
        before = gate["program_before"][offset:offset + 4]
        after = gate["program_after"][offset:offset + 4]
        if before != code and after == code:
            latest = gate["tick"]
        elif latest is not None and before == code and after != code:
            intervals.append((latest, gate["tick"], after))
            latest = None
    if latest is not None:
        intervals.append((latest, end_tick, "UNCHANGED_AT_END"))
    fetches = [e for e in world.exec_states if e["uid"] == uid and e["pc"] == pc]
    rows = []
    for first, end, reason in intervals:
        inside = [e for e in fetches if first < e["tick"] < end]
        if any(e["code"] != code for e in inside):
            raise ValueError("fetch contradicts the gate-derived instruction interval")
        rows.append(dict(formed_tick=first, valid_through_tick=end - 1,
                         ended_before_or_at_tick=end, exit_code_or_end=reason,
                         fetch_ticks_in_interval=[e["tick"] for e in inside]))
    return rows


def pc4_successor_trace(world, *, uid: int = 0, end_tick: int = 340) -> dict:
    """Trace PC4 NEXT and the subsequent PC6 READ, PC7 WRITE and PC8 NEXT."""
    fetches = [e for e in world.exec_states if e["uid"] == uid and e["tick"] < end_tick]
    advances = [e for e in fetches if (e["pc"], e["op"], e["arg"]) == (4, 3, 0)
                and e["ptr_after"] == e["ptr_before"] + 1]
    first = advances[0]["tick"] if advances else -1
    after = [e for e in fetches if first >= 0 and e["tick"] > first]
    pc6_fetches = [e["tick"] for e in after if e["pc"] == 6]
    reads = [e["tick"] for e in after if (e["pc"], e["op"]) == (6, 1)]
    writes = [e["tick"] for e in after if (e["pc"], e["op"], e["arg"]) == (7, 2, 0)]
    nexts = [e["tick"] for e in after if (e["pc"], e["op"], e["arg"]) == (8, 3, 0)
             and e["ptr_after"] == e["ptr_before"] + 1]
    formations = {pc: [r["formed_tick"] for r in gate_formation_intervals(
        world, uid=uid, pc=pc, code=code, end_tick=end_tick)]
        for pc, code in ((6, "0100"), (7, "0200"), (8, "1000"))}
    return dict(pc4_next=[e["tick"] for e in advances], pc6_fetches=pc6_fetches,
                pc6_reads=reads, pc7_writes=writes, pc8_nexts=nexts, formations=formations,
                ordered_chains=sum(read < write < advance for read in reads for write in writes
                                   for advance in nexts))


def event_stream_digest(rows: Iterable[Mapping[str, str]], *, start_tick: int) -> str:
    """Hash an ordered recorded suffix while ignoring its case identifier."""
    digest = sha256()
    for row in rows:
        if int(row["tick"]) >= start_tick:
            digest.update(("\x1f".join(value for key, value in row.items() if key != "case")
                           + "\n").encode())
    return digest.hexdigest()


def state_quotient(states: Mapping[str, str], signatures: Mapping[str, tuple]) -> dict:
    """Group the observed worlds by state and by declared recorded futures."""
    if not states or states.keys() != signatures.keys():
        raise ValueError("states and suffix signatures must cover the same nonempty case set")
    sizes = Counter(states.values())
    futures_by_state = defaultdict(set)
    states_by_future = defaultdict(set)
    for case, state in states.items():
        signature = signatures[case]
        futures_by_state[state].add(signature)
        states_by_future[signature].add(state)
    nonminimal = next((sorted(group) for group in states_by_future.values() if len(group) > 1), None)
    return dict(worlds=len(states), distinct_H4=len(sizes),
                different_future_signatures=len(states_by_future), max_H4_class_size=max(sizes.values()),
                distinct_H4_classes_per_future_max=max(map(len, states_by_future.values())),
                non_minimal_state_pair=nonminimal,
                divergent_classes={key: len(group) for key, group in futures_by_state.items()
                                   if len(group) > 1})
