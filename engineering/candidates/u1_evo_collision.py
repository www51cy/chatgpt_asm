"""Independent EVO prototype: native gate refusal redirects one trit proposal."""
from asm_core.bootstrap import BootstrapPool
from engineering.candidates.evo_collision import collision_update

PROFILE = "U1/G14-J/evo-collision-v1"


class EvoCollisionPool(BootstrapPool):
    def __init__(self, state, *, input_law="widened", reference=False, **kwargs):
        if input_law != "widened":
            raise ValueError("EVO v1 requires widened input")
        super().__init__(state, input_law=input_law, reference=reference, **kwargs)
        self.collision_events = []

    def _gate_node(self, n, t):
        before = len(self.blocks)
        result = super()._gate_node(n, t)
        if len(self.blocks) == before:
            return result
        if len(self.blocks) != before + 1:
            raise RuntimeError("unexpected native gate block multiplicity")
        e = self.blocks[-1]
        if result or e["uid"] != n.uid or e["tick"] != t or n.mem[e["address"]] != e["old"]:
            raise RuntimeError("unexpected native gate block identity")
        addr, value = collision_update(tuple(n.mem[:48]), e["old"], e["new"])
        old = n.mem[addr]
        n.mem[addr] = value
        self.collision_events.append(dict(tick=t, uid=n.uid, block_index=before,
            rejected_address=e["address"], rejected_old=e["old"], rejected_new=e["new"],
            address=addr, old=old, new=value))
        return result

    def profile_record(self):
        d = super().profile_record()
        d.update(parent_profile=d["profile"], profile=PROFILE,
                 configuration_matches_defaults=False,
                 collision_semantics="native blocked gate proposal -> GF3 delta to SHA suffix-selected content trit")
        return d
