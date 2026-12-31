#!/usr/bin/env python3
"""Assertion tests for M3 unified active candidate and archived inheritance."""
import itertools, json, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import m3_candidate as m
import evaluate_m3_active as ev
import u1r
from u1r import state as st


def main():
    # Composition is injective, fixed-point-free on all ternary maps.
    vals = [m.compose_new_map(y) for y in itertools.product(range(3), repeat=3)]
    assert len(set(vals)) == 27
    assert all(m.compose_new_map(y) != y for y in itertools.product(range(3), repeat=3))
    # Archive 320 active replay exact.
    ar = ev.archive_replay()
    assert ar['preimages_total'] == 320
    assert ar['legal_successors'] == 320
    assert ar['exact_archive_after_digest_match'] == 320
    assert ar['legacy_observation_canonical_equal'] == 320
    assert ar['legacy_history_equal'] == 320
    assert ar['legacy_credit_equal'] == 320
    assert ar['record_false_state_credit_equal_and_no_obs'] == 320
    assert ar['active_candidate_trigger_hits'] == 0
    # Unified fixture step 1.
    Y = (1, 2, 1); Z = m.compose_new_map(Y)
    x0 = m.make_fixture()
    assert m.is_candidate_state(x0.state)
    lw, lobs = u1r.step(x0.state)
    x1, e1, lo1 = x0.step(True)
    assert m.canon(lo1) == m.canon(lobs)
    assert list(x1.observe()['outputs']) == list(Y)
    assert x1.state.history == lw.history
    bP = tuple(x1.material[8:12]); bF = tuple(x1.material[12:16])
    assert m._map_of(bP) == Z and Z != Y
    assert bP != (1, 0, 0, 0) and bF == m.fword_for_map(Z, 0) and bF != (1, 0, 0, 0)
    assert x1.material[0] == 1 and x1.material[5] == 1
    assert lw.base.credit - x1.state.base.credit == 10
    # Single-key suppress source token; step 2 sustains new map Z.
    xs = x1.with_material_cell(0, 0)
    assert xs.state.history == x1.state.history
    assert xs.state.base.credit == x1.state.base.credit
    x2, e2, lo2 = xs.step(True)
    assert list(x2.observe()['outputs']) == list(Z)
    assert x2.material[8] == 1 and x2.material[0] == 0
    assert m.canon(lo2) == m.canon(u1r.step(xs.state)[1])
    assert u1r.step(xs.state)[0].base.credit - x2.state.base.credit == 6
    # 27 public outputs: every formed type differs from public Y and all distinct.
    maps = []
    for y in itertools.product(range(3), repeat=3):
        af, e, _ = m.counterfactual_step(m.make_fixture(), public_output_override=y)
        z = m._map_of(tuple(af.material[8:12]))
        assert z == m.compose_new_map(y) and z != y
        assert tuple(af.material[12:16]) == m.fword_for_map(z, 0)
        maps.append(z)
    assert len(set(maps)) == 27
    # Feedback route: override OUT selects matching unit only.
    af, e, _ = m.counterfactual_step(xs, public_output_override=Z)
    assert af.material[8] == 1 and any(k['kind'] == 'M3_FEEDBACK' and k['identity'][1] == 12 for k in e)
    af, e, _ = m.counterfactual_step(xs, public_output_override=Y)
    assert af.material[8] == 0 and af.material[0] == 1
    assert any(k['kind'] == 'M3_FEEDBACK_MISMATCH' and k['base'] == 8 for k in e)
    # Feedback block + single-key restore preserving H and credit.
    xb, eb, _ = m.counterfactual_step(xs, block_feedback=(8,))
    assert xb.material[8] == 0 and xb.material[13] == 0
    xh, _, _ = xb.step(True)
    assert all(v == 3 for v in xh.observe()['outputs'])
    xr = xh.with_material_cell(8, 1)
    assert xr.state.history == xh.state.history
    assert xr.state.base.credit == xh.state.base.credit
    xres, _, _ = xr.step(True)
    assert list(xres.observe()['outputs']) == list(Z)
    # Checkpoint identity/roundtrip/tamper.
    cp = x1.checkpoint()
    assert m.M3World.restore(cp).state.digest() == x1.state.digest()
    obj = json.loads(cp)
    for path, val in [('structure', dict(obj['candidate']['structure'], block_len=9)),
                      ('candidate_source_sha256', '0' * 64),
                      ('core_pins', [['x', '00']])]:
        bad = json.loads(cp)
        bad['candidate'][path] = val
        bad['sha256'] = m.sha(m.canon(bad['candidate']))
        try:
            m.M3World.restore(m.canon(bad))
        except ValueError:
            pass
        else:
            raise AssertionError('tamper accepted: ' + path)
    # Record noninterference.
    aT, eT, oT = x0.step(True)
    aF, eF, oF = x0.step(False)
    assert aT.state.digest() == aF.state.digest()
    assert aT.state.base.credit == aF.state.base.credit
    assert eF == [] and oF is None and oT is not None
    # Full evaluation gates all pass.
    r = ev.evaluate()
    assert r['status'] == 'M3_ACTIVE_UNIFIED_PASS', json.dumps(r['gates'], indent=2)
    assert all(r['gates'].values())
    print(json.dumps({'status': 'M3_TESTS_PASS', 'archive_preimages': 320,
                      'formation_public_outputs': 27,
                      'gates': len(r['gates'])}, sort_keys=True))


if __name__ == '__main__':
    main()
