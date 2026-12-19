"""Carry a parent's existing rule through a verified program transfer."""

from .u1_address_composition import AddressCompositionPool


class VerifiedRuleCarryPool(AddressCompositionPool):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.rule_carries = []

    def _instr_loop(self, tick, order):
        def slots():
            for uid in order:
                checks = len(self.copy_checks)
                captures = len(self.address_events)
                yield uid
                for event in self.address_events[captures:]:
                    if event["kind"] != "capture" or event["pair"][0] != uid:
                        continue
                    key = event["pair"]
                    token = event["token"]
                    address = token[1]
                    parent = self.nodes.get(uid)
                    child = self.nodes.get(key[1])
                    if (
                        parent is None or child is None or self.active_key(parent) != key
                        or self.address_token.get(key) != token
                        or not any(
                            check["actual_read"] and check["writer"] == uid
                            and check["recipient"] == child.uid and check["ptr"] == address
                            for check in self.copy_checks[checks:]
                        )
                    ):
                        continue
                    rule_cell = 45 + (address - 48) % 3
                    donor = parent.mem[rule_cell]
                    before = child.mem[rule_cell]
                    if before in (0, 1, 2) and donor in (0, 1, 2) and before != donor:
                        child.mem[rule_cell] = donor
                        self.rule_carries.append((tick, key, token, rule_cell, before, donor))

        super()._instr_loop(tick, slots())

    def profile_record(self):
        profile = super().profile_record()
        profile.update(
            parent_profile=profile["profile"],
            profile="U1/G14-J/verified-rule-carry-v1",
            rule_carry="copy the parent rule selected by the verified program address",
        )
        return profile
