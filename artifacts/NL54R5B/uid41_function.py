"""Execute the fixed NL54-R5B material and legal READ-port comparisons."""

import argparse
from concurrent.futures import ProcessPoolExecutor
from contextlib import ExitStack, contextmanager
import csv
import itertools
import json
from pathlib import Path

from uid41_first_tick import ANCHOR, NATURAL, STOP
from uid41_stream import R, START, capture_checkpoint, compare, frame, replay_from_manifest
from uid41_stream import start_pool, state_sha, snapshot_state
from asm_core._bootstrap.node import Node

from incremental_checkpoint import IncrementalCheckpointWriter
from streaming import CsvStreamWriter
from transitions import TRANSITION_FIELDS, iter_transitions

READS = ((608852, 3, 28, 2), (608854, 5, 28, 2), (608894, 3, 35, 0))
READ_BY_TICK = {item[0]: item[1:] for item in READS}
ARM_NATURAL = ("material20", (), ())
SHAMS = (
    ("sham28", ((28, 2),), ()), ("sham35", ((35, 0),), ()),
    ("sham_joint", ((28, 2), (35, 0)), ()),
    *((f"read{tick}_{value}", (), ((tick, value),)) for tick, _, _, value in READS),
)
PHASE_FIELDS = ("tick", "phase", "nodes", "reg_source")
LEDGER_FIELDS = ("tick", "ledger", "ordinal", "record")
LEDGERS = ("events", "trace", "generic_writes", "blocks", "revivals", "removed",
           "copy_checks", "copy_writes", "provenance", "selfwrites_all", "flow_events",
           "branches", "entries", "exploration_entries", "soft_events", "full_snapshots")
INTERVAL = 2048


def canonical(data):
    return json.dumps(data, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


def dump(path, value):
    path.write_text(json.dumps(value, sort_keys=True, indent=2, ensure_ascii=False) + "\n")


def control_births():
    return json.loads((R / "consumed_history_result.json").read_text())["births"]


def assert_natural_births(births):
    assert births == control_births(), births


def full_birth(pool, event):
    mem = list(pool.nodes[event[3]].mem)
    assert len(mem) == 92 and all(x in (0, 1, 2) for x in mem)
    return [*event[:5], mem]


def initialize(edits):
    pool = start_pool()
    for address, value in edits:
        pool.nodes[41].mem[address] = value
    return pool


class Observation:
    """Record actual phases and intervene only after a qualifying native READ returns."""

    def __init__(self, pool, edits, phases=None):
        self.pool = pool
        self.edits = dict(edits)
        self.phases = phases
        self.reads = []
        self.births = []
        self.missing = []
        self.first_uses = {}
        self.instructions = set()
        self.sources = set()

    def phase(self, tick, name):
        if self.phases is not None:
            nodes = [[getattr(node, slot) for slot in Node.__slots__]
                     for _, node in sorted(self.pool.nodes.items())]
            self.phases.write(dict(tick=tick, phase=name, nodes=canonical(nodes),
                                   reg_source=canonical(self.pool.reg_source)))

    def record_read(self, tick, trace):
        pc, address, natural = READ_BY_TICK[tick]
        matching = [row for row in trace if
                    (row["tick"], row["uid"], row["op"], row["pc"], row["ptr"])
                    == (tick, 41, 1, pc, address)]
        if not matching:
            self.missing.append(tick)
            return
        assert len(matching) == 1
        node, source = self.pool.nodes[41], self.pool.reg_source[41]
        assert (source["tick"], source["op"], source["pc"], source["ptr"]) == (tick, 1, pc, address)
        assert node.reg == source["value"] == node.mem[address]
        original = node.reg
        if tick in self.edits:
            assert original == natural
            node.reg = self.edits[tick]
            self.pool.reg_source[41] = {**source, "value": node.reg}
        self.reads.append(dict(tick=tick, pc=pc, address=address, original=original,
                               returned=node.reg, substituted=tick in self.edits))
        self.sources.add(tick)

    @contextmanager
    def hooks(self):
        pool = self.pool
        update, order, isa = pool._update_states, pool.instruction_order, pool._instr_loop

        def update_states(tick):
            self.phase(tick, "pre_state")
            update(tick)
            self.phase(tick, "post_state")

        def instruction_order(tick):
            # FairPool calls this after TTL. MutationRevivalPool handles gates here.
            self.phase(tick, "post_ttl")
            result = order(tick)
            self.phase(tick, "post_gate")
            return result

        def instr_loop(tick, uids):
            event_cursor = len(pool.events)
            trace_cursor = len(pool.trace)
            flow_cursor = len(pool.flow_events)
            source = pool.reg_source.get(41, {}).get("tick")
            if tick not in READ_BY_TICK:
                isa(tick, uids)
            else:
                # DriftProbe's outer loop invokes its full native stack once per UID.
                # Calling that same path for each original UID permits notification
                # after its whole iteration and before the next UID, without fetching.
                for uid in uids:
                    cursor = len(pool.trace)
                    isa(tick, [uid])
                    if uid == 41:
                        self.record_read(tick, pool.trace[cursor:])
                if 41 not in uids:
                    self.missing.append(tick)
            self.phase(tick, "post_isa")
            for event in pool.events[event_cursor:]:
                if event[0] == "BIRTH":
                    self.births.append(full_birth(pool, event))
            for row in itertools.chain(pool.trace[trace_cursor:], pool.flow_events[flow_cursor:]):
                if row["uid"] != 41:
                    continue
                op = row["op"]
                if source in self.sources and source not in self.first_uses and tick > source:
                    if op in (1, 6, 7, 2):
                        self.first_uses[source] = dict(tick=tick, pc=row["pc"], op=op,
                                                       ptr=row["ptr"], arg=row["arg"])
                if tick in READ_BY_TICK:
                    self.instructions.add((tick, row["pc"], op, row["ptr"]))

        hooks = {"_update_states": update_states, "instruction_order": instruction_order,
                 "_instr_loop": instr_loop}
        assert not hooks.keys() & vars(pool).keys()
        try:
            for name, hook in hooks.items():
                setattr(pool, name, hook)
            yield
        finally:
            for name in hooks:
                delattr(pool, name)


def prove_sham(arm):
    name, raw, ports = arm
    reference, observed = start_pool(), initialize(raw)
    observer = Observation(observed, ports)
    with (R / "consumed_history_ticks.csv").open(newline="") as stream:
        for tick, expected in zip(range(START, STOP), csv.DictReader(stream), strict=True):
            reference.step(tick)
            with observer.hooks():
                observed.step(tick)
            compare(reference, observed)
            assert int(expected["tick"]) == tick
            assert state_sha(snapshot_state(observed)) == expected["projection_sha"], (name, tick)
    assert_natural_births(observer.births)
    assert [(r["tick"], r["pc"], r["address"], r["original"]) for r in observer.reads] == list(READS)
    result = dict(arm=name, material_edits=raw, read_edits=ports, ticks=STOP - START,
                  terminal_sha256=capture_checkpoint(observed, run_id="control")["sha256"],
                  reads=observer.reads, first_uses=observer.first_uses, births=observer.births)
    print(f"PASS {name} {STOP - START} full native field comparisons", flush=True)
    return result


def arms():
    yield ARM_NATURAL
    yield from SHAMS
    for a, b in itertools.product(range(3), repeat=2):
        if (a, b) != NATURAL:
            yield f"material{a}{b}", ((28, a), (35, b)), ()
    for tick, _, _, natural in READS:
        for value in range(3):
            if value != natural:
                yield f"read{tick}_{value}", (), ((tick, value),)


def run_arm(arm, path):
    name, raw, ports = arm
    pool = initialize(raw)
    path.mkdir()
    cursor = {key: 0 for key in LEDGERS}
    check_dir = path / "checkpoints"
    checkpoints = IncrementalCheckpointWriter(check_dir, checkpoint_every=INTERVAL)
    checkpoints.start(pool, run_id=name)
    with ExitStack() as scope:
        phases = scope.enter_context(CsvStreamWriter(path / "phases.csv", PHASE_FIELDS, flush_every=512))
        ledger = scope.enter_context(CsvStreamWriter(path / "ledger.csv", LEDGER_FIELDS, flush_every=512))
        transitions = scope.enter_context(CsvStreamWriter(path / "transitions.csv", TRANSITION_FIELDS, flush_every=512))
        observer = Observation(pool, ports, phases)
        previous = frame(pool)
        for tick in range(START, STOP):
            with observer.hooks():
                pool.step(tick)
            observer.phase(tick, "post_tick")
            for key in LEDGERS:
                collection = getattr(pool, key)
                start = cursor[key]
                ledger.write_rows(dict(tick=tick, ledger=key, ordinal=i, record=canonical(record))
                                  for i, record in enumerate(collection[start:], start))
                cursor[key] = len(collection)
            if (pool._next_tick - START) % INTERVAL == 0 or pool._next_tick == STOP:
                current = frame(pool)
                transitions.write_rows(iter_transitions(previous, current, start_sequence=transitions.count))
                previous = current
                checkpoints.record(pool)
    checkpoints.close()
    final = capture_checkpoint(pool, run_id=name)
    assert replay_from_manifest(check_dir) == final
    result = dict(arm=name, read_edits=ports, material_edits=raw, start_next_tick=START,
                  end_next_tick=pool._next_tick, ticks=STOP - START, reads=observer.reads,
                  missing_reads=observer.missing, first_uses=observer.first_uses, births=observer.births,
                  uid41_produces=any(b[2] == 41 for b in observer.births),
                  phase_rows=phases.count, ledger_rows=ledger.count, transition_rows=transitions.count,
                  terminal_sha256=final["sha256"])
    dump(path / "result.json", result)
    print(f"PASS {name} {result['ticks']} ticks, UID41 births={result['uid41_produces']}", flush=True)
    return result


def main():
    assert __debug__
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("gate", "formal"))
    parser.add_argument("output", type=Path)
    parser.add_argument("--workers", type=int, default=3)
    args = parser.parse_args()
    if args.mode == "gate":
        with ProcessPoolExecutor(max_workers=args.workers) as executor:
            results = list(executor.map(prove_sham, (ARM_NATURAL, *SHAMS)))
        assert len({item["terminal_sha256"] for item in results}) == 1
        dump(args.output / "controls.json", dict(anchor=ANCHOR, arms=results))
        return
    gate = json.loads((args.output / "controls.json").read_text())
    assert gate["anchor"] == ANCHOR and len(gate["arms"]) == 7
    selected = list(arms())
    with ProcessPoolExecutor(max_workers=args.workers) as executor:
        jobs = [executor.submit(run_arm, arm, args.output / arm[0]) for arm in selected]
        results = [job.result() for job in jobs]
    assert_natural_births(results[0]["births"])
    for result, accepted in zip(results[:7], gate["arms"], strict=True):
        assert result["reads"] == accepted["reads"] and result["births"] == accepted["births"]
    dump(args.output / "results.json", dict(anchor=ANCHOR, bounds=[START, STOP - 1], arms=results))


if __name__ == "__main__":
    main()
