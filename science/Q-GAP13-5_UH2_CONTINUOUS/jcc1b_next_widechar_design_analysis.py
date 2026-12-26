#!/usr/bin/env python3
"""Zero-native-transition design analysis from actual JCC1b native endpoint with common widechar inputs."""
import gzip, hashlib, json, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / 'bases/U1-R/src'))
from u1r import state as st, relations as rel, physics, resources
from u1r import unified_basis_v1 as ub, unified_history_v2 as uh
from u1r.combination_v1 import _latent_history, HistoryWorld

ENDPOINT = ROOT / 'artifacts/U1_R_UNIFIED/unified_history_v2/jcc1b_native10_run/boundary_10.json.gz'
EVENT_DIR = ROOT / 'artifacts/U1_R_UNIFIED/unified_history_v2/jcc1b_native10_run'
OUT = HERE / 'jcc1b_next_widechar_design_result.json'
EXPECTED_ENDPOINT_DIGEST = 'c1d9a071179df9763dda5b753c4a6fcb495c5826981c6426acbcd231de9aee3f'
EXPECTED_ENDPOINT_SHA = 'c83874dd161d4fcb70e74d0b717b83fcd5aa5d4355d4a593ad15c98994472675'
TOKENS = [('ABSENT', st.ABSENT), ('Ming_26126', 26126), ('ASCII_65', 65)]

def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()

def key(r):
    return (int(r.actor), int(r.address), r.kind, tuple(int(x) for x in r.word),
            tuple((tuple(int(x) for x in k), int(v)) for k, v in r.writes))

def event_map_key(r):
    return (int(r['actor']), int(r['address']), r['kind'], tuple(int(x) for x in r['word']),
            tuple((tuple(int(x) for x in k), int(v)) for k, v in r['writes']))

forbidden = []
def guard(frame, event, arg):
    if event == 'call':
        name = frame.f_code.co_name
        fname = frame.f_code.co_filename
        if '/u1r/' in fname and (name in {'step', 'step_uh2', 'prepare', 'physical', 'advance_state', 'advance_uh2',
                                          'evolve', '_evolve_uh2', '_successor'} or name.startswith(('step_', 'advance_', 'evolve', '_evolve'))):
            forbidden.append(name)
            raise RuntimeError('forbidden native transition entry: ' + name)

def stage_pure(X, H, t, tok, remove_old=None):
    active = tuple(i for i, r in enumerate(X) if r[st.S] in (2, 3))
    occ = tuple(i for i, r in enumerate(X) if r[st.S])
    rows = X
    input_changes = []
    if tok != st.ABSENT:
        for j in active:
            rows = physics.input_one(rows, j, tok, active)
        input_changes = [[j, k, int(X[j][st.M + k]), int(rows[j][st.M + k])]
                         for j in range(st.C) for k in range(48)
                         if int(X[j][st.M + k]) != int(rows[j][st.M + k])]
    after_input = rows
    age_releases = []
    for j in occ:
        rows, kk = physics.age_one(rows, j, t, occ)
        age_releases.extend(kk)
    gates = []
    for j in active:
        rows, gg = physics.gate_one(rows, j, active)
        if gg is not None:
            gates.append(gg)
    offers = [r for j in active for a in range(0, 92, 4)
              if (r := rel.derive(rows, j, a, t, occ, active)) is not None]
    delta = ub._delta_dict(H, rows)
    eligible = [r for r in offers if r.writes and uh._effective_reads(r) & delta.keys()]
    if remove_old is not None:
        eligible = [r for r in eligible if not remove_old(r)]
    status = 'COMMIT'
    Y = rows
    commit = ()
    comp = 0
    blocked = []
    if eligible:
        _, nonmat, nontern, invalid, rejected, part, pvalues, conflicts, lookups, comp = ub._prepare_composition(rows, eligible)
        blocked = sorted(set(nonmat) | set(nontern) | set(invalid))
        Y, _, commit, _, _, _, _, _, status = ub._compose_ub1(rows, part, pvalues, conflicts, lookups, t)
    compare_cost = sum(1 + len(uh._effective_reads(r)) for r in offers)
    base_cost = resources.work_cost(active, occ, tok, range(0, 92, 4))
    requested = base_cost + uh.FIXED_HISTORY_COST + uh.LATENT_RETENTION_COST + compare_cost + comp
    raw_total = requested - comp
    if raw_total > st.GRANT or requested > st.GRANT:
        status = 'CREDIT_REJECT'; Y = rows; commit = ()
    clear = frozenset(k for r in commit for k in uh._effective_reads(r) if k in delta)
    Hn, retained = _latent_history(H, rows, delta, clear)
    mat_changes = [[j, k, int(rows[j][k]), int(Y[j][k])] for j in range(st.C)
                   for k in range(st.M, st.BORN) if int(rows[j][k]) != int(Y[j][k])]
    ctrl_changes = [[j, k, int(rows[j][k]), int(Y[j][k])] for j in range(st.C)
                    for k in range(0, st.M) if int(rows[j][k]) != int(Y[j][k])]
    # actual get reads and realized material writes per committed relation
    reads = {}; writes = {}
    occ_after = tuple(i for i, r in enumerate(rows) if r[st.S])
    for rr in commit:
        tr = {}
        rel.derive(rows, rr.actor, rr.address, t, occ_after, active, audit=tr)
        reads[key(rr)] = {tuple(int(x) for x in k) for k, _ in tr.get('consumed', ())}
        writes[key(rr)] = [(tuple(int(x) for x in k), int(v)) for k, v in rr.writes]
    return Y, Hn, {
        'tick': t, 'token': tok, 'status': status, 'requested_cost': requested,
        'within_GRANT': bool(status == 'COMMIT' and requested <= st.GRANT),
        'blocked_keys': [list(x) for x in blocked], 'input_changes_count': len(input_changes),
        'input_changes_sample': input_changes[:8], 'age_releases': age_releases, 'gate_events': len(gates),
        'offered_count': len(offers), 'eligible_count': len(eligible),
        'committed_map_keys': [list(k[:4]) + [k[4]] for k in (key(r) for r in commit)],
        'committed_maps': [{'actor': int(r.actor), 'address': int(r.address), 'kind': r.kind,
                            'word': list(r.word), 'writes': [[list(k), int(v)] for k, v in r.writes],
                            'reads': [[list(k), int(v)] for k, v in r.reads]} for r in commit],
        'material_changes': mat_changes, 'control_changes': ctrl_changes,
        'delta_keys': [list(x) for x in sorted(delta.keys())],
        'blocked_old_removed': bool(remove_old is not None and len(eligible) < len([1 for r in offers if r.writes and uh._effective_reads(r) & delta.keys()])),
        'reads': reads, 'writes': writes,
    }

def main():
    raw_gz = ENDPOINT.read_bytes()
    raw_cp = gzip.decompress(raw_gz)
    e = json.loads(raw_cp)
    img = e['image']['world']
    X0 = tuple(tuple(int(x) for x in r) for r in img['base']['rows'])
    H0 = tuple(tuple(int(x) for x in r) for r in img['history'])
    tick0 = int(img['base']['tick'])
    # verify endpoint digest via restored world
    ep_w = uh.restore_uh2(raw_cp)
    assert ep_w.digest() == EXPECTED_ENDPOINT_DIGEST
    assert hashlib.sha256(ep_w.checkpoint()).hexdigest() == EXPECTED_ENDPOINT_SHA
    # endpoint committed maps from actual native events
    end_maps = set()
    old_pred = lambda r: (int(r.actor) in (1, 2) and int(r.address) == 48
                          and tuple(int(x) for x in r.word) == (0, 2, 0, 2)
                          and tuple((tuple(int(x) for x in k), int(v)) for k, v in r.writes)
                          in {(((0, 9), 0),), (((0, 12), 1),)})
    for i in range(1, 11):
        ev = json.loads(gzip.decompress((EVENT_DIR / ('event_%02d.json.gz' % i)).read_bytes()))
        for r in ev.get('committed_participating', []):
            end_maps.add(event_map_key(r))
    # candidate extension: common alternating ABSENT / archived Ming token / archived ASCII token
    ext_tokens = [st.ABSENT, 26126, 26126, 65, st.ABSENT, 26126, 26126, 65]
    ext_names = ['ABSENT', 'Ming_26126', 'Ming_26126', 'ASCII_65'] * 2
    def run(cut_old=False):
        X, H = X0, H0
        stages = []; states = []; boundaries = []
        for i, tok in enumerate(ext_tokens):
            Y, Hn, rec = stage_pure(X, H, tick0 + i, tok, old_pred if cut_old else None)
            # realized new material production and next-stage reader edge computed after loop
            stages.append(rec); states.append((Y, Hn))
            X, H = Y, Hn
        return stages, states
    stages, states = run(False)
    cut_stages, cut_states = run(True)
    # distinguish endpoint maps: old exact maps vs new identities; realized changed material
    old_stages = []
    new_real = []
    reader_edges = []
    for i, rec in enumerate(stages):
        Y, H = states[i]
        X = states[i - 1][0] if i else X0
        for r in rec['committed_maps']:
            rk = (r['actor'], r['address'], r['kind'], tuple(r['word']),
                  tuple((tuple(k), v) for k, v in r['writes']))
            realized = []
            for coord, val in r['writes']:
                c = tuple(coord)
                if st.M <= c[1] < st.BORN and int(Y[c[0]][c[1]]) == val and int(X[c[0]][c[1]]) != val:
                    realized.append({'coord': list(c), 'pre': int(X[c[0]][c[1]]), 'value': val})
            if old_pred(type('R', (), {'actor': r['actor'], 'address': r['address'], 'word': tuple(r['word']),
                                       'writes': tuple((tuple(k), v) for k, v in r['writes'])})()):
                old_stages.append({'stage': i, 'map': r, 'realized_material': realized})
            if rk not in end_maps and not old_pred(type('R', (), {'actor': r['actor'], 'address': r['address'], 'word': tuple(r['word']),
                                                                    'writes': tuple((tuple(k), v) for k, v in r['writes'])})()):
                if realized:
                    new_real.append({'stage': i, 'map': r, 'realized_material': realized})
        # downstream actual-get consumption of previous stage material_change
        if i > 0 and stages[i - 1]['material_changes'] and stages[i]['material_changes']:
            prev = {(x[0], x[1]) for x in stages[i - 1]['material_changes']}
            readers = [r for r in stages[i]['committed_maps']
                       if prev & stages[i]['reads'].get((r['actor'], r['address'], r['kind'], tuple(r['word']),
                                                         tuple((tuple(k), v) for k, v in r['writes'])), set())]
            if readers:
                reader_edges.append({'from_stage': i - 1, 'to_stage': i,
                                     'previous_material_coords': [list(x) for x in sorted(prev)],
                                     'readers': [{'actor': r['actor'], 'address': r['address'], 'kind': r['kind'],
                                                  'word': r['word']} for r in readers]})
    # old-cut contrast
    cut_diffs = []
    for i in range(len(stages)):
        if states[i] != cut_states[i]:
            cut_diffs.append({
                'stage': i,
                'base_material_changes': stages[i]['material_changes'],
                'cut_material_changes': cut_stages[i]['material_changes'],
                'rows_equal': states[i][0] == cut_states[i][0],
                'history_equal': states[i][1] == cut_states[i][1],
            })
    # predicted boundary checkpoints from actual endpoint with extended tape (new experiment identity)
    tape_ext = tuple([st.ABSENT] * (10 - tick0)) if False else None
    # endpoint checkpoint already has tape length 10; append ext
    orig_tape = tuple(ep_w.base.tape)
    new_tape = orig_tape + tuple(ext_tokens)
    # new identity checkpoint before continuation
    base0 = st.World('unified', X0, tick0, new_tape, int(ep_w.base.cursor), int(ep_w.base.credit))
    uw0 = uh.UH2World(HistoryWorld(base0, H0))
    cp0 = uw0.checkpoint()
    new_ident = {
        'schema': uw0.image()['schema'], 'candidate_id': uh.CANDIDATE_ID,
        'initial_endpoint_world_digest': ep_w.digest(),
        'extended_tape_len': len(new_tape), 'new_tokens': ext_tokens,
        'new_tokens_names': ext_names, 'cursor': int(base0.cursor), 'tick': int(base0.tick),
        'credit': int(base0.credit), 'new_experiment_world_digest': uw0.digest(),
        'new_experiment_checkpoint_sha256': hashlib.sha256(cp0).hexdigest(),
        'new_experiment_checkpoint_image': uw0.image(),
        'new_experiment_restore_matches': uh.restore_uh2(cp0).digest() == uw0.digest(),
        'new_experiment_identity_distinct_from_natural_history': True,
    }
    pred_bounds = []
    tape = new_tape
    cur_w = uw0
    for i, (Y, Hn) in enumerate(states):
        # requested cost is in stages[i]; static successor credit = GRANT - charged (charged=requested if COMMIT)
        charged = stages[i]['requested_cost'] if stages[i]['status'] == 'COMMIT' else stages[i]['requested_cost']
        credit = int(st.GRANT) - int(charged)
        bw = st.World('unified', Y, tick0 + i + 1, tape, int(ep_w.base.cursor) + i + 1, credit)
        uw = uh.UH2World(HistoryWorld(bw, Hn))
        cp = uw.checkpoint()
        pred_bounds.append({'step': i + 1, 'tick': tick0 + i + 1, 'cursor': int(ep_w.base.cursor) + i + 1,
                            'credit': credit, 'world_digest': uw.digest(),
                            'checkpoint_sha256': hashlib.sha256(cp).hexdigest(),
                            'restore_matches': uh.restore_uh2(cp).digest() == uw.digest(),
                            'requested_cost': stages[i]['requested_cost'], 'token': int(ext_tokens[i])})
    result = {
        'schema': 'u1r-uh2-jcc1b-next-widechar-design-v1',
        'status': 'ZERO_TRANSITION_PURE_DESIGN_NOT_AUTHORIZED_NOT_RUN',
        'source_endpoint': {
            'path': str(ENDPOINT.relative_to(ROOT)), 'gzip_sha256': sha(ENDPOINT),
            'envelope_sha256': EXPECTED_ENDPOINT_SHA, 'world_digest': ep_w.digest(),
            'tick': tick0, 'cursor': int(ep_w.base.cursor), 'credit': int(ep_w.base.credit),
            'tape': [int(x) for x in ep_w.base.tape],
            'endpoint_committed_map_types': len(end_maps),
            'endpoint_old_exact_maps': [list(k) for k in sorted(end_maps) if k[0] in (1, 2) and k[1] == 48],
        },
        'extension_experiment': {
            'tape_extension_tokens': ext_tokens, 'tape_extension_names': ext_names,
            'window_steps': len(ext_tokens),
            'description': 'new experiment boundary appends explicit common ABSENT/Ming26126/ASCII65 tokens to actual endpoint; no cell/H edits; separate identity not natural continuation',
            'new_identity_checkpoint': new_ident,
            'predicted_boundary_summary': pred_bounds,
            'all_predicted_restore_matches': all(b['restore_matches'] for b in pred_bounds),
        },
        'pure_stage_results': {
            'baseline_stages': [dict(x, reads={repr(k): [list(c) for c in v] for k, v in x['reads'].items()},
                                     writes={repr(k): [[list(c), int(vv)] for c, vv in v] for k, v in x['writes'].items()})
                                for x in stages],
            'old_cut_stages': [dict(x, reads={repr(k): [list(c) for c in v] for k, v in x['reads'].items()},
                                    writes={repr(k): [[list(c), int(vv)] for c, vv in v] for k, v in x['writes'].items()})
                               for x in cut_stages],
            'all_stages_commit_q_legal_within_GRANT': all(s['status'] == 'COMMIT' and s['within_GRANT'] for s in stages + cut_stages),
            'material_changing_stage_count_baseline': sum(1 for s in stages if s['material_changes']),
            'baseline_complete_states_distinct': len(set((repr(a), repr(b)) for a, b in states)),
            'old_exact_realized_stage_records': old_stages,
            'new_relation_maps_realized_material': new_real,
            'new_reader_edges': reader_edges,
            'old_cut_state_diff_stages': [x['stage'] for x in cut_diffs],
            'old_cut_diff_details': cut_diffs,
            'nonperiodic_complete_states_in_window': len(set((repr(a), repr(b)) for a, b in states)) == len(states),
            'new_relation_realized_count': len(new_real),
            'downstream_reader_edge_count': len(reader_edges),
            'old_cut_changes_material_or_state': bool(cut_diffs),
        },
        'native_step_calls': len(forbidden),
        'authorization_status': 'NO_NATIVE_RUN_AUTHORIZED_THIS_ROUND; separate D admission and user one-shot authorization required before any future native step',
        'scope': 'pure frozen-relationship design only; external constructed endpoint/tape extension; no natural genealogy, no native run, no recursive accumulation proof; next native experiment needs separate preregistration/D/user authorization',
    }
    OUT.write_text(json.dumps(result, sort_keys=True, indent=1) + '\n')
    print(json.dumps({'ok': True, 'forbidden_calls': len(forbidden), 'endpoint_digest': ep_w.digest(),
                      'new_identity_digest': uw0.digest(), 'baseline_material_stages': sum(1 for s in stages if s['material_changes']),
                      'distinct_states': len(set((repr(a), repr(b)) for a, b in states)),
                      'old_cut_diff_stages': [x['stage'] for x in cut_diffs],
                      'new_real_count': len(new_real), 'reader_edges': len(reader_edges),
                      'all_legal': all(s['status'] == 'COMMIT' and s['within_GRANT'] for s in stages + cut_stages)}, sort_keys=True))

if __name__ == '__main__':
    sys.setprofile(guard)
    try:
        main()
    finally:
        sys.setprofile(None)
