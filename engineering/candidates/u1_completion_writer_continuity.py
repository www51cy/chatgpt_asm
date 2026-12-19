"""Preserve an actual LOAD-to-child-WRITE route during pending completion."""

from asm_core._bootstrap.isa import decode_instruction

from .u1_delivery_cursor_scope import DeliveryCursorScopePool


def valid_writer_routes(mem, witnesses):
    valid = []
    for reader, writer in sorted(witnesses):
        op, arg = decode_instruction(mem, writer)
        if decode_instruction(mem, reader)[0] == 6 and op == 2 and arg % 2 == 0:
            valid.append((reader, writer))
    return valid


class CompletionWriterContinuityPool(DeliveryCursorScopePool):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.witnessed_child_writers = {}
        self.witnessed_child_seals = {}
        self.completion_continuity_events = []

    def _completion_is_pending(self, pair):
        parent, child = (self.nodes.get(uid) for uid in pair)
        return (parent and child and parent.live and not parent.halt and not parent.fault
                and not child.live and parent.child == child.uid and child.parent == parent.uid
                and any(value is None for value in child.mem))

    def _after_slot(self, tick, uid, trace_offset, check_offset, source):
        offset = len(self.delivery_events)
        super()._after_slot(tick, uid, trace_offset, check_offset, source)
        for event in self.delivery_events[offset:]:
            pair = tuple(event["pair"])
            if not self._completion_is_pending(pair):
                continue
            writer, = [x["pc"] for x in self.trace[trace_offset:]
                       if x["uid"] == uid and x["tick"] == tick and x["op"] == 2 and x["arg"] == 0
                       and x["ptr"] == event["address"] and x["child"] == pair[1]]
            self.witnessed_child_writers.setdefault(pair, set()).add((source["pc"], writer))

    def _step(self, tick):
        offset = len(self.trace)
        super()._step(tick)
        for event in self.trace[offset:]:
            if event["op"] == 4:
                pair = event["uid"], event["child"]
                if self._completion_is_pending(pair):
                    self.witnessed_child_seals.setdefault(pair, set()).add(event["pc"])
        for pair in self.witnessed_child_writers.keys() | self.witnessed_child_seals.keys():
            if not self._completion_is_pending(pair):
                self.witnessed_child_writers.pop(pair, None)
                self.witnessed_child_seals.pop(pair, None)
                continue
            mem = self.nodes[pair[0]].mem
            if pair in self.witnessed_child_writers:
                self.witnessed_child_writers[pair] = set(valid_writer_routes(
                    mem, self.witnessed_child_writers[pair]
                ))
            if pair in self.witnessed_child_seals:
                self.witnessed_child_seals[pair] = {
                    pc for pc in self.witnessed_child_seals[pair]
                    if decode_instruction(mem, pc)[0] == 4
                }

    def _veto_gate(self, ordinal, tick, uid, pc, address, old, new, state_sha256, would_commit):
        if super()._veto_gate(ordinal,tick,uid,pc,address,old,new,state_sha256,would_commit):
            return True
        node = self.nodes.get(uid)
        if not (node and would_commit and old != new and address >= 48):
            return False
        pair = uid, node.child
        if not self._completion_is_pending(pair):
            return False
        routes = self.witnessed_child_writers.get(pair, ())
        seals = self.witnessed_child_seals.get(pair, ())
        slot = (address - 48) // 4
        if not any(slot in route for route in routes) or not any(
            decode_instruction(node.mem, seal)[0] == 4 for seal in seals
        ):
            return False
        before = valid_writer_routes(node.mem, routes)
        proposed = node.mem.copy()
        proposed[address] = new
        if not before or valid_writer_routes(proposed, before):
            return False
        self.completion_continuity_events.append(dict(
            tick=tick, pair=pair, ordinal=ordinal, gate_pc=pc, address=address,
            old=old, new=new, preserving=before, digest=state_sha256,
        ))
        return True

    def profile_record(self):
        profile = super().profile_record()
        profile.update(
            parent_profile=profile["profile"],
            profile="U1/G14-J/completion-writer-continuity-v1",
            completion_writer_continuity="retain one actual LOAD-to-child-WRITE route after an actual pending SEAL",
        )
        return profile
