"""Keep a scheduled branch executable while its pending child is complete."""

from asm_core._bootstrap.isa import decode_instruction

from .u1_address_composition import AddressCompositionPool


class CompletionDispatchPool(AddressCompositionPool):
    def _veto_gate(
        self, ordinal, tick, uid, pc, address, old, new, state_sha256, would_commit
    ):
        if super()._veto_gate(
            ordinal, tick, uid, pc, address, old, new, state_sha256, would_commit
        ):
            return True
        if not would_commit or old == new or not 0 <= pc < 11:
            return False
        opcode_start = 48 + 4 * pc
        if not opcode_start <= address < opcode_start + 2:
            return False
        parent = self.nodes[uid]
        child = self.nodes.get(parent.child)
        return (
            parent.live and not parent.halt and not parent.fault
            and child is not None and child.parent == uid and not child.live
            and all(value is not None for value in child.mem)
            and decode_instruction(parent.mem, pc)[0] == 7
        )

    def profile_record(self):
        profile = super().profile_record()
        profile.update(
            parent_profile=profile["profile"],
            profile="U1/G14-J/completion-dispatch-v1",
            completion_dispatch="preserve the scheduled BRANCH opcode of a full pending transaction",
        )
        return profile
