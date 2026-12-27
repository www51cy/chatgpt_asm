#!/usr/bin/env python3
"""A: twelve-cell static construction (11 material + 1 child control) extending
the audited cross-row chain with a second-round material feedback:
row2 SET0 target45 -> actor2 writes row0.field54=2 -> new W44 produces
row2 fields15/16/17 -> row2.field9 1->2 at stage5 -> SET0 consumes that new
material and retargets row2 P0 45->46 at stage6 -> actor2 writes new
row0.field55=2 at stage7 -> LOAD4 reads new target/own row2.field55=0 and
changes R0 -> actor2 writes row0.field55=0 at stage8. Old F stays exact.

Pure frozen-helper ten-stage projections; all cuts are diagnostics."""
from pathlib import Path
import collections, gzip, hashlib, json, sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
SOURCE = HERE / 'jcc1b_synced_widechar_startup_analysis.py'
PREV = HERE / 'jcc1b_multirule_crossrow_feedback_analysis_result.json'
DAUD = HERE / 'JCC1B_CROSSROW_FEEDBACK_STARTUP_INDEPENDENT_AUDIT.md'
for path, digest in [
    (SOURCE, 'd9383b396ec4e61606b49e3e39136912cebe0434eae1e67453246b775eadab8b'),
    (PREV, '3b09ebef566feadd100c233d423c3635b7c35b69caba45f648106741cfe7fbca'),
    (DAUD, '7f827c757feac05a9ecfbd04d7611a3af23f15e6c869d53e020b0dc02ca7b2af'),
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

OLD_MAPS = []
for i in range(1, 11):
    e = json.loads(gzip.decompress((RAW / f'event_{i:02}.json.gz').read_bytes()))
    OLD_MAPS.append([
        (r['actor'], r['address'], r['kind'], tuple(r['word']),
         tuple((tuple(k), v) for k, v in r['writes']))
        for r in e['committed_participating']
    ])
OLD_FIELDS = sorted({k[1] for maps in OLD_MAPS for m in maps for k, v in m[4]
                     if 9 <= k[1] < 101})
OLD_COORDS = sorted({k for maps in OLD_MAPS for m in maps for k, v in m[4]
                     if 9 <= k[1] < 101})

HANDLE_ROW2 = (1 << 9) | (2 << 1) | 1
PATCH = [
    (0, 7, HANDLE_ROW2), (0, 53, 0), (0, 54, 0),
    (2, 9, 1), (2, 11, 1), (2, 12, 2), (2, 14, 0), (2, 17, 0),
    (2, 21, 1), (2, 22, 0), (2, 24, 1), (2, 54, 2),
]
X = patch(X0, PATCH)
H = patch(H0, PATCH)
EXPECTED_XDELTA = [
    [0, 7, 0, 517], [0, 53, 2, 0], [0, 54, 1, 0],
    [2, 9, 2, 1], [2, 11, 0, 1], [2, 12, 0, 2], [2, 14, 1, 0],
    [2, 17, 2, 0], [2, 21, 2, 1], [2, 22, 1, 0], [2, 24, 0, 1],
    [2, 54, 1, 2],
]
assert coords(X0, X) == EXPECTED_XDELTA
assert coords(H0, H) == EXPECTED_XDELTA
assert coords(H, X) == ORIGINAL_DELTA
assert X[2][54] == 2 and X[0][53:57] == (0, 0, 0, 0)


def run_proj(x, h, cut_pred=None, cut_stage_map=None, original=False):
    if original:
        x, h = X0, H0
    out = []
    for t in range(10):
        q = prep(x, h, t, tape[t])
        remove = set()
        if cut_pred is not None:
            remove |= {mapkey(r) for r in q['eligible'] if cut_pred(t, r)}
        if cut_stage_map is not None and cut_stage_map[0] == t:
            remove.add(mapkey(cut_stage_map[1]))
        z = project(q, frozenset(remove))
        out.append(z)
        x, h = z['Y'], z['Hn']
    return out, (x, h)


BASE_STEPS, BASE_END = run_proj(X0, H0, original=True)
BASE_F9 = [z['Y'][0][9] for z in BASE_STEPS]
assert BASE_F9 == [0, 0, 0, 0, 0, 2, 0, 2, 0, 2]
NEC_OLD = []
RED_OLD = []
for t, z in enumerate(BASE_STEPS):
    for r in z['commit']:
        alt, _ = run_proj(X0, H0, cut_stage_map=(t, r), original=True)
        ok = [zz['Y'][0][9] for zz in alt][5:10] == [2, 0, 2, 0, 2]
        (RED_OLD if ok else NEC_OLD).append((t, mapkey(r)))
assert len(NEC_OLD) == 11 and len(RED_OLD) == 12

sys.setprofile(guard)
try:
    x, h = X, H
    STEPS, RECORDS, CP = [], [], []
    for t in range(10):
        q = prep(x, h, t, tape[t])
        z = project(q)
        wcp, bcp = checkpoint(z['Y'], z['Hn'], t + 1, tape, t + 1, st.GRANT - z['cost'])
        assert uh.restore_uh2(bcp).checkpoint() == bcp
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
            row0_word_addr44=list(qz['pre'][0][53:57]),
            row0_word_addr36=list(qz['pre'][0][45:49]),
            row2_word_addr4=list(qz['pre'][2][13:17]),
            row2_word_addr8=list(qz['pre'][2][17:21]),
            row2_digest_fields=list(qz['pre'][2][9:14]),
            checkpoint_sha256=sha(bcp), checkpoint_world_digest=wcp.digest(),
            checkpoint_image=wcp.image(),
        )
        STEPS.append(z); RECORDS.append(rec); CP.append(sha(bcp))
        x, h = z['Y'], z['Hn']
    FINAL_STATE = (x, h)
finally:
    sys.setprofile(None)
assert not forbidden and q_rejects == 0
assert all(z['status'] == 'COMMIT' and z['cost'] <= st.GRANT for z in STEPS)
CAND_F9 = [z['Y'][0][9] for z in STEPS]
assert CAND_F9 == [0, 0, 0, 0, 0, 2, 0, 2, 0, 2]
CAND_MAPS = [[mapkey(r) for r in z['commit']] for z in STEPS]

assert all(m in CAND_MAPS[t] for t, m in NEC_OLD)
MISSING_OLD = [(t, m) for t in range(10) for m in OLD_MAPS[t] if m not in CAND_MAPS[t]]
assert all((t, m) in RED_OLD for t, m in MISSING_OLD)
CAND_OLD_NEC = []
for t, z in enumerate(STEPS):
    for r in z['commit']:
        m = mapkey(r)
        if m in OLD_MAPS[t]:
            alt, _ = run_proj(X, H, cut_stage_map=(t, r))
            if [zz['Y'][0][9] for zz in alt][5:10] != [2, 0, 2, 0, 2]:
                CAND_OLD_NEC.append((t, m))
assert all((t, m) in CAND_OLD_NEC for t, m in NEC_OLD)

# Archived prefix and new expressions.
PREFIX = set()
for i in range(11):
    wi = uh.restore_uh2(gzip.decompress((RAW / f'boundary_{i:02}.json.gz').read_bytes()))
    rows_i = wi.base.rows
    active = tuple(j for j, r in enumerate(rows_i) if r[1] in (2, 3))
    occ = tuple(j for j, r in enumerate(rows_i) if r[1])
    for j in active:
        for addr in range(0, 92, 4):
            rr = rel.derive(rows_i, j, addr, wi.base.tick, occ, active)
            if rr is not None:
                PREFIX.add((rr.actor, rr.address, rr.kind, rr.word))
NEW = {
    'READ_ROW2_8': (2, 8, 'READ', (0, 1, 0, 0)),
    'SET0_ROW2_12': (2, 12, 'SET0', (1, 0, 0, 1)),
    'LOAD_ROW2_4_A': (2, 4, 'LOAD', (2, 0, 2, 0)),
    'LOAD_ROW2_4_B': (2, 4, 'LOAD', (2, 0, 2, 2)),
    'WRITE_ROW0_44_A': (0, 44, 'WRITE', (0, 2, 0, 0)),
    'WRITE_ROW0_44_B': (0, 44, 'WRITE', (0, 2, 2, 0)),
}
assert all(e not in PREFIX for e in NEW.values())

def recs_for(expr):
    return [(t, mapkey(r), RECORDS[t]) for t in range(10) for r in STEPS[t]['commit']
            if (r.actor, r.address, r.kind, r.word) == expr]
NEW_REC = {k: recs_for(v) for k, v in NEW.items()}
ALL_NEW = sorted({m[:4] for t in range(10) for m in CAND_MAPS[t] if m[:4] not in PREFIX})

# Important material events and exact stages.
MATS = [[t] + m for t, z in enumerate(STEPS) for m in z['mat']]
assert [1, 0, 54, 0, 2] in MATS
assert [2, 2, 15, 0, 2] in MATS
assert [3, 2, 16, 0, 2] in MATS
assert [4, 2, 17, 0, 2] in MATS
assert [5, 2, 9, 1, 2] in MATS
assert [7, 0, 55, 0, 2] in MATS
assert [8, 0, 55, 2, 0] in MATS
# Gate background (if any) is distinguished from relation material changes.
GATES = [(t, r['gate_changes']) for t, r in enumerate(RECORDS) if r['gate_changes']]

# Exact consumer GETs.
def get_rec(t, expr):
    return next(x for x in RECORDS[t]['support'] if x['map'][:4] == expr)

SET0_S6 = get_rec(6, NEW['SET0_ROW2_12'])
LOAD_S7 = get_rec(7, NEW['LOAD_ROW2_4_B'])
LOAD_S4 = get_rec(4, NEW['LOAD_ROW2_4_B'])
W44_S2 = get_rec(2, NEW['WRITE_ROW0_44_A'])
assert any(k == [2, 9] and v == 2 for k, v in SET0_S6['actual_gets'])
assert any(k == [0, 54] and v == 2 for k, v in W44_S2['actual_gets'])
assert any(k == [2, 55] and v == 0 for k, v in LOAD_S7['actual_gets'])
assert any(k == [2, 54] and v == 2 for k, v in LOAD_S4['actual_gets'])
assert 2 in [k[0] for k in SET0_S6['support']]


def summarize(alt, end):
    return dict(
        field9=[z['Y'][0][9] for z in alt],
        old_phase=([z['Y'][0][9] for z in alt][5:10] == [2, 0, 2, 0, 2]),
        material_events=[[t] + m for t, z in enumerate(alt) for m in z['mat']],
        final_material_diff=coords(FINAL_STATE[0], end[0], 9, 102),
        final_control_diff=coords(FINAL_STATE[0], end[0], 0, 9),
        final_H_diff=coords(FINAL_STATE[1], end[1]),
        new_exprs=sorted({m[:4] for z in alt for m in [mapkey(r) for r in z['commit']]
                          if m[:4] not in PREFIX}),
    )

ALTS = {}
def old_rel(t, r):
    return ((r.actor == 0 and r.address in (0, 4)) or
            (r.actor in (1, 2) and r.address == 48))

alt, end = run_proj(X, H, cut_pred=lambda t, r: not old_rel(t, r))
ALTS['suppress_all_non_old_relations'] = summarize(alt, end)
assert ALTS['suppress_all_non_old_relations']['old_phase']
assert ALTS['suppress_all_non_old_relations']['new_exprs'] == []

# single stage1 row0.field54 producer
r54 = next(r for r in STEPS[1]['commit'] if r.actor == 2 and r.address == 48 and ((0, 54), 2) in r.writes)
ALTS['single_cut_stage1_field54_producer'] = summarize(*run_proj(X, H, cut_stage_map=(1, r54)))
assert ALTS['single_cut_stage1_field54_producer']['old_phase']

# decisive W44 stage5 (row2.field9 1->2), SET0 stage6, LOAD4 stage7/all, actor2 stage7/8 field55
for label, t, addr, actor in [
    ('cut_W44_stage5_row2_field9', 5, 44, 0),
    ('cut_W44_stage2_first_row2_field15', 2, 44, 0),
    ('cut_SET0_stage6_retarget', 6, 12, 2),
    ('cut_LOAD4_stage7_new_target_read', 7, 4, 2),
]:
    rr = next(r for r in STEPS[t]['commit'] if r.actor == actor and r.address == addr)
    ALTS[label] = summarize(*run_proj(X, H, cut_stage_map=(t, rr)))
    assert ALTS[label]['old_phase']
ALTS['cut_LOAD4_all'] = summarize(*run_proj(X, H, cut_pred=lambda t, r: r.actor == 2 and r.address == 4 and r.kind == 'LOAD'))
assert ALTS['cut_LOAD4_all']['old_phase']
for t in (7, 8):
    rr = next(r for r in STEPS[t]['commit'] if r.actor == 2 and r.address == 48)
    ALTS[f'cut_actor2_stage{t}_field55'] = summarize(*run_proj(X, H, cut_stage_map=(t, rr)))
    assert ALTS[f'cut_actor2_stage{t}_field55']['old_phase']

# Assert decisive second-round necessities visible in final states.
assert ALTS['single_cut_stage1_field54_producer']['final_material_diff']
assert [2, 15, 2, 0] in ALTS['single_cut_stage1_field54_producer']['final_material_diff']
assert [2, 16, 2, 0] in ALTS['single_cut_stage1_field54_producer']['final_material_diff']
assert [2, 17, 2, 0] in ALTS['single_cut_stage1_field54_producer']['final_material_diff']
assert ALTS['cut_W44_stage5_row2_field9']['final_control_diff']
assert ALTS['cut_SET0_stage6_retarget']['final_control_diff']
assert [0, 55, 0, 2] in ALTS['cut_LOAD4_stage7_new_target_read']['final_material_diff']
assert ALTS['cut_LOAD4_all']['final_material_diff'] == [[0, 55, 0, 2]]
assert ALTS['cut_actor2_stage8_field55']['final_material_diff'] == [[0, 55, 0, 2]]

result = dict(
    schema='Q-GAP13-5-UH2-second-round-material-feedback/v1',
    scope=('pure frozen-helper ten-stage projection; 12-cell static construction (11 material cells + child handle) '
           'applied equally to X/H; original archived H/X differences unchanged; no native calls, no new input token; cuts are diagnostics'),
    prior=dict(
        previous_crossrow_sha256=hashlib.sha256(PREV.read_bytes()).hexdigest(),
        d_audit_sha256=hashlib.sha256(DAUD.read_bytes()).hexdigest(),
        audited_head='18fd4a5080740ddc77953dbafb686b59c8f26822',
        base_boundary_sha256=sha(raw),
    ),
    initial=dict(
        patch=PATCH, X_patch_delta=coords(X0, X), H_patch_delta=coords(H0, H),
        original_H_to_X_difference=ORIGINAL_DELTA, patch_changed_H_to_X_delta=False,
        material_cells=[c for c in PATCH if c[0] != 0 or c[1] != 7], child_handle=PATCH[0],
        row0_addr44_initial=list(X[0][53:57]),
        row2_fields9_13=list(X[2][9:14]), row2_own_field54=X[2][54],
        row2_addr12_word=list(X[2][21:25]),
    ),
    old_baseline=dict(
        field9=BASE_F9, old_material_fields=OLD_FIELDS,
        old_material_coordinates=[list(k) for k in OLD_COORDS],
        necessary_old_count=len(NEC_OLD), necessary_old_maps=[
            [t, [m[0], m[1], m[2], list(m[3]), [[list(k), v] for k, v in m[4]]]] for t, m in NEC_OLD],
    ),
    old_preservation=dict(
        candidate_field9=CAND_F9, old_five_phase_preserved=CAND_F9[5:10] == [2, 0, 2, 0, 2],
        all_baseline_necessary_present=all(m in CAND_MAPS[t] for t, m in NEC_OLD),
        baseline_necessary_present_count=sum(m in CAND_MAPS[t] for t, m in NEC_OLD),
        candidate_old_maps_necessary_count=len(CAND_OLD_NEC),
        candidate_newly_necessary_old_maps=[[t, list(m[0:3]) + [list(m[3]), [[list(k), v] for k, v in m[4]]]] for t, m in CAND_OLD_NEC if (t, m) not in NEC_OLD],
        missing_old_maps=[[t, list(m[0:3]) + [list(m[3]), [[list(k), v] for k, v in m[4]]], (t, m) in RED_OLD] for t, m in MISSING_OLD],
        all_missing_baseline_redundant=all((t, m) in RED_OLD for t, m in MISSING_OLD),
    ),
    new_structure=dict(
        archived_prefix_count=len(PREFIX), named_new_expressions={k: list(v) for k, v in NEW.items()},
        all_new_committed_expressions=[list(x) for x in ALL_NEW],
        named_new_record_stages={k: [t for t, m, r in v] for k, v in NEW_REC.items()},
        gate_changes=GATES,
        relation_material_events=MATS,
        second_round_evidence=dict(
            row2_field9_change_event=[5, 2, 9, 1, 2],
            set0_retarget_stage=6, row2_P0_change=[45, 46],
            new_target_field55_events=[[7, 0, 55, 0, 2], [8, 0, 55, 2, 0]],
            LOAD4_stage7_actual_get=LOAD_S7['actual_gets'],
            SET0_stage6_actual_get=SET0_S6['actual_gets'],
            LOAD4_stage4_actual_get=LOAD_S4['actual_gets'],
        ),
    ),
    causal_diagnostics=ALTS,
    stage_records=RECORDS,
    helper_counts=dict(helper_counts), independent_COMMIT_crosschecks=crosschecks,
    Q_REJECT=q_rejects, native_calls=len(forbidden),
    limits=dict(
        old_baseline_necessary_maps_all_preserved=True,
        old_all_map_identity_preserved=False,
        child_handle_preexisting_engineering_connection=True,
        second_round_new_material_field55=True,
        second_round_material_consumed_by_changed_LOAD4_target=True,
        field55_word_arg_parity_unchanged=True,
        feedback_group_delayed_but_repeatable=True,
        READ36_absent_in_this_candidate=True,
        no_native_admission=True,
        no_synchronized_input_startup=True,
        recursive_accumulation_established=False,
        natural_origin=False,
    ),
)
(HERE / 'jcc1b_second_round_material_feedback_analysis_result.json').write_bytes(canon(result) + b'\n')
print('f9', CAND_F9, 'missing old', len(MISSING_OLD), 'cand old nec', len(CAND_OLD_NEC))
print('new expr stages', {k: [t for t, m, r in v] for k, v in NEW_REC.items()})
print('cuts', {k: (v['field9'][5:10], v['final_material_diff'], v['final_control_diff']) for k, v in ALTS.items()})
