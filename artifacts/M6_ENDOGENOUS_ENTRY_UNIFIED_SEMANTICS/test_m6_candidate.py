#!/usr/bin/env python3
"""Assertion tests for M6 endogenous entry/unified semantics candidate."""
import json, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import m6_candidate as m
import evaluate_m6_candidate as ev
import u1r
from u1r import state as st


def main():
    # Endogenous ordinary all-INIT entry via real frozen accepted fill.
    x0 = m.make_endogenous_fixture()
    assert all(e[2] == m.KIND_INIT and e[0] == 0 and e[1] == 0 for e in x0.prov)
    assert x0.material[58] == m.HOLE
    assert not m.recognize_units(x0.material, x0.prov)[0]
    x1, e1, o1 = x0.step(True)
    assert o1['commit']['trigger'] and o1['commit']['scope_s1_post_old']
    assert [u['base'] for u in o1['commit']['organization_post_old']] == [52]
    assert x1.prov[58][2] == m.KIND_OLD_FILL
    assert [e['base'] for e in e1 if e['kind'] == 'M6_PRODUCE'] == [52]
    assert [e['base'] for e in e1 if e['kind'] == 'M6_FORM'] == [0]
    assert [e['base'] for e in e1 if e['kind'] == 'M6_FEEDBACK'] == [52]
    assert x1.material[58] == m.sig_a((1, 0, 0, 0))
    # Complete signed INIT without real hole-fill does not qualify.
    xc = ev.complete_signed_init_no_fill()
    assert not m.recognize_units(xc.material, xc.prov)[0]
    xca, eca, oca = xc.step(True)
    assert not oca['commit']['trigger'] and eca == []
    assert xca.prov[58][2] == m.KIND_OLD_WRITE
    # Multi-step formed units enter next production/feedback and form further.
    x2, e2, o2 = x1.step(True)
    assert [e['base'] for e in e2 if e['kind'] == 'M6_PRODUCE'] == [0, 52]
    assert [e['base'] for e in e2 if e['kind'] == 'M6_FEEDBACK'] == [0, 52]
    assert 12 in [u['base'] for u in o2['commit']['organization_final']]
    x3, e3, o3 = x2.step(True)
    assert [e['base'] for e in e3 if e['kind'] == 'M6_PRODUCE'] == [0, 12, 52]
    assert [e['base'] for e in e3 if e['kind'] == 'M6_FEEDBACK'] == [0, 12, 52]
    assert 24 in [u['base'] for u in o3['commit']['organization_final']]
    # Old core write changed breaks current qualification; no stale source prod.
    for val in (1, 2):
        w = ev.attach_old_writer(x1, 53, val)
        oldw, low = u1r.step(w.state)
        aft, ew, ow = w.step(True)
        assert any(((1, st.M + 53), val) in r['writes'] for r in low['accepted'])
        assert aft.material[53] == oldw.base.rows[1][st.M + 53] == val
        assert not any(u['base'] == 52 for u in ow['commit']['organization_post_old'])
        assert not any(e['kind'] == 'M6_PRODUCE' and e['base'] == 52 for e in ew)
        assert any(e['kind'] == 'M6_INVALID_SIGNATURE_REJECT' and e['base'] == 52 for e in ew)
    # SEAL S1->S2 skips candidate and preserves exact old inner successor.
    xs = x1
    for i, v in enumerate(xs.material):
        if v == m.HOLE:
            xs = xs.with_material_cell(i, 0)
    wseal = ev.attach_old_writer(xs, 60, 0, op=(1, 1, 0, 0))
    old_s, los = u1r.step(wseal.state)
    aft_s, es, os_ = wseal.step(True)
    assert any(r['kind'] == 'SEAL' for r in los['accepted'])
    assert old_s.base.rows[1][st.S] == aft_s.state.base.rows[1][st.S] == 2
    assert not os_['commit']['scope_s1_post_old'] and not os_['commit']['trigger']
    assert es == [] and aft_s.inner_digest() == old_s.digest()
    assert all(old_s.base.rows[1][st.M + i] == aft_s.material[i] for i in range(92))
    # Dual writers retain both codes.
    wd = ev.attach_old_writer(x1, 60, 0, dual=True)
    od, lod = u1r.step(wd.state)
    ad, ed, odobs = wd.step(True)
    dwriters = [r for r in lod['accepted'] if ((1, st.M + 60), 0) in r['writes']]
    assert len(dwriters) == 2
    assert len([w for w in ad.prov[60][3] if w >= 0]) >= 2
    assert ad.material[60] == od.base.rows[1][st.M + 60] == 0
    # Strict domain negative controls rejected.
    cp = json.loads(x1.checkpoint())
    for name, mut in [
        ('neg_tick', lambda p: p[58].__setitem__(0, -1)),
        ('future_tick', lambda p: p[58].__setitem__(0, 99)),
        ('neg_seq', lambda p: p[58].__setitem__(1, -1)),
        ('unknown_kind', lambda p: p[58].__setitem__(2, 999)),
        ('empty_source', lambda p: p[58].__setitem__(3, [-1] * m.MAX_WRITERS)),
        ('value99', lambda p: p[58].__setitem__(4, 99)),
        ('value_mismatch', lambda p: p[58].__setitem__(4, (p[58][4] + 1) % 3)),
    ]:
        d = json.loads(x1.checkpoint())
        mut(d['candidate']['provenance'])
        d['sha256'] = m.sha(m.canon(d['candidate']))
        try:
            m.M6World.restore(m.canon(d))
        except ValueError:
            pass
        else:
            raise AssertionError('invalid checkpoint accepted: ' + name)
    # Prior valid product provenance without current production cannot feedback.
    xt = x1.with_material_cell(52, 0)
    xf, ef, of = xt.step(True)
    assert any(e['kind'] == 'M6_FEEDBACK_SOURCE_INVALID' and e['base'] == 52 for e in ef)
    assert xf.material[52] == 0
    assert not any(e['kind'] == 'M6_PRODUCE' and e['base'] == 52 for e in ef)
    # Record parity, checkpoint, single-key.
    aT, eT, oT = x0.step(True)
    aF, eF, oF = x0.step(False)
    assert aT.inner_digest() == aF.inner_digest()
    assert aT.complete_digest() == aF.complete_digest()
    assert aT.prov == aF.prov and eF == [] and oF is None and oT is not None
    rt = m.M6World.restore(x1.checkpoint())
    assert rt.prov == x1.prov and rt.complete_digest() == x1.complete_digest()
    xsk = x0.with_material_cell(58, 0)
    assert [i for i in range(92) if x0.material[i] != xsk.material[i]] == [58]
    assert [i for i in range(92) if x0.prov[i] != xsk.prov[i]] == [58]
    assert x0.state.history == xsk.state.history
    assert x0.state.base.credit == xsk.state.base.credit
    # Full evaluator gates.
    r = ev.evaluate()
    assert r['status'] == 'M6_ENDOGENOUS_ENTRY_UNIFIED_SEMANTICS_PASS', json.dumps(r['gates'], indent=2)
    assert all(r['gates'].values())
    print(json.dumps({'status': 'M6_TESTS_PASS', 'gates': len(r['gates']),
                      'archive_preimages': 320}, sort_keys=True))


if __name__ == '__main__':
    main()
