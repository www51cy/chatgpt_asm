"""Extract R6 transaction evidence from the sealed material20 arm, without machine steps."""

import argparse
from collections import Counter, defaultdict
import csv
from dataclasses import dataclass
from hashlib import file_digest
import json
from pathlib import Path, PurePosixPath
import subprocess
import sys
import tarfile
from typing import NamedTuple

START, STOP = 608681, 620113
PARENT, CHILD = 41, 42
ALLOC, BIRTH = 608898, 620112
PHASES = ("pre_state", "post_state", "post_ttl", "post_gate", "post_isa", "post_tick")
ARM = Path("artifacts/NL54R5B/uid41_function_evidence")
INPUT_HEAD = "20e3638031d85bf68937109dc738f61486974569"
ORIGINAL_RUN = "58feb942aebca55e7c728bff97ed32fc0b21a62b"


class Node(NamedTuple):
    uid: int
    parent: int
    gen: int
    mem: list
    born: int
    live: bool
    pc: int
    ptr: int
    reg: int | None
    child: int
    halt: bool
    fault: bool


@dataclass(frozen=True)
class Entry:
    tick: int
    ledger: str
    ordinal: int
    record: dict | list

    @property
    def ref(self):
        return f"ledger.csv#{self.ledger}:{self.ordinal}"


def read_csv(path):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        yield from csv.DictReader(stream)


def digest(path):
    with path.open("rb") as stream:
        return file_digest(stream, "sha256").hexdigest()


def verify_archive(archive, raw):
    observed = set()
    with subprocess.Popen(["zstd", "-dc", str(archive)], stdout=subprocess.PIPE) as process:
        with tarfile.open(fileobj=process.stdout, mode="r|") as stream:
            for item in stream:
                if item.isdir():
                    continue
                path = PurePosixPath(item.name)
                assert item.isfile() and path.parts[0] == "material20" and ".." not in path.parts
                relative = Path(*path.parts[1:])
                assert relative not in observed and file_digest(stream.extractfile(item), "sha256").hexdigest() == digest(raw / relative)
                observed.add(relative)
        assert process.wait() == 0
    assert observed == {path.relative_to(raw) for path in raw.rglob("*") if path.is_file()}
    return len(observed)


def dumps(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def phase_ref(tick, phase):
    return f"phases.csv:line{2 + len(PHASES) * (tick - START) + PHASES.index(phase)}"


def read_ledger(path):
    ledger = defaultdict(list)
    by_tick = defaultdict(dict)
    last = START
    for row in read_csv(path):
        name, tick, ordinal = row["ledger"], int(row["tick"]), int(row["ordinal"])
        assert last <= tick < STOP and ordinal == len(ledger[name])
        last = tick
        entry = Entry(tick, name, ordinal, json.loads(row["record"]))
        ledger[name].append(entry)
        by_tick[tick].setdefault(name, []).append(entry)
    return ledger, by_tick


def phases_by_tick(path):
    rows = iter(read_csv(path))
    for tick in range(START, STOP):
        phases = {}
        for label in PHASES:
            row = next(rows)
            assert (int(row["tick"]), row["phase"]) == (tick, label)
            nodes = [Node(*values) for values in json.loads(row["nodes"])]
            phases[label] = ({node.uid: node for node in nodes}, json.loads(row["reg_source"]))
        yield tick, phases
    assert next(rows, None) is None


def one(rows, predicate):
    matches = [entry for entry in rows if predicate(entry.record)]
    assert len(matches) <= 1, matches
    return next(iter(matches), None)


def verify_checkpoints(repo, raw, ledger, expected):
    # These imports read checkpoint envelopes and apply archived JSON deltas only.
    sys.path.insert(0, str(repo / "engineering/interfaces"))
    from checkpoint import _decode, read_checkpoint
    from incremental_checkpoint import replay_from_manifest

    folder = raw / "checkpoints"
    manifest = json.loads((folder / "manifest.json").read_text())
    full = manifest["checkpoints"]
    segments = manifest["segments"]
    assert len(full) == len(segments) == 6
    snapshots = []
    for item in full:
        path = folder / item["file"]
        assert digest(path) == item["sha256"], path
        payload = read_checkpoint(path)["payload"]
        assert payload["next_tick"] == item["next_tick"]
        snapshots.append(_decode(payload["pool_state"]))
    terminal = replay_from_manifest(folder)
    assert terminal["payload"]["next_tick"] == STOP
    assert terminal["sha256"] == expected["terminal_sha256"]
    final = _decode(terminal["payload"]["pool_state"])
    for key in ("copy_writes", "copy_checks", "provenance", "selfwrites_all", "trace",
                "soft_events", "full_snapshots", "events", "blocks", "removed", "flow_events"):
        # JSON normalizes tuple-valued native event records into arrays.
        assert dumps(final[key]) == dumps([row.record for row in ledger[key]]), key
    base = snapshots[0]
    assert all(s["validated"] == base["validated"] and s["leases"] == base["leases"]
               for s in [*snapshots, final])
    assert len(base["validated"]) == len(base["leases"]) == 32
    assert (PARENT, CHILD) not in base["validated"] and (PARENT, CHILD) not in base["leases"]
    assert not base["pair_only"] and base["release_on_full"] and base["protection"]
    assert final["checked"] == len(ledger["copy_checks"]) == 44
    assert not ledger["blocks"] and not ledger["removed"]
    assert final["allocation_attempts"] == 413 and final["reused"] == 412 and final["denials"] == 0
    return dict(full_checkpoints=len(full), delta_segments=len(segments), terminal_sha256=terminal["sha256"],
                validated_keys=len(base["validated"]), lease_keys=len(base["leases"]),
                target_pair_validated=False, target_pair_leased=False, relation_maps_equal_at_all_cuts=True,
                pair_only=False, release_on_full_flag=True, protection=True,
                observed_blocks=len(ledger["blocks"]), observed_ttl_removals=len(ledger["removed"]),
                effective_mro=terminal["payload"]["pool_mro"], effective_step=terminal["payload"]["step_fn_id"])


def save_table(path, rows):
    with path.open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def extract(raw, repo, output):
    ledger, by_tick = read_ledger(raw / "ledger.csv")
    result = json.loads((raw / "result.json").read_text())
    inherited = json.loads((repo / ARM / "results.json").read_text())
    assert result == next(item for item in inherited["arms"] if item["arm"] == "material20")
    assert sum(map(len, ledger.values())) == result["ledger_rows"] == 6420
    assert sum(1 for _ in read_csv(raw / "transitions.csv")) == result["transition_rows"] == 458
    checks = verify_checkpoints(repo, raw, ledger, result)
    historical = repo / "artifacts/NL54R5B/consumed_history_ticks.csv"
    historic_checks = []
    previous_count = 0
    for tick, row in zip(range(START, STOP), read_csv(historical), strict=True):
        assert int(row["tick"]) == tick
        count = int(row["trim_checks"])
        assert count - previous_count in (0, 1)
        assert int(row["native_checks"]) - count == 138
        assert int(row["validated_count"]) == int(row["lease_count"]) == 32
        if count > previous_count:
            historic_checks.append(tick)
        previous_count = count
    assert historic_checks == [entry.tick for entry in ledger["copy_checks"]]

    source_ticks = {entry.record["source_tick"] for entry in ledger["copy_writes"]}
    assert all(START <= tick < STOP for tick in source_ticks)
    sources = {}
    edges = []
    instructions = {}
    operations = Counter()
    fills = {}
    first_full = None
    write_counts = Counter()
    source_uses = Counter()
    native_checks = []

    def edge(tick, stage, kind, outcome, writer, recipient, address=None, old=None,
             value=None, source=None, evidence=(), details=None):
        source = source or {}
        edges.append(dict(tick=tick, phase=stage, edge=kind, outcome=outcome,
                          writer=writer, recipient=recipient, address=address,
                          old_json=dumps(old), value_json=dumps(value),
                          source_tick=source.get("tick"), source_op=source.get("op"),
                          source_pc=source.get("pc"), source_address=source.get("ptr"),
                          source_value=source.get("value"), evidence=";".join(evidence),
                          details_json=dumps(details)))

    for tick, phases in phases_by_tick(raw / "phases.csv"):
        gate, reg_before = phases["post_gate"]
        isa, reg_after = phases["post_isa"]
        prior, stabilized = gate.get(CHILD), isa.get(CHILD)
        t = by_tick[tick]
        # Content law, TTL, gate and tick-tail phases did not write UID42 here.
        assert all(nodes.get(CHILD) == prior for nodes, _ in
                   (phases[p] for p in PHASES[:4]))
        assert phases["post_tick"][0].get(CHILD) == stabilized
        if tick < ALLOC:
            assert prior is None and stabilized is None
        elif tick == ALLOC:
            assert prior is None and stabilized is not None
            assert not stabilized.live and stabilized.mem == [None] * 92
        else:
            assert prior and stabilized and prior.parent == stabilized.parent == PARENT
            assert not prior.live and stabilized.live == (tick == BIRTH)
        trace = one(t.get("trace", ()), lambda x: x["uid"] == PARENT)
        flow = one(t.get("flow_events", ()), lambda x: x["uid"] == PARENT)
        assert not trace or not flow
        assert not any(row.record["uid"] == CHILD
                       for key in ("trace", "flow_events") for row in t.get(key, ()))

        for record in t.get("generic_writes", ()):
            if record.record["uid"] != PARENT:
                continue
            row = record.record
            assert phases["post_ttl"][0][PARENT].mem[row["address"]] == row["old"]
            assert gate[PARENT].mem[row["address"]] == row["new"]
            assert bool(row["changed"]) == (row["old"] != row["new"])
            edge(tick, "gate", "parent_gate_write", "changed" if row["changed"] else "same_value",
                 PARENT, PARENT, row["address"], row["old"], row["new"],
                 evidence=(record.ref, phase_ref(tick, "post_ttl"), phase_ref(tick, "post_gate")))

        if tick in source_ticks:
            assert trace and trace.record["op"] == 1
            addr = trace.record["ptr"]
            source = reg_after[str(PARENT)]
            assert source == dict(tick=tick, op=1, pc=trace.record["pc"], ptr=addr,
                                  value=gate[PARENT].mem[addr])
            assert isa[PARENT].reg == source["value"]
            sources[tick] = trace, source
            edge(tick, "isa", "source_read", "register_updated", PARENT, PARENT,
                 addr, value=source["value"], source=source,
                 evidence=(trace.ref, phase_ref(tick, "post_gate"), phase_ref(tick, "post_isa")))

        write = one(t.get("copy_writes", ()), lambda x: x["writer"] == PARENT and x["recipient"] == CHILD)
        if prior:
            changed = [i for i, pair in enumerate(zip(prior.mem, stabilized.mem, strict=True))
                       if pair[0] != pair[1]]
            assert changed == ([write.record["address"]] if write and
                               write.record["old_value"] != write.record["write_value"] else []), tick
            if all(v is not None for v in stabilized.mem) and first_full is None:
                assert any(v is None for v in prior.mem) and write
                snapshot = one(t.get("full_snapshots", ()), lambda x: x["uid"] == CHILD)
                assert snapshot and snapshot.record["program"] == stabilized.mem[48:]
                first_full = tick
                edge(tick, "post_tick", "first_full", "92_of_92", PARENT, CHILD,
                     value=len(stabilized.mem), evidence=(write.ref, snapshot.ref,
                                                       phase_ref(tick, "post_gate"), phase_ref(tick, "post_isa")))

        if flow:
            instructions[tick] = (flow, "flow")
        if not trace:
            assert not write
            continue
        row = trace.record
        parent = gate[PARENT]
        assert (row["pc"], row["ptr"], row["reg"], row["child"]) == (
            parent.pc, parent.ptr, parent.reg, parent.child)
        op, arg, address = row["op"], row["arg"], row["ptr"]
        soft = one(t.get("soft_events", ()), lambda x: x["uid"] == PARENT and x["pc"] == row["pc"])
        source = reg_before.get(str(PARENT))
        refs = (trace.ref, phase_ref(tick, "post_gate"), phase_ref(tick, "post_isa"))
        disposition = "soft_failure" if soft else "executed"
        if op == 0:
            if tick == ALLOC:
                event = one(t["events"], lambda x: x[:4] == ["ALLOC", tick, PARENT, CHILD])
                assert event and isa[PARENT].child == CHILD and len(gate) < 3 and not soft
                disposition = "allocated"
                refs += (event.ref,)
            else:
                assert prior and not prior.live and parent.child == CHILD and not soft
                disposition = "reused_pending_child"
            edge(tick, "isa", "alloc", disposition, PARENT, CHILD, evidence=refs)
        elif op == 2 and arg == 0:
            if write:
                value = write.record
                assert not soft and prior and not prior.live
                assert (value["pc"], value["ptr"], value["old_value"], value["write_value"]) == (
                    parent.pc, address, prior.mem[address], stabilized.mem[address])
                assert value["write_value"] == parent.reg
                read, origin = sources[value["source_tick"]]
                assert source == origin
                assert (value["source_address"], value["source_op"], value["source_value"]) == (
                    source["ptr"], source["op"], source["value"])
                assert value["actual_read"] == (source["ptr"] == address and source["value"] == parent.reg)
                disposition = ("first_fill" if value["old_value"] is None else
                               "same_value_overwrite" if value["old_value"] == value["write_value"]
                               else "changed_overwrite")
                if disposition == "first_fill":
                    assert address not in fills
                    fills[address] = tick
                write_counts[("content" if address < 48 else "program", disposition)] += 1
                source_uses[source["tick"]] += 1
                refs += (write.ref, read.ref)
                edge(tick, "isa", "write_child", disposition, PARENT, CHILD, address,
                     value["old_value"], value["write_value"], source, refs,
                     {"same_address_actual_read": value["actual_read"]})
                if address >= 48:
                    check = one(t["copy_checks"], lambda x: x["writer"] == PARENT and x["recipient"] == CHILD)
                    prov = one(t["provenance"], lambda x: x["writer"] == PARENT and x["recipient"] == CHILD)
                    assert check and prov and check.record["ptr"] == prov.record["ptr"] == address
                    assert (prov.record["old"], prov.record["new"]) == (value["old_value"], value["write_value"])
                    assert check.record["source"] == source and check.record["actual_read"] == value["actual_read"]
                    native_checks.append((check, write, prov))
                    edge(tick, "isa", "program_copy_check", "same_address" if value["actual_read"]
                         else "not_same_address", PARENT, CHILD, address, value=value["write_value"],
                         source=source, evidence=(check.ref, prov.ref, write.ref, read.ref))
            else:
                assert soft and parent.child < 0 and prior is None and row["reg"] is not None and 0 <= address < 92
                disposition = "failed_no_child"
                edge(tick, "isa", "write_child", disposition, PARENT, None, address, source=source,
                     evidence=refs + (soft.ref,), details={"attempted_value": parent.reg})
        elif op == 2 and arg == 1:
            record = one(t.get("selfwrites_all", ()), lambda x: x["writer"] == PARENT)
            assert record and not soft and record.record["ptr"] == address
            assert record.record["old"] == parent.mem[address] and record.record["new"] == isa[PARENT].mem[address]
            disposition = "self_write"
            edge(tick, "isa", "write_self", disposition, PARENT, PARENT, address,
                 record.record["old"], record.record["new"], source, refs + (record.ref,))
        elif op == 4:
            assert prior and parent.child == CHILD
            if soft:
                assert not prior.live and any(v is None for v in prior.mem)
                disposition = "failed_incomplete"
                refs += (soft.ref,)
            else:
                event = one(t["events"], lambda x: x[:5] == ["BIRTH", BIRTH, PARENT, CHILD, 32])
                assert event and tick == BIRTH and not prior.live and stabilized.live and prior.mem == stabilized.mem
                assert event.record[-1] == stabilized.mem[48:]
                assert result["births"] == [[*event.record[:5], stabilized.mem]]
                disposition = "sealed_birth"
                refs += (event.ref,)
            edge(tick, "isa", "seal", disposition, PARENT, CHILD, evidence=refs,
                 details={"missing_before": sum(v is None for v in prior.mem)})
        operations[disposition] += 1
        instructions[tick] = (trace, disposition)

    assert (len(sources), len(fills), len(native_checks)) == (len(source_ticks), 92, 44)
    assert len(ledger["copy_writes"]) == sum(write_counts.values()) == 500
    assert len(ledger["selfwrites_all"]) == operations["self_write"] == 73
    assert len(ledger["events"]) == 3 and ledger["events"][0].record == ["RECLAIM", 608682, 39]
    assert operations["reused_pending_child"] == 412 and operations["failed_no_child"] == 37
    assert operations["failed_incomplete"] == 1009 and operations["sealed_birth"] == 1
    assert first_full == max(fills.values()) == 620111

    cycles = []
    template = ((7, 2, 0), (8, 4, 3), (9, 3, 0), (10, 4, 7), (0, 8, 5), (6, 0, 2))
    statuses = ("first_fill", "failed_incomplete", "flow", "failed_incomplete", "flow", "reused_pending_child")
    for k, (check, write, prov) in enumerate(native_checks):
        tick = check.tick
        assert tick == 619853 + 6 * k and check.record["ptr"] == 48 + k and check.ordinal == k
        assert not check.record["actual_read"] and check.record["source"] == sources[616812][1]
        assert write.record["old_value"] is None and write.record["write_value"] == 2
        complete = k < 43
        steps = [instructions[t] for t in range(tick, tick + (6 if complete else 2))]
        assert tuple((e.record["pc"], e.record["op"], e.record["arg"]) for e, _ in steps) == (
            template if complete else template[:2])
        assert tuple(s for _, s in steps) == (statuses if complete else ("first_fill", "sealed_birth"))
        cycles.append(dict(check_ordinal=k, check_tick=tick, target_address=48 + k,
                           source_read_tick=616812, source_read_address=1,
                           write_ref=write.ref, provenance_ref=prov.ref, check_ref=check.ref,
                           instruction_refs=";".join(e.ref for e, _ in steps),
                           outcomes=";".join(s for _, s in steps), full_six_step_cycle=complete))
    output.mkdir(parents=True, exist_ok=False)
    phase_order = {"gate": 0, "isa": 1, "post_tick": 2}
    edges.sort(key=lambda row: (row["tick"], phase_order[row["phase"]]))
    save_table(output / "transaction_edges.csv", edges)
    save_table(output / "program_fill_cycles.csv", cycles)
    same_address = sum(row.record["actual_read"] for row in ledger["copy_writes"])
    summary = dict(input_head=INPUT_HEAD, original_run_commit=ORIGINAL_RUN,
                   bounds=[START, STOP - 1], phase_rows=(STOP - START) * len(PHASES),
                   ledger_rows=result["ledger_rows"], alloc_tick=ALLOC, alloc_event_ordinal=1,
                   first_content_complete_tick=max(fills[i] for i in range(48)),
                   first_full_tick=first_full, seal_and_birth=result["births"],
                   birth_event_ordinal=2, successful_child_writes=500, failed_child_writes=37,
                   target_addresses=len(fills), outcomes=dict(sorted(operations.items())),
                   writes={band: {kind: n for (region, kind), n in write_counts.items() if region == band}
                           for band in ("content", "program")},
                   same_address_source_writes=same_address, cross_address_source_writes=500 - same_address,
                   distinct_source_read_events=len(sources),
                   most_reused_source_reads=[dict(source=sources[t][1], count=n, reference=sources[t][0].ref)
                                            for t, n in source_uses.most_common(3)],
                   checks=checks, new_check_count=44, actual_read_checks=0,
                   six_tick_cycles=43, truncated_cycle_ends_at_birth=True,
                   evidence_edges=len(edges), uid42_execution_observed=False, machine_steps_executed=0)
    (output / "transaction_summary.json").write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n")
    print(f"PASS raw phase rows {summary['phase_rows']} and ledger rows {summary['ledger_rows']}")
    print(f"PASS checkpoint and delta hashes {checks['full_checkpoints']} + {checks['delta_segments']}, terminal {checks['terminal_sha256']}")
    print(f"PASS transaction {PARENT}->{CHILD}: {ALLOC} ALLOC, {first_full} first full, {BIRTH} BIRTH")
    print(f"PASS {len(edges)} evidence edges; 500 child writes, 37 failed attempts, 92 addresses; 44 non-matching checks")
    print("PASS 43 six-instruction cycles plus final write and successful seal; zero machine steps")


def main():
    assert __debug__, "Verification requires assertions"
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    parser.add_argument("unpacked_arm", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--repo-root", type=Path, default=Path(__file__).resolve().parents[2])
    args = parser.parse_args()
    manifest = (args.repo_root / ARM / "SHA256SUMS").read_text().splitlines()
    expected, = [line.split()[0] for line in manifest if line.endswith("  ./material20.tar.zst")]
    assert digest(args.archive) == expected
    print("PASS material20.tar.zst SHA256", expected)
    count = verify_archive(args.archive, args.unpacked_arm)
    print(f"PASS all {count} decompressed files match the sealed archive")
    extract(args.unpacked_arm, args.repo_root, args.output)


if __name__ == "__main__":
    main()
