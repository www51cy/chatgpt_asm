"""Move the program cursor after an actual repeated verified transfer."""

from .u1_verified_rule_carry import VerifiedRuleCarryPool


class RepeatTransferCursorPool(VerifiedRuleCarryPool):
    def _instr_loop(self, tick, order):
        def slots():
            for uid in order:
                event_offset = len(self.address_events)
                check_offset = len(self.copy_checks)
                yield uid
                for event in self.address_events[event_offset:]:
                    previous = event.get("replaced")
                    if event["kind"] != "capture" or event["pair"][0] != uid or previous is None:
                        continue
                    token = event["token"]
                    address = token[1]
                    parent = self.nodes.get(uid)
                    if (
                        previous[1] != address or parent is None or parent.ptr != address
                        or self.active_key(parent) != event["pair"]
                        or not any(
                            check["actual_read"] and check["writer"] == uid
                            and check["recipient"] == event["pair"][1] and check["ptr"] == address
                            for check in self.copy_checks[check_offset:]
                        )
                    ):
                        continue
                    rule = parent.mem[45 + (address - 48) % 3]
                    parent.ptr = 48 + (address - 48 + 1 + rule) % 44

        super()._instr_loop(tick, slots())

    def profile_record(self):
        profile = super().profile_record()
        profile.update(
            parent_profile=profile["profile"],
            profile="U1/G14-J/repeat-transfer-cursor-v1",
            repeat_transfer_cursor="advance a repeated verified program address by 1+r modulo 44",
        )
        return profile
