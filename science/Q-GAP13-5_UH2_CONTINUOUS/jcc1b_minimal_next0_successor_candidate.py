#!/usr/bin/env python3
"""Executable pure-relation candidate: relocate archived NEXT0 word into actor1 addr4 at boundary5 to open closed suffix frontier. Zero native transitions."""
import gzip, hashlib, json, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / 'bases/U1-R/src'))
from u1r import state as st, relations as rel, physics, resources
from u1r import unified_basis_v1 as ub, unified_history_v2 as uh
from u1r.combination_v1 import _latent_history, HistoryWorld

RUN = ROOT / 'artifacts/U1_R_UNIFIED/unified_history_v2/jcc1b_native10_run'
OUT = HERE / 'jcc1b_minimal_next0_successor_candidate_result.json'
START_DIGEST = '397143baa2b3cf51476d8dbbdc7b98353e5f3cca37caa197a8040c0f8c15cad3'
END_DIGEST = 'c1d9a071179df9763dda5b753c4a6fcb495c5826981c6426acbcd231de9aee3f'

forbidden = []
def guard(frame, event, arg):
    if event == 'call':
        n = frame.f_code.co_name; f = frame.f_code.co_filename
        if '/u1r/' in f and (n in {'step','step_uh2','prepare','physical','advance_state','advance_uh2','evolve','_evolve_uh2','_successor'} or n.startswith(('step_','advance_','evolve','_evolve'))):
            forbidden.append(n); raise RuntimeError('forbidden native entry ' + n)

def k(r):
    return (int(r.actor), int(r.address), r.kind, tuple(int(x) for x in r.word),
            tuple((tuple(int(x) for x in c), int(v)) for c, v in r.writes))
def ekey(r):
    return (int(r.actor), int(r.address), r.kind, tuple(int(x) for x in r.word))
def desc_key(q):
    return [q[0], q[1], q[2], list(q[3]), [[list(c), int(v)] for c, v in q[4]]]

def load_boundary(i):
    raw = gzip.decompress((RUN / ('boundary_%02d.json.gz' % i)).read_bytes())
    w = json.loads(raw)['image']['world']; b = w['base']
    return (tuple(tuple(int(x) for x in r) for r in b['rows']),
            tuple(tuple(int(x) for x in r) for r in w['history']),
            int(b['tick']), int(b['cursor']), int(b['credit']), tuple(int(x) for x in b['tape']), raw)

def stage_pure(X, H, tick, token=st.ABSENT, remove_pred=None):
    active = tuple(i for i, r in enumerate(X) if r[st.S] in (2, 3)); occ = tuple(i for i, r in enumerate(X) if r[st.S])
    rows = X
    if token != st.ABSENT:
        for j in active: rows = physics.input_one(rows, j, token, active)
    for j in occ: rows, _ = physics.age_one(rows, j, tick, occ)
    gates = []
    for j in active:
        rows, gg = physics.gate_one(rows, j, active)
        if gg is not None: gates.append(list(gg))
    G = rows
    offers = [r for j in active for a in range(0, 92, 4) if (r := rel.derive(G, j, a, tick, occ, active)) is not None]
    delta = ub._delta_dict(H, G)
    Eall = [r for r in offers if r.writes and uh._effective_reads(r) & delta.keys()]
    E = [r for r in Eall if not (remove_pred is not None and remove_pred(r))]
    status = 'COMMIT'; Y = G; commit = (); comp = 0; blocked = []; rejected = ()
    if E:
        _, nm, nt, inv, rej, part, pv, conf, look, comp = ub._prepare_composition(G, E)
        blocked = sorted(set(nm) | set(nt) | set(inv)); rejected = rej
        Y, _, commit, _, _, _, _, _, status = ub._compose_ub1(G, part, pv, conf, look, tick)
    compare_cost = sum(1 + len(uh._effective_reads(r)) for r in offers)
    base_cost = resources.work_cost(active, occ, token, range(0, 92, 4))
    requested = base_cost + uh.FIXED_HISTORY_COST + uh.LATENT_RETENTION_COST + compare_cost + comp
    if requested > st.GRANT: status = 'CREDIT_REJECT'; Y = G; commit = ()
    clear = frozenset(x for r in commit for x in uh._effective_reads(r) if x in delta)
    Hn, _ = _latent_history(H, G, delta, clear)
    occ_after = tuple(i for i, r in enumerate(G) if r[st.S])
    reads = {}; writes = {}; realized = {}
    mat = [[j, kk, int(G[j][kk]), int(Y[j][kk])] for j in range(3) for kk in range(9, 101) if int(G[j][kk]) != int(Y[j][kk])]
    ctrl = [[j, kk, int(G[j][kk]), int(Y[j][kk])] for j in range(3) for kk in range(9) if int(G[j][kk]) != int(Y[j][kk])]
    for rr in commit:
        tr = {}; rk = k(rr)
        rel.derive(G, rr.actor, rr.address, tick, occ_after, active, audit=tr)
        reads[rk] = [[list(c), int(v)] for c, v in tr.get('consumed', ())]
        writes[rk] = [[list(c), int(v)] for c, v in rr.writes]
        real = []
        for c, v in writes[rk]:
            c = (c[0], c[1])
            if 9 <= c[1] < 101 and int(Y[c[0]][c[1]]) == int(v) and int(G[c[0]][c[1]]) != int(v):
                real.append({'coord': list(c), 'pre_G': int(G[c[0]][c[1]]), 'value': int(v)})
        realized[rk] = real
    return Y, Hn, {
        'tick': tick, 'token': int(token), 'status': status, 'requested_cost': int(requested),
        'within_GRANT': bool(status == 'COMMIT' and requested <= st.GRANT), 'blocked_count': len(blocked),
        'rejected_count': len(rejected), 'gate_events': gates,
        'committed_maps': [desc_key(k(r)) for r in commit],
        'expressions': [list(ekey(r)) for r in commit],
        'material_changes_vs_G': mat, 'control_changes_vs_G': ctrl,
        'realized_by_map': {repr(kk): vv for kk, vv in realized.items()},
        'reads': {repr(kk): vv for kk, vv in reads.items()},
        'writes': {repr(kk): vv for kk, vv in writes.items()},
    }

def main():
    b5 = load_boundary(5); b3 = load_boundary(3)
    assert uh.restore_uh2(load_boundary(0)[6]).digest() == START_DIGEST
    assert uh.restore_uh2(load_boundary(10)[6]).digest() == END_DIGEST
    X5, H5, tick5, cursor5, credit5, tape5, _ = b5
    X3, H3, tick3, cursor3, credit3, tape3, _ = b3
    source_word = list(X3[0][13:17])
    assert source_word == [1, 0, 2, 0], source_word  # archived NEXT0 word at boundary3 actor0 addr4
    # candidate: relocate this existing archived word to actor1 addr4 fields13..16; all else boundary5 unchanged
    Xlist = [list(r) for r in X5]
    original_row1_word = list(Xlist[1][13:17])
    Xlist[1][13:17] = source_word
    Xc = tuple(tuple(r) for r in Xlist)
    # new experiment identity checkpoint at boundary5 state with constructed unit; no native step
    base_w = st.World('unified', Xc, tick5, tape5, cursor5, credit5)
    uw = uh.UH2World(HistoryWorld(base_w, H5))
    cp = uw.checkpoint()
    # prefix expression repertoire from archived native 0..9 all derived offers
    prefix_expr = set()
    for s in range(10):
        Xs, Hs, ticks, _, _, _, _ = load_boundary(s)
        active = tuple(i for i, r in enumerate(Xs) if r[st.S] in (2, 3)); occ = tuple(i for i, r in enumerate(Xs) if r[st.S])
        for j in active:
            for a in range(0, 92, 4):
                r = rel.derive(Xs, j, a, ticks, occ, active)
                if r is not None: prefix_expr.add(ekey(r))
    # deterministic pure horizon 5 (existing tape remaining tokens from cursor5 to cursor10, no extension)
    horizon = len(tape5) - cursor5
    def run(X0, H0, mode, n=horizon):
        X, H = X0, H0; stages = []; states = []
        pred = None
        if mode == 'cut_supplier':
            pred = lambda r: int(r.actor) == 1 and int(r.address) == 4 and r.kind == 'NEXT0'
        elif mode == 'cut_consumer_old1':
            pred = lambda r: int(r.actor) == 1 and int(r.address) == 48 and r.kind == 'WRITE'
        elif mode == 'cut_both':
            pred = lambda r: ((int(r.actor) == 1 and int(r.address) == 4 and r.kind == 'NEXT0') or
                              (int(r.actor) == 1 and int(r.address) == 48 and r.kind == 'WRITE'))
        for i in range(n):
            Y, Hn, rec = stage_pure(X, H, tick5 + i, st.ABSENT, pred)
            stages.append(rec); states.append((Y, Hn)); X, H = Y, Hn
        return stages, states
    cand_stages, cand_states = run(Xc, H5, 'baseline')
    base_stages, base_states = run(X5, H5, 'baseline')
    cutS_stages, cutS_states = run(Xc, H5, 'cut_supplier')
    cutC_stages, cutC_states = run(Xc, H5, 'cut_consumer_old1')
    cutB_stages, cutB_states = run(Xc, H5, 'cut_both')
    # candidate new expressions and material fields outside archived suffix closed set
    suffix_closed = {(0, 2), (0, 9), (0, 12)}
    new_expr = []; new_fields = []; nonzero_p0_actor1 = []
    for i, stg in enumerate(cand_stages):
        for e in stg['expressions']:
            et = tuple((e[0], e[1], e[2], tuple(e[3])))
            if et not in prefix_expr and [e[0], e[1], e[2], e[3]] not in new_expr:
                new_expr.append([e[0], e[1], e[2], e[3]])
        for mc in stg['material_changes_vs_G']:
            c = (mc[0], mc[1])
            if c not in suffix_closed and [mc[0], mc[1], mc[2], mc[3]] not in new_fields:
                new_fields.append([mc[0], mc[1], mc[2], mc[3]])
        P0_1 = int(cand_states[i][0][1][st.P0])
        if P0_1 != 0: nonzero_p0_actor1.append([i, P0_1])
    # actual GET reader edges from changed prior material/control support to new/old expressions (bounded)
    edges = []
    for i in range(1, len(cand_stages)):
        prev_mat = {(x[0], x[1]) for x in cand_stages[i - 1]['material_changes_vs_G']}
        prev_ctrl = {(x[0], x[1]) for x in cand_stages[i - 1]['control_changes_vs_G']}
        prev = prev_mat | prev_ctrl
        if not prev: continue
        for mk in cand_stages[i]['committed_maps']:
            kk = (mk[0], mk[1], mk[2], tuple(mk[3]), tuple((tuple(c), int(v)) for c, v in mk[4]))
            got = {tuple(c) for c, v in cand_stages[i]['reads'].get(repr(kk), [])}
            ov = sorted(prev & got)
            if ov:
                edges.append({'stage': i, 'reader': [mk[0], mk[1], mk[2], mk[3]],
                              'previous_changed_support_coords': [list(c) for c in ov],
                              'reader_realized_material': cand_stages[i]['realized_by_map'].get(repr(kk), [])})
    # old actor1 addr48 reader uses P0 actor1 as target selector; record producer->consumer causal cut contrasts
    def mat_fields(stages):
        return sorted({(x[0], x[1]) for stg in stages for x in stg['material_changes_vs_G']})
    def ctrl_changes(stages):
        return [stg['control_changes_vs_G'] for stg in stages]
    candidate_identity = {
        'schema': uw.image()['schema'], 'candidate_id': uh.CANDIDATE_ID,
        'base_boundary': 5, 'base_world_digest': None if False else 'boundary5_original_rows_history_except_patch',
        'patched_slot_address': 'actor1 addr4 fields13..16',
        'source_word': source_word,
        'source_word_origin': 'archived native boundary_03 actor0 addr4 fields13..16 NEXT0 word1020; relocated to actor1 addr4',
        'original_actor1_word_at_patch': original_row1_word,
        'rows_controls_history_tick_cursor_credit_tape_else': 'unchanged from archived boundary5',
        'new_checkpoint_world_digest': uw.digest(),
        'new_checkpoint_sha256': hashlib.sha256(cp).hexdigest(),
        'new_checkpoint_restore_matches': uh.restore_uh2(cp).digest() == uw.digest(),
        'complete_checkpoint_image': uw.image(),
        'constructed_not_natural_or_seedless': True,
        'initial_delta_support_is_constructed_patch_and_disclosed': True,
    }
    rso2 = {
        'supplier_non_self_distinct_expression': 'actor1 addr4 NEXT0 word1020 vs consumer actor1 addr48 WRITE0202 (distinct locus/address/kind/writes)',
        'supplier_changes_consumer_target_precondition': bool(nonzero_p0_actor1),
        'P0_actor1_values_nonzero_by_stage': nonzero_p0_actor1,
        'new_material_fields_outside_archived_suffix_closed_set': new_fields,
        'new_expressions_outside_archived_prefix_repertoire': new_expr,
        'reader_edges_from_previous_changed_support': edges,
        'candidate_material_changing_stages': [i for i, s in enumerate(cand_stages) if s['material_changes_vs_G']],
        'candidate_control_changing_stages': [i for i, s in enumerate(cand_stages) if s['control_changes_vs_G']],
        'new_expression_actual_control_output_observed': any(e[2] == 'LOAD' for e in new_expr),
        'full_recursive_successor_new_material_from_new_expression_proven': False,
        'scope': 'constructed finite candidate opens closed suffix target/expression frontier; actor0 LOAD successor changes control R0; no claim natural origin or recursive accumulation; needs D review',
    }
    result = {
        'schema': 'u1r-uh2-jcc1b-minimal-next0-successor-candidate-v1',
        'status': 'ZERO_NATIVE_TRANSITION_PURE_CONSTRUCTED_CANDIDATE',
        'construction': candidate_identity,
        'candidate_trajectory_stages': cand_stages,
        'candidate_states_final_rows_history': {
            'final_rows': [list(r) for r in cand_states[-1][0]],
            'final_history': [list(r) for r in cand_states[-1][1]],
        },
        'baseline_boundary5_unpatched_stages': base_stages,
        'negative_controls': {
            'cut_supplier_actor1_next0': {'material_fields': mat_fields(cutS_stages), 'stages_material': [i for i,s in enumerate(cutS_stages) if s['material_changes_vs_G']], 'final_rows_equal_baseline_original_boundary5': cutS_states[-1][0] == base_states[-1][0]},
            'cut_consumer_old_actor1_writer': {'material_fields': mat_fields(cutC_stages), 'stages_material': [i for i,s in enumerate(cutC_stages) if s['material_changes_vs_G']]},
            'cut_both': {'material_fields': mat_fields(cutB_stages), 'stages_material': [i for i,s in enumerate(cutB_stages) if s['material_changes_vs_G']]},
            'all_arms_commit_q_legal_within_GRANT': all(s['status'] == 'COMMIT' and s['within_GRANT'] and s['blocked_count'] == 0
                                                          for arm in (cand_stages, base_stages, cutS_stages, cutC_stages, cutB_stages) for s in arm),
            'candidate_new_fields_lost_when_cutting_supplier': sorted(set((x[0], x[1]) for x in new_fields) - set(mat_fields(cutS_stages))),
            'candidate_new_fields_lost_when_cutting_consumer': sorted(set((x[0], x[1]) for x in new_fields) - set(mat_fields(cutC_stages))),
        },
        'RSO2_evaluation': rso2,
        'summary': {
            'horizon_steps': horizon,
            'candidate_stage_count': len(cand_stages),
            'candidate_requests_costs': [s['requested_cost'] for s in cand_stages],
            'candidate_all_commit_within_GRANT': all(s['status'] == 'COMMIT' and s['within_GRANT'] for s in cand_stages),
            'candidate_material_fields_changed_union': mat_fields(cand_stages),
            'baseline_original_boundary5_material_fields_changed_union': mat_fields(base_stages),
            'new_material_fields': new_fields,
            'new_expressions': new_expr,
            'P0_actor1_nonzero_values': nonzero_p0_actor1,
            'closed_suffix_frontier_opened': bool(new_fields or new_expr or nonzero_p0_actor1),
            'full_recursive_accumulation_or_natural_origin_proven': False,
        },
        'native_step_calls': len(forbidden),
        'scope': 'pure relation-stage constructed executable candidate from archived word relocation; zero native transitions/budget/authorization; initial external construction and seed patch disclosed; full new successor material recursion not yet proven; independent D review required before any native test',
    }
    OUT.write_text(json.dumps(result, sort_keys=True, indent=1) + '\n')
    print(json.dumps({'forbidden_calls': len(forbidden), 'horizon': horizon,
                      'candidate_costs': result['summary']['candidate_requests_costs'],
                      'all_legal': result['negative_controls']['all_arms_commit_q_legal_within_GRANT'],
                      'cand_mats': result['summary']['candidate_material_fields_changed_union'],
                      'base_mats': result['summary']['baseline_original_boundary5_material_fields_changed_union'],
                      'new_fields': new_fields, 'new_expr': new_expr, 'p0_1': nonzero_p0_actor1,
                      'cutS_fields': mat_fields(cutS_stages), 'cutC_fields': mat_fields(cutC_stages),
                      'closed_open': result['summary']['closed_suffix_frontier_opened']}, sort_keys=True))

if __name__ == '__main__':
    sys.setprofile(guard)
    try: main()
    finally: sys.setprofile(None)
