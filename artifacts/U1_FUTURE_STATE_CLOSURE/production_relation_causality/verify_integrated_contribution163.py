"""Check which §148 contribution evidence transfers into the §161 opening."""

import argparse
import csv
import gzip
import hashlib
import json
from pathlib import Path

from asm_core._bootstrap.isa import PROGRAM_BASE, decode_instruction
from checkpoint import verify_checkpoint
from incremental_checkpoint import apply_delta
from state_matrix import memory_rows_to_matrix, MEMORY_FIELDS

TASK = Path(__file__).resolve().parent
HISTORY = TASK.parent


def read_json(path):
    return json.loads(gzip.decompress(path.read_bytes()))


def verify_raw(root, opening=False):
    count = 0
    for line in (root / "SHA256SUMS").read_text().splitlines():
        digest, name = line.split()
        path = root / name
        if opening and name not in {"status.json", "preflight.json"}:
            path = root / "opening" / name
        data = path.read_bytes() if path.exists() else gzip.decompress(
            path.with_name(path.name + ".gz").read_bytes())
        assert hashlib.sha256(data).hexdigest() == digest, name
        count += 1
    return count


def frames(path, begin, end):
    with gzip.open(path / "states.jsonl.gz", "rt") as stream:
        return {t: {node[0]: node for node in row}
                for t, row in map(json.loads, stream) if begin <= t <= end}


def matrices(tick, nodes):
    rows = []
    for uid, node in nodes.items():
        row = dict(run_id="archive", tick=tick, phase="post_tick", uid=uid)
        row.update(zip(MEMORY_FIELDS[4:], node[3], strict=True))
        rows.append(row)
    uids, values = memory_rows_to_matrix(rows)
    return dict(zip(uids, values, strict=True))


def slots(events, uid, tick):
    return [slot for kind in ("trace", "flow_events") for slot in events[kind]
            if slot["uid"] == uid and slot["tick"] == tick]


def inspect(output):
    old = HISTORY / "topological_resource_exchange" / "run148"
    original = HISTORY / "integrated_opening" / "run161"
    hashes = verify_raw(old) + verify_raw(original, opening=True)
    factual = read_json(old / "exchange" / "events.json.gz")
    ablated = read_json(old / "ablation" / "events.json.gz")
    integrated = read_json(original / "opening" / "events.json.gz")

    split = verify_checkpoint(read_json(old / "split.json.gz"))
    for row in json.loads((old / "ablation-delta.json").read_text()):
        split = apply_delta(split, row)
    archived_start = verify_checkpoint(read_json(old / "ablation" / "start.json.gz"))
    assert (split["run_id"], archived_start["run_id"]) == ("148-ablation-split", "ablation-start")
    assert dict(split, run_id=archived_start["run_id"]) == archived_start

    contribution, = [x for x in factual["contribution_events"]
                     if x["before"] != x["actual_after"]]
    tick, parent, child, address = (contribution[k]
                                    for k in ("tick", "parent", "child", "address"))
    comparison, = [x for x in ablated["contribution_events"] if x["tick"] == tick]
    assert contribution["trace"] == comparison["trace"] == next(
        x for x in integrated["contribution_events"] if x["tick"] == tick)["trace"]
    assert contribution in integrated["contribution_events"]
    assert contribution["trace"] in integrated["trace"]
    assert comparison["actual_after"] == contribution["before"]

    allocation, = [x for x in factual["events"] if x[0] == "ALLOC" and x[2] == child]
    grandchild = allocation[3]
    birth, = [x for x in integrated["events"] if x[0] == "BIRTH"
              and x[2:4] == [child, grandchild]]
    runs = {}
    for name, path in (("exchange148", old / "exchange"), ("ablation148", old / "ablation"),
                       ("opening161", original / "opening")):
        runs[name] = {t: matrices(t, row) for t, row in frames(path, tick - 1, birth[1]).items()}
    ex, ab, opening = runs.values()

    def differences(t, uid):
        return [i for i, (a, b) in enumerate(zip(ex[t][uid], ab[t][uid], strict=True)) if a != b]

    assert ex[tick - 1] == ab[tick - 1]
    assert differences(tick, child) == [address]
    gate_tick = next(t for t in ex if any(i >= PROGRAM_BASE for i in differences(t, child)))
    gate, = [x for x in factual["generic_writes"] if x["tick"] == gate_tick
             and x["uid"] == child and x["address"] in differences(gate_tick, child)]
    gate_address = gate["address"]
    assert not any(x["tick"] == gate_tick and x["uid"] == child and x["address"] == gate_address
                   for x in integrated["generic_writes"])
    assert opening[gate_tick - 1][child][gate_address] == opening[gate_tick][child][gate_address]

    execution_tick = next(t for t in ex if differences(t, grandchild))
    execution_delta = differences(execution_tick, grandchild)
    main_slot, = slots(factual, child, execution_tick)
    other_slot, = slots(ablated, child, execution_tick)
    assert main_slot["pc"] == other_slot["pc"] and (main_slot["op"], other_slot["op"]) == (0, 2)
    same_pc = [x for x in slots(integrated, child, execution_tick) if x["pc"] == main_slot["pc"]]
    assert not same_pc
    assert opening[tick][child][address] == contribution["actual_after"]

    with (HISTORY / "production_relation_factorization" / "relation162.csv").open() as stream:
        source_rows = list(csv.DictReader(stream))
    delivered = [x for x in integrated["delivery_events"] if x["kind"] == "advance"
                 and x["pair"] == [child, grandchild]]
    assert [(int(r["tick"]), int(r["joint_address"]), int(r["value"])) for r in source_rows] == [
        (x["tick"], x["address"], x["source"]["value"]) for x in delivered
    ]
    assert len(delivered) == len(opening[birth[1]][grandchild])
    assert all(opening[birth[1]][grandchild][x["address"]] == x["source"]["value"] for x in delivered)

    grants = [g for g in integrated["delivery_events"] if g["kind"] == "grant"
              and g["uid"] in (child, grandchild)]
    cycles = []
    for grant in grants:
        uid = grant["uid"]
        used = [x for x in integrated["delivery_events"] if x["kind"] == "advance"
                and x["pair"][0] == uid and x["tick"] >= grant["tick"]]
        allocations = [x for x in integrated["events"] if x[0] == "ALLOC"
                       and x[2] == uid and x[1] >= grant["tick"]]
        births = [x[:5] for x in integrated["events"] if x[0] == "BIRTH"
                  and x[2] == uid and x[1] >= grant["tick"]]
        cycles.append(dict(uid=uid, grant_tick=grant["tick"], stride=grant["stride"],
                           scoped_writes=len(used), allocation_ticks=[x[1] for x in allocations],
                           births=births))

    output.mkdir(parents=True, exist_ok=True)
    with (output / "integrated_contribution163.csv").open("w", newline="") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(("run", "tick", "uid", "address", "previous_tick", "post_tick", "compared_pc", "opcode"))
        for name, state in runs.items():
            for t, uid, addresses in ((tick, child, [address]), (gate_tick, child, [gate_address]),
                                      (execution_tick, grandchild, execution_delta)):
                for addr in addresses:
                    writer.writerow((name, t, uid, addr, state[t-1][uid][addr], state[t][uid][addr], main_slot["pc"],
                                     decode_instruction(state[t][child], main_slot["pc"])[0]))
    result = dict(machine_ticks=0, checked_raw_entries=hashes, old_ablation_checkpoint_delta=True,
                  ablation_run_ids=[split["run_id"], archived_start["run_id"]],
                  matched_opening_birth_source_rows=len(source_rows),
                  contribution=contribution, old_program_change=gate,
                  old_grandchild_change=dict(tick=execution_tick, addresses=execution_delta,
                                             factual=main_slot, ablated=other_slot),
                  integrated_corresponding_gate=False, integrated_same_pc_execution=False,
                  integrated_same_tick_slots=slots(integrated, child, execution_tick),
                  integrated_relation_cycles=cycles)
    (output / "integrated_contribution163.json").write_text(
        json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")


if __name__ == "__main__":
    assert __debug__
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    inspect(parser.parse_args().output)
