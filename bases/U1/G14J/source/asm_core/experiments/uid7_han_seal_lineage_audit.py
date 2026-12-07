"""Audit terminal provenance and follow UID9 on the unedited remainder of each tape."""
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor

from asm_core.csv_export import write_bundle
from asm_core.experiments.uid7_han_write_avoidance import (
    CHECKPOINTS, KEEP, PREFIX_EDITS, ROOT, ROUTES, FollowProbe, advance, fixed_tape,
)
from asm_core.experiments.uid7_han_create_read_opportunity import make_tape
from asm_core.tests.reproduce_d12 import coverage

CUT = max(CHECKPOINTS)
ARMS = ("baseline", "sequence2", "write_avoidance")


def tape_for(arm):
    if arm == "write_avoidance":
        return fixed_tape()
    tape = list(make_tape())
    tape[89380], tape[89384], tape[89385] = "!", "凩", "ΐ"
    if arm == "sequence2":
        for tick, char in PREFIX_EDITS:
            tape[tick] = char
    return "".join(tape)


def pack(addresses):
    return "|".join(map(str, sorted(addresses)))


def audit(arm):
    tape = tape_for(arm)
    pool, active = FollowProbe(tape), set()
    losses, lifecycle = [], []
    birth = None
    acquired = {}
    for tick in range(len(tape)):
        before = active.copy() if tick > CUT else set()
        write_start = len(pool.writes)
        event_start = len(pool.events)
        if birth is None:
            birth = advance(pool, tick, active)
            if tick in CHECKPOINTS:
                address = CHECKPOINTS[tick]
                assert address in active
                assert any(c["writer"] == 7 and c["recipient"] == 9 and c["tick"] == tick
                           and c["ptr"] == address and c["actual_read"]
                           for c in reversed(pool.copy_checks))
                acquired[address] = tick
            if tick == CUT:
                assert active == KEEP
            for address in sorted(before - active):
                write = next(w for w in pool.writes[write_start:] if w["address"] == address)
                losses.append(dict(run_id=arm, tick=tick, uid=9, address=address,
                                   source_tick=write["source_tick"],
                                   source_address=write["source_address"], write_pc=write["pc"]))
            if birth is not None:
                seal_coverage = coverage(pool, 9, 7, tick, birth[-1])
                assert seal_coverage == len(active)
                last_content = {w["address"]: w for w in pool.writes if w["uid"] == 9
                                and w["address"] < 48}
                groups = Counter(w["source_tick"] for w in last_content.values()
                                 if w["source_op"] == 1 and w["source_tick"] is not None)
                pool.actor = 9
                continue
        else:
            pool.step(tick)
            for event in pool.events[event_start:]:
                kind, at, uid, *tail = event
                if uid == 9 and kind in ("ALLOC", "BIRTH", "RECLAIM"):
                    lifecycle.append(dict(run_id=arm, tick=at, uid=uid, event=kind,
                                          child=tail[0] if tail and kind != "RECLAIM" else None,
                                          program_coverage=coverage(pool, tail[0], 9, at, tail[-1])
                                          if kind == "BIRTH" else None))
            if 9 not in pool.nodes:
                break

    assert birth is not None
    children = {row["child"] for row in lifecycle if row["event"] == "ALLOC"}
    fills = defaultdict(set)
    for w in pool.writes:
        if w["uid"] in children:
            fills[w["uid"]].add(w["address"])
    child_addresses = [
        dict(run_id=arm, tick=tick, uid=child, address=address, written=address in fills[child])
        for child in sorted(children) for address in range(92)
    ]
    fetches = Counter(e["op"] for e in pool.trace if e["uid"] == 9 and e["tick"] > birth[1])
    births = [row for row in lifecycle if row["event"] == "BIRTH"]
    allocation_checks = [a for a in pool.allocations if a[0] > birth[1]]
    route_checks = {e["tick"]: e["next_ptr"] for e in pool.flow_events
                    if e["uid"] == 7 and e["op"] == 3 and e["pc"] == 4}
    if arm == "write_avoidance":
        assert all(route_checks[t] == destination for t, _, _, destination, _ in ROUTES)
    row = dict(run_id=arm, tape_sha=pool.input_tape_sha256, seal=birth[1],
               program_provenance=seal_coverage, retained=pack(KEEP & active),
               missing=pack(set(range(48, 92)) - active), added=pack(active - KEEP),
               checkpoint_ticks="|".join(f"{a}@{t}" for a, t in acquired.items()),
               losses_after_checkpoint=len(losses), seal_read_fanout_max=max(groups.values(), default=0),
               observed_through=tick, uid9_removed=9 not in pool.nodes,
               uid9_alloc_attempts=len(allocation_checks), uid9_allocations=len(children),
               uid9_max_child_fill=max(map(len, fills.values()), default=0),
               uid9_reads=fetches[1], uid9_seal_fetches=fetches[4], uid9_births=len(births),
               uid9_max_birth_coverage=max((b["program_coverage"] for b in births), default=None))
    return row, losses, lifecycle, child_addresses


def main():
    with ProcessPoolExecutor(max_workers=len(ARMS)) as workers:
        results = list(workers.map(audit, ARMS))
    runs = [r[0] for r in results]
    assert [(r["seal"], r["program_provenance"]) for r in runs] == [
        (89423, 18), (89542, 17), (90132, 19)]
    assert [(r["tick"], r["address"], r["source_address"]) for r in results[1][1]
            if r["address"] in {57, 90}] == [(89438, 57, 78), (89459, 90, 58)]
    assert not results[2][1] and runs[2]["added"] == "52"
    losses = [row for _, rows, _, _ in results for row in rows]
    lifecycle = [row for _, _, rows, _ in results for row in rows]
    addresses = [row for _, _, _, rows in results for row in rows]
    write_bundle(ROOT, dict(runs=runs, tables={
        "losses": dict(columns=list(losses[0]), rows=losses),
        "lifecycle": dict(columns=["run_id", "tick", "uid", "event", "child", "program_coverage"],
                          rows=lifecycle),
        "child_addresses": dict(columns=list(addresses[0]), rows=addresses),
    }), prefix="uid7_han_seal_lineage_audit_")


if __name__ == "__main__":
    main()
