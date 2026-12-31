#!/usr/bin/env python3
"""N1 zero-native source-loss historical contribution retention checker.

No natural run and no native machine step is invoked.  The checker:
  * verifies D L1/L1/K1/D K1/M1-M8 pins and the real archive on its own input
    (fixing D-L1-04 in this actual construction entry);
  * builds synthetic legal HistoryWorld pre/legacy-after pairs whose M8 pure
    runtime_operand computes R=(2,0,0)/(1,0,0), without external expected_R;
  * forms an ordered-source historical aggregate q=x+2y into a signed successor
    unit (existing cells, no side block, no extra grid), validates source rules
    against actual R, then tests source product overwrite/hole/replacement and
    full source-unit release;
  * performs actual downstream production/feedback material writes on the
    surviving successor unit under a separately computed actual downstream R,
    showing 27/27 historical source variations survive source loss while a
    direct current-product reader fails (unavailable or constant replacement),
    and clearing the successor loses the output;
  * records ordered-source collision/fiber and missing persistent
    version/provenance fields as a strict bounded provenance boundary.
"""
from __future__ import annotations
import copy, gzip, hashlib, itertools, json, sys, tempfile
from pathlib import Path

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[2]
SCI = ROOT / 'science/Q-GAP13-5_UH2_CONTINUOUS'
L1_DIR = ROOT / 'artifacts/L1_AGGREGATE_SIDE_OBSERVATION_CONSUMER_CONSTRUCTION'
M8_DIR = ROOT / 'artifacts/M8_MINIMAL_UNIT_WHOLE_COMPOSITION'
U1R_SRC = ROOT / 'bases/U1-R/src'
for p in (str(U1R_SRC), str(M8_DIR), str(L1_DIR)):
    if p not in sys.path:
        sys.path.insert(0, p)
from u1r import state as st
import m8_candidate as m8
import l1_consumer_checker as l1c
import k1_contribution_checker as k1

ARCHIVE = ROOT / 'artifacts/U1_R_G1/world.jsonl.gz'
NEW_PINS = {
    SCI / 'D_L1_AGGREGATE_SIDE_OBSERVATION_CONSUMER_INDEPENDENT_AUDIT.md':
        '4d8ae56bffda13999f0c4992a36a85da0fc5f7088b4e709fb7a81d177cdcb703',
    SCI / 'verify_l1_independent.py':
        'c40d620eb73c6f4b7df3ec0b5d6ad56936411bad95ca58eab7925c52694a0e9e',
    SCI / 'd_l1_independent_result.json':
        'ac973eea1139e8e93ac1a66b8ae922c046f98801206bd75f4c253f793fc704e0',
    SCI / 'D_L1_SHA256SUMS':
        '158a50172e9181cc69dc4577e1f03b6d02baeb72ddfe6a51bf1c92e276cd933c',
    L1_DIR / 'l1_consumer_checker.py':
        '97b146ea666fc6f612c4c7e26177fed6478d4226539aba92c4a0eb91e9d1d177',
    L1_DIR / 'l1_result.json':
        'd38a29c9472530fa1d56bafc2f204f588a9c7de6e2fc37ff3ad8ae291801bf4a',
    L1_DIR / 'test_l1_consumer.py':
        '20c56b07882d176777210a03511e2ecac188c98c87ef5bc25b7c7c1e4866ac3c',
    L1_DIR / 'K1_CONTRACT.md':
        '3226d713ee0203dee4b6cf0ae5070ae93d4c5d6cabbdd68672561a26b2678bc5',
    ROOT / 'mathematics/L1_AGGREGATE_SIDE_OBSERVATION_MATERIAL_CONSUMER_AND_CAPACITY_BOUND.md':
        '590d423c62579e09e3d6dab8c74a0b4dd6c505c66eba672b11ab6951a1e1a398',
    SCI / 'L1_AGGREGATE_SIDE_OBSERVATION_CONSUMER_REPORT.md':
        '1dde4949ebe2022117f42eb29caab5c5d247eaf56709ac9c4d6b52c104e85d17',
}
PINS = dict(l1c.PINS)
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


def signed_unit(base, q):
    p = (1,) + tuple(q)
    f = (1, 0, m8.sig_a(p), m8.sig_b(p))
    return p, f, m8.unit_check(p, f, base)


def all_coeffs():
    return list(itertools.product(range(3), repeat=3))


def source_material(material):
    return tuple(int(v) for v in material[st.M:st.BORN])


def make_synthetic_pair(target_R, material):
    """Build legal synthetic pre-state and legacy-after states such that M8
    pure runtime_operand computes target_R on the given material. No step."""
    b0 = m8.make_blank_origin_fixture(tick=2)
    rows0 = tuple(tuple(r) for r in b0.state.base.rows)
    tok = target_R[0] if target_R[0] != 0 else 3
    tape = (tok,) + (st.ABSENT,) * 63
    # state0 base: same topology, row1 material all HOLE, tick 2
    rowsS = [list(r) for r in rows0]
    for i in range(st.M, st.BORN):
        rowsS[1][i] = 3
    rowsS = tuple(tuple(r) for r in rowsS)
    baseS = st.World('compat', rowsS, 2, tape, 0, st.GRANT)
    # state0 history: legal rows with chosen row1 material sum target R1
    H = [list(r) for r in rows0]
    for i in range(st.M, st.BORN):
        H[1][i] = 3
    # material sum in legacy_after row1 (matching M8 runtime_operand)
    mrow = [int(v) for v in material]
    mat_sum = sum(v for v in mrow if v in (0, 1, 2)) % 3
    target_h = (target_R[1] - mat_sum) % 3
    H[1][st.M] = target_h
    Hrows = tuple(tuple(r) for r in H)
    state0 = st.HistoryWorld(baseS, Hrows)
    # legacy_after synthetic base: given material, tick with target R2
    rowsA = [list(r) for r in rows0]
    rowsA[1][st.M:st.BORN] = mrow
    tickA = 3 + ((target_R[2] - 0) % 3)
    rowsA = tuple(tuple(r) for r in rowsA)
    baseA = st.World('compat', rowsA, tickA, tape, 0, st.GRANT)
    legacy_after = st.HistoryWorld(baseA, rowsA)
    Ract, info = m8.runtime_operand(state0, legacy_after)
    if Ract != tuple(target_R):
        raise ValueError('synthetic actual R mismatch %s %s' % (Ract, target_R))
    return state0, legacy_after, info


def base_material_for_sources():
    return [3] * 92


def write_source_unit(mat, base, coeff):
    p = (1,) + tuple(coeff)
    f = (1, 0, m8.sig_a(p), m8.sig_b(p))
    chk = m8.unit_check(p, f, base)
    for i in range(4):
        mat[base + i] = p[i]
        mat[base + 4 + i] = f[i]
    mat[base + 11] = chk
    return p, f


def build_source_material(R, a, b):
    """Two ordered source units base0 (a) and base12 (b) with products
    matching frozen M8 eval_rule under R; markers consistent."""
    mat = base_material_for_sources()
    p0, f0 = write_source_unit(mat, 0, a)
    p1, f1 = write_source_unit(mat, 12, b)
    x = m8.eval_rule(p0, R)
    y = m8.eval_rule(p1, R)
    for i in range(3):
        mat[8 + i] = x[i]
        mat[20 + i] = y[i]
    stable = [(0, p0, f0), (12, p1, f1)]
    for cell, v in zip(m8.ORG_MARKER_CELLS, m8.org_markers(stable)):
        mat[cell] = v
    return mat, x, y


def direct_reader(material):
    """D L1 direct-product baseline: requires exactly two complete recognized
    product channels; ordered by unit base; computes q_direct=x+2*y."""
    mat = tuple(material)
    units = sorted(m8.recognize_units(mat), key=lambda u: u['base'])
    complete = [u for u in units
                if all(mat[u['base'] + 8 + j] in (0, 1, 2) for j in range(3))]
    if len(complete) != 2:
        return {'available': False, 'complete_product_channels': len(complete),
                'unit_count': len(units), 'reason': 'not_exactly_two_complete_products'}
    x = tuple(mat[complete[0]['base'] + 8 + j] for j in range(3))
    y = tuple(mat[complete[1]['base'] + 8 + j] for j in range(3))
    q = tuple((x[j] + 2 * y[j]) % 3 for j in range(3))
    return {'available': True, 'x': x, 'y': y, 'q': q,
            'complete_product_channels': 2, 'unit_count': len(units),
            'complete_bases': [complete[0]['base'], complete[1]['base']]}


def formation_stage(state0, legacy_after):
    """Actual-R ordered-source formation: validate exactly two signed source
    units/products against frozen eval_rule under internally computed runtime
    R; retain ordered aggregate q=x+2y in a new signed unit; update markers."""
    R, Rinfo = m8.runtime_operand(state0, legacy_after)
    mat = list(legacy_after.base.rows[1][st.M:st.BORN])
    units = sorted(m8.recognize_units(tuple(mat)), key=lambda u: u['base'])
    source_before = {cell: mat[cell] for u in units for cell in range(u['base'], u['base'] + 12)}
    if len(units) != 2:
        return {'ok': False, 'error': 'source_unit_count_not_two',
                'unit_count': len(units), 'runtime_R': R}
    for u in units:
        if not all(mat[u['base'] + 8 + j] in (0, 1, 2) for j in range(3)):
            return {'ok': False, 'error': 'source_product_incomplete',
                    'runtime_R': R, 'base': u['base']}
        prod = tuple(mat[u['base'] + 8 + j] for j in range(3))
        expected = m8.eval_rule(tuple(u['p']), R)
        if prod != expected:
            return {'ok': False, 'error': 'source_product_rule_mismatch',
                    'runtime_R': R, 'base': u['base'],
                    'product': prod, 'expected': expected}
    x = tuple(mat[units[0]['base'] + 8 + j] for j in range(3))
    y = tuple(mat[units[1]['base'] + 8 + j] for j in range(3))
    q = tuple((x[j] + 2 * y[j]) % 3 for j in range(3))
    blank = m8.find_blank_span(tuple(mat), units)
    if blank is None:
        return {'ok': False, 'error': 'no_blank_span_for_successor',
                'runtime_R': R}
    dp, df, dchk = signed_unit(blank, q)
    for i in range(4):
        mat[blank + i] = dp[i]
        mat[blank + 4 + i] = df[i]
    mat[blank + 11] = dchk
    stable = [(u['base'], tuple(u['p']), tuple(u['f'])) for u in units] + [(blank, dp, df)]
    marks = m8.org_markers(stable)
    changes = 0
    for cell, v in zip(m8.ORG_MARKER_CELLS, marks):
        if mat[cell] != v:
            changes += 1
        mat[cell] = v
    # verify source units p/f/check/product unchanged except markers
    source_unchanged = all(mat[cell] == v for cell, v in source_before.items())
    # source spans 0..11, 12..23 do not overlap markers 84..89
    rec_pass = m8.recognize_units(tuple(mat))
    if [u['base'] for u in rec_pass] != [0, 12, blank]:
        return {'ok': False, 'error': 'formation_recognition_unexpected',
                'recognized': [u['base'] for u in rec_pass]}
    return {
        'ok': True, 'runtime_R': R, 'runtime_info': Rinfo,
        'source_products': [list(x), list(y)], 'q': list(q),
        'successor_base': blank, 'successor_p': list(dp), 'successor_f': list(df),
        'marker_assignments': len(m8.ORG_MARKER_CELLS),
        'marker_changes': changes,
        'formation_unit_assignments': 9,
        'formation_total_assignments': 9 + len(m8.ORG_MARKER_CELLS),
        'recognized_after': [u['base'] for u in rec_pass],
        'mat': tuple(mat),
        'source_units_local_material_unchanged': source_unchanged,
    }


def apply_source_loss(material, successor_base, mode, replace_products=None):
    mat = list(material)
    units = sorted(m8.recognize_units(tuple(mat)), key=lambda u: u['base'])
    source_units = [u for u in units if u['base'] != successor_base]
    if mode == 'release':
        for u in source_units:
            for i in range(12):
                mat[u['base'] + i] = 3
        sp = tuple(mat[successor_base:successor_base + 4])
        sf = tuple(mat[successor_base + 4:successor_base + 8])
        if (not m8._unit_signed(sp, sf) or
                mat[successor_base + 11] != m8.unit_check(sp, sf, successor_base)):
            return {'ok': False, 'error': 'successor_invalid_after_release'}
        for cell, v in zip(m8.ORG_MARKER_CELLS, m8.org_markers([(successor_base, sp, sf)])):
            mat[cell] = v
        succ = [u for u in m8.recognize_units(tuple(mat)) if u['base'] == successor_base]
        if len(succ) != 1:
            return {'ok': False, 'error': 'successor_missing_after_release',
                    'recognized': [u['base'] for u in m8.recognize_units(tuple(mat))]}
        return {'ok': True, 'mat': tuple(mat), 'mode': mode,
                'cleared_source_cells': len(source_units) * 12,
                'source_products_present': 0}
    if mode in ('hole', 'replace'):
        if mode == 'hole':
            repl = {(0, 0), (0, 0)}  # unused
        else:
            repl = replace_products or (((0, 0, 0), (0, 0, 0)))
        for idx, u in enumerate(source_units):
            vals = (3, 3, 3) if mode == 'hole' else tuple(repl[idx])
            for j in range(3):
                mat[u['base'] + 8 + j] = vals[j]
        return {'ok': True, 'mat': tuple(mat), 'mode': mode,
                'cleared_source_cells': 0,
                'source_products_present': 0 if mode == 'hole' else len(source_units)}
    return {'ok': False, 'error': 'unknown_loss_mode'}


def downstream_production(state0_down, legacy_after_down, expected_successor_base):
    """Actual material production+feedback on surviving signed unit(s) using
    internally computed downstream runtime R; writes product cells and token/
    ack material and validates feedback."""
    R, Rinfo = m8.runtime_operand(state0_down, legacy_after_down)
    mat = list(legacy_after_down.base.rows[1][st.M:st.BORN])
    units = sorted(m8.recognize_units(tuple(mat)), key=lambda u: u['base'])
    if expected_successor_base not in [u['base'] for u in units]:
        return {'ok': False, 'error': 'successor_not_recognized',
                'runtime_R': R, 'recognized': [u['base'] for u in units]}
    production = []
    feedback = []
    writes = 0
    for u in units:
        b = u['base']
        if u['p'][0] != 1:
            continue
        prod = m8.eval_rule(tuple(u['p']), R)
        for j in range(3):
            mat[b + 8 + j] = prod[j]
            writes += 1
        mat[b] = 0
        writes += 1
        production.append({'base': b, 'product': list(prod)})
    for u in units:
        b = u['base']
        p_now = tuple(mat[b:b + 4])
        f_now = tuple(mat[b + 4:b + 8])
        if not m8._unit_signed(p_now, f_now):
            continue
        if p_now[0] != 0 or f_now[0] != m8.ACK_READY:
            continue
        expected = m8.eval_rule(p_now, R)
        actual = tuple(mat[b + 8 + j] for j in range(3))
        if actual != expected:
            feedback.append({'base': b, 'accepted': False,
                             'expected': list(expected), 'actual': list(actual)})
            continue
        mat[b] = m8.TOKEN_READY
        mat[b + 5] = (f_now[1] + 1) % 3
        writes += 2
        feedback.append({'base': b, 'accepted': True,
                         'expected': list(expected), 'actual': list(actual)})
    rec = m8.recognize_units(tuple(mat))
    succ_entries = [x for x in feedback if x['base'] == expected_successor_base]
    prod_entry = [x for x in production if x['base'] == expected_successor_base]
    if not succ_entries or not succ_entries[0]['accepted'] or not prod_entry:
        return {'ok': False, 'error': 'successor_production_feedback_failed',
                'runtime_R': R, 'production': production, 'feedback': feedback}
    product = tuple(prod_entry[0]['product'])
    return {
        'ok': True, 'runtime_R': R, 'runtime_info': Rinfo,
        'product': list(product),
        'product_cells_material': [mat[expected_successor_base + 8 + j] for j in range(3)],
        'recognized_after': [u['base'] for u in rec],
        'production': production, 'feedback': feedback,
        'downstream_writes': writes,
        'mat': tuple(mat),
    }


def material_to_legal_historyworld(material, state0, legacy_after):
    rows = [list(r) for r in legacy_after.base.rows]
    rows[1][st.M:st.BORN] = list(material)
    rows_t = tuple(tuple(r) for r in rows)
    legal = st.legal(rows_t, legacy_after.base.tick)
    if not legal:
        return {'legal': False}
    base = st.World(legacy_after.base.profile, rows_t, legacy_after.base.tick,
                    legacy_after.base.tape, legacy_after.base.cursor,
                    legacy_after.base.credit)
    hw = st.HistoryWorld(base, legacy_after.history)
    cp = hw.checkpoint()
    restored = st.HistoryWorld.restore(cp)
    return {'legal': True, 'checkpoint_roundtrip': restored.digest() == hw.digest()}


def provenance_boundary():
    V = list(itertools.product(range(3), repeat=3))
    fibers = {}
    for x in V:
        for y in V:
            q = tuple((x[j] + 2 * y[j]) % 3 for j in range(3))
            fibers.setdefault(q, set()).add((x, y))
    return {
        'ordered_product_pairs': len(V) * len(V),
        'q_states': len(fibers),
        'fiber_sizes': sorted({len(v) for v in fibers.values()}),
        'max_fibers': max(len(v) for v in fibers.values()),
        'missing_trits_to_identify_ordered_product_pair_beyond_q': 3,
        'current_layout_canonical_free_cells': [90, 91],
        'current_layout_free_trit_states': 9,
        'q_cannot_authenticate_ordered_source_pair': True,
        'exact_pair_credential_capacity_bound': 'ordered pair 729=3^6 states; q supplies 3^3=27 aggregate states, so exact pair needs 3 additional trits=27 states beyond q; canonical 7-unit layout has only 2 free cells=9 states, product cells are overwritten by downstream production, and unit p/f/check/markers are consumed by signed recognition/feedback, so exact source-pair credential is impossible in canonical7 under the fixed M8 field semantics without changing state/layout/relation.',
        'unit_unit_fields_consumed_by_signed_p_f_check_markers': True,
        'successor_product_cells_used_by_downstream_production': True,
        'history_H_is_frozen_legacy_history_not_free_storage': True,
        'event_log_not_part_of_complete_state': True,
        'strict_boundary': 'q=x+2y retains 27 aggregate states, not the 729 ordered source product pairs, source coefficients/context, formation version/time, or accepted-production trajectory. No persistent credential/version field remains after successor production; q collision fibers are 27. Current frozen fields provide no authenticated source/version channel without changing state/relation semantics or adding explicit versioned provenance storage. The prototype is therefore a bounded synthetic source-loss aggregate retention construction, NOT full provenance/version authentication.',
    }


def run_case(R_formation, R_downstream, fixed_other):
    results = []
    formation_R_values = set()
    downstream_R_values = set()
    for c in all_coeffs():
        a, b = (c, fixed_other) if R_formation == (2, 0, 0) else (fixed_other, c)
        mat_src, x, y = build_source_material(R_formation, a, b)
        pair0, legacy_after, _ = make_synthetic_pair(R_formation, mat_src)
        form = formation_stage(pair0, legacy_after)
        if not form['ok']:
            results.append({'vary': list(c), 'ok': False,
                            'stage': 'formation', 'error': form})
            continue
        formation_R_values.add(tuple(form['runtime_R']))
        direct_before = direct_reader(form['mat'])
        # source loss modes
        loss_release = apply_source_loss(form['mat'], form['successor_base'], 'release')
        loss_hole = apply_source_loss(form['mat'], form['successor_base'], 'hole')
        loss_replace = apply_source_loss(form['mat'], form['successor_base'], 'replace',
                                         replace_products=((0, 0, 0), (0, 0, 0)))
        if not (loss_release['ok'] and loss_hole['ok'] and loss_replace['ok']):
            results.append({'vary': list(c), 'ok': False, 'stage': 'loss'})
            continue
        direct_release = direct_reader(loss_release['mat'])
        direct_hole = direct_reader(loss_hole['mat'])
        direct_replace = direct_reader(loss_replace['mat'])
        # downstream actual-R pair on released material (successor only)
        pair1, legacy1, _ = make_synthetic_pair(R_downstream, loss_release['mat'])
        down = downstream_production(pair1, legacy1, form['successor_base'])
        if not down['ok']:
            results.append({'vary': list(c), 'ok': False,
                            'stage': 'downstream', 'error': down})
            continue
        downstream_R_values.add(tuple(down['runtime_R']))
        # direct reader + production on replacement material (source products replaced)
        pair2, legacy2, _ = make_synthetic_pair(R_downstream, loss_replace['mat'])
        # For direct replacement, don't produce sources (they might be ready);
        # record direct reader material-level result and successor product expected.
        # Retention removal control: clear successor unit and markers.
        rem = list(loss_release['mat'])
        sb = form['successor_base']
        for i in range(12):
            rem[sb + i] = 3
        for cell, v in zip(m8.ORG_MARKER_CELLS, m8.org_markers([])):
            rem[cell] = v
        rem_units = [u['base'] for u in m8.recognize_units(tuple(rem))]
        direct_removed = direct_reader(rem)
        # swapped ordered placement: build material with x at base12, y at base0
        # (rules swapped too: second source first); q_swap should differ unless x==y
        mat_swap, x_swap, y_swap = build_source_material(R_formation, b if R_formation == (2, 0, 0) else a,
                                                         a if R_formation == (2, 0, 0) else b)
        # Better explicit swap of actual product/rule order: source unit0 gets rule b, unit1 rule a
        if R_formation == (2, 0, 0):
            mat_swap, xs, ys = build_source_material(R_formation, b, a)
        else:
            mat_swap, xs, ys = build_source_material(R_formation, b, a)
        q_swap = tuple((xs[j] + 2 * ys[j]) % 3 for j in range(3))
        # legal/checkpoint for formation+loss+downstream materials
        hw_form = material_to_legal_historyworld(form['mat'], pair0, legacy_after)
        hw_loss = material_to_legal_historyworld(loss_release['mat'], pair0, legacy_after)
        hw_down = material_to_legal_historyworld(down['mat'], pair1, legacy1)
        results.append({
            'vary': list(c), 'ok': True,
            'formation_R': list(form['runtime_R']),
            'downstream_R': list(down['runtime_R']),
            'q_historical': form['q'],
            'q_direct_before_loss': direct_before.get('q'),
            'q_direct_before_available': direct_before.get('available'),
            'q_direct_release_available': direct_release.get('available'),
            'q_direct_hole_available': direct_hole.get('available'),
            'q_direct_replace_available': direct_replace.get('available'),
            'q_direct_replace_q': direct_replace.get('q'),
            'historical_downstream_product': down['product'],
            'product_cells_material': down['product_cells_material'],
            'product_cells_non_HOLE': all(v in (0, 1, 2) for v in down['product_cells_material']),
            'feedback_accepted': any(f['base'] == sb and f['accepted'] for f in down['feedback']),
            'downstream_writes': down['downstream_writes'],
            'source_release_recognized': [u['base'] for u in m8.recognize_units(loss_release['mat'])],
            'source_hole_recognized': [u['base'] for u in m8.recognize_units(loss_hole['mat'])],
            'source_replace_recognized': [u['base'] for u in m8.recognize_units(loss_replace['mat'])],
            'retention_removed_recognized': rem_units,
            'retention_removed_direct_available': direct_removed.get('available'),
            'q_swap_order': list(q_swap),
            'swap_changes_q': tuple(q_swap) != tuple(form['q']),
            'source_units_local_material_unchanged': form['source_units_local_material_unchanged'],
            'legal_checkpoint': {
                'formation': hw_form, 'release': hw_loss, 'downstream': hw_down,
            },
            'writes_assignments': {
                'formation_unit': form['formation_unit_assignments'],
                'formation_markers_assignments': form['marker_assignments'],
                'downstream': down['downstream_writes'],
            },
        })
    ok_all = all(r['ok'] for r in results)
    oks = [r for r in results if r['ok']]
    q_set = {tuple(r['q_historical']) for r in oks}
    down_set = {tuple(r['historical_downstream_product']) for r in oks}
    prod_cells_all_complete = all(r['product_cells_non_HOLE'] for r in oks)
    feedback_all = all(r['feedback_accepted'] for r in oks)
    direct_before_eq = sum(1 for r in oks if tuple(r['q_direct_before_loss']) == tuple(r['q_historical']))
    direct_release_unavail = sum(1 for r in oks if r['q_direct_release_available'] is False)
    direct_hole_unavail = sum(1 for r in oks if r['q_direct_hole_available'] is False)
    direct_replace_available = sum(1 for r in oks if r['q_direct_replace_available'] is True)
    replace_q_set = {tuple(r['q_direct_replace_q']) for r in oks if r['q_direct_replace_available']}
    retention_removed_empty = all(r['retention_removed_recognized'] == [] for r in oks)
    return {
        'R_formation': list(R_formation), 'R_downstream': list(R_downstream),
        'variations': len(results), 'all_ok': ok_all,
        'formation_R_actual_set': [list(x) for x in sorted(formation_R_values)],
        'downstream_R_actual_set': [list(x) for x in sorted(downstream_R_values)],
        'distinct_q_historical': len(q_set),
        'distinct_historical_downstream_product': len(down_set),
        'distinct_historical_downstream_material_product': len({tuple(r['product_cells_material']) for r in oks}),
        'all_product_cells_non_HOLE': prod_cells_all_complete,
        'all_feedback_accepted': feedback_all,
        'direct_before_loss_equals_historical_count': direct_before_eq,
        'direct_release_unavailable_count': direct_release_unavail,
        'direct_hole_unavailable_count': direct_hole_unavail,
        'direct_replace_available_count': direct_replace_available,
        'direct_replace_q_distinct': len(replace_q_set),
        'retention_removed_recognized_empty_all': retention_removed_empty,
        'all_source_units_local_material_unchanged': all(r['source_units_local_material_unchanged'] for r in oks),
        'swap_changes_q_count': sum(1 for r in oks if r['swap_changes_q']),
        'all_formation_and_loss_and_downstream_legal_checkpoint': all(
            r['legal_checkpoint']['formation'].get('legal') and
            r['legal_checkpoint']['release'].get('legal') and
            r['legal_checkpoint']['downstream'].get('legal') and
            r['legal_checkpoint']['formation'].get('checkpoint_roundtrip') and
            r['legal_checkpoint']['release'].get('checkpoint_roundtrip') and
            r['legal_checkpoint']['downstream'].get('checkpoint_roundtrip')
            for r in oks),
        'total_candidate_write_assignments_per_case': {
            'formation_unit': 9, 'formation_markers_all6': 6,
            'downstream_production_feedback': oks[0]['downstream_writes'] if oks else None,
            'total': (15 + oks[0]['downstream_writes']) if oks else None,
            'source_release_counterfactual_cleared_cells': 24,
        },
        'sample': oks[0] if oks else None,
    }


def main():
    ev = evidence_check(ROOT)
    arch = k1.check_archive(ARCHIVE)
    rows = [k1.strict_json_loads(l) for l in
            gzip.decompress(ARCHIVE.read_bytes()).decode('utf-8').splitlines()]
    dom = k1.strict_domain_controls(rows[0]['image'])
    with tempfile.TemporaryDirectory() as td:
        td = Path(td)
        # First-row-only archive (D-L1-04 regression test): must be rejected.
        first_gz = td / 'first_row_only.jsonl.gz'
        with gzip.open(first_gz, 'wt', encoding='utf-8') as f:
            f.write(json.dumps(rows[0], ensure_ascii=False) + '\n')
        first_arch = k1.check_archive(first_gz)
        missing = k1.archive_reachability(td / 'missing.gz')
        ev_empty = evidence_check(td / 'empty')
        rel = str((SCI / 'D_L1_AGGREGATE_SIDE_OBSERVATION_CONSUMER_INDEPENDENT_AUDIT.md').relative_to(ROOT))
        fake_root = td / 'fake'
        t = fake_root / rel
        t.parent.mkdir(parents=True)
        t.write_text('unrelated replacement text', encoding='utf-8')
        ev_fake = evidence_check(fake_root)
        neg = {
            'actual_archive_gate_ok': arch.get('ok') is True and arch.get('rows') == 320,
            'first_row_only_archive_rejected': first_arch.get('ok') is False,
            'missing_archive_structured_fail': missing.get('ok') is False and missing.get('error') == 'archive_missing',
            'empty_evidence_root_rejected': ev_empty['ok'] is False,
            'unrelated_evidence_replacement_rejected':
                ev_fake['ok'] is False and ev_fake['files'][rel]['sha_ok'] is False,
        }
    # Third complete product channel and tampered product controls (54 each).
    third_reject = 0
    tamper_reject = 0
    tax = []
    for R in ((2, 0, 0), (1, 0, 0)):
        for c in all_coeffs():
            a, b = (c, (1, 1, 1)) if R == (2, 0, 0) else ((1, 1, 1), c)
            mat, x, y = build_source_material(R, a, b)
            # third complete product unit at base24
            m3 = list(mat)
            p3 = (1, 1, 1, 1)
            f3 = (1, 0, m8.sig_a(p3), m8.sig_b(p3))
            for i in range(4):
                m3[24 + i] = p3[i]; m3[28 + i] = f3[i]
            m3[35] = m8.unit_check(p3, f3, 24)
            for i, v in enumerate((0, 0, 0)):
                m3[32 + i] = v
            # markers for 3 units (need recompute if recognize succeeds)
            units3 = [(0, (1,) + tuple(a), (1, 0, m8.sig_a((1,) + tuple(a)), m8.sig_b((1,) + tuple(a)))),
                      (12, (1,) + tuple(b), (1, 0, m8.sig_a((1,) + tuple(b)), m8.sig_b((1,) + tuple(b)))),
                      (24, p3, f3)]
            for cell, v in zip(m8.ORG_MARKER_CELLS, m8.org_markers(units3)):
                m3[cell] = v
            p0, la0, _ = make_synthetic_pair(R, m3)
            f3res = formation_stage(p0, la0)
            if not f3res['ok'] and f3res.get('error') == 'source_unit_count_not_two':
                third_reject += 1
            # tampered product value
            mt = list(mat)
            mt[8] = (mt[8] + 1) % 3
            pt, lat, _ = make_synthetic_pair(R, mt)
            ftres = formation_stage(pt, lat)
            if not ftres['ok'] and ftres.get('error') == 'source_product_rule_mismatch':
                tamper_reject += 1
    # Wrong actual-R state pair substitutions on sample fixtures (both cancellation R,
    # no external expected_R API): source products built under one R must not validate under another.
    sample_mat0, sx0, sy0 = build_source_material((2, 0, 0), (0, 1, 2), (1, 1, 1))
    sample_mat1, sx1, sy1 = build_source_material((1, 0, 0), (1, 1, 1), (0, 1, 2))
    wrong_R_trials = 0
    wrong_R_accepts = 0
    for base_R, samp in (((2, 0, 0), sample_mat0), ((1, 0, 0), sample_mat1)):
        for Ralt in itertools.product(range(3), repeat=3):
            if Ralt == base_R:
                continue
            pa, laa, _ = make_synthetic_pair(Ralt, samp)
            res = formation_stage(pa, laa)
            wrong_R_trials += 1
            if res['ok']:
                wrong_R_accepts += 1
    prov = provenance_boundary()
    R200 = run_case((2, 0, 0), (0, 0, 1), (1, 1, 1))
    R100 = run_case((1, 0, 0), (0, 1, 0), (1, 1, 1))
    eng_ok = (ev['ok'] and all(neg.values()) and
              dom['all_d_h1_11_rejected'] and dom['all_extra_type_negatives_rejected'] and
              dom['all_nonfinite_rejected'] and dom['duplicate_key_rejected'] and
              dom['frozen_historyworld_restore_legal'])
    proto_ok = (R200['all_ok'] and R100['all_ok'] and
                R200['distinct_q_historical'] == 27 and R100['distinct_q_historical'] == 27 and
                R200['distinct_historical_downstream_product'] == 27 and
                R100['distinct_historical_downstream_product'] == 27 and
                R200['all_product_cells_non_HOLE'] and R100['all_product_cells_non_HOLE'] and
                R200['all_feedback_accepted'] and R100['all_feedback_accepted'] and
                R200['direct_before_loss_equals_historical_count'] == 27 and
                R100['direct_before_loss_equals_historical_count'] == 27 and
                R200['direct_release_unavailable_count'] == 27 and
                R100['direct_release_unavailable_count'] == 27 and
                R200['direct_hole_unavailable_count'] == 27 and
                R100['direct_hole_unavailable_count'] == 27 and
                R200['direct_replace_available_count'] == 27 and
                R100['direct_replace_available_count'] == 27 and
                R200['direct_replace_q_distinct'] == 1 and R100['direct_replace_q_distinct'] == 1 and
                R200['retention_removed_recognized_empty_all'] and
                R100['retention_removed_recognized_empty_all'] and
                R200['all_source_units_local_material_unchanged'] and
                R100['all_source_units_local_material_unchanged'] and
                R200['all_formation_and_loss_and_downstream_legal_checkpoint'] and
                R100['all_formation_and_loss_and_downstream_legal_checkpoint'] and
                third_reject == 54 and tamper_reject == 54 and
                wrong_R_trials == 52 and wrong_R_accepts == 0 and
                prov['fiber_sizes'] == [27] and prov['ordered_product_pairs'] == 729)
    ok = eng_ok and proto_ok
    return {
        'task': 'N1_HISTORICAL_CONTRIBUTION_RETENTION_UNDER_SOURCE_LOSS_AND_SUCCESSOR_REUSE',
        'role': 'B/C/Codex',
        'deliverable_kind': 'zero-step synthetic legal source-loss historical aggregate retention prototype + actual downstream material production/feedback + bounded provenance/version insufficiency',
        'natural_run': False, 'ready_to_run': False,
        'new_whole_machine_candidate': False,
        'native_step_calls': 0,
        'fixed_archive_replay_steps': 0,
        'synthetic_fixture_cases': 54,
        'evidence_gate': {
            'pins': ev,
            'actual_archive_gate': arch,
            'engineering_negative_controls': neg,
            'strict_state_controls': dom,
            'ok': eng_ok,
        },
        'formation_controls': {
            'third_complete_product_channel_rejected': third_reject,
            'third_complete_product_channel_total': 54,
            'tampered_source_product_rule_mismatch_rejected': tamper_reject,
            'tampered_source_product_total': 54,
            'wrong_actual_R_state_trials': wrong_R_trials,
            'wrong_actual_R_accepted': wrong_R_accepts,
            'no_external_expected_R_parameter': True,
            'no_stored_R_material': True,
        },
        'R200_formation_2_0_0_downstream_0_0_1': R200,
        'R100_formation_1_0_0_downstream_0_1_0': R100,
        'provenance_boundary': prov,
        'cost_accounting_abstract_not_D04': {
            'formation_unit_assignments': 9,
            'formation_marker_assignments_all6': 6,
            'downstream_production_product_and_token': 4,
            'downstream_feedback_token_ack': 2,
            'total_candidate_material_assignments_excluding_source_loss': 21,
            'source_loss_release_counterfactual_cleared_cells': 24,
            'direct_reader_product_reads': 6,
            'runtime_R_material_history_scan_per_evaluation': 184,
            'runtime_R_evaluations_per_case': 2,
            'R_scans_not_priced_in_M8': True,
            'note': 'abstract explicit assignment/read count; marker assigns include all6 (not only value changes); D04 word-level/credit closure not passed, no natural run.',
        },
        'boundary': {
            'real_downstream_material_write': 'Downstream product cells are actually written (non-HOLE) and feedback accepted in synthetic legal fixture; still synthetic zero-native, not natural transition.',
            'source_loss_modes': 'release removes both source unit spans; hole removes source product values; replace overwrites products with zero pair; direct current reader is unavailable after release/hole and constant after fixed replacement, while successor q retains 27 historical variants.',
            'old_function_capacity': 'source units local p/f/check/products unchanged during formation; source release is explicit loss intervention; successor uses one normal signed unit span (base24 in fixture) and no side cells; at saturated7-unit organization blank span/capacity conflict remains to be handled by candidate scheduling/old-footprint arbitration.',
            'provenance_not_solved': 'q=x+2y only 27 aggregate states vs 729 ordered product pairs (fibers27); no persistent source identity/ordered coefficients/formation time/version/credential field survives successor production; no event log/H free storage; partial construction only, not full provenance/version authentication.',
            'no_expansion': 'no new material cells, slots, tags, global markers, cache, side table, or free history; no 92-grid expansion.',
            'next_authorization': 'Native candidate/run requires separate exact candidate commit, legal complete preimage, fixed budget/stop conditions and A/user authorization; no READY_TO_RUN.',
        },
        'status': ('N1_SYNTHETIC_SOURCE_LOSS_RETENTION_WITH_PROVENANCE_BOUNDARY_DELIVERED'
                   if ok else 'N1_ANALYSIS_FAIL'),
    }


if __name__ == '__main__':
    out = main()
    print(json.dumps(out, indent=2, sort_keys=True, ensure_ascii=False, allow_nan=False))
    sys.exit(0 if out['status'] == 'N1_SYNTHETIC_SOURCE_LOSS_RETENTION_WITH_PROVENANCE_BOUNDARY_DELIVERED' else 2)
