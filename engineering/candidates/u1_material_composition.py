"""Compose displaced program material into an already-filled child content cell."""
from asm_core._bootstrap.isa import decode_instruction
from .u1_resource_composition import ResourceCompositionPool

PROFILE = 'U1/G14-J/material-composition-v1'

class MaterialCompositionPool(ResourceCompositionPool):
    def __init__(self, *a, **kw):
        super().__init__(*a, **kw)
        self.composition_events = []

    def _instr_loop(self, t, order):
        def slots():
            for uid in order:
                n = self.nodes.get(uid)
                key = self.active_key(n) if n and n.live and not n.halt and not n.fault and self.protection else None
                w = None
                if key is not None and 0 <= n.pc < 11 and 48 <= n.ptr < 92:
                    c = self.nodes[key[1]]
                    op, arg = decode_instruction(n.mem, n.pc)
                    a, b, z = n.mem[n.ptr], c.mem[n.ptr], c.mem[n.ptr-48]
                    s = self.reg_source.get(uid)
                    if (op == 2 and arg % 2 == 0 and a in (0,1,2) and b in (0,1,2)
                            and z in (0,1,2) and a != b and n.reg == a and s and s['op'] == 1
                            and s['ptr'] == n.ptr and s['value'] == a):
                        w = (n.ptr, a, b, z)
                yield uid
                if w is not None:
                    ptr, a, b, z = w
                    if self.nodes.get(uid) is n and self.nodes.get(c.uid) is c and c.mem[ptr] == a and c.mem[ptr-48] == z:
                        c.mem[ptr-48] = (z+b)%3
                        self.composition_events.append(dict(tick=t, uid=uid, child=c.uid, ptr=ptr,
                            incoming=a, displaced=b, address=ptr-48, old=z, new=c.mem[ptr-48]))
        super()._instr_loop(t, slots())

    def profile_record(self):
        d = super().profile_record()
        d.update(parent_profile=d['profile'], profile=PROFILE,
                 material_composition='validated repeated program transfer: native WRITE plus add displaced child trit mod3 to existing child content at ptr-48; no parent write or new storage')
        return d
