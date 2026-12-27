#!/usr/bin/env python3
"""Zero-native-transition provenance and source-value analysis of actual archived JCC1b native10 run."""
import gzip, hashlib, json, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / 'bases/U1-R/src'))
from u1r import state as st, relations as rel, resources
from u1r import unified_basis_v1 as ub, unified_history_v2 as uh
from u1r.combination_v1 import _latent_history, HistoryWorld

RUN_DIR = ROOT / 'artifacts/U1_R_UNIFIED/unified_history_v2/jcc1b_native10_run'
OUT = HERE / 'jcc1b_native10_product_provenance_result.json'
EXPECTED_START_DIGEST = '397143baa2b3cf51476d8dbbdc7b98353e5f3cca37caa197a8040c0f8c15cad3'
EXPECTED_END_DIGEST = 'c1d9a071179df9763dda5b753c4a6fcb495c5826981c6426acbcd231de9aee3f'

forbidden = []
def guard(frame, event, arg):
    if event == 'call':
        name = frame.f_code.co_name; fname = frame.f_code.co_filename
        if '/u1r/' in fname and (name in {'step', 'step_uh2', 'prepare', 'physical', 'advance_state', 'advance_uh2',
                                          'evolve', '_evolve_uh2', '_successor'} or name.startswith(('step_', 'advance_', 'evolve', '_evolve'))):
            forbidden.append(name)
            raise RuntimeError('forbidden native transition entry: ' + name)

def sha_bytes(b): return hashlib.sha256(b).hexdigest()
def key(r):
    return (int(r.actor), int(r.address), r.kind, tuple(int(x) for x in r.word),
            tuple((tuple(int(x) for x in k), int(v)) for k, v in r.writes))
def dkey(r):
    return (int(r['actor']), int(r['address']), r['kind'], tuple(int(x) for x in r['word']),
            tuple((tuple(int(x) for x in k), int(v)) for k, v in r['writes']))

def stage_pure(G, H, tick, remove_pred=None):
    active = tuple(i for i, r in enumerate(G) if r[st.S] in (2, 3))
    occ = tuple(i for i, r in enumerate(G) if r[st.S])
    offers = [r for j in active for a in range(0, 92, 4)
              if (r := rel.derive(G, j, a, tick, occ, active)) is not None]
    delta = ub._delta_dict(H, G)
    eligible_all = [r for r in offers if r.writes and uh._effective_reads(r) & delta.keys()]
    eligible = [r for r in eligible_all if not (remove_pred is not None and remove_pred(r))]
    status = 'COMMIT'; Y = G; commit = (); comp = 0; blocked = []; rejected = ()
    if eligible:
        _, nonmat, nontern, invalid, rejected, part, pvalues, conflicts, lookups, comp = ub._prepare_composition(G, eligible)
        blocked = sorted(set(nonmat) | set(nontern) | set(invalid))
        Y, _, commit, _, _, _, _, _, status = ub._compose_ub1(G, part, pvalues, conflicts, lookups, tick)
    clear = frozenset(k for r in commit for k in uh._effective_reads(r) if k in delta)
    Hn, retained = _latent_history(H, G, delta, clear)
    realized = {}; reads = {}; writes = {}
    occ_after = tuple(i for i, r in enumerate(G) if r[st.S])
    for rr in commit:
        tr = {}; rk = key(rr)
        rel.derive(G, rr.actor, rr.address, tick, occ_after, active, audit=tr)
        reads[rk] = {(int(k[0]), int(k[1])): int(v) for k, v in tr.get('consumed', ())}
        writes[rk] = [((int(k[0]), int(k[1])), int(v)) for k, v in rr.writes]
        real = []
        for c, v in writes[rk]:
            if st.M <= c[1] < st.BORN and int(Y[c[0]][c[1]]) == v and int(G[c[0]][c[1]]) != v:
                real.append({'coord': [c[0], c[1]], 'pre_G': int(G[c[0]][c[1]]), 'value': v})
        realized[rk] = real
    material_changes = [[j, k, int(G[j][k]), int(Y[j][k])] for j in range(st.C)
                        for k in range(st.M, st.BORN) if int(G[j][k]) != int(Y[j][k])]
    control_changes = [[j, k, int(G[j][k]), int(Y[j][k])] for j in range(st.C)
                       for k in range(0, st.M) if int(G[j][k]) != int(Y[j][k])]
    return Y, Hn, {
        'status': status, 'blocked_key_count': len(blocked), 'rejected_relation_count': len(rejected),
        'offers_count': len(offers), 'eligible_all_count': len(eligible_all), 'eligible_count': len(eligible),
        'committed_map_keys': sorted([key(r) for r in commit]),
        'cited_only': False,
        'material_changes_vs_G': material_changes, 'control_changes_vs_G': control_changes,
        'realized_by_map': realized, 'read_values_by_map': reads, 'writes_by_map': writes,
    }

def main():
    raw_events = [gzip.decompress((RUN_DIR / ('event_%02d.json.gz' % i)).read_bytes()) for i in range(1, 11)]
    events = [json.loads(x) for x in raw_events]
    raw_bounds = [gzip.decompress((RUN_DIR / ('boundary_%02d.json.gz' % i)).read_bytes()) for i in range(11)]
    bounds_docs = [json.loads(x) for x in raw_bounds]
    bounds = []
    for doc in bounds_docs:
        w = doc['image']['world']; b = w['base']
        bounds.append((tuple(tuple(int(x) for x in r) for r in b['rows']),
                       tuple(tuple(int(x) for x in r) for r in w['history']),
                       int(b['tick']), int(b['cursor']), int(b['credit']), tuple(int(x) for x in b['tape'])))
    # verify untouched start/end and actual events file input/age/gate
    start_w = uh.restore_uh2(raw_bounds[0]); end_w = uh.restore_uh2(raw_bounds[10])
    assert start_w.digest() == EXPECTED_START_DIGEST and end_w.digest() == EXPECTED_END_DIGEST
    events_identity = []
    for i, ev in enumerate(events):
        events_identity.append({
            'stage': i, 'tick': int(ev['tick']), 'token': int(ev['token']),
            'input_changes_count': len(ev.get('input_changes', [])),
            'age_releases': list(ev.get('age_releases', [])),
            'gate_events': list(ev.get('gate', [])),
            'status': ev.get('status'),
            'checkbox_all_input_age_gate_identity': (int(ev['token']) == st.ABSENT and not ev.get('input_changes')
                                                     and not ev.get('age_releases') and not ev.get('gate')),
        })
    # baseline pure recomputation and provenance ledger
    stage_records = []; product_events = []
    for j, ev in enumerate(events):
        G, H, tick, cursor, credit, tape = bounds[j]
        Yb, Hb = bounds[j + 1][0], bounds[j + 1][1]
        Yp, Hp, rec = stage_pure(G, H, tick, None)
        ev_keys = [dkey(r) for r in ev.get('committed_participating', [])]
        pure_keys = list(rec['committed_map_keys'])
        stage_records.append({
            'stage': j, 'tick': tick, 'input_changes_count': len(ev.get('input_changes', [])),
            'token': int(ev['token']), 'status': rec['status'], 'event_status': ev.get('status'),
            'pure_rows_equal_boundary_after': Yp == Yb, 'pure_history_equal_boundary_after': Hp == Hb,
            'pure_committed_equal_event_committed': sorted(pure_keys) == sorted(ev_keys),
            'material_changes_vs_G': rec['material_changes_vs_G'],
            'control_changes_vs_G': rec['control_changes_vs_G'],
            'blocked_key_count': rec['blocked_key_count'],
            'rejected_relation_count': rec['rejected_relation_count'],
        })
        for rk, real in rec['realized_by_map'].items():
            for item in real:
                product_events.append({'stage': j, 'producer': rk, 'coord': tuple(item['coord']),
                                       'value': int(item['value']), 'pre_G': int(item['pre_G'])})
    # for each product, candidate later readers with actual GET same value, retention to G, own realized material, L necessity
    candidates = []
    for p in product_events:
        i = p['stage']; c = p['coord']; v = p['value']
        for j in range(i + 1, 10):
            Gj, Hj, tickj, _, _, _ = bounds[j]
            # retention through boundary values from post product stage i to reader Gj
            retained_stages = []
            retention_ok = True
            for k in range(i + 1, j + 1):
                val = int(bounds[k][0][c[0]][c[1]])
                retained_stages.append([k, val])
                if val != v:
                    retention_ok = False
            if not retention_ok:
                continue
            # baseline pure at reader stage (recompute; matches event)
            Yj, Hj_after, base_rec = stage_pure(Gj, Hj, tickj, None)
            for rk in base_rec['committed_map_keys']:
                got = base_rec['read_values_by_map'][rk].get(c)
                if got is None or got != v:
                    continue
                own = base_rec['realized_by_map'].get(rk, [])
                if not own:
                    continue
                # exact L(r) target-product necessity via same preimage reader removal
                Ycut, Hcut, cut_rec = stage_pure(Gj, Hj, tickj, lambda r, rk=rk: key(r) == rk)
                L = []
                for item in own:
                    co = tuple(item['coord']); val = int(item['value'])
                    ycut = int(Ycut[co[0]][co[1]])
                    if ycut != val:
                        L.append({'coord': [co[0], co[1]], 'baseline_reader_product': val, 'cut_value': ycut})
                # source-value counterfactual at same Gj/Hj/tick; alter only source material value
                source_cf = []
                for alt in [x for x in range(3) if x != v]:
                    Gv_rows = [list(r) for r in Gj]
                    Gv_rows[c[0]][c[1]] = alt
                    Gv = tuple(tuple(r) for r in Gv_rows)
                    legal = bool(st.legal(Gv, tickj))
                    entry = {'alt_value': alt, 'legal_preimage': legal, 'H_unchanged_legal': bool(st.legal(Hj, tickj))}
                    if legal:
                        Yv, Hv, rec_v = stage_pure(Gv, Hj, tickj, None)
                        reader_key_still_committed = rk in rec_v['committed_map_keys']
                        target_values = []
                        for item in own:
                            co = tuple(item['coord']); base_val = int(Yj[co[0]][co[1]])
                            alt_val = int(Yv[co[0]][co[1]])
                            target_values.append({'coord': [co[0], co[1]], 'baseline_Y': base_val,
                                                  'source_changed_Y': alt_val, 'changed': base_val != alt_val})
                        target_changed = any(x['changed'] for x in target_values)
                        source_is_reader_write_target = any(c == wc for wc, _ in base_rec['writes_by_map'].get(rk, []))
                        # direct frozen derivation proposal for the reader relation under source-value alteration
                        occ_v = tuple(i for i, r in enumerate(Gv) if r[st.S])
                        active_v = tuple(i for i, r in enumerate(Gv) if r[st.S] in (2, 3))
                        r_alt = rel.derive(Gv, int(rk[0]), int(rk[1]), tickj, occ_v, active_v)
                        derivation_proposal_equal = bool(r_alt is not None and key(r_alt) == rk)
                        reader_same_locus_maps = [
                            [int(k[0]), int(k[1]), k[2], list(k[3]),
                             [[list(wc), int(wv)] for wc, wv in k[4]]] for k in rec_v['committed_map_keys']
                            if k[0] == rk[0] and k[1] == rk[1]]
                        entry.update({
                            'reader_exact_key_still_committed': reader_key_still_committed,
                            'reader_same_locus_maps_after_source_change': reader_same_locus_maps,
                            'reader_direct_derive_proposal_present': bool(r_alt is not None),
                            'reader_direct_derive_proposal_key': None if r_alt is None else [
                                int(r_alt.actor), int(r_alt.address), r_alt.kind, list(r_alt.word),
                                [[list(wc), int(wv)] for wc, wv in r_alt.writes]],
                            'reader_derivation_proposal_equal_baseline_key': derivation_proposal_equal,
                            'target_output_values': target_values, 'target_output_changed': target_changed,
                            'source_is_reader_write_target': source_is_reader_write_target,
                            'reader_proposal_or_derivation_changed': not derivation_proposal_equal,
                            'classification': (
                                'reader_derivation_or_proposal_changed'
                                if not derivation_proposal_equal else
                                ('proposal_same_target_old_value_realization_only'
                                 if source_is_reader_write_target and target_changed else
                                 ('proposal_same_no_target_output_change' if not target_changed else
                                  'proposal_same_context_target_output_changed'))),
                        })
                    source_cf.append(entry)
                strict_chain = bool(retention_ok and got == v and own and L)
                source_value_causal = any(
                    x.get('legal_preimage') and x.get('reader_proposal_or_derivation_changed')
                    for x in source_cf)
                target_output_causal = any(
                    x.get('legal_preimage') and x.get('target_output_changed')
                    for x in source_cf)
                candidates.append({
                    'source_stage': i, 'source_producer': [p['producer'][0], p['producer'][1], p['producer'][2],
                                                          list(p['producer'][3]), [[list(wc), int(wv)] for wc, wv in p['producer'][4]]],
                    'source_coord': list(c), 'source_value': v,
                    'reader_stage': j,
                    'reader_map': [rk[0], rk[1], rk[2], list(rk[3]), [[list(wc), int(wv)] for wc, wv in rk[4]]],
                    'reader_actual_get_value': got,
                    'retention_boundary_values': retained_stages,
                    'retention_to_G_actual_read': retention_ok,
                    'reader_own_realized_material': own,
                    'reader_target_necessity_L': L,
                    'reader_target_necessary': bool(L),
                    'strict_retention_GET_own_L_chain': strict_chain,
                    'source_value_counterfactuals': source_cf,
                    'source_proposal_or_derivation_changed_for_some_alt': source_value_causal,
                    'target_output_changed_for_some_alt': target_output_causal,
                    'strict_chain_plus_source_derivation_causality': bool(strict_chain and source_value_causal),
                })
    # summary
    proposal_change_candidates = [x for x in candidates if x['source_proposal_or_derivation_changed_for_some_alt']]
    target_change_candidates = [x for x in candidates if x['target_output_changed_for_some_alt']]
    strict_candidates = [x for x in candidates if x['strict_retention_GET_own_L_chain']]
    full_source_candidates = [x for x in candidates if x['strict_chain_plus_source_derivation_causality']]
    result = {
        'schema': 'u1r-uh2-jcc1b-native10-product-provenance-v1',
        'status': 'ZERO_NATIVE_TRANSITION_ANALYSIS_OF_ARCHIVED_NATIVE10_ORIGINALS',
        'audit_context': 'AUD-1007-1010 next direction; no new native run; original run remains PASS/CONSUMED_NO_RETRY',
        'endpoint_files': {
            'boundary_files_sha256': [sha_bytes(x) for x in raw_bounds],
            'event_files_sha256': [sha_bytes(x) for x in raw_events],
            'start_digest': start_w.digest(), 'end_digest': end_w.digest(),
            'start_envelope_sha256': hashlib.sha256(start_w.checkpoint()).hexdigest(),
            'end_envelope_sha256': hashlib.sha256(end_w.checkpoint()).hexdigest(),
        },
        'events_input_age_gate_ledger': events_identity,
        'all_events_token_ABSENT_and_phase_identity': all(x['checkbox_all_input_age_gate_identity'] for x in events_identity),
        'machine_product_event_count': len(product_events),
        'external_input_material_production_event_count': 0,
        'product_events': [
            {'stage': x['stage'], 'coord': list(x['coord']), 'value': x['value'], 'pre_G': x['pre_G'],
             'producer': [x['producer'][0], x['producer'][1], x['producer'][2], list(x['producer'][3]),
                          [[list(k), int(v)] for k, v in x['producer'][4]]]}
            for x in product_events
        ],
        'baseline_stage_pure_recomputation': stage_records,
        'candidate_source_reader_chains': candidates,
        'summary': {
            'candidate_count': len(candidates),
            'strict_retention_GET_own_L_candidate_count': len(strict_candidates),
            'source_proposal_or_derivation_changed_candidate_count': len(proposal_change_candidates),
            'target_output_changed_candidate_count': len(target_change_candidates),
            'strict_chain_plus_source_derivation_causality_count': len(full_source_candidates),
            'strict_without_source_proposal_change_target_old_value_only_count': len(strict_candidates) - len(full_source_candidates),
            'strict_without_source_proposal_change_target_old_value_only_examples': [
                {'source_stage': x['source_stage'], 'source_coord': x['source_coord'], 'source_value': x['source_value'],
                 'reader_stage': x['reader_stage'], 'reader_map_actor_address': x['reader_map'][:2],
                 'classifications': [e.get('classification') for e in x['source_value_counterfactuals']]}
                for x in strict_candidates if not x['source_proposal_or_derivation_changed_for_some_alt']],
            'strict_chain_plus_source_derivation_causality_examples': [
                {'source_stage': x['source_stage'], 'source_coord': x['source_coord'], 'source_value': x['source_value'],
                 'reader_stage': x['reader_stage'], 'reader_map_actor_address': x['reader_map'][:2],
                 'reader_actual_get_value': x['reader_actual_get_value'],
                 'reader_own_realized_material': x['reader_own_realized_material'],
                 'reader_target_necessity_L': x['reader_target_necessity_L'],
                 'source_counterfactual_alt_statuses': [e.get('classification') for e in x['source_value_counterfactuals']]}
                for x in full_source_candidates[:12]
            ],
        },
        'native_step_calls': len(forbidden),
        'scope': 'pure frozen-relation counterfactual of archived native originals; all actual phase inputs ABSENT; external construction of initial finite state remains distinct; not natural genealogy/recursive accumulation; no new native admission/budget',
    }
    OUT.write_text(json.dumps(result, sort_keys=True, indent=1) + '\n')
    print(json.dumps({'forbidden_calls': len(forbidden), 'products': len(product_events),
                      'stage_pure_match_count': sum(1 for x in stage_records if x['pure_rows_equal_boundary_after'] and x['pure_history_equal_boundary_after'] and x['pure_committed_equal_event_committed']),
                      'candidates': len(candidates), 'strict_candidates': len(strict_candidates),
                      'proposal_change_candidates': len(proposal_change_candidates),
                      'target_change_candidates': len(target_change_candidates),
                      'full_source_causal_candidates': len(full_source_candidates),
                      'full_examples': [(x['source_stage'], x['source_coord'], x['source_value'], x['reader_stage'], x['reader_map'][:2], x['reader_target_necessity_L']) for x in full_source_candidates[:10]],
                      'all_phase_identity': all(x['checkbox_all_input_age_gate_identity'] for x in events_identity)}, sort_keys=True))

if __name__ == '__main__':
    sys.setprofile(guard)
    try: main()
    finally: sys.setprofile(None)
