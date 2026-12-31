#!/usr/bin/env python3
"""Deterministic zero-native evaluation of M7 stateless common-state/
blank-origin/resource-closed candidate."""
from __future__ import annotations
import gzip, hashlib, json, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import m7_candidate as m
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
            mw = m.M7World.from_history(w)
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


def dense_parent_fixture(n_writers, target=80, value=1, tape=None):
    """Legal dense row1 state (no holes) with n real old parent WRITE
    instructions agreeing on target/value; frozen accepted n writers. No M7
    candidate material domain (no holes, no signed unit)."""
    mat = [0] * 92
    mat[target] = m.HOLE  # so old writes firstfill target ternary, dense except target
    e0 = e1 = 1
    row0 = list(st.free(e0)); row0[st.S] = 2; row0[st.CHILD] = st.handle(1, e1)
    row0[st.M:st.BORN] = [2, 1, 0, 0] * 23
    for i in range(n_writers):
        row0[st.M + 48 + 4 * i:st.M + 52 + 4 * i] = [0, 2, 0, 0]
    row0[st.P0] = int(target); row0[st.R0] = int(value)
    row1 = list(m._row(E=e1, S=1, mat=mat, parent=st.handle(0, e0)))
    row2 = list(st.free(0))
    rows = (tuple(row0), tuple(row1), tuple(row2))
    h = [list(r) for r in rows]
    h[0][st.R0] = (int(value) + 1) % 3
    h = tuple(tuple(r) for r in h)
    tape = (st.ABSENT,) * 64 if tape is None else tuple(tape)
    base = st.World('compat', rows, 0, tape, 0, st.GRANT)
    return m.M7World(st.HistoryWorld(base, h))


def attach_old_writer(machine, target, value, op=(0, 2, 0, 0), dual=False,
                      active=True):
    rows = [list(r) for r in machine.state.base.rows]
    rows[0][st.M:st.BORN] = [2, 1, 0, 0] * 23
    rows[0][st.M + 48:st.M + 52] = op
    if dual:
        rows[0][st.M + 52:st.M + 56] = op
    rows[0][st.P0] = int(target); rows[0][st.R0] = int(value)
    rows = tuple(map(tuple, rows))
    h = [list(r) for r in rows]
    if op == (1, 1, 0, 0):
        h[0][st.M + 48] = 2
    elif active:
        h[0][st.R0] = (int(value) + 1) % 3
    h = tuple(tuple(r) for r in h)
    base = st.World('compat', rows, machine.tick, (st.ABSENT,) * 64, 0, st.GRANT)
    return m.M7World(st.HistoryWorld(base, h))


def evaluate():
    res = {
        'candidate_id': m.CANDIDATE_ID, 'law': m.LAW_ID,
        'candidate_source_sha256': m.CANDIDATE_SHA,
        'frozen_core_pins': [list(x) for x in m.CORE_PINS],
        'structure': m.STRUCTURE, 'new_natural_run': False,
        'ready_to_run': False,
        'frozen_u1r_invocation': (
            'Every M7 step calls frozen u1r.step (both record modes; record=False '
            'suppresses returned observation/events). No native=0 claim.'),
        'complete_state': 'Exactly frozen HistoryWorld; no provenance tags, '
                          'writer arrays, or cumulative sequence counters.',
    }
    res['active_archive_replay'] = archive_replay()

    # Full frozen legal writer multiplicity capacity.
    cap_cases = []
    for n in (8, 9, 10, 11):
        x = dense_parent_fixture(n)
        old, lo = u1r.step(x.state)
        acc = [r for r in lo['accepted'] if ((1, st.M + 80), 1) in r['writes']]
        aft, e, o = x.step(True)
        aftf, ef, of = x.step(False)
        cap_cases.append({
            'n': n, 'old_accepted': len(acc), 'old_credit': old.base.credit,
            'm7_trigger': o['commit']['trigger'],
            'm7_accept': aft.inner_digest() == old.digest(),
            'record_false_equal': aftf.inner_digest() == aft.inner_digest() and ef == [] and of is None,
            'old_fields_preserved': o['commit']['old_accepted_footprint_all_preserved'],
            'old_firstfill_preserved': o['commit']['old_firstfill_all_preserved'],
            'final_cell80': aft.material[80],
        })
    res['writer_capacity_8_11'] = {
        'cases': cap_cases,
        'all_old_accepted': all(c['old_accepted'] == c['n'] for c in cap_cases),
        'all_m7_accept_exact_old': all(c['m7_accept'] for c in cap_cases),
        'all_record_false_equal': all(c['record_false_equal'] for c in cap_cases),
    }

    # High-tick / history-length boundary: no seq metadata; long tick continues.
    xb = m.make_blank_origin_fixture()
    xb1, eb1, ob1 = xb.step(True)
    # Build a legal high-tick state from xb1 with same rows/history freshness.
    rows = xb1.state.base.rows
    hb = st.World('compat', rows, 1000000,
                  xb1.state.base.tape, min(xb1.state.base.cursor, len(xb1.state.base.tape)),
                  st.GRANT)
    high = m.M7World(st.HistoryWorld(hb, rows))
    old_h, lo_h = u1r.step(high.state)
    aft_h, e_h, o_h = high.step(True)
    aft_hf, ef_h, of_h = high.step(False)
    res['high_tick_history_length'] = {
        'start_tick': high.tick,
        'old_tick_after': old_h.base.tick,
        'm7_tick_after': aft_h.state.base.tick,
        'old_succeeds': True,
        'm7_succeeds': aft_h.inner_digest() is not None,
        'trigger': o_h['commit']['trigger'],
        'record_false_equal': aft_hf.inner_digest() == aft_h.inner_digest() and ef_h == [] and of_h is None,
        'complete_image_keys': sorted(aft_h.complete_image().keys()),
        'state_size_bytes':
            len(m.canon(aft_h.complete_image())),
    }

    # Original blank material endogenous entry via real frozen old write.
    b0 = m.make_blank_origin_fixture()
    b1, eb1, ob1 = b0.step(True)
    b2, eb2, ob2 = b1.step(True)
    b3, eb3, ob3 = b2.step(True)
    # Negative arms: remove R0 history activation; change supplied value;
    # content-half old write (offset <48) should not qualify rule formation.
    bnoh = attach_old_writer(b0, 90, 1, active=False)
    bna, ena, ona = bnoh.step(True)
    bval = m.make_blank_origin_fixture(target=90, value=2)
    bva, eva, ova = bval.step(True)
    bcontent = m.make_blank_origin_fixture(target=5, value=1)
    bca, eca, oca = bcontent.step(True)
    res['blank_original_material_entry'] = {
        'initial_row1_all_HOLE': all(v == m.HOLE for v in b0.material),
        'initial_units': len(m.recognize_units(b0.material)),
        'step1_trigger': ob1['commit']['trigger'],
        'step1_blank_origin_pre_state': ob1['commit']['blank_origin_pre_state'],
        'step1_old_material_writes': ob1['commit']['old_material_writes'],
        'step1_events': [e['kind'] for e in eb1],
        'step1_form_mode': [e['mode'] for e in eb1 if 'FORM' in e['kind']],
        'step1_old_write_preserved': b1.material[90] == 1 and ob1['commit']['old_accepted_footprint_all_preserved'],
        'step1_units_final': [u['base'] for u in ob1['commit']['organization_final']],
        'step1_formed_p': [e['new_p'] for e in eb1 if 'FORM' in e['kind']],
        'negative_remove_history_activation_trigger': ona['commit']['trigger'],
        'negative_remove_history_activation_events': [e['kind'] for e in ena],
        'negative_remove_history_activation_exact_old':
            bna.inner_digest() == u1r.step(bnoh.state)[0].digest(),
        'value2_trigger': ova['commit']['trigger'],
        'value2_formed_p': [e['new_p'] for e in eva if 'FORM' in e['kind']],
        'value_change_changes_formed_p':
            [e['new_p'] for e in eb1 if 'FORM' in e['kind']]
            != [e['new_p'] for e in eva if 'FORM' in e['kind']],
        'negative_content_half_write_trigger': oca['commit']['trigger'],
        'negative_content_half_write_events': [e['kind'] for e in eca],
        'ordinary_multi_step': {
            'step2_units': [u['base'] for u in ob2['commit']['organization_final']],
            'step2_events': [e['kind'] for e in eb2],
            'step2_form': [(e['base'], e['new_p']) for e in eb2 if 'FORM' in e['kind']],
            'step3_units': [u['base'] for u in ob3['commit']['organization_final']],
            'step3_events': [e['kind'] for e in eb3],
            'step3_form': [(e['base'], e['new_p']) for e in eb3 if 'FORM' in e['kind']],
        },
    }

    # Sustained saturation / maintenance under fixed state/resource (9 steps).
    sat = []
    xs = m.make_blank_origin_fixture(); cur = xs
    for k in range(1, 10):
        cur, e, o = cur.step(True)
        units = [u['base'] for u in o['commit']['organization_final']]
        prod = [e['base'] for e in e if e['kind'] == 'M7_PRODUCE']
        fb = [e['base'] for e in e if e['kind'] == 'M7_FEEDBACK']
        forms = [e['base'] for e in e if 'FORM' in e['kind']]
        sat.append({'step': k, 'tick': cur.tick, 'units': units,
                    'produce': prod, 'feedback': fb, 'forms': forms,
                    'complete_size': len(m.canon(cur.complete_image()))})
    res['sustained_saturation'] = {
        'steps': sat,
        'final_units_count': len(sat[-1]['units']),
        'no_lifetime_counter_state': sorted(cur.complete_image().keys()) == ['inner'],
        'maintenance_after_saturation':
            len(sat[-1]['produce']) == len(sat[-1]['units'])
            and len(sat[-1]['feedback']) == len(sat[-1]['units']),
        'max_units': max(len(z['units']) for z in sat),
        'state_size_stable_all_steps': len({z['complete_size'] for z in sat}) <= 4,
    }

    # Old core write / lifecycle / dual writer on M7.
    ui0 = [u for u in m.recognize_units(b2.material) if u['base'] == 0][0]
    # changed coefficient breaks signature; source0 no longer recognized.
    newco = (ui0['p'][1] + 1) % 3
    wc = attach_old_writer(b2, 1, newco)
    oldc, loc = u1r.step(wc.state)
    aftc, ec, oc = wc.step(True)
    # SEAL: fill holes then old SEAL row1 S1->S2
    xseal = b2
    for i, v in enumerate(xseal.material):
        if v == m.HOLE:
            xseal = xseal.with_material_cell(i, 0)
    wseal = attach_old_writer(xseal, 60, 0, op=(1, 1, 0, 0))
    old_s, los = u1r.step(wseal.state)
    aft_s, es, os_ = wseal.step(True)
    # dual writers on b1 target90? choose existing cell maybe90; old writes same.
    wdual = attach_old_writer(b1, 90, 1, dual=True)
    old_d, lod = u1r.step(wdual.state)
    aft_d, ed, od = wdual.step(True)
    dual_acc = [r for r in lod['accepted'] if ((1, st.M + 90), 1) in r['writes']]
    res['old_core_lifecycle_dual'] = {
        'core_changed': {
            'old_accepted': len([r for r in loc['accepted'] if ((1, st.M + 1), newco) in r['writes']]),
            'old_final_cell1': oldc.base.rows[1][st.M + 1],
            'm7_final_cell1': aftc.material[1],
            'old_preserved': aftc.material[1] == oldc.base.rows[1][st.M + 1],
            'unit0_recognized_after': any(u['base'] == 0 for u in m.recognize_units(aftc.material)),
            'unit0_produced': any(e['kind'] == 'M7_PRODUCE' and e['base'] == 0 for e in ec),
        },
        'seal': {
            'old_accepted_SEAL': any(r['kind'] == 'SEAL' for r in los['accepted']),
            'old_S': old_s.base.rows[1][st.S], 'm7_S': aft_s.state.base.rows[1][st.S],
            'scope_post_old': os_['commit']['scope_s1_post_old'],
            'trigger': os_['commit']['trigger'], 'events': [e['kind'] for e in es],
            'inner_exact_old': aft_s.inner_digest() == old_s.digest(),
        },
        'dual': {
            'accepted_dual': len(dual_acc),
            'writers_by_cell_len': len(od['commit']['old_writers_by_cell'].get('90', [])),
            'old_final90': old_d.base.rows[1][st.M + 90],
            'm7_final90': aft_d.material[90],
            'old_preserved': aft_d.material[90] == old_d.base.rows[1][st.M + 90],
            'state_has_no_writer_field': sorted(aft_d.complete_image().keys()) == ['inner'],
        },
    }

    # Strict state: no provenance labels; extra injected provenance fields
    # rejected even with recomputed hash; no label swap channel.
    cp = b2.checkpoint()
    tamper = {}
    d = json.loads(cp)
    d['candidate']['provenance'] = [[0, 0, 1, [1] * 8, 1] for _ in range(92)]
    d['sha256'] = m.sha(m.canon(d['candidate']))
    try:
        m.M7World.restore(m.canon(d)); tamper['injected_provenance'] = 'ACCEPTED'
    except Exception as e:
        tamper['injected_provenance'] = type(e).__name__
    for name, mut in [
        ('structure', lambda c: c.__setitem__('structure', dict(c['structure'], unit_align=9))),
        ('core_pins', lambda c: c.__setitem__('core_pins', [['x', '0']])),
        ('candidate_source', lambda c: c.__setitem__('candidate_source_sha256', '0' * 64)),
    ]:
        dd = json.loads(cp); mut(dd['candidate']); dd['sha256'] = m.sha(m.canon(dd['candidate']))
        try:
            m.M7World.restore(m.canon(dd)); tamper[name] = 'ACCEPTED'
        except Exception as e:
            tamper[name] = type(e).__name__
    bad = json.loads(cp); bad['sha256'] = '0' * 64
    try:
        m.M7World.restore(m.canon(bad)); tamper['outer_hash'] = 'ACCEPTED'
    except Exception as e:
        tamper['outer_hash'] = type(e).__name__
    # Same inner state has deterministic behavior (no mutable labels).
    sameA, eA, oA = b2.step(True)
    sameB, eB, oB = m.M7World(b2.state).step(True)
    res['no_mutable_label_state'] = {
        'complete_image_fields': sorted(b2.complete_image().keys()),
        'same_inner_behavior_identical':
            sameA.inner_digest() == sameB.inner_digest()
            and [e['kind'] for e in eA] == [e['kind'] for e in eB],
        'extra_provenance_rejected': tamper['injected_provenance'] != 'ACCEPTED',
        'tamper_rejection': tamper,
        'all_tamper_rejected': all(v != 'ACCEPTED' for v in tamper.values()),
    }

    # Production certificate / dormant token no feedback; mixed inventory.
    # Block unit0 production at b2; units b2 [0,12,24]; effective only 12,24.
    xblk, eblk, oblk = m.counterfactual_step(b2, block_production=(0,))
    # Dormant token0 unit on b1: set token0; no production current -> no feedback.
    xdorm = b1.with_material_cell(0, 0)
    xdf, edf, odf = xdorm.step(True)
    # Mixed inventory: block all production except maybe old protected on unit0
    # product cell8; make old write change cell8; block production others.
    wmix = attach_old_writer(b2, 8, 2)
    oldm, lom = u1r.step(wmix.state)
    aftm, em, om = m.counterfactual_step(wmix, block_production=(0, 12))
    res['certificate_and_inventory'] = {
        'block_unit0_effective': [p['base'] for p in oblk['commit']['effective_products']],
        'block_unit0_produced': [e['base'] for e in eblk if e['kind'] == 'M7_PRODUCE'],
        'dormant_token0_accepted_production': list(odf['commit'].get('accepted_production', {}).keys()),
        'dormant_feedback_invalid': any(
            e['kind'] == 'M7_FEEDBACK_SOURCE_INVALID' and e['base'] == 0 for e in edf),
        'dormant_token_after': xdf.material[0],
        'mixed_old_cell8_preserved': aftm.material[8] == oldm.base.rows[1][st.M + 8],
        'mixed_unit0_produced': any(e['kind'] == 'M7_PRODUCE' and e['base'] == 0 for e in em),
        'mixed_effective_bases': [p['base'] for p in om['commit']['effective_products']],
        'mixed_raw_inventory_event': any(
            e['kind'] == 'M7_RAW_INVENTORY_NOT_EFFECTIVE_PRODUCT' for e in em),
    }

    # Causal blocking / update-reformation: block unit changes next formed rule;
    # feedback block/single-key restore.
    xb0norm = b2
    xb0_block, eb0b, ob0b = m.counterfactual_step(b2, block_production=(12,))
    xb0_block24, eb0b24, ob0b24 = m.counterfactual_step(b2, block_production=(0, 12))
    fb_block, efb, ofb = m.counterfactual_step(b2, block_feedback=(12,))
    restore = fb_block.with_material_cell(12, 1)
    fb_resume, efr, ofr = restore.step(True)
    res['causal_update_reformation'] = {
        'step3_normal_formed': [e['new_p'] for e in eb3 if 'FORM' in e['kind']],
        'block12_formed': [e['new_p'] for e in eb0b if 'FORM' in e['kind']],
        'block0_12_formed': [e['new_p'] for e in eb0b24 if 'FORM' in e['kind']],
        'block_changes_rule':
            [e['new_p'] for e in eb3 if 'FORM' in e['kind']]
            != [e['new_p'] for e in eb0b if 'FORM' in e['kind']]
            and [e['new_p'] for e in eb3 if 'FORM' in e['kind']]
            != [e['new_p'] for e in eb0b24 if 'FORM' in e['kind']],
        'feedback_block_token12': fb_block.material[12],
        'single_key_delta_material': [i for i in range(92)
                                      if fb_block.material[i] != restore.material[i]],
        'single_key_H_unchanged': fb_block.state.history == restore.state.history,
        'single_key_credit_unchanged': fb_block.state.base.credit == restore.state.base.credit,
        'resume_produced12': any(e['kind'] == 'M7_PRODUCE' and e['base'] == 12 for e in efr),
        'resume_feedback12': any(e['kind'] == 'M7_FEEDBACK' and e['base'] == 12 for e in efr),
        'resume_token12': fb_resume.material[12],
    }

    # Input/history variation.
    tok_cases = []
    for tok in (0, 1, 2):
        z = m.make_blank_origin_fixture(tape=(tok,) * 64)
        za, ze, zo = z.step(True)
        tok_cases.append({'token': tok,
                          'operand_R': zo['commit']['runtime_operand']['operand_R'],
                          'formed_p': [e['new_p'] for e in ze if 'FORM' in e['kind']]})
    res['input_history_variation'] = {
        'token_cases': tok_cases,
        'distinct_R': len({tuple(c['operand_R']) for c in tok_cases}),
        'distinct_formed_p': len({json.dumps(c['formed_p']) for c in tok_cases}),
    }

    # Observer/checkpoint/cost.
    aT, eT, oT = b0.step(True)
    aF, eF, oF = b0.step(False)
    rt = m.M7World.restore(b2.checkpoint())
    res['observer_checkpoint'] = {
        'inner_equal': aT.inner_digest() == aF.inner_digest(),
        'complete_equal': aT.complete_digest() == aF.complete_digest(),
        'credit_equal': aT.state.base.credit == aF.state.base.credit,
        'history_equal': aT.state.history == aF.state.history,
        'record_false_events_empty': eF == [],
        'record_false_obs_none': oF is None,
        'record_true_obs_present': oT is not None,
        'checkpoint_equal': aT.checkpoint() == aF.checkpoint(),
        'roundtrip_inner': rt.inner_digest() == b2.inner_digest(),
        'roundtrip_complete': rt.complete_digest() == b2.complete_digest(),
        'roundtrip_checkpoint': rt.checkpoint() == b2.checkpoint(),
    }
    helper_ok = True
    for avail in (0, 1, 20, 100):
        for cost in (0, 1, 100, 1000):
            try:
                out = m._charge_credit(avail, cost)
                helper_ok &= (cost <= avail and out == avail - cost)
            except ValueError as e:
                helper_ok &= (cost > avail and str(e) == 'M7 credit insufficient')
    old_p = m.FORMATION_COST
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
        m.FORMATION_COST = old_p
    l1, _ = u1r.step(b0.state); l2, _ = u1r.step(b1.state); l3, _ = u1r.step(b2.state)
    res['cost_accounting'] = {
        'step1_cost': ob1['commit']['cost_total'],
        'step1_items': ob1['commit']['cost_items'],
        'step1_credit_delta': l1.base.credit - b1.state.base.credit,
        'step2_cost': ob2['commit']['cost_total'],
        'step2_credit_delta': l2.base.credit - b2.state.base.credit,
        'step3_cost': ob3['commit']['cost_total'],
        'step3_credit_delta': l3.base.credit - b3.state.base.credit,
        'deltas_match': (l1.base.credit - b1.state.base.credit == ob1['commit']['cost_total']
                         and l2.base.credit - b2.state.base.credit == ob2['commit']['cost_total']
                         and l3.base.credit - b3.state.base.credit == ob3['commit']['cost_total']),
        'items_sum_match': all(sum(o['commit']['cost_items'].values()) == o['commit']['cost_total']
                               for o in (ob1, ob2, ob3)),
        'helper_ok': helper_ok,
        'synthetic_symmetric_insufficient':
            etr == efa == 'M7 credit insufficient',
        'min_archive_credit': res['active_archive_replay']['min_legacy_successor_credit'],
    }

    # Gates.
    ar = res['active_archive_replay']
    wc = res['writer_capacity_8_11']
    ht = res['high_tick_history_length']
    be = res['blank_original_material_entry']
    sat = res['sustained_saturation']
    ol = res['old_core_lifecycle_dual']
    nm = res['no_mutable_label_state']
    ci = res['certificate_and_inventory']
    cu = res['causal_update_reformation']
    ih = res['input_history_variation']
    oc = res['observer_checkpoint']
    ca = res['cost_accounting']
    gates = {
        'archive_320_full_inner_obs_credit_record_no_trigger':
            ar['preimages_total'] == 320 and ar['trigger_hits'] == 0
            and ar['legal_inner_successors'] == 320
            and ar['inner_digest_exact'] == 320
            and ar['legacy_observation_canonical_equal'] == 320
            and ar['legacy_history_equal'] == 320
            and ar['legacy_credit_equal'] == 320
            and ar['record_false_complete_equal_no_obs'] == 320,
        'full_writer_capacity_8_9_10_11_accepted_exact':
            wc['all_old_accepted'] and wc['all_m7_accept_exact_old']
            and wc['all_record_false_equal']
            and all(c['old_fields_preserved'] and c['old_firstfill_preserved'] for c in wc['cases']),
        'no_sequence_cap_high_tick_and_constant_state_fields':
            ht['old_succeeds'] and ht['m7_succeeds']
            and ht['record_false_equal']
            and ht['complete_image_keys'] == ['inner']
            and ht['m7_tick_after'] == ht['old_tick_after'] == ht['start_tick'] + 1,
        'blank_original_material_endogenous_entry':
            be['initial_row1_all_HOLE'] and be['initial_units'] == 0
            and be['step1_trigger'] and be['step1_blank_origin_pre_state']
            and len(be['step1_old_material_writes']) > 0
            and 'M7_FORM_OLD_MATERIAL_ORIGIN' in be['step1_events']
            and be['step1_form_mode'] == ['ordinary_old_material_origin']
            and be['step1_old_write_preserved']
            and be['step1_units_final'] == [0]
            and not be['negative_remove_history_activation_trigger']
            and be['negative_remove_history_activation_events'] == []
            and be['negative_remove_history_activation_exact_old']
            and be['value2_trigger'] and be['value_change_changes_formed_p']
            and not be['negative_content_half_write_trigger']
            and be['negative_content_half_write_events'] == []
            and be['ordinary_multi_step']['step2_units'] == [0, 12]
            and be['ordinary_multi_step']['step3_units'] == [0, 12, 24],
        'sustained_maintenance_fixed_state_resource':
            sat['final_units_count'] >= 4
            and sat['maintenance_after_saturation']
            and sat['no_lifetime_counter_state']
            and sat['state_size_stable_all_steps'],
        'old_core_and_SEAL_preserved':
            ol['core_changed']['old_accepted'] == 1
            and ol['core_changed']['old_preserved']
            and not ol['core_changed']['unit0_recognized_after']
            and not ol['core_changed']['unit0_produced']
            and ol['seal']['old_accepted_SEAL'] and ol['seal']['old_S'] == 2
            and ol['seal']['m7_S'] == 2 and not ol['seal']['scope_post_old']
            and not ol['seal']['trigger'] and ol['seal']['events'] == []
            and ol['seal']['inner_exact_old']
            and ol['dual']['accepted_dual'] == 2
            and ol['dual']['writers_by_cell_len'] == 2
            and ol['dual']['old_preserved']
            and ol['dual']['state_has_no_writer_field'],
        'no_mutable_label_state_and_extra_provenance_rejected':
            nm['complete_image_fields'] == ['inner']
            and nm['same_inner_behavior_identical']
            and nm['extra_provenance_rejected'] and nm['all_tamper_rejected'],
        'current_production_certificate_and_raw_inventory':
            ci['block_unit0_effective'] == [12]
            and ci['block_unit0_produced'] == [12]
            and ci['dormant_token0_accepted_production'] == []
            and ci['dormant_feedback_invalid']
            and ci['dormant_token_after'] == 0
            and ci['mixed_old_cell8_preserved']
            and not ci['mixed_unit0_produced']
            and ci['mixed_raw_inventory_event'],
        'causal_update_reformation_feedback_restore':
            cu['block_changes_rule']
            and cu['feedback_block_token12'] == 0
            and cu['single_key_delta_material'] == [12]
            and cu['single_key_H_unchanged']
            and cu['single_key_credit_unchanged']
            and cu['resume_produced12']
            and cu['resume_feedback12']
            and cu['resume_token12'] == 1,
        'input_history_variation':
            ih['distinct_R'] == 3 and ih['distinct_formed_p'] == 3,
        'observer_checkpoint_cost':
            all(oc.values()) and ca['deltas_match'] and ca['items_sum_match']
            and ca['helper_ok'] and ca['synthetic_symmetric_insufficient'],
    }
    res['gates'] = gates
    res['status'] = 'M7_COMMON_STATE_BLANK_ORIGIN_PASS' if all(gates.values()) else 'M7_FAIL'
    return res


if __name__ == '__main__':
    print(json.dumps(evaluate(), indent=2, sort_keys=True, ensure_ascii=False))
