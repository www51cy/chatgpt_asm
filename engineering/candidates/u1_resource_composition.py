"""Independent §78 candidate: bounded intratick allocation deferral."""
from asm_core._bootstrap.isa import decode_instruction
from .u1_relation_order import RelationOrderPool

PROFILE = 'U1/G14-J/resource-composition-v1'


class ResourceCompositionPool(RelationOrderPool):
    def __init__(self, *a, **kw):
        super().__init__(*a, **kw)
        self.resource_events = []

    def _instr_loop(self, t, order):
        deferred = []
        for uid in order:
            n = self.nodes.get(uid)
            child = self.nodes.get(n.child) if n else None
            if (n and n.live and not n.halt and not n.fault and 0 <= n.pc < 11
                    and decode_instruction(n.mem, n.pc)[0] == 0
                    and len(self.nodes) >= self.capacity
                    and not (self.persistent and child and not child.live and child.parent == uid)):
                deferred.append(uid)
                continue
            super()._instr_loop(t, [uid])
        # Native UID priority for competing deferred slots, no extra instruction.
        for uid in sorted(deferred):
            before = len(self.nodes)
            start = len(self.events)
            super()._instr_loop(t, [uid])
            self.resource_events.append(dict(tick=t, uid=uid, occupancy=before,
                events=self.events[start:]))

    def profile_record(self):
        d = super().profile_record()
        d.update(parent_profile=d['profile'], profile=PROFILE,
                 resource_composition='full new ALLOC slots deferred once; native UID arbitration after ordinary slots; fresh native fetch')
        return d
