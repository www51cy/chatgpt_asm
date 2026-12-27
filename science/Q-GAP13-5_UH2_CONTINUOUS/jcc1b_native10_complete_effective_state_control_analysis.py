#!/usr/bin/env python3
"""Zero-native-transition complete effective-state and control-successor analysis of archived JCC1b native10 run."""
import gzip, hashlib, json, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / 'bases/U1-R/src'))
from u1r import state as st, relations as rel
from u1r import unified_basis_v1 as ub, unified_history_v2 as uh
from u1r.combination_v1 import _latent_history, HistoryWorld

RUN = ROOT / 'artifacts/U1_R_UNIFIED/unified_history_v2/jcc1b_native10_run'
OUT = HERE / 'jcc1b_native10_complete_effective_state_control_result.json'
START_DIGEST = '397143baa2b3cf51476d8dbbdc7b98353e5f3cca37caa197a8040c0f8c15cad3'
END_DIGEST = 'c1d9a071179df9763dda5b753c4a6fcb495c5826981c6426acbcd231de9aee3f'

forbidden = []
def guard(frame, event, arg):
    if event == 'call':
        n = frame.f_code.co_name; f = frame.f_code.co_filename
        if '/u1r/' in f and (n in {'step','step_uh2','prepare','physical','advance_state','advance_uh2','evolve','_evolve_uh2','_successor'} or n.startswith(('step_','advance_','evolve','_evolve'))):
            forbidden.append(n); raise RuntimeError('forbidden native entry ' + n)

def skey(r):
    return (int(r.actor), int(r.address), r.kind, tuple(int(x) for x in r.word),
            tuple((tuple(int(x) for x in k), int(v)) for k, v in r.writes))
def dskey(r):
    return (int(r['actor']), int(r['address']), r['kind'], tuple(int(x) for x in r['word']),
            tuple((tuple(int(x) for x in k), int(v)) for k, v in r['writes']))
def full_identity(r):
    return (int(r.actor), int(r.address), r.kind, tuple(int(x) for x in r.word),
            tuple((tuple(int(x) for x in k), int(v)) for k, v in r.reads),
            tuple((tuple(int(x) for x in k), int(v)) for k, v in r.writes))

def pure_offer_eligible(G, H, tick):
    active = tuple(i for i, r in enumerate(G) if r[st.S] in (2, 3))
    occ = tuple(i for i, r in enumerate(G) if r[st.S])
    offers = [r for j in active for a in range(0, 92, 4) if (r := rel.derive(G, j, a, tick, occ, active)) is not None]
    delta = ub._delta_dict(H, G)
    eligible = [r for r in offers if r.writes and uh._effective_reads(r) & delta.keys()]
    return offers, eligible, active, occ

def main():
    raw_b_gz = [(RUN / ('boundary_%02d.json.gz' % i)).read_bytes() for i in range(11)]
    raw_e_gz = [(RUN / ('event_%02d.json.gz' % i)).read_bytes() for i in range(1, 11)]
    raw_b = [gzip.decompress(x) for x in raw_b_gz]
    raw_e = [gzip.decompress(x) for x in raw_e_gz]
    bdoc = [json.loads(x) for x in raw_b]; ev = [json.loads(x) for x in raw_e]
    bounds = []
    for doc in bdoc:
        w = doc['image']['world']; b = w['base']
        bounds.append({'rows': tuple(tuple(int(x) for x in r) for r in b['rows']),
                       'history': tuple(tuple(int(x) for x in r) for r in w['history']),
                       'tick': int(b['tick']), 'cursor': int(b['cursor']), 'credit': int(b['credit']),
                       'tape': tuple(int(x) for x in b['tape'])})
    assert uh.restore_uh2(raw_b[0]).digest() == START_DIGEST
    assert uh.restore_uh2(raw_b[10]).digest() == END_DIGEST
    boundary_world_digests = [uh.restore_uh2(x).digest() for x in raw_b]
    boundary_meta = [[i, bounds[i]['tick'], bounds[i]['cursor'], bounds[i]['credit'],
                      list(bounds[i]['tape'])] for i in range(11)]
    zero0_support_ledger = []
    # distinct structural identities and first/last participation
    identity_stages = {}
    identity_full_variants = {}
    stage_records = []
    control_p0 = []
    for s in range(10):
        G = bounds[s]['rows']; H = bounds[s]['history']; Y = bounds[s + 1]['rows']; Hn = bounds[s + 1]['history']
        offers, eligible, active, occ = pure_offer_eligible(G, H, s)
        ev_maps = ev[s]['committed_participating']
        committed_keys = [dskey(r) for r in ev_maps]
        for r in ev_maps:
            k = dskey(r)
            identity_stages.setdefault(k, []).append(s)
            identity_full_variants.setdefault(k, set()).add(json.dumps(r, sort_keys=True))
        # structural pure offer identity digests
        mat_changes = [[j, k, int(G[j][k]), int(Y[j][k])] for j in range(3) for k in range(9, 101) if int(G[j][k]) != int(Y[j][k])]
        ctrl_changes = [[j, k, int(G[j][k]), int(Y[j][k])] for j in range(3) for k in range(9) if int(G[j][k]) != int(Y[j][k])]
        p0s_before = [int(r[st.P0]) for r in G]; p0s_after = [int(r[st.P0]) for r in Y]
        # event committed control maps
        ctrl_maps = []
        for r in ev_maps:
            if r['actor'] == 0 and r['address'] in (0, 4):
                writes = [[list(k), int(v)] for k, v in r['writes']]
                if any(k == [0, 2] for k, _ in writes):
                    ctrl_maps.append({'actor': int(r['actor']), 'address': int(r['address']), 'kind': r['kind'],
                                      'word': [int(x) for x in r['word']], 'writes': writes})
        # exact ZERO0 control relation support ledger at this stage
        r0 = rel.derive(G, 0, 4, s, occ, active)
        zero0_word_writes_exact = bool(
            r0 is not None and r0.kind == 'ZERO0'
            and tuple(int(x) for x in r0.word) == (1, 0, 2, 2)
            and tuple((tuple(int(x) for x in k), int(v)) for k, v in r0.writes) == (((0, 2), 0),))
        # exact mechanism identity must include word and writes for support/activation chain
        zero0_valid = zero0_word_writes_exact
        zero0_eff = sorted(uh._effective_reads(r0)) if zero0_valid else []
        delta_keys_here = sorted(ub._delta_dict(H, G).keys())
        zero0_support = sorted(set(zero0_eff) & set(delta_keys_here)) if zero0_valid else []
        zero0_eligible_here = bool(zero0_valid and r0.writes and zero0_support)
        zero0_committed_here = bool(zero0_valid and any(
            int(r['actor']) == 0 and int(r['address']) == 4 and r['kind'] == 'ZERO0'
            and tuple(int(x) for x in r['word']) == tuple(int(x) for x in r0.word)
            and tuple((tuple(int(x) for x in k), int(v)) for k, v in r['writes'])
                == tuple((tuple(int(x) for x in k), int(v)) for k, v in r0.writes)
            for r in ev_maps))
        zero0_p0_change = bool(zero0_committed_here and int(G[0][st.P0]) != int(Y[0][st.P0]))
        # all derived offers at this stage vs ZERO0 support coordinates
        zero0_eff_set = set(zero0_eff)
        non_self_offers = [r for r in offers if not (int(r.actor) == 0 and int(r.address) == 4
                                                     and r.kind == 'ZERO0' and tuple(int(x) for x in r.word) == (1, 0, 2, 2))]
        offers_writing_eff = []
        offers_changing_eff = []
        non_self_writing_eff = []
        non_self_changing_eff = []
        for rr in offers:
            is_self = any(int(rr.actor) == int(x.actor) and int(rr.address) == int(x.address)
                           and rr.kind == x.kind and tuple(int(z) for z in rr.word) == tuple(int(z) for z in x.word)
                           for x in [r0] if x is not None)
            for wk, wv in rr.writes:
                c = (int(wk[0]), int(wk[1]))
                if c in zero0_eff_set:
                    row = [int(rr.actor), int(rr.address), rr.kind, list(c), int(wv), int(G[c[0]][c[1]])]
                    offers_writing_eff.append(row)
                    if not is_self:
                        non_self_writing_eff.append(row)
                    if int(G[c[0]][c[1]]) != int(wv):
                        offers_changing_eff.append(row)
                        if not is_self:
                            non_self_changing_eff.append(row)
        support_closure_offers = {
            'stage': s, 'all_derived_offers_count': len(offers),
            'self_zero0_offers_count': len(offers) - len(non_self_offers),
            'non_self_offers_count': len(non_self_offers),
            'offers_writing_zero0_eff_coords': offers_writing_eff,
            'offers_changing_zero0_eff_coords': offers_changing_eff,
            'non_self_offers_writing_zero0_eff_coords': non_self_writing_eff,
            'non_self_offers_changing_zero0_eff_coords': non_self_changing_eff,
        }
        zero0_support_ledger.append({
            'stage': s, 'tick': s, 'zero0_derived_exact': zero0_valid,
            'word': None if not zero0_valid else [int(x) for x in r0.word],
            'exact_word1022_writes_P0_0_ZERO0': zero0_word_writes_exact,
            'effective_read_keys': [[int(k[0]), int(k[1])] for k in zero0_eff],
            'delta_keys': [[int(k[0]), int(k[1])] for k in delta_keys_here],
            'support_keys_eff_intersect_delta': [[int(k[0]), int(k[1])] for k in zero0_support],
            'eligible_with_support': zero0_eligible_here,
            'committed': zero0_committed_here, 'actual_p0_control_change': zero0_p0_change,
            'support_closure_all_offers': support_closure_offers,
        })
        stage_records.append({
            'stage': s, 'tick': s, 'token': int(ev[s]['token']),
            'input_changes_count': len(ev[s].get('input_changes', [])),
            'age_releases': list(ev[s].get('age_releases', [])), 'gate': list(ev[s].get('gate', [])),
            'status': ev[s]['status'], 'committed_map_keys': [[k[0], k[1], k[2], list(k[3]),
                                                                [[list(wc), int(wv)] for wc, wv in k[4]]] for k in committed_keys],
            'offered_count_pure': len(offers), 'eligible_count_pure': len(eligible),
            'material_changes': mat_changes, 'control_changes': ctrl_changes,
            'p0_before': p0s_before, 'p0_after': p0s_after,
            'controlled_map_participants': ctrl_maps,
            'new_structural_identities_first_seen_here': sorted([k for k, lst in identity_stages.items() if lst[0] == s], key=repr),
            'boundary_rows_digest': hashlib.sha256(json.dumps(Y).encode()).hexdigest(),
            'boundary_history_digest': hashlib.sha256(json.dumps(Hn).encode()).hexdigest(),
        })
    zero0_eff_union = set()
    for x in zero0_support_ledger:
        for c in x['effective_read_keys']:
            zero0_eff_union.add(tuple(c))
    future_write_targets_by_stage = {}
    future_eff_intersections = {}
    for s in range(6, 10):
        targets = set()
        for r in ev[s]['committed_participating']:
            for k, v in r['writes']:
                targets.add((int(k[0]), int(k[1])))
        future_write_targets_by_stage[str(s)] = [list(c) for c in sorted(targets)]
        future_eff_intersections[str(s)] = [list(c) for c in sorted(targets & zero0_eff_union)]
    zero0_counts = {
        'derived_exact_stages': [x['stage'] for x in zero0_support_ledger if x['zero0_derived_exact']],
        'eligible_support_stages': [x['stage'] for x in zero0_support_ledger if x['eligible_with_support']],
        'committed_stages': [x['stage'] for x in zero0_support_ledger if x['committed']],
        'actual_control_change_stages': [x['stage'] for x in zero0_support_ledger if x['actual_p0_control_change']],
        'second_initial_commit_same_control_stage5': [
            x['stage'] for x in zero0_support_ledger
            if x['stage'] == 5 and x['committed'] and not x['actual_p0_control_change']],
        'all_later_commits_after_first': [
            x['stage'] for x in zero0_support_ledger
            if x['committed'] and x['stage'] > min([y['stage'] for y in zero0_support_ledger if y['committed']] or [99])],
        'post_stage5_effective_reactivation_stages_descriptive_window': [
            x['stage'] for x in zero0_support_ledger if x['stage'] > 5 and (x['eligible_with_support'] or x['committed'])],
        'later_effective_reactivation_count_after_stage5_descriptive_window': len([
            x['stage'] for x in zero0_support_ledger if x['stage'] > 5 and (x['eligible_with_support'] or x['committed'])]),
        'effective_read_key_union': [list(c) for c in sorted(zero0_eff_union)],
        'future_committed_write_targets_intersect_zero0_eff_after_stage5': future_eff_intersections,
    }
    zero0_eff_by_stage = {x['stage']: set(tuple(c) for c in x['effective_read_keys']) for x in zero0_support_ledger}
    for x in zero0_support_ledger:
        ss = x['stage']
        if ss == 0:
            x['non_self_prior_stage_realized_writes_into_zero0_eff'] = []
            continue
        Gprev = bounds[ss - 1]['rows']; Yprev = bounds[ss]['rows']
        sources = []
        for rr in ev[ss - 1]['committed_participating']:
            is_self_prev = (int(rr['actor']) == 0 and int(rr['address']) == 4 and rr['kind'] == 'ZERO0'
                            and tuple(int(z) for z in rr['word']) == (1, 0, 2, 2)
                            and tuple((tuple(int(z) for z in k), int(v)) for k, v in rr['writes']) == (((0, 2), 0),))
            if is_self_prev:
                continue
            for wk, wv in rr['writes']:
                c = (int(wk[0]), int(wk[1]))
                if (c in zero0_eff_by_stage[ss] and int(Yprev[c[0]][c[1]]) == int(wv)
                        and int(Gprev[c[0]][c[1]]) != int(wv)):
                    sources.append({'stage': ss - 1, 'producer': [int(rr['actor']), int(rr['address']), rr['kind'],
                                                                 list(rr['word']), [[list(k), int(v)] for k, v in rr['writes']]],
                                    'coord': list(c), 'pre': int(Gprev[c[0]][c[1]]), 'value': int(wv)})
        x['non_self_prior_stage_realized_writes_into_zero0_eff'] = sources
    for x in zero0_support_ledger:
        pass
    zero0_counts['post_stage5_non_self_endogenous_support_producer_active_stages'] = [
        x['stage'] for x in zero0_support_ledger
        if x['stage'] > 5 and x['eligible_with_support'] and x['non_self_prior_stage_realized_writes_into_zero0_eff']]
    offers6_9 = [x['support_closure_all_offers'] for x in zero0_support_ledger if x['stage'] >= 6]
    support_closure_summary = {
        'stages': [x['stage'] for x in offers6_9],
        'all_derived_offers_counts': [x['all_derived_offers_count'] for x in offers6_9],
        'all_derived_offers_total': sum(x['all_derived_offers_count'] for x in offers6_9),
        'self_zero0_offers_total': sum(x['self_zero0_offers_count'] for x in offers6_9),
        'non_self_offers_total': sum(x['non_self_offers_count'] for x in offers6_9),
        'offers_writing_zero0_eff_coords_total': sum(len(x['offers_writing_zero0_eff_coords']) for x in offers6_9),
        'offers_changing_zero0_eff_coords_total': sum(len(x['offers_changing_zero0_eff_coords']) for x in offers6_9),
        'non_self_offers_writing_zero0_eff_coords_total': sum(len(x['non_self_offers_writing_zero0_eff_coords']) for x in offers6_9),
        'non_self_offers_changing_zero0_eff_coords_total': sum(len(x['non_self_offers_changing_zero0_eff_coords']) for x in offers6_9),
        'scope': 'all real derived offers at archived stages6-9; finite preimages only',
    }
    p0_precondition = {
        'zero0_writes_target_P0_value_fixed_0': True,
        'legal_P0_domain': [0, 91],
        'legal_P0_value_count': 92,
        'conditioned_on_exact_ZERO0_legal_commit_and_its_write_realized': True,
        'actual_P0_change_iff_pre_P0_nonzero_under_that_premise': True,
        'nonzero_pre_count_that_can_change_to_0': 91,
        'pre_zero_count_that_cannot_change': 1,
        'observed_post_stage5_actual_P0_value': int(bounds[6]['rows'][0][st.P0]),
        'observed_post_stage5_self_output_precondition_met': int(bounds[6]['rows'][0][st.P0]) != 0,
        'scope': 'direct frozen ZERO0 writes P0=0; current P0=0 blocks new actual control change even if reactivated; requires independent endogenous non-self mechanism to restore nonzero P0 first; does not make P0 universal requirement for other organizations',
    }
    first_seen = {repr(k): {'key': [k[0], k[1], k[2], list(k[3]), [[list(wc), int(wv)] for wc, wv in k[4]]],
                            'stages': identity_stages[k], 'full_read_variants_count': len(identity_full_variants[k])}
                  for k in sorted(identity_stages, key=lambda z: (identity_stages[z][0], repr(z)))}
    # complete rows+history equality pairs (controls included in rows)
    rows_hist_equal_pairs = []
    for a in range(11):
        for b in range(a + 1, 11):
            if bounds[a]['rows'] == bounds[b]['rows'] and bounds[a]['history'] == bounds[b]['history']:
                rows_hist_equal_pairs.append([a, b])
    new_after = {}
    for threshold in (4, 5):
        new_after[str(threshold)] = sorted([k for k, stg in identity_stages.items() if stg[0] > threshold], key=repr)
    # control mechanism identity ZERO0 and successor identities
    zero0_keys = [k for k in identity_stages if k[2] == 'ZERO0']
    successor_new = [k for k, stg in identity_stages.items() if stg[0] == 5]
    post_stage5_new = [k for k, stg in identity_stages.items() if stg[0] > 5]
    # next-control-successor criteria applied to complete effective state
    rows_hist_period2 = all([a, b] in rows_hist_equal_pairs for a, b in ([6, 8], [7, 9], [8, 10]))
    complete_world_equal_pairs = [[a, b] for a in range(11) for b in range(a + 1, 11)
                                  if boundary_world_digests[a] == boundary_world_digests[b]]
    complete_world_equal_pairs_post_stage5 = [[a, b] for a, b in complete_world_equal_pairs if a >= 6 and b >= 6]
    constraints = {
        'NCS1_is_finite_candidate_constraint_not_universal_sufficient_theorem': True,
        'target_control_mechanism_formed_from_history_product': any(k[2] == 'ZERO0' for k in zero0_keys),
        'control_mechanism_persists_beyond_single_step': any(len(identity_stages[k]) >= 2 for k in zero0_keys),
        'new_submitted_proposal_identity_including_writes_after_control_stage4': len(successor_new) > 0,
        'new_operator_expression_identity_after_control_stage4_proven': False,
        'new_submitted_proposal_identity_including_writes_after_stage5': len(post_stage5_new) > 0,
        'new_expression_function_after_stage5_proven': False,
        'rows_history_period2_pairs_after_stage5_computed': rows_hist_period2,
        'complete_checkpoint_world_equal_pairs_computed': complete_world_equal_pairs,
        'complete_checkpoint_world_equal_pairs_post_stage5': complete_world_equal_pairs_post_stage5,
        'complete_state_repeat_observed_post_stage5_descriptive': bool(complete_world_equal_pairs_post_stage5),
        'complete_future_state_period_after_stage5_proved': False,
        'observed_window_satisfies_new_control_sustained_distinct_successor': bool(
            successor_new and post_stage5_new and not rows_hist_period2),
        'zero0_later_effective_reactivation_stages_descriptive_window': zero0_counts['post_stage5_effective_reactivation_stages_descriptive_window'],
        'zero0_exact_word1022_writes_P0_0_derived_stages': [x['stage'] for x in zero0_support_ledger if x['exact_word1022_writes_P0_0_ZERO0']],
        'zero0_future_self_reactivation_observed_descriptive_window': bool(zero0_counts['post_stage5_effective_reactivation_stages_descriptive_window']),
        'zero0_non_self_endogenous_reactivation_observed': bool(zero0_counts['post_stage5_non_self_endogenous_support_producer_active_stages']),
    }
    expression_keys = {}
    locus_kind_keys = {}
    for sstage, evv in enumerate(ev):
        for r in evv['committed_participating']:
            ek = (int(r['actor']), int(r['address']), r['kind'], tuple(int(x) for x in r['word']))
            lk = (int(r['actor']), int(r['address']), r['kind'])
            expression_keys.setdefault(ek, []).append(sstage)
            locus_kind_keys.setdefault(lk, []).append(sstage)
    boundary_remaining = [len(bounds[i]['tape']) - int(bounds[i]['cursor']) for i in range(11)]
    pair_diff_meta = {}
    for a, b in rows_hist_equal_pairs:
        pair_diff_meta[f'{a}-{b}'] = {
            'ticks': [bounds[a]['tick'], bounds[b]['tick']],
            'cursors': [bounds[a]['cursor'], bounds[b]['cursor']],
            'credits': [bounds[a]['credit'], bounds[b]['credit']],
            'remaining_tape': [boundary_remaining[a], boundary_remaining[b]],
            'world_digests': [boundary_world_digests[a], boundary_world_digests[b]],
            'complete_world_equal': boundary_world_digests[a] == boundary_world_digests[b],
        }
    result = {
        'schema': 'u1r-uh2-jcc1b-native10-complete-effective-state-control-v2-aud1015-1018',
        'expression_identity_count_actor_address_kind_word': len(expression_keys),
        'expression_identity_first_stages': {
            repr(k): min(v) for k, v in sorted(expression_keys.items(), key=lambda kv: (min(kv[1]), repr(kv[0])))},
        'locus_kind_identity_count': len(locus_kind_keys),
        'submitted_proposal_identity_count_including_writes': len(first_seen),
        'boundary_remaining_tape': boundary_remaining,
        'rows_hist_equal_pair_complete_difference_details': pair_diff_meta,
        'status': 'ZERO_NATIVE_TRANSITION_ANALYSIS_ARCHIVED_ORIGINALS',
        'audit_ref': 'AUD-1011-1014',
        'source_boundary_decompressed_sha256_NOT_gzip_container': [hashlib.sha256(x).hexdigest() for x in raw_b],
        'source_event_decompressed_sha256_NOT_gzip_container': [hashlib.sha256(x).hexdigest() for x in raw_e],
        'source_boundary_gzip_container_sha256': [hashlib.sha256(x).hexdigest() for x in raw_b_gz],
        'source_event_gzip_container_sha256': [hashlib.sha256(x).hexdigest() for x in raw_e_gz],
        'hash_scope_correction': 'previous labels said gzip_sha256 but hashed decompressed original bytes; both now distinguished',
        'start_digest': START_DIGEST, 'end_digest': END_DIGEST,
        'stage_effective_states': stage_records,
        'structural_identity_repertoire': first_seen,
        'structural_identity_count': len(first_seen),
        'new_structural_identities_after_stage4': [[k[0], k[1], k[2], list(k[3]), [[list(wc), int(wv)] for wc, wv in k[4]]] for k in new_after['4']],
        'new_structural_identities_after_stage5': [[k[0], k[1], k[2], list(k[3]), [[list(wc), int(wv)] for wc, wv in k[4]]] for k in new_after['5']],
        'zero0_control_identities': [[k[0], k[1], k[2], list(k[3]), [[list(wc), int(wv)] for wc, wv in k[4]]] for k in zero0_keys],
        'complete_rows_history_equal_boundary_pairs': rows_hist_equal_pairs,
        'NCS1_constraint_evaluation': constraints,
        'complete_boundary_world_digests': boundary_world_digests,
        'boundary_tick_cursor_credit_tape': boundary_meta,
        'zero0_control_support_ledger': zero0_support_ledger,
        'zero0_activation_counts': zero0_counts,
        'zero0_support_closure_offers_stages6_9': support_closure_summary,
        'P0_productive_output_precondition': p0_precondition,
        'summary': {
            'structural_identity_count_including_writes': len(first_seen),
            'expression_identity_count_actor_address_kind_word': len(expression_keys),
            'locus_kind_identity_count': len(locus_kind_keys),
            'rows_hist_equal_pairs_complete_world_all_different': all(
                boundary_world_digests[a] != boundary_world_digests[b] for a, b in rows_hist_equal_pairs),
            'boundary10_eof_cursor_equals_tape_len': bool(bounds[10]['cursor'] == len(bounds[10]['tape'])),
            'complete_pair_difference_details': pair_diff_meta,
            'zero0_identity_count': len(zero0_keys),
            'successor_identity_formed_at_stage5_count': len(successor_new),
            'new_identity_count_after_stage5': len(post_stage5_new),
            'rows_hist_period2_pairs_boundary': [p for p in rows_hist_equal_pairs if p[1] - p[0] == 2],
            'control_path_p0_sequence_boundaries': [[b['tick'], [int(r[st.P0]) for r in b['rows']]] for b in bounds],
            'observed_new_control_sustained_distinct_successor': constraints['observed_window_satisfies_new_control_sustained_distinct_successor'],
            'zero0_counts': zero0_counts,
            'support_closure_summary': support_closure_summary,
            'P0_productive_output_precondition': p0_precondition,
            'complete_checkpoint_world_digests_distinct_count': len(set(boundary_world_digests)),
            'complete_world_equal_pairs': complete_world_equal_pairs,
            'complete_future_state_periodicity_not_proved': len(complete_world_equal_pairs) == 0,
            'negative_reason': ('control mechanism ZERO0 is exact derived six stages but eligible/committed only stages4/5, actual control change only stage4; '
                                'after stage5 no new structural identity or future committed write intersects its effective-read keys; '
                                'stage5 WRITE9=2 repeats with old producers in local rows+history period-2 (pairs boundary 6,8;7,9;8,10) while all 11 complete checkpoint world digests differ; '
                                'no later effective reactivation or sustained distinct successor mechanism in this archived window; not NCS1 universal proof'),
        },
        'native_step_calls': len(forbidden),
        'scope': 'pure frozen-relation projection and complete-state equality on archived originals; controls included; no new native run/budget/admission; initial externally constructed; finite period2 not invalidated as old capability but not Stage9 accumulation',
    }
    OUT.write_text(json.dumps(result, sort_keys=True, indent=1) + '\n')
    print(json.dumps({'forbidden_calls': len(forbidden), 'identity_count': len(first_seen),
                      'zero0': [[k[2], identity_stages[k]] for k in zero0_keys],
                      'successor_stage5': [repr(k) for k in successor_new],
                      'post5_new': [repr(k) for k in post_stage5_new],
                      'rows_hist_pairs': rows_hist_equal_pairs,
                      'observed_new_control_sustained': constraints['observed_window_satisfies_new_control_sustained_distinct_successor'],
                      'zero0_counts': zero0_counts, 'complete_world_distinct': len(set(boundary_world_digests)),
                      'p0_seq': result['summary']['control_path_p0_sequence_boundaries']}, sort_keys=True))

if __name__ == '__main__':
    sys.setprofile(guard)
    try: main()
    finally: sys.setprofile(None)
