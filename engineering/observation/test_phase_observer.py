import unittest

from phase_observer import PhaseObserverMixin, attach_phase_sink, detach_phase_sink, PHASES


class FakeEngine:
    def __init__(self):
        self.trace = []

    def _update_states(self, tick):
        self.trace.append("state")

    def instruction_order(self, tick):
        self.trace.append("gate")
        return [0]

    def _instr_loop(self, tick, order):
        self.trace.append("isa")

    def _step(self, tick):
        self._update_states(tick)
        self.trace.append("ttl")
        self._instr_loop(tick, self.instruction_order(tick))


class FakeObserved(PhaseObserverMixin, FakeEngine):
    pass


class PhaseObserverTests(unittest.TestCase):
    def test_hooks_follow_real_method_boundaries_in_order(self):
        control = FakeObserved()
        observed = FakeObserved()
        phases = []
        attach_phase_sink(observed, lambda pool, tick, phase: phases.append((tick, phase)))
        try:
            control._step(7)
            observed._step(7)
        finally:
            detach_phase_sink(observed)
        self.assertEqual(control.trace, observed.trace)
        self.assertEqual(phases, [(7, p) for p in PHASES])

    def test_observer_adds_no_pool_instance_state(self):
        pool = FakeObserved()
        before = dict(vars(pool))
        attach_phase_sink(pool, lambda *_: None)
        try:
            pool._step(1)
        finally:
            detach_phase_sink(pool)
        self.assertEqual(vars(pool), before)


if __name__ == "__main__":
    unittest.main()
