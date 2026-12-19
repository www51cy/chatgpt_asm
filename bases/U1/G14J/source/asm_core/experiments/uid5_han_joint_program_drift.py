"""Classify program differences in the Han pulse77719 two-seal chain."""
from collections import Counter

from asm_core._bootstrap.isa import decode_code
from asm_core.csv_export import write_bundle
from asm_core.experiments.uid4_guarded_input_tape import ROOT
from asm_core.experiments.uid5_han_joint_window import han_tape
from asm_core.experiments.uid7_han_early_seal_followthrough import FollowProbe

RUN = "joint_pulse_77719"
PULSE = 77719
PULSE_CHAR = "\u008e"
FIRST_SEAL = 81701
SECOND_SEAL = 86310
HORIZON = 160000
PAIRS = ((7, 8, FIRST_SEAL, "first"), (8, 9, SECOND_SEAL, "second"))


class DriftProbe(FollowProbe):
    def __init__(self, tape):
        super().__init__(tape)
        self.copy_writes = []
        self.uid_before = {}
        self.uid_after = {}

    def _instr_loop(self, tick, order):
        for uid in order:
            node = self.nodes.get(uid)
            if node is not None:
                self.uid_before[(tick, uid)] = bytes(node.mem[48:])
            child = self.nodes.get(node.child) if node is not None else None
            pc = node.pc if node is not None else None
            ptr = node.ptr if node is not None else None
            reg = node.reg if node is not None else None
            eligible = bool(node is not None and node.live and not node.halt
                            and not node.fault and 0 <= pc < 11)
            code = self._fetch_code(node, pc) if eligible else None
            op_arg = decode_code(code) if code is not None else None
            source = self.reg_source.get(uid) or {}
            write = bool(op_arg == (2, 0) and child is not None
                         and 0 <= ptr < 92 and reg is not None)
            old = child.mem[ptr] if write else None
            super()._instr_loop(tick, [uid])
            if node is not None:
                self.uid_after[(tick, uid)] = bytes(node.mem[48:])
            if write:
                self.copy_writes.append(dict(
                    tick=tick, writer=uid, recipient=child.uid, address=ptr,
                    pc=pc, op=op_arg[0], arg=op_arg[1], ptr=ptr,
                    source_tick=source.get("tick"), source_op=source.get("op"),
                    source_address=source.get("ptr") if source.get("op") == 1 else None,
                    source_value=source.get("value") if source.get("op") == 1 else None,
                    old_value=old, write_value=child.mem[ptr],
                    actual_read=bool(source.get("op") == 1 and source.get("ptr") == ptr
                                     and source.get("value") == reg)))


def value_at(memory, address):
    return memory[address - 48] if memory is not None else None


def mutation_rows(pool, parent, first_tick, seal, addresses):
    rows = []
    for event in pool.selfwrites_all:
        if (event["writer"] == parent and event["ptr"] in addresses
                and first_tick <= event["tick"] <= seal and event["changed"]):
            rows.append(dict(tick=event["tick"], uid=parent, address=event["ptr"],
                             run_id=RUN,
                             channel="selfwrite", old=event["old"], new=event["new"],
                             pc=event.get("pc")))
    for event in pool.generic_writes:
        if (event["uid"] == parent and event["address"] in addresses
                and first_tick <= event["tick"] <= seal and event["changed"]):
            rows.append(dict(tick=event["tick"], uid=parent, address=event["address"],
                             run_id=RUN,
                             channel="gate", old=event["old"], new=event["new"],
                             pc=event.get("pc")))
    return sorted(rows, key=lambda row: (row["tick"], row["address"], row["channel"]))


def classify(source_value, parent_at_read, parent_at_write, parent_at_seal,
             child_value, post_copy_mutations):
    if source_value != parent_at_read:
        return "source_read_mismatch"
    if source_value != child_value:
        return "child_write_mismatch"
    if source_value != parent_at_write:
        return "child_copied_stale_value"
    if post_copy_mutations and child_value != parent_at_seal:
        return "parent_drift_after_copy"
    return "unresolved"


def main():
    tape = list(han_tape())
    tape[PULSE] = PULSE_CHAR
    pool = DriftProbe("".join(tape))
    births = []
    reported_parent = {}
    before_seal = {}
    after_seal = {}
    observed_through = 0
    for tick in range(HORIZON):
        observed_through = tick
        before_step = {uid: bytes(node.mem[48:]) for uid, node in pool.nodes.items()
                       if node.live and all(value is not None for value in node.mem[48:])}
        start = len(pool.events)
        pool.step(tick)
        for event in pool.events[start:]:
            if event[0] != "BIRTH":
                continue
            pair = event[2:4]
            if pair not in reported_parent:
                births.append(event)
                reported_parent[pair] = before_step.get(event[2])
                before_seal[pair] = pool.uid_before.get((tick, event[2]))
                after_seal[pair] = pool.uid_after.get((tick, event[2]))
            if pair == (7, 8):
                pool.actor = 8
            elif pair == (8, 9):
                pool.actor = 9
        if any(event[2:4] == (8, 9) for event in births) and any(
                event[2:4] == (9, 10) for event in births):
            break
        if tick > 1000 and not any(node.live for node in pool.nodes.values()):
            break

    diff_rows = []
    write_rows = []
    all_mutations = []
    for parent, child, seal, label in PAIRS:
        pair = (parent, child)
        birth = next(event for event in births if event[2:4] == pair)
        parent_reported = reported_parent[pair]
        parent_before = before_seal[pair]
        parent_after = after_seal[pair]
        child_program = birth[-1]
        reported_diffs = tuple(address for address in range(48, 92)
                               if value_at(parent_reported, address)
                               != child_program[address - 48])
        actual_diffs = tuple(address for address in range(48, 92)
                             if value_at(parent_before, address)
                             != child_program[address - 48])
        addresses = set(reported_diffs) | set(actual_diffs)
        mutations = mutation_rows(pool, parent, 0, seal, addresses)
        all_mutations.extend(dict(row, seal=seal, phase=label) for row in mutations)
        for address in sorted(addresses):
            writes = [row for row in pool.copy_writes
                      if row["writer"] == parent and row["recipient"] == child
                      and row["address"] == address and row["tick"] < seal]
            final_write = max(writes, key=lambda row: row["tick"]) if writes else None
            child_value = child_program[address - 48]
            parent_at_read = (value_at(pool.uid_before.get((final_write["source_tick"], parent)),
                                       address) if final_write else None)
            parent_at_write = (value_at(pool.uid_before.get((final_write["tick"], parent)),
                                        address) if final_write else None)
            post_copy = [row for row in mutations
                         if final_write and row["tick"] > final_write["tick"]]
            parent_at_seal = value_at(parent_before, address)
            conclusion = classify(
                final_write["source_value"] if final_write else None,
                parent_at_read, parent_at_write, parent_at_seal, child_value,
                post_copy)
            diff_rows.append(dict(
                run_id=RUN, tick=seal, seal=seal, uid=child, parent=parent, phase=label,
                address=address, parent_reported_value=value_at(parent_reported, address),
                parent_at_seal=value_at(parent_before, address),
                parent_after_seal=value_at(parent_after, address),
                child_value=child_value,
                reported_diff=address in reported_diffs,
                actual_diff=address in actual_diffs,
                child_final_write_tick=final_write["tick"] if final_write else None,
                source_tick=final_write["source_tick"] if final_write else None,
                source_op=final_write["source_op"] if final_write else None,
                source_address=final_write["source_address"] if final_write else None,
                source_value=final_write["source_value"] if final_write else None,
                child_write_value=final_write["write_value"] if final_write else None,
                parent_at_source_read=parent_at_read,
                parent_at_child_write=parent_at_write,
                source_read_matches_parent=(final_write["source_value"] == parent_at_read
                                            if final_write else False),
                child_write_matches_source=(final_write["source_value"]
                                            == final_write["write_value"]
                                            if final_write else False),
                same_address_verified=(final_write["actual_read"] if final_write else False),
                post_copy_parent_mutations=len(post_copy),
                post_copy_parent_mutation_ticks="|".join(str(row["tick"]) for row in post_copy),
                post_copy_parent_mutation_channels="|".join(row["channel"] for row in post_copy),
                conclusion=conclusion))
            if final_write:
                write_rows.append(dict(
                    run_id=RUN, seal=seal, uid=child, parent=parent, phase=label,
                    tick=final_write["tick"], address=address,
                    fetch_pc=final_write["pc"], fetch_op=final_write["op"],
                    fetch_arg=final_write["arg"], ptr=final_write["ptr"],
                    source_tick=final_write["source_tick"],
                    source_op=final_write["source_op"],
                    source_address=final_write["source_address"],
                    source_value=final_write["source_value"],
                    old_value=final_write["old_value"], write_value=final_write["write_value"],
                    actual_read=final_write["actual_read"],
                    seal_child_value=child_value,
                    seal_parent_value=value_at(parent_before, address)))

    first_counts = Counter(row["conclusion"] for row in diff_rows if row["phase"] == "first")
    second_counts = Counter(row["conclusion"] for row in diff_rows if row["phase"] == "second")
    first_before_gate = sum(row["reported_diff"] for row in diff_rows if row["phase"] == "first")
    second_before_gate = sum(row["reported_diff"] for row in diff_rows if row["phase"] == "second")
    first_at_seal = sum(row["actual_diff"] for row in diff_rows if row["phase"] == "first")
    second_at_seal = sum(row["actual_diff"] for row in diff_rows if row["phase"] == "second")
    uid10_allocations = [event for event in pool.events
                         if event[0] == "ALLOC" and event[2] == 9]
    uid10_births = [event for event in pool.events
                    if event[0] == "BIRTH" and event[2] == 9]
    uid9_removal = next((row for row in pool.removed if row[1] == 9), None)
    run = dict(
        run_id=RUN, tape_sha=pool.input_tape_sha256, pulse=PULSE,
        first_seal=FIRST_SEAL, second_seal=SECOND_SEAL,
        first_diff_before_gate=first_before_gate, first_diff_at_seal=first_at_seal,
        first_parent_drift_after_copy=first_counts["parent_drift_after_copy"],
        first_child_copied_stale_value=first_counts["child_copied_stale_value"],
        first_unresolved=first_counts["unresolved"],
        second_diff_before_gate=second_before_gate, second_diff_at_seal=second_at_seal,
        second_parent_drift_after_copy=second_counts["parent_drift_after_copy"],
        second_child_copied_stale_value=second_counts["child_copied_stale_value"],
        second_unresolved=second_counts["unresolved"],
        uid10_allocations=len(uid10_allocations), uid10_births=len(uid10_births),
        first_uid10_allocation=uid10_allocations[0][1] if uid10_allocations else None,
        uid9_removed_tick=uid9_removal[0] if uid9_removal else None,
        observed_through=observed_through, accepted=False)

    assert first_before_gate == 15 and first_at_seal == 16
    assert second_before_gate == 5 and second_at_seal == 6
    assert first_counts == Counter({"parent_drift_after_copy": 16})
    assert second_counts == Counter({"parent_drift_after_copy": 6})
    assert len(uid10_allocations) == 1 and uid10_allocations[0][1] == 121701
    assert not uid10_births
    write_bundle(ROOT, dict(runs=[run], tables={
        "diff_summary": dict(columns=list(diff_rows[0]), rows=diff_rows),
        "child_writes": dict(columns=list(write_rows[0]), rows=write_rows),
        "parent_mutations": dict(columns=list(all_mutations[0]), rows=all_mutations),
    }), prefix="uid5_han_joint_program_drift_")


if __name__ == "__main__":
    main()
