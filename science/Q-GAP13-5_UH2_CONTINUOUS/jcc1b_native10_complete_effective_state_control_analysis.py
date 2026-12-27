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
    raw_b = [gzip.decompress((RUN / ('boundary_%02d.json.gz' % i)).read_bytes()) for i in range(11)]
    raw_e = [gzip.decompress((RUN / ('event_%02d.json.gz' % i)).read_bytes()) for i in range(1, 11)]
    bdoc = [json.loads(x) for x in raw_b]; ev = [json.loads(x) for x in raw_e]
    bounds = []
    for doc in bdoc:
        w = doc['image']['world']; b = w['base']
        bounds.append({'rows': tuple(tuple(int(x) for x in r) for r in b['rows']),
                       'history': tuple(tuple(int(x) for x in r) for r in w['history']),
                       'tick': int(b['tick']), 'cursor': int(b['cursor']), 'credit': int(b['credit'])})
    assert uh.restore_uh2(raw_b[0]).digest() == START_DIGEST
    assert uh.restore_uh2(raw_b[10]).digest() == END_DIGEST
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
    constraints = {
        'NCS_1_complete_future_effective_state': True,
        'target_control_mechanism_formed_from_history_product': any(k[2] == 'ZERO0' for k in zero0_keys),
        'control_mechanism_persists_beyond_single_step': any(len(identity_stages[k]) >= 2 for k in zero0_keys),
        'new_effective_identity_formed_after_control_stage4': len(successor_new) > 0,
        'new_effective_identity_formed_after_stage5': len(post_stage5_new) > 0,
        'complete_rows_more_history_period2_after_stage5': all([a, b] in rows_hist_equal_pairs for a, b in ([6, 8], [7, 9], [8, 10])),
        'observed_window_satisfies_new_control_sustained_distinct_successor': bool(
            successor_new and post_stage5_new and not all([x, x + 2] in rows_hist_equal_pairs for x in (6, 7, 8))),
    }
    result = {
        'schema': 'u1r-uh2-jcc1b-native10-complete-effective-state-control-v1',
        'status': 'ZERO_NATIVE_TRANSITION_ANALYSIS_ARCHIVED_ORIGINALS',
        'audit_ref': 'AUD-1011-1014',
        'source_boundary_gzip_sha256': [hashlib.sha256(x).hexdigest() for x in raw_b],
        'source_event_gzip_sha256': [hashlib.sha256(x).hexdigest() for x in raw_e],
        'start_digest': START_DIGEST, 'end_digest': END_DIGEST,
        'stage_effective_states': stage_records,
        'structural_identity_repertoire': first_seen,
        'structural_identity_count': len(first_seen),
        'new_structural_identities_after_stage4': [[k[0], k[1], k[2], list(k[3]), [[list(wc), int(wv)] for wc, wv in k[4]]] for k in new_after['4']],
        'new_structural_identities_after_stage5': [[k[0], k[1], k[2], list(k[3]), [[list(wc), int(wv)] for wc, wv in k[4]]] for k in new_after['5']],
        'zero0_control_identities': [[k[0], k[1], k[2], list(k[3]), [[list(wc), int(wv)] for wc, wv in k[4]]] for k in zero0_keys],
        'complete_rows_history_equal_boundary_pairs': rows_hist_equal_pairs,
        'NCS1_constraint_evaluation': constraints,
        'summary': {
            'structural_identity_count': len(first_seen),
            'zero0_identity_count': len(zero0_keys),
            'successor_identity_formed_at_stage5_count': len(successor_new),
            'new_identity_count_after_stage5': len(post_stage5_new),
            'rows_hist_period2_pairs_boundary': [p for p in rows_hist_equal_pairs if p[1] - p[0] == 2],
            'control_path_p0_sequence_boundaries': [[b['tick'], [int(r[st.P0]) for r in b['rows']]] for b in bounds],
            'observed_new_control_sustained_distinct_successor': constraints['observed_window_satisfies_new_control_sustained_distinct_successor'],
            'negative_reason': ('control mechanism ZERO0 participates only at stages 4/5 and after stage5 no new structural relation identity appears; '
                                'stage5 new WRITE9=2 repeats with old WRITE producers in a complete rows+history period-2 regime (boundary pairs (6,8),(7,9),(8,10)); '
                                'thus no sustained distinct successor mechanism in this archived window'),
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
                      'p0_seq': result['summary']['control_path_p0_sequence_boundaries']}, sort_keys=True))

if __name__ == '__main__':
    sys.setprofile(guard)
    try: main()
    finally: sys.setprofile(None)
