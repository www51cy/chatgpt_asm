"""Check successor-relation admission from the sealed §149 run, without running U1."""

import argparse
from collections import Counter
import csv
import gzip
import hashlib
import json
from pathlib import Path


HASHES = {
    "events.json.gz": "eed721539fad24c1b8cbee8a41d2323e6b4cb498ff8849fd054dc839ecc1eb6f",
    "states.jsonl.gz": "ddb4ff1a38b2cc72e11ad3316c0bbc6ef899a153a377bccd0a5c30554547d349",
}
CONTROL_STATES = "bb83f68b2b0b0f741c6ec9a32c283c4dcf579f1e1cf4e3150c562cef7e073864"


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def snapshots(path):
    with gzip.open(path, "rt") as stream:
        return {tick: {n[0]: n for n in nodes} for tick, nodes in map(json.loads, stream)}


def check(folder, reference_states):
    for name, expected in HASHES.items():
        assert digest(folder / name) == expected, name
    assert digest(reference_states) == CONTROL_STATES
    states = snapshots(folder / "states.jsonl.gz")
    reference = snapshots(reference_states)
    assert list(states) == list(reference) == list(range(22566, 26246))
    with gzip.open(folder / "events.json.gz", "rt") as stream:
        log = json.load(stream)

    grants = [e for e in log["reuse_events"] if e["kind"] == "grant"]
    releases = [e for e in log["reuse_events"] if e["kind"] == "release"]
    grant, = grants
    release, = releases
    donor, recipient, ancestor = grant["source"], grant["partner"], grant["parent"]
    start, end = grant["tick"], max(states)
    assert (release["source"], release["partner"]) == (donor, recipient)
    transfers = [e for e in log["reuse_events"] if e["kind"] == "transfer"]
    for transfer in transfers:
        assert (transfer["source"], transfer["partner"]) == (donor, recipient)
        assert start < transfer["tick"] < release["tick"]
        consumer = transfer["consumer_trace"]
        receipt = transfer["source_trace"]
        assert consumer["uid"] == receipt["uid"] == donor
        assert consumer["ptr"] == transfer["address"]
        assert receipt["tick"] == transfer["reg_source"]["tick"]
        assert consumer["reg"] == transfer["after"]
    occupancy = Counter(len(nodes) for t, nodes in states.items() if t >= start)
    assert sum(occupancy.values()) == end - start + 1

    soft = {(e["tick"], e["uid"], e["pc"]) for e in log["soft_events"]}
    transfer_by_cell = {(e["tick"], e["address"]): e for e in transfers}
    dispatch_order = {e["tick"]: e["order"] for e in log["order_events"]}
    suffix = [e for e in log["trace"] if e["uid"] == recipient and e["tick"] >= start]
    writes = []
    post_read_overwrites = []
    source = None
    for e in log["trace"]:
        if e["uid"] != recipient:
            continue
        if e["op"] in (1, 6):
            source = e
        if e["tick"] < start or (e["op"], e["arg"]) != (2, 0):
            continue
        tick = e["tick"]
        assert source is not None and source["tick"] < tick
        assert states[source["tick"]][recipient][8] == e["reg"]
        child = e["child"]
        assert states[tick - 1][recipient][9] == child
        assert (tick, recipient, e["pc"]) in soft and child not in states[tick]
        address = source["ptr"] if source["op"] == 1 or source["arg"] == 8 else source["arg"]
        before_read = reference[source["tick"]][recipient][3][address]
        post_tick_cell = states[source["tick"]][recipient][3][address]
        if post_tick_cell != e["reg"]:
            later_write = transfer_by_cell[source["tick"], address]
            order = dispatch_order[source["tick"]]
            assert order.index(recipient) < order.index(donor)
            assert (later_write["before"], later_write["after"]) == (e["reg"], post_tick_cell)
            post_read_overwrites.append(dict(tick=source["tick"], address=address,
                                              read_value=e["reg"], post_tick_value=post_tick_cell, order=order))
        writes.append(dict(
            write_tick=tick, writer=recipient, write_pc=e["pc"], write_address=e["ptr"],
            source_tick=source["tick"], source_pc=source["pc"], source_op=source["op"],
            source_address=address, source_value=e["reg"], reference_cell_value=before_read,
            absent_child=child, soft=True,
        ))

    receiver_demand = [e for e in suffix if e["op"] == 0]
    receiver_outgoing = [e for e in log["provenance"] if e["writer"] == recipient
                         and e["recipient"] != recipient and e["tick"] >= start]
    assert not receiver_outgoing
    actual_self_writes = [e for e in log["selfwrites_all"] if e["writer"] == recipient and e["tick"] >= start]
    actual_late_writes = [
        e for e in log["trace"] if e["uid"] == ancestor and e["child"] == donor
        and (e["op"], e["arg"]) == (2, 0) and e["tick"] > release["tick"]
        and (e["tick"], ancestor, e["pc"]) not in soft
    ]
    for e in actual_late_writes:
        n = states[e["tick"]][donor]
        assert n[5] and n[3][e["ptr"]] == e["reg"]
    native_outputs = [e[:5] for e in log["events"]
                      if e[1] >= start and e[0] in ("ALLOC", "BIRTH")]
    organization_outputs = [e for e in log["organization_events"] if e["tick"] >= start]

    result = dict(
        original_relation=[donor, recipient], grant=start, release=release["tick"],
        transfers=len(transfers), changed_transfers=sum(e["before"] != e["after"] for e in transfers),
        recipient_trace_slots=len(suffix), recipient_allocation_attempts=len(receiver_demand),
        recipient_soft_child_writes=len(writes), recipient_program_writes_out=len(receiver_outgoing),
        recipient_actual_self_writes=len(actual_self_writes),
        post_read_overwrites=post_read_overwrites,
        witness=next(w for w in writes if w["write_tick"] == 25817),
        retained_parent_late_write_ticks=[e["tick"] for e in actual_late_writes],
        native_allocations_or_births=native_outputs, new_waiting_events=organization_outputs,
        occupancy_post_tick=dict(occupancy), new_machine_steps=0,
    )
    return result, writes


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("resident_arm", type=Path)
    parser.add_argument("reference_states", type=Path)
    parser.add_argument("output_csv", type=Path)
    args = parser.parse_args()
    result, writes = check(args.resident_arm, args.reference_states)
    with args.output_csv.open("w", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(writes[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(writes)
    print(json.dumps(result, sort_keys=True))


if __name__ == "__main__":
    assert __debug__
    main()
