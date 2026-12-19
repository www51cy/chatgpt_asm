"""One witnessed return across a live production edge in a saturated pool."""

from asm_core._bootstrap.constants import N
from asm_core._bootstrap.isa import PROGRAM_BASE

from .u1_effective_source_inheritance import effective_source_address
from .u1_witnessed_writer_handoff import WitnessedWriterHandoffPool


def return_address(source_address, stride):
    """Use the inherited address relation only when it lands in mutable content."""
    address = (source_address + stride) % N
    return address if address < PROGRAM_BASE else None


class ReciprocalRelationUsePool(WitnessedWriterHandoffPool):
    """Use one real childless writer slot to return a trit to its own producer."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.reciprocal_receipts = {}
        self.reciprocal_events = []

    def _prune_relation_state(self, tick):
        for (uid, child_uid), contract in self.writer_handoffs.items():
            parent = self.nodes.get(uid)
            child = self.nodes.get(child_uid)
            if (parent is None or child is None or not child.live or child.born != tick
                    or parent.child != child_uid or child.parent != uid
                    or child_uid not in self.delivery_stride):
                continue
            base = contract["base"]
            word = contract["word"]
            if tuple(child.mem[base:base + len(word)]) == word:
                self.reciprocal_receipts[child_uid] = (uid, base, word)
        super()._prune_relation_state(tick)
        for child_uid, (uid, _, _) in list(self.reciprocal_receipts.items()):
            child = self.nodes.get(child_uid)
            parent = self.nodes.get(uid)
            if (child is None or parent is None or child_uid not in self.delivery_stride
                    or child.parent != uid or parent.child != child_uid):
                del self.reciprocal_receipts[child_uid]

    def _step(self, tick):
        trace_start = len(self.trace)
        soft_start = len(self.soft_events)
        super()._step(tick)
        if not self.reciprocal_receipts or len(self.nodes) != self.capacity:
            return

        soft_slots = {(row["uid"], row["pc"]) for row in self.soft_events[soft_start:]}
        for slot in self.trace[trace_start:]:
            uid, pc = slot["uid"], slot["pc"]
            receipt = self.reciprocal_receipts.get(uid)
            if (receipt is None or (uid, pc) not in soft_slots
                    or (slot["op"], slot["arg"], slot["child"]) != (2, 0, -1)):
                continue
            parent_uid, base, word = receipt
            child = self.nodes[uid]
            parent = self.nodes[parent_uid]
            if (child.child != -1 or not parent.live or base != PROGRAM_BASE + 4 * pc
                    or tuple(child.mem[base:base + len(word)]) != word):
                continue
            source = self.reg_source.get(uid)
            value = slot["reg"]
            if not source or value not in (1, 2) or source["value"] != value or source["tick"] >= tick:
                continue
            address = effective_source_address(dict(writer=uid, source=source), self.trace)
            if address is None:
                continue
            stride = self.delivery_stride[uid]
            target = return_address(address, stride)
            if target is None:
                continue

            before = parent.mem[target]
            after = (before + value) % 3
            parent.mem[target] = after
            del self.reciprocal_receipts[uid]
            self.reciprocal_events.append(dict(
                tick=tick, sender=uid, producer=parent_uid, stride=stride, writer_pc=pc,
                source_tick=source["tick"], source_address=address, target=target,
                value=value, before=before, after=after,
            ))

    def profile_record(self):
        record = super().profile_record()
        record.update(
            parent_profile=record["profile"],
            profile="U1/G14-J/reciprocal-relation-use-v1",
            reciprocal_relation_use=(
                "first nonzero real childless writer reuses its inherited stride in the "
                "resident producer's content through one additive return per birth"
            ),
        )
        return record
