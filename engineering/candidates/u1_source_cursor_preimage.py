"""Compose a repeated cursor offer with one native NEXT before a READ."""

from itertools import takewhile

from asm_core._bootstrap.isa import decode_instruction

from .u1_source_cursor_deferral import SourceCursorDeferralPool


def next_read_preimage(parent, child, target):
    """Given a pending empty target, invert NEXT0 only on a successor READ."""
    if not 0 <= parent.pc < 11 or parent.ptr != target or child.mem[target] is not None:
        return None
    op, arg = decode_instruction(parent.mem, parent.pc)
    if op != 3 or arg % 3 or decode_instruction(parent.mem, (parent.pc + 1) % 11)[0] != 1:
        return None
    return (target - 1) % len(child.mem)


def records_since(events, tick):
    return takewhile(lambda event: event["tick"] >= tick, reversed(events))


class SourceCursorPreimagePool(SourceCursorDeferralPool):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.source_cursor_preimages = []

    def _handoff_offer(self, tick, parent, child):
        key = parent.uid, child.uid
        deferred = next(
            (e for e in records_since(self.source_cursor_deferrals, tick - 2)
             if e["tick"] == tick - 2 and tuple(e["pair"]) == key),
            None,
        )
        if deferred is None:
            return None
        address, target = deferred["address"], deferred["target"]
        repeated = any(
            e["tick"] == tick - 1 and e["writer"] == parent.uid and e["recipient"] == child.uid
            and e["actual_read"] and e["ptr"] == address and e["source"]["tick"] == deferred["read_tick"]
            for e in records_since(self.copy_checks, tick - 1)
        )
        if not repeated:
            return None
        offered = any(
            e["tick"] == tick - 1 and e["kind"] == "advance" and tuple(e["pair"]) == key
            and e["address"] == address and e["target"] == target
            for e in records_since(self.coverage_events, tick - 1)
        )
        return target if offered else None

    def _instr_loop(self, tick, order):
        def slots():
            for uid in order:
                parent = self.nodes.get(uid)
                plan = None
                if (parent and parent.live and not parent.fault and not parent.halt
                        and self.local_next and self.normalize_operands and not self.boundary_flag):
                    child = self.nodes.get(parent.child)
                    if child is not None and not child.live and child.parent == uid:
                        target = self._handoff_offer(tick, parent, child)
                        if target is not None:
                            before = next_read_preimage(parent, child, target)
                            if before is not None:
                                plan = target, before, parent.pc, len(self.flow_events)
                                parent.ptr = before
                yield uid
                if plan is not None:
                    target, before, pc, offset = plan
                    executed = any(
                        e["uid"] == uid and e["tick"] == tick and e["op"] == 3 and e["arg"] == 0
                        and e["pc"] == pc and e["ptr"] == before and e["next_ptr"] == target
                        for e in self.flow_events[offset:]
                    )
                    self.source_cursor_preimages.append(dict(
                        tick=tick, pair=(uid, child.uid), target=target, preimage=before,
                        next_pc=(pc + 1) % 11, next_executed=executed,
                    ))

        super()._instr_loop(tick, slots())

    def profile_record(self):
        profile = super().profile_record()
        profile.update(parent_profile=profile["profile"],
                       profile="U1/G14-J/source-cursor-preimage-v1",
                       source_cursor_preimage="invert one native NEXT before a READ to consume a repeated offer")
        return profile
