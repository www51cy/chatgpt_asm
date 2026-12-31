#!/usr/bin/env python3
"""Assertion tests for M8 material-mediated lifecycle candidate."""
import json, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import m8_candidate as m
import evaluate_m8_candidate as ev
import u1r
from u1r import state as st


def main():
    # Archive exact.
    ar = ev.archive_replay()
    assert ar['preimages_total'] == 320 and ar['trigger_hits'] == 0
    assert ar['inner_digest_exact'] == 320
    assert ar['legacy_observation_canonical_equal'] == 320
    assert ar['legacy_credit_equal'] == 320
    assert ar['record_false_complete_equal_no_obs'] == 320
    # Writer capacity 8-11.
    for n in (8, 9, 10, 11):
        x = ev.dense_parent_fixture(n)
        old, lo = u1r.step(x.state)
        aft, e, o = x.step(True)
        assert len([r for r in lo['accepted'] if ((1, st.M + 80), 1) in r['writes']]) == n
        assert not o['commit']['trigger'] and aft.inner_digest() == old.digest()
    # Blank entry.
    b0 = m.make_blank_origin_fixture()
    assert all(v == m.HOLE for v in b0.material) and m.recognize_units(b0.material) == []
    b1, e1, o1 = b0.step(True)
    assert [e['kind'] for e in e1] == ['M8_FORM_OLD_MATERIAL_ORIGIN']
    assert b1.material[90] == 1 and [u['base'] for u in o1['commit']['organization_final']] == [0]
    # Material-mediated formation 3/3 replacement.
    b2, e2, o2 = b1.step(True)
    f0 = [e for e in e2 if e['kind'] == 'M8_FORM'][0]['new_p']
    p0 = [e for e in e2 if e['kind'] == 'M8_PRODUCE'][0]['output_map']
    for j in range(3):
        v = list(p0); v[j] = (v[j] + 1) % 3
        af, ef, of = m.counterfactual_step(b1, product_override={0: v})
        fm = [e for e in ef if e['kind'] == 'M8_FORM'][0]
        assert fm['new_p'] != f0 and fm['reads_effective_products'][0]['actual_material'] == v
        assert any(e['kind'] == 'M8_FEEDBACK_SOURCE_INVALID' for e in ef)
    # Sustained saturation and replacement; last hole; birth.
    cur = b0
    for k in range(9):
        cur, e, o = cur.step(True)
    units = [u['base'] for u in o['commit']['organization_final']]
    assert units == [0, 12, 24, 36, 48, 60, 72]
    assert any(z['kind'] == 'M8_FORM_REPLACE' and z['base'] == 0 for z in e)
    dense = cur
    for j, v in enumerate(dense.material):
        if v == m.HOLE and j != 91:
            dense = dense.with_material_cell(j, 0)
    assert list(dense.material).count(3) == 1
    for active in (False, True):
        xw = ev.attach_old_writer(dense, 91, 1, active=active)
        ow, low = u1r.step(xw.state)
        aw, ew, oww = xw.step(True)
        assert len([z for z in ew if z['kind'] == 'M8_PRODUCE']) == 7
        assert len(m.recognize_units(aw.material)) == 7
        if active:
            assert aw.material[91] == 1 and oww['commit']['old_accepted_footprint_all_preserved']
    birth = dense
    for j, v in enumerate(birth.material):
        if v == m.HOLE:
            birth = birth.with_material_cell(j, 0)
    wb = ev.attach_old_writer(birth, 60, 0, op=(1, 1, 0, 0))
    ob, lob = u1r.step(wb.state)
    ab, eb, obb = wb.step(True)
    assert any(r['kind'] == 'SEAL' for r in lob['accepted'])
    assert ob.base.rows[1][st.S] == ab.state.base.rows[1][st.S] == 2
    assert len([z for z in eb if z['kind'] == 'M8_PRODUCE']) == 7
    assert len(m.recognize_units(ab.material)) == 7
    # Causal block / single-key restore.
    xb, ebk, _ = m.counterfactual_step(b2, block_production=(12,))
    x3, e3, _ = b2.step(True)
    assert [z['new_p'] for z in e3 if z['kind'] == 'M8_FORM'] != [
        z['new_p'] for z in ebk if z['kind'] == 'M8_FORM']
    fb, efb, _ = m.counterfactual_step(b2, block_feedback=(12,))
    rs = fb.with_material_cell(12, 1)
    assert fb.material[12] == 0 and [i for i in range(92) if fb.material[i] != rs.material[i]] == [12]
    assert fb.state.history == rs.state.history and fb.state.base.credit == rs.state.base.credit
    # Observer/checkpoint/extra provenance rejection.
    cp = json.loads(b2.checkpoint())
    cp['candidate']['provenance'] = []
    cp['sha256'] = m.sha(m.canon(cp['candidate']))
    try:
        m.M8World.restore(m.canon(cp))
    except ValueError:
        pass
    else:
        raise AssertionError('extra provenance accepted')
    aT, eT, oT = b0.step(True); aF, eF, oF = b0.step(False)
    assert aT.inner_digest() == aF.inner_digest() and aT.complete_digest() == aF.complete_digest()
    assert eF == [] and oF is None and oT is not None
    assert m.M8World.restore(b2.checkpoint()).inner_digest() == b2.inner_digest()
    r = ev.evaluate()
    assert r['status'] == 'M8_MATERIAL_LIFECYCLE_PASS', json.dumps(r['gates'], indent=2)
    assert all(r['gates'].values())
    print(json.dumps({'status': 'M8_TESTS_PASS', 'gates': len(r['gates']),
                      'archive': 320, 'writer_capacity': [8, 9, 10, 11]}, sort_keys=True))


if __name__ == '__main__':
    main()
