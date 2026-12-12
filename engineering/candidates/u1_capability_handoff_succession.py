"""Release a faulted direct parent only after capability handoff is expressed.

Independent §160 candidate on top of §159. A writer receipt is transferred at
native birth from the pending-pair handoff contract into one bounded child
token. The child must also hold an inherited delivery stride and actually
execute that inherited writer before a later full-capacity native ALLOC refusal
may retire its faulted direct parent. The refused ALLOC is never replayed.
"""

from .u1_witnessed_writer_handoff import WitnessedWriterHandoffPool


class CapabilityHandoffSuccessionPool(WitnessedWriterHandoffPool):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.inherited_writer_receipts = {}
        self.writer_expression = {}
        self.capability_succession_events = []

    def _prune_relation_state(self, tick):
        for pair, contract in list(self.writer_handoffs.items()):
            parent = self.nodes.get(pair[0])
            child = self.nodes.get(pair[1])
            if (parent is not None and child is not None and child.live
                    and parent.child == child.uid and child.parent == parent.uid):
                pc = (contract["base"] - 48) // 4
                receipt = dict(
                    producer=parent.uid,
                    birth_tick=child.born,
                    writer_pc=pc,
                    base=contract["base"],
                    word=tuple(contract["word"]),
                )
                self.inherited_writer_receipts[child.uid] = receipt
                self.capability_succession_events.append(dict(
                    kind="writer_receipt", tick=tick, uid=child.uid, **receipt
                ))
        super()._prune_relation_state(tick)

    def _after_slot(self, tick, uid, trace_offset, check_offset, source):
        super()._after_slot(tick, uid, trace_offset, check_offset, source)
        receipt = self.inherited_writer_receipts.get(uid)
        if receipt is None or uid in self.writer_expression:
            return
        hits = [
            event for event in self.trace[trace_offset:]
            if event.get("uid") == uid and event.get("tick") == tick
            and event.get("op") == 2 and event.get("arg") % 2 == 0
            and event.get("pc") == receipt["writer_pc"]
        ]
        if len(hits) == 1:
            hit = hits[0]
            self.writer_expression[uid] = dict(
                tick=tick, pc=hit["pc"], ptr=hit["ptr"],
                reg=hit["reg"], child=hit["child"],
            )
            self.capability_succession_events.append(dict(
                kind="writer_expression", uid=uid, **self.writer_expression[uid]
            ))

    def _step(self, tick):
        refusal_offset = len(self.refusal_events)
        super()._step(tick)
        for refusal in self.refusal_events[refusal_offset:]:
            child = self.nodes.get(refusal["uid"])
            if not (child and child.live and not child.halt and not child.fault
                    and child.child == -1 and len(self.nodes) == self.capacity):
                continue
            receipt = self.inherited_writer_receipts.get(child.uid)
            expression = self.writer_expression.get(child.uid)
            if receipt is None or expression is None:
                continue
            if child.uid not in self.delivery_stride:
                continue
            parent = self.nodes.get(child.parent)
            if not (parent and parent.live and parent.fault
                    and parent.uid == receipt["producer"]
                    and parent.child == child.uid
                    and self.active_key(parent) is None
                    and parent.uid not in self.waiting_organizations):
                continue
            birth = next(
                (event for event in reversed(self.events)
                 if event[0] == "BIRTH"
                 and tuple(event[2:4]) == (parent.uid, child.uid)),
                None,
            )
            if birth is None or birth[1] != child.born:
                continue
            if any(
                node.uid not in (parent.uid, child.uid)
                and (node.parent == parent.uid or node.child == parent.uid)
                for node in self.nodes.values()
            ):
                continue
            old_ids = sorted(self.nodes)
            event = dict(
                kind="resource_handoff",
                tick=tick,
                parent=parent.uid,
                child=child.uid,
                writer_receipt=receipt.copy(),
                writer_expression=expression.copy(),
                stride=self.delivery_stride[child.uid],
                refusal=refusal.copy(),
                old_ids=old_ids,
                new_ids=[uid for uid in old_ids if uid != parent.uid],
                occupancy_before=len(self.nodes),
                occupancy_after=len(self.nodes) - 1,
                replayed_alloc=False,
            )
            self.capability_succession_events.append(event)
            del self.nodes[parent.uid]
        self._prune_capability_state()

    def _prune_capability_state(self):
        live_ids = set(self.nodes)
        for uid in list(self.inherited_writer_receipts):
            if uid not in live_ids:
                self.inherited_writer_receipts.pop(uid, None)
                self.writer_expression.pop(uid, None)

    def profile_record(self):
        profile = super().profile_record()
        profile.update(
            parent_profile=profile["profile"],
            profile="U1/G14-J/capability-handoff-succession-v1",
            capability_handoff_succession=(
                "after a native full ALLOC refusal, retire only the faulted "
                "direct producer whose delivered writer and delivery relation "
                "are both already held by the child and whose inherited writer "
                "has been actually executed; never replay the refused ALLOC"
            ),
        )
        return profile
