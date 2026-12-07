"""Trace the quiet history and calculate adjacent retained-product links."""
from collections import defaultdict
from copy import deepcopy
from itertools import product
from pathlib import Path

from asm_core._bootstrap.isa import decode_code
from asm_core.csv_export import write_bundle
from asm_core.experiments.nl13_content_contribution import DriftProbe, select_controls, summarize_edge
from asm_core.experiments.nl13_late_product_qualification import last_writes
from asm_core.experiments.nl13_product_followthrough import EXPECTED_SHA, fixed_tape
from asm_core.experiments.nl15_full_state_panel_audit import restore_state, snapshot_state, state_sha
from asm_core.state import flat, reference_step, unpack

ROOT = Path(__file__).resolve().parents[1] / "tests"
PREFIX = "nl18_recursive_reachability_"
HORIZON = 160_000
WINDOWS = {
    7: (76254, (1, 15), {88840: 15, 89234: 15, 89263: 1, 90067: 15}),
    9: (90132, (19, 26), {90134: 0, 117209: 0}),
}
BIRTHS = ((76254, 6, 7), (90132, 7, 9), (120351, 9, 10), (123196, 10, 11))
READ_TICK = 90134
PULSE_TICKS = (90135, 90136)
ALPHABET = "纸带连续读入，子代留下什么？A😀"
SCREEN_END = 91350
CONTENT_LINKS = ((89234, 7, 15, 9, (19,)), (117209, 9, 0, 10, (0, 1, 2)))
DIAGNOSTIC_TICKS = {link[0] for link in CONTENT_LINKS} | {76255, 90133}


class Probe(DriftProbe):
    def __init__(self, tape):
        super().__init__(tape)
        self.operands = {}
        self.birth_contents = {}
        self.checkpoints = {}
        self.pulse_states = {}
        self.screen_state_sha = None

    def _instr_loop(self, tick, order):
        for uid in order:
            if uid in WINDOWS and tick in WINDOWS[uid][2]:
                node = self.nodes[uid]
                code = tuple(node.mem[48 + 4 * node.pc:52 + 4 * node.pc])
                assert decode_code(code)[0] == 1
                assert node.ptr == WINDOWS[uid][2][tick]
                self.operands[uid, tick] = (tuple(node.mem[:48]), code)
            super()._instr_loop(tick, [uid])


def run():
    pool = Probe(fixed_tape())
    assert pool.input_tape_sha256 == EXPECTED_SHA
    for tick in range(HORIZON):
        if tick in PULSE_TICKS or tick in DIAGNOSTIC_TICKS:
            pool.pulse_states[tick] = deepcopy(snapshot_state(pool))
        if tick == SCREEN_END:
            pool.screen_state_sha = state_sha(snapshot_state(pool))
        pool.step(tick)
        for target, (born, _, _) in WINDOWS.items():
            if tick == born:
                pool.birth_contents[target] = tuple(pool.nodes[target].mem[:48])
                pool.checkpoints[target] = state_sha(snapshot_state(pool))
    return pool


def recorded_content_writes(pool, uid):
    mutations = defaultdict(list)
    for event in pool.generic_writes:
        if event["uid"] == uid and event["address"] < 48 and event.get("committed", True):
            mutations[event["tick"]].append((-1, event["address"], event["new"]))
    for event in pool.selfwrites_all:
        if event["writer"] == uid and event["ptr"] < 48:
            mutations[event["tick"]].append((uid, event["ptr"], event["new"]))
    for event in pool.copy_writes:
        if event["recipient"] == uid and event["address"] < 48:
            mutations[event["tick"]].append(
                (event["writer"], event["address"], event["write_value"]))
    return {tick: sorted(writes) for tick, writes in mutations.items()}


def project_reads(pool, uid):
    """Exhaust the nine trit pairs conditional on the observed explicit writes."""
    born, addresses, reads = WINDOWS[uid]
    initial = pool.birth_contents[uid]
    original = tuple(initial[a] for a in addresses)
    mutations = recorded_content_writes(pool, uid)
    for values in product(range(3), repeat=2):
        state = list(initial)
        for address, value in zip(addresses, values):
            state[address] = value
        for tick in range(born + 1, max(reads) + 1):
            state = list(flat(reference_step(unpack(state), pool.input_tape[tick])))
            writes = mutations.get(tick, ())
            for writer, address, value in writes:
                if writer < uid:
                    state[address] = value
            if tick in reads:
                natural, _ = pool.operands[uid, tick]
                address = reads[tick]
                if values == original:
                    assert tuple(state) == natural, (uid, tick)
                yield dict(run_id="quiet", uid=uid, birth_tick=born, checkpoint_sha=pool.checkpoints[uid],
                           birth_addresses="|".join(map(str, addresses)),
                           birth_values="".join(map(str, values)), is_natural=values == original,
                           tick=tick, address=address, natural_value=natural[address],
                           projected_value=state[address], changed=state[address] != natural[address])
            for writer, address, value in writes:
                if writer >= uid:
                    state[address] = value


def expression(pool, last):
    """Separate same-address reuse from execution of the retained program version."""
    relevant = [(write, a) for a, write in last.items() if a in (19, 26, 66, 73)]
    for write, address in sorted(relevant, key=lambda pair: pair[1]):
        assert write["source_tick"] in WINDOWS[7][2]
        assert write["source_address"] == WINDOWS[7][2][write["source_tick"]]
        assert write["source_value"] == pool.operands[7, write["source_tick"]][0][
            write["source_address"]] == write["write_value"]
        row = dict(run_id="quiet", tick=write["tick"], uid=7,
                   source_tick=write["source_tick"], source_address=write["source_address"],
                   write_tick=write["tick"], address=address, write_value=write["write_value"],
                   previous_value=write["old_value"], seal=90132)
        if address < 48:
            yield row
            continue
        overwrites = [w["tick"] for w in pool.generic_writes if w["uid"] == 9
                      and w["address"] == address and w.get("committed", True)]
        overwrites.extend(w["tick"] for w in pool.selfwrites_all
                          if w["writer"] == 9 and w["ptr"] == address)
        overwrites.extend(w["tick"] for w in pool.copy_writes
                          if w["recipient"] == 9 and w["address"] == address)
        first_overwrite = min((t for t in overwrites if t > 90132), default=HORIZON)
        pc, offset = divmod(address - 48, 4)
        fetches = [e for e in pool.trace if e["uid"] == 9 and e["pc"] == pc
                   and 90132 < e["tick"] < first_overwrite]
        row.update(first_overwrite=first_overwrite, fetches_before_overwrite=len(fetches))
        if fetches:
            first = fetches[0]
            code = list(pool.uid_before[first["tick"], 9][4 * pc:4 * pc + 4])
            assert code[offset] == write["write_value"]
            op, arg = decode_code(code)
            assert (op, arg) == (first["op"], first["arg"])
            code[offset] = write["old_value"]
            alt_op, alt_arg = decode_code(code)
            retained_uses = sum(w["source_tick"] == first["tick"] and w["source_op"] == op
                                for w in last_writes(pool, 9, 10, 120351).values())
            row.update(fetch_tick=first["tick"], op=op, arg=arg,
                       op_with_previous=alt_op, arg_with_previous=alt_arg,
                       first_fetch_result_retained=retained_uses)
        yield row


def pulse_tape(base, tick, char):
    return base[:tick] + char + base[tick + 1:]


def source_writes(pool):
    return [w for w in pool.copy_writes if w["writer"] == 9
            and w["source_tick"] == READ_TICK and w["source_op"] == 1]


def successors(pool):
    first = next((e for e in pool.events if e[0] == "BIRTH" and e[2] == 9), None)
    second = next((e for e in pool.events if first and e[0] == "BIRTH" and e[2] == first[3]), None)
    return first, second


def calculate_pulses(natural):
    """Calculate all one-character paths after the original retained fetch."""
    tape = natural.input_tape
    original_source = {t: dict(natural.pulse_states[t]["reg_source"])[9]
                       for t in PULSE_TICKS}
    assert all(source["tick"] == READ_TICK for source in original_source.values())
    for tick in PULSE_TICKS:
        state = natural.pulse_states[tick]
        checkpoint = state_sha(state)
        for char in dict.fromkeys(tape[tick] + ALPHABET):
            pool = restore_state(state, pulse_tape(tape, tick, char))
            for step in range(tick, SCREEN_END):
                pool.step(step)
            writes = source_writes(pool)
            end_hash = state_sha(snapshot_state(pool))
            if char == tape[tick]:
                reference = [w for w in source_writes(natural) if w["tick"] < SCREEN_END]
                assert writes == reference
                assert end_hash == natural.screen_state_sha
            yield dict(run_id=f"pulse_{tick}_{ord(char):x}", tick=tick, uid=9,
                       char=char, original_char=tape[tick],
                       checkpoint_sha=checkpoint, tape_sha=pool.input_tape_sha256,
                       screen_end_sha=end_hash,
                       observed_through=SCREEN_END - 1, source_writes=len(writes),
                       nonidentity_writes=sum(w["address"] != w["source_address"] for w in writes),
                       destinations="|".join(str(a) for a in sorted({w["address"] for w in writes})))


def replay_eligible(natural, rows):
    """Replay every path with a useful write from tick zero through continuation."""
    for row in rows:
        if not row["nonidentity_writes"]:
            continue
        tape = pulse_tape(natural.input_tape, row["tick"], row["char"])
        pool = DriftProbe(tape)
        for tick in range(HORIZON):
            if tick == row["tick"]:
                assert state_sha(snapshot_state(pool)) == row["checkpoint_sha"]
            pool.step(tick)
        assert pool.input_tape_sha256 == row["tape_sha"]
        assert sum(w["address"] != w["source_address"] and w["tick"] < SCREEN_END
                   for w in source_writes(pool)) == row["nonidentity_writes"]
        first, second = successors(pool)
        final = last_writes(pool, 9, first[3], first[1]) if first else {}
        retained = [w for w in source_writes(pool) if final.get(w["address"]) is w
                    and w["address"] != w["source_address"]]
        from_retained = []
        if second:
            terminal = last_writes(pool, first[3], second[3], second[1])
            addresses = {w["address"] for w in retained}
            from_retained = [w for w in terminal.values() if w["source_op"] == 1
                             and w["source_address"] in addresses
                             and w["source_address"] != w["address"]]
        yield dict(run_id=row["run_id"], tick=row["tick"], uid=9,
                   char=row["char"], tape_sha=row["tape_sha"],
                   observed_through=HORIZON - 1, first_seal=first[1] if first else None,
                   first_uid=first[3] if first else None, next_seal=second[1] if second else None,
                   retained_addresses="|".join(str(w["address"]) for w in retained),
                   further_nonidentity_address_candidates=len(from_retained))


def operand_diagnostics(natural):
    """Replace only the effective operand for one real READ, then run U1 normally."""
    for read_tick, uid, address, child, targets in CONTENT_LINKS:
        state = natural.pulse_states[read_tick]
        original = natural.operands[uid, read_tick][0][address]
        expected_seal = next(e[1] for e in natural.events
                             if e[0] == "BIRTH" and e[2:4] == (uid, child))
        for value in range(3):
            pool = restore_state(state, natural.input_tape)
            instruction_loop = pool._instr_loop
            reached = False

            def substitute(tick, order):
                nonlocal reached
                for actor in order:
                    if actor != uid:
                        instruction_loop(tick, [actor])
                        continue
                    node = pool.nodes[uid]
                    assert node.ptr == address and node.mem[address] == original
                    assert decode_code(pool._fetch_code(node, node.pc))[0] == 1
                    node.mem[address] = value
                    instruction_loop(tick, [uid])
                    assert node.reg == value
                    node.mem[address] = original
                    reached = True

            pool._instr_loop = substitute
            pool.step(read_tick)
            del pool._instr_loop
            assert reached
            for tick in range(read_tick + 1, HORIZON):
                pool.step(tick)
                if any(e[0] == "BIRTH" and e[2:4] == (uid, child) for e in pool.events):
                    break
            seal = next((e[1] for e in pool.events
                         if e[0] == "BIRTH" and e[2:4] == (uid, child)), None)
            terminal = last_writes(pool, uid, child, seal) if seal is not None else {}
            trace = {a: terminal[a] for a in targets if a in terminal
                     and terminal[a]["source_tick"] == read_tick
                     and terminal[a]["source_op"] == 1}
            residents = pool.nodes.get(child)
            if value == original:
                assert seal == expected_seal and set(trace) == set(targets)
            yield dict(run_id=f"operand_{read_tick}_{value}", tick=read_tick, uid=uid,
                       source_address=address, natural_value=original, read_operand=value,
                       checkpoint_sha=state_sha(state), observed_through=tick, child=child,
                       seal=seal, targets="|".join(map(str, targets)),
                       source_retained="|".join(map(str, trace)),
                       target_values="|".join(str(residents.mem[a]) for a in targets)
                       if seal is not None else None)


def birth_diagnostics(natural):
    """Test material inheritance with physical gates and scheduling active."""
    for read_tick, uid, source, child, targets in CONTENT_LINKS:
        born, addresses, _ = WINDOWS[uid]
        initial = natural.birth_contents[uid]
        other = select_controls(initial, addresses, set(addresses))
        state = natural.pulse_states[born + 1]
        natural_seal = next(e[1] for e in natural.events
                            if e[0] == "BIRTH" and e[2:4] == (uid, child))
        for label, edits in (("product", addresses), ("other", other)):
            pool = restore_state(state, natural.input_tape)
            for a in edits:
                pool.nodes[uid].mem[a] = (pool.nodes[uid].mem[a] + 1) % 3
            for tick in range(born + 1, natural_seal + 1):
                pool.step(tick)
            actual_read = next((e for e in pool.trace if e["uid"] == uid
                                and e["op"] == 1 and e["ptr"] == source
                                and e["tick"] == read_tick), None)
            seal = next((e[1] for e in pool.events
                         if e[0] == "BIRTH" and e[2:4] == (uid, child)), None)
            terminal = last_writes(pool, uid, child, seal) if seal is not None else {}
            retained = [str(a) for a in targets if a in terminal
                        and terminal[a]["source_tick"] == read_tick
                        and terminal[a]["source_op"] == 1]
            yield dict(run_id=f"birth_{uid}_{label}", tick=born, uid=uid,
                       edit_kind=label, edited_addresses="|".join(map(str, edits)),
                       checkpoint_sha=state_sha(state), observed_through=natural_seal,
                       original_read_tick=read_tick, original_read_reached=actual_read is not None,
                       child=child, seal=seal, source_retained="|".join(retained))


def late_input_trial(natural):
    """Solve for the two alternate READ values, then try the resulting full inputs."""
    tick, uid, address, child, targets = CONTENT_LINKS[-1]
    state = natural.pulse_states[tick]
    content = state["nodes"][[row[0] for row in state["nodes"]].index(uid)][3][:48]
    base = natural.input_tape
    expected = natural.operands[uid, tick][0][address]
    selected = {}
    rows = []
    for char in dict.fromkeys(base[tick] + ALPHABET + "".join(chr(0x4e00 + i) for i in range(53))):
        value = flat(reference_step(unpack(content), char))[address]
        pool = restore_state(state, pulse_tape(base, tick, char))
        pool.step(tick)
        read = pool.reg_source.get(uid, {})
        effective = read["value"] if (read.get("tick"), read.get("op"), read.get("ptr")) == (
            tick, 1, address) else None
        chosen = effective == value and effective != expected and effective not in selected
        if chosen:
            selected[effective] = char
        rows.append(dict(run_id="quiet", tick=tick, uid=uid, char=char,
                         projected_value=value, effective_read=effective, selected=chosen,
                         checkpoint_sha=state_sha(state)))
    trials = []
    for value, char in sorted(selected.items()):
        pool = DriftProbe(pulse_tape(base, tick, char))
        for step in range(HORIZON):
            if step == tick:
                assert state_sha(snapshot_state(pool)) == state_sha(state)
            pool.step(step)
            if step == tick:
                assert pool.reg_source[uid]["value"] == value
        first = next((e for e in pool.events if e[0] == "BIRTH" and e[2:4] == (uid, child)), None)
        second = next((e for e in pool.events if first and e[0] == "BIRTH" and e[2] == child), None)
        final = last_writes(pool, uid, child, first[1]) if first else {}
        retained = [str(a) for a in targets if a in final and final[a]["source_tick"] == tick
                    and final[a]["source_op"] == 1]
        trials.append(dict(run_id=f"late_{ord(char):x}", tick=tick, uid=uid, char=char,
                           tape_sha=pool.input_tape_sha256, read_value=value,
                           first_seal=first[1] if first else None,
                           next_seal=second[1] if second else None, retained="|".join(retained)))
    return rows, trials


def main():
    pool = run()
    births = {e[1:4]: e for e in pool.events if e[0] == "BIRTH"}
    allocations = {e[3]: e[1] for e in pool.events if e[0] == "ALLOC"}
    loads = {(e["uid"], e["tick"]): e for e in pool.trace if e["op"] == 6}
    edges = [summarize_edge(pool, "quiet", births[edge], allocations, loads)[0]
             for edge in BIRTHS]
    last = last_writes(pool, 7, 9, 90132)
    assert {a for a, w in last_writes(pool, 6, 7, 76254).items()
            if w["source_tick"] == 75092} == {1, 15}
    assert {a for a, w in last_writes(pool, 9, 10, 120351).items()
            if w["source_tick"] == 117209} == {0, 1, 2}
    observations = [r for uid in WINDOWS for r in project_reads(pool, uid)]
    transfers = list(expression(pool, last))
    pulses = list(calculate_pulses(pool))
    replays = list(replay_eligible(pool, pulses))
    diagnostics = list(operand_diagnostics(pool))
    birth_edits = list(birth_diagnostics(pool))
    symbols, late_trials = late_input_trial(pool)
    columns = list(dict.fromkeys(key for row in transfers for key in row))
    replayed = {row["run_id"] for row in replays}
    runs = [dict(run_id="quiet", tape_sha=EXPECTED_SHA, input_class="designed_tape",
                 observed_through=HORIZON - 1, direct_state_edits=0,
                 method="continuous_from_tick_zero")]
    runs.extend(dict(run_id=row["run_id"], tape_sha=row["tape_sha"],
                     input_class="designed_pulse_on_designed_tape",
                     observed_through=HORIZON - 1 if row["run_id"] in replayed else SCREEN_END - 1,
                     direct_state_edits=0, method="from_tick_zero_and_checkpoint"
                     if row["run_id"] in replayed else "restored_exact_prefix")
                for row in pulses)
    runs.extend(dict(run_id=row["run_id"], tape_sha=EXPECTED_SHA,
                     input_class="designed_tape", observed_through=row["observed_through"],
                     direct_state_edits=int(row["natural_value"] != row["read_operand"]),
                     method="matched_operand_diagnostic") for row in diagnostics)
    runs.extend(dict(run_id=row["run_id"], tape_sha=EXPECTED_SHA,
                     input_class="designed_tape", observed_through=row["observed_through"],
                     direct_state_edits=1, method="birth_material_diagnostic") for row in birth_edits)
    runs.extend(dict(run_id=row["run_id"], tape_sha=row["tape_sha"],
                     input_class="designed_pulse_on_designed_tape", observed_through=HORIZON - 1,
                     direct_state_edits=0, method="from_tick_zero")
                for row in late_trials)
    write_bundle(ROOT, dict(
        runs=runs,
        tables={
            "births": dict(columns=list(edges[0]), rows=edges),
            "reads": dict(columns=list(observations[0]), rows=observations),
            "transfers": dict(columns=columns, rows=transfers),
            "pulses": dict(columns=list(pulses[0]), rows=pulses),
            "operand_diagnostics": dict(columns=list(diagnostics[0]), rows=diagnostics),
            "birth_diagnostics": dict(columns=list(birth_edits[0]), rows=birth_edits),
            "late_symbols": dict(columns=list(symbols[0]), rows=symbols),
            "late_trials": dict(columns=list(late_trials[0]) if late_trials else [
                "run_id", "tick", "uid", "char", "tape_sha", "read_value", "first_seal",
                "next_seal", "retained"], rows=late_trials),
            "replays": dict(columns=list(replays[0]) if replays else ["run_id", "tick", "uid", "char", "tape_sha",
                            "observed_through", "first_seal", "first_uid", "next_seal",
                            "retained_addresses", "further_nonidentity_address_candidates"],
                            rows=replays),
        }), prefix=PREFIX)


if __name__ == "__main__":
    main()
