"""Rebuild §138's UID9 program from actual READ, cursor and WRITE receipts."""

import argparse
from collections import Counter
import csv
import gzip
import hashlib
import json
from pathlib import Path

from asm_core._bootstrap.isa import decode_instruction
from state_matrix import MEMORY_COLUMNS, NULL, memory_rows_to_matrix

INPUT_HASHES = {
    "events.json.gz": "6cbcb0875f1fd546881545bcedc82319ac81fe14cc338f3ca46c53a68f5ad652",
    "states.jsonl.gz": "bb83f68b2b0b0f741c6ec9a32c283c4dcf579f1e1cf4e3150c562cef7e073864",
}


def archived_matrix(tick, nodes):
    rows = []
    for node in nodes:
        row = dict(run_id="138-arc", tick=tick, phase="post_tick", uid=node[0])
        row.update(zip(MEMORY_COLUMNS, (NULL if value is None else value for value in node[3])))
        rows.append(row)
    uids, matrix = memory_rows_to_matrix(rows)
    return dict(zip(uids, matrix))


def verify(folder):
    for name, digest in INPUT_HASHES.items():
        with (folder / name).open("rb") as stream:
            assert hashlib.file_digest(stream, "sha256").hexdigest() == digest, name
    with gzip.open(folder / "events.json.gz", "rt") as stream:
        log = json.load(stream)
    with gzip.open(folder / "states.jsonl.gz", "rt") as stream:
        states = dict(map(json.loads, stream))

    parent, child = 8, 9
    pair = [parent, child]
    allocation, birth = [
        e for e in log["events"] if e[2:4] == pair and e[0] in ("ALLOC", "BIRTH")
    ]
    assert allocation[:4] == ["ALLOC", 24992, parent, child]
    assert birth[:4] == ["BIRTH", 25793, parent, child]
    trace = {(x["uid"], x["tick"]): x for x in log["trace"]}
    advances = {x["tick"]: x for x in log["coverage_events"]
                if x["pair"] == pair and x["kind"] == "advance"}
    provenance = {(x["tick"], x["ptr"]): x for x in log["provenance"]
                  if [x["writer"], x["recipient"]] == pair}
    assert len(provenance) == 46
    assert archived_matrix(allocation[1], states[allocation[1]])[child] == (None,) * 92

    destination_history = {}
    counts = Counter()
    for check in log["copy_checks"]:
        if [check["writer"], check["recipient"]] != pair:
            continue
        tick, address, source = check["tick"], check["ptr"], check["source"]
        receipt = provenance[tick, address]
        read = trace[parent, source["tick"]]
        write = trace[parent, tick]
        assert allocation[1] < source["tick"] < tick <= birth[1]
        assert (read["op"], read["pc"], read["ptr"]) == (1, source["pc"], source["ptr"])
        assert (write["op"], write["arg"], write["pc"], write["ptr"], write["reg"], write["child"]) == (
            2, 0, check["pc"], address, source["value"], child,
        )
        assert (receipt["instruction_pc"], receipt["source_value"], receipt["new"]) == (
            write["pc"], source["value"], source["value"],
        )
        assert archived_matrix(tick - 1, states[tick - 1])[child][address] == receipt["old"]
        source_matrix = archived_matrix(source["tick"], states[source["tick"]])
        assert source_matrix[parent][source["ptr"]] == source["value"]
        assert next(n[8] for n in states[source["tick"]] if n[0] == parent) == source["value"]
        assert archived_matrix(tick, states[tick])[child][address] == receipt["new"]
        assert check["actual_read"] == (source["ptr"] == address)

        cursor_tick = None
        kind = "same_address"
        if not check["actual_read"]:
            kind = "cross_address"
            cursor_tick = tick - 1
            prev_write = trace[parent, cursor_tick]
            advance = advances[cursor_tick]
            assert (prev_write["op"], prev_write["arg"], prev_write["pc"], prev_write["reg"], prev_write["child"]) == (
                2, 0, 8, source["value"], child,
            )
            assert (write["pc"], prev_write["ptr"], advance["address"], advance["target"]) == (
                9, source["ptr"], source["ptr"], address,
            )
        assert all(trace[parent, t]["op"] not in (1, 6)
                   for t in range(source["tick"] + 1, tick) if (parent, t) in trace)
        assert not any(e["uid"] == parent and e["op"] == 3 and e["arg"] == 0
                       and source["tick"] < e["tick"] < tick for e in log["flow_events"])
        counts[kind] += 1
        destination_history.setdefault(address, []).append(dict(
            dst=address, kind=kind, source_addr=source["ptr"], read_tick=source["tick"],
            read_pc=source["pc"], write_tick=tick, write_pc=write["pc"],
            cursor_tick=cursor_tick, value=source["value"], old_child=receipt["old"],
            parent_dst_at_read=source_matrix[parent][address],
        ))

    addresses = sorted(destination_history)
    assert addresses == list(range(48, 92))
    program = archived_matrix(birth[1], states[birth[1]])[child]
    assert all(value is not None for value in program)
    final = [destination_history[addr][-1] for addr in addresses]
    for row in final:
        row["write_count"] = len(destination_history[row["dst"]])
    assert [row["value"] for row in final] == list(program[48:]) == birth[5]
    final_counts = Counter(row["kind"] for row in final)
    source_versions = {(row["read_tick"], row["source_addr"]) for row in final}
    changed_from_parent_dest = sum(row["value"] != row["parent_dst_at_read"]
                                   for row in final if row["kind"] == "cross_address")
    overwritten = [
        old for addr in addresses for old in destination_history[addr][:-1]
        if old["kind"] == "cross_address"
    ]

    pc = 6
    decisive = final[73 - 48]
    assert decisive["source_addr"] == 72 and decisive["value"] == 0
    assert program[72:74] == (0, 0)
    tested = []
    for trit in range(3):
        hypothetical = list(program)
        hypothetical[73] = trit
        tested.append([trit, decode_instruction(hypothetical, pc)[0]])
    executions = [e for e in log["trace"] if e["uid"] == child and e["pc"] == pc and e["op"] == 0]
    denials = [e for e in log["refusal_events"] if e["uid"] == child and e["pc"] == pc]
    assert [e["tick"] for e in executions] == [e["tick"] for e in denials]
    assert all(e["occupancy"] == 3 for e in denials)
    assert not any(e[0] == "ALLOC" and e[2] == child for e in log["events"])
    for event in executions:
        assert archived_matrix(event["tick"], states[event["tick"]])[child][72:74] == (0, 0)

    former_read = final[77 - 48]
    assert (former_read["source_addr"], former_read["value"],
            former_read["parent_dst_at_read"]) == (76, 0, 1)
    inherited_read = list(program)
    inherited_read[77] = former_read["parent_dst_at_read"]
    assert decode_instruction(program, 7)[0] == 0
    assert decode_instruction(inherited_read, 7)[0] == 1
    executed_reads = [e for e in log["trace"] if e["uid"] == child and e["op"] == 1]
    open_ticks = [tick for tick, nodes in states.items() if tick >= birth[1]
                  and any(n[0] == child and n[5] for n in nodes) and len(nodes) < 3]
    parent_seal6 = [e for e in log["trace"] if e["uid"] == parent and e["pc"] == 6
                    and e["op"] == 4 and e["tick"] < allocation[1]]
    alloc_trace = trace[parent, allocation[1]]
    seal_trace = trace[parent, birth[1]]
    assert (alloc_trace["pc"], alloc_trace["op"], seal_trace["pc"], seal_trace["op"]) == (6, 0, 10, 4)
    assert not executed_reads and not open_ticks

    result = dict(allocated=allocation[:4], born=birth[:5], new_machine_steps=0,
                  total_writes=dict(counts), final_writes=dict(final_counts),
                  source_versions=len(source_versions), fixed_trace_incidence_rank=len(source_versions),
                  reconstructed_program_cells=len(final), overwritten_cross_address=overwritten,
                  cross_values_different_from_parent_destination=changed_from_parent_dest,
                  child_pc6=dict(transfer=decisive, fixed_other_trits_table=tested,
                                 first_execution=executions[0]["tick"], executions=len(executions),
                                 full_denials=len(denials), allocations=0),
                  child_pc7=dict(transfer=former_read, decoded_born_opcode=0,
                                 opcode_with_parent_destination_value=1),
                  child_executed_reads=len(executed_reads), child_live_open_post_tick_count=len(open_ticks),
                  parent_roles=dict(seal6_executions_before_alloc=len(parent_seal6), alloc_pc=6, seal_pc=10))
    return result, final


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archived_arm", type=Path)
    parser.add_argument("output_csv", type=Path)
    args = parser.parse_args()
    result, final = verify(args.archived_arm)
    with args.output_csv.open("w", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(final[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(final)
    print(json.dumps(result, sort_keys=True))


if __name__ == "__main__":
    assert __debug__
    main()
