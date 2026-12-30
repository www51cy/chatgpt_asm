#!/usr/bin/env python3
"""R9 B/C functional-causal target validation for the 6 new child fills and
7 previously-filled child value disagreements (zero-native fixed fixtures).

Uses strict full-state model c_uh2_mcl1_r9_core; traces writers, supply reads,
actual-GET consumers, execution behavior and paired cell interventions over a
fixed 6-step horizon from the 15 certified paired fixture starts. Does not
claim natural history or beyond-horizon functionality.
"""
import argparse, collections, gzip, hashlib, json, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE))
import c_uh2_mcl1_r9_core as C

D_R8VAL_GZ_SHA = '8f82312d0c239e33782ef2301e5f036bc0f835347c5fb7558c54e211ca458647'
D_R8VAL_RAW_SHA = 'e49d48c02a9949e3a8ccba85b223dae27e6e4ddd092a785898fc9a835321d4bc'
HORIZON = 6
FIXTURE_STEPS = [692, 905, 1089, 1294, 2548, 5448, 6392, 6599,
                 11499, 15225, 24402, 28309, 36089, 36592, 37016]
METRIC_KEYS = ['accepted', 'accepted_child_rel', 'accepted_material_write_pairs',
               'material_cells_changed', 'child_material_cells_changed',
               'filled_cells', 'actual_get_material_keys']


def sha(b):
    return hashlib.sha256(b).hexdigest()


def rel_id(r):
    return [int(r.actor), int(r.address)]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--d-r8val', type=Path, default=HERE / 'd_uh2_mcl1_r8_validation_result.json.gz')
    ap.add_argument('--archive', type=Path, default=C.ARCHIVE_DEFAULT)
    ap.add_argument('--out', type=Path, required=True)
    args = ap.parse_args()
    C.install_guard()
    if sha(args.d_r8val.read_bytes()) != D_R8VAL_GZ_SHA:
        raise RuntimeError('D R8 validation gz SHA mismatch')
    raw_d = gzip.decompress(args.d_r8val.read_bytes())
    if sha(raw_d) != D_R8VAL_RAW_SHA:
        raise RuntimeError('D R8 validation raw SHA mismatch')
    DR = json.loads(raw_d)

    # Fixed target set from D's published endpoint analysis (6 new fills + 7 disagreements).
    new_fills = []
    disagreements = []
    for p in DR['pairs']:
        fixture = int(p['fixture'])
        for key in p.get('endpoint_new_child_fills', []):
            new_fills.append((fixture, 1, int(key), 'new_fill'))
        for field, fr, ca in p.get('endpoint_frozen_child_value_disagreements', []):
            disagreements.append((fixture, 1, int(field), 'replaced', int(fr), int(ca)))
    if len(new_fills) != 6 or len(disagreements) != 7:
        raise RuntimeError('target extraction count mismatch')
    targets = []
    for t, slot, field, kind in new_fills:
        targets.append({'fixture_step': t, 'key': [slot, field], 'kind': kind})
    for t, slot, field, kind, fr, ca in disagreements:
        targets.append({'fixture_step': t, 'key': [slot, field], 'kind': kind,
                        'expected_frozen_value': fr, 'expected_candidate_value': ca})

    # Build certified branch starts and run fixed horizon.
    branch_data = {}
    for fixture in sorted({x['fixture_step'] for x in targets}):
        e = C.load_event(fixture, args.archive)
        fs = C.state_from_event_post(e)
        cs, ccharged, ccomp = C.candidate_post_state_from_event(e)
        states = {'F': [fs], 'C': [cs]}
        infos = {'F': [], 'C': []}
        for step in range(1, HORIZON + 1):
            for b, rule in (('F', 'frozen'), ('C', 'mcl1_optimized')):
                ns, info = C.model_step(states[b][-1], rule)
                if info['status'] != 'COMMIT':
                    raise RuntimeError('noncommit in functional fixture')
                states[b].append(ns)
                infos[b].append(info)
        # Verify D endpoint at step 3 target values
        branch_data[fixture] = {'event': e, 'start_f': fs, 'start_c': cs,
                                'start_charged': ccharged, 'start_comp': ccomp,
                                'states': states, 'infos': infos}
        # frozen branch must reproduce archived event t+1..t+6 where available
        for step in range(1, HORIZON + 1):
            arch = C.state_from_event_post(C.load_event(fixture + step, args.archive))
            if states['F'][step] != arch:
                raise RuntimeError('frozen functional branch archive mismatch %d+%d' % (fixture, step))

    def value_at(branch, fixture, step, slot, field):
        return branch_data[fixture]['states'][branch][step]['rows'][slot][field]

    def writer_events_for(branch, fixture, slot, field, step, info):
        key = (slot, field)
        out = []
        for r in info['accepted_obj']:
            for k, v in r.writes:
                if tuple(k) == key:
                    # actual consumed GET keys for writer; supply sources = actual GET reads whose pre-value == written value
                    getset = info['gets'].get(r, set())
                    declared = {tuple(kk): vv for kk, vv in r.reads}
                    supply = [[list(kk), vv] for kk, vv in declared.items()
                              if kk in getset and vv == v]
                    out.append({
                        'relation': rel_id(r), 'kind': r.kind, 'written_value': int(v),
                        'pre_value': int(info['X'][slot][field]),
                        'post_value': int(info['rows_out'][slot][field]),
                        'realized_equal_written': int(info['rows_out'][slot][field]) == int(v),
                        'declared_read_count': len(r.reads),
                        'actual_get_count': len(getset),
                        'supply_sources_equal_value': supply,
                    })
        return out

    def consumer_events_for(branch, fixture, slot, field, step, info, states):
        key = (slot, field)
        out = []
        # last accepted write step < step that targeted key in this branch
        last_write = 0
        for prev in range(1, step):
            inf = branch_data[fixture]['infos'][branch][prev - 1]
            if any(tuple(k) == key for r in inf['accepted_obj'] for k, v in r.writes):
                last_write = prev
        accepted_set = set(info['accepted_obj'])
        eligible_set = set(info['eligible_obj'])
        for r, gets in info['gets'].items():
            if key in gets:
                out.append({
                    'relation': rel_id(r), 'kind': r.kind,
                    'accepted': r in accepted_set, 'eligible': r in eligible_set,
                    'reads_value': int(info['X'][slot][field]),
                    'value_origin_step': last_write,
                    'writes_target_key': any(tuple(k) == key for k, v in r.writes),
                    'writes': [[[int(k[0]), int(k[1])], int(v)] for k, v in r.writes],
                })
        return out

    def metrics_remainder(branch, fixture, start_step):
        agg = collections.Counter()
        acc_seq = []
        offered_seq = []
        for step in range(start_step, HORIZON + 1):
            inf = branch_data[fixture]['infos'][branch][step - 1]
            acc_seq.append(inf['metrics']['accepted'])
            offered_seq.append(inf['offered_count'])
            for mk in METRIC_KEYS:
                agg[mk] += inf['metrics'][mk]
            agg['eligible_count'] += inf['eligible_count']
            agg['offered_count'] += inf['offered_count']
            agg['cleared_count'] += len(inf['cleared'])
        return dict(agg), acc_seq, offered_seq

    def metrics_excluding_target(inf, target_key):
        key = tuple(target_key)
        changed = C.diff(inf['X'], inf['rows_out'])
        mat = [x for x in changed if C.st.M <= x[1] < C.st.BORN and (x[0], x[1]) != key]
        child = [x for x in changed if x[0] == 1 and C.st.M <= x[1] < C.st.BORN and (x[0], x[1]) != key]
        filled = [x for x in mat if x[2] == 3 and x[3] in (0, 1, 2)]
        return {
            'accepted': inf['metrics']['accepted'],
            'accepted_child_rel': inf['metrics']['accepted_child_rel'],
            'accepted_material_write_pairs': inf['metrics']['accepted_material_write_pairs'],
            'material_cells_changed': len(mat),
            'child_material_cells_changed': len(child),
            'filled_cells': len(filled),
            'actual_get_material_keys': inf['metrics']['actual_get_material_keys'],
        }

    def rel_signature(r):
        return (int(r.actor), int(r.address), r.kind,
                tuple((tuple(k), int(v)) for k, v in r.reads),
                tuple((tuple(k), int(v)) for k, v in r.writes))

    def metrics_remainder_intervened(branch, fixture, start_step, target_key, states_infos):
        agg = collections.Counter()
        acc_sigs = []
        offered_sigs = []
        for step in range(start_step, HORIZON + 1):
            inf = states_infos[step - start_step - 1]
            agg.update(metrics_excluding_target(inf, target_key))
            acc_sigs.append(tuple(sorted(rel_signature(r) for r in inf['accepted_obj'])))
            offered_sigs.append(tuple(sorted(rel_signature(r) for r in inf['offered_obj'])))
            agg['eligible_count'] += inf['eligible_count']
            agg['offered_count'] += inf['offered_count']
            agg['cleared_count'] += len(inf['cleared'])
        return dict(agg), acc_sigs, offered_sigs

    def baseline_remainder_signatures(branch, fixture, start_step):
        acc_sigs = []
        offered_sigs = []
        for step in range(start_step, HORIZON + 1):
            inf = branch_data[fixture]['infos'][branch][step - 1]
            acc_sigs.append(tuple(sorted(rel_signature(r) for r in inf['accepted_obj'])))
            offered_sigs.append(tuple(sorted(rel_signature(r) for r in inf['offered_obj'])))
        return acc_sigs, offered_sigs

    target_results = []
    for target in targets:
        fixture = target['fixture_step']
        slot, field = target['key']
        kind = target['kind']
        bd = branch_data[fixture]
        timeline = []
        for step in range(1, HORIZON + 1):
            timeline.append({
                'step': fixture + step,
                'frozen_value': value_at('F', fixture, step, slot, field),
                'candidate_value': value_at('C', fixture, step, slot, field),
                'frozen_pre_value': bd['infos']['F'][step - 1]['X'][slot][field],
                'candidate_pre_value': bd['infos']['C'][step - 1]['X'][slot][field],
            })
        writers = {'F': [], 'C': []}
        consumers = {'F': [], 'C': []}
        for b in ('F', 'C'):
            for step in range(1, HORIZON + 1):
                inf = bd['infos'][b][step - 1]
                ws = writer_events_for(b, fixture, slot, field, step, inf)
                cs = consumer_events_for(b, fixture, slot, field, step, inf, bd['states'][b])
                for w in ws:
                    w['step'] = fixture + step
                    writers[b].append(w)
                for c in cs:
                    c['step'] = fixture + step
                    consumers[b].append(c)
        # First divergence post-state step
        div_step = None
        for step in range(1, HORIZON + 1):
            if value_at('F', fixture, step, slot, field) != value_at('C', fixture, step, slot, field):
                div_step = step
                break
        interventions = []
        if div_step is not None:
            fval = value_at('F', fixture, div_step, slot, field)
            cval = value_at('C', fixture, div_step, slot, field)
            for branch, alt in (('C', fval), ('F', cval)):
                st0 = bd['states'][branch][div_step]
                if st0['rows'][1][field] == alt:
                    continue
                rows = [list(r) for r in st0['rows']]
                rows[1][field] = alt
                newstate = dict(st0, rows=tuple(tuple(r) for r in rows))
                legal = C.is_legal_state(newstate)
                rec = {'branch': branch, 'intervention_step': fixture + div_step,
                       'from_value': int(st0['rows'][1][field]), 'to_value': int(alt),
                       'legal_state': legal}
                if legal:
                    cur = newstate
                    acc_seq = []
                    offered_seq = []
                    inf_remainder = []
                    ok = True
                    err = None
                    try:
                        for k in range(div_step + 1, HORIZON + 1):
                            cur, inf = C.model_step(cur, 'frozen' if branch == 'F' else 'mcl1_optimized')
                            if inf['status'] != 'COMMIT':
                                ok = False
                                break
                            inf_remainder.append(inf)
                            acc_seq.append(inf['metrics']['accepted'])
                            offered_seq.append(inf['offered_count'])
                    except Exception as ex:
                        ok = False
                        err = type(ex).__name__ + ':' + str(ex)
                    rec['continuation_ok'] = ok
                    rec['error'] = err
                    if ok:
                        base_metrics, base_acc_seq, base_offered_seq = metrics_remainder(branch, fixture, div_step + 1)
                        base_acc_sigs, base_off_sigs = baseline_remainder_signatures(branch, fixture, div_step + 1)
                        prod_ex, acc_sigs, off_sigs = metrics_remainder_intervened(branch, fixture, div_step + 1, (slot, field), inf_remainder)
                        final_base = bd['states'][branch][HORIZON]
                        rowdiff = C.diff(final_base['rows'], cur['rows'])
                        hdiff = C.diff(final_base['history'], cur['history'])
                        rowdiff_non_target = [x for x in rowdiff if x[:2] != [1, field]]
                        hdiff_non_target = [x for x in hdiff if x[:2] != [1, field]]
                        rec['final_row_diff_total'] = len(rowdiff)
                        rec['final_row_diff_non_target'] = len(rowdiff_non_target)
                        rec['final_history_diff_total'] = len(hdiff)
                        rec['final_history_diff_non_target'] = len(hdiff_non_target)
                        rec['accepted_seq_baseline'] = base_acc_seq
                        rec['accepted_seq_intervened'] = acc_seq
                        rec['accepted_seq_changed'] = acc_seq != base_acc_seq
                        rec['offered_seq_baseline'] = base_offered_seq
                        rec['offered_seq_intervened'] = offered_seq
                        rec['offered_seq_changed'] = offered_seq != base_offered_seq
                        rec['offered_relation_signatures_changed'] = off_sigs != base_off_sigs
                        rec['accepted_relation_signatures_changed'] = acc_sigs != base_acc_sigs
                        rec['production_metric_deltas_intervened_minus_baseline'] = {
                            mk: int(prod_ex[mk]) - int(base_metrics[mk]) for mk in METRIC_KEYS
                        }
                        rec['eligible_count_delta'] = int(prod_ex.get('eligible_count', 0)) - int(base_metrics.get('eligible_count', 0))
                        rec['cleared_count_delta'] = int(prod_ex.get('cleared_count', 0)) - int(base_metrics.get('cleared_count', 0))
                        # Detailed per-step continuation comparison for causal audit.
                        step_diffs = []
                        any_detail = any_non_target_row = any_non_target_h = False
                        any_metric = any_offered_seq = any_accepted_seq = False
                        any_actor_set = any_offered_sig = any_accepted_sig = False
                        for idx_step, step_no in enumerate(range(div_step + 1, HORIZON + 1)):
                            bi = bd['infos'][branch][step_no - 1]
                            ii = inf_remainder[idx_step]
                            rd = [x for x in C.diff(bi['rows_out'], ii['rows_out']) if x[:2] != [1, field]]
                            hd = [x for x in C.diff(bi['history_out'], ii['history_out']) if x[:2] != [1, field]]
                            b_off_ids = set((r.actor, r.address) for r in bi['offered_obj'])
                            i_off_ids = set((r.actor, r.address) for r in ii['offered_obj'])
                            b_acc_ids = set((r.actor, r.address) for r in bi['accepted_obj'])
                            i_acc_ids = set((r.actor, r.address) for r in ii['accepted_obj'])
                            b_off_sig = set(rel_signature(r) for r in bi['offered_obj'])
                            i_off_sig = set(rel_signature(r) for r in ii['offered_obj'])
                            b_acc_sig = set(rel_signature(r) for r in bi['accepted_obj'])
                            i_acc_sig = set(rel_signature(r) for r in ii['accepted_obj'])
                            sm = {mk: metrics_excluding_target(ii, (slot, field))[mk] - metrics_excluding_target(bi, (slot, field))[mk]
                                  for mk in METRIC_KEYS}
                            b_off_map = {(r.actor, r.address): rel_signature(r) for r in bi['offered_obj']}
                            i_off_map = {(r.actor, r.address): rel_signature(r) for r in ii['offered_obj']}
                            b_acc_map = {(r.actor, r.address): rel_signature(r) for r in bi['accepted_obj']}
                            i_acc_map = {(r.actor, r.address): rel_signature(r) for r in ii['accepted_obj']}
                            off_detail_ids = [list(k) for k in sorted(set(b_off_map) | set(i_off_map)) if b_off_map.get(k) != i_off_map.get(k)]
                            acc_detail_ids = [list(k) for k in sorted(set(b_acc_map) | set(i_acc_map)) if b_acc_map.get(k) != i_acc_map.get(k)]
                            sd = {
                                'step': fixture + step_no,
                                'row_diff_non_target': rd,
                                'history_diff_non_target': hd,
                                'offered_count_delta': ii['offered_count'] - bi['offered_count'],
                                'eligible_count_delta': ii['eligible_count'] - bi['eligible_count'],
                                'accepted_count_delta': ii['metrics']['accepted'] - bi['metrics']['accepted'],
                                'offered_actor_address_added': [list(k) for k in sorted(i_off_ids - b_off_ids)],
                                'offered_actor_address_removed': [list(k) for k in sorted(b_off_ids - i_off_ids)],
                                'accepted_actor_address_added': [list(k) for k in sorted(i_acc_ids - b_acc_ids)],
                                'accepted_actor_address_removed': [list(k) for k in sorted(b_acc_ids - i_acc_ids)],
                                'offered_actor_address_set_changed': b_off_ids != i_off_ids,
                                'accepted_actor_address_set_changed': b_acc_ids != i_acc_ids,
                                'offered_relation_detail_changed': b_off_sig != i_off_sig,
                                'accepted_relation_detail_changed': b_acc_sig != i_acc_sig,
                                'offered_detail_changed_ids': off_detail_ids,
                                'accepted_detail_changed_ids': acc_detail_ids,
                                'production_metric_deltas_excl_target': sm,
                                'cleared_count_delta': len(ii['cleared']) - len(bi['cleared']),
                            }
                            step_diffs.append(sd)
                            any_non_target_row |= bool(rd)
                            any_non_target_h |= bool(hd)
                            any_metric |= any(v != 0 for v in sm.values())
                            any_offered_seq |= bool(sd['offered_count_delta'])
                            any_accepted_seq |= bool(sd['accepted_count_delta'])
                            any_actor_set |= sd['offered_actor_address_set_changed'] or sd['accepted_actor_address_set_changed']
                            any_offered_sig |= sd['offered_relation_detail_changed']
                            any_accepted_sig |= sd['accepted_relation_detail_changed']
                            any_detail |= (any_actor_set or any_offered_sig or any_accepted_sig)
                        rec['remaining_step_diffs'] = step_diffs
                        rec['effect_flags'] = {
                            'non_target_row_diff': any_non_target_row,
                            'non_target_history_diff': any_non_target_h,
                            'production_metric_delta_excl_target': any_metric,
                            'offered_count_diff': any_offered_seq,
                            'accepted_count_diff': any_accepted_seq,
                            'offered_or_accepted_actor_address_set_changed': any_actor_set,
                            'offered_or_accepted_relation_detail_changed': any_detail,
                        }
                        rec['has_causal_successor_effect'] = any(rec['effect_flags'].values())
                interventions.append(rec)
        # Post-write actual-GET consumers (origin step > 0 means value came from a prior accepted write in horizon)
        post_write = {'F': [], 'C': []}
        for b in ('F', 'C'):
            for c in consumers[b]:
                if c['value_origin_step'] > 0:
                    post_write[b].append(c)
        def intervention_prod_effect(x):
            f = x.get('effect_flags', {})
            return bool(f.get('non_target_row_diff') or f.get('non_target_history_diff') or
                        f.get('offered_count_diff') or f.get('accepted_count_diff') or
                        f.get('offered_or_accepted_actor_address_set_changed') or
                        f.get('production_metric_delta_excl_target'))
        def intervention_detail_effect(x):
            f = x.get('effect_flags', {})
            return bool(f.get('offered_or_accepted_relation_detail_changed'))
        prod_effect = any(intervention_prod_effect(x) for x in interventions)
        detail_only = any(intervention_detail_effect(x) for x in interventions) and not prod_effect
        if prod_effect:
            classification = 'execution_or_production_effect_detected_in_fixed_horizon'
        elif detail_only:
            classification = 'relation_detail_read_effect_no_production_change_in_horizon'
        elif post_write['F'] or post_write['C']:
            classification = 'consumed_after_prior_write_no_intervention_effect_in_horizon'
        else:
            classification = 'no_observed_consumption_of_post_write_value_in_horizon'
        # classify exact endpoint category
        ep3f = value_at('F', fixture, 3, slot, field)
        ep3c = value_at('C', fixture, 3, slot, field)
        if kind == 'new_fill':
            if not (ep3f == 3 and ep3c != 3):
                raise RuntimeError('D new_fill endpoint mismatch %d %d' % (fixture, field))
        else:
            if not (ep3f == target['expected_frozen_value'] and ep3c == target['expected_candidate_value']):
                raise RuntimeError('D disagreement endpoint mismatch %d %d' % (fixture, field))
        target_results.append({
            'fixture_step': fixture,
            'key': [slot, field],
            'kind': kind,
            'material_index': field - C.st.M,
            'endpoint_step3_values': {'frozen': value_at('F', fixture, 3, slot, field),
                                      'candidate': value_at('C', fixture, 3, slot, field)},
            'endpoint_step6_values': {'frozen': value_at('F', fixture, HORIZON, slot, field),
                                      'candidate': value_at('C', fixture, HORIZON, slot, field)},
            'timeline': timeline,
            'writers': writers,
            'consumers': consumers,
            'post_prior_write_consumers': post_write,
            'first_divergence_step': fixture + div_step if div_step else None,
            'interventions': interventions,
            'classification': classification,
            'frozen_consumer_count': len(consumers['F']),
            'candidate_consumer_count': len(consumers['C']),
            'frozen_accepted_writer_count': len(writers['F']),
            'candidate_accepted_writer_count': len(writers['C']),
        })

    summary = collections.Counter()
    for tr in target_results:
        summary[tr['classification']] += 1
        if tr['post_prior_write_consumers']['F']:
            summary['targets_with_frozen_post_prior_write_consumer'] += 1
        if tr['post_prior_write_consumers']['C']:
            summary['targets_with_candidate_post_prior_write_consumer'] += 1
        if tr['classification'] == 'execution_or_production_effect_detected_in_fixed_horizon':
            summary['targets_with_execution_or_production_effect'] += 1
        if tr['classification'] == 'relation_detail_read_effect_no_production_change_in_horizon':
            summary['targets_with_relation_detail_only_effect'] += 1
    out = {
        'schema': 'C_UH2_MCL1_R9_FUNCTIONAL_CAUSAL_V1',
        'role': 'B/C R9 zero-native functional-causal target trace; pending independent D audit and A adjudication',
        'inputs': {'d_r8_validation_gz_sha256': D_R8VAL_GZ_SHA,
                   'd_r8_validation_uncompressed_sha256': D_R8VAL_RAW_SHA,
                   'core_script_sha256': sha(Path(C.__file__).read_bytes()),
                   'archive': str(args.archive)},
        'horizon': HORIZON,
        'fixture_steps': sorted({x['fixture_step'] for x in targets}),
        'target_count': len(target_results),
        'summary': dict(summary),
        'targets': target_results,
        'boundary': [
            'fixed paired zero-native horizon-6 model; not natural trajectory or natural chronology',
            'only actual derived GET and paired cell interventions on fixed legal states are evidence',
            'no count-only functional threshold; negatives are bounded fixed-horizon observations, not global impossibility',
            'target endpoint at step3 matches D 6 new fills + 7 disagreements; step4-6 extensions used only for consumer/intervention discovery',
        ],
        'native_calls': list(C.NATIVE_GUARD),
    }
    args.out.write_text(json.dumps(out, ensure_ascii=False, sort_keys=True, indent=2) + '\n')
    print(json.dumps({'target_count': len(target_results),
                      'summary': dict(summary),
                      'targets': [{'fixture': x['fixture_step'], 'key': x['key'], 'kind': x['kind'],
                                   'endpoint3': x['endpoint_step3_values'],
                                   'classification': x['classification'],
                                   'frozen_writers': x['frozen_accepted_writer_count'],
                                   'candidate_writers': x['candidate_accepted_writer_count'],
                                   'frozen_consumers': x['frozen_consumer_count'],
                                   'candidate_consumers': x['candidate_consumer_count'],
                                   'postF': len(x['post_prior_write_consumers']['F']),
                                   'postC': len(x['post_prior_write_consumers']['C']),
                                   'interventions': x['interventions']}
                                  for x in target_results]}, ensure_ascii=False, sort_keys=True, indent=2))


if __name__ == '__main__':
    main()
