#!/usr/bin/env python3
"""Deterministic evaluation of the M3 unified ACTIVE candidate.

Replays all 320 authenticated U1-R archive preimages through M3 active mode
(record True and False), then evaluates unified active old/new processing,
non-copy functional formation across all 27 public outputs, feedback/causality,
blocking/refusal, costs, checkpoint/source-pin identity, and noninterference.
No new natural run, no READY_TO_RUN, no modifications to frozen sources.
"""
from __future__ import annotations
import gzip, hashlib, itertools, json, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import m3_candidate as m
import u1r
from u1r import state as st


def sha_file(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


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
    assert raw_sha == pins[gz_key]
    assert plain_sha == pins[jsonl_key]
    rows = [json.loads(l) for l in plain.splitlines()]
    assert len(rows) == 320
    total = legal = digest_eq = obs_eq = hist_eq = credit_eq = rec_false_eq = 0
    trigger_hits = []
    min_legacy_credit = None
    legacy_ledger_keys = set()
    windows = 0
    for i in range(0, len(rows), 8):
        group = rows[i:i + 8]
        first = group[0]
        base = u1r.BaseWorld(first['profile'], tuple(map(tuple, first['history'])),
                             first['tick'], tuple(r['token'] for r in group))
        w = u1r.World.from_base(base)
        assert w.digest() == first['before']
        windows += 1
        for r in group:
            mw = m.M3World(w)
            trig = m.is_candidate_state(w)
            if trig:
                trigger_hits.append({'index': i, 'before': r['before'],
                                     'tick': r.get('tick')})
            lw, lobs_direct = u1r.step(w)
            min_legacy_credit = (lw.base.credit if min_legacy_credit is None
                                 else min(min_legacy_credit, lw.base.credit))
            after, ev, lobs = mw.step(True)
            total += 1
            if not trig:
                # Full active legacy preservation at non-candidate preimages.
                if st.legal(after.state.base.rows, after.state.base.tick):
                    legal += 1
                if after.state.digest() == r['after']:
                    digest_eq += 1
                if m.canon(lobs) == m.canon(lobs_direct):
                    obs_eq += 1
                    legacy_ledger_keys.update(lobs_direct.keys())
                if after.state.history == lw.history:
                    hist_eq += 1
                if after.state.base.credit == lw.base.credit:
                    credit_eq += 1
                af, evf, lobsf = mw.step(False)
                if (af.state.digest() == r['after'] and evf == [] and lobsf is None
                        and af.state.base.credit == lw.base.credit):
                    rec_false_eq += 1
            w = lw
    return {
        'authenticated_input': True,
        'archive_gz_sha256': raw_sha,
        'archive_jsonl_sha256': plain_sha,
        'windows': windows,
        'preimages_total': total,
        'active_candidate_trigger_hits': len(trigger_hits),
        'trigger_hit_examples': trigger_hits[:3],
        'legal_successors': legal,
        'exact_archive_after_digest_match': digest_eq,
        'legacy_observation_canonical_equal': obs_eq,
        'legacy_ledger_keys': sorted(legacy_ledger_keys),
        'legacy_history_equal': hist_eq,
        'legacy_credit_equal': credit_eq,
        'record_false_state_credit_equal_and_no_obs': rec_false_eq,
        'min_legacy_successor_credit': min_legacy_credit,
    }


def evaluate():
    res = {
        'candidate_id': m.CANDIDATE_ID,
        'law': m.LAW_ID,
        'candidate_source_sha256': m.CANDIDATE_SHA,
        'frozen_core_pins': [list(x) for x in m.CORE_PINS],
        'new_natural_run': False,
        'ready_to_run': False,
        'frozen_u1r_legacy_invocation': ('Every M3 active step calls frozen '
                                         'u1r.step(record=True) or u1r.advance_state(record=False); '
                                         'this is engineering replay, not zero-legacy-call native.'),
    }
    res['active_archive_replay'] = archive_replay()
    # No compatibility switch in candidate API/source.
    src = (HERE / 'm3_candidate.py').read_text()
    res['active_always_on'] = {
        'composition_enabled_present_in_source': 'composition_enabled' in src,
        'M3World_fields': sorted(getattr(m.M3World, '__dataclass_fields__', {}).keys()),
        'step_parameters': list(m.M3World.step.__code__.co_varnames[:m.M3World.step.__code__.co_argcount]),
    }

    Y = (1, 2, 1)
    Z = m.compose_new_map(Y)
    x0 = m.make_fixture()
    legacy_direct_after, legacy_direct_obs = u1r.step(x0.state)
    # Step1: old candidate producer + formation of new type + old feedback,
    # while frozen legacy processing also runs and returns full legacy ledger.
    x1, ev1, lobs1 = x0.step(True)
    form_events = [e for e in ev1 if e['kind'] == 'M3_FORM']
    prod_events = [e for e in ev1 if e['kind'] == 'M3_PRODUCE']
    fb_events = [e for e in ev1 if e['kind'] == 'M3_FEEDBACK']
    bP = tuple(x1.material[8:12]); bF = tuple(x1.material[12:16])
    aP = tuple(x1.material[0:4]); aF = tuple(x1.material[4:8])
    res['unified_active_step1'] = {
        'trigger': m.is_candidate_state(x0.state),
        'outputs': list(x1.observe()['outputs']),
        'source_map_expected': list(Y),
        'new_map_expected_compose': list(Z),
        'formed_B_map': list(m._map_of(bP)),
        'formed_B_P_word': list(bP),
        'source_A_P_word': list((1, 0, 0, 0)),
        'formed_P_equals_source_P': bP == (1, 0, 0, 0),
        'formed_map_equals_source_map': m._map_of(bP) == Y,
        'formed_F_word': list(bF),
        'formed_F_equals_M2_fixed_template': bF == (1, 0, 0, 0),
        'formed_F_is_signature_of_new_map': bF == m.fword_for_map(m._map_of(bP), 0),
        'source_token_restored': aP[0] == 1,
        'source_ack_toggled': aF[1] == 1,
        'produce_events': len(prod_events),
        'formation_events': len(form_events),
        'feedback_events': len(fb_events),
        'legacy_ledger_returned': lobs1 is not None,
        'legacy_ledger_matches_direct_u1r_step': m.canon(lobs1) == m.canon(legacy_direct_obs),
        'legacy_history_preserved_from_legacy_successor':
            x1.state.history == legacy_direct_after.history,
        'legacy_history_preserved_from_pre_rel': x1.state.history == x0.state.history,
        'cost_expected': m.PRODUCER_COST + m.FORMATION_COST + m.FEEDBACK_COST,
        'credit_delta_to_legacy': legacy_direct_after.base.credit - x1.state.base.credit,
    }
    # Single-key X-only: switch off source A token only (0->1? A token 1->0),
    # no H/credit change. Then step2 runs B new function map Z.
    x1_suppress = x1.with_material_cell(0, 0)
    res['single_key_suppress_before_step2'] = {
        'material_delta_cells': [i for i in range(92)
                                 if x1.material[i] != x1_suppress.material[i]],
        'material_delta': [[0, x1.material[0], x1_suppress.material[0]]],
        'history_exact_unchanged': x1.state.history == x1_suppress.state.history,
        'credit_exact_unchanged': x1.state.base.credit == x1_suppress.state.base.credit,
        'legal': st.legal(x1_suppress.state.base.rows, x1_suppress.tick),
    }
    x2, ev2, lobs2 = x1_suppress.step(True)
    bP2 = tuple(x2.material[8:12]); bF2 = tuple(x2.material[12:16])
    res['unified_active_step2_new_type'] = {
        'outputs': list(x2.observe()['outputs']),
        'outputs_equal_new_Z': list(x2.observe()['outputs']) == list(Z),
        'outputs_differ_old_Y': list(x2.observe()['outputs']) != list(Y),
        'B_map': list(m._map_of(bP2)),
        'B_token_restored': bP2[0] == 1,
        'B_ack_after_feedback': bF2[1],
        'A_token_remains_zero': x2.material[0] == 0,
        'events': [e['kind'] for e in ev2],
        'legacy_ledger_matches_direct_u1r_step_on_same_state':
            m.canon(lobs2) == m.canon(u1r.step(x1_suppress.state)[1]),
        'cost_expected': m.PRODUCER_COST + m.FEEDBACK_COST,
        'credit_delta_to_legacy':
            u1r.step(x1_suppress.state)[0].base.credit - x2.state.base.credit,
    }
    x3, ev3, lobs3 = x2.step(True)
    res['unified_active_step3_maintenance'] = {
        'outputs': list(x3.observe()['outputs']),
        'outputs_still_Z': list(x3.observe()['outputs']) == list(Z),
        'B_P_word_unchanged_except_token': tuple(x3.material[8:12]) == tuple(x2.material[8:12]),
        'B_ack_before': x2.material[13], 'B_ack_after': x3.material[13],
        'events': [e['kind'] for e in ev3],
    }

    # 27 public-output formation sweep: every public public map Y yields formed
    # new type T(Y) != Y, all 27 distinct (injective operator), dynamic F.
    sweep = []
    for y in itertools.product(range(3), repeat=3):
        mw = m.make_fixture()
        af, ev, lobs = m.counterfactual_step(
            mw, record=True, public_output_override=y)
        p = tuple(af.material[8:12]); f = tuple(af.material[12:16])
        z = m._map_of(p)
        sweep.append({
            'public_Y': list(y),
            'formed_map': list(z),
            'expected_T': list(m.compose_new_map(y)),
            'formed_map_equals_T': z == m.compose_new_map(y),
            'copy_of_public_Y': z == y,
            'formed_P_equals_source_A_P': p == (1, 0, 0, 0),
            'formed_F_signature_holds': f == m.fword_for_map(z, 0),
            'formation_event': any(e['kind'] == 'M3_FORM' for e in ev),
        })
    res['formation_27_public_outputs'] = {
        'count': len(sweep),
        'formed_equals_T_count': sum(x['formed_map_equals_T'] for x in sweep),
        'copy_public_count': sum(x['copy_of_public_Y'] for x in sweep),
        'distinct_formed_maps': len({tuple(x['formed_map']) for x in sweep}),
        'distinct_formed_P_words': len({tuple(x['formed_map']) for x in sweep}),
        'formed_P_equals_source_P_count': sum(x['formed_P_equals_source_A_P'] for x in sweep),
        'formed_P_equals_source_P_public_values':
            [x['public_Y'] for x in sweep if x['formed_P_equals_source_A_P']],
        'signature_holds_count': sum(x['formed_F_signature_holds'] for x in sweep),
        'formation_event_count': sum(x['formation_event'] for x in sweep),
    }

    # Feedback reads actual public material: after B writes Z, override OUT.
    def feedback_override(override):
        af, ev, lobs = m.counterfactual_step(
            x1_suppress, record=True, public_output_override=override)
        return {
            'override': list(override),
            'A_token': af.material[0],
            'B_token': af.material[8],
            'B_ack': af.material[13],
            'A_feedback': any(e['kind'] == 'M3_FEEDBACK' and e['identity'][1] == 4 for e in ev),
            'B_feedback': any(e['kind'] == 'M3_FEEDBACK' and e['identity'][1] == 12 for e in ev),
            'B_mismatch': any(e['kind'] == 'M3_FEEDBACK_MISMATCH' and e['base'] == 8 for e in ev),
        }
    res['feedback_public_material_override'] = [
        feedback_override(Z), feedback_override(Y), feedback_override((2, 2, 2))]

    # Feedback block and true single-key X-only restore preserving H/credit.
    x2_block, ev2b, _ = m.counterfactual_step(x1_suppress, record=True, block_feedback=(8,))
    res['feedback_block'] = {
        'outputs': list(x2_block.observe()['outputs']),
        'B_token_after_block': x2_block.material[8],
        'B_ack_after_block': x2_block.material[13],
        'block_event': any(e['kind'] == 'M3_FEEDBACK_BLOCKED' for e in ev2b),
    }
    # Halted B (token0) has no producer; public output clears, no feedback.
    x_halt, evh, _ = x2_block.step(True)
    restored = x_halt.with_material_cell(8, 1)
    res['single_key_restore'] = {
        'halted_outputs': list(x_halt.observe()['outputs']),
        'halted_B_token': x_halt.material[8],
        'restore_delta_cells': [i for i in range(92)
                                if x_halt.material[i] != restored.material[i]],
        'restore_history_unchanged': x_halt.state.history == restored.state.history,
        'restore_credit_unchanged': x_halt.state.base.credit == restored.state.base.credit,
        'restore_legal': st.legal(restored.state.base.rows, restored.tick),
    }
    x_resume, evr, _ = restored.step(True)
    res['single_key_restore']['resume_outputs'] = list(x_resume.observe()['outputs'])
    res['single_key_restore']['resume_outputs_equal_Z'] = list(x_resume.observe()['outputs']) == list(Z)
    res['single_key_restore']['resume_B_token_restored'] = x_resume.material[8] == 1

    # Formation block and invalid public output: no new unit appears.
    xf_block, evf_block, _ = m.counterfactual_step(x0, record=True, block_formation=(8,))
    xf_invalid, evf_invalid, _ = m.counterfactual_step(
        x0, record=True, public_output_override=(3, 3, 3))
    res['formation_block_or_invalid_public'] = {
        'block_formation_B_still_blank':
            all(v == 3 for v in xf_block.material[8:16]),
        'block_formation_event': any(e['kind'] == 'M3_FORMATION_BLOCKED' for e in evf_block),
        'invalid_public_B_still_blank':
            all(v == 3 for v in xf_invalid.material[8:16]),
        'invalid_public_outputs': list(xf_invalid.observe()['outputs']),
        'invalid_public_no_FORM_event': not any(e['kind'] == 'M3_FORM' for e in evf_invalid),
    }

    # Checkpoint roundtrip and source/ROM pin tamper rejection.
    cp = x1.checkpoint()
    rt = m.M3World.restore(cp)
    res['checkpoint'] = {
        'roundtrip_state_equal': rt.state.digest() == x1.state.digest(),
        'roundtrip_checkpoint_equal': rt.checkpoint() == cp,
        'binds_core_pins': list(m.CORE_PINS),
        'binds_candidate_source_sha': m.CANDIDATE_SHA,
    }
    outer = json.loads(cp)
    tamper = {}
    # hash tamper
    bad = json.loads(cp); bad['sha256'] = '0' * 64
    try:
        m.M3World.restore(m.canon(bad)); tamper['hash'] = 'ACCEPTED'
    except Exception as e:
        tamper['hash'] = type(e).__name__
    # structure tamper with recomputed outer sha
    bad = json.loads(cp)
    bad['candidate'] = dict(bad['candidate']); bad['candidate']['structure'] = dict(bad['candidate']['structure'], block_len=99)
    bad['sha256'] = m.sha(m.canon(bad['candidate']))
    try:
        m.M3World.restore(m.canon(bad)); tamper['structure'] = 'ACCEPTED'
    except Exception as e:
        tamper['structure'] = type(e).__name__
    # source pin tamper
    bad = json.loads(cp)
    bad['candidate'] = dict(bad['candidate'])
    bad['candidate']['core_pins'] = [['tampered', '00']]
    bad['sha256'] = m.sha(m.canon(bad['candidate']))
    try:
        m.M3World.restore(m.canon(bad)); tamper['core_pins'] = 'ACCEPTED'
    except Exception as e:
        tamper['core_pins'] = type(e).__name__
    # candidate source sha tamper
    bad = json.loads(cp)
    bad['candidate'] = dict(bad['candidate'])
    bad['candidate']['candidate_source_sha256'] = '0' * 64
    bad['sha256'] = m.sha(m.canon(bad['candidate']))
    try:
        m.M3World.restore(m.canon(bad)); tamper['candidate_source_sha'] = 'ACCEPTED'
    except Exception as e:
        tamper['candidate_source_sha'] = type(e).__name__
    res['checkpoint']['tamper_rejection'] = tamper

    # Observer noninterference: record True vs False same state/credit/material/H.
    xrT, evT, obsT = x0.step(True)
    xrF, evF, obsF = x0.step(False)
    res['observer_noninterference'] = {
        'inner_digest_equal': xrT.state.digest() == xrF.state.digest(),
        'credit_equal': xrT.state.base.credit == xrF.state.base.credit,
        'history_equal': xrT.state.history == xrF.state.history,
        'material_equal': xrT.material == xrF.material,
        'record_false_events_empty': evF == [],
        'record_false_obs_none': obsF is None,
        'record_true_obs_present': obsT is not None,
    }

    # Explicit cost accounting and refusal branch. Frozen legacy step resets
    # successor credit to GRANT-legacy_cost; under legal archive/fixture states
    # remaining credit stays far above the M3 cost, so default reachable states
    # cannot trigger M3 refusal. Test _charge_credit symmetry directly and
    # exercise the step refusal branch under temporary synthetic cost stress.
    helper_refusals = []
    for avail in (0, 1, 4, 9, 10, 16):
        for cost in (0, 1, 4, 10, 100):
            try:
                out = m._charge_credit(avail, cost)
                expected_ok = cost <= avail
                helper_refusals.append({'available': avail, 'cost': cost,
                                        'accepted': True,
                                        'correct': expected_ok and out == avail - cost})
            except Exception as e:
                helper_refusals.append({'available': avail, 'cost': cost,
                                        'accepted': False,
                                        'correct': cost > avail and str(e) == 'M3 credit insufficient'})
    old_p, old_f, old_b = m.PRODUCER_COST, m.FORMATION_COST, m.FEEDBACK_COST
    try:
        m.PRODUCER_COST = 100000
        try:
            x0.step(True); eT = None
        except Exception as e:
            eT = str(e)
        try:
            x0.step(False); eF = None
        except Exception as e:
            eF = str(e)
    finally:
        m.PRODUCER_COST, m.FORMATION_COST, m.FEEDBACK_COST = old_p, old_f, old_b
    res['credit_refusal'] = {
        'producer_cost': m.PRODUCER_COST,
        'formation_cost': m.FORMATION_COST,
        'feedback_cost': m.FEEDBACK_COST,
        'step1_cost': res['unified_active_step1']['cost_expected'],
        'step1_credit_delta_to_legacy': res['unified_active_step1']['credit_delta_to_legacy'],
        'step2_cost': res['unified_active_step2_new_type']['cost_expected'],
        'step2_credit_delta_to_legacy': res['unified_active_step2_new_type']['credit_delta_to_legacy'],
        'min_archived_legacy_successor_credit': res['active_archive_replay']['min_legacy_successor_credit'],
        'archived_credit_sufficient_for_any_m3_step': res['active_archive_replay']['min_legacy_successor_credit'] > (
            2 * m.PRODUCER_COST + 2 * m.FEEDBACK_COST),
        'charge_helper_cases': len(helper_refusals),
        'charge_helper_all_correct': all(x['correct'] for x in helper_refusals),
        'synthetic_cost_stress_record_true_error': eT,
        'synthetic_cost_stress_record_false_error': eF,
        'synthetic_cost_stress_symmetric_insufficient':
            eT == eF == 'M3 credit insufficient',
    }
    # Source-only suppression (no A token) cannot form new unit.
    xs = m.make_fixture()
    xs0 = xs.with_material_cell(0, 0)
    xs1, evs, _ = xs0.step(True)
    res['source_dependency'] = {
        'initial_with_A_token_zero_outputs': list(xs1.observe()['outputs']),
        'B_blank': all(v == 3 for v in xs1.material[8:16]),
        'events': [e['kind'] for e in evs],
    }

    # Explicit summary gates.
    ar = res['active_archive_replay']
    gates = {
        'active_always_on_no_switch': not res['active_always_on']['composition_enabled_present_in_source'],
        'archive_320_legal': ar['legal_successors'] == 320 and ar['preimages_total'] == 320,
        'archive_320_exact_digest': ar['exact_archive_after_digest_match'] == 320,
        'archive_320_legacy_obs_equal': ar['legacy_observation_canonical_equal'] == 320,
        'archive_320_history_equal': ar['legacy_history_equal'] == 320,
        'archive_320_credit_equal': ar['legacy_credit_equal'] == 320,
        'archive_320_record_false_equal': ar['record_false_state_credit_equal_and_no_obs'] == 320,
        'unified_step1_old_Y_new_Z_same_active_state':
            res['unified_active_step1']['outputs'] == list(Y)
            and m._map_of(bP) == Z and Z != Y,
        'new_type_not_copy_source_P': not res['unified_active_step1']['formed_P_equals_source_P'],
        'new_F_dynamic_not_fixed_template':
            not res['unified_active_step1']['formed_F_equals_M2_fixed_template']
            and res['unified_active_step1']['formed_F_is_signature_of_new_map'],
        'step2_new_map_Z_sustained_feedback': res['unified_active_step2_new_type']['outputs_equal_new_Z']
            and res['unified_active_step2_new_type']['B_token_restored'],
        '27_public_noncopy_distinct':
            res['formation_27_public_outputs']['copy_public_count'] == 0
            and res['formation_27_public_outputs']['formed_equals_T_count'] == 27
            and res['formation_27_public_outputs']['distinct_formed_maps'] == 27,
        'feedback_route_uses_public_material':
            res['feedback_public_material_override'][0]['B_feedback']
            and not res['feedback_public_material_override'][1]['B_feedback']
            and res['feedback_public_material_override'][1]['A_feedback'],
        'single_key_restore_preserves_H_credit':
            res['single_key_restore']['restore_delta_cells'] == [8]
            and res['single_key_restore']['restore_history_unchanged']
            and res['single_key_restore']['restore_credit_unchanged']
            and res['single_key_restore']['resume_outputs_equal_Z'],
        'checkpoint_source_ROM_tamper_rejected':
            all(v != 'ACCEPTED' for v in res['checkpoint']['tamper_rejection'].values()),
        'observer_noninterference': all(v for k, v in res['observer_noninterference'].items()
                                       if k.startswith('record_false') or k.endswith('_equal') or k == 'record_true_obs_present'),
        'credit_accounting_explicit_and_refusal_symmetric':
            res['credit_refusal']['step1_credit_delta_to_legacy'] == res['credit_refusal']['step1_cost']
            and res['credit_refusal']['step2_credit_delta_to_legacy'] == res['credit_refusal']['step2_cost']
            and res['credit_refusal']['charge_helper_all_correct']
            and res['credit_refusal']['synthetic_cost_stress_symmetric_insufficient'],
        'legacy_ledger_full_returned':
            res['unified_active_step1']['legacy_ledger_matches_direct_u1r_step']
            and res['unified_active_step2_new_type']['legacy_ledger_matches_direct_u1r_step_on_same_state'],
    }
    res['gates'] = gates
    res['status'] = 'M3_ACTIVE_UNIFIED_PASS' if all(gates.values()) else 'M3_ACTIVE_UNIFIED_FAIL'
    return res


if __name__ == '__main__':
    out = evaluate()
    text = json.dumps(out, indent=2, sort_keys=True, ensure_ascii=False)
    print(text)
