"""Defer one cursor advance that would copy over the active source opcode."""

from asm_core._bootstrap.isa import decode_instruction

from .u1_allocation_arc_continuity import AllocationArcContinuityPool


def source_opcode_conflict(parent, child, source, address, target):
    """Match an actual READ and a pending adjacent WRITE to the new address."""
    if (source is None or source["op"] != 1 or source["ptr"] != address
            or source["value"] != parent.reg or not 0 <= parent.pc < 11):
        return False
    source_pc = source["pc"]
    first = 48 + 4 * source_pc
    if target not in (first, first + 1) or child.mem[target] is not None:
        return False
    if decode_instruction(parent.mem, source_pc)[0] != 1:
        return False
    op, arg = decode_instruction(parent.mem, parent.pc)
    if op != 2 or arg % 2:
        return False
    other = first + int(target == first)
    if child.mem[other] is None:
        return False
    a, b = child.mem[first:first + 2]
    proposed = 3 * parent.reg + b if target == first else 3 * a + parent.reg
    return proposed != 1


class SourceCursorDeferralPool(AllocationArcContinuityPool):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.source_cursor_deferrals = []

    def _instr_loop(self, tick, order):
        def slots():
            for uid in order:
                offset = len(self.coverage_events)
                yield uid
                parent = self.nodes.get(uid)
                if parent is None or not parent.live or parent.fault or parent.halt:
                    continue
                child = self.nodes.get(parent.child)
                if child is None or child.live or child.parent != uid:
                    continue
                source = self.reg_source.get(uid)
                for event in self.coverage_events[offset:]:
                    if event["kind"] != "advance" or tuple(event["pair"]) != (uid, child.uid):
                        continue
                    address, target = event["address"], event["target"]
                    if parent.ptr != target or child.mem[address] != parent.reg:
                        continue
                    if source_opcode_conflict(parent, child, source, address, target):
                        parent.ptr = address
                        self.source_cursor_deferrals.append(dict(
                            tick=tick, pair=(uid, child.uid), address=address, target=target,
                            read_tick=source["tick"], read_pc=source["pc"],
                            next_pc=parent.pc, value=parent.reg,
                        ))

        super()._instr_loop(tick, slots())

    def profile_record(self):
        profile = super().profile_record()
        profile.update(parent_profile=profile["profile"],
                       profile="U1/G14-J/source-cursor-deferral-v1",
                       source_cursor_deferral="defer destructive adjacent WRITE over current READ opcode")
        return profile
