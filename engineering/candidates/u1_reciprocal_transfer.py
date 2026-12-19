"""§85: reciprocal exchange at a validated repeated program transfer."""
from asm_core._bootstrap.isa import decode_instruction
from .u1_resource_composition import ResourceCompositionPool

PROFILE = 'U1/G14-J/reciprocal-transfer-v1'

class ReciprocalTransferPool(ResourceCompositionPool):
    def __init__(self, *a, **kw):
        super().__init__(*a, **kw)
        self.exchange_events = []

    def _instr_loop(self, t, order):
        def slots():
            for uid in order:
                n = self.nodes.get(uid)
                c = self.nodes.get(n.child) if n else None
                witness = None
                if (n and n.live and not n.halt and not n.fault and self.protection
                        and 0 <= n.pc < 11 and 48 <= n.ptr < 92 and c
                        and c.parent == uid and self.active_key(n) is not None):
                    op, arg = decode_instruction(n.mem,n.pc)
                    a, b = n.mem[n.ptr], c.mem[n.ptr]
                    s = self.reg_source.get(uid)
                    if (op == 2 and arg % 2 == 0 and a in (0,1,2) and b in (0,1,2)
                            and a != b and n.reg == a and s and s['op'] == 1
                            and s['ptr'] == n.ptr and s['value'] == a):
                        witness = (n.ptr, n.pc, a, b)
                yield uid
                if witness is not None:
                    ptr, pc, a, b = witness
                    if self.nodes.get(uid) is n and self.nodes.get(c.uid) is c and c.mem[ptr] == a and n.mem[ptr] == a:
                        n.mem[ptr] = b
                        self.exchange_events.append(dict(tick=t,uid=uid,child=c.uid,pc=pc,ptr=ptr,parent_before=a,child_before=b,parent_after=b,child_after=a))
        super()._instr_loop(t,slots())

    def profile_record(self):
        d = super().profile_record()
        d.update(parent_profile=d['profile'],profile=PROFILE,reciprocal_transfer='validated repeated program READ-to-child-WRITE with distinct prior child trit and equal current parent/read: exchange old child trit into parent after native write')
        return d
