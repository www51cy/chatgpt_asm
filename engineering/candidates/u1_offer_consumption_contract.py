"""Independent candidate: distinguish a coverage offer from a supplied value."""
from asm_core._bootstrap.isa import decode_instruction
from .u1_allocation_arc_continuity import AllocationArcContinuityPool


class OfferConsumptionPool(AllocationArcContinuityPool):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.offer_refusals = []

    def stale_offer(self, tick, node):
        if not (node and node.live and not node.fault and not node.halt
                and self.normalize_operands and 0 <= node.pc < 11
                and 0 <= node.ptr < 92 and node.reg in (0, 1, 2)):
            return None
        child = self.nodes.get(node.child)
        key = (node.uid, node.child)
        if (child is None or child.live or child.parent != node.uid
                or key not in self.coverage_active or child.mem[node.ptr] is not None):
            return None
        op, arg = decode_instruction(node.mem, node.pc)
        source = self.reg_source.get(node.uid)
        if (op != 2 or arg % 2 or not source or source['op'] != 1
                or source['value'] != node.reg or source['ptr'] == node.ptr
                or source['tick'] >= tick - 1):
            return None
        for event in reversed(self.coverage_events):
            if event['tick'] < tick - 1:
                break
            if (event['tick'] == tick - 1 and event['kind'] == 'advance'
                    and tuple(event['pair']) == key and event['target'] == node.ptr
                    and event['address'] == source['ptr']):
                return event
        return None

    def _instr_loop(self, tick, order):
        def slots():
            for uid in order:
                node = self.nodes.get(uid)
                offer = self.stale_offer(tick, node)
                if offer is None:
                    yield uid
                    continue
                pc = node.pc
                self.active_steps[uid] += 1
                node.pc = (pc + 1) % 11
                self.offer_refusals.append(dict(tick=tick, uid=uid, child=node.child,
                    pc=pc, next_pc=node.pc, ptr=node.ptr, source=self.reg_source[uid].copy(),
                    offer=offer.copy()))
                # Explicit candidate refusal: no native WRITE, no trace or copy receipt.
        super()._instr_loop(tick, slots())

    def profile_record(self):
        profile = super().profile_record()
        profile.update(parent_profile=profile['profile'],
                       profile='U1/G14-J/offer-consumption-contract-v1',
                       offer_consumption='refuse stale READ-fed child WRITE immediately after a verified coverage offer; ordinary slot fallthrough; no cursor edit or role-specific protection')
        return profile
