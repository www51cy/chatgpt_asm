"""Audit missing program sources and regenerated fan-out in UID3's two births."""
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

from asm_core.csv_export import write_bundle
from asm_core.experiments.rc14_natural_replication_screen import replay
from asm_core.experiments.uid1_joint_seal_successor import PULSE
from asm_core.tests.reproduce_d12 import build_tape

SECOND = 15505
ARMS = (("jia", "甲", 17312, 1), ("beta", "β", 43427, 40))


def branch(arm):
    name, char, seal, expected = arm
    tape = build_tape()
    tape = tape[:PULSE] + "β" + tape[PULSE + 1:SECOND] + char + tape[SECOND + 1:]
    run, births, cells = replay(0, PULSE, tape_override=tape, run_id=name, program_history_child=4)
    birth = next(b for b in births if b["uid"] == 4 and b["parent"] == 3)
    assert (birth["tick"], birth["coverage"]) == (seal, expected)
    by_address = defaultdict(list)
    active = set()
    peak = 0
    for event in run["program_history"]:
        address = event["address"]
        by_address[address].append(event)
        if address < 48:
            continue
        if event["verified"]:
            active.add(address)
        else:
            active.discard(address)
        peak = max(peak, len(active))
    assert len(active) == expected and by_address.keys() == set(range(92))

    birth_tick, program = run["construction_parent_birth"]
    assert birth_tick == 15170
    changes = defaultdict(list)
    gate = run["construction_parent_gate_writes"]
    isa = run["construction_parent_isa_writes"]
    for events, key, kind in ((gate, "address", "gate"), (isa, "ptr", "isa")):
        for event in events:
            if birth_tick < event["tick"] < seal:
                slot = (event[key] - 48) // 4
                changes[slot].append((event["tick"], kind))

    def endpoint(pc, tick):
        changes_before = [(t, kind) for t, kind in changes[pc]
                          if t < tick or (t == tick and kind == "gate")]
        return dict(word="".join(map(str, program[4 * pc:4 * pc + 4])),
                    changes=len(changes_before),
                    last_change=max((t for t, _ in changes_before), default=None))

    missing, groups = [], defaultdict(list)
    for address, events in sorted(by_address.items()):
        last = events[-1]
        t, op, source_address, pc = last["source"]
        if address < 48 and op in (1, 6):
            groups[t].append((address, last))
        if address >= 48 and not last["verified"]:
            verified = [e for e in events if e["verified"]]
            missing.append(dict(run_id=name, tick=seal, uid=4, address=address,
                                ever_verified=bool(verified),
                                last_verified_tick=verified[-1]["tick"] if verified else None,
                                final_write_tick=last["tick"], final_write_pc=last["pc"],
                                final_source_tick=t, final_source_op=op, final_source_pc=pc,
                                final_source_address=source_address, value=last["value"]))
    fanout = []
    for t, members in sorted(groups.items()):
        if len(members) < 2:
            continue
        source = members[0][1]["source"]
        assert all(event["source"] == source for _, event in members)
        for address, event in members:
            read = endpoint(source[3], t)
            write = endpoint(event["pc"], event["tick"])
            fanout.append(dict(run_id=name, tick=event["tick"], uid=4, address=address,
                               source_tick=t, source_op=source[1], source_address=source[2],
                               read_pc=source[3], write_pc=event["pc"], value=event["value"],
                               read_birth_word=read["word"], write_birth_word=write["word"],
                               read_changes_since_birth=read["changes"],
                               write_changes_since_birth=write["changes"],
                               read_last_change=read["last_change"], write_last_change=write["last_change"]))
    expected_cells = {(c["address"], c["source_tick"], c["write_tick"], c["both_endpoint_words_unmodified"])
                      for c in cells if c["uid"] == 4}
    assert all((r["address"], r["source_tick"], r["tick"], int(
        r["read_changes_since_birth"] == r["write_changes_since_birth"] == 0)) in expected_cells
               for r in fanout)
    summary = dict(run_id=name, tape_sha=run["tape_sha"], seal=seal, coverage=expected,
                   peak_verified=peak, missing_at_seal=len(missing),
                   missing_never_verified=sum(not r["ever_verified"] for r in missing),
                   missing_verified_then_lost=sum(r["ever_verified"] for r in missing),
                   retained_fanout_groups=len(Counter(r["source_tick"] for r in fanout)),
                   retained_fanout_cells=len(fanout),
                   fanout_cells_with_unmodified_birth_endpoints=sum(
                       r["read_changes_since_birth"] == r["write_changes_since_birth"] == 0 for r in fanout))
    return summary, missing, fanout


def main():
    with ProcessPoolExecutor(max_workers=2) as workers:
        results = list(workers.map(branch, ARMS))
    runs = [r for r, _, _ in results]
    assert [r["retained_fanout_groups"] for r in runs] == [2, 0]
    tables = {"missing": [row for _, group, _ in results for row in group],
              "fanout": [row for _, _, group in results for row in group]}
    write_bundle(Path(__file__).resolve().parents[1] / "tests", dict(runs=runs, tables={
        name: dict(columns=list(rows[0]), rows=rows) for name, rows in tables.items()}),
                 prefix="uid3_successor_seal_sources_")


if __name__ == "__main__":
    main()
