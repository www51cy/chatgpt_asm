"""Matched intervention admitting an actual READ receipt to scoped delivery."""

from asm_core._bootstrap.isa import decode_instruction

from .u1_effective_source_inheritance import effective_source_address
from .u1_pending_slot_step import PendingSlotStepPool
from .u1_witnessed_writer_handoff import handoff_destination


class ReadDeliveryScopePool(PendingSlotStepPool):
    """Retain the existing scope and permit verified READ for one matched pair."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.read_scope_pair = ()

    def _scope(self, node, source):
        if (node is None or (node.uid, node.child) != tuple(self.read_scope_pair)
                or source is None or source["op"] != 1):
            return super()._scope(node, source)
        if (not node.live or node.fault or node.halt or node.uid not in self.delivery_stride
                or not self.normalize_operands or not 0 <= node.pc < 11 or not 0 <= node.ptr < 92
                or source["value"] != node.reg or node.reg not in (0, 1, 2)):
            return None
        child = self.nodes.get(node.child)
        op, arg = decode_instruction(node.mem, node.pc)
        if child is None or child.live or child.parent != node.uid or op != 2 or arg % 2:
            return None
        if effective_source_address(dict(writer=node.uid, source=source), self.trace) is None:
            return None

        pair = node.uid, child.uid
        contract = self.writer_handoffs.get(pair)
        if contract is not None:
            cursor = self.delivery_cursor.get(pair, node.ptr)
            target = handoff_destination(child.mem, cursor, self.delivery_stride[node.uid],
                                         node.reg, contract["base"], contract["word"])
            if target is not None:
                self.delivery_cursor[pair] = target
        return pair

    def profile_record(self):
        record = super().profile_record()
        record["read_scope_intervention"] = "allow observed READ receipts for one matched producer and child"
        return record
