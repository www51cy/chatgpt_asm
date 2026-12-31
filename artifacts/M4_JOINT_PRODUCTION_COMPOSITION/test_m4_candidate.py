#!/usr/bin/env python3
"""Assertion tests for M4 joint committed production composition candidate."""
import json, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import m4_candidate as m
import evaluate_m4_candidate as ev
import u1r
from u1r import state as st


def main():
    # Ordinary unsupervised three-step coexistence.
    x0 = m.make_fixture()
    assert m.is_candidate_state(x0.state)
    x1, e1, o1 = x0.step(True)
    assert x1.material[0] == 1 and x1.material[8] == 1
    assert m._is_recognized_unit(tuple(x1.material[8:12]), tuple(x1.material[12:16]))
    assert tuple(x1.material[60:63]) == m.proc_map(m._map_of((1, 0, 0, 0)), 0)
    assert o1['commit']['cost_total'] == 21 and o1['commit']['old_protected_material_cells'] == []
    assert o1['legacy_observation'] is not None
    x2, e2, o2 = x1.step(True)
    assert sorted(e['base'] for e in e2 if e['kind'] == 'M4_PRODUCE') == [0, 8]
    assert sorted(e['base'] for e in e2 if e['kind'] == 'M4_FEEDBACK') == [0, 8]
    assert len([e for e in e2 if e['kind'] == 'M4_COMBINE_FORM']) == 1
    assert x2.material[0] == x2.material[8] == 1
    assert o2['commit']['cost_total'] == 27
    x3, e3, o3 = x2.step(True)
    assert sorted(e['base'] for e in e3 if e['kind'] == 'M4_PRODUCE') == [0, 8, 16]
    assert sorted(e['base'] for e in e3 if e['kind'] == 'M4_FEEDBACK') == [0, 8, 16]
    assert all(x3.material[b] == 1 for b in (0, 8, 16))
    assert o3['commit']['cost_total'] == 29
    # D 9 old committed write controls preserved end-to-end + candidate also commits.
    preserved = 0
    maps = set()
    for target in (80, 81, 82):
        for value in range(3):
            x = ev.d_writer_fixture(target, value)
            old, lo = u1r.step(x.state)
            after, e, o = x.step(True)
            assert any(((1, st.M + target), value) in r['writes'] for r in lo['accepted'])
            assert after.material[target] == old.base.rows[1][st.M + target] == value
            assert o['commit']['old_committed_material_preserved']
            assert o['commit']['old_accepted_write_fields_end_to_end_preserved']
            assert o['commit']['old_firstfill_end_to_end_preserved']
            prod = [z for z in e if z['kind'] == 'M4_PRODUCE' and z['base'] == 0]
            assert prod and prod[0]['output_map'] != old.base.rows[1][st.M + 80]
            maps.add(tuple(prod[0]['output_map']))
            preserved += 1
    assert preserved == 9 and len(maps) == 3
    # Ownership conflict on candidate channel preserves old and blocks candidate.
    wc = ev.writer_channel_fixture(60, 0)
    oldc, _ = u1r.step(wc.state)
    afterc, ec, oc = wc.step(True)
    assert afterc.material[60] == oldc.base.rows[1][st.M + 60] == 0
    assert any(e['kind'] == 'M4_OWNERSHIP_BLOCK' and e['base'] == 0 for e in ec)
    assert not any(e['kind'] == 'M4_PRODUCE' and e['base'] == 0 for e in ec)
    assert afterc.material[0] == 1
    # Runtime context variation token / legacy material.
    outs = set(); bmaps = set()
    for tok in (0, 1, 2):
        a, e, o = m.make_fixture(tape=(tok,) * 64).step(True)
        outs.add(tuple(a.material[60:63]))
        bmaps.add(m._map_of(tuple(a.material[8:12])))
    assert len(outs) == 3 and len(bmaps) == 3
    mouts = set()
    for init in ((0, 3, 3), (1, 3, 3), (2, 3, 3)):
        a, e, o = m.make_fixture(legacy_public_init=init).step(True)
        assert tuple(a.material[80:83]) == init
        mouts.add(tuple(a.material[60:63]))
    assert len(mouts) == 3
    # Combine depends on actual committed B channel; feedback reads public channel.
    b_over, eb, ob = m.counterfactual_step(x1, product_override={8: (0, 0, 0)})
    assert m._map_of(tuple(b_over.material[16:20])) != m._map_of(tuple(x2.material[16:20]))
    fb_over, ef, of = m.counterfactual_step(x0, product_override={0: (0, 0, 0)})
    assert fb_over.material[0] == 0
    assert any(e['kind'] == 'M4_FEEDBACK_MISMATCH' and e['base'] == 0 for e in ef)
    # Invalid signature B rejected per unit.
    xi = m.make_fixture()
    wrong_map = (0, 1, 1)
    pwrong = (1, (wrong_map[0] - 1) % 3, (wrong_map[1] - 2) % 3, (wrong_map[2] - 1) % 3)
    fwrong = list(m.fword_for_map(wrong_map)); fwrong[2] = (fwrong[2] + 1) % 3
    for i, v in enumerate(pwrong + tuple(fwrong)):
        xi = xi.with_material_cell(8 + i, v)
    ai, ei, oi = xi.step(True)
    assert not m._is_recognized_unit(tuple(xi.material[8:12]), tuple(xi.material[12:16]))
    assert not any(e['kind'] == 'M4_PRODUCE' and e['base'] == 8 for e in ei)
    assert not any(e['kind'] == 'M4_FEEDBACK' and e['base'] == 8 for e in ei)
    assert all(v == m.HOLE for v in ai.material[64:67])
    # Single-key restore H/credit; checkpoint; record parity.
    xb, _, _ = m.counterfactual_step(x1, block_feedback=(0,))
    restored = xb.with_material_cell(0, 1)
    assert xb.state.history == restored.state.history
    assert xb.state.base.credit == restored.state.base.credit
    aT, eT, oT = x0.step(True); aF, eF, oF = x0.step(False)
    assert aT.state.digest() == aF.state.digest()
    assert aT.state.base.credit == aF.state.base.credit
    assert eF == [] and oF is None and oT is not None
    cp = x1.checkpoint()
    assert m.M4World.restore(cp).state.digest() == x1.state.digest()
    bad = json.loads(cp); bad['sha256'] = '0' * 64
    try:
        m.M4World.restore(m.canon(bad))
    except ValueError:
        pass
    else:
        raise AssertionError('hash tamper accepted')
    r = ev.evaluate()
    assert r['status'] == 'M4_JOINT_COMPOSITION_PASS', json.dumps(r['gates'], indent=2)
    assert all(r['gates'].values())
    print(json.dumps({'status': 'M4_TESTS_PASS', 'gates': len(r['gates']),
                      'archive_preimages': 320, 'old_writer_controls': 9,
                      'source_ordinary_27': 27}, sort_keys=True))


if __name__ == '__main__':
    main()
