"""Zero-step comparison against the archived §148 exchange arm."""

import csv
import json
import sys

from checkpoint import verify_checkpoint
from run155 import decode
from verify155 import ARM, H, linesgz, loadgz
from pathlib import Path
from collections import Counter

CONTROL = {
    "events.json.gz": "a63467f51081bdb611237c89c07c6e707054f94ce642f2438cabd60f7042ec5c",
    "states.jsonl.gz": "1d4a522d41e72aeb6684e7c8d8032be7da356a64169091ae5a438bac44c8db35",
}


def compare(control, csv_path):
    for name, sha in CONTROL.items():
        assert H((control/name).read_bytes()) == sha
    original = loadgz(control/"events.json.gz")
    original_state = dict(linesgz(control/"states.jsonl.gz"))
    observed = loadgz(ARM/"events.json.gz")
    state = dict(linesgz(ARM/"states.jsonl.gz"))
    assert list(original_state) == list(state) == list(range(22566,26246))
    first = next(t for t in state if original_state[t] != state[t])
    assert original_state[first-1] == state[first-1]
    assert [n[0] for n in original_state[first]] == [n[0] for n in state[first]]
    first_differences = [
        [a[0], i, before, after] for a, b in zip(original_state[first], state[first])
        for i, (before, after) in enumerate(zip(a, b)) if before != after
    ]
    slot = [e for k in ("trace","flow_events") for e in observed[k]]
    by_uid = Counter(e["uid"] for e in slot)
    initial = verify_checkpoint(loadgz(ARM/"start.json.gz"))
    final = verify_checkpoint(loadgz(ARM/"end.json.gz"))
    assert by_uid == decode(final["pool_state"])["active_steps"] - decode(initial["pool_state"])["active_steps"]
    total_work = Counter(e["tick"] for e in slot)
    assert max(total_work.values()) <= 3 and all(len(n) <= 3 for n in state.values())
    assert [e for e in original["events"] if e[0] in ("ALLOC","BIRTH")] == [
        e for e in observed["events"] if e[0] in ("ALLOC","BIRTH")
    ]
    assert observed["organization_events"] == original["organization_events"]

    rows = []
    for e in observed["delivery_events"]:
        if e["kind"] != "advance":
            continue
        uid, child = e["pair"]
        tick, address, source = e["tick"], e["address"], e["source"]
        writes = [x for x in observed["trace"] if x["tick"] == tick and x["uid"] == uid
                  and (x["op"],x["arg"],x["ptr"],x["child"]) == (2,0,address,child)]
        write, = writes
        assert next(n[3][address] for n in state[tick] if n[0] == child) == write["reg"] == source["value"]
        read, = [x for x in observed["trace"] if x["tick"] == source["tick"] and x["uid"] == uid
                 and (x["pc"],x["op"]) == (source["pc"],source["op"])]
        actual_source_address = read["ptr"] if read["op"] == 1 or read["arg"] == 8 else read["arg"]
        rows.append(dict(tick=tick, writer=uid, child=child, write_pc=write["pc"], address=address,
                         value=source["value"], next_pointer=e["target"], stride=e["stride"],
                         source_tick=source["tick"], source_op=source["op"],
                         source_address=actual_source_address, program_write=int(e["program_write"])))
    with csv_path.open("w", newline="") as output:
        w = csv.DictWriter(output, fieldnames=list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    end_child = next(n for n in state[26245] if n[0] == 10)
    old_child = next(n for n in original_state[26245] if n[0] == 10)
    status = lambda n: [sum(x is not None for x in n[3][:48]),sum(x is not None for x in n[3][48:])]
    return dict(first_node_diff=first, first_differences=first_differences,
                common_node_rows=first-22566, full_tick_slot_max=max(total_work.values()),
                active_step_deltas=dict(by_uid), terminal_content_program=status(end_child),
                control_terminal_content_program=status(old_child), last_child_write=rows[-1]["tick"],
                last_program_write=max(e["tick"] for e in rows if e["program_write"]),
                uid9_actual_halts=[e["tick"] for e in observed["trace"] if e["uid"] == 9 and e["op"] == 5],
                uid9_pending_seals=[e["tick"] for e in observed["trace"]
                                    if e["uid"] == 9 and (e["op"],e["child"]) == (4,10)],
                same_native_allocation_birth_receipts=True, same_waiting_ledger=True)


if __name__ == "__main__":
    assert __debug__
    print(json.dumps(compare(Path(sys.argv[1]),Path(sys.argv[2])),sort_keys=True))
