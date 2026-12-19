"""The single approved R6 gate diagnostic, on the archived recovery trajectory."""

import argparse
import ast
from contextlib import ExitStack, contextmanager
from copy import deepcopy
import csv
from hashlib import sha256
import inspect
from itertools import zip_longest
import json
from pathlib import Path
import sys
from textwrap import dedent

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "successor_nl53"))
from observe import (
    Observer, DriftProbe, TAPE, capture_checkpoint, compact, compare, frame, restore_checkpoint,
    cell, save, CsvStreamWriter, PHASE_FIELDS, INSTRUCTION_FIELDS, LEDGER_FIELDS, LEDGERS,
    TRANSITION_FIELDS, iter_transitions, IncrementalCheckpointWriter, replay_from_manifest,
)
from checkpoint import read_checkpoint, _decode
from asm_core._bootstrap.arms import GatedPool
from asm_core._bootstrap.completion_entry import CompletionEntryPool
from asm_core._bootstrap.cyclic_construction import CyclicConstructionPool
from asm_core._bootstrap.distributed_gate import DistributedGatePool
from asm_core._bootstrap.exploration_entry import ExplorationEntryPool
from asm_core._bootstrap.mutation_revival import MutationRevivalPool
from asm_core._bootstrap.validated_copy_leases import ValidatedCopyLeases
from asm_core._bootstrap.isa import decode_code

TARGET, STOP = 636391, 636500
UID, CHILD, ADDR, PC = 42, 43, 60, 3
PAIR = UID, CHILD
INPUT_SHA = "777dfffa79812b71d419925c114fb75c33447bc8a561dc178e8cb218ec3e40e3"
ANCHOR = "de069d4bcb63c4ff94be01f3d3d4d665f786444f"
ORIGINAL = "9840d5b1bd1c51920bd22b755e7669359ce001a1"
COUNTERS = ("generic_triggers", "generic_changed", "generic_program_changes", "skipped_isa")
GATE_FIELDS = ("tick", "uid", "pc", "word", "raw_decode", "effective_decode")
END_FIELDS = ("tick", "holes", "child_exists", "child_live", "word", "register", "source")


def digest(path):
    with path.open("rb") as stream:
        from hashlib import file_digest
        return file_digest(stream, "sha256").hexdigest()


def load(path):
    return json.loads(path.read_text())


def csv_rows(path):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        yield from csv.DictReader(stream)


def code_of(node):
    return list(node.mem[ADDR:ADDR + 4]) if node else None


def child_holes(pool):
    child = pool.nodes.get(CHILD)
    return None if child is None else child.mem.count(None)


def restore(envelope):
    p = restore_checkpoint(DriftProbe(TAPE), envelope)
    assert p.input_tape_sha256 == INPUT_SHA == sha256(p.input_tape.encode()).hexdigest()
    assert capture_checkpoint(p, run_id=envelope["payload"]["run_id"]) == envelope
    return p


def load_boundary(raw):
    directory = raw / "checkpoints"
    manifest = load(directory / "manifest.json")
    items = manifest["checkpoints"] + manifest["segments"]
    assert len(items) == 18
    assert all(digest(directory / item["file"]) == item["sha256"] for item in items)
    marked = max((e for e in manifest["checkpoints"] if e["next_tick"] <= TARGET),
                 key=lambda e: e["next_tick"])
    checkpoint = read_checkpoint(directory / marked["file"])
    assert checkpoint["payload"]["next_tick"] == 634449 == marked["next_tick"]
    terminal = replay_from_manifest(directory)
    assert terminal["sha256"] == load(raw / "result.json")["terminal_checkpoint_sha256"]
    assert replay_from_manifest(directory, checkpoint_index=manifest["checkpoints"].index(marked)) == terminal
    return marked, checkpoint, terminal


def method_inventory(p):
    expected_gate = [ExplorationEntryPool, CompletionEntryPool, ValidatedCopyLeases,
                     DistributedGatePool, GatedPool]
    assert [cls for cls in type(p).mro() if "_gate_node" in vars(cls)] == expected_gate
    assert p.instruction_order.__func__ is MutationRevivalPool.instruction_order
    assert p.active_key.__func__ is CyclicConstructionPool.active_key
    assert p._veto_gate.__func__ is GatedPool._veto_gate
    veto = ast.parse(dedent(inspect.getsource(p._veto_gate))).body[0]
    assert len(veto.body) == 1 and isinstance(veto.body[0], ast.Return)
    assert isinstance(veto.body[0].value, ast.Constant) and veto.body[0].value.value is False
    assert p.gate_isa == "simultaneous" and p.protection and p.release_on_full
    assert not p.pair_only and not p.exploration_entry
    logs = ("blocks", "generic_writes", *COUNTERS)
    owners = {name: set() for name in logs}
    sources = {}
    for cls in type(p).mro()[:-1]:
        source = inspect.getsource(cls)
        module_file = Path(inspect.getsourcefile(cls))
        sources[cls.__qualname__] = {"source_sha256": digest(module_file),
                                     "module": cls.__module__}
        for item in ast.parse(dedent(source)).body[0].body:
            if not isinstance(item, ast.FunctionDef):
                continue
            for ref in ast.walk(item):
                if (isinstance(ref, ast.Attribute) and isinstance(ref.value, ast.Name)
                        and ref.value.id == "self" and ref.attr in owners):
                    owners[ref.attr].add(f"{cls.__name__}.{item.name}")
    generic = {"GatedPool.__init__", "GatedPool._gate_node", "DistributedGatePool._gate_node"}
    assert owners == {
        "blocks": {"ValidatedCopyLeases.__init__", "ValidatedCopyLeases._gate_node"},
        "generic_writes": generic, "generic_triggers": generic, "generic_changed": generic,
        "generic_program_changes": generic, "skipped_isa": generic - {"DistributedGatePool._gate_node"},
    }
    # The observed inner method has a single active_key query and no other reader of it.
    inner = ast.parse(dedent(inspect.getsource(ValidatedCopyLeases._gate_node)))
    assert sum(isinstance(e, ast.Attribute) and e.attr == "active_key" for e in ast.walk(inner)) == 1
    return {"gate_chain": [cls.__name__ for cls in expected_gate], "bound_veto": p._veto_gate.__qualname__,
            "mro_fingerprints": sources, "log_and_counter_source_accesses": {k: sorted(v) for k, v in owners.items()}}


class Gate:
    """Temporary runtime instrumentation at the native inner gate return."""

    def __init__(self, pool, arm):
        self.p = pool
        self.arm = arm
        self.audit = None

    @contextmanager
    def install(self):
        p = self.p
        native = ValidatedCopyLeases._gate_node
        native_key, native_veto = p.active_key, p._veto_gate
        release = self.arm in ("R", "M", "M_sham")
        correction = {"M": 0, "M_sham": 2, "V": 2, "V_sham": 0}.get(self.arm)
        assert not {"active_key", "_veto_gate"} & vars(p).keys()

        def wrapped(self_pool, node, tick):
            if self_pool is not p or tick != TARGET or node.uid != UID:
                return native(self_pool, node, tick)
            assert self.audit is None
            child = p.nodes[CHILD]
            state = bytes(node.mem[:48])
            h = sha256(state).digest()
            parts = tuple(int.from_bytes(h[i:i + 8], "big") for i in (0, 8, 16))
            assert (parts[0] % 27, parts[1] % 92, parts[2] % 3) == (0, ADDR, 2)
            assert node.mem[ADDR] == 0 and code_of(node) == [0, 1, 0, 1]
            assert native_key(node) == PAIR and PAIR in p.validated
            assert ADDR in p.leases[PAIR] and not child.live and child.parent == UID
            assert p.protection and p.release_on_full and child.mem.count(None) > 0
            before = deepcopy(cell(node))
            child_before = deepcopy(cell(child))
            veto_calls, key_calls = [], []

            def key(one):
                found = native_key(one)
                key_calls.append({"uid": one.uid, "actual": found})
                assert one is node and found == PAIR and len(key_calls) == 1
                return None if release else found

            def veto(*args):
                result = native_veto(*args)
                veto_calls.append({"args": args, "return": result})
                return result

            lengths = {key: len(getattr(p, key)) for key in ("blocks", "generic_writes")}
            counters = {key: getattr(p, key) for key in COUNTERS}
            leases_before = {pair: set(cells) for pair, cells in p.leases.items()}
            validated_before = set(p.validated)
            p.active_key, p._veto_gate = key, veto
            try:
                fired = native(p, node, tick)
            finally:
                del p.active_key, p._veto_gate
            assert len(key_calls) == 1
            assert p.leases == leases_before and p.validated == validated_before
            assert len(veto_calls) == int(release)
            counter_delta = {k: getattr(p, k) - v for k, v in counters.items()}
            records = {key: getattr(p, key)[offset:] for key, offset in lengths.items()}
            assert fired is release
            assert counter_delta == {k: int(release and k != "skipped_isa") for k in COUNTERS}
            assert len(records["blocks"]) == int(not release) and len(records["generic_writes"]) == int(release)
            assert node.mem[ADDR] == (2 if release else 0)
            if release:
                expected = (lengths["generic_writes"], tick, UID, node.pc, ADDR, 0, 2, h.hex(), True)
                assert veto_calls == [{"args": expected, "return": False}]
            else:
                assert records["blocks"] == [dict(tick=tick, uid=UID, address=ADDR, old=0, new=2)]
            raw_return_value = node.mem[ADDR]
            if correction is not None:
                node.mem[ADDR] = correction

            # Return to CompletionEntryPool and ExplorationEntryPool only after the
            # diagnostic correction. MutationRevivalPool runs its comparison above them.
            self.audit = dict(arm=self.arm, tick=tick, state48_sha256=h.hex(),
                before_node=before, child_node=child_before, pending_holes=child.mem.count(None),
                lease_set=sorted(p.leases[PAIR]), pair=PAIR, query=key_calls, veto_calls=veto_calls,
                gate_return=fired, counter_delta=counter_delta, ledger_offsets=lengths, native_records=records,
                raw_inner_return_trit=raw_return_value, value_returned_to_outer_gate=node.mem[ADDR])
            return fired

        ValidatedCopyLeases._gate_node = wrapped
        try:
            yield
        finally:
            ValidatedCopyLeases._gate_node = native


@contextmanager
def fetch_log(p, tick, writer):
    native = p._fetch_code
    assert "_fetch_code" not in vars(p)

    def fetch(node, pc):
        raw = list(node.mem[48 + 4 * pc:52 + 4 * pc])
        effective = native(node, pc)
        if node.uid == UID:
            writer.write(dict(tick=tick, uid=UID, pc=pc, word=compact(raw), raw_decode=compact(decode_code(raw)),
                              effective_decode=compact(decode_code(effective))))
        return effective

    p._fetch_code = fetch
    try:
        yield
    finally:
        del p._fetch_code


class Run:
    def __init__(self, envelope, out, arm, archived_slot_index):
        self.pool = restore(envelope)
        self.arm = arm
        self.begin = self.pool._next_tick
        self.gate = Gate(self.pool, arm)
        self.offset = {k: len(getattr(self.pool, k)) for k in LEDGERS}
        self.event_begin = self.offset["events"]
        self.out = out
        self.stack = ExitStack()
        self.checkpoints = IncrementalCheckpointWriter(out / "checkpoints", checkpoint_every=2048)
        self.checkpoints.start(self.pool, run_id="R6-protection-" + arm)
        self.phases = self.writer("phases.csv", PHASE_FIELDS)
        self.slots = self.writer("uid42_slots.csv", INSTRUCTION_FIELDS)
        self.ledger = self.writer("ledger.csv", LEDGER_FIELDS)
        self.fetch = self.writer("native_fetch.csv", GATE_FIELDS)
        self.end = self.writer("endpoints.csv", END_FIELDS)
        self.transitions = self.writer("transitions.csv", TRANSITION_FIELDS)
        self.observer = Observer(self.pool, self.phases, self.slots)
        self.observer.index = archived_slot_index
        self.previous = frame(self.pool)
        self.first_full = None
        self.last_holes = {}

    def writer(self, name, fields):
        return self.stack.enter_context(CsvStreamWriter(self.out / name, fields, flush_every=256))

    def step(self, tick):
        p = self.pool
        observer = self.observer
        with observer.hooks(), fetch_log(p, tick, self.fetch):
            if tick == TARGET and self.arm != "N":
                with self.gate.install():
                    p.step(tick)
            else:
                p.step(tick)
        observer.phase(tick, "post_tick")
        for name, start in self.offset.items():
            collection = getattr(p, name)
            self.ledger.write_rows(dict(tick=tick, ledger=name, ordinal=i, record=compact(row))
                                   for i, row in enumerate(collection[start:], start))
            self.offset[name] = len(collection)
        holes = child_holes(p)
        if holes == 0 and self.first_full is None:
            self.first_full = tick
        if tick in (636430, 636431):
            self.last_holes[str(tick)] = holes
        child, parent = p.nodes.get(CHILD), p.nodes.get(UID)
        self.end.write(dict(tick=tick, holes=compact(holes), child_exists=bool(child),
                            child_live=bool(child and child.live), word=compact(code_of(parent)),
                            register=compact(parent.reg if parent else None), source=compact(p.reg_source.get(UID))))
        if (p._next_tick - self.begin) % 2048 == 0 or p._next_tick == STOP:
            current = frame(p)
            self.transitions.write_rows(iter_transitions(self.previous, current, start_sequence=self.transitions.count))
            self.previous = current
            self.checkpoints.record(p)

    def close(self):
        self.stack.close()
        p = self.pool
        self.checkpoints.close()
        assert replay_from_manifest(self.out / "checkpoints") == capture_checkpoint(p, run_id="R6-protection-" + self.arm)
        if self.gate.audit:
            save(self.out / "gate.json", self.gate.audit)
        births = [x for x in self.observer.births if x["parent"] == UID]
        first_pc = next((row for row in csv_rows(self.out / "uid42_slots.csv")
                         if int(row["tick"]) >= TARGET and row["effective"] != "null"
                         and json.loads(row["effective"])["pc"] == PC), None)
        out = dict(arm=self.arm, bounds=[self.begin, STOP - 1], first_full_tick=self.first_full,
                   endpoint_holes=self.last_holes, births=births, Y=bool(births), first_pc3=first_pc,
                   terminal_sha256=capture_checkpoint(p, run_id="comparison")["sha256"])
        save(self.out / "result.json", out)
        return out


def compare_archive(run, raw, begin):
    result = load(raw / "result.json")
    for name in ("phases.csv", "uid42_slots.csv", "ledger.csv"):
        expected = (row for row in csv_rows(raw / name) if int(row["tick"]) >= begin)
        for a, b in zip_longest(csv_rows(run.out / name), expected):
            assert a == b, (name, a, b)
    assert len(run.observer.births) == 1
    assert all(run.observer.births[0][key] == result["birth"][key]
               for key in ("tick", "parent", "child", "generation", "slots"))
    assert run.first_full == 636431 and run.last_holes == {"636430": 1, "636431": 0}


def check_write_channels(arm):
    target_write_evidence, pc3_word_channels, native_reads = [], [], []
    for row in csv_rows(arm / "ledger.csv"):
        t, name = int(row["tick"]), row["ledger"]
        if t < TARGET:
            continue
        native = json.loads(row["record"])
        word_port = ((name in ("generic_writes", "blocks") and native["uid"] == UID)
                     or (name == "selfwrites_all" and native["writer"] == UID)
                     or (name == "copy_writes" and native["recipient"] == UID))
        if word_port:
            address = native.get("address", native.get("ptr"))
            if ADDR <= address < ADDR + 4:
                pc3_word_channels.append(row)
            if address == ADDR:
                target_write_evidence.append(row)
        if (name in ("trace", "flow_events") and native["uid"] == UID and native["pc"] == PC
                and t <= 636428):
            native_reads.append(t)
    assert native_reads == [636395, 636406, 636417, 636428]
    assert [(int(x["tick"]), x["ledger"]) for x in target_write_evidence] == [
        (TARGET, "blocks"), (636429, "selfwrites_all"), (636430, "selfwrites_all")]
    assert all(json.loads(x["record"])["old"] == json.loads(x["record"])["new"] == 0
               for x in target_write_evidence[1:])
    observed = [(int(row["tick"]), json.loads(row["word"]), json.loads(row["effective_decode"]))
                for row in csv_rows(arm / "native_fetch.csv") if TARGET <= int(row["tick"]) <= 636428
                and int(row["pc"]) == PC]
    assert observed[0][0] == 636395 and all(word == [0, 1, 0, 1] and op == [1, 1]
                                          for _, word, op in observed)
    return dict(write_channels=target_write_evidence, pc3_word_channels=pc3_word_channels,
                natural_pc3_execution_ticks=native_reads,
                natural_pc3_actual_fetches=observed)


def preflight(raw, out, envelope, marked, terminal, index):
    path = out / "preflight"
    path.mkdir(parents=True, exist_ok=False)
    n, s = [Run(envelope, path / arm, arm, index) for arm in ("N", "S")]
    inventory = method_inventory(s.pool)
    for tick in range(marked["next_tick"], STOP):
        n.step(tick)
        s.step(tick)
        compare(n.pool, s.pool)
    n_result, s_result = n.close(), s.close()
    assert n_result["terminal_sha256"] == s_result["terminal_sha256"]
    assert s.gate.audit
    for arm in (n, s):
        compare_archive(arm, raw, marked["next_tick"])
        assert capture_checkpoint(arm.pool, run_id=terminal["payload"]["run_id"]) == terminal
    checks = check_write_channels(path / "N")
    # Match the target node and pending child at the gate's original post-TTL entrance.
    saved = next(x for x in csv_rows(raw / "phases.csv")
                 if int(x["tick"]) == TARGET and x["phase"] == "post_ttl")
    nodes = {node[0]: node for node in json.loads(saved["nodes"])}
    assert s.gate.audit["before_node"] == nodes[UID]
    assert s.gate.audit["child_node"] == nodes[CHILD]
    certificate = dict(head=ANCHOR, observation_commit=ORIGINAL, cut=marked, cut_payload_sha256=envelope["sha256"],
                       matched_native_fields_ticks=STOP - marked["next_tick"],
                       archive_phase_slot_ledger_and_terminal_match=True, target_inside_gate=s.gate.audit,
                       original_endpoint=load(raw / "result.json")["birth"], **checks, **inventory)
    save(out / "preflight.json", certificate)
    print(f"PASS both hard gates: original raw phases, ordinals and endpoint match, {certificate['matched_native_fields_ticks']} N/S ticks")
    return certificate


def formal(out, envelope, index, certificate):
    assert certificate["archive_phase_slot_ledger_and_terminal_match"]
    assert certificate["cut_payload_sha256"] == envelope["sha256"]
    path = out / "formal"
    path.mkdir()
    runners = {arm: Run(envelope, path / arm, arm, index)
               for arm in ("R", "M", "V", "M_sham", "V_sham")}
    plain = restore(envelope)
    for tick in range(envelope["payload"]["next_tick"], STOP):
        for run in runners.values():
            run.step(tick)
        compare(runners["R"].pool, runners["M_sham"].pool)
        plain.step(tick)
        compare(plain, runners["V_sham"].pool)
    results = {arm: run.close() for arm, run in runners.items()}
    assert results["R"]["terminal_sha256"] == results["M_sham"]["terminal_sha256"]
    assert capture_checkpoint(plain, run_id="comparison")["sha256"] == results["V_sham"]["terminal_sha256"]
    for arm, run in runners.items():
        assert run.gate.audit
        print(arm, results[arm]["Y"], results[arm]["first_full_tick"], results[arm]["endpoint_holes"])
    save(out / "formal_results.json", results)


def main():
    assert __debug__
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("raw", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--formal", action="store_true", help="Run diagnostics only after the sealed preflight passes")
    args = parser.parse_args()
    marked, envelope, terminal = load_boundary(args.raw)
    index = sum(int(row["tick"]) < marked["next_tick"] for row in csv_rows(args.raw / "uid42_slots.csv"))
    if args.formal:
        formal(args.output, envelope, index, load(args.output / "preflight.json"))
    else:
        preflight(args.raw, args.output, envelope, marked, terminal, index)


if __name__ == "__main__":
    main()
