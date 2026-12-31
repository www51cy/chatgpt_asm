#!/usr/bin/env python3
"""Deterministic zero-native evaluation of M8 material-mediated unified
lifecycle/common-state candidate."""
from __future__ import annotations
import gzip, hashlib, json, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import m8_candidate as m
import u1r
from u1r import state as st


def archive_replay():
    folder = ROOT / 'artifacts/U1_R_G1'
    raw = (folder / 'world.jsonl.gz').read_bytes()
    pins = dict((p, h) for h, p in
                (line.split() for line in (folder / 'SHA256SUMS').read_text().splitlines()))
    raw_sha = hashlib.sha256(raw).hexdigest()
    plain = gzip.decompress(raw)
    plain_sha = hashlib.sha256(plain).hexdigest()
    assert raw_sha == pins['artifacts/U1_R_G1/world.jsonl.gz']
    assert plain_sha == pins['artifacts/U1_R_G1/world.jsonl']
    rows = [json.loads(l) for l in plain.splitlines()]
    total = inner_eq = obs_eq = hist_eq = cred_eq = rec_eq = legal = trig = 0
    min_credit = None
    for i in range(0, 320, 8):
        group = rows[i:i + 8]; first = group[0]
        w = u1r.World.from_base(u1r.BaseWorld(
            first['profile'], tuple(map(tuple, first['history'])),
            first['tick'], tuple(r['token'] for r in group)))
        for r in group:
            mw = m.M8World.from_history(w)
            lw, lo = u1r.step(w)
            min_credit = lw.base.credit if min_credit is None else min(min_credit, lw.base.credit)
            after, ev, obs = mw.step(True)
            total += 1
            if obs['commit']['trigger']:
                trig += 1
            if st.legal(after.state.base.rows, after.state.base.tick):
                legal += 1
            if after.inner_digest() == r['after']:
                inner_eq += 1
            if m.canon(obs['legacy_observation']) == m.canon(lo):
                obs_eq += 1
            if after.state.history == lw.history:
                hist_eq += 1
            if after.state.base.credit == lw.base.credit:
                cred_eq += 1
            af, ef, of = mw.step(False)
            if (af.inner_digest() == r['after'] and af.complete_digest() == after.complete_digest()
                    and af.state.base.credit == after.state.base.credit and ef == [] and of is None):
                rec_eq += 1
            w = lw
    return {
        'authenticated_input': True, 'archive_gz_sha256': raw_sha,
        'archive_jsonl_sha256': plain_sha, 'preimages_total': total,
        'trigger_hits': trig, 'legal_inner_successors': legal,
        'inner_digest_exact': inner_eq,
        'legacy_observation_canonical_equal': obs_eq,
        'legacy_history_equal': hist_eq, 'legacy_credit_equal': cred_eq,
        'record_false_complete_equal_no_obs': rec_eq,
        'min_legacy_successor_credit': min_credit,
    }


def dense_parent_fixture(n_writers, target=80, value=1):
    mat = [0] * 92
    mat[target] = m.HOLE
    e0 = e1 = 1
    row0 = list(st.free(e0)); row0[st.S] = 2; row0[st.CHILD] = st.handle(1, e1)
    row0[st.M:st.BORN] = [2, 1, 0, 0] * 23
    for i in range(n_writers):
        row0[st.M + 48 + 4 * i:st.M + 52 + 4 * i] = [0, 2, 0, 0]
    row0[st.P0] = int(target); row0[st.R0] = int(value)
    row1 = list(m._row(E=e1, S=1, mat=mat, parent=st.handle(0, e0)))
    row2 = list(st.free(0))
    rows = (tuple(row0), tuple(row1), tuple(row2))
    h = [list(r) for r in rows]; h[0][st.R0] = (int(value) + 1) % 3
    h = tuple(tuple(r) for r in h)
    base = st.World('compat', rows, 0, (st.ABSENT,) * 64, 0, st.GRANT)
    return m.M8World(st.HistoryWorld(base, h))


def attach_old_writer(machine, target, value, op=(0, 2, 0, 0), active=True):
    rows = [list(r) for r in machine.state.base.rows]
    rows[0][st.M:st.BORN] = [2, 1, 0, 0] * 23
    rows[0][st.M + 48:st.M + 52] = op
    rows[0][st.P0] = int(target); rows[0][st.R0] = int(value)
    rows = tuple(map(tuple, rows))
    h = [list(r) for r in rows]
    if op == (1, 1, 0, 0):
        h[0][st.M + 48] = 2
    elif active:
        h[0][st.R0] = (int(value) + 1) % 3
    h = tuple(tuple(r) for r in h)
    base = st.World('compat', rows, machine.tick, (st.ABSENT,) * 64, 0, st.GRANT)
    return m.M8World(st.HistoryWorld(base, h))


def evaluate():
    res = {
        'candidate_id': m.CANDIDATE_ID, 'law': m.LAW_ID,
        'candidate_source_sha256': m.CANDIDATE_SHA,
        'frozen_core_pins': [list(x) for x in m.CORE_PINS],
        'structure': m.STRUCTURE, 'new_natural_run': False,
        'ready_to_run': False,
        'frozen_u1r_invocation': 'Every M8 step calls frozen u1r.step both modes; record=False suppresses returned obs/events. No native=0 claim.',
        'complete_state': 'Exactly frozen HistoryWorld; organization function/checksum reside in material cells (P/F, local check, organization markers), no mutable provenance tags or cumulative counters.',
        'formation_history_semantics': 'No historical formation-origin claim is encoded; qualification is current material function structure. Preloaded signed+check material is explicitly current function material, not authenticated formation history.',
    }
    res['active_archive_replay'] = archive_replay()

    # Full writer capacity dense/nontrigger: 8/9/10/11.
    cap = []
    for n in (8, 9, 10, 11):
        x = dense_parent_fixture(n)
        old, lo = u1r.step(x.state)
        acc = [r for r in lo['accepted'] if ((1, st.M + 80), 1) in r['writes']]
        aft, e, o = x.step(True)
        aftf, ef, of = x.step(False)
        cap.append({'n': n, 'old_accepted': len(acc), 'old_credit': old.base.credit,
                    'm8_accept': aft.inner_digest() == old.digest(),
                    'trigger': o['commit']['trigger'],
                    'record_false_equal': aftf.inner_digest() == aft.inner_digest() and ef == [] and of is None,
                    'old_preserved': o['commit']['old_accepted_footprint_all_preserved'],
                    'old_firstfill_preserved': o['commit']['old_firstfill_all_preserved']})
    res['writer_capacity'] = {'cases': cap,
                              'old_accepted_all': all(c['old_accepted'] == c['n'] for c in cap),
                              'm8_accept_all': all(c['m8_accept'] for c in cap),
                              'record_equal_all': all(c['record_false_equal'] for c in cap)}

    # Blank original material entry and negatives.
    b0 = m.make_blank_origin_fixture()
    b1, e1, o1 = b0.step(True)
    b_neg_hist = attach_old_writer(b0, 90, 1, active=False)
    bnh, enh, onh = b_neg_hist.step(True)
    b_val = m.make_blank_origin_fixture(value=2)
    bv, ev, ov = b_val.step(True)
    b_content = m.make_blank_origin_fixture(target=5)
    bc, ec, oc = b_content.step(True)
    res['blank_original_entry'] = {
        'initial_all_HOLE': all(v == m.HOLE for v in b0.material),
        'initial_units': len(m.recognize_units(b0.material)),
        'step1_trigger': o1['commit']['trigger'],
        'step1_events': [e['kind'] for e in e1],
        'step1_old_write_preserved': b1.material[90] == 1 and o1['commit']['old_accepted_footprint_all_preserved'],
        'step1_form_p': [e['new_p'] for e in e1 if 'FORM' in e['kind']],
        'negative_remove_history_trigger': onh['commit']['trigger'],
        'negative_remove_history_events': [e['kind'] for e in enh],
        'negative_remove_history_exact_old': bnh.inner_digest() == u1r.step(b_neg_hist.state)[0].digest(),
        'value_change_formed_p': [e['new_p'] for e in ev if 'FORM' in e['kind']],
        'value_changes_p': [e['new_p'] for e in e1 if 'FORM' in e['kind']]
                           != [e['new_p'] for e in ev if 'FORM' in e['kind']],
        'content_half_trigger': oc['commit']['trigger'],
        'content_half_events': [e['kind'] for e in ec],
    }

    # Product replacement mediation on step2.
    x2, e2, o2 = b1.step(True)
    p0 = [e for e in e2 if e['kind'] == 'M8_PRODUCE'][0]['output_map']
    f0 = [e for e in e2 if e['kind'] == 'M8_FORM'][0]['new_p']
    repl = []
    for j in range(3):
        v = p0.copy(); v[j] = (v[j] + 1) % 3
        af, ef, of = m.counterfactual_step(b1, product_override={0: v})
        fm = [e for e in ef if e['kind'] == 'M8_FORM']
        repl.append({
            'modified_cell': 8 + j, 'before': p0, 'after': v,
            'reads_actual_material': fm[0]['reads_effective_products'][0]['actual_material'] if fm else None,
            'new_p': fm[0]['new_p'] if fm else None,
            'changed_from_normal': bool(fm) and fm[0]['new_p'] != f0,
            'feedback_source_invalid': any(e['kind'] == 'M8_FEEDBACK_SOURCE_INVALID' for e in ef),
            'feedback_restored_same_unit': any(e['kind'] == 'M8_FEEDBACK' and e.get('base') == 0 for e in ef),
        })
    res['material_mediated_formation'] = {
        'normal_product': p0, 'normal_formed_p': f0,
        'replacements': repl,
        'all_3_change_formed_p': all(z['changed_from_normal'] for z in repl),
        'all_3_reads_actual': all(z['reads_actual_material'] == z['after'] for z in repl),
        'all_3_feedback_reject': all(z['feedback_source_invalid'] and not z['feedback_restored_same_unit'] for z in repl),
    }

    # Sustained 9-step saturation and replacement.
    cur = b0; sat = []
    for k in range(1, 10):
        cur, e, o = cur.step(True)
        units = [u['base'] for u in o['commit']['organization_final']]
        sat.append({
            'step': k, 'units': units,
            'produce': [e['base'] for e in e if e['kind'] == 'M8_PRODUCE'],
            'feedback': [e['base'] for e in e if e['kind'] == 'M8_FEEDBACK'],
            'forms': [e['base'] for e in e if e['kind'] == 'M8_FORM'],
            'replace': [e['base'] for e in e if e['kind'] == 'M8_FORM_REPLACE'],
            'state_size': len(m.canon(cur.complete_image())),
        })
    res['sustained_saturation_replacement'] = {
        'steps': sat,
        'max_units': max(len(z['units']) for z in sat),
        'saturated_replacements': sum(len(z['replace']) for z in sat),
        'maintenance_after_saturation':
            len(sat[-1]['produce']) == len(sat[-1]['units']) == 7
            and len(sat[-1]['feedback']) >= 6,
        'replacement_changes_rule':
            sat[-1]['replace'] == [0] and sat[-1]['units'] == [0, 12, 24, 36, 48, 60, 72],
        'state_size_bounded': len({z['state_size'] for z in sat}) <= 4,
    }

    # Last-hole fill persistence on saturated 7-unit state.
    dense = cur
    for j, v in enumerate(dense.material):
        if v == m.HOLE and j != 91:
            dense = dense.with_material_cell(j, 0)
    last_cases = []
    for active in (False, True):
        xw = attach_old_writer(dense, 91, 1, active=active)
        oldw, low = u1r.step(xw.state)
        aftw, ew, ow = xw.step(True)
        last_cases.append({
            'active': active,
            'old_accepted': len(low['accepted']),
            'old_credit': oldw.base.credit,
            'final_cell91': aftw.material[91],
            'units_final': len(m.recognize_units(aftw.material)),
            'produce_bases': [e['base'] for e in ew if e['kind'] == 'M8_PRODUCE'],
            'feedback_bases': [e['base'] for e in ew if e['kind'] == 'M8_FEEDBACK'],
            'old_preserved': ow['commit']['old_accepted_footprint_all_preserved'],
            'row_s': aftw.state.base.rows[1][st.S],
        })
    res['last_hole_persistence'] = {
        'start_holes': sum(v == m.HOLE for v in dense.material),
        'units_before': len(m.recognize_units(dense.material)),
        'cases': last_cases,
        'seven_preserved_both': all(len(c['produce_bases']) == 7 and len(c['feedback_bases']) >= 6 and c['units_final'] == 7 for c in last_cases),
        'old_fill_preserved': last_cases[1]['final_cell91'] == 1 and last_cases[1]['old_preserved'],
    }

    # Birth S1->S2 lifecycle persistence.
    birth = dense
    for j, v in enumerate(birth.material):
        if v == m.HOLE:
            birth = birth.with_material_cell(j, 0)
    wbirth = attach_old_writer(birth, 60, 0, op=(1, 1, 0, 0))
    oldb, lob = u1r.step(wbirth.state)
    aftb, eb, ob = wbirth.step(True)
    res['birth_persistence'] = {
        'old_SEAL_accepted': any(r['kind'] == 'SEAL' for r in lob['accepted']),
        'old_row_s': oldb.base.rows[1][st.S],
        'm8_row_s': aftb.state.base.rows[1][st.S],
        'scope_allocated_live': ob['commit'].get('scope_allocated_live_post_old'),
        'units_final': len(m.recognize_units(aftb.material)),
        'produce_bases': [e['base'] for e in eb if e['kind'] == 'M8_PRODUCE'],
        'feedback_bases': [e['base'] for e in eb if e['kind'] == 'M8_FEEDBACK'],
        'all_seven_after_birth': len([e for e in eb if e['kind'] == 'M8_PRODUCE']) == 7,
    }

    # Preloaded signed+check current function material tick0 (explicit current
    # function semantics, no historical formation claim).
    pre = m.make_blank_origin_fixture()
    # copy material from b1 (contains formed unit? b1 state after blank entry
    # has unit0 P/F+check+markers); set tick0 blank state material to b1 material
    for i, v in enumerate(b1.material):
        if v != pre.material[i]:
            pre = pre.with_material_cell(i, v)
    pre = attach_old_writer(pre, 90, 1, active=False)
    pre = m.M8World.restore(pre.checkpoint())
    pa, ep, opa = pre.step(True)
    res['preloaded_current_function_material'] = {
        'start_tick': pre.tick,
        'no_old_accepted': len(opa['legacy_observation']['accepted']) == 0,
        'trigger': opa['commit']['trigger'],
        'produce': [e['kind'] for e in ep if e['kind'] == 'M8_PRODUCE'],
        'form': [e['kind'] for e in ep if 'FORM' in e['kind']],
        'feedback': [e['base'] for e in ep if e['kind'] == 'M8_FEEDBACK'],
        'explicit_no_formation_history_claim': True,
    }

    # Causal blocking, feedback block restore, preloaded labels/no fields.
    x3, e3, o3 = x2.step(True)
    xb, ebk, obk = m.counterfactual_step(x2, block_production=(12,))
    fb, efb, ofb = m.counterfactual_step(x2, block_feedback=(12,))
    restore = fb.with_material_cell(12, 1)
    res_c, er, or_ = restore.step(True)
    res['causal_controls'] = {
        'normal_step3_formed': [(e['base'], e['new_p']) for e in e3 if e['kind'] == 'M8_FORM'],
        'block12_step3_formed': [(e['base'], e['new_p']) for e in ebk if e['kind'] == 'M8_FORM'],
        'block_changes_formed_rule':
            [(e['base'], e['new_p']) for e in e3 if e['kind'] == 'M8_FORM']
            != [(e['base'], e['new_p']) for e in ebk if e['kind'] == 'M8_FORM'],
        'feedback_block_token12': fb.material[12],
        'single_key_delta_material': [i for i in range(92) if fb.material[i] != restore.material[i]],
        'single_key_H_unchanged': fb.state.history == restore.state.history,
        'single_key_credit_unchanged': fb.state.base.credit == restore.state.base.credit,
        'resume_produce12': any(e['kind'] == 'M8_PRODUCE' and e['base'] == 12 for e in er),
        'resume_feedback12': any(e['kind'] == 'M8_FEEDBACK' and e['base'] == 12 for e in er),
    }

    # No provenance fields / tamper / observer / checkpoint / costs.
    cp = x2.checkpoint()
    tamper = {}
    d = json.loads(cp); d['candidate']['provenance'] = [[0] * 5]
    d['sha256'] = m.sha(m.canon(d['candidate']))
    try:
        m.M8World.restore(m.canon(d)); tamper['injected_provenance'] = 'ACCEPTED'
    except Exception as e:
        tamper['injected_provenance'] = type(e).__name__
    for nm, mut in [('structure', lambda c: c.__setitem__('structure', dict(c['structure'], span_len=9))),
                    ('core_pins', lambda c: c.__setitem__('core_pins', [['x', '0']]))]:
        dd = json.loads(cp); mut(dd['candidate']); dd['sha256'] = m.sha(m.canon(dd['candidate']))
        try:
            m.M8World.restore(m.canon(dd)); tamper[nm] = 'ACCEPTED'
        except Exception as e:
            tamper[nm] = type(e).__name__
    aT, eT, oT = b0.step(True); aF, eF, oF = b0.step(False)
    rt = m.M8World.restore(x2.checkpoint())
    res['state_identity_observer_checkpoint'] = {
        'complete_image_fields': sorted(x2.complete_image().keys()),
        'record_inner_equal': aT.inner_digest() == aF.inner_digest(),
        'record_complete_equal': aT.complete_digest() == aF.complete_digest(),
        'record_credit_equal': aT.state.base.credit == aF.state.base.credit,
        'record_false_no_obs': eF == [] and oF is None,
        'record_true_obs': oT is not None,
        'checkpoint_equal_modes': aT.checkpoint() == aF.checkpoint(),
        'roundtrip_inner': rt.inner_digest() == x2.inner_digest(),
        'roundtrip_complete': rt.complete_digest() == x2.complete_digest(),
        'tamper': tamper,
        'all_tamper_rejected': all(v != 'ACCEPTED' for v in tamper.values()),
        'no_provenance_fields': sorted(x2.complete_image().keys()) == ['inner'],
    }
    # cost
    helper_ok = True
    for a in (0, 1, 20, 100):
        for c in (0, 1, 100, 1000):
            try:
                out = m._charge_credit(a, c); helper_ok &= (c <= a and out == a - c)
            except ValueError as e:
                helper_ok &= (c > a and str(e) == 'M8 credit insufficient')
    oldf = m.FORMATION_COST
    try:
        m.FORMATION_COST = 1000000
        try:
            b0.step(True); etr = None
        except Exception as e:
            etr = str(e)
        try:
            b0.step(False); efa = None
        except Exception as e:
            efa = str(e)
    finally:
        m.FORMATION_COST = oldf
    l1, _ = u1r.step(b0.state); l2, _ = u1r.step(b1.state); l3, _ = u1r.step(x2.state)
    res['cost_accounting'] = {
        'step1_cost': o1['commit']['cost_total'],
        'step1_delta': l1.base.credit - b1.state.base.credit,
        'step2_cost': o2['commit']['cost_total'],
        'step2_delta': l2.base.credit - x2.state.base.credit,
        'deltas_match': l1.base.credit - b1.state.base.credit == o1['commit']['cost_total']
                        and l2.base.credit - x2.state.base.credit == o2['commit']['cost_total'],
        'items_sum_match': all(sum(o['commit']['cost_items'].values()) == o['commit']['cost_total'] for o in (o1, o2)),
        'helper_ok': helper_ok,
        'synthetic_symmetric': etr == efa == 'M8 credit insufficient',
        'min_archive_credit': res['active_archive_replay']['min_legacy_successor_credit'],
    }

    # Gates.
    ar = res['active_archive_replay']
    wc = res['writer_capacity']
    be = res['blank_original_entry']
    mm = res['material_mediated_formation']
    sat = res['sustained_saturation_replacement']
    lh = res['last_hole_persistence']
    bp = res['birth_persistence']
    pf = res['preloaded_current_function_material']
    cc = res['causal_controls']
    so = res['state_identity_observer_checkpoint']
    ca = res['cost_accounting']
    gates = {
        'archive_320_full_exact':
            ar['preimages_total'] == 320 and ar['trigger_hits'] == 0
            and ar['inner_digest_exact'] == 320
            and ar['legacy_observation_canonical_equal'] == 320
            and ar['legacy_credit_equal'] == 320
            and ar['record_false_complete_equal_no_obs'] == 320,
        'writer_capacity_8_11_exact':
            wc['old_accepted_all'] and wc['m8_accept_all'] and wc['record_equal_all']
            and all(c['old_preserved'] and c['old_firstfill_preserved'] for c in wc['cases']),
        'blank_original_material_entry':
            be['initial_all_HOLE'] and be['initial_units'] == 0 and be['step1_trigger']
            and 'M8_FORM_OLD_MATERIAL_ORIGIN' in be['step1_events']
            and be['step1_old_write_preserved']
            and not be['negative_remove_history_trigger']
            and be['negative_remove_history_events'] == []
            and be['negative_remove_history_exact_old']
            and be['value_changes_p'] and not be['content_half_trigger']
            and be['content_half_events'] == [],
        'material_mediated_formation_3_of_3':
            mm['all_3_change_formed_p'] and mm['all_3_reads_actual'] and mm['all_3_feedback_reject'],
        'sustained_saturation_replacement':
            sat['max_units'] == 7 and sat['saturated_replacements'] >= 2
            and sat['maintenance_after_saturation'] and sat['replacement_changes_rule']
            and sat['state_size_bounded'],
        'last_hole_7_units_persist':
            lh['start_holes'] == 1 and lh['units_before'] == 7
            and lh['seven_preserved_both'] and lh['old_fill_preserved'],
        'birth_S1_S2_units_persist':
            bp['old_SEAL_accepted'] and bp['old_row_s'] == 2 and bp['m8_row_s'] == 2
            and bp['scope_allocated_live'] and bp['units_final'] == 7 and bp['all_seven_after_birth'],
        'preloaded_current_function_semantics_no_history_claim':
            pf['start_tick'] == 0 and pf['no_old_accepted'] and pf['trigger']
            and len(pf['produce']) >= 1 and len(pf['form']) >= 1 and len(pf['feedback']) >= 1
            and pf['explicit_no_formation_history_claim'],
        'causal_controls':
            cc['block_changes_formed_rule'] and cc['feedback_block_token12'] == 0
            and cc['single_key_delta_material'] == [12]
            and cc['single_key_H_unchanged'] and cc['single_key_credit_unchanged']
            and cc['resume_produce12'] and cc['resume_feedback12'],
        'state_identity_observer_checkpoint':
            so['complete_image_fields'] == ['inner'] and so['no_provenance_fields']
            and so['record_inner_equal'] and so['record_complete_equal']
            and so['record_credit_equal'] and so['record_false_no_obs'] and so['record_true_obs']
            and so['checkpoint_equal_modes'] and so['roundtrip_inner']
            and so['roundtrip_complete'] and so['all_tamper_rejected'],
        'costs_explicit_refusal':
            ca['deltas_match'] and ca['items_sum_match'] and ca['helper_ok']
            and ca['synthetic_symmetric'],
    }
    res['gates'] = gates
    res['status'] = 'M8_MATERIAL_LIFECYCLE_PASS' if all(gates.values()) else 'M8_FAIL'
    return res


if __name__ == '__main__':
    print(json.dumps(evaluate(), indent=2, sort_keys=True, ensure_ascii=False))
