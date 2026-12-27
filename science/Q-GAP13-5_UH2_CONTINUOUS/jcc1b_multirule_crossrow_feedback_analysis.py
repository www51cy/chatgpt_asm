#!/usr/bin/env python3
"""A: nine-cell static initial-material construction on boundary_00.
New material field46 is produced by the relocated existing actor2 WRITE;
it turns row0 addr36 word 0000 into WRITE2000. That new WRITE produces
new row2 materials fields15=2,16=2,17=2 and feeds a new row2 LOAD rule
whose word consumes field15/16 and reads static row2 field46=1 into R0.
That R0 changes actor2's field46 product 2->1, turning addr36 WRITE into
a second new READ rule. Old field9 five-phase remains exact and all 11
baseline causally necessary old maps remain present.

Pure frozen-helper 10-stage projections; all removals/cuts are diagnostics."""
from pathlib import Path
import collections, gzip, hashlib, json, sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
SOURCE = HERE / 'jcc1b_synced_widechar_startup_analysis.py'
PREV = HERE / 'jcc1b_material_rule_consumption_analysis_result.json'
DAUD = HERE / 'JCC1B_MATERIAL_RULE_FORMATION_INDEPENDENT_AUDIT.md'
for path, digest in [
    (SOURCE, 'd9383b396ec4e61606b49e3e39136912cebe0434eae1e67453246b775eadab8b'),
    (PREV, '53ed39d1f197c152a92039ff4fcd90dac3fb1fefc7a6e807921e09abb4177297'),
    (DAUD, '479768c5726b48b57dce4443439c7304a9685197e794c07e25d0e02a0fe01a0f'),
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

# Archived committed maps / necessary-map baseline under fixed field9 target.
OLD_MAPS = []
for i in range(1, 11):
    e = json.loads(gzip.decompress((RAW / f'event_{i:02}.json.gz').read_bytes()))
    OLD_MAPS.append([
        (r['actor'], r['address'], r['kind'], tuple(r['word']),
         tuple((tuple(k), v) for k, v in r['writes'])
        ) for r in e['committed_participating']
    ])
OLD_MATERIAL_FIELDS = sorted({k[1] for maps in OLD_MAPS for m in maps for k, v in m[4]
                              if 9 <= k[1] < 101})
OLD_COORDINATES = sorted({k for maps in OLD_MAPS for m in maps for k, v in m[4]
                          if 9 <= k[1] < 101})

HANDLE_ROW2 = (1 << 9) | (2 << 1) | 1  # complete legal child handle to row2
assert HANDLE_ROW2 == 517
PATCH = [
    # row2 own data: fields9..13=(2,1,0,2,2) -> SET0 digest 37; field14=0 extends addr4 word LOAD
    (2, 12, 2), (2, 14, 0),
    # row2 addr8 word fields17..20=(0,1,0,0): new READ
    (2, 17, 0),
    # row2 addr12 word fields21..24=(1,0,0,1): new SET0
    (2, 21, 1), (2, 22, 0), (2, 24, 1),
    # row0 child pointer to row2; addr36 word fields45..48=(0,0,0,0)
    (0, 7, HANDLE_ROW2), (0, 45, 0), (0, 46, 0),
]
X = patch(X0, PATCH)
H = patch(H0, PATCH)
EXPECTED_XDELTA = [
    [0, 7, 0, 517], [0, 45, 2, 0], [0, 46, 1, 0],
    [2, 12, 0, 2], [2, 14, 1, 0], [2, 17, 2, 0],
    [2, 21, 2, 1], [2, 22, 1, 0], [2, 24, 0, 1],
]
assert coords(X0, X) == EXPECTED_XDELTA
assert coords(H0, H) == EXPECTED_XDELTA
assert coords(H, X) == ORIGINAL_DELTA
assert tuple(X[0][45:49]) == (0, 0, 0, 0)
assert tuple(X[2][9:14]) == (2, 1, 0, 2, 2)
assert tuple(X[2][13:17]) == (2, 0, 0, 0)
assert tuple(X[2][17:21]) == (0, 1, 0, 0)
assert tuple(X[2][21:25]) == (1, 0, 0, 1)
assert X[2][46] == 1


def run_projection(x, h, cut_map_fn=None, cut_stage_map=None, replace_original=False):
    if replace_original:
        x, h = X0, H0
    out = []
    for t in range(10):
        q = prep(x, h, t, tape[t])
        remove = set()
        if cut_map_fn is not None:
            remove |= {mapkey(r) for r in q['eligible'] if cut_map_fn(t, r)}
        if cut_stage_map is not None and cut_stage_map[0] == t:
            remove.add(mapkey(cut_stage_map[1]))
        z = project(q, frozenset(remove))
        out.append(z)
        x, h = z['Y'], z['Hn']
    return out, (x, h)


# Original archive baseline and baseline causal-necessary old maps.
BASE_STEPS, BASE_END = run_projection(X0, H0, replace_original=True)
BASE_F9 = [z['Y'][0][9] for z in BASE_STEPS]
assert BASE_F9 == [0, 0, 0, 0, 0, 2, 0, 2, 0, 2]
NECESSARY_OLD = []
REDUNDANT_OLD = []
for t, z in enumerate(BASE_STEPS):
    for r in z['commit']:
        alt, _ = run_projection(X0, H0, cut_stage_map=(t, r), replace_original=True)
        ok = [zz['Y'][0][9] for zz in alt][5:10] == [2, 0, 2, 0, 2]
        (REDUNDANT_OLD if ok else NECESSARY_OLD).append((t, mapkey(r)))
assert len(NECESSARY_OLD) == 11 and len(REDUNDANT_OLD) == 12

# Main candidate projection.
sys.setprofile(guard)
try:
    x, h = X, H
    STEPS, RECORDS, STATES, CP_HASHES = [], [], [], []
    for t in range(10):
        q = prep(x, h, t, tape[t])
        z = project(q)
        w_cp, b_cp = checkpoint(z['Y'], z['Hn'], t + 1, tape, t + 1, st.GRANT - z['cost'])
        assert uh.restore_uh2(b_cp).checkpoint() == b_cp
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
            row0_word_addr36=list(qz['pre'][0][45:49]),
            row2_word_addr4=list(qz['pre'][2][13:17]),
            row2_word_addr8=list(qz['pre'][2][17:21]),
            checkpoint_sha256=sha(b_cp), checkpoint_world_digest=w_cp.digest(),
            checkpoint_image=w_cp.image(),
        )
        STEPS.append(z); RECORDS.append(rec); STATES.append((x, h)); CP_HASHES.append(sha(b_cp))
        x, h = z['Y'], z['Hn']
    FINAL_STATE = (x, h)
finally:
    sys.setprofile(None)
assert not forbidden and q_rejects == 0
assert all(z['status'] == 'COMMIT' and z['cost'] <= st.GRANT for z in STEPS)
CAND_F9 = [z['Y'][0][9] for z in STEPS]
assert CAND_F9 == [0, 0, 0, 0, 0, 2, 0, 2, 0, 2]
CAND_MAPS = [[mapkey(r) for r in z['commit']] for z in STEPS]

# Baseline-necessary old maps remain exact; missing old maps are baseline redundant.
assert all(m in CAND_MAPS[t] for t, m in NECESSARY_OLD)
MISSING_OLD = [(t, m) for t in range(10) for m in OLD_MAPS[t] if m not in CAND_MAPS[t]]
assert all((t, m) in REDUNDANT_OLD for t, m in MISSING_OLD)
# Old maps that become newly necessary inside the candidate (recompute, do not guess).
CAND_OLD_NECESSARY = []
for t, z in enumerate(STEPS):
    for r in z['commit']:
        m = mapkey(r)
        if m in OLD_MAPS[t]:
            alt, _ = run_projection(X, H, cut_stage_map=(t, r))
            if [zz['Y'][0][9] for zz in alt][5:10] != [2, 0, 2, 0, 2]:
                CAND_OLD_NECESSARY.append((t, m))
assert all((t, m) in CAND_OLD_NECESSARY for t, m in NECESSARY_OLD)

# Archived derivation prefix and new expressions.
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
NEW_EXPR = {
    'READ_ROW2_8': (2, 8, 'READ', (0, 1, 0, 0)),
    'SET0_ROW2_12': (2, 12, 'SET0', (1, 0, 0, 1)),
    'LOAD_ROW2_4_A': (2, 4, 'LOAD', (2, 0, 2, 0)),
    'LOAD_ROW2_4_B': (2, 4, 'LOAD', (2, 0, 2, 2)),
    'WRITE_ROW0_36': (0, 36, 'WRITE', (0, 2, 0, 0)),
    'READ_ROW0_36': (0, 36, 'READ', (0, 1, 0, 0)),
}
assert all(e not in ARCHIVED_PREFIX for e in NEW_EXPR.values())
ALL_NEW_EXPR_COMMITTED = sorted({m[:4] for t in range(10) for m in CAND_MAPS[t]
                                 if m[:4] not in ARCHIVED_PREFIX})

def records_for(expr):
    return [(t, mapkey(r), RECORDS[t]) for t in range(10) for r in STEPS[t]['commit']
            if (r.actor, r.address, r.kind, r.word) == expr]

NEW_REC = {k: records_for(v) for k, v in NEW_EXPR.items()}
assert [t for t, m, r in NEW_REC['READ_ROW2_8']] == [0]
assert [t for t, m, r in NEW_REC['SET0_ROW2_12']] == [0, 1]
assert [t for t, m, r in NEW_REC['LOAD_ROW2_4_A']] == [3]
assert [t for t, m, r in NEW_REC['LOAD_ROW2_4_B']] == [4, 5]
assert [t for t, m, r in NEW_REC['WRITE_ROW0_36']] == [2, 3, 4, 5]
assert [t for t, m, r in NEW_REC['READ_ROW0_36']] == [6, 7, 8, 9]

# New material coordinates and their exact changes.
MATERIAL_EVENTS = [[t] + m for t, z in enumerate(STEPS) for m in z['mat']]
NEW_COORD_EVENTS = []
for ev in MATERIAL_EVENTS:
    t, j, k, u, v = ev
    coord = (j, k)
    if coord not in [(0, 9), (0, 12), (0, 15), (0, 16), (0, 17)]:
        NEW_COORD_EVENTS.append(ev)
assert [e for e in NEW_COORD_EVENTS if e[1:3] == [0, 46]] == [[1, 0, 46, 0, 2], [5, 0, 46, 2, 1]]
assert [e for e in NEW_COORD_EVENTS if e[1:4] == [2, 15, 0]] == [[2, 2, 15, 0, 2]]
assert [e for e in NEW_COORD_EVENTS if e[1:4] == [2, 16, 0]] == [[3, 2, 16, 0, 2]]
assert [e for e in NEW_COORD_EVENTS if e[1:4] == [2, 17, 0]] == [[4, 2, 17, 0, 2]]
assert [e for e in NEW_COORD_EVENTS if e[1] == 0 and e[2] == 9] == []
assert 46 not in OLD_MATERIAL_FIELDS

def expr_record(t, expr):
    rec = RECORDS[t]
    return next(x for x in rec['support'] if x['map'][:4] == expr)

# Definite actual GETs by the new rules.
READ_ROW2_GET = expr_record(0, NEW_EXPR['READ_ROW2_8'])
WRITE36_GET = expr_record(2, NEW_EXPR['WRITE_ROW0_36'])
LOAD_A_GET = expr_record(3, NEW_EXPR['LOAD_ROW2_4_A'])
LOAD_B_GET = expr_record(4, NEW_EXPR['LOAD_ROW2_4_B'])
READ36_GET6 = expr_record(6, NEW_EXPR['READ_ROW0_36'])
READ36_GET9 = expr_record(9, NEW_EXPR['READ_ROW0_36'])
assert any(k == [2, 15] and v == 2 for k, v in LOAD_A_GET['actual_gets'])
assert any(k == [2, 16] and v == 2 for k, v in LOAD_B_GET['actual_gets'])
assert any(k == [2, 46] and v == 1 for k, v in LOAD_B_GET['actual_gets'])
assert any(k == [0, 46] and v == 2 for k, v in WRITE36_GET['actual_gets'])
assert any(k == [0, 46] and v == 1 for k, v in READ36_GET6['actual_gets'])
assert any(k == [0, 9] and v == 2 for k, v in READ36_GET6['actual_gets'])
assert any(k == [0, 9] and v == 0 for k, v in READ36_GET9['actual_gets'])

# Causal diagnostic cuts.
def summarize(alt, end):
    return dict(
        field9=[z['Y'][0][9] for z in alt],
        old_phase=([z['Y'][0][9] for z in alt][5:10] == [2, 0, 2, 0, 2]),
        final_material_diff=coords(FINAL_STATE[0], end[0], 9, 102),
        final_control_diff=coords(FINAL_STATE[0], end[0], 0, 9),
        final_H_diff=coords(FINAL_STATE[1], end[1]),
        new_committed_expressions=sorted({m[:4] for z in alt for m in [mapkey(r) for r in z['commit']]
                                          if m[:4] not in ARCHIVED_PREFIX}),
    )

# Old relation predicate for full-branch removal.
def is_old_relation(t, r):
    return ((r.actor == 0 and r.address in (0, 4)) or
            (r.actor in (1, 2) and r.address == 48))

ALTS = {}
alt, end = run_projection(X, H, cut_map_fn=lambda t, r: not is_old_relation(t, r))
ALTS['suppress_all_non_old_relations'] = summarize(alt, end)
assert ALTS['suppress_all_non_old_relations']['field9'] == [0, 0, 0, 0, 0, 2, 0, 2, 0, 2]
assert ALTS['suppress_all_non_old_relations']['new_committed_expressions'] == []

# single stage1 producer of row0 field46=2
r46s1 = next(r for r in STEPS[1]['commit'] if r.actor == 2 and r.address == 48 and ((0, 46), 2) in r.writes)
alt, end = run_projection(X, H, cut_stage_map=(1, r46s1))
ALTS['single_cut_stage1_field46_producer'] = summarize(alt, end)
assert ALTS['single_cut_stage1_field46_producer']['old_phase']
for key in ('READ_ROW2_8', 'SET0_ROW2_12'):
    pass  # these can remain; downstream new material/rule chain must vanish
assert not any(e in ALTS['single_cut_stage1_field46_producer']['new_committed_expressions']
               for e in (NEW_EXPR['WRITE_ROW0_36'], NEW_EXPR['READ_ROW0_36'], NEW_EXPR['LOAD_ROW2_4_B']))

# stage2 W36 WRITE cut, all LOAD4 cut, READ36 stage8/all cuts
r_w36s2 = next(r for r in STEPS[2]['commit'] if r.actor == 0 and r.address == 36 and r.kind == 'WRITE')
ALTS['cut_W36_stage2'] = summarize(*run_projection(X, H, cut_stage_map=(2, r_w36s2)))
assert ALTS['cut_W36_stage2']['old_phase']
ALTS['cut_LOAD4_all'] = summarize(*run_projection(X, H, cut_map_fn=lambda t, r: r.actor == 2 and r.address == 4 and r.kind == 'LOAD'))
assert ALTS['cut_LOAD4_all']['old_phase']
r_read36s8 = next(r for r in STEPS[8]['commit'] if r.actor == 0 and r.address == 36 and r.kind == 'READ')
ALTS['cut_READ36_stage8'] = summarize(*run_projection(X, H, cut_stage_map=(8, r_read36s8)))
assert not ALTS['cut_READ36_stage8']['old_phase']
ALTS['cut_READ36_all'] = summarize(*run_projection(X, H, cut_map_fn=lambda t, r: r.actor == 0 and r.address == 36 and r.kind == 'READ'))
assert ALTS['cut_READ36_all']['old_phase']

# Optional SET0-only suppression reveals READ8 would remain; record as coupling boundary.
ALTS['suppress_SET0_only'] = summarize(*run_projection(X, H, cut_map_fn=lambda t, r: (r.actor, r.address, r.kind, r.word) == NEW_EXPR['SET0_ROW2_12']))

result = dict(
    schema='Q-GAP13-5-UH2-multirule-crossrow-feedback/v1',
    scope=('pure frozen-helper ten-stage projections; 9-cell static material construction applied equally to X/H; '
           'original archived H/X differences unchanged; no native calls, no new input token; all cuts are diagnostics'),
    prior=dict(
        previous_result_sha256=hashlib.sha256(PREV.read_bytes()).hexdigest(),
        d_audit_sha256=hashlib.sha256(DAUD.read_bytes()).hexdigest(),
        previous_result_commit='7c7aeeb38c9a3114bf67961a339ea4df1df7a398',
        d_audit_commit='2e2e0fe3453cb2dfb96db42ff501fe6292dbf463',
        base_boundary_sha256=sha(raw),
    ),
    initial=dict(
        patch=PATCH, X_patch_delta=coords(X0, X), H_patch_delta=coords(H0, H),
        original_H_to_X_difference=ORIGINAL_DELTA, patch_changed_H_to_X_delta=False,
        row0_child=X[0][7], row0_addr36_initial_word=list(X[0][45:49]),
        row2_fields9_13=list(X[2][9:14]), row2_fields13_16=list(X[2][13:17]),
        row2_addr12_word=list(X[2][21:25]), row2_own_field46_initial=X[2][46],
    ),
    old_baseline=dict(
        field9=BASE_F9, old_material_numeric_fields=OLD_MATERIAL_FIELDS,
        old_material_coordinates=[list(k) for k in OLD_COORDINATES],
        necessary_old_map_count=len(NECESSARY_OLD),
        necessary_old_maps=[[t, [m[0], m[1], m[2], list(m[3]), [[list(k), v] for k, v in m[4]]]] for t, m in NECESSARY_OLD],
        redundant_old_map_count=len(REDUNDANT_OLD),
    ),
    old_preservation=dict(
        candidate_field9=CAND_F9, old_five_phase_preserved=CAND_F9[5:10] == [2, 0, 2, 0, 2],
        all_baseline_necessary_present=all(m in CAND_MAPS[t] for t, m in NECESSARY_OLD),
        baseline_necessary_present_count=sum(m in CAND_MAPS[t] for t, m in NECESSARY_OLD),
        candidate_old_maps_necessary_count=len(CAND_OLD_NECESSARY),
        candidate_old_maps_newly_necessary=[[t, list(m[0:3]) + [list(m[3]), [[list(k), v] for k, v in m[4]]]] for t, m in CAND_OLD_NECESSARY if (t, m) not in NECESSARY_OLD],
        missing_old_maps=[[t, list(m[0:3]) + [list(m[3]), [[list(k), v] for k, v in m[4]]], (t, m) in REDUNDANT_OLD] for t, m in MISSING_OLD],
        all_missing_baseline_redundant=all((t, m) in REDUNDANT_OLD for t, m in MISSING_OLD),
    ),
    new_relations_and_materials=dict(
        archived_prefix_expression_count=len(ARCHIVED_PREFIX),
        named_new_expressions={k: list(v) for k, v in NEW_EXPR.items()},
        all_new_committed_expressions=[list(x) for x in ALL_NEW_EXPR_COMMITTED],
        new_material_events=NEW_COORD_EVENTS,
        row0_field46_outside_old_numeric=46 not in OLD_MATERIAL_FIELDS,
        row2_new_coordinates=['row2.field15', 'row2.field16', 'row2.field17'],
        read_row2_8_records=[[t, [m[0], m[1], m[2], list(m[3]), [[list(k), v] for k, v in m[4]]], r['support']] for t, m, r in NEW_REC['READ_ROW2_8']],
        set0_row2_12_records=[[t, [m[0], m[1], m[2], list(m[3]), [[list(k), v] for k, v in m[4]]], r['support']] for t, m, r in NEW_REC['SET0_ROW2_12']],
        load_row2_4_records=[[t, [m[0], m[1], m[2], list(m[3]), [[list(k), v] for k, v in m[4]]], r['support']] for t, m, r in (NEW_REC['LOAD_ROW2_4_A'] + NEW_REC['LOAD_ROW2_4_B'])],
        write36_records=[[t, [m[0], m[1], m[2], list(m[3]), [[list(k), v] for k, v in m[4]]], r['support']] for t, m, r in NEW_REC['WRITE_ROW0_36']],
        read36_records=[[t, [m[0], m[1], m[2], list(m[3]), [[list(k), v] for k, v in m[4]]], r['support']] for t, m, r in NEW_REC['READ_ROW0_36']],
    ),
    causal_diagnostics=ALTS,
    stage_records=RECORDS,
    helper_counts=dict(helper_counts), independent_COMMIT_crosschecks=crosschecks,
    Q_REJECT=q_rejects, native_calls=len(forbidden),
    limits=dict(
        old_baseline_necessary_maps_all_preserved=True,
        old_all_map_identity_preserved=False,
        missing_old_maps_count=len(MISSING_OLD),
        all_missing_old_maps_baseline_redundant=True,
        new_material_outside_old_coordinates_chained=True,
        new_rule_exceeds_duplicate_read=True,
        row2_new_write_fields_upstream_summary='READ8/SET0 -> actor2 field46 -> W36 -> row2 15/16/17 -> LOAD4 -> row2 R0=1 -> actor2 field46 2->1 -> READ36',
        duplicate_read_only=False,
        self_compensation_control_READ36='READ36 whole removal preserves old F; stage8 single cut loses stage9 field9=2; conditional/phase control not independent material net output',
        whole_non_old_branch_removal_preserves_old=True,
        single_stage1_field46_producer_cut_erases_downstream_new_chain=True,
        new_material_successor_coordinates=['row0.field46', 'row2.field15', 'row2.field16', 'row2.field17'],
        old_field17_staged_output_unchanged=True,
        natural_origin=False,
        recursive_accumulation_established=False,
    ),
)
(HERE / 'jcc1b_multirule_crossrow_feedback_analysis_result.json').write_bytes(canon(result) + b'\n')
print('candidate f9', CAND_F9, 'missing old', len(MISSING_OLD), 'candidate old nec', len(CAND_OLD_NECESSARY))
print('new material events', NEW_COORD_EVENTS)
print('all new expr committed', ALL_NEW_EXPR_COMMITTED)
print('cuts', {k: (v['field9'], v['final_material_diff'], v['final_control_diff']) for k, v in ALTS.items()})
