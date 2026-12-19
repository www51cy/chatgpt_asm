"""Isolation control: lend the pending child's unused slot without relation use.

§167 keeps §166's extra execution opportunity and recipient set exactly, but
removes the per-advance gate: an eligible producer is charged from the first
slot after it owns a pending child, whether or not a real delivery advance
occurred. This separates "one more execution opportunity" from "consumption of
an actual delivery relation".
"""

from .u1_pending_slot_reuse import PendingSlotReusePool
from .u1_witnessed_writer_handoff import WitnessedWriterHandoffPool


class PendingSlotUnconditionalPool(PendingSlotReusePool):
    """Same extra slot, but granted on a pending child rather than an advance."""

    def _after_slot(self, tick, uid, trace_offset, check_offset, source):
        # Keep the inherited delivery/advance machinery, skip §166's
        # advance-triggered charge (PendingSlotReusePool._after_slot).
        WitnessedWriterHandoffPool._after_slot(
            self, tick, uid, trace_offset, check_offset, source
        )
        if uid not in self.recursive_slot_eligible or uid in self.work_credit:
            return
        node = self.nodes.get(uid)
        if node is None:
            return
        child = self.nodes.get(node.child)
        if child is None or child.live or child.parent != uid:
            return
        self.work_credit[uid] = 1
        self.pending_slot_owners[uid] = child.uid
        self.pending_slot_events.append(dict(
            tick=tick, kind="charge", pair=(uid, child.uid),
            address=node.ptr, trigger="pending_child",
        ))

    def profile_record(self):
        record = super().profile_record()
        record.update(
            parent_profile=record["profile"],
            profile="U1/G14-J/pending-slot-unconditional-v1",
            pending_slot_unconditional=(
                "an eligible producer uses its pending child's unused slot from the "
                "first slot after that child exists, without requiring a real "
                "delivery advance; state, capacity and lifetime otherwise unchanged"
            ),
        )
        return record
