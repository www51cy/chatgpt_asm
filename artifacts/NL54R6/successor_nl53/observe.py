"""Observe only the approved native NL53 successor window from the archived cut."""

import argparse
from contextlib import ExitStack, contextmanager
import csv
from copy import deepcopy
from hashlib import sha256
import json
from pathlib import Path
import sys

R5B = Path(__file__).resolve().parents[2] / "NL54R5B"
sys.path.insert(0, str(R5B))
from uid41_stream import compare, frame, restore_checkpoint, start_pool, state_sha, snapshot_state
from checkpoint import capture_checkpoint, _checkpoint_sha256, _decode, _encode
from incremental_checkpoint import IncrementalCheckpointWriter, replay_from_manifest
from streaming import CsvStreamWriter
from transitions import TRANSITION_FIELDS, iter_transitions
from asm_core._bootstrap.isa import decode_code
from asm_core._bootstrap.node import Node
from asm_core.experiments.nl53_uid42_continuation import (
    S42, S43, LIMIT, TAPE, TAPE_SHA, EXPECTED_CHAIN,
)
from asm_core.experiments.uid5_han_joint_program_drift import DriftProbe
from asm_core.experiments.nl50_g2_two_stage_product_relay import seal_rows
from asm_core.state import candidate_step as widened_step

START, STOP = S42 + 1, S43 + 1
RUN_ID = "NL54-R6-NL53-UID42"
ANCHOR = "fcf37529a300fd60919ae779bdf594326a930cbe"
ARCHIVE_SHA = "bc58598c2725bda693978e82f9f6432e663b5744cebab240744c6a89158a395b"
CHECKPOINT_SHA = "3eb8b254da42b7b1f4ba85e9248d91220e9b673487563dd1f917a76055e85e38"
INTERVAL = 2048
LEDGERS = ("events", "trace", "generic_writes", "blocks", "revivals", "removed", "copy_checks",
           "copy_writes", "provenance", "selfwrites_all", "flow_events", "branches", "entries",
           "exploration_entries", "soft_events", "full_snapshots", "allocations", "wraps")
PHASE_FIELDS = ("tick", "phase", "nodes", "reg_source")
LEDGER_FIELDS = ("tick", "ledger", "ordinal", "record")
INSTRUCTION_FIELDS = ("tick", "ordinal", "before_node", "after_node", "raw_word",
                      "raw_decode", "effective", "effective_reference", "source_before",
                      "source_after", "soft_failure", "child_before", "child_after")


def compact(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def save(path, value):
    path.write_text(json.dumps(value, ensure_ascii=False, sort_keys=True, indent=2) + "\n")


def identity(text):
    return sha256(text.encode("utf-8")).hexdigest()


def bound_pool(checkpoints):
    saved = replay_from_manifest(checkpoints)
    assert saved["sha256"] == CHECKPOINT_SHA
    original = restore_checkpoint(start_pool(), saved)
    assert capture_checkpoint(original, run_id="material20") == saved
    assert original._next_tick == START
    assert original.step_fn is widened_step and type(original) is DriftProbe
    assert original.input_tape[:START] == TAPE[:START]
    assert len(TAPE) == LIMIT and identity(TAPE) == TAPE_SHA and TAPE[START:STOP] == "乙" * (STOP - START)

    historical = R5B / "consumed_history_ticks.csv"
    with historical.open(newline="") as stream:
        for row in csv.DictReader(stream):
            pass
    assert int(row["tick"]) == START - 1
    assert state_sha(snapshot_state(original)) == row["projection_sha"]
    assert original.checked == len(original.copy_checks) == int(row["trim_checks"])
    assert not original.pair_only and original.pair_checked == 0

    target = DriftProbe(TAPE)
    old_profile, new_profile = original.profile_record(), target.profile_record()
    delta = {key: [old_profile[key], val] for key, val in new_profile.items()
             if old_profile[key] != val}
    assert set(delta) == {"budget", "input_tape_sha256"}
    assert target.step_fn is original.step_fn and type(target) is type(original)
    try:
        restore_checkpoint(target, saved)
    except ValueError as error:
        assert str(error) == "target profile/configuration does not match checkpoint"
        direct_error = str(error)
    else:
        raise AssertionError("Unmodified NL52 checkpoint must reject direct NL53 restore")

    payload = deepcopy(saved["payload"])
    state = _decode(payload["pool_state"])
    differences = {"_input_tape": TAPE, "input_tape_sha256": new_profile["input_tape_sha256"],
                   "budget": new_profile["budget"]}
    for key in differences:
        assert state[key] != differences[key]
    state.update(differences)
    payload.update(run_id=RUN_ID, pool_state=_encode(state), profile_record=_encode(new_profile),
                   input_tape_sha256=TAPE_SHA)
    rebound = {"payload": payload, "sha256": _checkpoint_sha256(payload)}
    restore_checkpoint(target, rebound)
    assert capture_checkpoint(target, run_id=RUN_ID) == rebound
    assert {key for key in vars(original) if key not in ("nodes", "rng")
            and vars(original)[key] != vars(target)[key]} == set(differences)
    assert payload["nodes"] == saved["payload"]["nodes"]
    assert payload["rng_state"] == saved["payload"]["rng_state"]
    assert target.checked == len(target.copy_checks) and target._next_tick == START
    certificate = dict(input_head=ANCHOR, inherited_checkpoint_sha256=CHECKPOINT_SHA,
                       nl53_checkpoint_sha256=rebound["sha256"], raw_direct_restore_error=direct_error,
                       native_object_fields_changed=sorted(differences), profile_changes=delta,
                       prefix_characters=START, common_prefix_sha256=identity(TAPE[:START]),
                       input_sha256=TAPE_SHA, cursor=START, inherited_projection_sha256=row["projection_sha"],
                       inherited_projection_matches=True, pending_copy_checks=len(target.copy_checks[target.checked:]),
                       pair_only=target.pair_only, scheduler=target.scheduler,
                       scheduler_seed=target.scheduler_seed, full_state_equal_before_rebind=False,
                       dynamic_fields_preserved=[key for key in sorted(vars(target)) if key not in differences],
                       mro=payload["pool_mro"], step_fn=payload["step_fn_id"])
    return target, rebound, certificate


def cell(node):
    if node is None:
        return None
    return [getattr(node, name) for name in Node.__slots__]


class Observer:
    def __init__(self, pool, phases, instructions):
        self.pool = pool
        self.phases = phases
        self.instructions = instructions
        self.index = 0
        self.births = []

    def phase(self, tick, phase):
        p = self.pool
        self.phases.write(dict(tick=tick, phase=phase, nodes=compact(
            [cell(node) for _, node in sorted(p.nodes.items())]), reg_source=compact(p.reg_source)))

    @contextmanager
    def hooks(self):
        p = self.pool
        update, order, isa = p._update_states, p.instruction_order, p._instr_loop

        def state(tick):
            self.phase(tick, "pre_state")
            update(tick)
            self.phase(tick, "post_state")

        def schedule(tick):
            self.phase(tick, "post_ttl")
            ordered = order(tick)
            self.phase(tick, "post_gate")
            return ordered

        def execute(tick, nodes):
            for uid in nodes:
                if uid != 42:
                    isa(tick, [uid])
                    continue
                # DriftProbe's native outer method delegates one UID at a time in this order.
                node = p.nodes.get(uid)
                child_before = compact(cell(p.nodes.get(node.child))) if node else "null"
                before, source = compact(cell(node)), compact(p.reg_source.get(uid))
                word = tuple(node.mem[48 + 4 * node.pc:52 + 4 * node.pc]) if node and 0 <= node.pc < 11 else ()
                raw = decode_code(word) if len(word) == 4 else None
                trace_head, flow_head = len(p.trace), len(p.flow_events)
                soft_head, event_head = len(p.soft_events), len(p.events)
                isa(tick, [uid])
                entries = [("trace", trace_head + i, row) for i, row in enumerate(p.trace[trace_head:])]
                entries += [("flow_events", flow_head + i, row) for i, row in enumerate(p.flow_events[flow_head:])]
                assert len(entries) <= 1 and all(row["uid"] == uid for _, _, row in entries)
                effective = entries[0][2] if entries else None
                ref = f"{entries[0][0]}:{entries[0][1]}" if entries else ""
                updated = p.nodes.get(uid)
                self.instructions.write(dict(tick=tick, ordinal=self.index, before_node=before,
                    after_node=compact(cell(updated)), raw_word=compact(word), raw_decode=compact(raw),
                    effective=compact(effective), effective_reference=ref, source_before=source,
                    source_after=compact(p.reg_source.get(uid)), soft_failure=compact(p.soft_events[soft_head:]),
                    child_before=child_before, child_after=compact(cell(p.nodes.get(updated.child))) if updated else "null"))
                self.index += 1
                for record in p.events[event_head:]:
                    if record[0] == "BIRTH":
                        self.births.append(dict(tick=tick, parent=record[2], child=record[3],
                                               generation=record[4], slots=cell(p.nodes[record[3]])))
            self.phase(tick, "post_isa")

        overrides = {"_update_states": state, "instruction_order": schedule, "_instr_loop": execute}
        assert not overrides.keys() & vars(p).keys()
        try:
            for name, value in overrides.items():
                setattr(p, name, value)
            yield
        finally:
            for name in overrides:
                delattr(p, name)


def observe(pool, rebound, out, birth_reference):
    control = restore_checkpoint(DriftProbe(TAPE), rebound)
    cursors = {key: len(getattr(pool, key)) for key in LEDGERS}
    prior_events = len(pool.events)
    checkpoints = out / "checkpoints"
    writer = IncrementalCheckpointWriter(checkpoints, checkpoint_every=INTERVAL)
    writer.start(pool, run_id=RUN_ID)
    assert capture_checkpoint(pool, run_id=RUN_ID) == rebound
    previous = frame(pool)
    with ExitStack() as stack:
        phases = stack.enter_context(CsvStreamWriter(out / "phases.csv", PHASE_FIELDS, flush_every=512))
        ledger = stack.enter_context(CsvStreamWriter(out / "ledger.csv", LEDGER_FIELDS, flush_every=512))
        slots = stack.enter_context(CsvStreamWriter(out / "uid42_slots.csv", INSTRUCTION_FIELDS, flush_every=512))
        transitions = stack.enter_context(CsvStreamWriter(out / "transitions.csv", TRANSITION_FIELDS, flush_every=512))
        observer = Observer(pool, phases, slots)
        for tick in range(START, STOP):
            with observer.hooks():
                pool.step(tick)
            observer.phase(tick, "post_tick")
            control.step(tick)
            compare(control, pool)
            for name in cursors:
                collection = getattr(pool, name)
                start = cursors[name]
                ledger.write_rows(dict(tick=tick, ledger=name, ordinal=i, record=compact(record))
                                  for i, record in enumerate(collection[start:], start))
                cursors[name] = len(collection)
            if (pool._next_tick - START) % INTERVAL == 0 or pool._next_tick == STOP:
                current = frame(pool)
                transitions.write_rows(iter_transitions(previous, current, start_sequence=transitions.count))
                previous = current
                writer.record(pool)
                print("PASS native control through tick", tick, flush=True)
    writer.close()
    archived = replay_from_manifest(checkpoints)
    assert archived == capture_checkpoint(pool, run_id=RUN_ID) == capture_checkpoint(control, run_id=RUN_ID)
    births = [event for event in pool.events[prior_events:] if event[0] == "BIRTH"]
    assert [(t, p, c) for t, p, c in EXPECTED_CHAIN if START <= t < STOP] == [
        tuple(event[1:4]) for event in births]
    assert len(observer.births) == len(births) == 1
    seal = observer.births[0]
    program = bytes(births[0][5])
    seal["program_sha256"] = sha256(program).hexdigest()
    seal["cells_sha256"] = sha256(bytes(seal["slots"][3])).hexdigest()
    assert program == bytes(seal["slots"][3][48:])
    historical_seals, products = seal_rows(pool, "natural_suffix", START)
    assert len(historical_seals) == 1 and len(products) == 6
    assert historical_seals[0]["program_sha"] == seal["program_sha256"]
    if birth_reference:
        reference = json.loads(birth_reference.read_text())
        assert (reference["tick"], reference["parent"], reference["child"], reference["generation"]) == (
            seal["tick"], seal["parent"], seal["child"], seal["generation"])
        assert reference["program_sha256"] == seal["program_sha256"]
    else:
        reference = None
    summary = dict(bounds=[START, STOP - 1], ticks=STOP - START, phase_rows=phases.count,
                   ledger_rows=ledger.count, uid42_slot_rows=slots.count, transition_rows=transitions.count,
                   matched_unobserved_control_ticks=STOP - START, birth=seal,
                   historical_expected_product_count=6, observed_product_count=len(products),
                   historical_program_fingerprint_reference=reference,
                   historical_fingerprint_verified=reference is not None,
                   terminal_checkpoint_sha256=archived["sha256"])
    save(out / "result.json", summary)
    save(out / "products.json", products)
    print(f"PASS {STOP - START} ticks from the rebound cut, UID42->43 at {seal['tick']}, 6 historical product rows")
    print("Birth program SHA256", seal["program_sha256"], "historical independently matched:", bool(reference))


def main():
    assert __debug__
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source_arm", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--birth-reference", type=Path)
    args = parser.parse_args()
    pool, rebound, certificate = bound_pool(args.source_arm / "checkpoints")
    args.output.mkdir(parents=True, exist_ok=False)
    save(args.output / "preflight.json", certificate)
    observe(pool, rebound, args.output, args.birth_reference)


if __name__ == "__main__":
    main()
