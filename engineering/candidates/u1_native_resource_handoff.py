"""Join a witnessed request to a native HALT and later native allocation."""

from asm_core._bootstrap.constants import K
from asm_core._bootstrap.isa import PROGRAM_BASE, decode_instruction

from .u1_witnessed_production_roles import WitnessedProductionRolesPool


class NativeResourceHandoffPool(WitnessedProductionRolesPool):
    """Keep the request's opcode while its actual producer can hand off a slot."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.native_handoff_claims = {}
        self.native_handoff_events = []

    def _veto_gate(self, ordinal, tick, uid, pc, address, old, new, state_sha256, would_commit):
        if super()._veto_gate(ordinal, tick, uid, pc, address, old, new, state_sha256, would_commit):
            return True
        claim = self.native_handoff_claims.get(uid)
        node = self.nodes.get(uid)
        if (claim is None or node is None or claim["refusal"] is None
                or not would_commit or old == new or node.child != -1
                or uid not in self.delivery_stride):
            return False
        base = PROGRAM_BASE + 4 * claim["pc"]
        if address not in (base, base + 1) or decode_instruction(node.mem, claim["pc"])[0] != 0:
            return False
        self.native_handoff_events.append(dict(
            kind="retain", tick=tick, uid=uid, pc=claim["pc"], address=address,
            old=old, new=new, ordinal=ordinal, digest=state_sha256,
        ))
        return True

    def _instr_loop(self, tick, order):
        order = list(order)
        for uid, claim in sorted(self.native_handoff_claims.items()):
            node = self.nodes.get(uid)
            if (claim["refusal"] is None or node is None or not node.live or node.child != -1
                    or uid not in self.delivery_stride or decode_instruction(node.mem, claim["pc"])[0] != 0):
                continue
            if claim["released"] is not None:
                if uid in order and not node.halt and not node.fault and len(self.nodes) < self.capacity:
                    self._redirect_handoff(tick, node, claim["pc"], "allocate", uid)
                continue
            parent = self.nodes.get(claim["parent"])
            if (claim["contribution"] is None or parent is None or parent.uid not in order
                    or not parent.live or parent.halt or parent.fault or parent.child != uid
                    or node.parent != parent.uid or len(self.nodes) != self.capacity):
                continue
            codes = [decode_instruction(parent.mem, pc) for pc in range(K)]
            if any(op == 2 and arg % 2 == 0 for op, arg in codes):
                continue
            halt_pc = next((pc for pc, (op, _) in enumerate(codes) if op == 5), None)
            if halt_pc is not None:
                self._redirect_handoff(tick, parent, halt_pc, "halt", uid)
        super()._instr_loop(tick, order)

    def _redirect_handoff(self, tick, node, pc, action, uid):
        if node.pc != pc:
            self.native_handoff_events.append(dict(
                kind="redirect", tick=tick, uid=uid, actor=node.uid,
                before_pc=node.pc, pc=pc, action=action,
            ))
            node.pc = pc

    def _step(self, tick):
        role_start = len(self.production_role_events)
        trace_start = len(self.trace)
        refusal_start = len(self.refusal_events)
        event_start = len(self.events)
        super()._step(tick)
        added = self.production_role_events[role_start:]
        for birth in (r for r in added if r["kind"] == "birth"):
            parent, child = birth["pair"]
            if child not in self.delivery_stride:
                continue
            contract = next(r for r in reversed(self.production_role_events)
                            if r["kind"] == "contract" and r["pair"] == birth["pair"])
            if len(birth["matching_cells"]) == len(contract["cells"]):
                self.native_handoff_claims[child] = dict(
                    parent=parent, pc=contract["roles"]["allocate"][1], born=tick,
                    refusal=None, contribution=None, released=None,
                )
                self.native_handoff_events.append(dict(kind="eligible", tick=tick, uid=child, parent=parent))
        for slot in self.trace[trace_start:]:
            claim = self.native_handoff_claims.get(slot["child"])
            if (claim is not None and claim["parent"] == slot["uid"] and tick > claim["born"]
                    and (slot["op"], slot["arg"]) == (2, 0)
                    and 0 <= slot["ptr"] < PROGRAM_BASE and slot["reg"] in (0, 1, 2)):
                claim["contribution"] = slot.copy()
        for refusal in self.refusal_events[refusal_start:]:
            claim = self.native_handoff_claims.get(refusal["uid"])
            if claim is not None and claim["pc"] == refusal["pc"] and claim["refusal"] is None:
                claim["refusal"] = tick
                self.native_handoff_events.append(dict(kind="request", **refusal))
        lifecycle = self.events[event_start:]
        retired = {row[2] for row in lifecycle if row[0] == "RECLAIM"}
        allocated = {row[2]: row[3] for row in lifecycle if row[0] == "ALLOC"}
        for uid, claim in list(self.native_handoff_claims.items()):
            if claim["parent"] in retired and claim["refusal"] is not None:
                claim["released"] = tick
                self.native_handoff_events.append(dict(
                    kind="release", tick=tick, uid=uid, parent=claim["parent"],
                    request_tick=claim["refusal"], contribution=claim["contribution"],
                ))
            if uid in allocated:
                self.native_handoff_events.append(dict(
                    kind="allocation", tick=tick, uid=uid, child=allocated[uid], released=claim["released"],
                ))
            if (uid not in self.nodes or uid in allocated
                    or (claim["released"] is None and claim["parent"] not in self.nodes)):
                del self.native_handoff_claims[uid]

    def profile_record(self):
        profile = super().profile_record()
        profile["native_resource_handoff"] = (
            "a witnessed allocation refusal retains only its native opcode; after the parent "
            "has actually written to the born claimant and has no current child writer, "
            "an available native HALT may reclaim the parent and serve a later native ALLOC"
        )
        return profile
