#!/usr/bin/env python3
"""Deterministic zero-native evaluation of M5 accepted-write footprint,
versioned provenance and state-derived organization candidate."""
from __future__ import annotations
import gzip, hashlib, itertools, json, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import m5_candidate as m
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
    total = inner_eq = obs_eq = hist_eq = cred_eq = rec_eq = legal = trigger_hits = 0
    min_credit = None
    prov_updated_states = 0
    for i in range(0, 320, 8):
        group = rows[i:i + 8]; first = group[0]
        w = u1r.World.from_base(u1r.BaseWorld(
            first['profile'], tuple(map(tuple, first['history'])),
            first['tick'], tuple(r['token'] for r in group)))
        for r in group:
            mw = m.M5World.from_history(w)
            if m.recognize_units(mw.material, mw.prov)[0]:
                trigger_hits += 1
            lw, lo = u1r.step(w)
            min_credit = lw.base.credit if min_credit is None else min(min_credit, lw.base.credit)
            after, ev, obs = mw.step(True)
            total += 1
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
            if obs['commit']['provenance_updates_old']:
                prov_updated_states += 1
            af, ef, of = mw.step(False)
            if (af.inner_digest() == r['after'] and af.complete_digest() == after.complete_digest()
                    and af.state.base.credit == after.state.base.credit
                    and ef == [] and of is None):
                rec_eq += 1
            w = lw
    return {
        'authenticated_input': True,
        'archive_gz_sha256': raw_sha,
        'archive_jsonl_sha256': plain_sha,
        'preimages_total': total,
        'trigger_hits': trigger_hits,
        'legal_inner_successors': legal,
        'inner_digest_exact': inner_eq,
        'legacy_observation_canonical_equal': obs_eq,
        'legacy_history_equal': hist_eq,
        'legacy_credit_equal': cred_eq,
        'record_false_complete_equal_no_obs': rec_eq,
        'states_with_old_provenance_updates': prov_updated_states,
        'min_legacy_successor_credit': min_credit,
    }


def writer_fixture(target, value, initial=None, source_base=52, product_init=None):
    x = m.make_fixture(source_base=source_base, tape=(st.ABSENT,) * 64,
                       product_init=product_init)
    if initial is not None:
        x = x.with_material_cell(target, initial)
    rows = [list(r) for r in x.state.base.rows]
    rows[0][st.M:st.BORN] = [2, 1, 0, 0] * 23
    rows[0][st.M + 48:st.M + 52] = [0, 2, 0, 0]
    rows[0][st.P0] = target; rows[0][st.R0] = value
    rows = tuple(map(tuple, rows))
    h = [list(r) for r in rows]; h[0][st.R0] = (value + 1) % 3
    h = tuple(map(tuple, h))
    base = st.World('compat', rows, 0, (st.ABSENT,) * 64, 0, st.GRANT)
    return m.M5World(st.HistoryWorld(base, h), x.prov)


def evaluate():
    res = {
        'candidate_id': m.CANDIDATE_ID,
        'law': m.LAW_ID,
        'candidate_source_sha256': m.CANDIDATE_SHA,
        'frozen_core_pins': [list(x) for x in m.CORE_PINS],
        'structure': m.STRUCTURE,
        'new_natural_run': False,
        'ready_to_run': False,
        'frozen_u1r_invocation': (
            'Every M5 step calls frozen u1r.step (also record=False, solely to '
            'obtain actual accepted write footprint; record=False suppresses '
            'returned events/observation). No native=0 claim.'),
        'complete_state': 'M5World=(HistoryWorld, 92-cell provenance tuple); '
                          'provenance included in complete digest and checkpoint.',
    }
    res['active_archive_replay'] = archive_replay()

    # Normal three-step content-derived organization growth.
    x0 = m.make_fixture()
    x1, e1, o1 = x0.step(True)
    x2, e2, o2 = x1.step(True)
    x3, e3, o3 = x2.step(True)
    res['ordinary_three_steps'] = {
        'step1': {
            'units_start': [u['base'] for u in o1['commit']['organization_start']],
            'units_final': [u['base'] for u in o1['commit']['organization_final']],
            'events': [e['kind'] for e in e1],
            'products': {str(u['base']): [x1.material[c] for c in u['product']]
                         for u in o1['commit']['organization_final']},
            'formed': [(e['base'], e['new_p']) for e in e1 if e['kind'] == 'M5_FORM'],
            'cost_total': o1['commit']['cost_total'],
            'cost_items': o1['commit']['cost_items'],
            'legacy_obs_present': o1['legacy_observation'] is not None,
        },
        'step2': {
            'units_start': [u['base'] for u in o2['commit']['organization_start']],
            'units_final': [u['base'] for u in o2['commit']['organization_final']],
            'events': [e['kind'] for e in e2],
            'produced_bases': [e['base'] for e in e2 if e['kind'] == 'M5_PRODUCE'],
            'feedback_bases': [e['base'] for e in e2 if e['kind'] == 'M5_FEEDBACK'],
            'effective_products_bases': [p['base'] for p in o2['commit']['effective_products']],
            'formed': [(e['base'], e['new_p']) for e in e2 if e['kind'] == 'M5_FORM'],
            'cost_total': o2['commit']['cost_total'],
        },
        'step3': {
            'units_start': [u['base'] for u in o3['commit']['organization_start']],
            'units_final': [u['base'] for u in o3['commit']['organization_final']],
            'events': [e['kind'] for e in e3],
            'produced_bases': [e['base'] for e in e3 if e['kind'] == 'M5_PRODUCE'],
            'feedback_bases': [e['base'] for e in e3 if e['kind'] == 'M5_FEEDBACK'],
            'effective_products_bases': [p['base'] for p in o3['commit']['effective_products']],
            'formed': [(e['base'], e['new_p']) for e in e3 if e['kind'] == 'M5_FORM'],
            'cost_total': o3['commit']['cost_total'],
        },
    }

    # State/history-derived organization:
    # two different legal initial states -> different positions and functions.
    org_cases = []
    for kwargs in ({'source_base': 0, 'producer_p': (1, 0, 0, 0)},
                   {'source_base': 52, 'producer_p': (1, 1, 2, 0)}):
        z = m.make_fixture(**kwargs)
        a, e, o = z.step(True)
        org_cases.append({
            'initial': {'source_base': kwargs['source_base'],
                        'source_p': list(kwargs['producer_p'])},
            'start_units': [u['base'] for u in o['commit']['organization_start']],
            'start_products': {str(u['base']): u['product'] for u in o['commit']['organization_start']},
            'start_rule_coeffs': [u['rule_coeffs'] for u in o['commit']['organization_start']],
            'final_units': [u['base'] for u in o['commit']['organization_final']],
            'final_products': {str(u['base']): u['product'] for u in o['commit']['organization_final']},
            'produce_outputs': [(x['base'], x['output_map']) for x in e if x['kind'] == 'M5_PRODUCE'],
            'formed': [(x['base'], x['new_p']) for x in e if x['kind'] == 'M5_FORM'],
            'effective_bases': [x['base'] for x in o['commit']['effective_products']],
        })
    # Single material-cell perturbation outside unit core: blocks first blank
    # formation position -> next content-free organization location.
    xp = x0.with_material_cell(12, 0)
    xp1, ep, op = xp.step(True)
    # Input/history perturbation: token 0/1/2 changes runtime operand/outputs.
    tok_cases = []
    for tok in (0, 1, 2):
        z = m.make_fixture(tape=(tok,) * 64)
        a, e, o = z.step(True)
        tok_cases.append({
            'token': tok,
            'operand_R': o['commit']['runtime_operand']['operand_R'],
            'produces': [(x['base'], x['output_map']) for x in e if x['kind'] == 'M5_PRODUCE'],
            'formed_p': [(x['base'], x['new_p']) for x in e if x['kind'] == 'M5_FORM'],
        })
    # Rule content perturbation preserving valid signature: choose fixture with
    # another producer_p (different initial content) already in org_cases.
    res['state_history_derived_organization'] = {
        'two_state_organizations': org_cases,
        'two_states_differ_positions_or_rules':
            org_cases[0]['start_units'] != org_cases[1]['start_units']
            and org_cases[0]['start_products'] != org_cases[1]['start_products']
            and org_cases[0]['formed'] != org_cases[1]['formed'],
        'single_material_perturbation': {
            'perturbed_cell': 12, 'perturbed_value': 0,
            'normal_formed': [(e['base'], e['new_p']) for e in e1 if e['kind'] == 'M5_FORM'],
            'perturbed_formed': [(e['base'], e['new_p']) for e in ep if e['kind'] == 'M5_FORM'],
            'normal_final_units': [u['base'] for u in o1['commit']['organization_final']],
            'perturbed_final_units': [u['base'] for u in op['commit']['organization_final']],
            'formation_position_changed':
                [e['base'] for e in e1 if e['kind'] == 'M5_FORM']
                != [e['base'] for e in ep if e['kind'] == 'M5_FORM'],
        },
        'input_or_history_perturbation': tok_cases,
        'distinct_token_R': len({tuple(c['operand_R']) for c in tok_cases}),
        'distinct_token_produces': len({json.dumps(c['produces'], sort_keys=True)
                                        for c in tok_cases}),
        'distinct_token_formed_p': len({json.dumps(c['formed_p'], sort_keys=True)
                                        for c in tok_cases}),
    }

    # D M4-style firstfill controls: targets 80..82, source52 products60..62.
    firstfill_cases = []
    for target in (80, 81, 82):
        for value in range(3):
            x = writer_fixture(target, value)
            old, lo = u1r.step(x.state)
            after, e, o = x.step(True)
            accepted = [r for r in lo['accepted']
                        if ((1, st.M + target), value) in r['writes']]
            firstfill_cases.append({
                'target': target, 'value': value,
                'old_accepted_count': len(accepted),
                'old_firstfill': lo['firstfill'],
                'old_value': old.base.rows[1][st.M + target],
                'final_value': after.material[target],
                'old_value_preserved_end_to_end':
                    old.base.rows[1][st.M + target] == after.material[target] == value,
                'old_footprint_all_preserved': o['commit']['old_accepted_footprint_all_preserved'],
                'old_firstfill_all_preserved': o['commit']['old_firstfill_all_preserved'],
                'candidate_produced': any(z['kind'] == 'M5_PRODUCE' for z in e),
                'candidate_formed': any(z['kind'] == 'M5_FORM' for z in e),
                'protected': o['commit']['protected_old_material_offsets'],
            })
    res['d_firstfill_9_controls'] = {
        'cases': firstfill_cases,
        'count': len(firstfill_cases),
        'old_accepted_9': sum(c['old_accepted_count'] > 0 for c in firstfill_cases),
        'old_value_preserved_9': sum(c['old_value_preserved_end_to_end'] for c in firstfill_cases),
        'old_footprint_preserved_9': sum(c['old_footprint_all_preserved'] for c in firstfill_cases),
        'old_firstfill_preserved_9': sum(c['old_firstfill_all_preserved'] for c in firstfill_cases),
        'candidate_produced_9': sum(c['candidate_produced'] for c in firstfill_cases),
        'candidate_formed_9': sum(c['candidate_formed'] for c in firstfill_cases),
    }

    # D M4 same-value real accepted WRITE controls: targets 60..62 are source52
    # product cells, initial material equals supplied old value.
    same_cases = []
    for target in (60, 61, 62):
        for value in range(3):
            pinit = [m.HOLE, m.HOLE, m.HOLE]
            pinit[target - 60] = value
            x = writer_fixture(target, value, source_base=52, product_init=tuple(pinit))
            before_prov = list(x.prov[target])
            old, lo = u1r.step(x.state)
            after, e, o = x.step(True)
            accepted = [r for r in lo['accepted']
                        if ((1, st.M + target), value) in r['writes']]
            same_cases.append({
                'target': target, 'value': value,
                'initial_material': x.material[target],
                'old_accepted_count': len(accepted),
                'old_value': old.base.rows[1][st.M + target],
                'final_value': after.material[target],
                'final_equals_old': after.material[target] == old.base.rows[1][st.M + target],
                'same_value_final_preserved':
                    after.material[target] == old.base.rows[1][st.M + target] == value,
                'old_footprint_all_preserved': o['commit']['old_accepted_footprint_all_preserved'],
                'arbitration_accepted': [a for a in o['commit']['arbitration'] if a['accepted']],
                'arbitration_rejected': [a for a in o['commit']['arbitration'] if not a['accepted']],
                'produced': any(z['kind'] == 'M5_PRODUCE' for z in e),
                'prov_before': before_prov,
                'prov_after': list(after.prov[target]),
                'prov_new_version_event':
                    after.prov[target][2] == m.KIND_OLD_WRITE
                    and after.prov[target][0] == old.base.tick
                    and after.prov[target] != before_prov,
                'candidate_writes_to_target':
                    [w for w in o['commit']['candidate_writes_applied']
                     if w['cell'] == target],
            })
    res['d_same_value_9_controls'] = {
        'cases': same_cases,
        'count': len(same_cases),
        'old_accepted_9': sum(c['old_accepted_count'] > 0 for c in same_cases),
        'same_value_preserved_9': sum(c['same_value_final_preserved'] for c in same_cases),
        'old_footprint_preserved_9': sum(c['old_footprint_all_preserved'] for c in same_cases),
        'new_version_event_9': sum(c['prov_new_version_event'] for c in same_cases),
        'arbitrated_rejected_9': sum(len(c['arbitration_rejected']) > 0 for c in same_cases),
        'candidate_never_writes_target_9': sum(
            len(c['candidate_writes_to_target']) == 0 for c in same_cases),
    }

    # Mixed provenance / raw inventory: channel filled by old write + inventory.
    xmix = writer_fixture(60, 2, source_base=52, product_init=(0, 1, 2))
    oldm, lom = u1r.step(xmix.state)
    afterm, em, om = xmix.step(True)
    res['mixed_provenance_inventory'] = {
        'initial_channel': [0, 1, 2],
        'old_write_target': 60, 'old_write_value': 2,
        'old_value': oldm.base.rows[1][st.M + 60],
        'final_channel': [afterm.material[60], afterm.material[61], afterm.material[62]],
        'old_preserved': afterm.material[60] == oldm.base.rows[1][st.M + 60] == 2,
        'events': [z['kind'] for z in em],
        'no_M5_PRODUCE': not any(z['kind'] == 'M5_PRODUCE' for z in em),
        'no_M5_FORM': not any(z['kind'] == 'M5_FORM' for z in em),
        'raw_inventory_event': any(z['kind'] == 'M5_RAW_INVENTORY_NOT_EFFECTIVE_PRODUCT' for z in em),
        'raw_inventory_attributed_false': all(
            not ch['attributed_to_current_producer']
            for z in em if z['kind'] == 'M5_RAW_INVENTORY_NOT_EFFECTIVE_PRODUCT'
            for ch in z['channels']),
        'final_units': [u['base'] for u in m.recognize_units(afterm.material, afterm.prov)[0]],
    }

    # Versioned stale/blocked provenance and feedback invalid/restore.
    # Step2 normal effective products [0,12]; block A production base0:
    # A leftover product cells tick1 are complete values but stale, ignored;
    # only B effective; formation changes accordingly.
    xb, eb, ob = m.counterfactual_step(x1, record=True, block_production=(0,))
    res['stale_provenance_blocked_producer'] = {
        'A_product_cells_after_block': [xb.material[c] for c in x1 and m.recognize_units(x1.material, x1.prov)[0][0]['product']],
        'A_product_provenance_ticks': [list(xb.prov[c][:2]) for c in
                                       m.recognize_units(x1.material, x1.prov)[0][0]['product']],
        'normal_step2_effective_bases': [p['base'] for p in o2['commit']['effective_products']],
        'blocked_step2_effective_bases': [p['base'] for p in ob['commit']['effective_products']],
        'A_effective_in_blocked': any(p['base'] == 0 for p in ob['commit']['effective_products']),
        'normal_formed': [(z['base'], z['new_p']) for z in e2 if z['kind'] == 'M5_FORM'],
        'blocked_formed': [(z['base'], z['new_p']) for z in eb if z['kind'] == 'M5_FORM'],
        'formation_function_changed':
            [(z['base'], z['new_p']) for z in e2 if z['kind'] == 'M5_FORM']
            != [(z['base'], z['new_p']) for z in eb if z['kind'] == 'M5_FORM'],
    }
    # Feedback source invalid: after step1 set A token 0 via single-key (product
    # provenance remains tick1); next step A production skipped, feedback sees
    # stale tick != current tick -> SOURCE_INVALID, token remains 0.
    x_stale = x1.with_material_cell(0, 0)
    xsf, esf, osf = x_stale.step(True)
    restore = xsf.with_material_cell(0, 1)
    xr, er, orr = restore.step(True)
    res['feedback_version_invalid_restore'] = {
        'A_token_before_step': x_stale.material[0],
        'A_product_prov_before': [list(x_stale.prov[c]) for c in (8, 9, 10)],
        'feedback_source_invalid_event':
            any(z['kind'] == 'M5_FEEDBACK_SOURCE_INVALID' and z['base'] == 0 for z in esf),
        'A_token_after_stale_feedback': xsf.material[0],
        'A_not_attributed': any(z['kind'] == 'M5_FEEDBACK_SOURCE_INVALID' and z['base'] == 0
                                and z['attributed_to_current_producer'] is False for z in esf),
        'restore_material_delta_cells': [i for i in range(92)
                                         if xsf.material[i] != restore.material[i]],
        'restore_prov_delta_cells': [i for i in range(92)
                                     if xsf.prov[i] != restore.prov[i]],
        'restore_history_unchanged': xsf.state.history == restore.state.history,
        'restore_credit_unchanged': xsf.state.base.credit == restore.state.base.credit,
        'resumed_A_feedback_restored': any(
            z['kind'] == 'M5_FEEDBACK' and z['base'] == 0 for z in er),
        'resumed_A_token': xr.material[0],
    }

    # Blocking individual production before formation changes actual
    # composition (M5 does not need 27 repeat but one exact causal control).
    xblockA, eba, oba = m.counterfactual_step(x1, record=True, block_production=(0,))
    xblockB, ebb, obb = m.counterfactual_step(x1, record=True, block_production=(12,))
    res['formation_causal_block'] = {
        'block_A_effective_bases': [p['base'] for p in oba['commit']['effective_products']],
        'block_B_effective_bases': [p['base'] for p in obb['commit']['effective_products']],
        'block_A_formed': [(z['base'], z['new_p']) for z in eba if z['kind'] == 'M5_FORM'],
        'block_B_formed': [(z['base'], z['new_p']) for z in ebb if z['kind'] == 'M5_FORM'],
        'normal_formed': [(z['base'], z['new_p']) for z in e2 if z['kind'] == 'M5_FORM'],
        'causal_changes':
            [(z['base'], z['new_p']) for z in eba if z['kind'] == 'M5_FORM']
            != [(z['base'], z['new_p']) for z in e2 if z['kind'] == 'M5_FORM']
            and [(z['base'], z['new_p']) for z in ebb if z['kind'] == 'M5_FORM']
            != [(z['base'], z['new_p']) for z in e2 if z['kind'] == 'M5_FORM'],
    }

    # Record/observer/checkpoint/provenance schema.
    aT, eT, oT = x0.step(True)
    aF, eF, oF = x0.step(False)
    res['observer_noninterference'] = {
        'inner_digest_equal': aT.inner_digest() == aF.inner_digest(),
        'complete_digest_equal': aT.complete_digest() == aF.complete_digest(),
        'provenance_equal': aT.prov == aF.prov,
        'credit_equal': aT.state.base.credit == aF.state.base.credit,
        'history_equal': aT.state.history == aF.state.history,
        'record_false_events_empty': eF == [],
        'record_false_obs_none': oF is None,
        'record_true_obs_present': oT is not None,
        'checkpoint_equal': aT.checkpoint() == aF.checkpoint(),
    }
    cp = x1.checkpoint()
    rt = m.M5World.restore(cp)
    tamper = {}

    def check_tamper(name, mutate):
        bad = json.loads(cp)
        mutate(bad)
        bad['sha256'] = m.sha(m.canon(bad['candidate']))
        try:
            m.M5World.restore(m.canon(bad)); tamper[name] = 'ACCEPTED'
        except Exception as e:
            tamper[name] = type(e).__name__
    bad = json.loads(cp); bad['sha256'] = '0' * 64
    try:
        m.M5World.restore(m.canon(bad)); tamper['outer_hash'] = 'ACCEPTED'
    except Exception as e:
        tamper['outer_hash'] = type(e).__name__
    check_tamper('structure', lambda d: d['candidate'].__setitem__(
        'structure', dict(d['candidate']['structure'], unit_align=99)))
    check_tamper('core_pins', lambda d: d['candidate'].__setitem__('core_pins', [['x', '00']]))
    check_tamper('candidate_source', lambda d: d['candidate'].__setitem__('candidate_source_sha256', '0' * 64))
    check_tamper('provenance', lambda d: d['candidate'].__setitem__('provenance', []))
    res['checkpoint_provenance'] = {
        'roundtrip_inner_equal': rt.inner_digest() == x1.inner_digest(),
        'roundtrip_provenance_equal': rt.prov == x1.prov,
        'roundtrip_complete_digest_equal': rt.complete_digest() == x1.complete_digest(),
        'roundtrip_checkpoint_equal': rt.checkpoint() == cp,
        'provenance_length': len(x1.prov),
        'tamper_rejection': tamper,
    }

    # Single-key true material X-only + provenance cell accounting.
    xsk = x0.with_material_cell(1, 2)
    res['single_key'] = {
        'material_delta_cells': [i for i in range(92) if x0.material[i] != xsk.material[i]],
        'prov_delta_cells': [i for i in range(92) if x0.prov[i] != xsk.prov[i]],
        'history_unchanged': x0.state.history == xsk.state.history,
        'credit_unchanged': x0.state.base.credit == xsk.state.base.credit,
        'legal': st.legal(xsk.state.base.rows, xsk.tick),
        'prov_changed_entry': list(xsk.prov[1]),
    }

    # Credit accounting / helper / synthetic refusal.
    helper_ok = True
    for avail in (0, 1, 20, 50, 100):
        for cost in (0, 1, 50, 1000):
            try:
                out = m._charge_credit(avail, cost)
                helper_ok &= (cost <= avail and out == avail - cost)
            except ValueError as e:
                helper_ok &= (cost > avail and str(e) == 'M5 credit insufficient')
    old_p = m.PRODUCER_COST
    try:
        m.PRODUCER_COST = 1000000
        try:
            x0.step(True); eTcr = None
        except Exception as e:
            eTcr = str(e)
        try:
            x0.step(False); eFcr = None
        except Exception as e:
            eFcr = str(e)
    finally:
        m.PRODUCER_COST = old_p
    # credit delta to legacy for normal steps
    l1, _ = u1r.step(x0.state); l2, _ = u1r.step(x1.state); l3, _ = u1r.step(x2.state)
    res['cost_accounting'] = {
        'step1_cost': o1['commit']['cost_total'],
        'step1_items': o1['commit']['cost_items'],
        'step1_credit_delta': l1.base.credit - x1.state.base.credit,
        'step1_delta_matches_cost': l1.base.credit - x1.state.base.credit == o1['commit']['cost_total'],
        'step2_cost': o2['commit']['cost_total'],
        'step2_credit_delta': l2.base.credit - x2.state.base.credit,
        'step2_delta_matches_cost': l2.base.credit - x2.state.base.credit == o2['commit']['cost_total'],
        'step3_cost': o3['commit']['cost_total'],
        'step3_credit_delta': l3.base.credit - x3.state.base.credit,
        'step3_delta_matches_cost': l3.base.credit - x3.state.base.credit == o3['commit']['cost_total'],
        'items_sums_match':
            all(sum(o['commit']['cost_items'].values()) == o['commit']['cost_total']
                for o in (o1, o2, o3)),
        'helper_all_ok': helper_ok,
        'min_archive_credit': res['active_archive_replay']['min_legacy_successor_credit'],
        'synthetic_stress_true': eTcr,
        'synthetic_stress_false': eFcr,
        'synthetic_symmetric_insufficient': eTcr == eFcr == 'M5 credit insufficient',
    }

    # 27 source P payloads regression (same ordinary 3-step horizon; not a new
    # fixed-role claim, just robustness of uniform content-derived law).
    c27 = {'n': 0, 'step1_produce_form_feedback': 0, 'step2_AB_form_feedback': 0,
           'step3_produce_feedback': 0, 'formed_new_p_distinct_from_source': 0}
    for y in itertools.product(range(3), repeat=3):
        p = (1,) + y
        z = m.make_fixture(producer_p=p)
        a, ea, oa = z.step(True)
        b, eb27, ob = a.step(True)
        c, ec27, oc = b.step(True)
        c27['n'] += 1
        c27['step1_produce_form_feedback'] += (
            len([x for x in ea if x['kind'] == 'M5_PRODUCE']) == 1
            and len([x for x in ea if x['kind'] == 'M5_FORM']) == 1
            and len([x for x in ea if x['kind'] == 'M5_FEEDBACK']) == 1)
        c27['step2_AB_form_feedback'] += (
            len([x for x in eb27 if x['kind'] == 'M5_PRODUCE']) == 2
            and len([x for x in eb27 if x['kind'] == 'M5_FORM']) == 1
            and len([x for x in eb27 if x['kind'] == 'M5_FEEDBACK']) == 2)
        c27['step3_produce_feedback'] += (
            len([x for x in ec27 if x['kind'] == 'M5_PRODUCE']) == 3
            and len([x for x in ec27 if x['kind'] == 'M5_FEEDBACK']) == 3)
        formed = [x for x in ea if x['kind'] == 'M5_FORM']
        c27['formed_new_p_distinct_from_source'] += (
            bool(formed) and tuple(formed[0]['new_p']) != p)
    res['source_27_regression'] = c27

    # Gates.
    ar = res['active_archive_replay']
    ff = res['d_firstfill_9_controls']
    sv = res['d_same_value_9_controls']
    mix = res['mixed_provenance_inventory']
    org = res['state_history_derived_organization']
    stale = res['stale_provenance_blocked_producer']
    fb = res['feedback_version_invalid_restore']
    fbprobe = res['observer_noninterference']
    gates = {
        'active_always_content_derived_no_switch':
            'composition_enabled' not in (HERE / 'm5_candidate.py').read_text()
            and sorted(m.M5World.__dataclass_fields__.keys()) == ['prov', 'state'],
        'archive_320_inner_obs_history_credit_record':
            ar['preimages_total'] == 320 and ar['trigger_hits'] == 0
            and ar['legal_inner_successors'] == 320
            and ar['inner_digest_exact'] == 320
            and ar['legacy_observation_canonical_equal'] == 320
            and ar['legacy_history_equal'] == 320
            and ar['legacy_credit_equal'] == 320
            and ar['record_false_complete_equal_no_obs'] == 320,
        'actual_accepted_same_value_9_preserved':
            sv['old_accepted_9'] == 9 and sv['same_value_preserved_9'] == 9
            and sv['old_footprint_preserved_9'] == 9
            and sv['new_version_event_9'] == 9
            and sv['arbitrated_rejected_9'] == 9
            and sv['candidate_never_writes_target_9'] == 9,
        'firstfill_9_preserved_and_candidate_commits':
            ff['old_accepted_9'] == 9 and ff['old_value_preserved_9'] == 9
            and ff['old_footprint_preserved_9'] == 9
            and ff['old_firstfill_preserved_9'] == 9
            and ff['candidate_produced_9'] == 9 and ff['candidate_formed_9'] == 9,
        'mixed_inventory_not_attributed_no_form':
            mix['old_preserved'] and mix['no_M5_PRODUCE'] and mix['no_M5_FORM']
            and mix['raw_inventory_event'] and mix['raw_inventory_attributed_false'],
        'ordinary_three_step_content_derived_growth':
            res['ordinary_three_steps']['step1']['events']
            == ['M5_PRODUCE', 'M5_FORM', 'M5_FEEDBACK']
            and res['ordinary_three_steps']['step2']['produced_bases'] == [0, 12]
            and res['ordinary_three_steps']['step2']['feedback_bases'] == [0, 12]
            and res['ordinary_three_steps']['step2']['units_final'] == [0, 12, 24]
            and res['ordinary_three_steps']['step3']['produced_bases'] == [0, 12, 24]
            and res['ordinary_three_steps']['step3']['feedback_bases'] == [0, 12, 24]
            and 36 in res['ordinary_three_steps']['step3']['units_final'],
        'state_history_derived_organization':
            org['two_states_differ_positions_or_rules']
            and org['single_material_perturbation']['formation_position_changed']
            and org['distinct_token_R'] == 3
            and org['distinct_token_produces'] == 3
            and org['distinct_token_formed_p'] == 3,
        'stale_provenance_ignored':
            not stale['A_effective_in_blocked']
            and stale['normal_step2_effective_bases'] == [0, 12]
            and stale['blocked_step2_effective_bases'] == [12]
            and stale['formation_function_changed'],
        'feedback_version_invalid_and_single_key_restore':
            fb['feedback_source_invalid_event'] and fb['A_not_attributed']
            and fb['A_token_after_stale_feedback'] == 0
            and fb['restore_material_delta_cells'] == [0]
            and fb['restore_prov_delta_cells'] == [0]
            and fb['restore_history_unchanged'] and fb['restore_credit_unchanged']
            and fb['resumed_A_feedback_restored'] and fb['resumed_A_token'] == 1,
        'formation_causal_block': res['formation_causal_block']['causal_changes'],
        'observer_record_checkpoint':
            all(fbprobe.values())
            and res['checkpoint_provenance']['roundtrip_inner_equal']
            and res['checkpoint_provenance']['roundtrip_provenance_equal']
            and res['checkpoint_provenance']['roundtrip_complete_digest_equal']
            and res['checkpoint_provenance']['roundtrip_checkpoint_equal']
            and all(v != 'ACCEPTED' for v in tamper.values()),
        'single_key_material_X_only_H_credit_preserved':
            res['single_key']['material_delta_cells'] == [1]
            and res['single_key']['prov_delta_cells'] == [1]
            and res['single_key']['history_unchanged']
            and res['single_key']['credit_unchanged']
            and res['single_key']['legal'],
        'costs_explicit_and_refusal_symmetric':
            res['cost_accounting']['step1_delta_matches_cost']
            and res['cost_accounting']['step2_delta_matches_cost']
            and res['cost_accounting']['step3_delta_matches_cost']
            and res['cost_accounting']['items_sums_match']
            and helper_ok
            and res['cost_accounting']['synthetic_symmetric_insufficient'],
        'source_27_regression_hold':
            c27['n'] == 27 and c27['step1_produce_form_feedback'] == 27
            and c27['step2_AB_form_feedback'] == 27
            and c27['step3_produce_feedback'] == 27,
    }
    res['gates'] = gates
    res['status'] = 'M5_ACCEPTED_WRITE_VERSIONED_STATE_DERIVED_PASS' if all(gates.values()) else 'M5_FAIL'
    return res


if __name__ == '__main__':
    print(json.dumps(evaluate(), indent=2, sort_keys=True, ensure_ascii=False))
