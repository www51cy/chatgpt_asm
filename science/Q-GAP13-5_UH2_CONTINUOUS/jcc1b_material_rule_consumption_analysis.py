#!/usr/bin/env python3
"""A: minimal three-site material construction in which a relocated existing
child-WRITE produces new material field30; the field30 value turns an inert
addr20 word into a new READ; that READ changes R0 and the old writer's stage4
field17 output, forming a second READ word at addr8. Old field9 phase is
preserved and all causally necessary archived field9 maps remain exact.

Pure frozen-helper 10-stage projections. No native transition or new input.
"""
from pathlib import Path
import collections, gzip, hashlib, json, sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
SOURCE = HERE / 'jcc1b_synced_widechar_startup_analysis.py'
PREV = HERE / 'jcc1b_endogenous_load_formation_analysis_result.json'
for path, digest in [
    (SOURCE, 'd9383b396ec4e61606b49e3e39136912cebe0434eae1e67453246b775eadab8b'),
    (PREV, '69e999826b4cc2510c21198804d020c25eff3788845ddfe1c7925338df4c60b4'),
]:
    assert hashlib.sha256(path.read_bytes()).hexdigest() == digest, path

prefix = SOURCE.read_text().split('sys.setprofile(guard)')[0]
assert len(SOURCE.read_text().split('sys.setprofile(guard)')) == 2
exec(compile(prefix, str(SOURCE), 'exec'))

raw = gzip.decompress((RAW / 'boundary_00.json.gz').read_bytes())
w0 = uh.restore_uh2(raw)
X0, H0, tape = w0.base.rows, w0.history, w0.base.tape
assert tape == (st.ABSENT,) * 10
ORIGINAL_DELTA = coords(H0, X0)
assert ORIGINAL_DELTA == [[1, 2, 1, 0], [2, 2, 2, 3]]

# Archived committed maps and material coordinate repertoire.
OLD_MAPS = []
for i in range(1, 11):
    e = json.loads(gzip.decompress((RAW / f'event_{i:02}.json.gz').read_bytes()))
    OLD_MAPS.append([
        (r['actor'], r['address'], r['kind'], tuple(r['word']),
         tuple((tuple(k), v) for k, v in r['writes']))
        for r in e['committed_participating']
    ])
OLD_MATERIAL_FIELDS = sorted({
    k[1] for maps in OLD_MAPS for m in maps for k, v in m[4] if 9 <= k[1] < 101
})

# Minimal static construction (7 effective cells):
#  row2 fields12=1, field13=1  -> row2 fields9..13 = (2,1,0,1,1), SET0 digest 21
#  row2 addr12 word fields21..24 = (1,0,0,1) -> SET0 arg1
#  row0 addr20 word fields29..32 = (0,0,0,0) -> inert ALLOC before field30=1
#  (original row0 fields29..32=(2,1,0,0); fields31/32 already 0)
PATCH = [(2, 12, 1), (2, 13, 1),
         (2, 21, 1), (2, 22, 0), (2, 24, 1),
         (0, 29, 0), (0, 30, 0)]
X = patch(X0, PATCH)
H = patch(H0, PATCH)
assert coords(X0, X) == [
    [0, 29, 2, 0], [0, 30, 1, 0],
    [2, 12, 0, 1], [2, 13, 2, 1],
    [2, 21, 2, 1], [2, 22, 1, 0], [2, 24, 0, 1],
]
assert coords(H0, H) == coords(X0, X)
assert coords(H, X) == ORIGINAL_DELTA
assert tuple(X[0][29:33]) == (0, 0, 0, 0)
assert tuple(X[2][9:14]) == (2, 1, 0, 1, 1)
assert tuple(X[2][21:25]) == (1, 0, 0, 1)


def project_expr(remove_expr=None, remove_stage_map=None, replace_original=False):
    """Pure diagnostic projection; optional removals are analysis-only."""
    x, h = (X0, H0) if replace_original else (X, H)
    out = []
    for t in range(10):
        q = prep(x, h, t, tape[t])
        remove = frozenset()
        if remove_expr is not None:
            remove = frozenset(mapkey(r) for r in q['eligible']
                               if (r.actor, r.address, r.kind, r.word) == remove_expr)
        if remove_stage_map is not None and remove_stage_map[0] == t:
            remove = remove | frozenset([mapkey(remove_stage_map[1])])
        z = project(q, remove)
        out.append(z)
        x, h = z['Y'], z['Hn']
    return out, (x, h)


# Baseline archived 10-step trajectory and causal-necessary old maps.
BASE_STEPS, BASE_END = project_expr(replace_original=True)
BASE_F9 = [z['Y'][0][9] for z in BASE_STEPS]
assert BASE_F9 == [0, 0, 0, 0, 0, 2, 0, 2, 0, 2]
NECESSARY_OLD = []
REDUNDANT_OLD = []
for t, z in enumerate(BASE_STEPS):
    for r in z['commit']:
        alt, _ = project_expr(remove_stage_map=(t, r), replace_original=True)
        ok = [zz['Y'][0][9] for zz in alt][5:10] == [2, 0, 2, 0, 2]
        row = (t, mapkey(r))
        (REDUNDANT_OLD if ok else NECESSARY_OLD).append(row)
assert len(NECESSARY_OLD) == 11 and len(REDUNDANT_OLD) == 12

# Candidate main projection with checkpoint recovery checks.
sys.setprofile(guard)
try:
    x, h = X, H
    steps, records, states = [], [], []
    for t in range(10):
        q = prep(x, h, t, tape[t])
        z = project(q)
        world_cp, bytes_cp = checkpoint(z['Y'], z['Hn'], t + 1, tape, t + 1, st.GRANT - z['cost'])
        assert uh.restore_uh2(bytes_cp).checkpoint() == bytes_cp
        qz = z['q']
        rec = dict(
            tick=t, status=z['status'], requested_cost=z['cost'],
            material_changes=z['mat'], control_changes=z['ctrl'],
            gate_changes=qz.get('gates', []),
            delta=[[list(k), v] for k, v in sorted(qz['delta'].items())],
            offers=[mapkey(r) for r in qz['offers']],
            eligible=[mapkey(r) for r in qz['eligible']],
            commits=[mapkey(r) for r in z['commit']],
            support=[dict(
                map=mapkey(r),
                support=[list(k) for k in sorted(eff(r) & qz['delta'].keys())],
                actual_gets=[[list(k), v] for k, v in sorted(qz['gets'][mapkey(r)].items())],
            ) for r in z['commit']],
            word_addr8=list(qz['pre'][0][17:21]),
            word_addr20=list(qz['pre'][0][29:33]),
            checkpoint_sha256=sha(bytes_cp), checkpoint_world_digest=world_cp.digest(),
            checkpoint_image=world_cp.image(),
        )
        steps.append(z); records.append(rec); states.append((x, h))
        x, h = z['Y'], z['Hn']
    FINAL_STATE = (x, h)
finally:
    sys.setprofile(None)
assert not forbidden
assert all(z['status'] == 'COMMIT' and z['cost'] <= st.GRANT for z in steps)
assert q_rejects == 0

CAND_F9 = [z['Y'][0][9] for z in steps]
assert CAND_F9 == [0, 0, 0, 0, 0, 2, 0, 2, 0, 2]
CAND_MAPS = [[mapkey(r) for r in z['commit']] for z in steps]

# All causally necessary old maps remain exact in the candidate.
NECESSARY_PRESENT = [(t, m in CAND_MAPS[t]) for t, m in NECESSARY_OLD]
assert all(ok for t, ok in NECESSARY_PRESENT)
missing_old = [(t, m, (t, m) in REDUNDANT_OLD) for t in range(10) for m in OLD_MAPS[t] if m not in CAND_MAPS[t]]
assert all(is_red for t, m, is_red in missing_old)
assert len([1 for t, m in NECESSARY_OLD if m in CAND_MAPS[t]]) == 11
assert all(m in CAND_MAPS[t] for t, m in NECESSARY_OLD)

# New material field30 and the two new READ expressions.
ARCHIVED_PREFIX = set()
for i in range(11):
    wi = uh.restore_uh2(gzip.decompress((RAW / f'boundary_{i:02}.json.gz').read_bytes()))
    rows_i = wi.base.rows
    active = tuple(j for j, r in enumerate(rows_i) if r[1] in (2, 3))
    occ = tuple(j for j, r in enumerate(rows_i) if r[1])
    for j in active:
        for addr in range(0, 92, 4):
            rr = rel.derive(rows_i, j, addr, wi.base.tick, occ, active)
            if rr is not None:
                ARCHIVED_PREFIX.add((rr.actor, rr.address, rr.kind, rr.word))
NEW_SET0 = (2, 12, 'SET0', (1, 0, 0, 1))
NEW_READ20 = (0, 20, 'READ', (0, 1, 0, 0))
NEW_READ8 = (0, 8, 'READ', (0, 1, 0, 0))
assert all(xx not in ARCHIVED_PREFIX for xx in (NEW_SET0, NEW_READ20, NEW_READ8))
assert X[0][30] == 0
assert steps[0]['Y'][0][30] == 0 and steps[1]['Y'][0][30] == 1
assert [t for t in range(10) if any(m[:4] == NEW_SET0 for m in CAND_MAPS[t])] == [0, 1]
assert [t for t in range(10) if any(m[:4] == NEW_READ20 for m in CAND_MAPS[t])] == list(range(2, 10))
assert [t for t in range(10) if any(m[:4] == NEW_READ8 for m in CAND_MAPS[t])] == list(range(5, 10))
assert 30 not in OLD_MATERIAL_FIELDS
assert records[4]['word_addr20'] == [0, 1, 0, 0]
assert records[5]['word_addr8'] == [0, 1, 0, 0]
assert steps[3]['Y'][0][4] == 0 and steps[4]['Y'][0][17] == 0
assert 17 in OLD_MATERIAL_FIELDS

def map_records(expr):
    return [(t, mapkey(r), records[t]) for t in range(10) for r in steps[t]['commit']
            if (r.actor, r.address, r.kind, r.word) == expr]

NEW_SET0_REC = map_records(NEW_SET0)
NEW_READ20_REC = map_records(NEW_READ20)
NEW_READ8_REC = map_records(NEW_READ8)

# Extract exact actual GETs for READ20 stage2-4 and READ8 stages5-9.
def gets_for(t, expr):
    rec = records[t]
    return next(x for x in rec['support'] if x['map'][:4] == expr)

# Causal projection summaries.
def diff_summary(alt, end):
    return dict(
        field9=[z['Y'][0][9] for z in alt],
        final_material_diff=coords(FINAL_STATE[0], end[0], 9, 102),
        final_control_diff=coords(FINAL_STATE[0], end[0], 0, 9),
        final_state_changed=FINAL_STATE[0] != end[0] or FINAL_STATE[1] != end[1],
        committed_expressions=sorted({m[:4] for z in alt for m in [mapkey(r) for r in z['commit']]}),
    )

ALTS = {}
# Suppress SET0 expression at all stages.
alt_suppress_set0, end_suppress_set0 = project_expr(remove_expr=NEW_SET0)
assert all(m in [mapkey(r) for z in alt_suppress_set0 for r in z['commit']] for t, m in NECESSARY_OLD)
ALTS['suppress_SET0_all'] = diff_summary(alt_suppress_set0, end_suppress_set0)
# Suppress relocated producer maps writing field30 (all stages).
x, h = X, H
alt = []
for t in range(10):
    q = prep(x, h, t, tape[t])
    rm = frozenset(mapkey(r) for r in q['eligible'] if r.actor == 2 and r.address == 48
                   and ((0, 30), 1) in r.writes)
    z = project(q, rm); alt.append(z); x, h = z['Y'], z['Hn']
assert all(m in [mapkey(r) for z in alt for r in z['commit']] for t, m in NECESSARY_OLD)
ALTS['suppress_field30_producer_all'] = diff_summary(alt, (x, h))
# Cut READ20 at individual stages, all occurrences, READ8 all occurrences.
for t in (3, 4):
    r = next(r for r in steps[t]['commit'] if (r.actor, r.address, r.kind, r.word) == NEW_READ20)
    ALTS[f'cut_READ20_stage{t}'] = diff_summary(*project_expr(remove_stage_map=(t, r)))
ALTS['cut_READ20_all'] = diff_summary(*project_expr(remove_expr=NEW_READ20))
ALTS['cut_READ8_all'] = diff_summary(*project_expr(remove_expr=NEW_READ8))
# Group cut both READ20 and READ8 at stage6; single cuts at same stage.
r20_6 = next(r for r in steps[6]['commit'] if (r.actor, r.address, r.kind, r.word) == NEW_READ20)
r8_6 = next(r for r in steps[6]['commit'] if (r.actor, r.address, r.kind, r.word) == NEW_READ8)
ALTS['cut_READ20_stage6_single'] = diff_summary(*project_expr(remove_stage_map=(6, r20_6)))
ALTS['cut_READ8_stage6_single'] = diff_summary(*project_expr(remove_stage_map=(6, r8_6)))
# explicit group removal at stage6
x, h = X, H
alt = []
for t in range(10):
    q = prep(x, h, t, tape[t])
    if t == 6:
        rm = frozenset(mapkey(r) for r in q['eligible'] if (r.actor, r.address, r.kind, r.word) in (NEW_READ20, NEW_READ8))
        z = project(q, rm)
    else:
        z = project(q)
    alt.append(z); x, h = z['Y'], z['Hn']
ALTS['cut_both_READs_stage6'] = diff_summary(alt, (x, h))

assert ALTS['suppress_SET0_all']['field9'] == [0, 0, 0, 0, 0, 2, 0, 2, 0, 2]
assert not any(e in ALTS['suppress_SET0_all']['committed_expressions'] for e in (NEW_READ20, NEW_READ8, NEW_SET0))
assert ALTS['suppress_field30_producer_all']['field9'] == [0, 0, 0, 0, 0, 2, 0, 2, 0, 2]
assert not any(e in ALTS['suppress_field30_producer_all']['committed_expressions'] for e in (NEW_READ20, NEW_READ8))
assert ALTS['cut_READ20_stage3']['final_material_diff'] == [[0, 17, 0, 2]]
assert not any(e == NEW_READ8 for e in ALTS['cut_READ20_stage3']['committed_expressions'])
assert ALTS['cut_READ20_stage4']['field9'][5:10] != [2, 0, 2, 0, 2]
assert ALTS['cut_READ20_stage6_single']['field9'] == [0, 0, 0, 0, 0, 2, 0, 2, 0, 2]
assert ALTS['cut_READ8_stage6_single']['field9'] == [0, 0, 0, 0, 0, 2, 0, 2, 0, 2]
assert ALTS['cut_both_READs_stage6']['field9'][7] == 0
assert ALTS['cut_READ8_all']['final_material_diff'] == [] and ALTS['cut_READ8_all']['final_control_diff'] == []
assert ALTS['cut_READ8_all']['final_state_changed']  # H history only; no visible material/control difference

result = dict(
    schema='Q-GAP13-5-UH2-material-rule-consumption/v1',
    scope=('pure frozen-helper 10-stage projection; static 7-cell construction applied equally to X/H; '
           'original archived H/X differences unchanged; no native calls, no new input token; '
           'all cuts/removals are external diagnostics, not candidate execution or machine gates'),
    prior=dict(previous_load_result_sha256=hashlib.sha256(PREV.read_bytes()).hexdigest(),
               base_boundary_sha256=sha(raw)),
    initial=dict(
        patches=PATCH, patch_X_delta=coords(X0, X), patch_H_delta=coords(H0, H),
        original_H_to_X_difference=ORIGINAL_DELTA, patch_changed_H_to_X_delta=False,
        initial_addr8_word=list(X[0][17:21]), initial_addr20_word=list(X[0][29:33]),
        row2_fields9_13=list(X[2][9:14]), row2_addr12_word=list(X[2][21:25]),
    ),
    archived_baseline=dict(
        field9=BASE_F9,
        necessary_old_maps=[[t, list(m[:3]) + [list(m[3]), [[list(k), v] for k, v in m[4]]]] for t, m in NECESSARY_OLD],
        redundant_old_map_count=len(REDUNDANT_OLD),
        old_material_relation_fields=OLD_MATERIAL_FIELDS,
        archived_prefix_expression_count=len(ARCHIVED_PREFIX),
    ),
    old_preservation=dict(
        candidate_field9=CAND_F9,
        all_necessary_old_maps_present=all(ok for t, ok in NECESSARY_PRESENT),
        necessary_maps_present_count=sum(ok for t, ok in NECESSARY_PRESENT),
        missing_old_maps=[dict(stage=t, map=list(m[:3]) + [list(m[3]), [[list(k), v] for k, v in m[4]]], baseline_redundant=is_red) for t, m, is_red in missing_old],
        all_missing_old_maps_baseline_redundant=all(is_red for t, m, is_red in missing_old),
    ),
    new_material_and_rules=dict(
        new_material_field=30, new_material_value=1, new_material_event_stage=1,
        new_material_outside_archived=30 not in OLD_MATERIAL_FIELDS,
        new_expressions=dict(SET0=list(NEW_SET0), READ20=list(NEW_READ20), READ8=list(NEW_READ8)),
        SET0_stages=[t for t, m, r in NEW_SET0_REC],
        READ20_stages=[t for t, m, r in NEW_READ20_REC],
        READ8_stages=[t for t, m, r in NEW_READ8_REC],
        READ20_stage2_to4=[dict(stage=t, map=m, support=rec['support'][[x['map'] for x in rec['support']].index(m)]) for t, m, rec in NEW_READ20_REC if t in (2, 3, 4)],
        READ8_stages5_to9=[dict(stage=t, map=m, support=rec['support'][[x['map'] for x in rec['support']].index(m)]) for t, m, rec in NEW_READ8_REC],
        stage4_word_addr8=records[4]['word_addr20'],
    ),
    causal_diagnostics=ALTS,
    stage_records=records,
    helper_counts=dict(helper_counts), independent_COMMIT_crosschecks=crosschecks,
    Q_REJECT=q_rejects, native_calls=len(forbidden),
    limits=dict(
        field30_produced_by_relocated_actor2_after_stage0=True,
        field30_consumed_as_word_w1_by_READ20=True,
        READ20_changes_R0_and_old_field17_output=True,
        READ20_creates_second_READ8_word_from_field17_write=True,
        READ8_duplicate_RELATIVE_TO_READ20_after_birth=True,
        phase6_group_cut_both_READs_loses_next_positive_field9=True,
        phase6_single_READ_cut_no_loss=True,
        old_necessary_maps_all_preserved=True,
        old_redundant_map_identities_not_all_preserved=True,
        new_material_fields_after_field30=[],
        new_material_successor_beyond_old_field17=False,
        whole_candidate_adds_new_operator_law=False,
        whole_candidate_natural_origin=False,
        recursive_accumulation_established=False,
    ),
)
(HERE / 'jcc1b_material_rule_consumption_analysis_result.json').write_bytes(canon(result) + b'\n')
print('candidate f9', CAND_F9, 'necessary', sum(ok for t, ok in NECESSARY_PRESENT),
      'missing old', len(missing_old), 'of which necessary', sum(1 for x in missing_old if not x[2]))
print('new field30 stages', [i for i, z in enumerate(steps) if any(m[1] == 30 for m in z['mat'])])
print('READ20 stages', [t for t, m, r in NEW_READ20_REC], 'READ8 stages', [t for t, m, r in NEW_READ8_REC])
print('cut suppress SET0 f9', ALTS['suppress_SET0_all']['field9'])
print('cut stage3 READ20 diff', ALTS['cut_READ20_stage3']['final_material_diff'],
      'group stage6 f9', ALTS['cut_both_READs_stage6']['field9'])
