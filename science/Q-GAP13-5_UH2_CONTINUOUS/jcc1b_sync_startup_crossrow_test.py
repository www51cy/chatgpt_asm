#!/usr/bin/env python3
"""A: synchronized-history startup test of the nine-cell cross-row candidate
under the two fixed archived legal scalar tokens (A=65, Ming=26126) plus
all-ABSENT. Pure frozen-helper projections, no native calls, no token search.
"""
from pathlib import Path
import hashlib, json, sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
SOURCE = HERE / 'jcc1b_synced_widechar_startup_analysis.py'
PREV = HERE / 'jcc1b_multirule_crossrow_feedback_analysis_result.json'
for path, digest in [
    (SOURCE, 'd9383b396ec4e61606b49e3e39136912cebe0434eae1e67453246b775eadab8b'),
    (PREV, '3b09ebef566feadd100c233d423c3635b7c35b69caba45f648106741cfe7fbca'),
]:
    assert hashlib.sha256(path.read_bytes()).hexdigest() == digest, path
prefix = SOURCE.read_text().split('sys.setprofile(guard)')[0]
assert len(SOURCE.read_text().split('sys.setprofile(guard)')) == 2
exec(compile(prefix, str(SOURCE), 'exec'))

raw = gzip.decompress((RAW / 'boundary_00.json.gz').read_bytes())
w0 = uh.restore_uh2(raw)
X0, H0 = w0.base.rows, w0.history
prev = json.loads(PREV.read_bytes())
PATCH = [(2, 12, 2), (2, 14, 0), (2, 17, 0), (2, 21, 1), (2, 22, 0), (2, 24, 1),
         (0, 7, 517), (0, 45, 0), (0, 46, 0)]
Xc = patch(X0, PATCH)
assert [tuple(x) for x in prev['initial']['patch']] == PATCH
assert prev['initial']['original_H_to_X_difference'] == [[1, 2, 1, 0], [2, 2, 2, 3]]
# Fixed legal token set from already archived widechar validation; no new search.
TOKENS = [st.ABSENT, 65, 26126]

# Recover arch baseline necessary old maps from prior audited analysis result.
NEC_OLD = set()
for t, m in prev['old_baseline']['necessary_old_maps']:
    actor, addr, kind, word, writes = m
    NEC_OLD.add((t, actor, addr, kind, tuple(word),
                 tuple((tuple(k), v) for k, v in writes)))
PATCH_COORDS = [(0, 7), (0, 45), (0, 46), (2, 12), (2, 14),
                (2, 17), (2, 21), (2, 22), (2, 24)]

def run_sync(token):
    tape = (token,) + (st.ABSENT,) * 9
    X, H = Xc, Xc  # synchronized history H=X
    out = []
    for t in range(10):
        q = prep(X, H, t, tape[t])
        z = project(q)
        rec = dict(
            tick=t, status=z['status'], requested_cost=z['cost'],
            material_changes=z['mat'], control_changes=z['ctrl'],
            gate_changes=q.get('gates', []),
            committed_maps=[list(x[:4]) + [[[list(k), v] for k, v in x[4]]] for x in [mapkey(r) for r in z['commit']]],
            field9=z['Y'][0][9], field46=z['Y'][0][46],
            row2_field15=z['Y'][2][15], row2_field16=z['Y'][2][16],
            row2_field17=z['Y'][2][17],
            patch_cells_after_input={f'{j},{k}': q['after_input'][j][k] for j, k in PATCH_COORDS},
            patch_cells_pre_relation={f'{j},{k}': q['pre'][j][k] for j, k in PATCH_COORDS},
            input_changes=coords(q['before'], q['after_input']),
            stage_old_necessary_present=sum(
                1 for (tt, a, ad, kind, word, writes) in NEC_OLD if tt == t and
                (a, ad, kind, word, writes) in [mapkey(r) for r in z['commit']]
            ),
            delta_coords=[list(k) for k, v in sorted(q['delta'].items())],
        )
        out.append(rec)
        X, H = z['Y'], z['Hn']
    return out, (X, H)

sys.setprofile(guard)
try:
    ARMS = {}
    for tok in TOKENS:
        recs, end = run_sync(tok)
        present = 0
        for rec in recs:
            cmap = []
            for m in rec['committed_maps']:
                actor, addr, kind, word, writes = m
                cmap.append((actor, addr, kind, tuple(word), tuple((tuple(k), v) for k, v in writes)))
            for (tt, a, ad, kind, word, writes) in NEC_OLD:
                if tt == rec['tick'] and (a, ad, kind, word, writes) in cmap:
                    present += 1
        tape0 = (tok,) + (st.ABSENT,) * 9
        _wcp, _bcp = checkpoint(Xc, Xc, 0, tape0, 0, st.GRANT)
        recs_summary = {
            'token': tok, 'sync_history': True, 'start_checkpoint_sha256': sha(_bcp),
            'start_world_digest': _wcp.digest(),
            'field9': [r['field9'] for r in recs],
            'old_five_phase_preserved': [r['field9'] for r in recs][5:10] == [2, 0, 2, 0, 2],
            'new_chain_field46_values': [r['field46'] for r in recs],
            'new_chain_row2_fields': [[r['row2_field15'], r['row2_field16'], r['row2_field17']] for r in recs],
            'any_field46_or_row2_new_material': any(
                [0, 46, 0, 2] in r['material_changes'] or [0, 46, 2, 1] in r['material_changes'] or
                [2, 15, 0, 2] in r['material_changes'] or [2, 16, 0, 2] in r['material_changes'] or
                [2, 17, 0, 2] in r['material_changes'] for r in recs),
            'old_necessary_maps_present': present, 'old_necessary_maps_total': len(NEC_OLD),
            'stage_records': recs,
            'final_state': end,
        }
        ARMS[str(tok)] = recs_summary
finally:
    sys.setprofile(None)
assert not forbidden and q_rejects == 0
for arm in ARMS.values():
    assert not arm['old_five_phase_preserved'], arm['token']
    assert not arm['any_field46_or_row2_new_material'], arm['token']
    assert arm['old_necessary_maps_present'] < arm['old_necessary_maps_total'], arm['token']

result = dict(
    schema='Q-GAP13-5-UH2-sync-startup-crossrow-test/v1',
    scope=('pure frozen-helper ten-stage projections; H=X patched checkpoint; fixed first scalar from archived legal validation set '
           '(ABSENT, A=65, Ming=26126) then nine ABSENT; no token search, no native calls, no new patches'),
    prior=dict(
        source_sha256=hashlib.sha256(SOURCE.read_bytes()).hexdigest(),
        previous_result_sha256=hashlib.sha256(PREV.read_bytes()).hexdigest(),
        base_boundary_sha256=sha(raw),
    ),
    construction=dict(patched_checkpoint_all_absent_tape_sha256=None, patch=PATCH,
                      patch_cells=PATCH_COORDS, synchronized_H_equals_Xc=True),
    arms=ARMS,
    helper_counts=dict(helper_counts), independent_COMMIT_crosschecks=crosschecks,
    Q_REJECT=q_rejects, native_calls=len(forbidden),
    limits=dict(
        all_sync_arms_old_phase=False,
        all_sync_arms_new_chain_material=False,
        startup_requires_inherited_archived_H_X_difference_for_this_candidate=True,
        input_overwrites_patched_material_cells=True,
        no_sync_startup_claim=True,
        no_native_admission=True,
    ),
)
# checkpoint identity of patched synchronized initial state
sys.setprofile(guard)
try:
    wc, bc = checkpoint(Xc, Xc, 0, (st.ABSENT,) * 10, 0, st.GRANT)
finally:
    sys.setprofile(None)
result['construction']['patched_checkpoint_all_absent_tape_sha256'] = sha(bc)
result['construction']['patched_checkpoint_all_absent_tape_world_digest'] = wc.digest()
(HERE / 'jcc1b_sync_startup_crossrow_test_result.json').write_bytes(canon(result) + b'\n')
for tok, arm in ARMS.items():
    print(tok, 'f9', arm['field9'], 'old', arm['old_five_phase_preserved'],
          'f46', arm['new_chain_field46_values'], 'row2f', arm['new_chain_row2_fields'],
          'oldNec', arm['old_necessary_maps_present'], '/', arm['old_necessary_maps_total'])
