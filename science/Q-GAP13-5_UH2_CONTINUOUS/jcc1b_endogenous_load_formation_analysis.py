#!/usr/bin/env python3
"""A: a two-cell material patch lets the archived old field17 write form a
new LOAD expression at row0 addr8; that LOAD reads old field9 into R0 and
supplies a phase-local control contribution to the old writer.

Pure frozen-helper 10-phase projections only. Original archived H/X differences
are retained, and the patch is applied equally to X and H so it adds no Delta.
No native transition, input-token search, new physical law or external cut is
used in the candidate trajectory.
"""
from pathlib import Path
import collections, hashlib, itertools, json, sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
SOURCE = HERE / 'jcc1b_synced_widechar_startup_analysis.py'
JOINT = HERE / 'jcc1b_joint_composition_constraint_analysis_result.json'
SYNCED = HERE / 'jcc1b_synced_widechar_startup_analysis_result.json'
for path, digest in [
    (SOURCE, 'd9383b396ec4e61606b49e3e39136912cebe0434eae1e67453246b775eadab8b'),
    (JOINT, 'b132a3d4febf2e88623e1dc4ee6d4a94aafdabc7ff373ced5408d4fa51f49984'),
    (SYNCED, 'e7f923bb277e54762c4de28d9e042e32e568521a0b038d954a1258e54a567477'),
]:
    assert hashlib.sha256(path.read_bytes()).hexdigest() == digest, path

# Reuse the audited frozen-helper definitions and immutable source locks only;
# no driver body from the prior analysis is executed.
prefix = SOURCE.read_text().split('sys.setprofile(guard)')[0]
assert len(SOURCE.read_text().split('sys.setprofile(guard)')) == 2
exec(compile(prefix, str(SOURCE), 'exec'))

raw = gzip.decompress((RAW / 'boundary_00.json.gz').read_bytes())
w0 = uh.restore_uh2(raw)
X0, H0, tape = w0.base.rows, w0.history, w0.base.tape
assert tape == (st.ABSENT,) * 10
original_delta = coords(H0, X0)
assert original_delta == [[1, 2, 1, 0], [2, 2, 2, 3]]
assert tuple(X0[0][17:21]) == (2, 1, 0, 0)

# Two-cell material initialization: address8 word fields17..20 become 0000.
# fields19/20 are already zero; only field17 2->0 and field18 1->0 change.
PATCH = [(0, 17, 0), (0, 18, 0)]
X = patch(X0, PATCH)
H = patch(H0, PATCH)
assert coords(X0, X) == [[0, 17, 2, 0], [0, 18, 1, 0]]
assert coords(H0, H) == coords(X0, X)
assert coords(H, X) == original_delta
assert tuple(X[0][17:21]) == (0, 0, 0, 0)

def archived_maps():
    out = []
    for i in range(1, 11):
        e = json.loads(gzip.decompress((RAW / f'event_{i:02}.json.gz').read_bytes()))
        out.append([
            (r['actor'], r['address'], r['kind'], tuple(r['word']),
             tuple((tuple(k), v) for k, v in r['writes']))
            for r in e['committed_participating']
        ])
    return out

OLD_MAPS = archived_maps()
OLD_MATERIAL_FIELDS = {9, 12, 15, 16, 17}

def stage_record(z, state_before, cp_world, cp_bytes, t):
    q = z['q']
    return dict(
        tick=t, token=tape[t], status=z['status'], requested_cost=z['cost'],
        eligible_count=len(q['eligible']), committed_count=len(z['commit']),
        committed_maps=[mapkey(r) for r in z['commit']],
        material_changes=z['mat'], control_changes=z['ctrl'],
        delta=[[list(k), v] for k, v in sorted(q['delta'].items())],
        offers=[mapkey(r) for r in q['offers']],
        support=[dict(map=mapkey(r), intersection=[list(k) for k in sorted(eff(r) & q['delta'].keys())],
                      actual_gets=[[list(k), v] for k, v in sorted(q['gets'][mapkey(r)].items())])
                 for r in z['commit']],
        word_addr8=list(q['pre'][0][17:21]),
        checkpoint_sha256=sha(cp_bytes), checkpoint_world_digest=cp_world.digest(),
        checkpoint_image=cp_world.image(),
    )

steps, records, states, cp_hashes = [], [], [], []
sys.setprofile(guard)
try:
    x, h = X, H
    for t in range(10):
        states.append((x, h))
        q = prep(x, h, t, tape[t])
        z = project(q)
        cp_world, cp_bytes = checkpoint(z['Y'], z['Hn'], t + 1, tape, t + 1, st.GRANT - z['cost'])
        assert uh.restore_uh2(cp_bytes).checkpoint() == cp_bytes
        steps.append(z)
        records.append(stage_record(z, (x, h), cp_world, cp_bytes, t))
        cp_hashes.append(sha(cp_bytes))
        x, h = z['Y'], z['Hn']
    final_state = (x, h)
finally:
    sys.setprofile(None)
assert not forbidden
assert all(z['status'] == 'COMMIT' and z['cost'] <= st.GRANT for z in steps)

# 1. Exact archived old maps remain a subset of every stage; phase 5..9 values
# and archived committed maps are retained.
CAND_MAPS = [[mapkey(r) for r in z['commit']] for z in steps]
old_maps_subset = [all(m in CAND_MAPS[t] for m in OLD_MAPS[t]) for t in range(10)]
assert all(old_maps_subset)
old_phase_values = [steps[t]['Y'][0][9] for t in range(5, 10)]
assert old_phase_values == [2, 0, 2, 0, 2]
old_phase_maps = [m for t in range(5, 10) for m in CAND_MAPS[t] if m in OLD_MAPS[t]]
old_writer_maps = [mapkey(r) for t in (5, 7, 9) for r in steps[t]['commit']
                   if r.actor == 0 and r.address == 0 and r.kind == 'WRITE']
assert len(old_writer_maps) == 3 and all(((0, 2, 0, 1), (((0, 9), 2),)) == (m[3], m[4]) for m in old_writer_maps)

# 2. New expression formation: no LOAD at addr8 before stage5; old writer at
# stage4 writes field17=2 into the zero word; stage5 word is (2,0,0,0).
assert not any(m[:4] == (0, 8, 'LOAD', (2, 0, 0, 0)) for t in range(0, 5) for m in CAND_MAPS[t])
assert not any(r.actor == 0 and r.address == 8 for z in steps[:5] for r in z['commit'])
assert records[4]['word_addr8'] == [0, 0, 0, 0]
assert [m for m in CAND_MAPS[4] if m[:2] == (0, 0)] == [(0, 0, 'WRITE', (0, 2, 0, 1), (((0, 17), 2),))]
assert records[4]['material_changes'] == [[0, 17, 0, 2]]
assert records[5]['word_addr8'] == [2, 0, 0, 0]
new_expression = (0, 8, 'LOAD', (2, 0, 0, 0))
new_relation_stages = [t for t in range(10) if any(m[:4] == new_expression for m in CAND_MAPS[t])]
assert new_relation_stages == [5, 6, 7, 8, 9]
new_relation_records = []
for t in new_relation_stages:
    z = steps[t]
    r = next(r for r in z['commit'] if mapkey(r)[:4] == new_expression)
    support = sorted(eff(r) & z['q']['delta'].keys())
    gets = z['q']['gets'][mapkey(r)]
    new_relation_records.append(dict(
        stage=t, map=mapkey(r), support=[list(k) for k in support],
        actual_gets=[[list(k), v] for k, v in sorted(gets.items())],
        material_product=list(r.writes), control_product=[[list(k), v] for k, v in r.writes],
    ))
# stage5 support comes solely from old writer's stage4 field17 product
assert new_relation_records[0]['support'] == [[0, 17]]

# Check new expression is absent from the archived derivation prefix at every
# archived boundary; enumerate frozen derive offers without any native calls.
prefix_expressions = set()
for i in range(11):
    wi = uh.restore_uh2(gzip.decompress((RAW / f'boundary_{i:02}.json.gz').read_bytes()))
    rows_i = wi.base.rows
    active = tuple(j for j, r in enumerate(rows_i) if r[1] in (2, 3))
    occ = tuple(j for j, r in enumerate(rows_i) if r[1])
    for j in active:
        for addr in range(0, 92, 4):
            rr = rel.derive(rows_i, j, addr, wi.base.tick, occ, active)
            if rr is not None:
                prefix_expressions.add((rr.actor, rr.address, rr.kind, rr.word))
archived_prefix_contains_new = new_expression in prefix_expressions
assert not archived_prefix_contains_new

# 3. Causal projections. Cuts below are external diagnostics only and do not
# enter the legal candidate trajectory.
def run_cut(t_cut, remove_map=None, replace_word_original=False, limit=10):
    x, h = (X0, H0) if replace_word_original else (X, H)
    out = []
    for t in range(limit):
        q = prep(x, h, t, tape[t])
        if t_cut == t and remove_map is not None:
            z = project(q, frozenset([mapkey(remove_map)]))
        else:
            z = project(q)
        out.append(z)
        x, h = z['Y'], z['Hn']
    return out, (x, h)

def cut_summary(t_cut, remove_map):
    alt, end = run_cut(t_cut, remove_map)
    return dict(
        cut_stage=t_cut, removed_map=mapkey(remove_map),
        field9_sequence=[z['Y'][0][9] for z in alt],
        final_material_coordinate_differences=coords(final_state[0], end[0], 9, 102),
        final_control_coordinate_differences=coords(final_state[0], end[0], 0, 9),
        changed_final_state=bool(final_state[0] != end[0] or final_state[1] != end[1]),
    )

cut_new_by_stage = []
for t in new_relation_stages:
    r = next(r for r in steps[t]['commit'] if mapkey(r)[:4] == new_expression)
    cut_new_by_stage.append(cut_summary(t, r))
cut_old_by_positive_stage = []
for t in (5, 7, 9):
    r = next(r for r in steps[t]['commit'] if r.actor == 0 and r.address == 0 and r.kind == 'WRITE')
    cut_old_by_positive_stage.append(cut_summary(t, r))
base_steps, base_end = run_cut(99, None, replace_word_original=True)
assert [z['Y'][0][9] for z in base_steps[5:10]] == [2, 0, 2, 0, 2]
assert not any(r.actor == 0 and r.address == 8 for z in base_steps for r in z['commit'])
print('base vs candidate final',coords(base_end[0],final_state[0]))
assert coords(base_end[0], final_state[0]) == [[0, 4, 2, 0], [0, 18, 1, 0]]

# Stage6/8 LOAD is necessary for the following stage7/9 old writer's 2;
# stages5/7/9 single cuts are compensated by later LOAD copies.
assert cut_new_by_stage[1]['field9_sequence'][7] == 0 and cut_new_by_stage[1]['field9_sequence'][9] == 0
assert cut_new_by_stage[3]['field9_sequence'][9] == 0
assert [cut_new_by_stage[i]['field9_sequence'] for i in (0, 2, 4)] == [
    [0, 0, 0, 0, 0, 2, 0, 2, 0, 2],
    [0, 0, 0, 0, 0, 2, 0, 2, 0, 2],
    [0, 0, 0, 0, 0, 2, 0, 2, 0, 2],
]
assert cut_old_by_positive_stage[0]['field9_sequence'] == [0, 0, 0, 0, 0, 0, 0, 0, 0, 0]
assert cut_old_by_positive_stage[1]['field9_sequence'] == [0, 0, 0, 0, 0, 2, 0, 0, 0, 0]
assert cut_old_by_positive_stage[2]['field9_sequence'] == [0, 0, 0, 0, 0, 2, 0, 2, 0, 0]
# The old material product of stage4 is necessary to form the new expression.
cut_stage4_old, end_stage4_old = run_cut(4, next(r for r in steps[4]['commit'] if r.actor == 0 and r.address == 0))
assert not any(r.actor == 0 and r.address == 8 for z in cut_stage4_old for r in z['commit'])
assert [z['Y'][0][9] for z in cut_stage4_old] == [0, 0, 0, 0, 0, 2, 0, 2, 0, 2]

# 4. Finite single-word alternatives at two inert row0 sites. This is a bounded
# boundary check, not a search over input tokens or over arbitrary programs.
def summarize_variant(site, word_tuple):
    xv, hv = X0, H0
    for i, v in enumerate(word_tuple):
        xv = patch(xv, [(0, 9 + site + i, v)])
        hv = patch(hv, [(0, 9 + site + i, v)])
    try:
        vv = []
        x, h = xv, hv
        for t in range(10):
            q = prep(x, h, t, tape[t]); zz = project(q); vv.append(zz); x, h = zz['Y'], zz['Hn']
    except Exception as exc:
        return dict(word=list(word_tuple), error=type(exc).__name__, field9=[], old_phase=False,
                    old_maps_subset_stages=0, novel_map_count=0, novel_material_outside=False,
                    causal_novel=False)
    maps = [[mapkey(r) for r in zz['commit']] for zz in vv]
    nested_maps = [[mapkey(r) for r in zz['commit']] for zz in vv]
    old_sub = sum(all(m in nested_maps[t] for m in OLD_MAPS[t]) for t in range(10))
    f9 = [zz['Y'][0][9] for zz in vv]
    novel = sorted({(m[0], m[1], m[2], m[3]) for t in range(10) for m in nested_maps[t]
                    if m not in OLD_MAPS[t]})
    novel_mat = sorted({k for zz in vv for j, k, u, v in zz['mat'] if k not in OLD_MATERIAL_FIELDS})
    # A novel expression is causally distinct if cutting it at one of its
    # committed stages changes the final complete rows relative to the variant.
    causal = False
    if novel:
        for t in range(10):
            for r in vv[t]['commit']:
                if (r.actor, r.address, r.kind, r.word) not in {
                    (x0[0], x0[1], x0[2], x0[3]) for x0 in OLD_MAPS[t]
                }:
                    x2, h2 = xv, hv
                    for i2 in range(10):
                        q2 = prep(x2, h2, i2, tape[i2])
                        if i2 == t:
                            z2 = project(q2, frozenset([mapkey(r)]))
                        else:
                            z2 = project(q2)
                        x2, h2 = z2['Y'], z2['Hn']
                    if (x2, h2) != (x, h):
                        causal = True
                        break
            if causal:
                break
    return dict(word=list(word_tuple), field9=f9, old_phase=f9[5:10] == [2, 0, 2, 0, 2],
                old_maps_subset_stages=old_sub, novel_expressions=[list(x) for x in novel],
                novel_material_fields_outside_old=novel_mat,
                novel_material_outside=bool(novel_mat), causal_novel=causal)

variant_scan = {}
for site in (8, 12):
    rows = []
    for word_tuple in itertools.product(range(3), repeat=4):
        if word_tuple == tuple(X0[0][9 + site:9 + site + 4]):
            continue  # original archived word
        rows.append(summarize_variant(site, word_tuple))
    variant_scan[str(site)] = dict(
        site=site, tested=len(rows),
        old_phase_count=sum(r['old_phase'] for r in rows),
        all_old_maps_count=sum(r['old_maps_subset_stages'] == 10 for r in rows),
        novel_material_outside_count=sum(r['novel_material_outside'] for r in rows),
        causal_novel_count=sum(r['causal_novel'] for r in rows),
        rows=rows,
    )
assert all(not (row['old_phase'] and row['novel_material_outside']) for site_rows in variant_scan.values() for row in site_rows['rows'])
assert variant_scan['8']['old_phase_count'] == 58
assert variant_scan['12']['old_phase_count'] == 65
assert variant_scan['8']['novel_material_outside_count'] == 6
assert variant_scan['12']['novel_material_outside_count'] == 7

result = dict(
    schema='Q-GAP13-5-UH2-endogenous-load-formation/v1',
    scope=('pure frozen-helper 10-stage projection; original archived H/X differences unchanged; '
           'two-cell static word initialization applied equally to X and H; no native calls, '
           'no new input token, no external deletion in candidate; bounded 80-word scan at sites 8 and 12 is diagnostic only'),
    prior_inputs={
        'synced_widechar_startup_sha256': hashlib.sha256(SYNCED.read_bytes()).hexdigest(),
        'joint_composition_result_sha256': hashlib.sha256(JOINT.read_bytes()).hexdigest(),
        'base_boundary_sha256': sha(raw),
    },
    initial=dict(
        patch_cells=PATCH, patch_X_delta=coords(X0, X), patch_H_delta=coords(H0, H),
        original_H_to_X_difference=original_delta, patch_changed_H_to_X_delta=False,
        initial_addr8_word=list(X[0][17:21]),
        initial_candidate_checkpoint_sha256=sha(checkpoint(X, H, 0, tape, 0, st.GRANT)[1]),
    ),
    old_preservation=dict(
        old_maps_subset_per_stage=old_maps_subset,
        old_phase_field9_values=old_phase_values,
        old_writer_maps=old_writer_maps,
        stage5_to9_old_maps_count=len(old_phase_maps),
    ),
    new_relation=dict(
        expression=[0, 8, 'LOAD', [2, 0, 0, 0]],
        appears_only_after_old_stage4_field17_write=True,
        archived_prefix_contains_new=archived_prefix_contains_new,
        archived_prefix_derived_expressions_count=len(prefix_expressions),
        stages=[r for r in new_relation_records],
    ),
    causal_diagnostics=dict(
        cut_new_expression_by_stage=cut_new_by_stage,
        cut_old_writer_positive_stages=cut_old_by_positive_stage,
        cut_old_stage4_field17_writer=dict(
            field9_sequence=[z['Y'][0][9] for z in cut_stage4_old],
            new_expression_after_cut=[mapkey(r) for z in cut_stage4_old for r in z['commit']
                                      if r.actor == 0 and r.address == 8],
            final_differences=coords(final_state[0], end_stage4_old[0]),
            note='old stage4 field17 product is necessary for new expression formation, but without the new relation old field9 cycle remains unchanged and R0 stays 2 in this window',
        ),
        full_site_revert_to_archived_word=dict(
            old_phase_field9_values=[z['Y'][0][9] for z in base_steps[5:10]],
            new_expression_present=False,
            final_differences_from_candidate=coords(final_state[0], base_end[0]),
            interpretation='with the new site absent old function is unchanged; the new LOAD is not required for old function overall, only conditionally necessary after its own stage5/7/9 R0 writes',
        ),
    ),
    finite_single_word_scan=variant_scan,
    candidate=dict(
        stage_records=records,
        final_field9=final_state[0][0][9], final_P0=final_state[0][0][2], final_R0=final_state[0][0][4],
        all_stages_legal_commit=True,
        stage_checkpoint_sha256=cp_hashes,
    ),
    limits=dict(
        new_material_fields_outside_archived_repertoire=[],
        new_material_product_coordinate_count=0,
        new_expression_kind='LOAD (existing frozen primitive, not new operator law)',
        new_control_target='R0 (existing control field)',
        new_product_consumption='R0 output of stage6/8 LOAD is read by old actor0 WRITE at stage7/9; stage5/7/9 LOAD copies are individually compensated by later copies; full site removal leaves old cycle intact',
        old_material_stage4_field17_needed_for_new_site=True,
        whole_candidate_adds_new_material_capability=False,
        finite_scan_old_phase_with_new_material_outside=0,
    ),
    helper_counts=dict(helper_counts), independent_COMMIT_crosschecks=crosschecks,
    Q_REJECT=q_rejects, native_calls=len(forbidden),
)
(HERE / 'jcc1b_endogenous_load_formation_analysis_result.json').write_bytes(canon(result) + b'\n')
print('old_phase', old_phase_values, 'new_rel', new_relation_records[0]['map'])
print('cuts6/8 final field9', cut_new_by_stage[1]['field9_sequence'], cut_new_by_stage[3]['field9_sequence'])
print('scan site8', variant_scan['8']['old_phase_count'], variant_scan['8']['causal_novel_count'],
      'site12', variant_scan['12']['old_phase_count'], variant_scan['12']['causal_novel_count'])
