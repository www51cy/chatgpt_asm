"""Preserve an active waiting arc to a verified, previously refused allocator."""

from .u1_organization_factorial import allocation_arc
from .u1_recombined_allocation_carry import RecombinedAllocationCarryPool, opcode_cells


class AllocationArcContinuityPool(RecombinedAllocationCarryPool):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.arc_continuity_events = []

    def _inherited_refused_allocator(self, uid, organization):
        denial = next(
            (event for event in reversed(self.refusal_events)
             if event["uid"] == uid and event["tick"] == organization["denied_tick"]),
            None,
        )
        birth = next(
            (event for event in reversed(self.events)
             if event[0] == "BIRTH" and event[3] == uid and event[1] < organization["denied_tick"]),
            None,
        )
        if denial is None or birth is None:
            return None
        pc = denial["pc"]
        if list(birth[5][4 * pc:4 * pc + 2]) != [0, 0]:
            return None
        transfer = [
            event for event in self.allocator_carry_events
            if tuple(event["pair"]) == (birth[2], uid) and event["tick"] <= birth[1]
            and event["kind"] in ("grant", "release")
        ]
        if len(transfer) < 2:
            return None
        grant, release = transfer[-2:]
        if (grant["kind"] == "grant" and grant["pc"] == pc
                and release["kind"] == "release" and release["reason"] == "verified_opcode"):
            return pc
        return None

    def _veto_gate(self, ordinal, tick, uid, pc, address, old, new, state_sha256, would_commit):
        if super()._veto_gate(ordinal, tick, uid, pc, address, old, new, state_sha256, would_commit):
            return True
        node = self.nodes.get(uid)
        organization = self.waiting_organizations.get(uid)
        if not (organization and self.factorial["retain"] and self._waiting(node)
                and would_commit and old != new and address >= 48):
            return False
        roles = organization["roles"]
        if (address - 48) // 4 in roles[:2]:
            return False
        allocator = self._inherited_refused_allocator(uid, organization)
        if allocator is None or allocator not in allocation_arc(node.mem, *roles):
            return False
        jump = roles[2]
        if (address - 48) // 4 != jump and address not in opcode_cells(allocator):
            return False
        proposed = node.mem.copy()
        proposed[address] = new
        if allocator in allocation_arc(proposed, *roles):
            return False
        self.arc_continuity_events.append(dict(
            tick=tick, uid=uid, allocator=allocator, roles=roles, address=address,
            old=old, new=new, ordinal=ordinal, gate_pc=pc, digest=state_sha256,
        ))
        return True

    def profile_record(self):
        profile = super().profile_record()
        profile.update(parent_profile=profile["profile"],
                       profile="U1/G14-J/allocation-arc-continuity-v1",
                       arc_continuity="preserve a verified refused allocator in an active waiting arc")
        return profile
