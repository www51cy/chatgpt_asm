"""Continue verified coverage via actual content-band dispatch."""

from asm_core._bootstrap.isa import decode_instruction

from .u1_verified_coverage_cursor import VerifiedCoverageCursorPool, next_empty


class FullCoverageCursorPool(VerifiedCoverageCursorPool):
    def _instr_loop(self, tick, order):
        def slots():
            for uid in order:
                parent = self.nodes.get(uid)
                child = self.nodes.get(parent.child) if parent is not None else None
                witness = None
                offset = len(self.trace)
                if (
                    parent is not None and parent.live and not parent.halt and not parent.fault
                    and 0 <= parent.pc < 11 and 0 <= parent.ptr < 48
                    and child is not None and not child.live and child.parent == uid
                ):
                    pc, address, value = parent.pc, parent.ptr, parent.reg
                    operation, argument = decode_instruction(parent.mem, pc)
                    source = self.reg_source.get(uid)
                    if (
                        operation == 2 and argument % 2 == 0 and value in (0, 1, 2)
                        and source is not None and source["op"] == 1
                        and source["ptr"] == address and source["value"] == value
                    ):
                        witness = pc, address, value
                yield uid
                if witness is None:
                    continue
                pc, address, value = witness
                if (
                    self.nodes.get(uid) is parent and self.nodes.get(child.uid) is child
                    and parent.child == child.uid and parent.pc == pc + 1
                    and not parent.fault and parent.ptr == address
                    and child.mem[address] == value
                    and any(entry["uid"] == uid and entry["op"] == 2 and entry["pc"] == pc
                            and entry["ptr"] == address and entry["child"] == child.uid
                            for entry in self.trace[offset:])
                ):
                    target = next_empty(child.mem, address, parent.mem[45 + address % 3])
                    if target is not None:
                        parent.ptr = target

        super()._instr_loop(tick, slots())

    def profile_record(self):
        profile = super().profile_record()
        profile.update(
            parent_profile=profile["profile"],
            profile="U1/G14-J/full-coverage-cursor-v1",
            content_coverage="advance only after actual content READ-fed child WRITE",
        )
        return profile
