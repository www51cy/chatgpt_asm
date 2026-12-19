"""§82: consume a prior active lease at the actual final child write."""
from asm_core._bootstrap.isa import decode_instruction
from .u1_resource_composition import ResourceCompositionPool

PROFILE = 'U1/G14-J/completion-relation-v1'


class CompletionRelationPool(ResourceCompositionPool):
    def __init__(self, *a, **kw):
        super().__init__(*a, **kw)
        self.completion_relation_events = []

    def _instr_loop(self, t, order):
        def ordinary_slots():
            for uid in order:
                n = self.nodes.get(uid)
                child = self.nodes.get(n.child) if n else None
                addresses = []
                if (n and n.live and not n.halt and not n.fault and
                        0 <= n.pc < 11 and 0 <= n.ptr < 92 and n.reg is not None and
                        child and not child.live and child.parent == uid and self.protection):
                    op, arg = decode_instruction(n.mem, n.pc)
                    if (op == 2 and arg % 2 == 0 and child.mem[n.ptr] is None and
                            child.mem.count(None) == 1):
                        key = self.active_key(n)
                        if key is not None:
                            addresses = sorted(self.leases.get(key, ()))
                yield uid
                if addresses and self.nodes.get(child.uid) is child and not child.live and all(v is not None for v in child.mem):
                    old = child.ptr
                    selector = sum(child.mem[i] * 3**i for i in range(5))
                    child.ptr = addresses[selector % len(addresses)]
                    self.completion_relation_events.append(dict(tick=t, uid=uid, child=child.uid,
                        addresses=addresses, selector=selector, old_ptr=old, ptr=child.ptr))
        super()._instr_loop(t, ordinary_slots())

    def profile_record(self):
        d = super().profile_record()
        d.update(parent_profile=d['profile'], profile=PROFILE,
                 completion_relation='ordinary final child WRITE consumes pre-slot active lease to set pending child ptr using completed child first five trits; native release/birth unchanged')
        return d
