"""Charge a recursive producer's second slot to its own pending resident."""

from .u1_witnessed_writer_handoff import WitnessedWriterHandoffPool


class PendingSlotReusePool(WitnessedWriterHandoffPool):
    """Reuse the pending child's unused execution opportunity after real delivery."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.recursive_slot_eligible = set()
        self.pending_slot_owners = {}
        self.pending_slot_events = []

    def _grant_birth_relation(self, tick, producer, child):
        super()._grant_birth_relation(tick, producer, child)
        if child in self.delivery_stride and self.delivery_counts.get((producer, child), 0):
            self.recursive_slot_eligible.add(child)

    def _after_slot(self, tick, uid, trace_offset, check_offset, source):
        offset = len(self.delivery_events)
        super()._after_slot(tick, uid, trace_offset, check_offset, source)
        if uid not in self.recursive_slot_eligible or uid in self.work_credit:
            return

        for advance in self.delivery_events[offset:]:
            parent, child = advance["pair"]
            assert parent == uid and advance["kind"] == "advance"
            # _after_slot only emits a delivery for a reciprocal pending child.
            # That resident does not execute its own ordinary slot.
            self.work_credit[uid] = 1
            self.pending_slot_owners[uid] = child
            self.pending_slot_events.append(dict(tick=tick, kind="charge", pair=(uid, child),
                                                 address=advance["address"]))

    def _prune_relation_state(self, tick):
        super()._prune_relation_state(tick)
        self.recursive_slot_eligible.intersection_update(self.delivery_stride)
        for uid, child_uid in list(self.pending_slot_owners.items()):
            parent = self.nodes.get(uid)
            child = self.nodes.get(child_uid)
            if (parent is None or child is None or child.live
                    or parent.child != child_uid or child.parent != uid):
                self.work_credit.pop(uid, None)
                del self.pending_slot_owners[uid]
                self.pending_slot_events.append(dict(tick=tick, kind="release", pair=(uid, child_uid)))

    def profile_record(self):
        record = super().profile_record()
        record.update(
            parent_profile=record["profile"],
            profile="U1/G14-J/pending-slot-reuse-v1",
            pending_slot_reuse=(
                "a native descendant of a consumed delivery relation may use its own "
                "pending child's unused slot after its first actual relation-backed write"
            ),
        )
        return record
