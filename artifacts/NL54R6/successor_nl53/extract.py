"""Extract the observed UID42-to-43 production edges and verify the sealed endpoint."""

import argparse
from collections import Counter, defaultdict
import csv
import json
from pathlib import Path

from observe import Node, START, STOP, replay_from_manifest, save
from checkpoint import _decode, read_checkpoint

LIVE = Node.__slots__.index("live")
PHASES = ("pre_state", "post_state", "post_ttl", "post_gate", "post_isa", "post_tick")


def rows(path):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        yield from csv.DictReader(stream)


def load_row(row, columns):
    return {**row, **{key: json.loads(row[key]) for key in columns}}


def extract(directory, output, reference_path):
    result = json.loads((directory / "result.json").read_text())
    preflight = json.loads((directory / "preflight.json").read_text())
    assert result["ticks"] == STOP - START == result["matched_unobserved_control_ticks"]
    checkpoints = directory / "checkpoints"
    manifest = json.loads((checkpoints / "manifest.json").read_text())
    initial = _decode(read_checkpoint(checkpoints / manifest["checkpoints"][0]["file"])["payload"]["pool_state"])
    final = replay_from_manifest(checkpoints)
    terminal = _decode(final["payload"]["pool_state"])
    assert final["sha256"] == result["terminal_checkpoint_sha256"]
    assert final["payload"]["next_tick"] == STOP
    birth = result["birth"]
    assert (birth["tick"], birth["parent"], birth["child"]) == (STOP - 1, 42, 43)
    reference = None
    if reference_path is not None:
        with reference_path.open(encoding="utf-8-sig", newline="") as stream:
            reference, = [row for row in csv.DictReader(stream)
                          if (row["run_id"], row["tick"], row["parent"], row["child"]) ==
                             ("natural_full_replay", str(STOP - 1), "42", "43")]
        assert int(reference["generation"]) == birth["generation"]
        assert reference["program_sha"] == birth["program_sha256"]

    slots = {}
    first_nonjump = None
    for row in rows(directory / "uid42_slots.csv"):
        tick = int(row["tick"])
        slot = load_row(row, ("before_node", "after_node", "raw_word", "raw_decode", "effective",
                              "source_before", "source_after", "soft_failure", "child_before", "child_after"))
        assert tick not in slots and int(row["ordinal"]) == len(slots)
        slots[tick] = slot
        if slot["effective"] and slot["effective"]["op"] != 8 and first_nonjump is None:
            first_nonjump = slot
    assert len(slots) == result["uid42_slot_rows"] and first_nonjump

    first_full = None
    before_birth, after_birth = None, None
    for row, (tick, phase) in zip(rows(directory / "phases.csv"),
                                  ((t, p) for t in range(START, STOP) for p in PHASES), strict=True):
        assert int(row["tick"]) == tick and row["phase"] == phase
        node = next((x for x in json.loads(row["nodes"]) if x[0] == 43), None)
        if node is None:
            continue
        if first_full is None and None not in node[3]:
            first_full = dict(tick=tick, phase=phase, live=node[LIVE])
        if tick == STOP - 1 and phase == "post_gate":
            before_birth = node
        if tick == STOP - 1 and phase == "post_isa":
            after_birth = node
    assert first_full and before_birth and after_birth
    assert not before_birth[LIVE] and after_birth[LIVE] and before_birth[3] == after_birth[3] == birth["slots"][3]

    counts = Counter()
    by_tick = defaultdict(dict)
    edges = []
    first_gates = []
    allocations, revivals, blocks, sources = [], [], [], Counter()
    fills, last_writes = {}, {}
    uid42_program_writes = defaultdict(list)
    for row in rows(directory / "ledger.csv"):
        tick, name = int(row["tick"]), row["ledger"]
        record = json.loads(row["record"])
        counts[name] += 1
        ref = f"{name}:{row['ordinal']}"
        assert ref not in by_tick[tick]
        by_tick[tick][ref] = record
        if name == "generic_writes" and record["uid"] == 42:
            if record["address"] >= 48:
                uid42_program_writes[record["address"]].append(
                    dict(tick=tick, before=record["old"], after=record["new"], evidence=ref))
        elif name == "selfwrites_all" and record["writer"] == 42 and record["ptr"] >= 48:
            uid42_program_writes[record["ptr"]].append(
                dict(tick=tick, before=record["old"], after=record["new"], evidence=ref))
        elif name == "copy_writes" and record["recipient"] == 42 and record["address"] >= 48:
            uid42_program_writes[record["address"]].append(
                dict(tick=tick, before=record["old_value"], after=record["write_value"], evidence=ref))
        if name == "events":
            edge = dict(tick=tick, phase="isa", edge=record[0], native=record, evidence=ref)
            edges.append(edge)
            if record[:1] == ["ALLOC"] and record[2:4] == [42, 43]:
                allocations.append(edge)
        elif name in ("generic_writes", "revivals", "blocks") and record["uid"] == 42:
            edge = dict(tick=tick, phase="gate", edge=name, native=record, evidence=ref)
            edges.append(edge)
            if name == "generic_writes" and len(first_gates) < 4:
                first_gates.append(edge)
            elif name == "revivals":
                revivals.append(edge)
            elif name == "blocks":
                blocks.append(edge)
        elif name == "copy_checks" and (record["writer"], record["recipient"]) == (42, 43):
            edges.append(dict(tick=tick, phase="isa", edge="copy_check", native=record, evidence=ref))
        elif name == "copy_writes" and (record["writer"], record["recipient"]) == (42, 43):
            slot = slots[tick]
            address = record["address"]
            before, after = slot["child_before"], slot["child_after"]
            assert before[0] == after[0] == 43 and not before[LIVE]
            assert (before[3][address], after[3][address]) == (record["old_value"], record["write_value"])
            assert slot["effective"]["op"] == 2 and slot["effective"]["arg"] == 0 and not slot["soft_failure"]
            source = slot["source_before"]
            if source is not None:
                assert source["tick"] == record["source_tick"] and source["value"] == record["write_value"]
                sources[source["tick"]] += 1
            edge = dict(tick=tick, phase="isa", edge="successful_child_write", native=record,
                        reg_source=source, evidence=ref, uid42_instruction=slot["effective_reference"])
            edges.append(edge)
            last_writes[address] = edge
            if record["old_value"] is None:
                fills[address] = tick
    assert sum(counts.values()) == result["ledger_rows"]
    assert len(allocations) == 1
    for tick, slot in slots.items():
        ref = slot["effective_reference"]
        if ref:
            assert by_tick[tick][ref] == slot["effective"]
            event = slot["effective"]
            if event["op"] in (0, 1, 2, 4, 6) and (event["op"] in (1, 6) or slot["soft_failure"]):
                edges.append(dict(tick=tick, phase="isa", edge="read_or_load" if event["op"] in (1, 6)
                                  else "soft_failed_instruction", native=event, raw_word=slot["raw_word"],
                                  reg_source=slot["source_after"], evidence=ref,
                                  soft_failure=slot["soft_failure"]))
    edges.sort(key=lambda x: (x["tick"], x["phase"] != "gate"))
    with (output / "transaction_edges.jsonl").open("w") as stream:
        for edge in edges:
            stream.write(json.dumps(edge, ensure_ascii=False, sort_keys=True) + "\n")
    counts_for_pair = Counter(e["edge"] for e in edges if e["edge"] in ("successful_child_write", "copy_check"))
    true_checks = [e for e in edges if e["edge"] == "copy_check" and e["native"]["actual_read"]]
    first_check = next(iter(true_checks), None)
    first_block = next(iter(blocks), None)
    pair = (42, 43)
    assert bool(first_check) == (pair in terminal["validated"])
    assert pair not in initial["validated"] and pair not in initial["leases"]
    if first_check is not None:
        source = first_check["native"]["source"]
        source_address, source_tick = source["ptr"], source["tick"]
        source_slot = slots[source_tick]
        assert source_slot["source_after"] == source and source_slot["before_node"][3][source_address] == source["value"]
        prior_writes = [item for item in uid42_program_writes[source_address] if item["tick"] < source_tick]
        assert prior_writes and prior_writes[-1]["after"] == source["value"]
    else:
        prior_writes = []
    if first_block is not None:
        assert first_check["tick"] < first_block["tick"] and pair in terminal["leases"]
        slot = slots[first_block["tick"]]
        assert slot["child_before"][0] == 43 and not slot["child_before"][LIVE]
        assert slot["before_node"][3][first_block["native"]["address"]] == first_block["native"]["old"]
    save(output / "transaction_summary.json", dict(first_nonjump=first_nonjump, first_gates=first_gates,
         rebinding=preflight["native_object_fields_changed"], allocations=allocations,
         target_write_addresses=len(last_writes), first_fill_addresses=len(fills), first_full=first_full,
         producer_check_count=counts_for_pair["copy_check"], successful_child_write_count=counts_for_pair["successful_child_write"],
         final_source_groups=Counter(str(edge["native"]["source_tick"]) for edge in last_writes.values()),
         target_actual_read_checks=len(true_checks), first_validating_check=first_check,
         program_writes_before_first_validating_source=prior_writes,
         first_lease_block=first_block, producer_block_count=len(blocks),
         target_validated_at_end=pair in terminal["validated"], target_lease_size=len(terminal["leases"].get(pair, ())),
         total_producer_revivals=len(revivals), producer_gate_writes=sum(e["edge"] == "generic_writes" for e in edges),
         source_read_events_seen=len(sources), evidence_edges=len(edges), birth=birth,
         verified_historical_program_fingerprint=reference is not None, historical_seal_entry=reference,
         terminal_checkpoint_sha256=final["sha256"]))
    print(f"PASS 6 phases per tick, {len(slots)} UID42 slots, {len(edges)} extracted edges, checkpoint replay")
    if reference:
        print("PASS historical UID43 program fingerprint", reference["program_sha"])
    else:
        print("OPEN historical NL53 seals.csv unavailable; computed birth hash is provisional")


if __name__ == "__main__":
    assert __debug__
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("run", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--seals", type=Path)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=False)
    extract(args.run, args.output, args.seals)
