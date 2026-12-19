"""Bounded displaced-material channel, separate from executable memory."""
from asm_core._bootstrap.isa import decode_instruction
from .u1_resource_composition import ResourceCompositionPool

PROFILE = 'U1/G14-J/relation-latch-v1'

class RelationLatchPool(ResourceCompositionPool):
    def __init__(self, *a, **kw):
        super().__init__(*a, **kw)
        self.relation_latch = {}
        self.latch_events = []

    def _prune(self, t):
        for key in list(self.relation_latch):
            n = self.nodes.get(key[0])
            if n is None or not n.live or self.active_key(n) != key:
                self.latch_events.append(dict(tick=t, kind='release', pair=key, token=self.relation_latch.pop(key)))

    def _instr_loop(self, t, order):
        self._prune(t)
        def slots():
            for uid in order:
                n = self.nodes.get(uid)
                key = self.active_key(n) if n and n.live and not n.halt and not n.fault and self.protection else None
                token = None
                load = False
                if key is not None and 0 <= n.pc < 11 and 0 <= n.ptr < 92:
                    c = self.nodes[key[1]]
                    op, arg = decode_instruction(n.mem, n.pc)
                    a, b = n.mem[n.ptr], c.mem[n.ptr]
                    s = self.reg_source.get(uid)
                    if (op == 2 and arg % 2 == 0 and n.ptr >= 48 and a in (0,1,2) and b in (0,1,2)
                            and a != b and n.reg == a and s and s['op'] == 1 and s['ptr'] == n.ptr and s['value'] == a):
                        token = (t, n.ptr, b, a)
                    load = op == 6 and key in self.relation_latch
                yield uid
                if token is not None and self.nodes.get(uid) is n and self.nodes.get(key[1]) is c and c.mem[token[1]] == token[3]:
                    old = self.relation_latch.get(key)
                    self.relation_latch[key] = token
                    self.latch_events.append(dict(tick=t, kind='capture', pair=key, token=token, replaced=old))
                if load and self.nodes.get(uid) is n and not n.fault:
                    token = self.relation_latch.pop(key)
                    old = n.reg
                    n.reg = token[2]
                    # LOAD is not a native same-address READ; keep op=6 and identify actual source.
                    self.reg_source[uid].update(value=n.reg, relation_token=token, relation_pair=key)
                    self.latch_events.append(dict(tick=t, kind='consume', pair=key, token=token, native_reg=old, reg=n.reg))
                self._prune(t)
        super()._instr_loop(t, slots())
        self._prune(t)

    def _step(self, t):
        super()._step(t)
        self._prune(t)

    def profile_record(self):
        d = super().profile_record()
        d.update(parent_profile=d['profile'], profile=PROFILE,
                 relation_latch='one displaced trit plus source identity per active pair, latest replaces, next ordinary LOAD consumes once; release when pair inactive; no direct program write')
        return d
