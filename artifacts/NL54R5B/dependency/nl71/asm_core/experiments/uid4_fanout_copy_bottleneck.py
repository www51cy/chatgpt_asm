"""Locate the first missing step of program transfer in two fan-out branches."""
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

from asm_core.csv_export import write_bundle
from asm_core.experiments.uid3_joint_window_seal_screen import PULSES
from asm_core.experiments.uid4_joint_seal_product_followthrough import ProductProbe
from asm_core.tests.reproduce_d12 import build_tape, coverage

CUT, PULSE = 52530, 52531
ARMS = (("natural", None, 63158), ("jia", "甲", 92530), ("beta", "β", 92530))


def branch(arm):
    name, replacement, end = arm
    chars = list(build_tape())
    for tick in PULSES:
        chars[tick] = "β"
    chars[52005], chars[52065], chars[CUT] = "兛", "媟", "Η"
    if replacement:
        chars[PULSE] = replacement
    pool = ProductProbe("".join(chars))
    for tick in range(end + 1):
        pool.step(tick)
    allocation = next(e for e in pool.events if e[0] == "ALLOC" and e[2] == 4)
    start, child = allocation[1], allocation[3]
    birth = next((e for e in pool.events if e[0] == "BIRTH" and e[2:4] == (4, child)), None)
    cutoff = birth[1] if birth else end + 1
    writes = [w for w in pool.writes if w["uid"] == child and start <= w["tick"] < cutoff]
    trace = [e for e in pool.trace if e["uid"] == 4 and CUT < e["tick"] < cutoff]
    read_by_tick = {e["tick"]: e for e in trace if e["op"] == 1 and 0 <= e["ptr"] < 92}
    read_program = [e for e in read_by_tick.values() if e["ptr"] >= 48 and e["tick"] >= start]
    next_events = [e for e in pool.flow_events if e["uid"] == 4 and start <= e["tick"] < cutoff
                   and e["op"] == 3]
    selected = Counter(e["next_ptr"] for e in next_events)
    reads = Counter(e["ptr"] for e in read_program)
    verified = {(e["tick"], e["ptr"]) for e in pool.copy_checks if e["writer"] == 4
                and e["recipient"] == child and e["actual_read"] and e["tick"] < cutoff}
    write_by_address = defaultdict(list)
    reads_used = Counter()
    for w in writes:
        a = w["address"]
        write_by_address[a].append(w)
        source_read = read_by_tick.get(w["source_tick"])
        if source_read and source_read["ptr"] >= 48:
            reads_used[source_read["ptr"]] += 1
    rows = []
    for a in range(48, 92):
        events = write_by_address[a]
        latest = events[-1] if events else None
        same = [w for w in events if (w["tick"], a) in verified]
        if same:
            assert all(w["source_op"] == 1 and w["source_address"] == a for w in same)
        rows.append(dict(run_id=name, tick=end, uid=child, address=a,
                         next_selections=selected[a], read_fetches=reads[a], subsequent_writes_from_reads=reads_used[a],
                         writes=len(events), first_write=events[0]["tick"] if events else None,
                         same_address_writes=len(same), first_same_address_write=same[0]["tick"] if same else None,
                         final_source_op=latest["source_op"] if latest else None,
                         final_source_pointer=latest["source_address"] if latest else None,
                         final_verified=bool(latest and (latest["tick"], a) in verified)))
    first_write = next((w for w in writes if w["address"] >= 48), None)
    first_copy = next((w for w in writes if (w["tick"], w["address"]) in verified), None)
    cgroups = defaultdict(set)
    for a, events in write_by_address.items():
        if a < 48 and events[-1]["source_op"] in (1, 6):
            latest = events[-1]
            cgroups[latest["source_tick"]].add(a)
    final_count = sum(r["final_verified"] for r in rows)
    assert not birth or final_count == coverage(pool, child, 4, cutoff, birth[-1])
    summary = dict(run_id=name, tape_sha=pool.input_tape_sha256, observed_through=end,
                   allocation=start, child=child, child_birth=birth[1] if birth else None,
                   first_program_selection=next((e["tick"] for e in next_events if e["next_ptr"] >= 48), None),
                   distinct_program_selected=sum(selected[a] > 0 for a in range(48, 92)),
                   first_program_read=read_program[0]["tick"] if read_program else None,
                   program_read_fetches=len(read_program), distinct_program_reads=len(reads),
                   program_read_sources_used=sum(reads_used.values()),
                   first_program_write=first_write["tick"] if first_write else None,
                   first_program_write_address=first_write["address"] if first_write else None,
                   first_program_write_source_op=first_write["source_op"] if first_write else None,
                   first_same_address_write=first_copy["tick"] if first_copy else None,
                   program_writes=sum(len(write_by_address[a]) for a in range(48, 92)),
                   distinct_program_written=sum(bool(write_by_address[a]) for a in range(48, 92)),
                   same_address_writes=len(verified), final_program_sources=final_count,
                   last_content_fanout_groups=sum(len(a) >= 2 for a in cgroups.values()),
                   seal_fetches=sum(e["op"] == 4 and e["child"] == child for e in trace))
    anchors = {summary[k] for k in ("first_program_selection", "first_program_read", "first_program_write")
               if summary[k] is not None}
    timings = {t for anchor in anchors for t in range(anchor - 2, anchor + 4)}
    onset = [dict(run_id=name, tick=e["tick"], uid=4, pc=e["pc"], op=e["op"], arg=e["arg"],
                  ptr=e["ptr"], next_ptr=e.get("next_ptr"))
             for e in sorted(trace + next_events, key=lambda e: e["tick"]) if e["tick"] in timings]
    return summary, rows, onset


def main():
    with ProcessPoolExecutor(max_workers=3) as workers:
        results = list(workers.map(branch, ARMS))
    runs = [r for r, _, _ in results]
    assert [(r["child_birth"], r["final_program_sources"], r["last_content_fanout_groups"])
            for r in runs] == [(63158, 44, 0), (None, 0, 1), (None, 0, 3)]
    rows = [row for _, records, _ in results for row in records]
    onset = [e for _, _, events in results for e in events]
    write_bundle(Path(__file__).resolve().parents[1] / "tests", dict(runs=runs, tables={
        "addresses": dict(columns=list(rows[0]), rows=rows),
        "onset": dict(columns=list(onset[0]), rows=onset)}),
                 prefix="uid4_fanout_copy_bottleneck_")


if __name__ == "__main__":
    main()
