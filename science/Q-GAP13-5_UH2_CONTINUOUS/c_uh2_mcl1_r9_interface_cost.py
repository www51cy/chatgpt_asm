#!/usr/bin/env python3
"""R9 B/C interface repair, budget-reject and full-path work refinement.

Zero-native fixed analysis only. Uses c_uh2_mcl1_r9_core strict full-state
validation/model; no native transition or natural run.
"""
import argparse, collections, gzip, hashlib, importlib.util, json, math, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE))
import c_uh2_mcl1_r9_core as C

RECOMP_SHA = 'd138adb5d834c475d61a766d19e6b6d560fc4ea589fb250a0c40508087dde025'
D_MCL_GZ_SHA = 'c8c930cb796df7de0124ca156e2bc5b17e4b089f470b341ca7df2bc9b08e062c'
D_MCL_RAW_SHA = '3e329c3ed4fd4d972bc16fcb64ed1266d4ea8f9a0f466005a7f8eeea6bbc9b09'
D_R8VAL_GZ_SHA = '8f82312d0c239e33782ef2301e5f036bc0f835347c5fb7558c54e211ca458647'
D_R8VAL_RAW_SHA = 'e49d48c02a9949e3a8ccba85b223dae27e6e4ddd092a785898fc9a835321d4bc'
C_CAND_SHA = '6b12e9a6f7717c6fafcd6343051b3cc3dd7e86d47fd2efca60ba4b4a99e0b41a'
FIXTURE_STEPS = [692, 905, 1089, 1294, 2548, 5448, 6392, 6599,
                 11499, 15225, 24402, 28309, 36089, 36592, 37016]


def sha(b):
    return hashlib.sha256(b).hexdigest()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--recomp-result', type=Path, default=HERE / 'a_uh2_origin200_conflict_recomposition_result.json')
    ap.add_argument('--d-mcl', type=Path, default=HERE / 'd_uh2_mcl1_independent_result.json.gz')
    ap.add_argument('--d-r8val', type=Path, default=HERE / 'd_uh2_mcl1_r8_validation_result.json.gz')
    ap.add_argument('--archive', type=C.Path, default=C.ARCHIVE_DEFAULT)
    ap.add_argument('--out', type=C.Path, required=True)
    args = ap.parse_args()
    C.install_guard()
    if sha(args.recomp_result.read_bytes()) != RECOMP_SHA:
        raise RuntimeError('recomp SHA mismatch')
    if sha(args.d_mcl.read_bytes()) != D_MCL_GZ_SHA:
        raise RuntimeError('D MCL gz SHA mismatch')
    dm_raw = gzip.decompress(args.d_mcl.read_bytes())
    if sha(dm_raw) != D_MCL_RAW_SHA:
        raise RuntimeError('D MCL raw SHA mismatch')
    if sha(args.d_r8val.read_bytes()) != D_R8VAL_GZ_SHA:
        raise RuntimeError('D R8 validation gz SHA mismatch')
    dr_raw = gzip.decompress(args.d_r8val.read_bytes())
    if sha(dr_raw) != D_R8VAL_RAW_SHA:
        raise RuntimeError('D R8 validation raw SHA mismatch')
    if sha((HERE / 'c_uh2_minimal_composition_law_v1.py').read_bytes()) != C_CAND_SHA:
        raise RuntimeError('C candidate SHA mismatch')
    R = json.loads(args.recomp_result.read_bytes())
    DM = json.loads(dm_raw)
    DR = json.loads(dr_raw)
    d_choices = {int(x['step']): x for x in DM['choices']}
    if len(d_choices) != 191:
        raise RuntimeError('D choices count')

    # Reference C candidate module for equivalence checks only (no work claim).
    spec = importlib.util.spec_from_file_location('mcl_ref', HERE / 'c_uh2_minimal_composition_law_v1.py')
    ref_mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(ref_mod)
    for k, v in dict(st=C.st, rel=C.rel, uh=C.uh, _prepare_composition=C._prepare_composition,
                     _compose_ub1=C._compose_ub1, _latent_history=C._latent_history).items():
        setattr(ref_mod, k, v)

    # ---------- strict interface negative tests ----------
    e1 = C.load_event(1, args.archive)
    base_state = C.state_from_event_post(e1)
    assert C.is_legal_state(base_state) and C.is_executable_state(base_state)

    def mutate_state(fn):
        s = {k: (tuple(tuple(r) for r in v) if k in ('rows', 'history') else v)
             for k, v in base_state.items()}
        return fn(s)

    negative = []
    def expect_legal_reject(label, s, exc_type=(ValueError, TypeError)):
        ok_legal = C.is_legal_state(s)
        raised = False
        err = None
        try:
            C.model_step(s, 'mcl1_optimized')
        except exc_type as ex:
            raised = True
            err = type(ex).__name__ + ':' + str(ex)
        negative.append({'case': label, 'legal_state': ok_legal, 'rejected_by_model_step': raised, 'error': err})
        if ok_legal or not raised:
            raise RuntimeError('negative case failed: ' + label + ' ' + repr(negative[-1]))

    def set_hist(s, j, k, v):
        h = [list(r) for r in s['history']]
        h[j][k] = v
        return dict(s, history=tuple(tuple(r) for r in h))
    def set_tape(s, idx, v):
        tp = list(s['tape'])
        tp[idx] = v
        return dict(s, tape=tuple(tp))

    expect_legal_reject('illegal_history_material_99', mutate_state(lambda s: set_hist(s, 0, C.st.M, 99)))
    def bad_epoch(s):
        rowsE = s['rows'][0][C.st.E]
        hE = rowsE + 2 if rowsE + 2 <= C.st.MAX_EPOCH else rowsE - 2
        return set_hist(s, 0, C.st.E, hE)
    expect_legal_reject('illegal_history_epoch', mutate_state(bad_epoch))
    expect_legal_reject('surrogate_token_0xd800', mutate_state(lambda s: set_tape(s, s['cursor'], 0xd800)))
    expect_legal_reject('negative_token_-1', mutate_state(lambda s: set_tape(s, s['cursor'], -1)))
    expect_legal_reject('bad_profile', mutate_state(lambda s: dict(s, profile='bad')))
    expect_legal_reject('bad_rows_shape', mutate_state(lambda s: dict(s, rows=s['rows'][:2])))
    expect_legal_reject('bad_history_shape', mutate_state(lambda s: dict(s, history=s['history'][:2])))
    expect_legal_reject('negative_credit', mutate_state(lambda s: dict(s, credit=-1)))
    expect_legal_reject('over_grant_credit', mutate_state(lambda s: dict(s, credit=C.st.GRANT + 1)))
    expect_legal_reject('nonlegal_rows', mutate_state(lambda s: dict(s, rows=tuple((0,) * (C.st.BORN + 1) for _ in range(C.st.C)))))
    # oversized grant must reject even in isolated test mode
    raised_ov = False
    try:
        C.model_step(base_state, 'mcl1_optimized', grant_override=106496, test_mode=True)
    except ValueError as ex:
        raised_ov = True
        ov_err = str(ex)
    if not raised_ov:
        raise RuntimeError('oversized grant accepted')
    # grant override without isolated test_mode rejected
    raised_nf = False
    try:
        C.model_step(base_state, 'mcl1_optimized', grant_override=C.st.GRANT - 1)
    except ValueError as ex:
        raised_nf = True
        nf_err = str(ex)
    if not raised_nf:
        raise RuntimeError('unflagged grant override accepted')
    # EOF legal stored boundary vs executable domain
    eof_state = mutate_state(lambda s: dict(s, cursor=len(s['tape'])))
    eof_legal = C.is_legal_state(eof_state)
    eof_exec = C.is_executable_state(eof_state)
    eof_raised = False
    try:
        C.model_step(eof_state, 'mcl1_optimized')
    except EOFError as ex:
        eof_raised = True
        eof_err = str(ex)
    if not (eof_legal and not eof_exec and eof_raised):
        raise RuntimeError('EOF legal/executable distinction failed')
    negative += [
        {'case': 'oversized_grant_106496', 'legal_state': True, 'rejected_by_model_step': raised_ov, 'error': ov_err},
        {'case': 'unflagged_grant_override', 'legal_state': True, 'rejected_by_model_step': raised_nf, 'error': nf_err},
        {'case': 'cursor_eq_len_tape_EOF', 'legal_state': eof_legal, 'executable_state': eof_exec,
         'rejected_by_model_step': eof_raised, 'error': eof_err,
         'note': 'frozen World accepts saved EOF; model_step requires executable next input'},
    ]

    # All 15 fixed pair starts validated under strict HistoryWorld domain
    strict_fixture_states = 0
    for t in FIXTURE_STEPS:
        e = C.load_event(t, args.archive)
        fs = C.state_from_event_post(e)
        cs, _, _ = C.candidate_post_state_from_event(e)
        C.strict_validate_state(fs)
        C.strict_validate_state(cs)
        strict_fixture_states += 2

    # ---------- budget rejection branches ----------
    start692 = C.state_from_event_post(C.load_event(692, args.archive))
    normal_next, normal_info = C.model_step(start692, 'mcl1_optimized')
    raw = normal_info['raw_total']
    comp = normal_info['composition_cost_charged']
    base_fixed_latent = normal_info['base_cost'] + C.FIXED_HISTORY_COST + C.LATENT_RETENTION_COST
    budget_cases = []
    def test_budget(label, grant, expect_status):
        nxt, info = C.model_step(start692, 'mcl1_optimized', grant_override=grant, test_mode=True)
        ok = info['status'] == expect_status
        if expect_status == 'CREDIT_REJECT':
            ok = ok and info['compare_charged'] is False and info['composition_cost_charged'] == 0
            ok = ok and info['charged_cost'] == base_fixed_latent
            ok = ok and info['rows_out'] == info['X'] and info['cleared'] == []
            ok = ok and nxt['tick'] == start692['tick'] + 1 and nxt['cursor'] == start692['cursor'] + 1
            ok = ok and nxt['tape'] == start692['tape'] and nxt['credit'] == grant - base_fixed_latent
            # output strict legal checked inside model_step; record valid
        else:
            ok = ok and info['compare_charged'] is True and info['charged_cost'] == grant
            ok = ok and info['requested_cost'] == grant and nxt['credit'] == 0
            ok = ok and info['rows_out'] == normal_info['rows_out']
            ok = ok and info['history_out'] == normal_info['history_out']
            ok = ok and info['cleared'] == normal_info['cleared']
        if not ok:
            raise RuntimeError('budget branch failed ' + label)
        budget_cases.append({'label': label, 'grant': grant, 'expected': expect_status,
                             'status': info['status'], 'requested': info['requested_cost'],
                             'charged': info['charged_cost'], 'credit_out': nxt['credit'],
                             'rows_equal_pre_rel': info['rows_out'] == info['X'],
                             'cleared_count': len(info['cleared'])})
    test_budget('raw_over_budget', raw - 1, 'CREDIT_REJECT')
    test_budget('composition_over_budget', raw + comp - 1, 'CREDIT_REJECT')
    test_budget('raw_exact_boundary', raw, 'CREDIT_REJECT')
    test_budget('exact_request_boundary', raw + comp, 'COMMIT')
    # step99 lifecycle reset on reject branch
    e99 = C.load_event(99, args.archive)
    X99 = tuple(map(tuple, e99['pre_rel']))
    H99 = tuple(map(tuple, e99['history_before']))
    dm99 = {(j, k): (h, x) for j, k, h, x in C.diff(H99, X99)}
    reset_slots = [j for j in range(C.st.C) if H99[j][C.st.S] == 3 and X99[j][C.st.S] == 2]
    if not reset_slots:
        raise RuntimeError('no reset slot')
    Hrej, _ = C._latent_history(H99, X99, dm99, frozenset())
    if not all(Hrej[j] == X99[j] for j in reset_slots):
        raise RuntimeError('reset on reject failed')

    # ---------- full-path workload on 191 conflict snapshots ----------
    shared = collections.Counter()
    arb = collections.Counter()
    maxes = collections.Counter()
    naive_total = collections.Counter()
    naive_max = collections.Counter()
    opt_match = 0
    for t in R['validation']['event_steps']:
        e = C.load_event(t, args.archive)
        if not e.get('conflict'):
            continue
        X = tuple(map(tuple, e['pre_rel']))
        H = tuple(map(tuple, e['history_before']))
        tick = int(e['tick'])
        active = tuple(j for j, row in enumerate(X) if row[C.st.S] in (2, 3))
        occ = tuple(j for j, row in enumerate(X) if row[C.st.S])
        wstep = collections.Counter()
        rels = []
        for j in active:
            for k in range(0, 92, 4):
                r = C.rel.derive(X, j, k, tick, occ, active)
                C._out_bucket(wstep, 'derive_window_calls', 1)
                if r is not None:
                    rels.append(r)
        rels = tuple(sorted(rels, key=lambda r: (r.actor, r.address)))
        C._out_bucket(wstep, 'offered_relations', len(rels))
        delta = {(j, k): (H[j][k], X[j][k]) for j in range(C.st.C) for k in range(C.st.BORN + 1)
                 if H[j][k] != X[j][k]}
        delta_keys = sorted(delta)
        delta_index = {key: i for i, key in enumerate(delta_keys)}
        C._out_bucket(wstep, 'delta_keys', len(delta_keys))
        rel_masks = {}
        eff_cache = {}
        compare_cost = 0
        for r in rels:
            es = C.uh._effective_reads(r)
            eff_cache[r] = es
            C._out_bucket(wstep, 'effective_reads_calls', 1)
            C._out_bucket(wstep, 'effective_read_returned_cardinality', len(es))
            compare_cost += 1 + len(es)
            m = 0
            for key in es:
                C._out_bucket(wstep, 'delta_key_checks', 1)
                if key in delta:
                    m |= 1 << delta_index[key]
                    C._out_bucket(wstep, 'mask_bit_set_ops', 1)
            rel_masks[r] = m
        eligible = tuple(r for r in rels if r.writes and rel_masks[r])
        C._out_bucket(wstep, 'eligible_relations', len(eligible))
        C._out_bucket(wstep, 'mask_storage_peak_bits', len(eligible) * len(delta_keys))
        warb = collections.Counter()
        o = C.compose_optimized_full(X, H, eligible, tick, rel_masks, warb)
        ref_o = ref_mod.compose_candidate(X, H, eligible, tick, ref_mod.RULE_PRIMARY)
        chosen_ref = ref_o['chosen_values']
        if not (o['chosen_values'] == chosen_ref == d_choices[t]['choice'] and
                o['status'] == ref_o['status'] == 'COMMIT' and
                tuple(map(tuple, o['rows'])) == tuple(map(tuple, ref_o['rows'])) and
                o['cleared'] == ref_o['history_cleared'] and
                o['composition_cost'] == ref_o['composition_cost']):
            raise RuntimeError('optimized full mismatch ' + str(t))
        opt_match += 1
        # naive exact counts/formula (same as previous R8, recomputed here)
        (_, nonmat, _, _, _, base_part, _, _, _, _) = C._prepare_composition(X, eligible)
        fields = list(nonmat)
        groups = {k: collections.Counter() for k in fields}
        writers = {k: collections.defaultdict(list) for k in fields}
        for r in eligible:
            for k, v in r.writes:
                if k in groups:
                    groups[k][v] += 1
                    writers[k][v].append(r)
        Ccombos = 1
        for k in fields:
            Ccombos *= len(groups[k])
        naive_rel = Ccombos * len(base_part) + sum((Ccombos // len(groups[k])) * sum(groups[k].values()) for k in fields)
        naive_key = Ccombos * sum(len(eff_cache[r]) for r in base_part) + sum(
            (Ccombos // len(groups[k])) * sum(len(eff_cache[r]) for v in groups[k] for r in writers[k][v]) for k in fields)
        naive_total['relation_visits'] += naive_rel
        naive_total['effective_key_visits'] += naive_key
        naive_max['relation_visits'] = max(naive_max['relation_visits'], naive_rel)
        naive_max['effective_key_visits'] = max(naive_max['effective_key_visits'], naive_key)
        _, retained_work = C._latent_history(H, X, delta, o['cleared'])
        C._out_bucket(wstep, 'latent_history_calls', 1)
        C._out_bucket(wstep, 'latent_history_delta_keys', len(delta))
        C._out_bucket(wstep, 'latent_history_cleared_keys', len(o['cleared']))
        C._out_bucket(wstep, 'latent_history_retained_keys', len(retained_work))
        for dct, tot in ((wstep, shared), (warb, arb)):
            for k, v in dct.items():
                tot[k] += v
                maxes[k] = max(maxes[k], v)
    if naive_total['relation_visits'] != 5330 or naive_total['effective_key_visits'] != 55288:
        raise RuntimeError('naive totals mismatch')
    if opt_match != 191:
        raise RuntimeError('optimized equivalence incomplete')
    all_work = collections.Counter(shared)
    all_work.update(arb)
    full_path = {
        'conflict_events': 191,
        'optimized_matches_reference_and_D_choices': opt_match,
        'shared_offered_path_totals': dict(shared),
        'candidate_arbitration_path_totals': dict(arb),
        'combined_full_path_totals': dict(all_work),
        'per_event_maxima': dict(maxes),
        'naive_reference_totals': dict(naive_total),
        'naive_reference_maxima': dict(naive_max),
        'full_path_formula': (
            'combined full path per event: derive windows O(active*23) + offered relations O; '
            'effective_reads called once per offered relation (returned cardinality once); '
            'one delta mask build pass O(sum offered eff keys); one eligible filter; '
            'one frozen _prepare_composition call (input eligible relation/read/write entries counted); '
            'one group/mask pass over eligible; C value tuples with K support-adds/K bit-or/1 popcount/1 score compare; '
            'one accepted sort + winner gather; one pvalues scan of accepted writes; one frozen _compose_ub1 call; '
            'one clear-mask bit decode; one frozen _latent_history call'
        ),
        'worst_case_bound': (
            'with O offered, E=sum_offered|eff|, N eligible relations, K conflict fields, C=product_k|V_k|, '
            'D=#delta keys, A accepted count, Wp accepted write entries: derive/eff work <= O+E key checks+E mask bit ops; '
            'prepare/group/scan <= N relations + read/write entries; combo work <= C*K adds + C*K mask ORs + C popcounts + C score compares; '
            'accepted sort/pvalues/compose <= A log A bound + Wp + pvalues; clear decode <= D; '
            'working mask bits <= N*D (peak eligible masks), bitset working words <= ceil(D/wordbits) per stored mask; '
            'container allocation counts and modeled sort bounds are reported separately, not CPU instruction or D04 credit proof'
        ),
        'cost_boundary': 'full-path work model counts loop/helper-interface operations of revised implementation; not CPU instruction counts, wall time, or D04 credit conversion',
    }

    # Also verify optimized vs reference vs frozen on the 45 D successor steps?
    # Functional script covers paired successor horizon; here validate endpoint states under strict interface.
    out = {
        'schema': 'C_UH2_MCL1_R9_INTERFACE_COST_V1',
        'role': 'B/C R9 zero-native interface/cost validation; pending independent D audit and A adjudication',
        'inputs': {
            'recomp_result_sha256': RECOMP_SHA,
            'd_mcl_sidecar_gz_sha256': D_MCL_GZ_SHA,
            'd_mcl_sidecar_uncompressed_sha256': D_MCL_RAW_SHA,
            'd_r8_validation_gz_sha256': D_R8VAL_GZ_SHA,
            'd_r8_validation_uncompressed_sha256': D_R8VAL_RAW_SHA,
            'c_candidate_script_sha256': C_CAND_SHA,
            'core_script_sha256': sha((HERE / 'c_uh2_mcl1_r9_core.py').read_bytes()),
        },
        'strict_interface': {
            'validator': 'frozen u1r.state.World + u1r.state.HistoryWorld constructors (full legal X/H/epoch/tape/credit validation)',
            'executable_boundary': 'legal saved EOF state (cursor==len(tape)) accepted as legal state but model_step rejects with EOFError',
            'negative_tests': negative,
            'strict_fixture_states_validated': strict_fixture_states,
            'grant_override_guard': 'grant_override only with isolated test_mode and 0<=grant<=frozen GRANT; oversized 106496 rejected',
            'budget_branch_cases': budget_cases,
            'lifecycle_reset_on_reject_step99': {'reset_slots': reset_slots, 'row_equals_X': True},
        },
        'workload_full_path': full_path,
        'native_calls': list(C.NATIVE_GUARD),
    }
    args.out.write_text(json.dumps(out, ensure_ascii=False, sort_keys=True, indent=2) + '\n')
    print(json.dumps({
        'status': 'R9_INTERFACE_COST_PENDING_D_AUDIT',
        'negative_cases': len(negative),
        'budget_cases': len(budget_cases),
        'strict_fixture_states': strict_fixture_states,
        'optimized_matches': opt_match,
        'shared_totals': dict(shared),
        'arb_totals': dict(arb),
        'naive_totals': dict(naive_total),
    }, ensure_ascii=False, sort_keys=True, indent=2))


if __name__ == '__main__':
    main()
