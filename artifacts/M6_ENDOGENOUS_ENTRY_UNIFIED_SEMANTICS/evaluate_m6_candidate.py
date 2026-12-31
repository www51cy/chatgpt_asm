#!/usr/bin/env python3
"""Deterministic zero-native evaluation of M6 endogenous-entry / unified
subject-version-semantics / internal recursive formation candidate."""
from __future__ import annotations
import gzip, hashlib, itertools, json, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import m6_candidate as m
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
    updated_states = 0
    for i in range(0, 320, 8):
        group = rows[i:i + 8]; first = group[0]
        w = u1r.World.from_base(u1r.BaseWorld(
            first['profile'], tuple(map(tuple, first['history'])),
            first['tick'], tuple(r['token'] for r in group)))
        for r in group:
            mw = m.M6World.from_history(w)
            lw, lo = u1r.step(w)
            min_credit = lw.base.credit if min_credit is None else min(min_credit, lw.base.credit)
            after, ev, obs = mw.step(True)
            total += 1
            if obs['commit']['trigger']:
                trigger_hits += 1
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
            if obs['commit'].get('provenance_updates_old'):
                updated_states += 1
            af, ef, of = mw.step(False)
            if (af.inner_digest() == r['after'] and af.complete_digest() == after.complete_digest()
                    and af.state.base.credit == after.state.base.credit and ef == [] and of is None):
                rec_eq += 1
            w = lw
    return {
        'authenticated_input': True, 'archive_gz_sha256': raw_sha,
        'archive_jsonl_sha256': plain_sha, 'preimages_total': total,
        'trigger_hits': trigger_hits, 'legal_inner_successors': legal,
        'inner_digest_exact': inner_eq,
        'legacy_observation_canonical_equal': obs_eq,
        'legacy_history_equal': hist_eq, 'legacy_credit_equal': cred_eq,
        'record_false_complete_equal_no_obs': rec_eq,
        'states_with_old_provenance_updates': updated_states,
        'min_legacy_successor_credit': min_credit,
    }


def attach_old_writer(machine, target, value, op=(0, 2, 0, 0), dual=False):
    """Attach real old frozen parent writer/SEAL on current M6 state/prov."""
    rows = [list(r) for r in machine.state.base.rows]
    rows[0][st.M:st.BORN] = [2, 1, 0, 0] * 23
    rows[0][st.M + 48:st.M + 52] = op
    if dual:
        rows[0][st.M + 52:st.M + 56] = op
    rows[0][st.P0] = int(target)
    rows[0][st.R0] = int(value)
    rows = tuple(map(tuple, rows))
    h = [list(r) for r in rows]
    if op == (1, 1, 0, 0):
        h[0][st.M + 48] = 2
    else:
        h[0][st.R0] = (int(value) + 1) % 3
    h = tuple(map(tuple, h))
    base = st.World('compat', rows, machine.tick,
                    (st.ABSENT,) * 64, 0, st.GRANT)
    return m.M6World(st.HistoryWorld(base, h), machine.prov)


def complete_signed_init_no_fill():
    """Same legal inner style with already complete signed P/F and all-INIT
    provenance, old writer writes same F2 value (OLD_WRITE not OLD_FILL)."""
    x = m.make_endogenous_fixture()
    sig = m.sig_a((1, 0, 0, 0))
    x = x.with_material_cell(58, sig)  # single-key only in setup, then reset INIT
    return m.M6World(x.state, m.init_prov(x.material))


def evaluate():
    res = {
        'candidate_id': m.CANDIDATE_ID, 'law': m.LAW_ID,
        'candidate_source_sha256': m.CANDIDATE_SHA,
        'frozen_core_pins': [list(x) for x in m.CORE_PINS],
        'structure': m.STRUCTURE, 'new_natural_run': False,
        'ready_to_run': False,
        'frozen_u1r_invocation': (
            'Every M6 step calls frozen u1r.step (both record modes obtain the '
            'same old accepted write footprint; record=False suppresses return '
            'observation/events). No native=0 claim.'),
        'complete_state': 'M6World=(HistoryWorld, 92 fixed (tick,seq,kind,'
                          'writers[8],value) provenance entries); strict domain '
                          'and complete digest/checkpoint.',
    }
    res['active_archive_replay'] = archive_replay()

    # Endogenous entry: initial all-INIT partial material; actual frozen old
    # accepted WRITE fills missing F2 hole and qualifies organization.
    x0 = m.make_endogenous_fixture()
    pre_units = m.recognize_units(x0.material, x0.prov)[0]
    x1, e1, o1 = x0.step(True)
    x2, e2, o2 = x1.step(True)
    x3, e3, o3 = x2.step(True)
    old_acc1 = o1['legacy_observation']['accepted']
    fill_rel = [r for r in old_acc1 if ((1, st.M + 58), m.sig_a((1, 0, 0, 0))) in r['writes']]
    # Complete signed INIT state without hole-fill processing: old write is
    # same-value OLD_WRITE not OLD_FILL; no qualification.
    xc = complete_signed_init_no_fill()
    xc0_units = m.recognize_units(xc.material, xc.prov)[0]
    xca, eca, oca = xc.step(True)
    res['endogenous_entry'] = {
        'initial_provenance_all_INIT': all(
            e[2] == m.KIND_INIT and e[0] == 0 and e[1] == 0 and e[3][0] == 0
            for e in x0.prov),
        'initial_no_privileged_kind': all(
            e[2] == m.KIND_INIT for e in x0.prov),
        'initial_F2_hole': x0.material[58] == m.HOLE,
        'initial_recognized_units': len(pre_units),
        'step1_old_real_accepted_fill_relation': len(fill_rel),
        'step1_old_accepted': old_acc1,
        'step1_prov58_after': list(x1.prov[58][:3]) + [list(x1.prov[58][3]), x1.prov[58][4]],
        'step1_trigger': o1['commit']['trigger'],
        'step1_scope_post_old_S1': o1['commit']['scope_s1_post_old'],
        'step1_post_old_units': [u['base'] for u in o1['commit']['organization_post_old']],
        'step1_post_old_core_kinds': [u['core_kinds'] for u in o1['commit']['organization_post_old']],
        'step1_events': [e['kind'] for e in e1],
        'step1_produce_bases': [e['base'] for e in e1 if e['kind'] == 'M6_PRODUCE'],
        'step1_form_bases': [e['base'] for e in e1 if e['kind'] == 'M6_FORM'],
        'step1_feedback_bases': [e['base'] for e in e1 if e['kind'] == 'M6_FEEDBACK'],
        'step1_final_units': [u['base'] for u in o1['commit']['organization_final']],
        'step1_old_write_preserved_end_to_end':
            x1.material[58] == m.sig_a((1, 0, 0, 0))
            and o1['commit']['old_accepted_footprint_all_preserved'],
        'step1_cost': o1['commit']['cost_total'],
        'complete_signed_INIT_no_fill_units_before': len(xc0_units),
        'complete_signed_INIT_no_fill_trigger_after_old': oca['commit']['trigger'],
        'complete_signed_INIT_no_fill_events': [e['kind'] for e in eca],
        'complete_signed_INIT_no_fill_prov58_kind':
            m.KIND_NAMES[xca.prov[58][2]],
    }
    res['ordinary_multi_step'] = {
        'step1': {'units': [u['base'] for u in o1['commit']['organization_final']],
                  'events': [e['kind'] for e in e1], 'cost': o1['commit']['cost_total']},
        'step2': {'units_start': [u['base'] for u in o2['commit']['organization_post_old']],
                  'units_final': [u['base'] for u in o2['commit']['organization_final']],
                  'events': [e['kind'] for e in e2],
                  'produced_bases': [e['base'] for e in e2 if e['kind'] == 'M6_PRODUCE'],
                  'feedback_bases': [e['base'] for e in e2 if e['kind'] == 'M6_FEEDBACK'],
                  'formed': [(e['base'], e['new_p']) for e in e2 if e['kind'] == 'M6_FORM'],
                  'effective_bases': [p['base'] for p in o2['commit']['effective_products']],
                  'cost': o2['commit']['cost_total']},
        'step3': {'units_start': [u['base'] for u in o3['commit']['organization_post_old']],
                  'units_final': [u['base'] for u in o3['commit']['organization_final']],
                  'events': [e['kind'] for e in e3],
                  'produced_bases': [e['base'] for e in e3 if e['kind'] == 'M6_PRODUCE'],
                  'feedback_bases': [e['base'] for e in e3 if e['kind'] == 'M6_FEEDBACK'],
                  'formed': [(e['base'], e['new_p']) for e in e3 if e['kind'] == 'M6_FORM'],
                  'effective_bases': [p['base'] for p in o3['commit']['effective_products']],
                  'cost': o3['commit']['cost_total']},
    }

    # Unified current snapshot: old core writes to coefficient53 after step1.
    # Changed values 1/2 break signature -> source52 not recognized current, no
    # source52 production/feedback even though B base0 still exists.
    core_cases = []
    for val in (0, 1, 2):
        w = attach_old_writer(x1, 53, val)
        oldw, low = u1r.step(w.state)
        aftw, ew, ow = w.step(True)
        acc = [r for r in low['accepted'] if ((1, st.M + 53), val) in r['writes']]
        core_cases.append({
            'value': val, 'old_accepted': len(acc),
            'old_final_cell53': oldw.base.rows[1][st.M + 53],
            'm6_final_cell53': aftw.material[53],
            'old_preserved': aftw.material[53] == oldw.base.rows[1][st.M + 53] == val,
            'post_old_source52_recognized':
                any(u['base'] == 52 for u in ow['commit'].get('organization_post_old', [])),
            'source52_produced':
                any(e['kind'] == 'M6_PRODUCE' and e['base'] == 52 for e in ew),
            'invalid_signature_at52':
                any(e['kind'] == 'M6_INVALID_SIGNATURE_REJECT' and e['base'] == 52 for e in ew),
            'events': [e['kind'] for e in ew],
            'trigger': ow['commit']['trigger'],
        })
    res['unified_old_core_writes'] = core_cases

    # Lifecycle SEAL control: fill all material so child complete, old SEAL
    # changes row1 S1->S2; candidate must skip and not alter old successor.
    xs = x1
    for i, v in enumerate(xs.material):
        if v == m.HOLE:
            xs = xs.with_material_cell(i, 0)
    wseal = attach_old_writer(xs, 60, 0, op=(1, 1, 0, 0))
    old_seal, lo_seal = u1r.step(wseal.state)
    aft_seal, e_seal, o_seal = wseal.step(True)
    res['lifecycle_seal_control'] = {
        'old_accepted_SEAL': any(r['kind'] == 'SEAL' for r in lo_seal['accepted']),
        'old_row1_S': old_seal.base.rows[1][st.S],
        'm6_row1_S': aft_seal.state.base.rows[1][st.S],
        'scope_post_old_S1': o_seal['commit']['scope_s1_post_old'],
        'trigger': o_seal['commit']['trigger'],
        'events': [e['kind'] for e in e_seal],
        'inner_exact_old': aft_seal.inner_digest() == old_seal.digest(),
        'material_diff_from_old': [
            [i, old_seal.base.rows[1][st.M + i], aft_seal.material[i]]
            for i in range(92) if old_seal.base.rows[1][st.M + i] != aft_seal.material[i]],
    }

    # Dual same-value old writers: both writer codes retained in state prov.
    wdual = attach_old_writer(x1, 60, 0, dual=True)
    old_d, lo_d = u1r.step(wdual.state)
    aft_d, e_d, o_d = wdual.step(True)
    dual_writers = [r for r in lo_d['accepted'] if ((1, st.M + 60), 0) in r['writes']]
    prov_writers = [w for w in aft_d.prov[60][3] if w >= 0]
    res['dual_same_value_writers'] = {
        'accepted_dual_writers': len(dual_writers),
        'writer_codes_in_commit': o_d['commit']['old_writes_by_cell'].get('60'),
        'prov60_writer_codes': prov_writers,
        'prov_retains_both': len(prov_writers) >= 2 and len(set(prov_writers)) >= 2,
        'old_final_cell60': old_d.base.rows[1][st.M + 60],
        'm6_final_cell60': aft_d.material[60],
        'old_preserved': aft_d.material[60] == old_d.base.rows[1][st.M + 60] == 0,
    }

    # Strict version domain: D M5-style invalid hash-consistent checkpoints.
    base_bad = m.make_endogenous_fixture()
    ab, eb, ob = base_bad.step(True)
    cp_valid = ab.checkpoint()
    bad_controls = []

    def try_tamper(name, mut):
        d = json.loads(cp_valid)
        mut(d['candidate']['provenance'])
        d['sha256'] = m.sha(m.canon(d['candidate']))
        try:
            m.M6World.restore(m.canon(d))
            bad_controls.append({'name': name, 'accepted': True})
        except Exception as e:
            bad_controls.append({'name': name, 'accepted': False,
                                 'error': str(e)})
    # entry 58 currently processed OLD_FILL tick1 seq1 value sig
    try_tamper('negative_tick', lambda p: p[58].__setitem__(0, -1))
    try_tamper('future_tick', lambda p: p[58].__setitem__(0, 99))
    try_tamper('negative_seq', lambda p: p[58].__setitem__(1, -1))
    try_tamper('unknown_kind', lambda p: p[58].__setitem__(2, 999))
    try_tamper('empty_source', lambda p: p[58].__setitem__(3, [-1] * m.MAX_WRITERS))
    try_tamper('value_out_of_range', lambda p: p[58].__setitem__(4, 99))
    try_tamper('value_mismatch', lambda p: p[58].__setitem__(4, (p[58][4] + 1) % 3))
    try_tamper('seq_out_of_bound', lambda p: p[58].__setitem__(1, m.MAX_SEQ + 1))
    try_tamper('writer_overflow_code', lambda p: p[58].__setitem__(3, [m.MAX_WRITER_CODE + 1] + [-1] * 7))
    res['strict_version_domain'] = {
        'controls': bad_controls,
        'all_rejected': all(not c['accepted'] for c in bad_controls),
        'count': len(bad_controls),
    }

    # Forged future provenance rejected; valid-state prior product provenance
    # without current production cannot revive token (no current cert).
    d_forge = json.loads(cp_valid)
    # Set product 60..62 to future tick=2 kind PRODUCE tag source52 writer code.
    u_src = [u for u in ob['commit']['organization_final'] if u['base'] == 52][0]
    wc = m.pack_writers([u_src['writer_code']])
    for j, c in enumerate((60, 61, 62)):
        d_forge['candidate']['provenance'][c] = [2, 10 + j, m.KIND_PRODUCE,
                                                 list(wc), ab.material[c]]
    d_forge['sha256'] = m.sha(m.canon(d_forge['candidate']))
    try:
        m.M6World.restore(m.canon(d_forge))
        forge_accepted = True
    except ValueError as e:
        forge_accepted = False
        forge_err = str(e)
    x_tok0 = x1.with_material_cell(52, 0)
    x_fb, e_fb, o_fb = x_tok0.step(True)
    res['forged_or_unproduced_feedback'] = {
        'future_provenance_restore_accepted': forge_accepted,
        'future_provenance_error': None if forge_accepted else forge_err,
        'prior_provenance_token0_feedback_source_invalid':
            any(e['kind'] == 'M6_FEEDBACK_SOURCE_INVALID' and e['base'] == 52 for e in e_fb),
        'token52_after_step': x_fb.material[52],
        'token_not_revived': x_fb.material[52] == 0,
        'source52_produced_this_transition':
            any(e['kind'] == 'M6_PRODUCE' and e['base'] == 52 for e in e_fb),
    }

    # Internal recursive formation controls: blocking one effective current
    # producer changes formed rule; formed B/C enter next production/feedback.
    # Step2 (from x1): units [0,52] (B@0 and source@52).
    ub_blocked = m.counterfactual_step(x1, block_production=(0,))
    us_blocked = m.counterfactual_step(x1, block_production=(52,))
    # Step3 block formed base12 (C) from x2; changes next formed base24.
    uc_blocked = m.counterfactual_step(x2, block_production=(12,))
    res['internal_recursive_formation'] = {
        'step2_normal_effective': [p['base'] for p in o2['commit']['effective_products']],
        'step2_block_B0_effective': [p['base'] for p in ub_blocked[2]['commit']['effective_products']],
        'step2_block_source52_effective': [p['base'] for p in us_blocked[2]['commit']['effective_products']],
        'step2_normal_formed': [(e['base'], e['new_p']) for e in e2 if e['kind'] == 'M6_FORM'],
        'step2_block_B0_formed': [(e['base'], e['new_p']) for e in ub_blocked[1] if e['kind'] == 'M6_FORM'],
        'step2_block_source_formed': [(e['base'], e['new_p']) for e in us_blocked[1] if e['kind'] == 'M6_FORM'],
        'step3_normal_formed': [(e['base'], e['new_p']) for e in e3 if e['kind'] == 'M6_FORM'],
        'step3_block_C12_formed': [(e['base'], e['new_p']) for e in uc_blocked[1] if e['kind'] == 'M6_FORM'],
        'step3_normal_produced': [e['base'] for e in e3 if e['kind'] == 'M6_PRODUCE'],
        'step3_normal_feedback': [e['base'] for e in e3 if e['kind'] == 'M6_FEEDBACK'],
        'formed_B_enters_step2': any(
            e['kind'] == 'M6_PRODUCE' and e['base'] == 0 for e in e2),
        'formed_C_enters_step3': any(
            e['kind'] == 'M6_PRODUCE' and e['base'] == 12 for e in e3),
        'blocking_changes_formed_rule':
            [(e['base'], e['new_p']) for e in e2 if e['kind'] == 'M6_FORM']
            != [(e['base'], e['new_p']) for e in ub_blocked[1] if e['kind'] == 'M6_FORM']
            and [(e['base'], e['new_p']) for e in e2 if e['kind'] == 'M6_FORM']
            != [(e['base'], e['new_p']) for e in us_blocked[1] if e['kind'] == 'M6_FORM']
            and [(e['base'], e['new_p']) for e in e3 if e['kind'] == 'M6_FORM']
            != [(e['base'], e['new_p']) for e in uc_blocked[1] if e['kind'] == 'M6_FORM'],
    }

    # State-derived organization: different positions/content and single
    # material perturbation; runtime/input variation.
    org2 = []
    for kwargs in ({'source_base': 52, 'producer_p': (1, 0, 0, 0)},
                   {'source_base': 0, 'producer_p': (1, 1, 2, 0)}):
        z = m.make_endogenous_fixture(**kwargs)
        za, ze, zo = z.step(True)
        org2.append({
            'init': kwargs,
            'units_final': [u['base'] for u in zo['commit']['organization_final']],
            'formed': [(e['base'], e['new_p']) for e in ze if e['kind'] == 'M6_FORM'],
            'products': {str(u['base']): [za.material[c] for c in u['product']]
                         for u in zo['commit']['organization_final']},
        })
    # perturb blank12 for source_base52? source52 blank first0; test perturb
    # cell0? For source0 blank first12; use source0 fixture.
    z0 = m.make_endogenous_fixture(source_base=0, producer_p=(1, 0, 0, 0))
    z0a, z0e, z0o = z0.step(True)
    zp = z0.with_material_cell(12, 0)
    zpa, zpe, zpo = zp.step(True)
    tok_cases = []
    for tok in (0, 1, 2):
        zt = m.make_endogenous_fixture(tape=(tok,) * 64)
        ta, te, to = zt.step(True)
        tok_cases.append({
            'token': tok, 'operand_R': to['commit']['runtime_operand']['operand_R'],
            'produces': [(e['base'], e['output_map']) for e in te if e['kind'] == 'M6_PRODUCE'],
            'formed': [(e['base'], e['new_p']) for e in te if e['kind'] == 'M6_FORM'],
        })
    res['state_history_derived_organization'] = {
        'two_states': org2,
        'two_states_differ': (
            org2[0]['units_final'] != org2[1]['units_final']
            and org2[0]['formed'] != org2[1]['formed']),
        'single_cell_perturbation': {
            'normal_formed': [(e['base'], e['new_p']) for e in z0e if e['kind'] == 'M6_FORM'],
            'perturbed_formed': [(e['base'], e['new_p']) for e in zpe if e['kind'] == 'M6_FORM'],
            'normal_units': [u['base'] for u in z0o['commit']['organization_final']],
            'perturbed_units': [u['base'] for u in zpo['commit']['organization_final']],
            'position_changed':
                [e['base'] for e in z0e if e['kind'] == 'M6_FORM']
                != [e['base'] for e in zpe if e['kind'] == 'M6_FORM'],
        },
        'token_cases': tok_cases,
        'distinct_token_R': len({tuple(c['operand_R']) for c in tok_cases}),
        'distinct_token_produces': len({json.dumps(c['produces'], sort_keys=True)
                                        for c in tok_cases}),
        'distinct_token_formed': len({json.dumps(c['formed'], sort_keys=True)
                                      for c in tok_cases}),
    }

    # Observer/record/checkpoint/single-key/cost.
    aT, eT, oT = x0.step(True)
    aF, eF, oF = x0.step(False)
    res['observer_noninterference'] = {
        'inner_equal': aT.inner_digest() == aF.inner_digest(),
        'complete_equal': aT.complete_digest() == aF.complete_digest(),
        'prov_equal': aT.prov == aF.prov,
        'credit_equal': aT.state.base.credit == aF.state.base.credit,
        'history_equal': aT.state.history == aF.state.history,
        'record_false_events_empty': eF == [],
        'record_false_obs_none': oF is None,
        'record_true_obs_present': oT is not None,
        'checkpoint_equal': aT.checkpoint() == aF.checkpoint(),
    }
    cp = x1.checkpoint()
    rt = m.M6World.restore(cp)
    tamper = {}

    def check_hash_tamper(name, mutate):
        d = json.loads(cp)
        mutate(d['candidate'])
        d['sha256'] = m.sha(m.canon(d['candidate']))
        try:
            m.M6World.restore(m.canon(d)); tamper[name] = 'ACCEPTED'
        except Exception as e:
            tamper[name] = type(e).__name__
    check_hash_tamper('structure', lambda c: c.__setitem__(
        'structure', dict(c['structure'], unit_align=99)))
    check_hash_tamper('core_pins', lambda c: c.__setitem__('core_pins', [['x', '00']]))
    check_hash_tamper('candidate_source', lambda c: c.__setitem__('candidate_source_sha256', '0' * 64))
    check_hash_tamper('provenance_schema', lambda c: c.__setitem__(
        'provenance', c['provenance'][:-1]))
    bad = json.loads(cp); bad['sha256'] = '0' * 64
    try:
        m.M6World.restore(m.canon(bad)); tamper['outer_hash'] = 'ACCEPTED'
    except Exception as e:
        tamper['outer_hash'] = type(e).__name__
    xsk = x0.with_material_cell(58, 0)
    res['checkpoint_and_single_key'] = {
        'roundtrip_inner': rt.inner_digest() == x1.inner_digest(),
        'roundtrip_prov': rt.prov == x1.prov,
        'roundtrip_complete': rt.complete_digest() == x1.complete_digest(),
        'roundtrip_checkpoint': rt.checkpoint() == cp,
        'tamper_rejection': tamper,
        'all_tamper_rejected': all(v != 'ACCEPTED' for v in tamper.values()),
        'single_key_material_delta': [i for i in range(92)
                                      if x0.material[i] != xsk.material[i]],
        'single_key_prov_delta': [i for i in range(92)
                                  if x0.prov[i] != xsk.prov[i]],
        'single_key_history_unchanged': x0.state.history == xsk.state.history,
        'single_key_credit_unchanged': x0.state.base.credit == xsk.state.base.credit,
        'single_key_prov_entry': list(xsk.prov[58][:3]) + [list(xsk.prov[58][3]), xsk.prov[58][4]],
    }
    helper_ok = True
    for avail in (0, 1, 20, 100):
        for cost in (0, 1, 100, 1000):
            try:
                out = m._charge_credit(avail, cost)
                helper_ok &= (cost <= avail and out == avail - cost)
            except ValueError as e:
                helper_ok &= (cost > avail and str(e) == 'M6 credit insufficient')
    old_p = m.PRODUCER_COST
    try:
        m.PRODUCER_COST = 1000000
        try:
            x0.step(True); etr = None
        except Exception as e:
            etr = str(e)
        try:
            x0.step(False); efa = None
        except Exception as e:
            efa = str(e)
    finally:
        m.PRODUCER_COST = old_p
    l1, _ = u1r.step(x0.state); l2, _ = u1r.step(x1.state); l3, _ = u1r.step(x2.state)
    res['cost_accounting'] = {
        'step1_cost': o1['commit']['cost_total'],
        'step1_items': o1['commit']['cost_items'],
        'step1_credit_delta': l1.base.credit - x1.state.base.credit,
        'step2_cost': o2['commit']['cost_total'],
        'step2_credit_delta': l2.base.credit - x2.state.base.credit,
        'step3_cost': o3['commit']['cost_total'],
        'step3_credit_delta': l3.base.credit - x3.state.base.credit,
        'items_sum_match': all(sum(o['commit']['cost_items'].values()) == o['commit']['cost_total']
                               for o in (o1, o2, o3)),
        'deltas_match': (l1.base.credit - x1.state.base.credit == o1['commit']['cost_total']
                         and l2.base.credit - x2.state.base.credit == o2['commit']['cost_total']
                         and l3.base.credit - x3.state.base.credit == o3['commit']['cost_total']),
        'helper_ok': helper_ok,
        'synthetic_symmetric_insufficient':
            etr == efa == 'M6 credit insufficient',
        'min_archive_credit': res['active_archive_replay']['min_legacy_successor_credit'],
    }

    # Rule coefficient rank distribution (pure math; D M5 729 facts retained).
    def rank3(A):
        A = [list(r) for r in A]; r = 0
        for k in range(3):
            p = next((i for i in range(r, 3) if A[i][k] % 3), None)
            if p is None:
                continue
            A[r], A[p] = A[p], A[r]
            inv = pow(A[r][k] % 3, -1, 3)
            A[r] = [(v * inv) % 3 for v in A[r]]
            for i in range(3):
                if i != r:
                    a = A[i][k]
                    A[i] = [(v - a * w) % 3 for v, w in zip(A[i], A[r])]
            r += 1
        return r
    ranks = []
    for a, b, c in itertools.product(range(3), repeat=3):
        A = ((a + 1, b, c), (b, c + 1, a), (c, a, b + 1))
        ranks.append(rank3(A))
    res['rule_rank_distribution'] = {
        'rank1': ranks.count(1), 'rank2': ranks.count(2), 'rank3': ranks.count(3)}

    # Gates.
    ar = res['active_archive_replay']
    ee = res['endogenous_entry']
    ms = res['ordinary_multi_step']
    cc = res['unified_old_core_writes']
    sl = res['lifecycle_seal_control']
    dw = res['dual_same_value_writers']
    sv = res['strict_version_domain']
    ff = res['forged_or_unproduced_feedback']
    ir = res['internal_recursive_formation']
    sh = res['state_history_derived_organization']
    fb = res['observer_noninterference']
    ck = res['checkpoint_and_single_key']
    ca = res['cost_accounting']
    gates = {
        'archive_320_inner_obs_credit_record_no_trigger':
            ar['preimages_total'] == 320 and ar['trigger_hits'] == 0
            and ar['legal_inner_successors'] == 320
            and ar['inner_digest_exact'] == 320
            and ar['legacy_observation_canonical_equal'] == 320
            and ar['legacy_history_equal'] == 320
            and ar['legacy_credit_equal'] == 320
            and ar['record_false_complete_equal_no_obs'] == 320,
        'endogenous_ordinary_material_entry_no_seed_label':
            ee['initial_provenance_all_INIT'] and ee['initial_no_privileged_kind']
            and ee['initial_F2_hole'] and ee['initial_recognized_units'] == 0
            and ee['step1_old_real_accepted_fill_relation'] == 1
            and ee['step1_prov58_after'][2] == m.KIND_OLD_FILL
            and ee['step1_trigger'] and ee['step1_scope_post_old_S1']
            and ee['step1_post_old_units'] == [52]
            and ee['step1_produce_bases'] == [52]
            and ee['step1_form_bases'] == [0]
            and ee['step1_feedback_bases'] == [52]
            and ee['step1_old_write_preserved_end_to_end']
            and ee['complete_signed_INIT_no_fill_units_before'] == 0
            and not ee['complete_signed_INIT_no_fill_trigger_after_old'],
        'multi_step_form_consume_feedback':
            ms['step2']['produced_bases'] == [0, 52]
            and ms['step2']['feedback_bases'] == [0, 52]
            and 12 in ms['step2']['units_final']
            and ms['step3']['produced_bases'] == [0, 12, 52]
            and ms['step3']['feedback_bases'] == [0, 12, 52]
            and 24 in ms['step3']['units_final'],
        'old_core_writes_current_snapshot':
            all(c['old_accepted'] == 1 and c['old_preserved'] for c in cc)
            and all(not c['source52_produced'] for c in cc if c['value'] in (1, 2))
            and all(not c['post_old_source52_recognized'] for c in cc if c['value'] in (1, 2))
            and all(c['source52_produced'] for c in cc if c['value'] == 0),
        'old_SEAL_lifecycle_skips_and_preserves':
            sl['old_accepted_SEAL'] and sl['old_row1_S'] == 2
            and sl['m6_row1_S'] == 2 and not sl['scope_post_old_S1']
            and not sl['trigger'] and sl['events'] == []
            and sl['inner_exact_old'] and sl['material_diff_from_old'] == [],
        'dual_same_value_writers_joint_codes':
            dw['accepted_dual_writers'] == 2 and dw['prov_retains_both']
            and dw['old_preserved'],
        'strict_version_domain_all_rejected':
            sv['all_rejected'] and sv['count'] >= 7,
        'forged_or_unproduced_provenance_cannot_feedback':
            not ff['future_provenance_restore_accepted']
            and ff['prior_provenance_token0_feedback_source_invalid']
            and ff['token_not_revived']
            and not ff['source52_produced_this_transition'],
        'internal_recursive_formation':
            ir['formed_B_enters_step2'] and ir['formed_C_enters_step3']
            and ir['blocking_changes_formed_rule']
            and ir['step2_block_B0_effective'] == [52]
            and ir['step2_block_source52_effective'] == [0],
        'state_history_derived_organization':
            sh['two_states_differ']
            and sh['single_cell_perturbation']['position_changed']
            and sh['distinct_token_R'] == 3
            and sh['distinct_token_produces'] == 3
            and sh['distinct_token_formed'] == 3,
        'observer_record_checkpoint_tamper':
            all(fb.values()) and ck['roundtrip_inner'] and ck['roundtrip_prov']
            and ck['roundtrip_complete'] and ck['roundtrip_checkpoint']
            and ck['all_tamper_rejected'],
        'single_key_H_credit_preserved':
            ck['single_key_material_delta'] == [58]
            and ck['single_key_prov_delta'] == [58]
            and ck['single_key_history_unchanged']
            and ck['single_key_credit_unchanged'],
        'costs_explicit_and_refusal_symmetric':
            ca['items_sum_match'] and ca['deltas_match'] and ca['helper_ok']
            and ca['synthetic_symmetric_insufficient'],
    }
    res['gates'] = gates
    res['status'] = 'M6_ENDOGENOUS_ENTRY_UNIFIED_SEMANTICS_PASS' if all(gates.values()) else 'M6_FAIL'
    return res


if __name__ == '__main__':
    print(json.dumps(evaluate(), indent=2, sort_keys=True, ensure_ascii=False))
