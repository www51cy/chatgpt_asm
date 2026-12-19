"""Let actual validated writes advance a pending transaction toward coverage."""

from .u1_verified_rule_carry import VerifiedRuleCarryPool


class VerifiedCoverageCursorPool(VerifiedRuleCarryPool):
    def _instr_loop(self, tick, order):
        def slots():
            for uid in order:
                offset = len(self.copy_checks)
                yield uid
                parent = self.nodes.get(uid)
                if parent is None or not parent.live:
                    continue
                child = self.nodes.get(parent.child)
                if child is None or child.live or child.parent != uid:
                    continue
                for check in self.copy_checks[offset:]:
                    if (not check["actual_read"] or check["writer"] != uid
                            or check["recipient"] != child.uid or check["ptr"] != parent.ptr):
                        continue
                    address = check["ptr"]
                    rule = parent.mem[45 + address % 3]
                    target = next_empty(child.mem, address, rule)
                    if target is not None:
                        parent.ptr = target

        super()._instr_loop(tick, slots())

    def profile_record(self):
        profile = super().profile_record()
        profile.update(
            parent_profile=profile["profile"],
            profile="U1/G14-J/verified-coverage-cursor-v1",
            coverage_cursor="verified transfer selects an empty program then content address",
        )
        return profile


def next_empty(memory, address, rule):
    """Visit each band once using a stride coprime to each band width."""
    for start, width, strides in ((48, 44, (1, 3, 5)), (0, 48, (1, 5, 7))):
        stride = strides[rule]
        for offset in range(1, width + 1):
            candidate = start + (address - start + offset * stride) % width
            if memory[candidate] is None:
                return candidate
    return None
