"""Capability handoff followed by bounded ancestor resource succession.

§160 v2. The direct producer is preserved. After a born child has dynamically
received the witnessed writer receipt, holds an inherited delivery relation,
and has actually executed that writer, a later full-capacity native ALLOC
refusal may retire only the older faulted ancestor of that direct producer.
The refused ALLOC is never replayed.
"""

from .u1_witnessed_writer_handoff import WitnessedWriterHandoffPool


class CapabilityHandoffSuccessionPool(WitnessedWriterHandoffPool):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.inherited_writer_receipts = {}
        self.writer_expression = {}
        self.capability_succession_events = []

    def _prune_relation_state(self, tick):
        # Capture the pending-pair writer contract at the native birth boundary
        # before §159 prunes that pending-pair state.
        for pair, contract in list(self.writer_handoffs.items()):
            producer = self.nodes.get(pair[0])
            child = self.nodes.get(pair[1])
            if (producer is not None and child is not None and child.live
                    and producer.child == child.uid and child.parent == producer.uid):
                pc = (contract["base"] - 48) // 4
                receipt = dict(
                    producer=producer.uid,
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
            expression = dict(
                tick=tick, pc=hit["pc"], ptr=hit["ptr"],
                reg=hit["reg"], child=hit["child"],
            )
            self.writer_expression[uid] = expression
            self.capability_succession_events.append(
                dict(kind="writer_expression", uid=uid, **expression)
            )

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

            producer = self.nodes.get(child.parent)
            if not (producer and producer.live and producer.fault
                    and producer.uid == receipt["producer"]
                    and producer.child == child.uid
                    and self.active_key(producer) is None
                    and producer.uid not in self.waiting_organizations):
                continue

            ancestor = self.nodes.get(producer.parent)
            if not (ancestor and ancestor.live and ancestor.fault
                    and ancestor.child == producer.uid
                    and self.active_key(ancestor) is None
                    and ancestor.uid not in self.waiting_organizations):
                continue

            producer_birth = next(
                (event for event in reversed(self.events)
                 if event[0] == "BIRTH"
                 and tuple(event[2:4]) == (producer.uid, child.uid)),
                None,
            )
            ancestor_birth = next(
                (event for event in reversed(self.events)
                 if event[0] == "BIRTH"
                 and tuple(event[2:4]) == (ancestor.uid, producer.uid)),
                None,
            )
            if (producer_birth is None or producer_birth[1] != child.born
                    or ancestor_birth is None or ancestor_birth[1] != producer.born):
                continue

            # Removing the ancestor may leave producer.parent as historical identity,
            # as in existing succession candidates, but no other live node may point
            # to the retiring ancestor.
            if any(
                node.uid not in (ancestor.uid, producer.uid)
                and (node.parent == ancestor.uid or node.child == ancestor.uid)
                for node in self.nodes.values()
            ):
                continue

            old_ids = sorted(self.nodes)
            event = dict(
                kind="resource_handoff",
                tick=tick,
                retired_ancestor=ancestor.uid,
                producer=producer.uid,
                child=child.uid,
                writer_receipt=receipt.copy(),
                writer_expression=expression.copy(),
                stride=self.delivery_stride[child.uid],
                refusal=refusal.copy(),
                old_ids=old_ids,
                new_ids=[uid for uid in old_ids if uid != ancestor.uid],
                occupancy_before=len(self.nodes),
                occupancy_after=len(self.nodes) - 1,
                replayed_alloc=False,
            )
            self.capability_succession_events.append(event)
            del self.nodes[ancestor.uid]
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
            profile="U1/G14-J/capability-handoff-succession-v2",
            capability_handoff_succession=(
                "after a native full ALLOC refusal, retire only the older "
                "faulted ancestor while preserving the direct producer, and only "
                "after the child holds relation+writer receipt and actually "
                "executed the inherited writer; never replay the refused ALLOC"
            ),
        )
        return profile
