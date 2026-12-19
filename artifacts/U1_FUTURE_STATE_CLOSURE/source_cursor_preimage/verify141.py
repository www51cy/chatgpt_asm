"""Join cursor offers, native NEXT, READ and actual child-write receipts."""

import csv
import hashlib
import json
from pathlib import Path
import sys

from asm_core._bootstrap.isa import decode_instruction
from incremental_checkpoint import apply_delta

P = Path(__file__).resolve().parent
sys.path.insert(0, str(P.parent / "source_cursor_deferral"))
from verify140 import read_logs, read_states, summarize

OUT = P / "run141"
SOURCE = P.parent / "source_cursor_deferral/run140/deferral"


def verify_arm(name):
    path = OUT / name
    states = read_states(path)
    assert list(states) == list(range(22566, 26246))
    with (path / "attempts.jsonl").open() as stream:
        for tick in states:
            assert json.loads(next(stream)) == ["attempt", tick]
            assert json.loads(next(stream)) == ["done", tick]
        assert not stream.read()
    return states, read_logs(path), json.loads((path / "start.json").read_text())["payload"]


def handoff_receipts(states, log):
    flow = {(e["tick"], e["uid"]): e for e in log["flow_events"]}
    traces = {(e["tick"], e["uid"]): e for e in log["trace"]}
    results = []
    for event in log["source_cursor_preimages"]:
        tick = event["tick"]
        parent, child = event["pair"]
        addr = event["target"]
        assert event["next_executed"]
        next_event = flow[tick, parent]
        assert (next_event["ptr"], next_event["next_ptr"], next_event["next_pc"]) == (
            event["preimage"], addr, event["next_pc"],
        )
        assert states[tick][child][3][addr] is None
        assert states[tick][parent][7] == addr
        read = traces.get((tick + 1, parent))
        if read is None or (read["op"], read["ptr"], read["pc"]) != (1, addr, event["next_pc"]):
            read = None
        checks = [e for e in log["copy_checks"]
                  if e["tick"] > tick and [e["writer"], e["recipient"]] == event["pair"]
                  and e["ptr"] == addr and e["actual_read"] and e["source"]["tick"] > tick]
        direct = [e for e in checks if read and e["source"]["tick"] == read["tick"]]
        for check in checks:
            t, val = check["tick"], check["source"]["value"]
            assert states[t][child][3][addr] == val
        results.append(dict(handoff=event, native_next=next_event, next_read=read,
                            first_same_address_write=checks[0] if checks else None,
                            write_consuming_immediate_read=direct[0] if direct else None))
    return results


def completion_window(states, log):
    complete = next((t for t, nodes in states.items()
                     if 9 in nodes and all(v is not None for v in nodes[9][3])), None)
    if complete is None:
        return None
    pair = [8, 9]
    stamp, = [e for e in log["full_snapshots"] if e["uid"] == 9]
    assert stamp["tick"] == complete and stamp["program"] == states[complete][9][3][48:]
    last_tick = max(states)
    post_full = [(t, nodes[8]) for t, nodes in states.items() if t >= complete and 8 in nodes]
    seal_slots = [[t, pc] for t, n in post_full for pc in range(11)
                  if decode_instruction(n[3], pc)[0] == 4]
    child_mem = states[last_tick][9][3]
    return dict(first_full=complete, remaining_ticks=last_tick-complete,
                parent_observed_post_ticks=len(post_full), observed_parent_seal_slots=seal_slots,
                actual_parent_seals=[e for e in log["trace"]
                                     if e["tick"] >= complete and e["uid"] == 8 and e["op"] == 4],
                coverage_release=[e for e in log["coverage_events"]
                                  if e["pair"] == pair and e["kind"] == "release"],
                child_pc6_pc7=[list(decode_instruction(child_mem, pc)) for pc in (6, 7)])


def verify(csv_path):
    for line in (OUT / "SHA256SUMS").read_text().splitlines():
        sha, name = line.split()
        with (OUT / name).open("rb") as stream:
            assert hashlib.file_digest(stream, "sha256").hexdigest() == sha, name
    control, prior, start = verify_arm("control")
    observed, log, alternate = verify_arm("preimage")
    for row in json.loads((OUT / "start-delta.json").read_text()):
        start = apply_delta(start, row)
    assert start == alternate
    assert control == read_states(SOURCE) and prior == read_logs(SOURCE)
    assert (OUT / "control/end.json").read_bytes() == (SOURCE / "end.json").read_bytes()
    tick = next((t for t in control if control[t] != observed[t]), None)
    if tick:
        first = log["source_cursor_preimages"][0]
        assert tick == first["tick"]
        assert control[tick].keys() == observed[tick].keys()
        changed = [[u, i, a, b] for u in control[tick]
                   for i, (a, b) in enumerate(zip(control[tick][u], observed[tick][u])) if a != b]
        assert changed == [[first["pair"][0], 7, (first["target"] + 1) % 92, first["target"]]]
    arms = dict(control=summarize(control, prior), preimage=summarize(observed, log))
    receipts = handoff_receipts(observed, log)
    completion = {name: completion_window(s, l) for name, s, l in
                  (("control", control, prior), ("preimage", observed, log))}
    with csv_path.open("w", newline="") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(("arm", "uid9_born", "uid9_program_filled", "uid9_content_filled", "uid8_reads_77",
                         "handoffs", "immediately_read", "same_address_write_after_handoff"))
        for arm, info in arms.items():
            uses = receipts if arm == "preimage" else []
            writer.writerow((arm, info["uid9_born"], 44-len(info["uid9_terminal_blank_program"]),
                             48-len(info["uid9_terminal_blank_content"]), len(info["uid8_reads_of_77_with_uid9"]),
                             len(uses), sum(e["next_read"] is not None for e in uses),
                             sum(e["first_same_address_write"] is not None for e in uses)))
    return dict(first_diff=tick, completed_steps=2 * len(control), arms=arms,
                handoff_receipts=receipts, completion=completion)


if __name__ == "__main__":
    assert __debug__
    print(json.dumps(verify(Path(sys.argv[1])), sort_keys=True))
