"""Keep the inherited delivery pointer local to a real LOAD-fed child WRITE."""

from asm_core._bootstrap.isa import decode_instruction

from .u1_recursive_delivery import RecursiveDeliveryPool


class DeliveryCursorScopePool(RecursiveDeliveryPool):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.delivery_cursor = {}
        self.cursor_scope_events = []

    def _scope(self, node, source):
        if (node is None or not node.live or node.fault or node.halt
                or node.uid not in self.delivery_stride or not self.normalize_operands
                or not 0 <= node.pc < 11 or not 0 <= node.ptr < 92
                or source is None or source["op"] != 6 or source["value"] != node.reg):
            return None
        op, arg = decode_instruction(node.mem, node.pc)
        if op != 2 or arg % 2:
            return None
        child = self.nodes.get(node.child)
        return (node.uid, child.uid) if child and not child.live and child.parent == node.uid else None

    def _instr_loop(self, tick, order):
        base_order = list(order)

        def one(uid, extra):
            trace_offset = len(self.trace)
            check_offset = len(self.copy_checks)
            source = self.reg_source.get(uid)
            source = source.copy() if isinstance(source, dict) else source
            node = self.nodes.get(uid)
            pair = self._scope(node, source)
            if pair is not None:
                native_ptr = node.ptr
                address = self.delivery_cursor.get(pair, native_ptr)
                node.ptr = address
                delivery_offset = len(self.delivery_events)
            yield uid
            if pair is not None:
                assert self.nodes.get(uid) is node and node.ptr == address
                self._after_slot(tick, uid, trace_offset, check_offset, source)
                advances = self.delivery_events[delivery_offset:]
                if advances:
                    event, = advances
                    assert event["kind"] == "advance" and tuple(event["pair"]) == pair
                    self.delivery_cursor[pair] = event["target"]
                    self.cursor_scope_events.append(dict(
                        tick=tick, pair=pair, native_ptr=native_ptr, address=address,
                        next_delivery_ptr=event["target"],
                    ))
                node.ptr = native_ptr
            else:
                for check in self.copy_checks[check_offset:]:
                    if check.get("writer") == uid:
                        self._update_relation_builder(check)
            if extra:
                hits = any(entry.get("uid") == uid and entry.get("tick") == tick
                           for entry in self.trace[trace_offset:])
                self.work_events.append(dict(
                    kind="spend", tick=tick, uid=uid,
                    credit=self.work_credit.get(uid, 0), executed=hits,
                ))

        def slots():
            for uid in base_order:
                yield from one(uid, False)
            for uid in sorted(self.work_credit):
                node = self.nodes.get(uid)
                child = self.nodes.get(node.child) if node is not None else None
                if (node is None or not node.live or node.halt or node.fault
                        or child is None or child.live or child.parent != uid):
                    continue
                yield from one(uid, True)

        super(RecursiveDeliveryPool, self)._instr_loop(tick, slots())

    def _prune_relation_state(self, tick):
        super()._prune_relation_state(tick)
        for key in list(self.delivery_cursor):
            parent, child = (self.nodes.get(u) for u in key)
            if (parent is None or child is None or not parent.live or child.live
                    or parent.child != child.uid or child.parent != parent.uid):
                del self.delivery_cursor[key]

    def profile_record(self):
        profile = super().profile_record()
        profile.update(
            parent_profile=profile["profile"],
            profile="U1/G14-J/delivery-cursor-scope-v1",
            delivery_cursor_scope="use an independent stride cursor in actual LOAD-fed child writes",
        )
        return profile
