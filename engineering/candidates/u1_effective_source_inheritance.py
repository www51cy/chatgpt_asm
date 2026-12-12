"""Compile delivery relations from the effective address of a real supplier."""

from asm_core._bootstrap.constants import N
from asm_core._bootstrap.isa import PROGRAM_BASE

from .u1_completion_writer_continuity import CompletionWriterContinuityPool


def effective_source_address(check, trace):
    source = check["source"]
    if source is None or source["op"] not in (1, 6):
        return None
    expected = (check["writer"], source["tick"], source["pc"], source["op"], source["ptr"])
    for event in reversed(trace):
        if event["tick"] < source["tick"]:
            break
        actual = tuple(event[name] for name in ("uid", "tick", "pc", "op", "ptr"))
        if actual == expected:
            address = event["arg"] if event["op"] == 6 and event["arg"] != 8 else event["ptr"]
            return address if 0 <= address < N else None
    return None


class EffectiveSourceInheritancePool(CompletionWriterContinuityPool):
    def _update_relation_builder(self, check):
        destination = check["ptr"]
        if not PROGRAM_BASE <= destination < N:
            return
        address = effective_source_address(check, self.trace)
        normalized_source = None
        if address is not None:
            normalized_source = dict(check["source"], ptr=address)
        normalized = dict(check, source=normalized_source, actual_read=(address == destination))
        super()._update_relation_builder(normalized)

    def profile_record(self):
        profile = super().profile_record()
        profile.update(
            parent_profile=profile["profile"],
            profile="U1/G14-J/effective-source-inheritance-v1",
            source_inheritance="use a matched native READ or LOAD effective address for relation compilation",
        )
        return profile
