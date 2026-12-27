#!/usr/bin/env python3
"""A: structural counterexample test. Adding row2.field55=1 to the committed
second-round candidate makes row0.field55 final=1 and flips the addr44 WRITE
arg at stage9 to odd, switching target from child row2 to self row0.field9.
The new self-WRITE writes the same 2 as the old stage9 actor0 writer from the
same P0/R0, making that old map individually redundant. This variant therefore
fails the old-11-individual-necessity requirement and is rejected, recorded as
a structural boundary, not a candidate for advancement."""
from pathlib import Path
import gzip, hashlib, json, sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
SOURCE = HERE / 'jcc1b_synced_widechar_startup_analysis.py'
PREV = HERE / 'jcc1b_second_round_material_feedback_analysis_result.json'
PREV_PROG = HERE / 'jcc1b_second_round_material_feedback_analysis.py'
for path, digest in [
    (SOURCE, 'd9383b396ec4e61606b49e3e39136912cebe0434eae1e67453246b775eadab8b'),
    (PREV, '39611c32829aa7b22abb6e5d1285dbf9a750760e58ab283ad4b361a034673420'),
    (PREV_PROG, '7ddc991c29fbbc1c1cd9b593c204edd839a3a8ddc8f7163388f6c2a2ea76c66f'),
]:
    assert hashlib.sha256(path.read_bytes()).hexdigest() == digest, path
prefix = SOURCE.read_text().split('sys.setprofile(guard)')[0]
assert len(SOURCE.read_text().split('sys.setprofile(guard)')) == 2
exec(compile(prefix, str(SOURCE), 'exec'))

raw = gzip.decompress((RAW / 'boundary_00.json.gz').read_bytes())
w0 = uh.restore_uh2(raw)
X0, H0, tape = w0.base.rows, w0.history, w0.base.tape
assert tape == (st.ABSENT,) * 10
PREV_JSON = json.loads(PREV.read_bytes())
BASE_PATCH = [(0, 7, 517), (0, 53, 0), (0, 54, 0),
              (2, 9, 1), (2, 11, 1), (2, 12, 2), (2, 14, 0), (2, 17, 0),
              (2, 21, 1), (2, 22, 0), (2, 24, 1), (2, 54, 2)]
assert [tuple(x) for x in PREV_JSON['initial']['patch']] == BASE_PATCH
EXTRA = [(2, 55, 1)]
PATCH = BASE_PATCH + EXTRA
XP = patch(X0, PATCH)
HP = patch(H0, PATCH)
assert coords(HP, XP) == [[1, 2, 1, 0], [2, 2, 2, 3]]
assert XP[2][55] == 1

def run_proj(x, h, cut_stage_maps=(), cut_pred=None):
    steps = []
    for t in range(10):
        q = prep(x, h, t, tape[t])
        rm = set()
        if cut_pred:
            rm |= {mapkey(r) for r in q['eligible'] if cut_pred(t, r)}
        for tt, rr in cut_stage_maps:
            if tt == t:
                rm.add(mapkey(rr))
        z = project(q, frozenset(rm))
        steps.append(z)
        x, h = z['Y'], z['Hn']
    return steps, (x, h)

# Baseline necessary old maps from committed candidate result.
NEC_OLD = set()
for t, m in PREV_JSON['old_baseline']['necessary_old_maps']:
    a, ad, kind, word, writes = m
    NEC_OLD.add((t, a, ad, kind, tuple(word), tuple((tuple(k), v) for k, v in writes)))
assert len(NEC_OLD) == 11

sys.setprofile(guard)
try:
    STEPS, END = run_proj(XP, HP)
    F9 = [z['Y'][0][9] for z in STEPS]
    CAND_MAPS = [[mapkey(r) for r in z['commit']] for z in STEPS]
    # Determine old-map individual necessity in the variant.
    VAR_NEC = []
    CUT_RESULTS = {}
    for t, z in enumerate(STEPS):
        for r in z['commit']:
            m = mapkey(r)
            old_ident = any(m == (a, ad, kind, word, writes) for (tt, a, ad, kind, word, writes) in NEC_OLD if tt == t)
            if old_ident:
                alt, _ = run_proj(XP, HP, cut_stage_maps=((t, r),))
                ok = [zz['Y'][0][9] for zz in alt][5:10] == [2, 0, 2, 0, 2]
                CUT_RESULTS[(t, m)] = ok
                if not ok:
                    VAR_NEC.append((t, m))
    # old stage9 writer and W44 stage9 maps
    r_old9 = next(r for r in STEPS[9]['commit'] if r.actor == 0 and r.address == 0 and r.kind == 'WRITE')
    r_w44_9 = next(r for r in STEPS[9]['commit'] if r.actor == 0 and r.address == 44 and r.kind == 'WRITE')
    # single old, single W44, both group cut at stage9
    alt_old9, end_old9 = run_proj(XP, HP, cut_stage_maps=((9, r_old9),))
    alt_w449, end_w449 = run_proj(XP, HP, cut_stage_maps=((9, r_w44_9),))
    alt_both9, end_both9 = run_proj(XP, HP, cut_stage_maps=((9, r_old9), (9, r_w44_9)))
finally:
    sys.setprofile(None)
assert not forbidden and q_rejects == 0
assert all(z['status'] == 'COMMIT' and z['cost'] <= st.GRANT for z in STEPS)
assert F9 == [0, 0, 0, 0, 0, 2, 0, 2, 0, 2]
assert END[0][0][55] == 1
assert mapkey(r_w44_9) == (0, 44, 'WRITE', (0, 2, 1, 0), (((0, 9), 2),))
assert mapkey(r_old9) == (0, 0, 'WRITE', (0, 2, 0, 1), (((0, 9), 2),))
LOST = sorted(NEC_OLD - {(t, *m) for t, m in VAR_NEC})
assert LOST == [(9, 0, 0, 'WRITE', (0, 2, 0, 1), (((0, 9), 2),))]
# presence still all 11; individual necessity becomes 10.
assert all(any((a, ad, kind, word, writes) in CAND_MAPS[t] for (tt, a, ad, kind, word, writes) in NEC_OLD if tt == t) for t in range(10))
assert len(VAR_NEC) == 10
# single cuts preserve old F; group cut breaks stage9 positive output.
assert [z['Y'][0][9] for z in alt_old9][5:10] == [2, 0, 2, 0, 2]
assert [z['Y'][0][9] for z in alt_w449][5:10] == [2, 0, 2, 0, 2]
assert [z['Y'][0][9] for z in alt_both9][5:10] != [2, 0, 2, 0, 2]
assert end_old9 == END and end_w449 == END
assert coords(END[0], end_both9[0]) == [[0, 9, 2, 0]]

# Archive prefix new-expression check for stage9 target switch.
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
assert (0, 44, 'WRITE', (0, 2, 1, 0)) not in PREFIX

result = dict(
    schema='Q-GAP13-5-UH2-parity-target-switch-necessity/v1',
    scope=('pure frozen-helper ten-stage diagnostic extension of committed second-round candidate; '
           'extra static cell row2.field55=1; all removals are diagnostics; no native calls'),
    prior=dict(base_patch=PREV_JSON['initial']['patch'], extra_patch=EXTRA,
               prev_result_sha256=hashlib.sha256(PREV.read_bytes()).hexdigest(),
               prev_program_sha256=hashlib.sha256(PREV_PROG.read_bytes()).hexdigest(),
               audited_head='48781d4e2009f21237dde12300215f20abd86488'),
    initial=dict(patch=PATCH, X_delta=coords(X0, XP), H_delta=coords(H0, HP),
                 original_H_to_X_difference=coords(HP, XP),
                 row0_field55_final=END[0][0][55]),
    old_necessity=dict(field9=F9,
                       baseline_necessary_count=len(NEC_OLD),
                       old_necessary_present_count=sum(
                           any((a, ad, kind, word, writes) in CAND_MAPS[t]
                               for (tt, a, ad, kind, word, writes) in NEC_OLD if tt == t)
                           for t in range(10)),
                       variant_necessary_old_maps=[
                           [t, list(m[0:3]) + [list(m[3]), [[list(k), v] for k, v in m[4]]]] for t, m in VAR_NEC],
                       lost_baseline_necessary_maps=[
                           [t, a, ad, kind, list(word), [[list(k), v] for k, v in writes]]
                           for t, a, ad, kind, word, writes in LOST]),
    stage9_group=dict(old_map=[r_old9.actor, r_old9.address, r_old9.kind, list(r_old9.word),
                              [[list(k), v] for k, v in r_old9.writes]],
                      new_map=[r_w44_9.actor, r_w44_9.address, r_w44_9.kind, list(r_w44_9.word),
                               [[list(k), v] for k, v in r_w44_9.writes]],
                      old_single_cut_field9=[z['Y'][0][9] for z in alt_old9],
                      new_single_cut_field9=[z['Y'][0][9] for z in alt_w449],
                      both_group_cut_field9=[z['Y'][0][9] for z in alt_both9],
                      old_single_cut_final_diff=coords(END[0], end_old9[0]),
                      new_single_cut_final_diff=coords(END[0], end_w449[0]),
                      both_group_cut_final_diff=coords(END[0], end_both9[0])),
    stage_records=[dict(tick=t, status=z['status'], cost=z['cost'],
                        material_changes=z['mat'], control_changes=z['ctrl'],
                        commits=[mapkey(r) for r in z['commit']],
                        field9=z['Y'][0][9], row0_field55=z['Y'][0][55],
                        row2_field55=z['Y'][2][55]) for t, z in enumerate(STEPS)],
    helper_counts=dict(helper_counts), independent_COMMIT_crosschecks=crosschecks,
    Q_REJECT=q_rejects, native_calls=len(forbidden),
    verdict=dict(rejected_as_joint_candidate=True,
                 reason='stage9 new self-WRITE duplicates old actor0 write value/target; baseline old stage9 map loses individual necessity (11->10)',
                 new_expression=[0, 44, 'WRITE', [0, 2, 1, 0]],
                 new_expression_not_in_archive_prefix=True,
                 old_five_phase_kept=True,
                 no_native_admission=True,
                 no_recursive_accumulation_claim=True),
)
(HERE / 'jcc1b_parity_target_switch_necessity_result.json').write_bytes(canon(result) + b'\n')
print('variant f9', F9, 'row0f55', END[0][0][55], 'var nec', len(VAR_NEC), 'lost', LOST)
print('stage9 cuts old/new/both',
      [z['Y'][0][9] for z in alt_old9][5:10],
      [z['Y'][0][9] for z in alt_w449][5:10],
      [z['Y'][0][9] for z in alt_both9][5:10])
