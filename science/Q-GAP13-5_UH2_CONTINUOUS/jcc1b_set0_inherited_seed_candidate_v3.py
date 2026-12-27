#!/usr/bin/env python3
"""Executable patch-delta-zero, inherited-seed-dependent constructed candidate: initial constant row0 field16=1 synced in X/H on archived boundary0; old history products activate SET0 control and downstream new material field31. Zero native transitions."""
import gzip, hashlib, json, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / 'bases/U1-R/src'))
from u1r import state as st, relations as rel, physics, resources
from u1r import unified_basis_v1 as ub, unified_history_v2 as uh
from u1r.combination_v1 import _latent_history, HistoryWorld

RUN = ROOT / 'artifacts/U1_R_UNIFIED/unified_history_v2/jcc1b_native10_run'
OUT = HERE / 'jcc1b_set0_inherited_seed_candidate_v3_result.json'
START_DIGEST = '397143baa2b3cf51476d8dbbdc7b98353e5f3cca37caa197a8040c0f8c15cad3'

forbidden = []
def guard(frame, event, arg):
    if event == 'call':
        n = frame.f_code.co_name; f = frame.f_code.co_filename
        if '/u1r/' in f and (n in {'step','step_uh2','prepare','physical','advance_state','advance_uh2','evolve','_evolve_uh2','_successor'} or n.startswith(('step_','advance_','evolve','_evolve'))):
            forbidden.append(n); raise RuntimeError('forbidden native entry ' + n)

def dkey(r):
    return (int(r.actor), int(r.address), r.kind, tuple(int(x) for x in r.word),
            tuple((tuple(int(x) for x in k), int(v)) for k, v in r.writes))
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
        tr = {}; rk = dkey(rr)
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
        'tick': tick, 'status': status, 'requested_cost': int(requested),
        'within_GRANT': bool(status == 'COMMIT' and requested <= st.GRANT),
        'blocked_count': len(blocked), 'rejected_count': len(rejected), 'gate_events': gates,
        'committed_maps': [desc_key(dkey(r)) for r in commit],
        'expressions': [[int(r.actor), int(r.address), r.kind, list(r.word)] for r in commit],
        'material_changes_vs_G': mat, 'control_changes_vs_G': ctrl,
        'realized_by_map': {repr(k): v for k, v in realized.items()},
        'reads': {repr(k): v for k, v in reads.items()},
        'writes': {repr(k): v for k, v in writes.items()},
    }

def main():
    X0, H0, tick0, cursor0, credit0, tape0, raw0 = load_boundary(0)
    assert uh.restore_uh2(raw0).digest() == START_DIGEST
    assert X0[0][13] == 1 and X0[0][16] == 0
    assert H0[0][16] == 0
    # construct patch-delta-zero candidate (inherited seed remains): set row0 field16=1 in both X and H (no initial delta on this patch)
    Xl = [list(r) for r in X0]; Hl = [list(r) for r in H0]
    Xl[0][16] = 1; Hl[0][16] = 1
    Xc = tuple(tuple(r) for r in Xl); Hc = tuple(tuple(r) for r in Hl)
    base_w = st.World('unified', Xc, tick0, tape0, cursor0, credit0)
    uw = uh.UH2World(HistoryWorld(base_w, Hc)); cp = uw.checkpoint()
    horizon = len(tape0) - cursor0
    def run_with(Xstart, Hstart, pred=None, stage_pred=None):
        X, H = Xstart, Hstart; recs = []; states = []
        for i in range(horizon):
            pr = pred
            if stage_pred is not None:
                pr = stage_pred(i)
            Y, Hn, rec = stage_pure(X, H, tick0 + i, st.ABSENT, pr)
            recs.append(rec); states.append((Y, Hn)); X, H = Y, Hn
        return recs, states
    def run(pred=None):
        return run_with(Xc, Hc, pred)
    stages, states = run(None)
    # D AUD-1037 inherited seed controls and D AUD-1038/1039 corrections
    inherited_diffs = [[j, k, int(H0[j][k]), int(X0[j][k])] for j in range(3) for k in range(102)
                       if int(H0[j][k]) != int(X0[j][k])]
    def sync_h_controls(sync_first=False, sync_second=False):
        Hl2 = [list(r) for r in Hc]
        if sync_first: Hl2[1][2] = Xc[1][2]
        if sync_second: Hl2[2][2] = Xc[2][2]
        Hs = tuple(tuple(r) for r in Hl2)
        rr, ss = run_with(Xc, Hs)
        return rr, ss, Hs
    neg_seed = {}
    for name, first, second in (('keep_both', False, False), ('sync_row1_field2_P0', True, False),
                                 ('sync_row2_field2_P0', False, True), ('sync_both_inherited_controls', True, True)):
        rr, ss, Hs = sync_h_controls(first, second)
        initial_diffs = [[j, k, int(Hs[j][k]), int(Xc[j][k])] for j in range(3) for k in range(102) if Hs[j][k] != Xc[j][k]]
        assert len(initial_diffs) == 2 - int(first) - int(second)
        f31 = []
        for i, (YY, HH) in enumerate(ss):
            previous = Xc if i == 0 else ss[i - 1][0]
            if int(previous[0][31]) != 2 and int(YY[0][31]) == 2:
                f31.append(i)
        neg_seed[name] = {
            'initial_HX_diff_coords': initial_diffs,
            'field31_first_changed_to_2_stage': f31[0] if f31 else None,
            'field31_final_value': int(ss[-1][0][0][31]),
            'material_fields': sorted({(x[0], x[1]) for rec in rr for x in rec['material_changes_vs_G']}),
            'stages_with_any_commit': [i for i, rec in enumerate(rr) if rec['committed_maps']],
            'final_P0_row0': int(ss[-1][0][0][st.P0]),
            'all_legal': all(rec['status'] == 'COMMIT' and rec['within_GRANT'] and st.legal(Y, tick0+i) and st.legal(H, tick0+i) for i,(rec,(Y,H)) in enumerate(zip(rr,ss))),
        }
    # alternative patch field16=2 synced
    Xa = [list(r) for r in X0]; Ha = [list(r) for r in H0]; Xa[0][16] = 2; Ha[0][16] = 2
    ra, sa = run_with(tuple(tuple(r) for r in Xa), tuple(tuple(r) for r in Ha))
    alt_field16_2 = {
        'stage_material_fields': [(i, [(x[0], x[1], x[2], x[3]) for x in rec['material_changes_vs_G']])
                                  for i, rec in enumerate(ra) if rec['material_changes_vs_G']],
        'field31_present': any(x[1] == 31 for rec in ra for x in rec['material_changes_vs_G']),
        'field98_present': any(x[1] == 98 for rec in ra for x in rec['material_changes_vs_G']),
        'all_legal': all(rec['status'] == 'COMMIT' and rec['within_GRANT'] for rec in ra),
    }
    # stage1 only actor0 write cut then rederive stage2
    rw, sw = run_with(Xc, Hc, stage_pred=lambda ii: (lambda r: int(r.actor) == 0 and int(r.address) == 0 and r.kind == 'WRITE') if ii == 1 else None)
    stage1_wr_cut_stage2 = {
        'stage1_committed_maps': [e for e in rw[1]['committed_maps']],
        'stage2_material_changes': rw[2]['material_changes_vs_G'],
        'field31_stage2_value': int(sw[2][0][0][31]),
        'word1021_present_stage2': any(e[2] == 'SET0' and e[3] == [1, 0, 2, 1] for e in rw[2]['expressions']),
        'all_legal': all(rec['status'] == 'COMMIT' and rec['within_GRANT'] for rec in rw),
    }
    # SET0 preexisting offer at candidate initial X/H and word1021 operator identity
    act_init = tuple(i for i, r in enumerate(Xc) if r[st.S] in (2, 3)); occ_init = tuple(i for i, r in enumerate(Xc) if r[st.S])
    # direct frozen derive at addr4 candidate starting state
    r_init = rel.derive(Xc, 0, 4, tick0, occ_init, act_init)
    set0_preexisting = bool(r_init is not None and r_init.kind == 'SET0')
    # field31 readers from stages3..9
    f31_read_events = []
    for i, rec in enumerate(stages):
        for mk in rec['committed_maps']:
            kk = (mk[0], mk[1], mk[2], tuple(mk[3]), tuple((tuple(c), int(v)) for c, v in mk[4]))
            rv = rec['reads'].get(repr(kk), [])
            for c, v in rv:
                if c == [0, 31]:
                    f31_read_events.append({'stage': i, 'reader': [mk[0], mk[1], mk[2], mk[3]], 'read_value': v})
    # controls: cut old1/old2/both; cut SET0; cut new actor0 write
    cuts = {
        'cut_old1_actor1_addr48': lambda r: int(r.actor) == 1 and int(r.address) == 48 and r.kind == 'WRITE',
        'cut_old2_actor2_addr48': lambda r: int(r.actor) == 2 and int(r.address) == 48 and r.kind == 'WRITE',
        'cut_old_both': lambda r: int(r.actor) in (1, 2) and int(r.address) == 48 and r.kind == 'WRITE',
        'cut_new_SET0_actor0_addr4': lambda r: int(r.actor) == 0 and int(r.address) == 4 and r.kind == 'SET0',
        'cut_new_actor0_addr0_WRITE': lambda r: int(r.actor) == 0 and int(r.address) == 0 and r.kind == 'WRITE',
    }
    cut_results = {}
    for name, pred in cuts.items():
        recs, sts = run(pred)
        cut_results[name] = {
            'material_fields': sorted({(x[0], x[1]) for rec in recs for x in rec['material_changes_vs_G']}),
            'material_changing_stages': [(i, rec['material_changes_vs_G']) for i, rec in enumerate(recs) if rec['material_changes_vs_G']],
            'control_changing_stages': [(i, rec['control_changes_vs_G']) for i, rec in enumerate(recs) if rec['control_changes_vs_G']],
            'final_P0_row0': int(sts[-1][0][0][st.P0]),
            'final_row0_material_sample': [int(x) for x in sts[-1][0][0][9:35]],
            'all_legal': all(r['status'] == 'COMMIT' and r['within_GRANT'] and r['blocked_count'] == 0 for r in recs),
        }
    # new expressions relative archived original prefix offers
    prefix_expr = set()
    for bi in range(11):
        Xb, Hb, tb, _, _, _, _ = load_boundary(bi)
        active = tuple(i for i, r in enumerate(Xb) if r[st.S] in (2, 3)); occ = tuple(i for i, r in enumerate(Xb) if r[st.S])
        for j in active:
            for a in range(0, 92, 4):
                r = rel.derive(Xb, j, a, tb, occ, active)
                if r is not None: prefix_expr.add((int(r.actor), int(r.address), r.kind, tuple(int(x) for x in r.word)))
    new_expr = []
    for stg in stages:
        for e in stg['expressions']:
            et = (int(e[0]), int(e[1]), e[2], tuple(int(x) for x in e[3]))
            if et not in prefix_expr and e not in new_expr:
                new_expr.append(e)
    new_fields = []
    for stg in stages:
        for x in stg['material_changes_vs_G']:
            c = [x[0], x[1], x[2], x[3]]
            if (x[0], x[1]) not in {(0, 2), (0, 9), (0, 12)} and c not in new_fields:
                new_fields.append(c)
    # material coordinates actually changed in archived original native 10 run
    archived_native_fields = set()
    for bi in range(10):
        Xa, _, _, _, _, _, _ = load_boundary(bi)
        Xb_, _, _, _, _, _, _ = load_boundary(bi + 1)
        for j in range(3):
            for kk in range(9, 101):
                if Xa[j][kk] != Xb_[j][kk]:
                    archived_native_fields.add((j, kk))
    new_relative_archive = [x for x in new_fields if (x[0], x[1]) not in archived_native_fields]
    # direct product-trigger chain summary
    stage_summary = []
    for i, rec in enumerate(stages):
        P0s = [int(r[st.P0]) for r in states[i][0]]
        R0s = [int(r[st.R0]) for r in states[i][0]]
        stage_summary.append({'stage': i, 'status': rec['status'], 'cost': rec['requested_cost'],
                              'committed_maps': rec['committed_maps'],
                              'material_changes_vs_G': rec['material_changes_vs_G'],
                              'control_changes_vs_G': rec['control_changes_vs_G'],
                              'P0_after': P0s, 'R0_after': R0s})
    result = {
        'schema': 'u1r-uh2-jcc1b-set0-inherited-seed-candidate-v3-aud1041-1044',
        'status': 'ZERO_NATIVE_TRANSITION_PATCH_DELTA_ZERO_INHERITED_SEED_DEPENDENT',
        'construction': {
            'base_boundary': 0, 'base_world_digest': uh.restore_uh2(raw0).digest(),
            'base_checkpoint_sha256': hashlib.sha256(uh.restore_uh2(raw0).checkpoint()).hexdigest(),
            'changed_cell': 'actor0 field16 0 -> 1 in both X and H',
            'patch_source_value': 'existing archived ternary value 1 (e.g. boundary0 actor0 field13=1); no added cells/law/controls',
            'initial_patch_cell_X_H_values': [int(Xc[0][16]), int(Hc[0][16])],
            'inherited_initial_H_to_X_differences': inherited_diffs,
            'corrected_claim': 'patch cell itself has zero X-H difference, but original constructed boundary0 retains two inherited control H->X differences; not autonomous seed-free startup',
            'initial_patch_delta_at_cell_X_minus_H': int(Xc[0][16]) - int(Hc[0][16]),
            'initial_patch_delta_zero_by_H_sync': bool(Xc[0][16] != X0[0][16] and Hc[0][16] == Xc[0][16] and H0[0][16] == 0),
            'other_rows_controls_tape_tick_cursor_credit_history_unchanged': True,
            'new_checkpoint_world_digest': uw.digest(),
            'new_checkpoint_sha256': hashlib.sha256(cp).hexdigest(),
            'new_checkpoint_restore_matches': uh.restore_uh2(cp).digest() == uw.digest(),
            'complete_checkpoint_image': uw.image(),
        },
        'stage_summary': stage_summary,
        'new_expressions_outside_archived_prefix': new_expr,
        'new_material_fields_outside_closed_suffix': new_fields,
        'archived_native_material_fields_union': [list(c) for c in sorted(archived_native_fields)],
        'new_material_fields_outside_archived_native_material_repertoire': new_relative_archive,
        'controls': cut_results,
        'D_AUD1036_1040_corrections': {
            'inherited_seed_negative_controls': neg_seed,
            'SET0_word1011_preexisting_derived_at_candidate_initial_state': set0_preexisting,
            'SET0_word1011_at_initial_state': None if r_init is None else [int(x) for x in r_init.word],
            'word1021_same_SET0_operator_not_new_operator': True,
            'new_frozen_primitive_count': 0,
            'new_candidate_operator_kind_relative_to_archived_offers': ['SET0'],
            'stage1_actor0_WRITE_cut_then_stage2_rederive': stage1_wr_cut_stage2,
            'alternative_patch_field16_2_XH_synced': alt_field16_2,
            'field31_actual_reader_events_in_10_stages': f31_read_events,
            'field31_productively_consumed': False,
            'old_field9_cycle_preserved_beyond_stage0': False,
        },
        'all_candidate_stages_legal': all(r['status'] == 'COMMIT' and r['within_GRANT'] and r['blocked_count'] == 0 for r in stages),
        'patch_delta_zero': True,
        'inherited_seed_dependent_in_absent_window': True,
        'old_actors_products_required_for_SET0_computed_P0': {
            'baseline_P0_row0_final': int(states[-1][0][0][st.P0]),
            'cut_old1_P0_final': cut_results['cut_old1_actor1_addr48']['final_P0_row0'],
            'cut_old2_P0_final': cut_results['cut_old2_actor2_addr48']['final_P0_row0'],
            'cut_old_both_P0_final': cut_results['cut_old_both']['final_P0_row0'],
            'cut_SET0_material_fields': cut_results['cut_new_SET0_actor0_addr4']['material_fields'],
            'cut_actor0_WRITE_material_fields': cut_results['cut_new_actor0_addr0_WRITE']['material_fields'],
        },
        'scope_evaluation': {
            'machine_history_products_activate_preexisting_SET0_expression_with_inherited_startup_controls': True,
            'new_SET0_control_output_P0_22_consumed_by_actor0_WRITE_to_new_field31': True,
            'seed_free_autonomous_start_proven': False,
            'old_contributions_used_in_new_control_value': True,
            'old_phase_cycle_preserved_beyond_initial_contribution': False,
            'continuation_after_stage3_exhausts_empty_participants': all(not stg['committed_maps'] for stg in stages[4:]),
            'new_field31_subsequently_consumed_by_another_mechanism': False,
            'full_recursive_accumulation_or_natural_origin_proven': False,
            'note': 'candidate activates a preexisting SET0 using history products with inherited startup differences and new control-to-material downstream production; does not preserve later old cycle or recursive accumulation; constructed pure model, not native capability',
        },
        'native_step_calls': len(forbidden),
        'scope': 'finite constructed zero-native-transition candidate; initial one-cell constant change in X/H synced; no added cells/law/budget/authorization; requires independent D review before any native test',
    }
    OUT.write_text(json.dumps(result, sort_keys=True, indent=1) + '\n')
    print(json.dumps({'forbidden_calls': len(forbidden), 'all_legal': result['all_candidate_stages_legal'],
                      'checkpoint_digest': uw.digest(), 'checkpoint_sha': hashlib.sha256(cp).hexdigest(),
                      'costs': [r['requested_cost'] for r in stages],
                      'new_expr': new_expr, 'new_fields': new_fields,
                      'new_relative_archive': new_relative_archive,
                      'stage_mats': [(i, s['material_changes_vs_G']) for i, s in enumerate(stage_summary) if s['material_changes_vs_G']],
                      'stage_ctrl': [(i, s['control_changes_vs_G']) for i, s in enumerate(stage_summary) if s['control_changes_vs_G']],
                      'P0_final': states[-1][0][0][st.P0], 'cuts': {k: v['material_fields'] for k, v in cut_results.items()},
                      'P0_cuts': {k: v['final_P0_row0'] for k, v in cut_results.items()},
                      'empty_after4': all(not stg['committed_maps'] for stg in stages[4:])}, sort_keys=True))

if __name__ == '__main__':
    sys.setprofile(guard)
    try: main()
    finally: sys.setprofile(None)
