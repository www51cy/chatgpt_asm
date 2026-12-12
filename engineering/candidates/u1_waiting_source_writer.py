"""Preserve the last source-fed child writer during a real allocation wait."""

from asm_core._bootstrap.constants import K
from asm_core._bootstrap.isa import PROGRAM_BASE, decode_instruction
from .u1_native_resource_handoff import NativeResourceHandoffPool


def child_writer(memory, pc):
    op, arg = decode_instruction(memory, pc)
    return op == 2 and arg % 2 == 0


class WaitingSourceWriterPool(NativeResourceHandoffPool):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.waiting_writer_events = []

    def _veto_gate(self, ordinal, tick, uid, pc, address, old, new, state_sha256, would_commit):
        if super()._veto_gate(ordinal, tick, uid, pc, address, old, new, state_sha256, would_commit):
            return True
        claim = self.native_handoff_claims.get(uid)
        if (not would_commit or old == new or address < PROGRAM_BASE or claim is None
                or claim["refusal"] is None):
            return False
        node = self.nodes[uid]
        slot = (address - PROGRAM_BASE) // 4
        if node.child != -1 or not child_writer(node.mem, slot):
            return False
        proposed = node.mem.copy()
        proposed[address] = new
        if any(child_writer(proposed, i) for i in range(K)):
            return False
        # The recorded READ or LOAD must have supplied this native slot.
        # reg_source is captured at slot entry, including soft writes without a child.
        witness = claim.get("writer_receipt")
        if (not witness or witness["writer"] != slot
                or decode_instruction(node.mem, witness["source"]["pc"])[0] != witness["source"]["op"]):
            return False
        self.waiting_writer_events.append(dict(tick=tick, uid=uid, address=address, old=old,
                                               new=new, ordinal=ordinal, receipt=witness.copy()))
        return True

    def _scope(self, node, source):
        if node is not None and source and source["op"] in (1, 6):
            claim = self.native_handoff_claims.get(node.uid)
            if (claim and claim["refusal"] is not None and node.child == -1 and node.live
                    and not node.fault and not node.halt and 0 <= node.pc < K
                    and source["tick"] >= claim["refusal"] and node.reg == source["value"]
                    and child_writer(node.mem, node.pc)):
                claim["writer_receipt"] = dict(writer=node.pc, tick=self._next_tick, source=source.copy())
        return super()._scope(node, source)

    def profile_record(self):
        record = super().profile_record()
        record["waiting_source_writer"] = "retain last witnessed, still source-fed child writer during matched resource wait"
        return record
