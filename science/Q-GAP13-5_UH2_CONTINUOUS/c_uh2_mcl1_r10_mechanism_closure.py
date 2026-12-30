#!/usr/bin/env python3
"""R10 B/C zero-native scientific-validity closure for UH2-MCL1.

Assesses MCL1 against the R10 mechanism chain using the fixed R9 target set,
independently reproduces the 24402 f9 X/H four-state counterfactual, verifies
child-slot non-activation and direct R0 supply on the fixed fixture horizon,
and produces a candidate-disposition and next-candidate contract input.
No native transition; no natural run.
"""
import argparse, collections, gzip, hashlib, json, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE))
import c_uh2_mcl1_r9_core as C

R9_FUNC_SHA = '189e607a84f3ba487e0f0b59ffaff737d3ca277ab176905ce620aecadb26c553'
R9_IC_SHA = '99e47106f1ec419275ea6ce3965997515abdb5d3ca58ad45917cbbdc00f2b014'
D_R9_SHA = 'c321a72e9e20dc0430c60774efa93df7337a875ee3ecfc18c1def7c0f903664d'
D_R9_REPORT_SHA = 'be49ca7caad961748fb4abc72ec460eedd9c9119d6e5d05cd2083baccd6af04a'


def sha(b):
    return hashlib.sha256(b).hexdigest()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--r9-func', type=Path, default=HERE / 'c_uh2_mcl1_r9_functional_causal_result.json')
    ap.add_argument('--r9-ic', type=Path, default=HERE / 'c_uh2_mcl1_r9_interface_cost_result.json')
    ap.add_argument('--d-r9', type=Path, default=HERE / 'd_r9_increment_result.json')
    ap.add_argument('--d-r9-report', type=Path, default=HERE / 'D_UH2_MCL1_R9_VALIDATION_AUDIT.md')
    ap.add_argument('--archive', type=Path, default=C.ARCHIVE_DEFAULT)
    ap.add_argument('--out', type=Path, required=True)
    args = ap.parse_args()
    for path, h in ((args.r9_func, R9_FUNC_SHA), (args.r9_ic, R9_IC_SHA),
                    (args.d_r9, D_R9_SHA), (args.d_r9_report, D_R9_REPORT_SHA)):
        if sha(path.read_bytes()) != h:
            raise RuntimeError('input SHA mismatch ' + str(path))
    FC = json.loads(args.r9_func.read_bytes())
    IC = json.loads(args.r9_ic.read_bytes())
    DR9 = json.loads(args.d_r9.read_bytes())
    C.install_guard()

    # 1. Reconstruct fixed fixture branch states and verify structural facts.
    fixtures = sorted({int(x['fixture_step']) for x in FC['targets']})
    if fixtures != [692, 1294, 5448, 6392, 6599, 24402, 28309, 36592, 37016]:
        raise RuntimeError('unexpected 9 fixtures')
    targets_by_fixture = collections.defaultdict(list)
    for t in FC['targets']:
        targets_by_fixture[int(t['fixture_step'])].append(t)
    slot_active = collections.Counter()
    actor1_offered = 0
    target_writer_r0 = collections.Counter()
    target_writer_total = collections.Counter()
    for fixture in fixtures:
        e = C.load_event(fixture, args.archive)
        fs = C.state_from_event_post(e)
        cs, _, _ = C.candidate_post_state_from_event(e)
        for branch, start, rule in (('F', fs, 'frozen'), ('C', cs, 'mcl1_optimized')):
            cur = start
            for step in range(1, FC['horizon'] + 1):
                nxt, info = C.model_step(cur, rule)
                for j in range(C.st.C):
                    if nxt['rows'][j][C.st.S] in (2, 3):
                        slot_active[(branch, j)] += 1
                for r in info['offered_obj']:
                    if r.actor == 1:
                        actor1_offered += 1
                for target in targets_by_fixture[fixture]:
                    key = (1, int(target['key'][1]))
                    for r in info['accepted_obj']:
                        for k, v in r.writes:
                            if tuple(k) == key:
                                target_writer_total[(fixture, key[1])] += 1
                                declared = {tuple(kk): vv for kk, vv in r.reads}
                                if (0, C.st.R0) in declared and declared[(0, C.st.R0)] == v:
                                    target_writer_r0[(fixture, key[1])] += 1
                cur = nxt
    child_active = sum(v for (b, j), v in slot_active.items() if j == 1)
    if child_active != 0 or actor1_offered != 0:
        raise RuntimeError('unexpected child activity in fixed fixtures')
    if sum(target_writer_total.values()) != 40 or sum(target_writer_r0.values()) != 40:
        raise RuntimeError('R0 supply count mismatch')

    # 2. Independently reproduce D's 24402 f9 four-state X/H proof on frozen rule.
    e24403 = C.load_event(24403, args.archive)
    base_post = C.state_from_event_post(e24403)
    four_cases = []
    expected = {(2, 2): 5, (1, 1): 5, (2, 1): 7, (1, 2): 7}
    for Xv, Hv in ((2, 2), (1, 1), (2, 1), (1, 2)):
        rows = [list(r) for r in base_post['rows']]
        hist = [list(r) for r in base_post['history']]
        rows[1][9] = Xv
        hist[1][9] = Hv
        state = dict(base_post, rows=tuple(tuple(r) for r in rows),
                     history=tuple(tuple(r) for r in hist))
        if not C.is_legal_state(state):
            raise RuntimeError('four-state case illegal')
        ns, info = C.model_step(state, 'frozen')
        ids = sorted([[r.actor, r.address] for r in info['accepted_obj']])
        if len(ids) != expected[(Xv, Hv)]:
            raise RuntimeError('four-state accepted mismatch')
        four_cases.append({
            'X': Xv, 'H': Hv, 'legal_state': True, 'status': info['status'],
            'accepted_count': len(ids), 'accepted_ids': ids,
            'child_f9_out': ns['rows'][1][9], 'child_f10_out': ns['rows'][1][10],
            'material_changes': [x for x in C.diff(info['X'], info['rows_out']) if C.st.M <= x[1] < C.st.BORN],
            'relation_detail_changed_target_read': (Xv != Hv),
        })
    if set(tuple(tuple(pair) for pair in x['accepted_ids']) for x in four_cases) != {
            ((0, 8), (0, 16), (0, 24), (0, 32), (0, 64)),
            ((0, 8), (0, 16), (0, 24), (0, 32), (0, 60), (0, 64), (0, 80))}:
        raise RuntimeError('four-state id sets mismatch')
    if not all(x['child_f9_out'] == 2 and x['child_f10_out'] == 2 for x in four_cases):
        raise RuntimeError('four-state final values mismatch')

    # 3. Mechanism-chain matrix per target using R9 evidence + structural facts.
    chain_rows = []
    stage_totals = collections.Counter()
    for t in FC['targets']:
        fixture = int(t['fixture_step'])
        field = int(t['key'][1])
        writers = t['writers']['F'] + t['writers']['C']
        changed_writers = [w for w in writers if w['pre_value'] != w['post_value']]
        accepted_writer_r0 = target_writer_r0[(fixture, field)]
        consumer_all = t['consumers']['F'] + t['consumers']['C']
        non_writer_consumers = [c for c in consumer_all if not c['writes_target_key']]
        post_prior_f = t['post_prior_write_consumers']['F']
        post_prior_c = t['post_prior_write_consumers']['C']
        # Stage predicates:
        # C1 executable material formation: slot1 active or actor1-derived rule relation
        c1 = child_active > 0 or actor1_offered > 0
        # C2 effective value/supply origin: accepted target write that changed value with direct R0 supply
        c2 = bool(changed_writers) and accepted_writer_r0 == len(writers) and len(writers) > 0
        # C3 real rule/supply GET beyond self-update writer: non-writing consumer actual GET
        c3 = len(non_writer_consumers) > 0
        # C4 changed execution/committed processing beyond activation: R9 only effect is
        # 24402 f9 frozen intervention; X/H proof shows it is X!=H activation, not value function
        interventions = t['interventions']
        prod_effect = any(
            any(x.get('effect_flags', {}).get(k, False) for k in
                ('non_target_row_diff', 'non_target_history_diff', 'offered_count_diff',
                 'accepted_count_diff', 'offered_or_accepted_actor_address_set_changed',
                 'production_metric_delta_excl_target'))
            for x in interventions)
        c4 = bool(prod_effect and not (fixture == 24402 and field == 9))
        # C5 successor processing from target as rule/supply producing non-target material processing
        c5 = bool(c3 and c4 and (t['frozen_accepted_writer_count'] + t['candidate_accepted_writer_count']) > 0 and
                  any(v != 0 for x in interventions for k, v in x.get('production_metric_deltas_intervened_minus_baseline', {}).items()
                      if k in ('material_cells_changed', 'child_material_cells_changed', 'filled_cells')))
        # C6 reproduction/again production: child becomes active/born/next generation
        c6 = child_active > 0
        stages = {'C1_executable_material_formation': c1, 'C2_effective_version_R0_supply': c2,
                  'C3_real_rule_or_supply_GET': c3, 'C4_changed_execution_beyond_activation': c4,
                  'C5_successor_processing': c5, 'C6_reproduction_again_production': c6}
        for k, v in stages.items():
            if v:
                stage_totals[k] += 1
        chain_rows.append({
            'fixture_step': fixture, 'key': [1, field], 'kind': t['kind'],
            'endpoint_step3': t['endpoint_step3_values'],
            'classification_r9': t['classification'],
            'accepted_target_writers': len(writers),
            'changed_target_writers': len(changed_writers),
            'actual_R0_supply_writers': accepted_writer_r0,
            'actual_GET_consumers': len(consumer_all),
            'non_writing_consumers': len(non_writer_consumers),
            'prior_write_consumers_F': len(post_prior_f),
            'prior_write_consumers_C': len(post_prior_c),
            'interventions_legal': all(x['legal_state'] for x in interventions),
            'stages': stages,
            'failed_stages': [k for k, v in stages.items() if not v],
            'chain_passed': all(stages.values()),
        })
    summary = {
        'targets_total': len(chain_rows),
        'child_slot_active_steps': child_active,
        'actor1_offered_relations_total': actor1_offered,
        'target_accepted_writes_total': sum(target_writer_total.values()),
        'target_R0_actual_supply_total': sum(target_writer_r0.values()),
        'targets_with_chain_passed': sum(1 for x in chain_rows if x['chain_passed']),
        'stage_pass_counts': dict(stage_totals),
        'stage_failure_counts': {k: len(chain_rows) - stage_totals.get(k, 0)
                                 for k in ('C1_executable_material_formation', 'C2_effective_version_R0_supply',
                                           'C3_real_rule_or_supply_GET', 'C4_changed_execution_beyond_activation',
                                           'C5_successor_processing', 'C6_reproduction_again_production')},
    }
    disposition = {
        'recommendation': 'RETAIN_MCL1_AS_LIMITED_FIXED_FIXTURE_ASSET; RETIRE_MCL1_FROM_NEXT_GENERATION_COMPOSITION_ROUTE',
        'basis': [
            'no 13 target passes full C1-C6 mechanism chain; child slot1 is never active and zero actor1 relations offered in fixed horizon',
            '24402 f9 execution sensitivity reproduced as X!=H history activation, not material value function',
            'only 3 targets show relation-detail reads without accepted/production change; 1 prior same-value read has no intervention effect; 8 no post-write consumption/intervention effect',
            'arbitration-only conflict selection does not create executable material or rule/supply reuse in fixed evidence',
        ],
        'preserved_assets': [
            'strict World/HistoryWorld legal state interface (R9 accepted)',
            'legal ternary material table composition fixture',
            '60-cell historical local production regression (R9/D audited)',
            'failed MCL1 fixed-fixture evidence and negative four-state proof retained',
        ],
        'next_candidate_contract': {
            'required_chain': ['executable material formation', 'effective version/direct supply origin',
                               'real rule/supply GET', 'changed execution/committed processing beyond activation',
                               'successor processing', 'reproduction/again production'],
            'required_preservation': ['60-cell historical local production regression', 'legal ternary material table',
                                      'strict legal state interface'],
            'source_and_cost_closure_after_selection': ['external trusted production anchors; reject forged self-consistent archive',
                                                        'full path cost including all offered masks O*D, actual storage, tape validation or authenticated reuse, helper internals'],
            'no_default_mcl1_tuning': True,
            'natural_run_authorized': False,
            'ready_to_run': False,
        },
    }
    out = {
        'schema': 'C_UH2_MCL1_R10_MECHANISM_CLOSURE_V1',
        'role': 'B/C R10 zero-native scientific-validity closure; pending independent D audit and A adjudication',
        'inputs': {'r9_functional_result_sha256': R9_FUNC_SHA,
                   'r9_interface_cost_result_sha256': R9_IC_SHA,
                   'd_r9_result_sha256': D_R9_SHA,
                   'd_r9_report_sha256': D_R9_REPORT_SHA,
                   'core_script_sha256': sha((HERE / 'c_uh2_mcl1_r9_core.py').read_bytes()),
                   'archive': str(args.archive)},
        'four_state_24402_f9_frozen_reproduction': four_cases,
        'fixed_fixture_structure': {
            'fixtures': fixtures, 'horizon': FC['horizon'],
            'slot_active_step_counts': {f'{b}:{j}': v for (b, j), v in sorted(slot_active.items())},
            'child_slot1_active_steps': child_active,
            'actor1_offered_relations_total': actor1_offered,
            'target_accepted_writes_total': sum(target_writer_total.values()),
            'target_R0_actual_supply_total': sum(target_writer_r0.values()),
        },
        'mechanism_chain_matrix': chain_rows,
        'summary': summary,
        'disposition': disposition,
        'boundary': [
            'fixed zero-native horizon-6 evidence only; not a theorem of all future behavior',
            'negative result requires candidate revision or retirement under R10; no natural run or READY_TO_RUN',
            'strict legal state interface and 60-cell local production assets retained; no new physical candidate implemented here',
        ],
        'native_calls': list(C.NATIVE_GUARD),
    }
    args.out.write_text(json.dumps(out, ensure_ascii=False, sort_keys=True, indent=2) + '\n')
    print(json.dumps({'summary': summary, 'disposition': disposition['recommendation'],
                      'four_state': four_cases, 'native_calls': out['native_calls']},
                     ensure_ascii=False, sort_keys=True, indent=2))


if __name__ == '__main__':
    main()
