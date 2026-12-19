"""Read-only hooks at real G14J tick boundaries.

The mixin adds no instance attributes. Sink callbacks live in an external weak
map and are invoked only after the corresponding engine operation returns.
"""
from __future__ import annotations

from weakref import WeakKeyDictionary

_SINKS = WeakKeyDictionary()
PHASES = ("post_state_law", "post_ttl", "post_gate", "post_ISA", "post_tick")


def attach_phase_sink(pool, sink):
    if not callable(sink):
        raise TypeError("phase sink must be callable")
    _SINKS[pool] = sink


def detach_phase_sink(pool):
    _SINKS.pop(pool, None)


class PhaseObserverMixin:
    """Place before the exact engine probe class in the observer subclass MRO."""

    def _observe_phase(self, tick, phase):
        sink = _SINKS.get(self)
        if sink is not None:
            sink(self, tick, phase)

    def _update_states(self, tick):
        result = super()._update_states(tick)
        self._observe_phase(tick, "post_state_law")
        return result

    def instruction_order(self, tick):
        # FairPool._step calls instruction_order only after its TTL-removal loop.
        self._observe_phase(tick, "post_ttl")
        order = super().instruction_order(tick)
        # MutationRevivalPool's instruction_order has completed its pre-ISA gate work.
        self._observe_phase(tick, "post_gate")
        return order

    def _instr_loop(self, tick, order):
        result = super()._instr_loop(tick, order)
        self._observe_phase(tick, "post_ISA")
        return result

    def _step(self, tick):
        result = super()._step(tick)
        # This is after the complete engine tick and outer construction wrappers.
        self._observe_phase(tick, "post_tick")
        return result
