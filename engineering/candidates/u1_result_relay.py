"""Independent widened U1 candidate; no frozen-source edits."""
from asm_core.bootstrap import BootstrapPool
from asm_core.state import candidate_step, reference_step
from engineering.candidates.result_relay import relay_coordinates

PROFILE = "U1/G14-J/result-relay-v1"


def _finish(old, native):
    y = tuple(v[6] for v in native.base.sec)
    z, delta = relay_coordinates(old.base.T, old.rule, y)
    sec = tuple(v[:6] + (z[i],) + v[7:] for i, v in enumerate(native.base.sec))
    T = tuple((native.base.T[i] + delta[i]) % 3 for i in range(3))
    return native._replace(base=native.base._replace(sec=sec, T=T))


def relay_step(old, ch):
    return _finish(old, candidate_step(old, ch))


def relay_reference_step(old, ch):
    native = reference_step(old, ch)
    v = list(native.base.sec)
    t = list(native.base.T)
    for i in range(3):
        if old.base.T[i] == old.rule[i] == 2:
            x = native.base.sec[(i + 1) % 3][6]
            v[i] = v[i][:6] + ((v[i][6] + x) % 3,) + v[i][7:]
            t[i] = (t[i] + x) % 3
    return native._replace(base=native.base._replace(sec=tuple(v), T=tuple(t)))


class ResultRelayPool(BootstrapPool):
    def __init__(self, state, *, input_law="widened", reference=False, **kwargs):
        if input_law != "widened":
            raise ValueError("result-relay v1 supports widened input only")
        super().__init__(state, input_law=input_law, reference=reference, **kwargs)
        self.step_fn = relay_reference_step if reference else relay_step

    def profile_record(self):
        record = super().profile_record()
        record.update(parent_profile=record["profile"], profile=PROFILE,
                      input_law="widened", reference=self.reference,
                      configuration_matches_defaults=False,
                      relay_semantics="old T=r=2; snapshot y[i+1]; add to c6 and T")
        return record
