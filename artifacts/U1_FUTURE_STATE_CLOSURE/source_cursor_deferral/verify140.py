"""Reconcile the archived cursor transition, actual product and descendant use."""

from collections import Counter
import csv
import gzip
import hashlib
import json
from pathlib import Path
import sys

from asm_core._bootstrap.isa import decode_instruction
from incremental_checkpoint import apply_delta

P = Path(__file__).resolve().parent
OUT = P / "run140"
SOURCE = P.parent / "allocation_arc_continuity/run138/arc"


def read_logs(path):
    with gzip.open(path / "events.json.gz", "rt") as stream:
        return json.load(stream)


def read_states(path):
    with gzip.open(path / "states.jsonl.gz", "rt") as stream:
        return {t: {n[0]: n for n in nodes} for t, nodes in map(json.loads, stream)}


def verify_arm(arm):
    path = OUT / arm
    states = read_states(path)
    assert list(states) == list(range(22566, 26246))
    with (path / "attempts.jsonl").open() as stream:
        for tick in states:
            assert json.loads(next(stream)) == ["attempt", tick]
            assert json.loads(next(stream)) == ["done", tick]
        assert not stream.read()
    return states, read_logs(path), json.loads((path / "start.json").read_text())["payload"]


def summarize(states, log):
    births = [e[:5] for e in log["events"] if e[0] == "BIRTH"]
    allocations = [e[:4] for e in log["events"] if e[0] == "ALLOC"]
    born = next((e[1] for e in births if e[2:4] == [8, 9]), None)
    if born:
        mem = states[born][9][3]
        finish_tick = born
        opcodes = [decode_instruction(mem, pc)[0] for pc in range(11)]
    else:
        finish_tick = 26245
        opcodes = None

    writes = {(e["tick"], e["ptr"]): e for e in log["provenance"]
              if [e["writer"], e["recipient"]] == [8, 9] and e["tick"] <= finish_tick}
    final = {e["ptr"]: e for e in log["copy_checks"]
             if [e["writer"], e["recipient"]] == [8, 9] and e["tick"] <= finish_tick}
    counts = Counter("same" if e["actual_read"] else "different"
                     for e in final.values())
    if born:
        assert len(writes) >= len(final)
        assert sorted(final) == list(range(48, 92))
        assert all(writes[e["tick"], a]["new"] == mem[a] for a, e in final.items())
    trace = [e for e in log["trace"] if e["uid"] == 9]
    open_post_ticks = [t for t, nodes in states.items()
                       if 9 in nodes and nodes[9][5] and len(nodes) < 3]
    checks = [e for e in log["copy_checks"]
              if e["writer"] == 9 and e["recipient"] != 9 and e["actual_read"]]
    parent_traces = [e for e in log["trace"] if e["uid"] == 8]
    pending = states[26245].get(9)
    halt = next((e for e in parent_traces if e["op"] == 5), None)
    decisive_gate_writes = [
        {k: e[k] for k in ("tick", "address", "old", "new", "state_sha256")}
        for e in log["generic_writes"]
        if e["uid"] == 8 and 25421 <= e["tick"] <= (halt["tick"] if halt else finish_tick)
        and e["changed"] and e["address"] in (68, 69, 88, 89)
    ]
    return dict(births=births, allocations=allocations, uid9_born=born, uid9_opcodes_at_birth=opcodes,
                uid8_to_9_final_program_writes=dict(counts),
                uid9_pc6_allocations_attempted=sum(e["op"] == 0 and e["pc"] == 6 for e in trace),
                uid9_total_allocations_attempted=sum(e["op"] == 0 for e in trace),
                uid9_allocation_denials=sum(e["uid"] == 9 for e in log["refusal_events"]),
                uid9_first_read=next((e for e in trace if e["op"] == 1), None),
                uid9_reads=sum(e["op"] == 1 for e in trace), uid9_live_post_tick_open=len(open_post_ticks),
                uid9_verified_child_writes=len(checks),
                uid8_halt=halt, uid8_pc5_pc10_gate_writes=decisive_gate_writes,
                uid8_seal_attempts_with_uid9=sum(e["op"] == 4 and e["child"] == 9 for e in parent_traces),
                uid8_reads_of_77_with_uid9=[e["tick"] for e in parent_traces
                                           if (e["op"], e["ptr"], e["child"]) == (1, 77, 9)],
                uid9_terminal_pc6_pc7=pending[3][72:80] if pending else None,
                uid9_terminal_blank_program=[i for i in range(48, 92) if pending and pending[3][i] is None],
                uid9_terminal_blank_content=[i for i in range(48) if pending and pending[3][i] is None],
                terminal=[[n[0], n[5], sum(x is not None for x in n[3])]
                          for n in states[26245].values()])


def verify(csv_output):
    for line in (OUT / "SHA256SUMS").read_text().splitlines():
        sha, name = line.split()
        with (OUT / name).open("rb") as stream:
            assert hashlib.file_digest(stream, "sha256").hexdigest() == sha, name
    control, original_log, initial = verify_arm("control")
    observed, new_log, alternate = verify_arm("deferral")
    for row in json.loads((OUT / "start-delta.json").read_text()):
        initial = apply_delta(initial, row)
    assert initial == alternate
    assert control == read_states(SOURCE) and original_log == read_logs(SOURCE)
    assert (OUT / "control/end.json").read_bytes() == (SOURCE / "end.json").read_bytes()
    first_diff = next((t for t in control if control[t] != observed[t]), None)
    deferrals = new_log["source_cursor_deferrals"]
    if first_diff:
        first = deferrals[0]
        assert first["tick"] == first_diff
        uid = first["pair"][0]
        different = []
        for u in control[first_diff]:
            for i, (a, b) in enumerate(zip(control[first_diff][u], observed[first_diff][u])):
                if a != b:
                    different.append([u, i, a, b])
        assert different == [[uid, 7, first["target"], first["address"]]]
    actual_followups = []
    revisits = []
    advances = {(e["tick"], tuple(e["pair"])): e for e in new_log["coverage_events"]
                if e["kind"] == "advance"}
    flow = {(e["tick"], e["uid"]): e for e in new_log["flow_events"]}
    for event in deferrals:
        tick, pair = event["tick"], event["pair"]
        writes = [e for e in new_log["copy_checks"] if e["tick"] == tick + 1
                  and [e["writer"], e["recipient"]] == pair]
        actual_followups.append(writes)
        next_offer = advances.get((tick + 1, tuple(pair)))
        next_instruction = flow.get((tick + 2, pair[0]))
        if next_offer and next_instruction and next_offer["target"] == event["target"]:
            assert next_instruction["ptr"] == next_offer["target"]
            revisits.append(dict(write_tick=tick + 1, offer=next_offer["target"], native=next_instruction))
    arms = dict(control=summarize(control, original_log), deferral=summarize(observed, new_log))
    with csv_output.open("w", newline="") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(("arm", "uid9_born", "uid9_reads", "uid9_pc6_alloc_attempts", "uid9_alloc_denials",
                         "uid9_allocations", "uid9_verified_child_writes", "uid9_live_open_post_ticks"))
        for arm, info in arms.items():
            writer.writerow((arm, info["uid9_born"], info["uid9_reads"], info["uid9_pc6_allocations_attempted"],
                             info["uid9_allocation_denials"], sum(e[2] == 9 for e in info["allocations"]),
                             info["uid9_verified_child_writes"], info["uid9_live_post_tick_open"]))
    return dict(completed_steps=2 * len(control), first_diff=first_diff, deferrals=deferrals,
                native_followup_writes=actual_followups, repeated_target_followed_by_flow=revisits, arms=arms)


if __name__ == "__main__":
    assert __debug__
    print(json.dumps(verify(Path(sys.argv[1])), sort_keys=True))
