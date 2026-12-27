#!/usr/bin/env python3
"""Zero-native-transition RSO-1 successor-frontier analysis of archived JCC1b native10 derived offers."""
import gzip, hashlib, json, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / 'bases/U1-R/src'))
from u1r import state as st, relations as rel
from u1r import unified_basis_v1 as ub, unified_history_v2 as uh

RUN = ROOT / 'artifacts/U1_R_UNIFIED/unified_history_v2/jcc1b_native10_run'
OUT = HERE / 'jcc1b_rso1_successor_frontier_result.json'

forbidden = []
def guard(frame, event, arg):
    if event == 'call':
        n = frame.f_code.co_name; f = frame.f_code.co_filename
        if '/u1r/' in f and (n in {'step','step_uh2','prepare','physical','advance_state','advance_uh2','evolve','_evolve_uh2','_successor'} or n.startswith(('step_','advance_','evolve','_evolve'))):
            forbidden.append(n); raise RuntimeError('forbidden native entry ' + n)

def ek(r): return (int(r.actor), int(r.address), r.kind, tuple(int(x) for x in r.word))
def pk(r): return ek(r) + (tuple((tuple(int(x) for x in k), int(v)) for k, v in r.writes),)

def main():
    raw_b = [gzip.decompress((RUN / ('boundary_%02d.json.gz' % i)).read_bytes()) for i in range(11)]
    raw_e = [gzip.decompress((RUN / ('event_%02d.json.gz' % i)).read_bytes()) for i in range(1, 11)]
    bdoc = [json.loads(x) for x in raw_b]; ev = [json.loads(x) for x in raw_e]
    bounds = []
    for doc in bdoc:
        w = doc['image']['world']; b = w['base']
        bounds.append({'rows': tuple(tuple(int(x) for x in r) for r in b['rows']),
                       'history': tuple(tuple(int(x) for x in r) for r in w['history']),
                       'tick': int(b['tick']), 'cursor': int(b['cursor']), 'credit': int(b['credit']),
                       'tape': tuple(int(x) for x in b['tape'])})
    stage_records = []
    expr_first_seen = {}; prop_first_seen = {}
    offers_by_stage = []
    for s in range(10):
        G = bounds[s]['rows']; H = bounds[s]['history']
        active = tuple(i for i, r in enumerate(G) if r[st.S] in (2, 3)); occ = tuple(i for i, r in enumerate(G) if r[st.S])
        offers = [r for j in active for a in range(0, 92, 4)
                  if (r := rel.derive(G, j, a, s, occ, active)) is not None]
        offers_by_stage.append(offers)
        for r in offers:
            expr_first_seen.setdefault(ek(r), s)
            prop_first_seen.setdefault(pk(r), s)
        writes = []
        for r in offers:
            for k, v in r.writes:
                writes.append({'offer': [int(r.actor), int(r.address), r.kind, list(r.word)],
                               'target': [int(k[0]), int(k[1])], 'value': int(v),
                               'current_G': int(G[k[0]][k[1]])})
        new_expr = sorted([list(e) for e, ss in expr_first_seen.items() if ss == s])
        new_prop = sorted([[[k[0], k[1], k[2], list(k[3])], [[list(c), int(v)] for c, v in k[4]]]
                           for e, ss in prop_first_seen.items() if ss == s for k in [e]])
        stage_records.append({
            'stage': s, 'tick': s, 'offers_count': len(offers),
            'offer_expressions': [[int(r.actor), int(r.address), r.kind, list(r.word)] for r in offers],
            'write_proposals': writes,
            'new_expression_identities_first_seen': new_expr,
            'new_proposal_identities_first_seen': new_prop,
            'committed_event_expressions': [[int(r['actor']), int(r['address']), r['kind'], list(r['word'])]
                                            for r in ev[s]['committed_participating']],
        })
    # suffix coordinate closure at stages6..9
    suffix = [stage_records[s] for s in range(6, 10)]
    by_coord = {}
    for x in suffix:
        for w in x['write_proposals']:
            t = tuple(w['target']); by_coord.setdefault(t, set()).add(w['value'])
    coord_map = {('%d,%d' % k): sorted(v) for k, v in sorted(by_coord.items())}
    new_expr_after5 = sorted([[k[0], k[1], k[2], list(k[3])] for k, ss in expr_first_seen.items() if ss > 5])
    new_prop_after5 = sorted([[[e[0], e[1], e[2], list(e[3])], [[list(c), int(v)] for c, v in e[4]]]
                              for e, ss in prop_first_seen.items() if ss > 5])
    nonzero_p0_writes = []
    for x in suffix:
        for w in x['write_proposals']:
            if tuple(w['target']) == (0, 2) and w['value'] != 0:
                nonzero_p0_writes.append(x['stage'])
                break
    # exact ZERO0 effective-read key coordinates (from frozen derive at any suffix stage where exact)
    zero0_eff_keys = set()
    for s in range(6, 10):
        G = bounds[s]['rows']; active = tuple(i for i, r in enumerate(G) if r[st.S] in (2, 3)); occ = tuple(i for i, r in enumerate(G) if r[st.S])
        r0 = rel.derive(G, 0, 4, s, occ, active)
        if (r0 is not None and r0.kind == 'ZERO0' and tuple(int(x) for x in r0.word) == (1, 0, 2, 2)
                and tuple((tuple(int(x) for x in k), int(v)) for k, v in r0.writes) == (((0, 2), 0),)):
            zero0_eff_keys |= set(uh._effective_reads(r0))
    changing_eff_writes = []
    for x in suffix:
        for w in x['write_proposals']:
            if tuple(w['target']) in zero0_eff_keys and w['value'] != w['current_G']:
                changing_eff_writes.append({'stage': x['stage'], 'offer': w['offer'], 'target': w['target'],
                                            'value': w['value'], 'current_G': w['current_G']})
    # finite closure consequence for any subset of suffix offers (ignoring eligibility/conflict order):
    # only writes targets coords; P0 only0, field12 only1, field9 in{0,2}
    local_closure = {
        'suffix_target_coords_with_offer_write_values': coord_map,
        'only_target_coords_are_P0_field9_field12': sorted(by_coord.keys()) == [(0, 2), (0, 9), (0, 12)],
        'P0_all_offers_write_value_0': coord_map.get('0,2') == [0],
        'field12_all_offers_write_value_1': coord_map.get('0,12') == [1],
        'field9_all_offers_write_values_0_or_2': coord_map.get('0,9') == [0, 2],
        'descriptive_target_coordinate_closure_P0_zero_field12_one_field9_0_or_2': bool(
            coord_map.get('0,2') == [0] and coord_map.get('0,12') == [1] and coord_map.get('0,9') == [0, 2]
            and sorted(by_coord.keys()) == [(0, 2), (0, 9), (0, 12)]),
        'closure_proof_inherited_from_audit': 'AUD-1029 conditional induction over arbitrary legal H masks; not inferred from hardcoded booleans',
        'word_cells13_16_not_written_by_any_suffix_offer': all(tuple(w['target']) not in {(0, 13), (0, 14), (0, 15), (0, 16)}
                                                              for x in suffix for w in x['write_proposals']),
        'scope': 'pointwise target-value closure of all real derived offers at stages6-9 in archived preimages; arbitrary offer subsets cannot write any coordinate outside listed targets; not a claim of future period/global impossibility or legal-run proof',
    }
    rso1 = {
        'new_expression_identities_after_stage5': new_expr_after5,
        'new_proposal_identities_after_stage5': new_prop_after5,
        'nonzero_P0_supplier_offer_stages_after_stage5': nonzero_p0_writes,
        'offers_changing_exact_ZERO0_eff_after_stage5': changing_eff_writes,
        'exact_ZERO0_eff_keys': [list(k) for k in sorted(zero0_eff_keys)],
        'archived_suffix_has_non_self_supplier_for_new_P0_nonzero_state': bool(nonzero_p0_writes),
        'archived_suffix_has_new_expression_or_proposal_after_stage5': bool(new_expr_after5 or new_prop_after5),
        'descriptive_archived_suffix_successor_frontier_open': bool(new_expr_after5 or new_prop_after5 or nonzero_p0_writes or changing_eff_writes),
        'scope': 'finite archived suffix derived-offer domain descriptive fields; conditional closure proof for arbitrary history masks is AUD-1029, not a hardcoded boolean; does not prove other inputs/states/constructions cannot form successors',
    }
    result = {
        'schema': 'u1r-uh2-jcc1b-rso1-successor-frontier-v1',
        'status': 'ZERO_NATIVE_TRANSITION_ARCHIVED_ANALYSIS',
        'start_end_boundary_metadata_NOT_digests': [bounds[0], bounds[-1]],
        'start_boundary_world_digest': uh.restore_uh2(raw_b[0]).digest(),
        'end_boundary_world_digest': uh.restore_uh2(raw_b[-1]).digest(),
        'start_boundary_checkpoint_sha256': hashlib.sha256(uh.restore_uh2(raw_b[0]).checkpoint()).hexdigest(),
        'end_boundary_checkpoint_sha256': hashlib.sha256(uh.restore_uh2(raw_b[-1]).checkpoint()).hexdigest(),
        'stage_offer_records': stage_records,
        'distinct_offer_expression_count': len(expr_first_seen),
        'distinct_offer_proposal_count': len(prop_first_seen),
        'suffix_local_target_closure': local_closure,
        'RSO1_successor_frontier': rso1,
        'summary': {
            'offer_counts_all_stages': [x['offers_count'] for x in stage_records],
            'distinct_expression_count': len(expr_first_seen),
            'distinct_proposal_count': len(prop_first_seen),
            'suffix_target_values': coord_map,
            'new_expressions_after5': new_expr_after5,
            'new_proposals_after5': new_prop_after5,
            'nonzero_P0_supplier_stages_after5': nonzero_p0_writes,
            'changing_eff_offers_after5_count': len(changing_eff_writes),
            'descriptive_archived_suffix_successor_frontier_open': bool(new_expr_after5 or new_prop_after5 or nonzero_p0_writes or changing_eff_writes),
            'conditional_row_invariance_proof_scope': 'AUD-1029 finite proof for fixed archived rows/ABSENT/lifecycle; not universal input/construct impossibility',
        },
        'native_step_calls': len(forbidden),
        'scope': 'A zero-transition frontier calculation on archived originals; next work must construct a new minimal-unit composition with a non-self endogenous supplier that creates a nonabsorbing target/writable support and a successor expression with actual consumed output; no new native admission/budget; all prior limits kept',
    }
    OUT.write_text(json.dumps(result, sort_keys=True, indent=1) + '\n')
    print(json.dumps({'forbidden_calls': len(forbidden), 'offer_counts': [x['offers_count'] for x in stage_records],
                      'distinct_expr': len(expr_first_seen), 'distinct_prop': len(prop_first_seen),
                      'suffix_targets': coord_map, 'new_expr_after5': new_expr_after5,
                      'new_prop_after5': new_prop_after5, 'nonzeroP0_after5': nonzero_p0_writes,
                      'changing_eff_count': len(changing_eff_writes)}, sort_keys=True))

if __name__ == '__main__':
    sys.setprofile(guard)
    try: main()
    finally: sys.setprofile(None)
