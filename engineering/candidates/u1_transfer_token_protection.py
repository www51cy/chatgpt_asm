"""Use the current verified-transfer token in both protection and NEXT."""
from .u1_address_composition import AddressCompositionPool


class TransferTokenProtectionPool(AddressCompositionPool):
    """Veto a changing gate proposal at the active token's source address."""

    def _veto_gate(self, ordinal, tick, uid, pc, address, old, new, state_sha256,
                   would_commit):
        if super()._veto_gate(
            ordinal, tick, uid, pc, address, old, new, state_sha256, would_commit
        ):
            return True
        if not self.protection or not would_commit or old == new:
            return False
        token = self.address_token.get(self.active_key(self.nodes[uid]))
        return token is not None and token[1] == address

    def profile_record(self):
        profile = super().profile_record()
        profile.update(
            parent_profile=profile["profile"],
            profile="U1/G14-J/transfer-token-protection-v1",
            transfer_token_protection="veto changing gate writes at active token address",
        )
        return profile
