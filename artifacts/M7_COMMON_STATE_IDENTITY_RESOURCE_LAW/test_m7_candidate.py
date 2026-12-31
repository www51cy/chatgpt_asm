#!/usr/bin/env python3
"""Assertion tests for M7 stateless common-state/resource-closed candidate."""
import json, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import m7_candidate as m
import evaluate_m7_candidate as ev
import u1r
from u1r import state as st


def main():
    # Archive exact 320 replay.
    ar = ev.archive_replay()
    assert ar['preimages_total'] == 320 and ar['trigger_hits'] == 0
    assert ar['inner_digest_exact'] == 320
    assert ar['legacy_observation_canonical_equal'] == 320
    assert ar['legacy_credit_equal'] == 320
    assert ar['record_false_complete_equal_no_obs'] == 320
    # Writer capacity all frozen-legal 8/9/10/11 exact.
    for n in (8, 9, 10, 11):
        x = ev.dense_parent_fixture(n)
        old, lo = u1r.step(x.state)
        aft, e, o = x.step(True)
        aftf, ef, of = x.step(False)
        assert len([r for r in lo['accepted'] if ((1, st.M + 80), 1) in r['writes']]) == n
        assert not o['commit']['trigger']
        assert aft.inner_digest() == old.digest()
        assert aftf.inner_digest() == aft.inner_digest() and ef == [] and of is None
        assert o['commit']['old_accepted_footprint_all_preserved']
    # Blank-original entry via real old program-half write; negative controls.
    x0 = m.make_blank_origin_fixture()
    assert all(v == m.HOLE for v in x0.material)
    assert m.recognize_units(x0.material) == []
    x1, e1, o1 = x0.step(True)
    assert o1['commit']['trigger'] and o1['commit']['blank_origin_pre_state']
    assert [e['kind'] for e in e1] == ['M7_FORM_OLD_MATERIAL_ORIGIN']
    assert x1.material[90] == 1
    assert [u['base'] for u in o1['commit']['organization_final']] == [0]
    xno = ev.attach_old_writer(x0, 90, 1, active=False)
    noa, eno, ono = xno.step(True)
    assert not ono['commit']['trigger'] and eno == []
    assert noa.inner_digest() == u1r.step(xno.state)[0].digest()
    x2, e2, o2 = x1.step(True)
    assert [u['base'] for u in o2['commit']['organization_final']] == [0, 12]
    assert [e['kind'] for e in e2] == ['M7_PRODUCE', 'M7_FORM', 'M7_FEEDBACK']
    x3, e3, o3 = x2.step(True)
    assert [u['base'] for u in o3['commit']['organization_final']] == [0, 12, 24]
    # Saturation continues maintenance within fixed frozen state.
    cur = x0
    for k in range(1, 10):
        cur, e, o = cur.step(True)
        if k == 9:
            units = [u['base'] for u in o['commit']['organization_final']]
            assert len(units) == 7
            assert [z['base'] for z in e if z['kind'] == 'M7_PRODUCE'] == units
            assert [z['base'] for z in e if z['kind'] == 'M7_FEEDBACK'] == units
            assert sorted(cur.complete_image().keys()) == ['inner']
    # High tick no seq cap.
    rows = x1.state.base.rows
    hb = st.World('compat', rows, 1000000, x1.state.base.tape,
                  min(x1.state.base.cursor, len(x1.state.base.tape)), st.GRANT)
    high = m.M7World(st.HistoryWorld(hb, rows))
    oldh, _ = u1r.step(high.state)
    afth, eh, oh = high.step(True)
    assert afth.tick == oldh.base.tick == 1000001
    assert sorted(afth.complete_image().keys()) == ['inner']
    # Old core changed / SEAL / dual.
    ui = [u for u in m.recognize_units(x2.material) if u['base'] == 0][0]
    wc = ev.attach_old_writer(x2, 1, (ui['p'][1] + 1) % 3)
    oldc, loc = u1r.step(wc.state)
    aftc, ec, oc = wc.step(True)
    assert aftc.material[1] == oldc.base.rows[1][st.M + 1]
    assert not any(u['base'] == 0 for u in m.recognize_units(aftc.material))
    assert not any(e['kind'] == 'M7_PRODUCE' and e['base'] == 0 for e in ec)
    xs = x2
    for i, v in enumerate(xs.material):
        if v == m.HOLE:
            xs = xs.with_material_cell(i, 0)
    wseal = ev.attach_old_writer(xs, 60, 0, op=(1, 1, 0, 0))
    olds, los = u1r.step(wseal.state)
    afts, es, os_ = wseal.step(True)
    assert any(r['kind'] == 'SEAL' for r in los['accepted'])
    assert olds.base.rows[1][st.S] == afts.state.base.rows[1][st.S] == 2
    assert not os_['commit']['scope_s1_post_old'] and not os_['commit']['trigger']
    assert es == [] and afts.inner_digest() == olds.digest()
    wd = ev.attach_old_writer(x1, 90, 1, dual=True)
    oldd, lod = u1r.step(wd.state)
    aftd, ed, od = wd.step(True)
    assert len([r for r in lod['accepted'] if ((1, st.M + 90), 1) in r['writes']]) == 2
    assert len(od['commit']['old_writers_by_cell'].get('90', [])) == 2
    assert aftd.material[90] == oldd.base.rows[1][st.M + 90] == 1
    # Extra provenance field rejected even with recomputed hash.
    cp = json.loads(x2.checkpoint())
    cp['candidate']['provenance'] = []
    cp['sha256'] = m.sha(m.canon(cp['candidate']))
    try:
        m.M7World.restore(m.canon(cp))
    except ValueError:
        pass
    else:
        raise AssertionError('extra provenance accepted')
    # Single-key H/credit, record parity, checkpoint roundtrip.
    xsk = x2.with_material_cell(8, (x2.material[8] + 1) % 3)
    assert [i for i in range(92) if x2.material[i] != xsk.material[i]] == [8]
    assert x2.state.history == xsk.state.history
    assert x2.state.base.credit == xsk.state.base.credit
    aT, eT, oT = x0.step(True)
    aF, eF, oF = x0.step(False)
    assert aT.inner_digest() == aF.inner_digest()
    assert aT.complete_digest() == aF.complete_digest()
    assert eF == [] and oF is None and oT is not None
    assert m.M7World.restore(x2.checkpoint()).inner_digest() == x2.inner_digest()
    # Full evaluator.
    r = ev.evaluate()
    assert r['status'] == 'M7_COMMON_STATE_BLANK_ORIGIN_PASS', json.dumps(r['gates'], indent=2)
    assert all(r['gates'].values())
    print(json.dumps({'status': 'M7_TESTS_PASS', 'gates': len(r['gates']),
                      'archive_preimages': 320, 'writer_capacity_tested': [8, 9, 10, 11]}, sort_keys=True))


if __name__ == '__main__':
    main()
