#!/usr/bin/env python3
"""Deterministic zero-native evaluation of the M4 joint-production candidate."""
from __future__ import annotations
import gzip, hashlib, itertools, json, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import m4_candidate as m
import u1r
from u1r import state as st


def archive_replay():
    folder = ROOT / 'artifacts/U1_R_G1'
    raw = (folder / 'world.jsonl.gz').read_bytes()
    pins = dict((p, h) for h, p in
                (line.split() for line in (folder / 'SHA256SUMS').read_text().splitlines()))
    gz_key = 'artifacts/U1_R_G1/world.jsonl.gz'
    jsonl_key = 'artifacts/U1_R_G1/world.jsonl'
    raw_sha = hashlib.sha256(raw).hexdigest()
    plain = gzip.decompress(raw)
    plain_sha = hashlib.sha256(plain).hexdigest()
    assert raw_sha == pins[gz_key] and plain_sha == pins[jsonl_key]
    rows = [json.loads(l) for l in plain.splitlines()]
    assert len(rows) == 320
    total = legal = digest_eq = obs_eq = hist_eq = credit_eq = rec_eq = 0
    triggers = []
    min_credit = None
    windows = 0
    for i in range(0, 320, 8):
        group = rows[i:i + 8]; first = group[0]
        base = u1r.BaseWorld(first['profile'], tuple(map(tuple, first['history'])),
                             first['tick'], tuple(r['token'] for r in group))
        w = u1r.World.from_base(base)
        assert w.digest() == first['before']
        windows += 1
        for r in group:
            mw = m.M4World(w)
            trig = m.is_candidate_state(w)
            if trig:
                triggers.append({'index': i, 'before': r['before']})
            lw, lobs = u1r.step(w)
            min_credit = lw.base.credit if min_credit is None else min(min_credit, lw.base.credit)
            after, ev, obs = mw.step(True)
            total += 1
            if st.legal(after.state.base.rows, after.state.base.tick):
                legal += 1
            if after.state.digest() == r['after']:
                digest_eq += 1
            if m.canon(obs['legacy_observation']) == m.canon(lobs):
                obs_eq += 1
            if after.state.history == lw.history:
                hist_eq += 1
            if after.state.base.credit == lw.base.credit:
                credit_eq += 1
            af, ef, of = mw.step(False)
            if (af.state.digest() == r['after'] and ef == [] and of is None
                    and af.state.base.credit == lw.base.credit):
                rec_eq += 1
            w = lw
    return {
        'authenticated_input': True,
        'archive_gz_sha256': raw_sha,
        'archive_jsonl_sha256': plain_sha,
        'windows': windows,
        'preimages_total': total,
        'trigger_hits': len(triggers),
        'trigger_examples': triggers[:3],
        'legal_successors': legal,
        'exact_archive_after_digest': digest_eq,
        'legacy_observation_canonical_equal': obs_eq,
        'legacy_history_equal': hist_eq,
        'legacy_credit_equal': credit_eq,
        'record_false_equal_no_obs': rec_eq,
        'min_legacy_successor_credit': min_credit,
    }


def d_writer_fixture(target, value):
    """Exactly the D M3 legal old-writer fixture shape; target is offset 80..82."""
    x = m.make_fixture(tape=(st.ABSENT,) * 64)
    rows = [list(r) for r in x.state.base.rows]
    rows[0][st.M:st.BORN] = [2, 1, 0, 0] * 23
    rows[0][st.M + 48:st.M + 52] = [0, 2, 0, 0]
    rows[0][st.P0] = target; rows[0][st.R0] = value
    rows = tuple(map(tuple, rows))
    h = [list(r) for r in rows]; h[0][st.R0] = (value + 1) % 3
    h = tuple(map(tuple, h))
    base = st.World('compat', rows, 0, (st.ABSENT,) * 64, 0, st.GRANT)
    return m.M4World(st.HistoryWorld(base, h))


def writer_channel_fixture(target, value):
    """Old child WRITE targets candidate PRODUCT_A cell (60..62), testing ownership."""
    x = m.make_fixture(tape=(st.ABSENT,) * 64)
    rows = [list(r) for r in x.state.base.rows]
    rows[0][st.M:st.BORN] = [2, 1, 0, 0] * 23
    rows[0][st.M + 48:st.M + 52] = [0, 2, 0, 0]
    rows[0][st.P0] = target; rows[0][st.R0] = value
    rows = tuple(map(tuple, rows))
    h = [list(r) for r in rows]; h[0][st.R0] = (value + 1) % 3
    h = tuple(map(tuple, h))
    base = st.World('compat', rows, 0, (st.ABSENT,) * 64, 0, st.GRANT)
    return m.M4World(st.HistoryWorld(base, h))


def source_fixture_for_map(y, **kwargs):
    p = (1, (y[0] - 1) % 3, (y[1] - 2) % 3, (y[2] - 1) % 3)
    return m.make_fixture(producer_word=p, **kwargs)


def evaluate():
    res = {
        'candidate_id': m.CANDIDATE_ID,
        'law': m.LAW_ID,
        'candidate_source_sha256': m.CANDIDATE_SHA,
        'frozen_core_pins': [list(x) for x in m.CORE_PINS],
        'new_natural_run': False,
        'ready_to_run': False,
        'frozen_u1r_invocation': ('Every active step calls frozen u1r.step/advance_state; '
                                  'no blanket native=0 claim.'),
        'structure': m.STRUCTURE,
    }
    res['active_archive_replay'] = archive_replay()
    src = (HERE / 'm4_candidate.py').read_text()
    res['active_always_on'] = {
        'composition_enabled_present_in_source': 'composition_enabled' in src,
        'M4World_fields': sorted(m.M4World.__dataclass_fields__.keys()),
        'step_parameters': list(m.M4World.step.__code__.co_varnames[:m.M4World.step.__code__.co_argcount]),
    }

    # Normal unsupervised three-step sequence from initial source only.
    x0 = m.make_fixture()
    x1, e1, o1 = x0.step(True)
    x2, e2, o2 = x1.step(True)
    x3, e3, o3 = x2.step(True)
    bP = tuple(x1.material[8:12]); bF = tuple(x1.material[12:16])
    cP = tuple(x2.material[16:20]); cF = tuple(x2.material[20:24])
    A_map_src = m._map_of((1, 0, 0, 0))
    res['ordinary_unsupervised_three_steps'] = {
        'step1': {
            'ctx': o1['commit']['runtime_ctx']['ctx'],
            'product_A': list(x1.material[60:63]),
            'A_output_map_expected': list(m.proc_map(A_map_src, o1['commit']['runtime_ctx']['ctx'])),
            'B_formed': m._is_recognized_unit(bP, bF),
            'B_map': list(m._map_of(bP)),
            'B_map_differs_A_output': m._map_of(bP) != tuple(x1.material[60:63]),
            'B_P_differs_source_P': bP != (1, 0, 0, 0),
            'B_F_dynamic_signature': bF == m.fword_for_map(m._map_of(bP), 0),
            'A_feedback_restored': x1.material[0] == 1,
            'events': [e['kind'] for e in e1],
            'legacy_obs_present': o1['legacy_observation'] is not None,
            'cost_total': o1['commit']['cost_total'],
            'cost_items_sum_matches': sum(o1['commit']['cost_items'].values()) == o1['commit']['cost_total'],
            'credit_delta_to_legacy': (u1r.step(x0.state)[0].base.credit - x1.state.base.credit),
            'fixed_credit_equals_legacy_minus_cost':
                x1.state.base.credit == u1r.step(x0.state)[0].base.credit - o1['commit']['cost_total'],
        },
        'step2_no_intervention': {
            'products': {r: list(x2.material[m.PRODUCT_BY_BASE[b][0]:m.PRODUCT_BY_BASE[b][0] + 3])
                         for r, b in (('A', 0), ('B', 8), ('C', 16))},
            'produced_bases': sorted(e['base'] for e in e2 if e['kind'] == 'M4_PRODUCE'),
            'feedback_bases': sorted(e['base'] for e in e2 if e['kind'] == 'M4_FEEDBACK'),
            'combine_events': len([e for e in e2 if e['kind'] == 'M4_COMBINE_FORM']),
            'C_map': list(m._map_of(cP)),
            'C_map_differs_A_and_B': m._map_of(cP) not in (
                m._map_of((1, 0, 0, 0)), m._map_of(bP)),
            'C_F_dynamic_signature': cF == m.fword_for_map(m._map_of(cP), 0),
            'A_token_restored': x2.material[0] == 1,
            'B_token_restored': x2.material[8] == 1,
            'conflict_events': len([e for e in e2 if 'CONFLICT' in e['kind'] or e['kind'] == 'M4_OWNERSHIP_BLOCK']),
            'events': [e['kind'] for e in e2],
            'cost_total': o2['commit']['cost_total'],
            'credit_delta_to_legacy': u1r.step(x1.state)[0].base.credit - x2.state.base.credit,
        },
        'step3_no_intervention': {
            'products': {r: list(x3.material[m.PRODUCT_BY_BASE[b][0]:m.PRODUCT_BY_BASE[b][0] + 3])
                         for r, b in (('A', 0), ('B', 8), ('C', 16))},
            'produced_bases': sorted(e['base'] for e in e3 if e['kind'] == 'M4_PRODUCE'),
            'feedback_bases': sorted(e['base'] for e in e3 if e['kind'] == 'M4_FEEDBACK'),
            'all_three_tokens_restored': all(x3.material[b] == 1 for b in (0, 8, 16)),
            'events': [e['kind'] for e in e3],
            'cost_total': o3['commit']['cost_total'],
            'credit_delta_to_legacy': u1r.step(x2.state)[0].base.credit - x3.state.base.credit,
        },
    }

    # 27 actual source payloads: ordinary step2 AND step3 productive, no manual disable.
    ys = list(itertools.product(range(3), repeat=3))
    counts = {'n': 0, 'step1_form': 0, 'B_differs_source': 0,
              'step2_A_B_produce': 0, 'step2_A_B_feedback': 0, 'step2_C_combine': 0,
              'step3_A_B_C_produce': 0, 'step3_A_B_C_feedback': 0,
              'ordinary_conflict_events': 0}
    examples = []
    for y in ys:
        x = source_fixture_for_map(y)
        a, ea, oa = x.step(True)
        b, eb, ob = a.step(True)
        c, ec, oc = b.step(True)
        counts['n'] += 1
        counts['step1_form'] += len([e for e in ea if e['kind'] == 'M4_FORM_PROPAGATE']) == 1
        counts['B_differs_source'] += m._map_of(tuple(a.material[8:12])) != y
        counts['step2_A_B_produce'] += sorted(e['base'] for e in eb if e['kind'] == 'M4_PRODUCE') == [0, 8]
        counts['step2_A_B_feedback'] += sorted(e['base'] for e in eb if e['kind'] == 'M4_FEEDBACK') == [0, 8]
        counts['step2_C_combine'] += len([e for e in eb if e['kind'] == 'M4_COMBINE_FORM']) == 1
        counts['step3_A_B_C_produce'] += sorted(e['base'] for e in ec if e['kind'] == 'M4_PRODUCE') == [0, 8, 16]
        counts['step3_A_B_C_feedback'] += sorted(e['base'] for e in ec if e['kind'] == 'M4_FEEDBACK') == [0, 8, 16]
        counts['ordinary_conflict_events'] += len(
            [e for e in eb + ec if 'CONFLICT' in e['kind'] or e['kind'] == 'M4_OWNERSHIP_BLOCK'])
        if y in ((0, 0, 0), (1, 2, 1)):
            examples.append({'source_map': list(y), 'step2_products':
                             [list(b.material[m.PRODUCT_BY_BASE[k][0]:m.PRODUCT_BY_BASE[k][0] + 3])
                              for k in (0, 8)],
                             'step2_C_map': list(m._map_of(tuple(b.material[16:20]))),
                             'step3_products':
                             [list(c.material[m.PRODUCT_BY_BASE[k][0]:m.PRODUCT_BY_BASE[k][0] + 3])
                              for k in (0, 8, 16)]})
    res['source_27_ordinary_coexistence'] = {'counts': counts, 'examples': examples}

    # D 9 old committed write / firstfill controls: end-to-end old value preserved.
    writer_cases = []
    distinct_prod_outputs = set()
    for target in (80, 81, 82):
        for value in range(3):
            x = d_writer_fixture(target, value)
            old, lo = u1r.step(x.state)
            after, ev, obs = x.step(True)
            accepted = [r for r in lo['accepted']
                        if ((1, st.M + target), value) in r['writes']]
            old_val = old.base.rows[1][st.M + target]
            final_val = after.material[target]
            # all old accepted material write fields must equal final candidate material
            old_material_fields_ok = True
            for rel in lo['accepted']:
                for (j, col), val in rel['writes']:
                    if j == 1 and st.M <= col < st.BORN:
                        if after.material[col - st.M] != val:
                            old_material_fields_ok = False
            prod = [e for e in ev if e['kind'] == 'M4_PRODUCE' and e['base'] == 0]
            out_map = prod[0]['output_map'] if prod else None
            if out_map:
                distinct_prod_outputs.add(tuple(out_map))
            writer_cases.append({
                'target': target, 'value': value,
                'old_accepted_count': len(accepted),
                'old_firstfill': lo['firstfill'],
                'old_stage_value': old_val,
                'final_committed_value': final_val,
                'old_value_end_to_end_preserved': old_val == final_val == value,
                'all_old_accepted_material_fields_final_match': old_material_fields_ok,
                'old_protected_record': obs['commit']['old_protected_material_cells'],
                'old_committed_material_preserved_flag': obs['commit']['old_committed_material_preserved'],
                'old_accepted_write_fields_end_to_end_preserved':
                    obs['commit']['old_accepted_write_fields_end_to_end_preserved'],
                'old_firstfill_end_to_end_preserved':
                    obs['commit']['old_firstfill_end_to_end_preserved'],
                'unified_final_delta_owner_entries':
                    [x for x in obs['commit']['unified_final_material_delta']
                     if x['cell'] == target],
                'old_ledger_intermediate_digest': lo['after'],
                'legacy_intermediate_digest': obs['commit']['legacy_intermediate_after_digest'],
                'final_digest': obs['commit']['final_digest'],
                'final_differs_intermediate_only_on_candidate_fields':
                    obs['commit']['final_digest'] != lo['after'],
                'candidate_produced_map_conditioned_on_old_value': out_map,
                'runtime_ctx': obs['commit']['runtime_ctx']['ctx'],
                'new_candidate_writes_present': len(obs['commit']['candidate_writes']) > 0,
            })
    res['d_old_committed_write_controls'] = {
        'cases': writer_cases,
        'count': len(writer_cases),
        'old_accepted_9': sum(c['old_accepted_count'] > 0 for c in writer_cases),
        'old_preserved_end_to_end': sum(c['old_value_end_to_end_preserved'] for c in writer_cases),
        'all_old_fields_match': sum(c['all_old_accepted_material_fields_final_match'] for c in writer_cases),
        'candidate_also_committed_all': sum(c['new_candidate_writes_present'] for c in writer_cases),
        'distinct_candidate_output_maps_across_old_values': len(distinct_prod_outputs),
        'candidate_maps': sorted([list(x) for x in distinct_prod_outputs]),
    }
    # Next frozen transition history delta observes candidate-committed cells.
    lw_next, lo_next = u1r.step(x1.state)
    delta_offsets = sorted({entry[0][1] - st.M for entry in lo_next['delta']
                            if isinstance(entry[0], tuple) and entry[0][0] == 1})
    final_changed_offsets = sorted({i for i in range(92)
                                    if x0.material[i] != x1.material[i]})
    candidate_written_offsets = sorted({w['cell'] for w in o1['commit']['candidate_writes']})
    res['next_frozen_history_delta'] = {
        'candidate_attempted_write_offsets': candidate_written_offsets,
        'final_committed_material_changed_offsets_vs_initial': final_changed_offsets,
        'next_frozen_row1_delta_material_offsets': delta_offsets,
        'final_committed_changes_in_next_frozen_delta':
            sorted(set(final_changed_offsets).intersection(delta_offsets)),
        'all_final_committed_changes_enter_delta':
            set(final_changed_offsets).issubset(set(delta_offsets)),
    }

    # Shared candidate channel ownership conflict: old write into PRODUCT_A cell60.
    wc = writer_channel_fixture(60, 0)
    oldc, loc = u1r.step(wc.state)
    afterc, evc, obsc = wc.step(True)
    res['ownership_conflict_on_candidate_channel'] = {
        'old_value_cell60': oldc.base.rows[1][st.M + 60],
        'final_cell60': afterc.material[60],
        'old_preserved': oldc.base.rows[1][st.M + 60] == afterc.material[60] == 0,
        'A_ownership_block_event': any(e['kind'] == 'M4_OWNERSHIP_BLOCK' and e.get('base') == 0 for e in evc),
        'A_did_not_produce': not any(e['kind'] == 'M4_PRODUCE' and e.get('base') == 0 for e in evc),
        'A_token_unchanged': afterc.material[0] == 1,
        'protected_record': obsc['commit']['old_protected_material_cells'],
    }

    # Runtime functionality: token and legacy public material variations.
    tok_outputs = []
    for tok in (0, 1, 2):
        x = m.make_fixture(tape=(tok,) * 64)
        a, e, o = x.step(True)
        prod = [z for z in e if z['kind'] == 'M4_PRODUCE' and z['base'] == 0][0]
        tok_outputs.append({'token': tok, 'ctx': o['commit']['runtime_ctx']['ctx'],
                            'A_output_map': prod['output_map'],
                            'B_map': list(m._map_of(tuple(a.material[8:12])))})
    mat_outputs = []
    for init in ((0, m.HOLE, m.HOLE), (1, m.HOLE, m.HOLE), (2, m.HOLE, m.HOLE)):
        x = m.make_fixture(legacy_public_init=init)
        a, e, o = x.step(True)
        prod = [z for z in e if z['kind'] == 'M4_PRODUCE' and z['base'] == 0][0]
        mat_outputs.append({'legacy_public_init': list(init),
                            'ctx': o['commit']['runtime_ctx']['ctx'],
                            'legacy_public_preserved': list(a.material[80:83]) == list(init),
                            'A_output_map': prod['output_map']})
    res['runtime_functional_variation'] = {
        'token_variation': tok_outputs,
        'distinct_token_A_output_maps': len({tuple(x['A_output_map']) for x in tok_outputs}),
        'distinct_token_B_maps': len({tuple(x['B_map']) for x in tok_outputs}),
        'legacy_material_input_variation': mat_outputs,
        'distinct_material_A_output_maps': len({tuple(x['A_output_map']) for x in mat_outputs}),
        'legacy_public_cells_preserved_all': all(x['legacy_public_preserved'] for x in mat_outputs),
    }

    # Formation/combine and feedback read actual public channel material.
    b_override, ebo, obo = m.counterfactual_step(x1, product_override={8: (0, 0, 0)})
    c_base_map = list(m._map_of(tuple(x2.material[16:20])))
    c_over_map = list(m._map_of(tuple(b_override.material[16:20])))
    fb_override, efo, ofo = m.counterfactual_step(x0, product_override={0: (0, 0, 0)})
    res['public_material_causality'] = {
        'combine_baseline_C_map': c_base_map,
        'combine_override_B_channel_000_C_map': c_over_map,
        'combine_changes_with_actual_B_channel': c_base_map != c_over_map,
        'override_event': any(e['kind'] == 'M4_COUNTERFACTUAL_CHANNEL_OVERRIDE' for e in ebo),
        'feedback_override_A_channel': {
            'A_token_after_override': fb_override.material[0],
            'A_feedback_event': any(e['kind'] == 'M4_FEEDBACK' and e['base'] == 0 for e in efo),
            'A_mismatch_event': any(e['kind'] == 'M4_FEEDBACK_MISMATCH' and e['base'] == 0 for e in efo),
            'B_formed_from_actual_override_material':
                m._map_of(tuple(fb_override.material[8:12])) ==
                m.propagate_map((0, 0, 0), ofo['commit']['runtime_ctx']['ctx']),
        },
    }

    # Invalid-signature unit does not execute or receive feedback.
    xi = m.make_fixture()
    wrong_map = (0, 1, 1)
    pwrong = (1, (wrong_map[0] - 1) % 3, (wrong_map[1] - 2) % 3, (wrong_map[2] - 1) % 3)
    fwrong = list(m.fword_for_map(wrong_map)); fwrong[2] = (fwrong[2] + 1) % 3
    for i, v in enumerate(pwrong + tuple(fwrong)):
        xi = xi.with_material_cell(8 + i, v)
    a_i, e_i, o_i = xi.step(True)
    res['invalid_signature_rejected'] = {
        'trigger_still_true_from_source_A': m.is_candidate_state(xi.state),
        'B_recognized': m._is_recognized_unit(
            tuple(xi.material[8:12]), tuple(xi.material[12:16])),
        'B_produced': any(e['kind'] == 'M4_PRODUCE' and e['base'] == 8 for e in e_i),
        'B_feedback': any(e['kind'] == 'M4_FEEDBACK' and e['base'] == 8 for e in e_i),
        'B_product_channel_remains_hole': all(v == m.HOLE for v in a_i.material[64:67]),
        'invalid_signature_event': any(e['kind'] == 'M4_INVALID_SIGNATURE_REJECT' and e['base'] == 8 for e in e_i),
    }

    # Feedback block -> no restore; single-key restore preserves H/credit; resumes.
    xb, eb, ob = m.counterfactual_step(x1, block_feedback=(0,))
    restored = xb.with_material_cell(0, 1)
    xr, er, or_ = restored.step(True)
    res['feedback_block_single_key_restore'] = {
        'blocked_A_token': xb.material[0],
        'blocked_B_token': xb.material[8],
        'blocked_event': any(e['kind'] == 'M4_FEEDBACK_BLOCKED' and e['base'] == 0 for e in eb),
        'restore_delta_cells': [i for i in range(92) if xb.material[i] != restored.material[i]],
        'restore_history_unchanged': xb.state.history == restored.state.history,
        'restore_credit_unchanged': xb.state.base.credit == restored.state.base.credit,
        'restore_legal': st.legal(restored.state.base.rows, restored.tick),
        'resumed_A_feedback': any(e['kind'] == 'M4_FEEDBACK' and e['base'] == 0 for e in er),
        'resumed_A_token_restored': xr.material[0] == 1,
    }
    # Formation block at base16 prevents C; A/B continue ordinary.
    xf, ef, of_ = m.counterfactual_step(x1, block_formation=(16,))
    res['formation_block'] = {
        'C_remains_blank': all(v == m.HOLE for v in xf.material[16:24]),
        'A_B_still_produce': sorted(e['base'] for e in ef if e['kind'] == 'M4_PRODUCE') == [0, 8],
        'formation_block_event': any(e['kind'] == 'M4_FORMATION_BLOCKED' and e['base'] == 16 for e in ef),
    }

    # Observer noninterference and record parity.
    aT, eT, oT = x0.step(True)
    aF, eF, oF = x0.step(False)
    res['observer_noninterference'] = {
        'inner_digest_equal': aT.state.digest() == aF.state.digest(),
        'credit_equal': aT.state.base.credit == aF.state.base.credit,
        'history_equal': aT.state.history == aF.state.history,
        'material_equal': aT.material == aF.material,
        'record_false_events_empty': eF == [],
        'record_false_obs_none': oF is None,
        'record_true_obs_present': oT is not None and 'commit' in oT,
        'checkpoint_equal': aT.checkpoint() == aF.checkpoint(),
    }

    # Checkpoint roundtrip and tamper identity.
    cp = x1.checkpoint()
    rt = m.M4World.restore(cp)
    tamper = {}
    bad = json.loads(cp); bad['sha256'] = '0' * 64
    try:
        m.M4World.restore(m.canon(bad)); tamper['outer_hash'] = 'ACCEPTED'
    except Exception as e:
        tamper['outer_hash'] = type(e).__name__
    def check_tamper(name, mutate_doc):
        bad = json.loads(cp)
        mutate_doc(bad)
        bad['sha256'] = m.sha(m.canon(bad['candidate']))
        try:
            m.M4World.restore(m.canon(bad))
            tamper[name] = 'ACCEPTED'
        except Exception as e:
            tamper[name] = type(e).__name__
    check_tamper('structure', lambda d: d['candidate'].__setitem__(
        'structure', dict(d['candidate']['structure'], block_len=99)))
    check_tamper('core_pins', lambda d: d['candidate'].__setitem__('core_pins', [['tampered', '00']]))
    check_tamper('candidate_source_sha', lambda d: d['candidate'].__setitem__('candidate_source_sha256', '0' * 64))
    res['checkpoint'] = {
        'roundtrip_state_equal': rt.state.digest() == x1.state.digest(),
        'roundtrip_checkpoint_equal': rt.checkpoint() == cp,
        'binds_candidate_source_sha': m.CANDIDATE_SHA,
        'binds_core_pins': [list(x) for x in m.CORE_PINS],
        'tamper_rejection': tamper,
    }

    # Credit accounting and refusal stress (default reachable refusal likely unreachable).
    helper_ok = True
    for avail in (0, 1, 4, 20, 21, 100):
        for cost in (0, 1, 21, 1000):
            try:
                out = m._charge_credit(avail, cost)
                helper_ok &= (cost <= avail and out == avail - cost)
            except ValueError as e:
                helper_ok &= (cost > avail and str(e) == 'M4 credit insufficient')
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
    res['credit_accounting'] = {
        'step1_cost_expected': 21,
        'step1_actual': o1['commit']['cost_total'],
        'step2_cost_expected': 27,
        'step2_actual': o2['commit']['cost_total'],
        'step3_cost_expected': 29,
        'step3_actual': o3['commit']['cost_total'],
        'cost_items': {'step1': o1['commit']['cost_items'],
                       'step2': o2['commit']['cost_items'],
                       'step3': o3['commit']['cost_items']},
        'helper_boundary_all_ok': helper_ok,
        'min_archive_legacy_credit': res['active_archive_replay']['min_legacy_successor_credit'],
        'default_archive_credit_sufficient': res['active_archive_replay']['min_legacy_successor_credit'] > 29,
        'synthetic_cost_stress_true_error': eTcr,
        'synthetic_cost_stress_false_error': eFcr,
        'synthetic_symmetric_insufficient': eTcr == eFcr == 'M4 credit insufficient',
    }

    # Wrap-up gates.
    ar = res['active_archive_replay']
    os_ = res['ordinary_unsupervised_three_steps']
    c27 = res['source_27_ordinary_coexistence']['counts']
    w = res['d_old_committed_write_controls']
    rf = res['runtime_functional_variation']
    pmc = res['public_material_causality']
    gates = {
        'active_always_on_no_switch': not res['active_always_on']['composition_enabled_present_in_source'],
        'archive_320_legal_exact': ar['legal_successors'] == 320 and ar['exact_archive_after_digest'] == 320,
        'archive_320_old_obs_history_credit_record': (
            ar['legacy_observation_canonical_equal'] == 320
            and ar['legacy_history_equal'] == 320
            and ar['legacy_credit_equal'] == 320
            and ar['record_false_equal_no_obs'] == 320
            and ar['trigger_hits'] == 0),
        'ordinary_step2_A_B_both_produce_no_conflict':
            os_['step2_no_intervention']['produced_bases'] == [0, 8]
            and os_['step2_no_intervention']['feedback_bases'] == [0, 8]
            and os_['step2_no_intervention']['C_map_differs_A_and_B']
            and os_['step2_no_intervention']['conflict_events'] == 0,
        'ordinary_step3_A_B_C_produce_feedback':
            os_['step3_no_intervention']['produced_bases'] == [0, 8, 16]
            and os_['step3_no_intervention']['feedback_bases'] == [0, 8, 16]
            and os_['step3_no_intervention']['all_three_tokens_restored'],
        '27_source_ordinary_coexistence':
            c27['step1_form'] == 27 and c27['B_differs_source'] == 27
            and c27['step2_A_B_produce'] == 27 and c27['step2_A_B_feedback'] == 27
            and c27['step2_C_combine'] == 27
            and c27['step3_A_B_C_produce'] == 27 and c27['step3_A_B_C_feedback'] == 27
            and c27['ordinary_conflict_events'] == 0,
        'd_9_old_writes_preserved_end_to_end':
            w['old_accepted_9'] == 9 and w['old_preserved_end_to_end'] == 9
            and w['all_old_fields_match'] == 9 and w['candidate_also_committed_all'] == 9
            and all(c['old_accepted_write_fields_end_to_end_preserved']
                    and c['old_firstfill_end_to_end_preserved']
                    and any(x['owner'] == 'old_protected' for x in c['unified_final_delta_owner_entries'])
                    for c in w['cases']),
        'candidate_writes_enter_next_frozen_history_delta':
            res['next_frozen_history_delta']['all_final_committed_changes_enter_delta'],
        'old_material_conditions_new_output':
            w['distinct_candidate_output_maps_across_old_values'] == 3,
        'ownership_conflict_does_not_overwrite_old':
            res['ownership_conflict_on_candidate_channel']['old_preserved']
            and res['ownership_conflict_on_candidate_channel']['A_ownership_block_event']
            and res['ownership_conflict_on_candidate_channel']['A_did_not_produce'],
        'runtime_token_and_material_variation':
            rf['distinct_token_A_output_maps'] == 3
            and rf['distinct_token_B_maps'] == 3
            and rf['distinct_material_A_output_maps'] == 3
            and rf['legacy_public_cells_preserved_all'],
        'public_channel_causality':
            pmc['combine_changes_with_actual_B_channel']
            and pmc['feedback_override_A_channel']['A_token_after_override'] == 0
            and pmc['feedback_override_A_channel']['A_mismatch_event']
            and pmc['feedback_override_A_channel']['B_formed_from_actual_override_material'],
        'invalid_signature_not_executed':
            res['invalid_signature_rejected']['B_recognized'] is False
            and not res['invalid_signature_rejected']['B_produced']
            and not res['invalid_signature_rejected']['B_feedback']
            and res['invalid_signature_rejected']['invalid_signature_event'],
        'feedback_block_single_key_restore':
            res['feedback_block_single_key_restore']['blocked_A_token'] == 0
            and res['feedback_block_single_key_restore']['restore_delta_cells'] == [0]
            and res['feedback_block_single_key_restore']['restore_history_unchanged']
            and res['feedback_block_single_key_restore']['restore_credit_unchanged']
            and res['feedback_block_single_key_restore']['resumed_A_feedback'],
        'formation_block_prevents_C_but_A_B_continue':
            res['formation_block']['C_remains_blank']
            and res['formation_block']['A_B_still_produce'],
        'observer_noninterference': all(
            v for k, v in res['observer_noninterference'].items()),
        'checkpoint_identity_tamper_rejected':
            res['checkpoint']['roundtrip_state_equal']
            and res['checkpoint']['roundtrip_checkpoint_equal']
            and all(v != 'ACCEPTED' for v in tamper.values()),
        'credit_explicit_and_refusal_symmetric':
            res['credit_accounting']['step1_actual'] == 21
            and res['credit_accounting']['step2_actual'] == 27
            and res['credit_accounting']['step3_actual'] == 29
            and res['credit_accounting']['helper_boundary_all_ok']
            and res['credit_accounting']['synthetic_symmetric_insufficient'],
    }
    res['gates'] = gates
    res['status'] = 'M4_JOINT_COMPOSITION_PASS' if all(gates.values()) else 'M4_JOINT_COMPOSITION_FAIL'
    return res


if __name__ == '__main__':
    out = evaluate()
    print(json.dumps(out, indent=2, sort_keys=True, ensure_ascii=False))
