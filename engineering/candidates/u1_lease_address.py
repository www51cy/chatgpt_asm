"""§81: an ordinary READ operand can address the existing active lease."""
from asm_core._bootstrap.isa import decode_instruction
from .u1_resource_composition import ResourceCompositionPool

PROFILE = 'U1/G14-J/lease-address-v1'


class LeaseAddressPool(ResourceCompositionPool):
    def __init__(self, *a, **kw):
        super().__init__(*a, **kw)
        self.lease_address_events = []

    def _instr_loop(self, t, order):
        # The parent consumes this generator one slot at a time, BEFORE native
        # fetch. A deferred ALLOC slot is not a second ordinary entrance.
        def prepared_order():
            for uid in order:
                n = self.nodes.get(uid)
                event = None
                if (n and n.live and not n.halt and not n.fault and
                        0 <= n.pc < 11 and 0 <= n.ptr < 92 and self.protection and
                        decode_instruction(n.mem, n.pc) == (1, 8)):
                    key = self.active_key(n)
                    addresses = sorted(self.leases.get(key, ())) if key is not None else []
                    if addresses:
                        old = n.ptr
                        n.ptr = addresses[old % len(addresses)]
                        event = dict(tick=t, uid=uid, child=n.child, pc=n.pc,
                                     old_ptr=old, ptr=n.ptr, addresses=addresses,
                                     old_value=n.mem[old], value=n.mem[n.ptr])
                yield uid
                if event is not None:
                    event.update(reg=n.reg, next_pc=n.pc)
                    self.lease_address_events.append(event)
        super()._instr_loop(t, prepared_order())

    def profile_record(self):
        d = super().profile_record()
        d.update(parent_profile=d['profile'], profile=PROFILE,
                 lease_address='ordinary READ raw8: ptr=sorted(active prior lease)[ptr mod size]; native READ and persistent pointer')
        return d
