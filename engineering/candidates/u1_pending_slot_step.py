"""Isolation control: grant the pending child's unused slot from the step layer.

§168 keeps §166's recipient set, capacity, lifetime and extra execution
opportunity exactly, but moves the charge out of the relation hook: an
eligible producer is charged from the first tick boundary after it owns a
pending child, whether or not a real delivery advance has occurred. This is
the isolation §167 attempted inside `_after_slot`, where the relation
consumption is a precondition of the hook; here the grant is evaluated after
the whole tick, independently of any LOAD-fed child WRITE.
"""

from .u1_pending_slot_reuse import PendingSlotReusePool
from .u1_witnessed_writer_handoff import WitnessedWriterHandoffPool


class PendingSlotStepPool(PendingSlotReusePool):
    """Same extra slot, granted from `_step` on pending-child existence."""

    def _after_slot(self, tick, uid, trace_offset, check_offset, source):
        # Keep the inherited delivery/advance machinery, but never charge from
        # the relation hook (PendingSlotReusePool._after_slot).
        WitnessedWriterHandoffPool._after_slot(
            self, tick, uid, trace_offset, check_offset, source
        )

    def _step(self, tick):
        super()._step(tick)
        for uid in sorted(self.recursive_slot_eligible):
            if uid in self.work_credit:
                continue
            node = self.nodes.get(uid)
            if node is None:
                continue
            child = self.nodes.get(node.child)
            if child is None or child.live or child.parent != uid:
                continue
            self.work_credit[uid] = 1
            self.pending_slot_owners[uid] = child.uid
            self.pending_slot_events.append(dict(
                tick=tick, kind="charge", pair=(uid, child.uid),
                address=node.ptr, trigger="pending_child_step",
            ))

    def profile_record(self):
        record = super().profile_record()
        record.update(
            parent_profile=record["profile"],
            profile="U1/G14-J/pending-slot-step-v1",
            pending_slot_step=(
                "an eligible producer uses its pending child's unused slot from "
                "the first step boundary after that child exists, without any "
                "relation-backed write; state, capacity and lifetime otherwise "
                "unchanged"
            ),
        )
        return record
