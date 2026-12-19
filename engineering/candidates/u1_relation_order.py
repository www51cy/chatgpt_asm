"""Independent candidate: material-dependent order of existing live relations."""
from asm_core.bootstrap import BootstrapPool

PROFILE = 'U1/G14-J/relation-order-v1'


def relation_order(nodes, order):
    """Stable topological sort; only current reciprocal live parent-child edges."""
    edges = []
    for uid in order:
        n = nodes[uid]
        if n.child in order and nodes[n.child].parent == uid:
            edges.append((n.child, uid) if n.mem[42] == 2 else (uid, n.child))
    pending = list(order)
    out = []
    while pending:
        ready = next((u for u in pending if not any(v == u and w in pending for w, v in edges)), None)
        if ready is None:
            raise ValueError('cyclic live relation')
        pending.remove(ready)
        out.append(ready)
    return out, edges


class RelationOrderPool(BootstrapPool):
    def __init__(self, *a, **kw):
        super().__init__(*a, **kw)
        self.order_events = []

    def instruction_order(self, t):
        native = super().instruction_order(t)
        result, edges = relation_order(self.nodes, native)
        if result != native:
            self.order_events.append(dict(tick=t, native=native, order=result, edges=edges))
        return result

    def profile_record(self):
        d = super().profile_record()
        d.update(parent_profile=d['profile'], profile=PROFILE, configuration_matches_defaults=False,
                 relation_order='post-gate reciprocal live parent-child order reversed iff parent mem[42]==2; stable topological sort')
        return d
