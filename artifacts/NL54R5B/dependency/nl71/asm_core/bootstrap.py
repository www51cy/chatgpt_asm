"""Blank-program origin experiments using the restored historical path-b engine.

This entry always starts with 44 zero program trits. It does not install T_CODE
or a target genome. The historical law is the default; the widened law is an
explicit, separately labelled experiment and carries no reproduction guarantee.
"""
from __future__ import annotations

from functools import cached_property
from hashlib import sha256
from types import MappingProxyType

from ._bootstrap.dataflow_leases import DataflowLeasePool
from ._bootstrap.pool import _validate_trits
from ._bootstrap.state import candidate_step, reference_step
from .state import candidate_step as widened_step
from .state import reference_step as widened_reference_step

__all__ = ["BootstrapPool", "run_bootstrap"]

_MECHANISMS = MappingProxyType(dict(
    scheduler="uid", scheduler_seed=960096, mode="repair", arm="default3",
    gate_isa="simultaneous", wrap_missing=False, release_on_full=True,
    completion_entry=True, exploration_entry=False, local_next=True,
    relative_flow=True, normalize_operands=True, boundary_flag=False,
    pair_only=False, soft_failures=True, persistent=True, protection=True,
))
_LAWS = MappingProxyType({
    "historical": (candidate_step, reference_step),
    "widened": (widened_step, widened_reference_step),
})


class BootstrapPool(DataflowLeasePool):
    """A single content seed with a blank program and the original mechanisms.

    ``input_tape=None`` selects the historical 乙丙丁甲 cycle. Explicit tapes
    must cover the whole budget. ``reference=True`` uses the independent state
    formula for replay verification. ``step(t)`` and ``run()`` are supported.
    """

    def __init__(self, state, *, capacity=3, budget=60000, ttl=20000,
                 input_tape=None, input_law="historical", reference=False):
        if input_law not in _LAWS:
            raise ValueError(f"unknown input_law {input_law!r}")
        if type(reference) is not bool:
            raise ValueError("reference must be bool")
        if type(budget) is not int or budget < 0:
            raise ValueError("budget must be an int >= 0")
        # Strings are a convenient notation, but never coerce arbitrary values
        # (e.g. floats or bools) into legal trits.
        if isinstance(state, str):
            if any(c not in "012" for c in state):
                raise ValueError("state must contain only 0, 1, 2")
            state = tuple(map(int, state))
        else:
            state = tuple(state)
        _validate_trits(state, 48, "state")
        if input_tape is None:
            input_tape = ("乙丙丁甲" * ((budget + 3) // 4))[:budget]
        self.initial_state = state
        self.input_law = input_law
        self.reference = reference
        super().__init__([(state, (0,) * 44)], capacity=capacity,
                         budget=budget, ttl=ttl, input_tape=input_tape,
                         step_fn=_LAWS[input_law][int(reference)], **_MECHANISMS)

    def _step(self, t):
        # A tick can mutate memory before an interrupt. Never let step() retry
        # that partially executed tick, including after KeyboardInterrupt.
        try:
            super()._step(t)
        except BaseException:
            self._ran = True
            raise

    @cached_property
    def input_tape_sha256(self):
        """Hash the immutable explicit tape once, even in per-tick records."""
        return sha256(self.input_tape.encode("utf-8")).hexdigest()

    def profile_record(self):
        """Identify the actual engine; never label this as the P1 base."""
        mechanisms = {key: getattr(self, key) for key in _MECHANISMS}
        law, reference = "custom", None
        for name, steps in _LAWS.items():
            if self.step_fn is steps[0] or self.step_fn is steps[1]:
                law, reference = name, self.step_fn is steps[1]
                break
        return dict(
            profile="historical-bootstrap-path-b", source_pin="510d1520f",
            input_law=law, reference=reference,
            configuration_matches_defaults=mechanisms == dict(_MECHANISMS)
            and law == self.input_law and reference == self.reference,
            initial_state="".join(map(str, self.initial_state)),
            initial_program="0" * 44, capacity=self.capacity,
            budget=self.budget, ttl=self.ttl,
            input_tape_sha256=self.input_tape_sha256, **mechanisms,
        )


def run_bootstrap(state, **kwargs):
    """Run a blank-origin experiment; return its pool, events and provenance."""
    return BootstrapPool(state, **kwargs).run()
