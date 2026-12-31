#!/usr/bin/env python3
"""Assertion tests for M5 accepted-write/provenance/state-derived candidate."""
import json, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import m5_candidate as m
import evaluate_m5_candidate as ev
import u1r
from u1r import state as st


def main():
    # Normal content-derived organization growth.
    x0 = m.make_fixture()
    units0, _ = m.recognize_units(x0.material, x0.prov)
    assert [u['base'] for u in units0] == [0]
    x1, e1, o1 = x0.step(True)
    assert [e['kind'] for e in e1] == ['M5_PRODUCE', 'M5_FORM', 'M5_FEEDBACK']
    assert [u['base'] for u in o1['commit']['organization_final']] == [0, 12]
    assert o1['commit']['old_accepted_footprint_all_preserved'] is True
    x2, e2, o2 = x1.step(True)
    assert [e['kind'] for e in e2 if e['kind'] == 'M5_PRODUCE'] == ['M5_PRODUCE'] * 2
    assert o2['commit']['organization_final']
    assert [u['base'] for u in o2['commit']['organization_final']] == [0, 12, 24]
    x3, e3, o3 = x2.step(True)
    assert [e['kind'] for e in e3 if e['kind'] == 'M5_PRODUCE'] == ['M5_PRODUCE'] * 3
    assert [u['base'] for u in o3['commit']['organization_final']] == [0, 12, 24, 36]
    # D same-value controls 9/9 old accepted preserved, new version event, raw no form.
    same_pres = 0
    for target in (60, 61, 62):
        for value in range(3):
            pinit = [m.HOLE, m.HOLE, m.HOLE]
            pinit[target - 60] = value
            x = ev.writer_fixture(target, value, source_base=52, product_init=tuple(pinit))
            old, lo = u1r.step(x.state)
            after, e, o = x.step(True)
            accepted = [r for r in lo['accepted']
                        if ((1, st.M + target), value) in r['writes']]
            assert accepted
            assert after.material[target] == old.base.rows[1][st.M + target] == value
            assert o['commit']['old_accepted_footprint_all_preserved']
            assert after.prov[target][2] == m.KIND_OLD_WRITE
            assert any(z['kind'] == 'M5_ARBITRATION_REJECT' for z in e)
            assert not any(z['kind'] == 'M5_FORM' for z in e)
            same_pres += 1
    assert same_pres == 9
    # D firstfill controls 9/9 old preserved and candidate also commits.
    ff_pres = 0
    for target in (80, 81, 82):
        for value in range(3):
            x = ev.writer_fixture(target, value)
            old, lo = u1r.step(x.state)
            after, e, o = x.step(True)
            assert after.material[target] == old.base.rows[1][st.M + target] == value
            assert o['commit']['old_accepted_footprint_all_preserved']
            assert o['commit']['old_firstfill_all_preserved']
            assert any(z['kind'] == 'M5_PRODUCE' for z in e)
            assert any(z['kind'] == 'M5_FORM' for z in e)
            ff_pres += 1
    assert ff_pres == 9
    # Mixed provenance inventory: old write+inventory full channel, no A produce,
    # no B form, raw inventory explicitly not attributed.
    xmix = ev.writer_fixture(60, 2, source_base=52, product_init=(0, 1, 2))
    oldm, _ = u1r.step(xmix.state)
    am, em, om = xmix.step(True)
    assert am.material[60] == oldm.base.rows[1][st.M + 60] == 2
    assert not any(z['kind'] == 'M5_PRODUCE' for z in em)
    assert not any(z['kind'] == 'M5_FORM' for z in em)
    assert any(z['kind'] == 'M5_RAW_INVENTORY_NOT_EFFECTIVE_PRODUCT' for z in em)
    # State-derived organization: different states, single-cell perturbation, token.
    za = m.make_fixture(source_base=0, producer_p=(1, 0, 0, 0)).step(True)[2]['commit']
    zb = m.make_fixture(source_base=52, producer_p=(1, 1, 2, 0)).step(True)[2]['commit']
    assert [u['base'] for u in za['organization_start']] != [u['base'] for u in zb['organization_start']]
    xp = x0.with_material_cell(12, 0)
    xp1, ep, op = xp.step(True)
    assert [u['base'] for u in op['commit']['organization_final']] == [0, 16]
    assert [u['base'] for u in o1['commit']['organization_final']] == [0, 12]
    tok_outs = set()
    for tok in (0, 1, 2):
        a, e, o = m.make_fixture(tape=(tok,) * 64).step(True)
        tok_outs.add((tuple(o['commit']['runtime_operand']['operand_R']),
                      tuple(e[0]['output_map'])))
    assert len(tok_outs) == 3
    # Stale provenance and feedback invalid/restore.
    xb, eb, ob = m.counterfactual_step(x1, block_production=(0,))
    assert [p['base'] for p in ob['commit']['effective_products']] == [12]
    xst = x1.with_material_cell(0, 0)
    xsf, esf, _ = xst.step(True)
    assert any(z['kind'] == 'M5_FEEDBACK_SOURCE_INVALID' and z['base'] == 0 for z in esf)
    assert xsf.material[0] == 0
    rs = xsf.with_material_cell(0, 1)
    assert xsf.state.history == rs.state.history
    assert xsf.state.base.credit == rs.state.base.credit
    # Record parity, checkpoint provenance, single-key H/credit.
    aT, eT, oT = x0.step(True)
    aF, eF, oF = x0.step(False)
    assert aT.complete_digest() == aF.complete_digest()
    assert aT.prov == aF.prov and aT.inner_digest() == aF.inner_digest()
    assert eF == [] and oF is None and oT is not None
    cp = aT.checkpoint()
    assert m.M5World.restore(cp).prov == aT.prov
    bad = json.loads(cp); bad['sha256'] = '0' * 64
    try:
        m.M5World.restore(m.canon(bad))
    except ValueError:
        pass
    else:
        raise AssertionError('checkpoint tamper accepted')
    xsk = x0.with_material_cell(1, 2)
    assert [i for i in range(92) if x0.material[i] != xsk.material[i]] == [1]
    assert x0.state.history == xsk.state.history
    assert x0.state.base.credit == xsk.state.base.credit
    r = ev.evaluate()
    assert r['status'] == 'M5_ACCEPTED_WRITE_VERSIONED_STATE_DERIVED_PASS', json.dumps(r['gates'], indent=2)
    assert all(r['gates'].values())
    print(json.dumps({'status': 'M5_TESTS_PASS', 'gates': len(r['gates']),
                      'archive_preimages': 320, 'same_value_9': 9,
                      'firstfill_9': 9}, sort_keys=True))


if __name__ == '__main__':
    main()
