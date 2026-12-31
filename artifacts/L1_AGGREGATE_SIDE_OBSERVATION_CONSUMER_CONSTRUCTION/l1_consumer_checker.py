#!/usr/bin/env python3
"""L1 fixed-evidence/zero-native material feasibility and aggregate consumer prototype.

No natural run and no native machine transition is invoked.  The checker:
  * verifies all K1/D-K1/M8 pins and K1 engineering gates;
  * audits existing U1-R/M8 92-cell material/layout capacity for P,Z=x+2y,R;
  * builds synthetic legal frozen HistoryWorld material fixtures with actual M8
    runtime_operand R=(2,0,0) and R=(1,0,0); writes P,Z,R into an existing-cell
    side block (cells 72..80), reads them in an independent consumer stage, and
    creates a signed downstream M8 unit (standard eval_rule production) whose
    rule q=x+y changes for all 27 varied source coefficients while P-only
    downstream control is constant;
  * reports explicit capacity tradeoff (side block limits functional unit
    capacity 7 -> 6), cost/access facts, old-unit preservation and non-natural
    synthetic boundaries.
"""
from __future__ import annotations
import copy, gzip, hashlib, itertools, json, sys, tempfile
from pathlib import Path

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[2]
SCI = ROOT / 'science/Q-GAP13-5_UH2_CONTINUOUS'
K1_DIR = ROOT / 'artifacts/K1_CONTRIBUTION_PRESERVING_RECOMBINATION'
M8_DIR = ROOT / 'artifacts/M8_MINIMAL_UNIT_WHOLE_COMPOSITION'
U1R_SRC = ROOT / 'bases/U1-R/src'
for p in (str(U1R_SRC), str(M8_DIR), str(K1_DIR)):
    if p not in sys.path:
        sys.path.insert(0, p)
from u1r import state as st
import m8_candidate as m8
import k1_contribution_checker as k1

ARCHIVE = ROOT / 'artifacts/U1_R_G1/world.jsonl.gz'
SIDE_CELLS = tuple(range(72, 81))
P_CELLS = tuple(range(72, 75))
Z_CELLS = tuple(range(75, 78))
R_CELLS = tuple(range(78, 81))
DOWNSTREAM_BASE = 36
NEW_PINS = {
    SCI / 'D_K1_CONTRIBUTION_PRESERVING_RECOMBINATION_INDEPENDENT_AUDIT.md':
        '0691ae6965751ecb505901c56278f7a12cdf2c92868b092df45acf46dccc55ce',
    SCI / 'verify_k1_independent.py':
        '7045ecb631d08f3c0240611823f4f68d77cb3c03c346a8b3fb21e8003f083a45',
    SCI / 'd_k1_independent_result.json':
        'e572d4a1d450eb2ddbd9b6b8b01feb2c5b145e409be78b8d831e38916fc8f2c5',
    SCI / 'D_K1_SHA256SUMS':
        'dccee7f7cd055d554915240c7f9d850623c4b03592cc1f5c09da771aa569b6dd',
    K1_DIR / 'k1_contribution_checker.py':
        '930a4adf2d31e98f29bad438a3310de6ff3e2b23a015d369d8106ca1435d4572',
    K1_DIR / 'k1_result.json':
        'fadc5f785760258933bd8d6873ac974f91249819422ffdadcfd7c67744d2901e',
    K1_DIR / 'test_k1_contribution.py':
        'a255701f82de413f2b69a2204dc327519a31603a70a3424f36b8425a3e5df7da',
    K1_DIR / 'K1_CONTRACT.md':
        '5b36b14fd5f35fbd8bbb181ffdd313f3df558b2f6a65345907500fe4448b182d',
}
PINS = dict(k1.PINS)
PINS.update(NEW_PINS)


def sha_bytes(b):
    return hashlib.sha256(b).hexdigest()


def canon(x):
    return json.dumps(x, sort_keys=True, separators=(',', ':'), ensure_ascii=False)


def evidence_check(root):
    root = Path(root)
    files = {}
    for p, pin in PINS.items():
        try:
            rel = str(p.relative_to(ROOT))
        except ValueError:
            rel = str(p)
        target = root / rel
        exists = target.is_file()
        size = target.stat().st_size if exists else 0
        sha = sha_bytes(target.read_bytes()) if exists else None
        files[rel] = {'exists_nonempty': bool(exists and size > 0),
                      'sha_ok': sha == pin,
                      'ok': bool(exists and size > 0 and sha == pin)}
    return {'ok': all(v['ok'] for v in files.values()),
            'file_count': len(files), 'files': files}


def f3_add(u, v):
    return tuple((u[i] + v[i]) % 3 for i in range(3))


def f3_sub(u, v):
    return tuple((u[i] - v[i]) % 3 for i in range(3))


def f3_mv(A, v):
    return tuple(sum(A[i][j] * v[j] for j in range(3)) % 3 for i in range(3))


def A_R(R):
    r0, r1, r2 = R
    return ((r0, r1, r2), (r2, r0, r1), (r1, r2, r0))


def D_R(R):
    r0, r1, r2 = R
    return ((r0 + 1) % 3, (r1 + 2) % 3, (r2 + 1) % 3)


def C_R(R):
    r0, r1, r2 = R
    return ((r0 + 1) % 3, (2 * r1 + 2) % 3, (r2 + 1) % 3)


def signed_unit(base, coeffs):
    p = (1,) + tuple(coeffs)
    f = (1, 0, m8.sig_a(p), m8.sig_b(p))
    return p, f, m8.unit_check(p, f, base)


def all_coeffs():
    return list(itertools.product(range(3), repeat=3))


def make_synthetic_fixture(R):
    """Synthetic legal pre-state + legacy-after material pair (no legacy step).

    Uses the frozen legal fixture row topology from M8 make_blank_origin_fixture,
    tick 2 -> after-tick 3, token chosen for R[0], history material sum chosen
    for R[1]; row1 material is all HOLE.  M8 pure runtime_operand(actual formula)
    returns target R on these legal synthetic states.
    """
    b0 = m8.make_blank_origin_fixture(tick=2)
    rows0 = tuple(tuple(r) for r in b0.state.base.rows)
    tok = R[0] if R[0] != 0 else 3
    tape = (tok,) + (st.ABSENT,) * 63
    base0 = st.World('compat', rows0, 2, tape, 0, st.GRANT)
    H = [list(r) for r in rows0]
    for i in range(st.M, st.BORN):
        H[1][i] = 3
    H[1][st.M] = R[1]
    Hrows = tuple(tuple(r) for r in H)
    state0 = st.HistoryWorld(base0, Hrows)
    rowsL = [list(r) for r in rows0]
    for i in range(st.M, st.BORN):
        rowsL[1][i] = 3
    rowsL = tuple(tuple(r) for r in rowsL)
    baseL = st.World('compat', rowsL, 3, tape, 0, st.GRANT)
    legacy_after = st.HistoryWorld(baseL, rowsL)
    Ract, info = m8.runtime_operand(state0, legacy_after)
    if Ract != tuple(R):
        raise ValueError('synthetic R mismatch')
    return state0, legacy_after, info


def build_material(R, a, b):
    A, d, c = A_R(R), D_R(R), C_R(R)
    x = f3_add(f3_mv(A, a), d)
    y = f3_add(f3_mv(A, b), d)
    P = tuple((x[i] + 2 * y[i] + a[i] + b[i] + c[i]) % 3 for i in range(3))
    Z = tuple((x[i] + 2 * y[i]) % 3 for i in range(3))
    if x != m8.eval_rule((1,) + tuple(a), R) or y != m8.eval_rule((1,) + tuple(b), R):
        raise AssertionError('M8 eval_rule formula mismatch')
    mat = [m8.HOLE] * 92
    units = []
    for base, coeff in ((0, a), (12, b), (24, P)):
        p, f, chk = signed_unit(base, coeff)
        units.append((base, p, f))
        for i in range(4):
            mat[base + i] = p[i]
            mat[base + 4 + i] = f[i]
        mat[base + 11] = chk
    for i, v in enumerate(x):
        mat[8 + i] = v
    for i, v in enumerate(y):
        mat[20 + i] = v
    # formed unit base24 product cells 32..34 remain HOLE as M8 formation leaves them
    for cell, v in zip(m8.ORG_MARKER_CELLS, m8.org_markers(units)):
        mat[cell] = v
    # L1 side block: material copy of P, Z, R (existing cells 72..80)
    for cell, v in zip(P_CELLS, P):
        mat[cell] = v
    for cell, v in zip(Z_CELLS, Z):
        mat[cell] = v
    for cell, v in zip(R_CELLS, R):
        mat[cell] = v
    old_before = {
        base: {'p': list(mat[base:base + 4]),
               'f': list(mat[base + 4:base + 8]),
               'product': list(mat[base + 8:base + 11]),
               'check': mat[base + 11]}
        for base, _, _ in units
    }
    return {'x': x, 'y': y, 'P': P, 'Z': Z, 'mat': tuple(mat),
            'units': units, 'old_before': old_before}


def consumer_relation(mat_in, expected_R=None):
    """Independent material consumer: reads P,Z,R side block, reconstructs
    source products, validates against actual source product cells, writes a
    signed downstream unit using standard M8 rule space and updates markers.
    """
    mat = list(mat_in)
    try:
        P = tuple(mat[i] for i in P_CELLS)
        Z = tuple(mat[i] for i in Z_CELLS)
        R = tuple(mat[i] for i in R_CELLS)
    except Exception:
        return {'ok': False, 'error': 'side_block_missing'}
    if any(v not in (0, 1, 2) for v in P + Z + R):
        return {'ok': False, 'error': 'side_block_incomplete_HOLE'}
    if expected_R is not None and R != tuple(expected_R):
        return {'ok': False, 'error': 'runtime_operand_R_mismatch'}
    A, d, c = A_R(R), D_R(R), C_R(R)
    s = f3_sub(f3_sub(P, Z), c)
    two_d = tuple((2 * d[i]) % 3 for i in range(3))
    q = f3_add(f3_mv(A, s), two_d)  # x+y = T
    y_rec = f3_sub(Z, q)
    x_rec = f3_sub(q, y_rec)
    if f3_add(x_rec, y_rec) != q or tuple((x_rec[i] + 2 * y_rec[i]) % 3 for i in range(3)) != Z:
        return {'ok': False, 'error': 'reconstruction_algebra_failed'}
    units_before = m8.recognize_units(tuple(mat))
    if not units_before:
        return {'ok': False, 'error': 'no_recognized_units'}
    # Validate P against some recognized unit rule coeffs and reconstructed
    # unordered product pair against complete recognized product channels.
    P_matches = any(tuple(u['p'][1:4]) == P for u in units_before)
    source_products = sorted(
        tuple(mat[u['base'] + 8 + j] for j in range(3))
        for u in units_before
        if all(mat[u['base'] + 8 + j] in (0, 1, 2) for j in range(3))
    )
    recovered_products = sorted([x_rec, y_rec])
    validation_ok = P_matches and source_products == recovered_products
    if not validation_ok:
        return {'ok': False, 'error': 'side_block_validation_failed',
                'P_matches': P_matches,
                'source_products_count': len(source_products),
                'recovered_products': [list(x_rec), list(y_rec)]}
    blank = m8.find_blank_span(tuple(mat), units_before)
    if blank is None:
        return {'ok': False, 'error': 'no_blank_span_for_downstream_unit'}
    dp, df, dchk = signed_unit(blank, q)
    writes = 0
    for i in range(4):
        mat[blank + i] = dp[i]; writes += 1
        mat[blank + 4 + i] = df[i]; writes += 1
    mat[blank + 11] = dchk; writes += 1
    units_after = [(u['base'], tuple(u['p']), tuple(u['f'])) for u in units_before] + [(blank, dp, df)]
    marks = m8.org_markers(units_after)
    marker_changes = 0
    for cell, v in zip(m8.ORG_MARKER_CELLS, marks):
        if mat[cell] != v:
            marker_changes += 1
        mat[cell] = v
    units_final = m8.recognize_units(tuple(mat))
    final_bases = [u['base'] for u in units_final]
    if not units_final or blank not in final_bases:
        return {'ok': False, 'error': 'downstream_unit_not_recognized'}
    down_output = m8.eval_rule(dp, R)
    down_p_only = m8.eval_rule((1,) + P, R)
    return {
        'ok': True, 'P': P, 'Z': Z, 'R': R,
        'recovered_x': x_rec, 'recovered_y': y_rec, 'q': q,
        'downstream_base': blank, 'downstream_p': dp, 'downstream_f': df,
        'downstream_product': down_output,
        'downstream_P_only_product': down_p_only,
        'downstream_writes': writes, 'marker_changes': marker_changes,
        'recognized_before': [u['base'] for u in units_before],
        'recognized_after': final_bases,
        'mat_after': tuple(mat),
        'validation_ok': validation_ok,
    }


def layout_resource_analysis():
    bases = list(range(0, 81, 4))
    layouts7 = []
    for comb in itertools.combinations(bases, 7):
        if all(comb[i + 1] - comb[i] >= 12 for i in range(6)):
            spans = set()
            prods = set()
            for b in comb:
                spans.update(range(b, b + 12))
                prods.update(range(b + 8, b + 11))
            overlap = sorted(set(range(84, 90)) & spans)
            prod_overlap = sorted(set(range(84, 90)) & prods)
            free = sorted(set(range(92)) - spans - set(range(84, 90)))
            layouts7.append({
                'bases': list(comb), 'marker_overlap_cells': overlap,
                'product_marker_overlap_cells': prod_overlap,
                'free_cells_outside_units_and_markers': free,
            })
    canonical = [x for x in layouts7 if not x['marker_overlap_cells']]

    def max_units_with_blocked(blocked):
        allowed = [b for b in bases if not (set(range(b, b + 12)) & blocked)]
        best = []

        def rec(i, chosen):
            nonlocal best
            if i == len(allowed):
                if len(chosen) > len(best):
                    best = list(chosen)
                return
            b = allowed[i]
            if all(b + 11 < c or b > c + 11 for c in chosen):
                rec(i + 1, chosen + [b])
            rec(i + 1, chosen)
        rec(0, [])
        return best

    side9_blocked = set(SIDE_CELLS) | set(range(84, 90))
    side6_blocked = set(range(72, 78)) | set(range(84, 90))
    return {
        'inventory_cells_per_row': 92,
        'aligned_bases': bases,
        'seven_unit_layout_count': len(layouts7),
        'canonical_seven_unit_layouts_without_marker_overlap': len(canonical),
        'canonical_layout': canonical[0] if canonical else None,
        'noncanonical_seven_unit_layouts_with_product_marker_overlap':
            sum(1 for x in layouts7 if x['product_marker_overlap_cells']),
        'noncanonical_seven_unit_layouts_total':
            len(layouts7) - len(canonical),
        'side9_blocked_cells': sorted(side9_blocked),
        'max_units_with_side9_block': {
            'count': len(max_units_with_blocked(side9_blocked)),
            'bases': max_units_with_blocked(side9_blocked),
        },
        'max_units_with_side6_block': {
            'count': len(max_units_with_blocked(side6_blocked)),
            'bases': max_units_with_blocked(side6_blocked),
        },
        'canonical_free_cells': canonical[0]['free_cells_outside_units_and_markers'] if canonical else [],
        'canonical_free_cell_trit_values': 3 ** len(canonical[0]['free_cells_outside_units_and_markers']) if canonical else 0,
        'Z_required_states': 27,
        'Z_min_trits': 3,
        'R_required_states': 27,
        'R_min_trits': 3,
        'R_recompute_material_cell_scans': len(range(st.M, st.BORN)) * 2,
        'finding': 'Canonical functional 7-unit layout leaves only cells 90,91 (2 trits, 9 states) outside units/markers, insufficient for one 3-trit Z; all 35 other 7-unit layouts overlap org markers 84..89 with unit product cells, so marker writes overwrite production outputs; reserving side block 72..80 (or minimal 72..77) limits functional unit capacity to 6.'
    }


def run_prototype_case(R, fixed_other):
    """For one cancellation R, vary the canceled source coefficient over 27."""
    state0, legacy_after, Rinfo = make_synthetic_fixture(R)
    per_variation = []
    for c in all_coeffs():
        a, b = (c, fixed_other) if R == (2, 0, 0) else (fixed_other, c)
        built = build_material(R, a, b)
        cons = consumer_relation(built['mat'], expected_R=R)
        if not cons['ok']:
            per_variation.append({'vary': list(c), 'ok': False, 'error': cons['error']})
            continue
        # Verify old units' p/f/check/product unchanged and recognized.
        old_after = {
            ubase: {'p': list(cons['mat_after'][ubase:ubase + 4]),
                    'f': list(cons['mat_after'][ubase + 4:ubase + 8]),
                    'product': list(cons['mat_after'][ubase + 8:ubase + 11]),
                    'check': cons['mat_after'][ubase + 11]}
            for ubase in (0, 12, 24)
        }
        old_unchanged = all(old_after[k] == built['old_before'][k] for k in old_after)
        old_recognized = all(u in cons['recognized_after'] for u in (0, 12, 24))
        # Build full legal frozen state + strict checkpoint roundtrip.
        rows = [list(r) for r in legacy_after.base.rows]
        rows[1][st.M:st.BORN] = list(cons['mat_after'])
        rows_t = tuple(tuple(r) for r in rows)
        legal = st.legal(rows_t, legacy_after.base.tick)
        base_new = st.World(legacy_after.base.profile, rows_t,
                            legacy_after.base.tick, legacy_after.base.tape,
                            legacy_after.base.cursor, legacy_after.base.credit)
        hw = st.HistoryWorld(base_new, legacy_after.history)
        cp = hw.checkpoint()
        restored = st.HistoryWorld.restore(cp)
        cp_ok = restored.digest() == hw.digest()
        per_variation.append({
            'vary': list(c), 'ok': True,
            'P': list(cons['P']), 'Z': list(cons['Z']),
            'q': list(cons['q']),
            'downstream_product': list(cons['downstream_product']),
            'downstream_P_only_product': list(cons['downstream_P_only_product']),
            'recognized_before': cons['recognized_before'],
            'recognized_after': cons['recognized_after'],
            'downstream_base': cons['downstream_base'],
            'downstream_writes': cons['downstream_writes'],
            'marker_changes': cons['marker_changes'],
            'old_units_material_unchanged_except_markers': old_unchanged,
            'old_units_still_recognized': old_recognized,
            'state_legal': legal,
            'checkpoint_roundtrip': cp_ok,
            'side_block_cells': list(SIDE_CELLS),
        })
    ok_all = all(v['ok'] for v in per_variation)
    P_vals = {tuple(v['P']) for v in per_variation if v['ok']}
    Z_vals = {tuple(v['Z']) for v in per_variation if v['ok']}
    q_vals = {tuple(v['q']) for v in per_variation if v['ok']}
    down_vals = {tuple(v['downstream_product']) for v in per_variation if v['ok']}
    p_only_vals = {tuple(v['downstream_P_only_product']) for v in per_variation if v['ok']}
    marker_changes = sorted({v['marker_changes'] for v in per_variation if v['ok']})
    down_writes = sorted({v['downstream_writes'] for v in per_variation if v['ok']})
    down_bases = sorted({v['downstream_base'] for v in per_variation if v['ok']})
    # Negative controls on one fixture: missing side cell / corrupted R / P mismatch / markers not updated.
    bad_missing = list(build_material(R, (1, 1, 1), (1, 1, 1))['mat'])
    bad_missing[Z_CELLS[0]] = m8.HOLE
    neg_missing = consumer_relation(tuple(bad_missing), expected_R=R)
    bad_R = list(build_material(R, (1, 1, 1), (1, 1, 1))['mat'])
    bad_R[R_CELLS[0]] = (bad_R[R_CELLS[0]] + 1) % 3
    neg_R = consumer_relation(tuple(bad_R))
    bad_P = list(build_material(R, (1, 1, 1), (1, 1, 1))['mat'])
    bad_P[P_CELLS[0]] = (bad_P[P_CELLS[0]] + 1) % 3
    neg_P = consumer_relation(tuple(bad_P))
    return {
        'R': list(R), 'synthetic_runtime_info': Rinfo,
        'fixed_other_source_coeffs': list(fixed_other),
        'variations': len(per_variation),
        'all_ok': ok_all,
        'distinct_P': len(P_vals),
        'distinct_Z': len(Z_vals),
        'distinct_q_x_plus_y': len(q_vals),
        'distinct_downstream_product': len(down_vals),
        'distinct_downstream_P_only_product': len(p_only_vals),
        'recognized_before_set': [list(x) for x in sorted({tuple(v['recognized_before']) for v in per_variation if v['ok']})],
        'recognized_after_set': [list(x) for x in sorted({tuple(v['recognized_after']) for v in per_variation if v['ok']})],
        'downstream_bases': down_bases,
        'downstream_writes_per_variation': down_writes,
        'marker_changes_per_variation': marker_changes,
        'all_old_units_unchanged_except_markers': all(v['old_units_material_unchanged_except_markers'] for v in per_variation if v['ok']),
        'all_old_units_still_recognized': all(v['old_units_still_recognized'] for v in per_variation if v['ok']),
        'all_states_legal': all(v['state_legal'] for v in per_variation if v['ok']),
        'all_checkpoint_roundtrip': all(v['checkpoint_roundtrip'] for v in per_variation if v['ok']),
        'negative_controls': {
            'missing_Z_HOLE_rejected': neg_missing.get('ok') is False and neg_missing.get('error') == 'side_block_incomplete_HOLE',
            'corrupted_R_validation_rejected': neg_R.get('ok') is False and neg_R.get('error') == 'side_block_validation_failed',
            'corrupted_P_validation_rejected': neg_P.get('ok') is False and neg_P.get('error') == 'side_block_validation_failed',
        },
        'sample_variation': per_variation[0] if per_variation else None,
        'examples': per_variation[:2],
    }


def main():
    ev = evidence_check(ROOT)
    layout = layout_resource_analysis()
    # Reuse K1 strict state/archive negative controls.
    rows = [k1.strict_json_loads(l) for l in
            gzip.decompress(ARCHIVE.read_bytes()).decode('utf-8').splitlines()]
    dom = k1.strict_domain_controls(rows[0]['image'])
    with tempfile.TemporaryDirectory() as td:
        td = Path(td)
        miss = k1.archive_reachability(td / 'missing.gz')
        ev_empty = evidence_check(td / 'empty')
        rel = str((SCI / 'D_M8_MATERIAL_LIFECYCLE_INDEPENDENT_AUDIT.md').relative_to(ROOT))
        target = td / 'fake' / rel
        target.parent.mkdir(parents=True)
        target.write_text('unrelated replacement text', encoding='utf-8')
        ev_fake = evidence_check(td / 'fake')
        neg = {
            'missing_archive_structured_fail': miss.get('ok') is False and miss.get('error') == 'archive_missing',
            'empty_evidence_root_rejected': ev_empty['ok'] is False,
            'unrelated_evidence_replacement_rejected':
                ev_fake['ok'] is False and ev_fake['files'][rel]['sha_ok'] is False,
        }
    R200 = run_prototype_case((2, 0, 0), (1, 1, 1))
    R100 = run_prototype_case((1, 0, 0), (1, 1, 1))
    proto_ok = (
        R200['all_ok'] and R100['all_ok'] and
        R200['distinct_P'] == 1 and R200['distinct_Z'] == 27 and
        R200['distinct_q_x_plus_y'] == 27 and R200['distinct_downstream_product'] == 27 and
        R200['distinct_downstream_P_only_product'] == 1 and
        R100['distinct_P'] == 1 and R100['distinct_Z'] == 27 and
        R100['distinct_q_x_plus_y'] == 27 and R100['distinct_downstream_product'] == 27 and
        R100['distinct_downstream_P_only_product'] == 1 and
        R200['all_old_units_unchanged_except_markers'] and R100['all_old_units_unchanged_except_markers'] and
        R200['all_old_units_still_recognized'] and R100['all_old_units_still_recognized'] and
        R200['all_states_legal'] and R100['all_states_legal'] and
        R200['all_checkpoint_roundtrip'] and R100['all_checkpoint_roundtrip'] and
        all(R200['negative_controls'].values()) and all(R100['negative_controls'].values()))
    eng_ok = (ev['ok'] and all(neg.values()) and
              dom['valid_base_restored'] and dom['all_d_h1_11_rejected'] and
              dom['all_extra_type_negatives_rejected'] and dom['all_nonfinite_rejected'] and
              dom['duplicate_key_rejected'] and dom['deep_freeze_isolated'] and
              dom['frozen_historyworld_restore_legal'])
    capacity_ok = (
        layout['canonical_seven_unit_layouts_without_marker_overlap'] == 1 and
        layout['canonical_layout']['free_cells_outside_units_and_markers'] == [90, 91] and
        layout['canonical_free_cell_trit_values'] == 9 and
        layout['noncanonical_seven_unit_layouts_total'] == 35 and
        layout['noncanonical_seven_unit_layouts_with_product_marker_overlap'] == 35 and
        layout['max_units_with_side9_block']['count'] == 6 and
        layout['max_units_with_side6_block']['count'] == 6 and
        layout['R_recompute_material_cell_scans'] == 184)
    ok = eng_ok and proto_ok and capacity_ok
    prototype = {
        'status': 'synthetic_zero_step_material_prototype_NOT_natural_history',
        'fixture_kind': 'synthetic legal frozen HistoryWorld fixture built from M8 row topology; no legacy/candidate step invoked',
        'side_block_cells': list(SIDE_CELLS),
        'side_layout': {'P': list(P_CELLS), 'Z': list(Z_CELLS), 'R': list(R_CELLS)},
        'consumer_relation': 'read actual material P,Z,R; validate P against recognized unit rule and reconstructed unordered product pair against complete source product cells; compute q=x+y via D_K1 algebra; allocate first blank aligned M8 unit span and write signed downstream rule p,f,check; update org markers; frozen eval_rule downstream production',
        'cost_accounting_abstract_not_D04': {
            'side_block_writes': len(SIDE_CELLS),
            'consumer_side_reads': len(SIDE_CELLS),
            'consumer_validation_product_reads': 6,
            'downstream_unit_writes': 9,
            'marker_changes': sorted(set(R200['marker_changes_per_variation'] + R100['marker_changes_per_variation'])),
            'explicit_material_access_ops_excluding_scan':
                9 + 9 + 6 + 9 + max(R200['marker_changes_per_variation'] + R100['marker_changes_per_variation']),
            'runtime_R_recompute_material_cell_scans_if_not_stored': layout['R_recompute_material_cell_scans'],
            'note': 'abstract material read/write count only; M8 D04 word-level cost/credit closure not passed, no natural run; R runtime scan is not priced inside M8 cost_items and is explicitly charged/flagged here',
        },
        'capacity_tradeoff': 'side block cells 72..80 (even minimal 6-cell Z/R block 72..77) lies in aligned span 72..83 and limits recognized functional unit capacity from 7 to 6 (bases 0..60); existing 4-unit prototype preserves old unit p/f/check/product and recognition but max old 7-unit saturated capacity is not preserved simultaneously.',
        'preservation_boundary': 'old units (0,12,24) p/f/check/product cells unchanged, markers updated for downstream signed unit, all old units recognized; old production/feedback formulas untouched; no full dynamic old-capacity inheritance proof and no natural/synthetic M8 step; old accepted footprint priority over side block in general legal states remains required/untested.',
        'R200': R200,
        'R100': R100,
    }
    material_audit = {
        'M8_P_storage': 'formed P coefficients are written into signed unit p cells (blank+1..3) by M8 formation; recognized/readable material',
        'M8_Z_status': 'Z=ysum=x+2y is computed inside M8 formation and appears in M8_FORM event/meta payload_ysum, but M8 formation fields do not write Z into material; M8 source pinned SHA 7fe42daf...; D K1 independently confirms temporary/event only',
        'M8_R_status': 'R=runtime_operand is recomputed by M8 law from token, row1 material sum, history row1 material sum, after tick; it is an event field not a material cell; recomputation requires 92+92=184 material cell scans (plus token/tick); M8 cost_items does not price this scan',
        'M8_source_product_retention': 'source products are written to unit product cells in production stage and overwritten by production each tick; formed unit product cells remain HOLE at formation and produced next tick; no persistent side channel assigned',
        'current_M8_consumer': 'M8 formation reads source product cells transiently to compute Z and writes P; feedback reads own product; no independent consumer reading P,Z,R for downstream production',
    }
    determination = {
        'existing_M8_as_is': 'P material available; Z only transient/event, not retained material; R recomputed/event, not stored material; no independent P,Z,R consumer; no natural reachability claim',
        'bounded_resource_bound': 'In current 92-cell row1 layout, canonical 7-unit functional organization (only layout avoiding marker overwrite of unit products) leaves cells90,91 =2 trits =9 states <27 Z states; retaining P,Z,R requires side storage and reduces functional unit capacity to6 with current span/alignment/markers. This is a bounded layout/priority refutation, not a general 92-grid-expansion conclusion and not a claim all possible redesigned unit/consumer semantics fail.',
        'synthetic_construction': 'With a reserved existing-cell side block 72..80 and cap at <=6 units, a zero-step synthetic legal fixture realizes P,Z,R material retention, independent validated consumer reconstruction, and signed downstream M8 unit production preserving all 27 varied single-source coefficient contributions at both cancellation R while P-only downstream output is constant; old unit material/functions preserved at prototype states; capacity tradeoff and no natural-history claim remain.',
        'required_before_native_acceptance': 'integrate side block writes/reads/markers/R scan into explicit candidate law and credit/D04 cost; prove old accepted footprint arbitration/persistence, restore/versioning of side block across states, old effective function/contribution preservation including saturated capacity policy, and authorize exact candidate commit/legal preimage/fixed budget separately before any natural run. No READY_TO_RUN is issued here.'
    }
    return {
        'task': 'L1_AGGREGATE_SIDE_OBSERVATION_CONSUMER_CONSTRUCTION_AND_DOWNSTREAM_FUNCTION',
        'role': 'B/C/Codex',
        'deliverable_kind': 'zero-step material/resource feasibility + synthetic legal fixture prototype of P,Z,R material consumer/downstream unit + bounded capacity/resource analysis',
        'natural_run': False, 'ready_to_run': False,
        'new_whole_machine_candidate': False,
        'native_step_calls': 0,
        'fixed_archive_replay_steps': 0,
        'synthetic_fixture_overlays': 54,
        'evidence_gate': {
            'pins': ev,
            'engineering_negative_controls': neg,
            'k1_strict_state_controls': dom,
            'ok': eng_ok,
        },
        'layout_resource_analysis': layout,
        'current_M8_material_audit': material_audit,
        'prototype': prototype,
        'determination': determination,
        'inheritance_and_boundary': {
            'old_effective_functions': 'existing units 0,12,24 signatures/checks/products unchanged except org markers; recognized and eval_rule unchanged; no old rule deletion; full 7-unit saturated capacity not preserved with side block (bounded tradeoff, must be resolved at candidate/arbitration level)',
            'synthetic_declaration': 'all synthetic fixtures/prototypes are engineering constructions, not natural historic states and not evidence of legal natural preimage reachability',
            'no_92_grid_expansion': True,
            'no_weight_tuning_rule_length_freeze_change': True,
            'f1_f2_g1_h1_j1_k1_constraints': 'K1/D K1 conditional scope, strict frozen state, history/z or R non-free, old contribution preservation, no hidden selector/side table/cache/free event; side block is explicit indexed material opened in a declared candidate relation, cost charged',
            'stopping_route': 'Native implementation/run requires separate A/user authorization with exact candidate commit, legal preimage, fixed budget and stop conditions; if capacity tradeoff/persistence/old footprint arbitration cannot be resolved, candidate route stops as bounded NEGATIVE/engineering boundary rather than natural/expansion automatic.',
        },
        'status': ('L1_MATERIAL_CONSUMER_PROTOTYPE_AND_CAPACITY_BOUND_DELIVERED'
                   if ok else 'L1_ANALYSIS_FAIL'),
    }


if __name__ == '__main__':
    out = main()
    print(json.dumps(out, indent=2, sort_keys=True, ensure_ascii=False, allow_nan=False))
    sys.exit(0 if out['status'] == 'L1_MATERIAL_CONSUMER_PROTOTYPE_AND_CAPACITY_BOUND_DELIVERED' else 2)
