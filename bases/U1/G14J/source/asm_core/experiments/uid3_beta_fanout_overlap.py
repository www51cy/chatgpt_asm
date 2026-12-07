"""Align natural same-read fan-out with two successive 44/44 constructions."""
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

from asm_core.csv_export import write_bundle
from asm_core.experiments.rc14_natural_replication_screen import replay
from asm_core.experiments.uid1_joint_seal_successor import PULSE
from asm_core.experiments.uid3_successor_seal_sources import SECOND
from asm_core.tests.reproduce_d12 import build_tape

PULSES = (PULSE, SECOND, 26953)
TARGETS = ((4, 3, 52006), (5, 4, 57441))


def audit(target):
    child, parent, seal = target
    name = f"beta_uid{parent}_to_uid{child}"
    text = list(build_tape())
    for tick in PULSES:
        text[tick] = "β"
    run, births, _ = replay(0, PULSE, tape_override="".join(text), run_id=name,
                            program_history_child=child)
    record = next(b for b in births if b["uid"] == child and b["parent"] == parent)
    assert (record["tick"], record["coverage"]) == (seal, 44)
    final = {}
    verified = set()
    by_source = defaultdict(set)
    ever = defaultdict(set)
    source_events = defaultdict(list)
    full = first_fanout = opened = None
    windows = []
    content_source = {}
    multigroups = set()
    group_losses = {}
    final_fanout_loss = None
    verified_at_final_fanout_loss = None
    max_concurrent_fanout_groups = 0
    for w in run["program_history"]:
        address, tick, source = w["address"], w["tick"], w["source"]
        final[address] = w
        if address >= 48:
            if w["verified"]:
                verified.add(address)
                if len(verified) == 44 and full is None:
                    full = tick
            else:
                verified.discard(address)
        else:
            previous = content_source.pop(address, None)
            stamp = source[0] if source and source[1] in (1, 6) else None
            if previous is not None and previous != stamp:
                by_source[previous].remove(address)
                if len(by_source[previous]) == 1 and previous in multigroups:
                    multigroups.remove(previous)
                    group_losses[previous] = (tick, address, source[0] if source else None)
                    if not multigroups:
                        final_fanout_loss = tick
                        verified_at_final_fanout_loss = len(verified)
            if stamp is not None:
                content_source[address] = stamp
                by_source[stamp].add(address)
                ever[stamp].add(address)
                source_events[stamp].append((tick, address, source))
                if len(by_source[stamp]) >= 2:
                    multigroups.add(stamp)
                    if first_fanout is None:
                        first_fanout = tick
        max_concurrent_fanout_groups = max(max_concurrent_fanout_groups, len(multigroups))
        overlap = len(verified) == 44 and bool(multigroups)
        if overlap and opened is None:
            opened = tick
        elif not overlap and opened is not None:
            windows.append((opened, tick - 1))
            opened = None
    if opened is not None:
        windows.append((opened, seal))
    assert set(final) == set(range(92)) and len(verified) == 44 and not multigroups
    groups = []
    for source, addresses in sorted(ever.items()):
        if len(addresses) < 2:
            continue
        events = source_events[source]
        loss = group_losses.get(source, (None, None, None))
        groups.append(dict(run_id=name, tick=source, uid=child, source_op=events[0][2][1],
                           source_address=events[0][2][2], read_pc=events[0][2][3],
                           first_write=events[0][0], last_write=events[-1][0],
                           last_group_loss=loss[0], loss_address=loss[1], overwriting_source_tick=loss[2],
                           written_cells="|".join(map(str, sorted(addresses))),
                           retained_cells="|".join(map(str, sorted(by_source[source])))))
    return dict(run_id=name, tape_sha=run["tape_sha"], seal=seal, coverage=44,
                first_full_provenance=full, first_simultaneous_fanout=first_fanout,
                final_fanout_loss=final_fanout_loss,
                verified_at_final_fanout_loss=verified_at_final_fanout_loss,
                ever_fanout_groups=len(groups), peak_simultaneous_fanout_groups=max_concurrent_fanout_groups,
                joint_windows=len(windows), joint_ticks=sum(b - a + 1 for a, b in windows)), groups, [
                    dict(run_id=name, tick=start, uid=child, end=end) for start, end in windows]


def main():
    with ProcessPoolExecutor(max_workers=2) as workers:
        results = list(workers.map(audit, TARGETS))
    runs = [summary for summary, _, _ in results]
    assert len({r["tape_sha"] for r in runs}) == 1
    groups = [row for _, rows, _ in results for row in rows]
    windows = [row for _, _, rows in results for row in rows]
    write_bundle(Path(__file__).resolve().parents[1] / "tests", dict(runs=runs, tables={
        "groups": dict(columns=list(groups[0]) if groups else ["run_id", "tick", "uid"], rows=groups),
        "windows": dict(columns=["run_id", "tick", "uid", "end"], rows=windows)}),
                 prefix="uid3_beta_fanout_overlap_")


if __name__ == "__main__":
    main()
