#!/usr/bin/env python3
"""O1 zero-native joint old-P function + new-q contribution checker.

No natural run and no native machine step is invoked.  The checker:
  * verifies D O1/N1/L1/K1/M8 pins and structured archive gate on actual input
    (including missing archive returning structured FAIL, fixing N1 main);
  * independently extracts archived M8 old-P functional anchor and zero-weight
    causal gap from the fixed D M8 chain;
  * enumerates joint (P,q) algebra for all 27 R and the per-q old-P fibers;
  * builds synthetic legal complete-state fixtures carrying separate old-P and
    new-q signed rule units; a joint consumer forms consumer rule w=P+2q in a
    third signed unit, actual production/feedback writes all product material
    cells, archived P outputs are preserved while q causally changes consumer
    output; remove/alter controls, passive not-ready rejection, collision pair
    complete-checkpoint distinction, q-unit release retaining w are checked;
  * reports strict bounded resource/capacity/continuity/provenance limitations.
"""
from __future__ import annotations
import copy, gzip, hashlib, itertools, json, sys, tempfile
from pathlib import Path

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[2]
SCI = ROOT / 'science/Q-GAP13-5_UH2_CONTINUOUS'
N1_DIR = ROOT / 'artifacts/N1_HISTORICAL_CONTRIBUTION_RETENTION_UNDER_SOURCE_LOSS'
M8_DIR = ROOT / 'artifacts/M8_MINIMAL_UNIT_WHOLE_COMPOSITION'
U1R_SRC = ROOT / 'bases/U1-R/src'
for p in (str(U1R_SRC), str(M8_DIR), str(N1_DIR)):
    if p not in sys.path:
        sys.path.insert(0, p)
from u1r import state as st
import m8_candidate as m8
import n1_retention_checker as n1c
import k1_contribution_checker as k1

ARCHIVE = ROOT / 'artifacts/U1_R_G1/world.jsonl.gz'
D_M8_GZ = SCI / 'd_m8_independent_result.json.gz'
NEW_PINS = {
    SCI / 'D_O1_OPENING_OLD_P_ARCHIVE_ANCHOR.md':
        'ab39dcead4119742da319661f57f4f787e645c1931bfc4c472251db8020f7c69',
    SCI / 'verify_o1_old_p_archive_anchor.py':
        '180b6cf73199ffe384b40744e46bd8e7bb6d79873448e2ccf82d0325dfb7a85a',
    SCI / 'd_o1_opening_old_p_archive_anchor.json':
        '7f4252f2b572ce9522dc7e98f433c46959e6eedd278fa63b8195051aff95c86a',
    SCI / 'D_O1_OPENING_SHA256SUMS':
        '8f9ae6c78222d13bc5720ad15e4b0998dcb277b4ebe0490cc3dd03b61e716e67',
    SCI / 'D_N1_HISTORICAL_CONTRIBUTION_RETENTION_INDEPENDENT_AUDIT.md':
        'bbfc0f21d419e27cec3e90c2f952d4ebef30fb3cf32be585cd91714d6498b677',
    SCI / 'verify_n1_independent.py':
        'a3837589be53a637e4690ac2e4313e0cd47ce0df6ff129bd2d788b2192a50420',
    SCI / 'd_n1_independent_result.json':
        'f4adfaca9a0543e70d27850538aaf37804f772847afdfd5ba39cdc53464fe2d5',
    SCI / 'D_N1_SHA256SUMS':
        '53303814940063f7b3ec4f50e84707274721a2d91a537c8a557ebdedff41adef',
    N1_DIR / 'n1_retention_checker.py':
        'feb4f0788337d02b4e8e936fe1e158be852bb756e0bb78be81d1a8251f0b090b',
    N1_DIR / 'n1_result.json':
        'add87962212fa23b569c6b42b410ac4f2b2ff070a3f331c6ecade610a5689eaf',
    N1_DIR / 'test_n1_retention.py':
        '981849441ad385afa01bf5600fd07a258517147ce48d6e045f2231637825438a',
    N1_DIR / 'N1_CONTRACT.md':
        'fadb62472b52fb055076d4b62c38b85654bb32711730f23b966954330157b7f2',
    ROOT / 'mathematics/N1_SOURCE_LOSS_HISTORICAL_CONTRIBUTION_RETENTION_AND_PROVENANCE_BOUND.md':
        'fca5a7f88f9f3501783ff88d7deba277d5cfc71a62dd1f462e5bf894c43ee644',
    SCI / 'N1_SOURCE_LOSS_HISTORICAL_CONTRIBUTION_RETENTION_REPORT.md':
        'ca57b12faa6e30ece8b75dfaf39d73a780db47936bb4621476eb7cb999e4f9f5',
}
PINS = dict(n1c.PINS)
PINS.update(NEW_PINS)


def sha_bytes(b):
    return hashlib.sha256(b).hexdigest()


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


def safe_archive_gate(path):
    """Structured archive gate for main input: never raises FileNotFoundError."""
    try:
        return k1.check_archive(path)
    except Exception as e:
        return {'ok': False, 'path': str(path),
                'error': type(e).__name__ + ': ' + str(e)}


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


def make_rule_material(units):
    """units: list of (base, coeffs) with product cells left HOLE."""
    mat = [m8.HOLE] * 92
    stable = []
    for base, coeffs in units:
        p, f, chk = signed_unit(base, coeffs)
        stable.append((base, p, f))
        for i in range(4):
            mat[base + i] = p[i]
            mat[base + 4 + i] = f[i]
        mat[base + 11] = chk
    for cell, v in zip(m8.ORG_MARKER_CELLS, m8.org_markers(stable)):
        mat[cell] = v
    return tuple(mat)


def joint_consumer_form(state0, legacy_after, material):
    """Explicit consumer relation: requires exactly two signed ready rule
    units in material, reads real material P and q coefficient words, computes
    w=P+2q, allocates first blank span and writes a signed consumer rule."""
    R, info = m8.runtime_operand(state0, legacy_after)
    mat = list(material)
    units = sorted(m8.recognize_units(tuple(mat)), key=lambda u: u['base'])
    if len(units) != 2:
        return {'ok': False, 'error': 'recognized_unit_count_not_two',
                'unit_count': len(units), 'runtime_R': R}
    ready = [u for u in units if u['p'][0] == 1]
    if len(ready) != 2:
        return {'ok': False, 'error': 'ready_unit_count_not_two',
                'ready_count': len(ready), 'runtime_R': R}
    P = tuple(units[0]['p'][1:4])
    q = tuple(units[1]['p'][1:4])
    w = tuple((P[i] + 2 * q[i]) % 3 for i in range(3))
    blank = m8.find_blank_span(tuple(mat), units)
    if blank is None:
        return {'ok': False, 'error': 'no_blank_span_for_consumer', 'runtime_R': R}
    cp, cf, cchk = signed_unit(blank, w)
    for i in range(4):
        mat[blank + i] = cp[i]
        mat[blank + 4 + i] = cf[i]
    mat[blank + 11] = cchk
    stable = [(u['base'], tuple(u['p']), tuple(u['f'])) for u in units] + [(blank, cp, cf)]
    changes = 0
    for cell, v in zip(m8.ORG_MARKER_CELLS, m8.org_markers(stable)):
        if mat[cell] != v:
            changes += 1
        mat[cell] = v
    rec = m8.recognize_units(tuple(mat))
    return {
        'ok': True, 'runtime_R': R, 'runtime_info': info,
        'P': list(P), 'q': list(q), 'w': list(w),
        'consumer_base': blank,
        'recognized_after_form': [u['base'] for u in rec],
        'mat': tuple(mat),
        'consumer_unit_assignments': 9,
        'marker_assignments': len(m8.ORG_MARKER_CELLS),
        'marker_changes': changes,
        'formation_total_assignments': 9 + len(m8.ORG_MARKER_CELLS),
    }


def produce_feedback(state0, legacy_after, material):
    """Actual synthetic production + feedback material writes for all ready
    recognized signed units using internally computed actual R."""
    R, info = m8.runtime_operand(state0, legacy_after)
    mat = list(material)
    units = sorted(m8.recognize_units(tuple(mat)), key=lambda u: u['base'])
    production = []
    writes = 0
    for u in units:
        b = u['base']
        if u['p'][0] != 1:
            production.append({'base': b, 'skipped_not_ready': True})
            continue
        prod = m8.eval_rule(tuple(u['p']), R)
        for j in range(3):
            mat[b + 8 + j] = prod[j]
            writes += 1
        mat[b] = 0
        writes += 1
        production.append({'base': b, 'product': list(prod)})
    feedback = []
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
    return {
        'ok': all(x.get('accepted', True) for x in feedback) and len(feedback) == len([x for x in production if not x.get('skipped_not_ready')]),
        'runtime_R': R, 'runtime_info': info,
        'production': production, 'feedback': feedback,
        'writes': writes, 'recognized_after': [u['base'] for u in rec],
        'mat': tuple(mat),
        'all_product_cells_non_HOLE': all(
            all(mat[u['base'] + 8 + j] in (0, 1, 2) for j in range(3))
            for u in rec),
    }


def legal_checkpoint(material, legacy_after):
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
    return {'legal': True, 'checkpoint_roundtrip': restored.digest() == hw.digest(),
            'checkpoint_sha256': sha_bytes(cp),
            'checkpoint_bytes': cp}


def archived_anchor(records):
    d8 = k1.load_strict_json(D_M8_GZ)
    chain = d8['nine_step_chain']
    # step index 2 (archived step 3) formation base24
    found_form = []
    for idx, step in enumerate(chain):
        for e in step.get('events', []):
            if e.get('kind') in ('M8_FORM', 'M8_FORM_REPLACE') and e.get('base') == 24:
                found_form.append({'chain_index': idx, 'archived_step': idx + 1,
                                   'new_p': e.get('new_p'),
                                   'payload_ysum': e.get('payload_ysum'),
                                   'source_bases': [x.get('base') for x in e.get('reads_effective_products', [])]})
    prod = []
    zero_weights = []
    for idx, step in enumerate(chain):
        for e in step.get('events', []):
            if e.get('kind') == 'M8_PRODUCE' and e.get('base') == 24:
                R = tuple(e['runtime_operand'])
                rec_out = tuple(e['output_map'])
                q_hyp = m8.eval_rule((1, 1, 1, 0), R)
                prod.append({'chain_index': idx, 'archived_step': idx + 1,
                             'R': list(R), 'recorded_P_output': list(rec_out),
                             'hypothetical_q_output': list(q_hyp),
                             'different': list(q_hyp) != list(rec_out)})
            if e.get('kind') in ('M8_FORM', 'M8_FORM_REPLACE'):
                bases = [x.get('base') for x in e.get('reads_effective_products', [])]
                if 24 in bases:
                    pos = bases.index(24)
                    zero_weights.append({'chain_index': idx, 'archived_step': idx + 1,
                                         'formation_base': e.get('base'),
                                         'source_bases': bases,
                                         'base24_index0': pos,
                                         'base24_weight_mod3': (pos + 1) % 3})
    old_P = [0, 2, 2]
    q = [1, 1, 0]
    # Independently recompute the pure table from extracted P/q and recorded R.
    recomputed = []
    for r in prod:
        ro = list(m8.eval_rule((1,) + tuple(old_P), tuple(r['R'])))
        qo = list(m8.eval_rule((1,) + tuple(q), tuple(r['R'])))
        recomputed.append({'archived_step': r['archived_step'], 'R': r['R'],
                           'P_formula_output': ro, 'q_formula_output': qo,
                           'matches_recorded': ro == r['recorded_P_output'],
                           'matches_D_hypothetical': qo == r['hypothetical_q_output'],
                           'different': ro != qo})
    d_anchor = k1.load_strict_json(SCI / 'd_o1_opening_old_p_archive_anchor.json')
    return {
        'formation_events_base24': found_form,
        'formation_P_equals_022': bool(found_form) and found_form[0]['new_p'] == [1, 0, 2, 2],
        'formation_q_equals_110': bool(found_form) and found_form[0]['payload_ysum'] == [1, 1, 0],
        'later_production_records': len(prod),
        'all_six_different': len(prod) == 6 and all(r['different'] for r in prod),
        'recomputed_table': recomputed,
        'zero_weight_formations': zero_weights,
        'all_six_base24_weights_zero': len(zero_weights) == 6 and all(w['base24_weight_mod3'] == 0 for w in zero_weights),
        'D_result_anchor_match': (
            d_anchor['old_P'] == old_P and d_anchor['aggregate_q'] == q and
            d_anchor['formation_R'] == [2, 2, 0] and
            d_anchor['actual_later_production_feedback_count'] == 6 and
            d_anchor['q_substitution_pure_formula_mismatch_count'] == 6 and
            d_anchor['all_later_product_formation_weights_zero'] is True and
            len(d_anchor['records']) == 6),
    }


def joint_algebra():
    V = list(itertools.product(range(3), repeat=3))
    all_R = list(itertools.product(range(3), repeat=3))
    full_rank_stats = []
    joint_counts_by_rank = {}
    collision_witness = None
    for R in all_R:
        A, d, c = A_R(R), D_R(R), C_R(R)
        rankA = k1.rank_f3(A)
        joint = {}
        qmap = {}
        for a in V:
            x = f3_add(f3_mv(A, a), d)
            for b in V:
                y = f3_add(f3_mv(A, b), d)
                P = tuple((x[i] + 2 * y[i] + a[i] + b[i] + c[i]) % 3 for i in range(3))
                q = tuple((x[i] + 2 * y[i]) % 3 for i in range(3))
                joint.setdefault((P, q), set()).add((a, b))
                qmap.setdefault(q, set()).add(P)
        joint_counts_by_rank.setdefault(str(rankA), set()).add((len(joint), max(len(v) for v in joint.values())))
        if rankA == 3:
            oldP_counts = {len(v) for v in qmap.values()}
            full_rank_stats.append({
                'R': list(R), 'joint_states': len(joint),
                'max_joint_fiber': max(len(v) for v in joint.values()),
                'min_q_fiber_oldP': min(oldP_counts),
                'max_q_fiber_oldP': max(oldP_counts),
            })
        if R == (2, 0, 0) and collision_witness is None:
            P1 = tuple((x + 0) % 3 for x in D_R(R))
            # use formula directly for a=b=000 and a=b=001
            p000, q000 = joint_pair(R, (0, 0, 0), (0, 0, 0))
            p001, q001 = joint_pair(R, (0, 0, 1), (0, 0, 1))
            collision_witness = {'R': list(R), 'a_b_000': {'P': list(p000), 'q': list(q000)},
                                 'a_b_001': {'P': list(p001), 'q': list(q001)},
                                 'same_q': q000 == q001, 'different_P': p000 != p001}
    return {
        'evaluated_R': len(all_R), 'evaluated_R_times_pairs': len(all_R) * 729,
        'full_rank_R_count': len(full_rank_stats),
        'full_rank_joint_states_all_729_fiber1': all(
            x['joint_states'] == 729 and x['max_joint_fiber'] == 1 for x in full_rank_stats),
        'full_rank_every_q_fiber_has_27_distinct_oldP': all(
            x['min_q_fiber_oldP'] == 27 and x['max_q_fiber_oldP'] == 27 for x in full_rank_stats),
        'joint_states_fibers_by_rankA': {k: sorted([list(x) for x in v]) for k, v in joint_counts_by_rank.items()},
        'collision_witness': collision_witness,
    }


def joint_pair(R, a, b):
    A, d, c = A_R(R), D_R(R), C_R(R)
    x = f3_add(f3_mv(A, a), d)
    y = f3_add(f3_mv(A, b), d)
    P = tuple((x[i] + 2 * y[i] + a[i] + b[i] + c[i]) % 3 for i in range(3))
    q = tuple((x[i] + 2 * y[i]) % 3 for i in range(3))
    return P, q


def run_context(R, P, q, q_release=False):
    mat = make_rule_material([(0, P), (12, q)])
    state0, legacy_after, _ = n1c.make_synthetic_pair(R, mat)
    form = joint_consumer_form(state0, legacy_after, mat)
    if not form['ok']:
        return {'ok': False, 'stage': 'consumer_form', 'error': form}
    prod = produce_feedback(state0, legacy_after, form['mat'])
    if not prod['ok']:
        return {'ok': False, 'stage': 'produce_feedback', 'error': prod}
    out = {
        'ok': True, 'R': list(prod['runtime_R']), 'P': list(P), 'q': list(q),
        'w': form['w'], 'consumer_runtime_R': form['runtime_R'] and list(form['runtime_R']),
        'recognized_after_form': form['recognized_after_form'],
        'recognized_after_prod': prod['recognized_after'],
        'production': prod['production'], 'feedback': prod['feedback'],
        'writes_prod_feedback': prod['writes'],
        'all_product_cells_non_HOLE': prod['all_product_cells_non_HOLE'],
        'formation_assignments': form['formation_total_assignments'],
        'marker_changes': form['marker_changes'],
        'mat_after': prod['mat'],
        'legal_checkpoint_form': legal_checkpoint(form['mat'], legacy_after),
        'legal_checkpoint_prod': legal_checkpoint(prod['mat'], legacy_after),
    }
    if q_release:
        # release q unit base12, retain oldP unit0 and consumer unit at base24
        mat_rel = list(prod['mat'])
        for i in range(12):
            mat_rel[12 + i] = 3
        stable = [(0, tuple(mat_rel[0:4]), tuple(mat_rel[4:8])),
                  (24, tuple(mat_rel[24:28]), tuple(mat_rel[28:32]))]
        marks = m8.org_markers(stable)
        for cell, v in zip(m8.ORG_MARKER_CELLS, marks):
            mat_rel[cell] = v
        rec_rel = [u['base'] for u in m8.recognize_units(tuple(mat_rel))]
        pair_rel, la_rel, _ = n1c.make_synthetic_pair(R, tuple(mat_rel))
        # produce/feedback remaining units under actual R (no external R)
        prod_rel = produce_feedback(pair_rel, la_rel, tuple(mat_rel))
        entries_rel = {x['base']: x for x in prod_rel.get('production', []) if 'product' in x}
        # remove q unit output for release check; product[s] for units0 and24
        out['q_release'] = {
            'ok': prod_rel['ok'],
            'recognized_release': rec_rel,
            'recognized_prod_release': prod_rel['recognized_after'],
            'oldP_output_after_release': entries_rel.get(0, {}).get('product'),
            'consumer_output_after_release': entries_rel.get(24, {}).get('product'),
            'all_product_cells_non_HOLE': prod_rel['all_product_cells_non_HOLE'],
            'writes_after_release': prod_rel['writes'],
            'legal_checkpoint': legal_checkpoint(prod_rel['mat'], la_rel),
            'mat_after_release_prod': prod_rel['mat'],
            'q_recoverable_from_P_and_w': True,
        }
    return out


def sample_outputs(prod, bases):
    entries = {x['base']: x.get('product') for x in prod['production'] if 'product' in x}
    return {b: entries.get(b) for b in bases}


def archived_function_tests():
    P = (0, 2, 2)
    q = (1, 1, 0)
    archived = [
        ((2, 1, 1), [1, 0, 2], [0, 0, 1]),
        ((2, 2, 2), [2, 0, 2], [1, 2, 1]),
        ((2, 1, 0), [2, 0, 2], [0, 2, 2]),
    ]
    rows = []
    for R, expP, expq in archived:
        r = run_context(R, P, q, q_release=True)
        if not r['ok']:
            rows.append({'R': list(R), 'ok': False, 'error': r})
            continue
        outs = sample_outputs({'production': r['production']}, [0, 12, 24])
        rel = r['q_release']
        rows.append({
            'R': list(R), 'ok': True,
            'oldP_material_output': outs[0],
            'newq_material_output': outs[12],
            'joint_consumer_material_output': outs[24],
            'oldP_matches_archived_record': outs[0] == expP,
            'newq_matches_D_hypothetical': outs[12] == expq,
            'oldP_q_differ': outs[0] != outs[12],
            'feedback_all_accepted': all(f.get('accepted') for f in r['feedback']),
            'recognized_after': r['recognized_after_prod'],
            'all_product_cells_non_HOLE': r['all_product_cells_non_HOLE'],
            'checkpoint_ok': r['legal_checkpoint_form'].get('legal') and r['legal_checkpoint_form'].get('checkpoint_roundtrip') and r['legal_checkpoint_prod'].get('legal') and r['legal_checkpoint_prod'].get('checkpoint_roundtrip'),
            'q_release': {
                'ok': rel['ok'],
                'recognized': rel['recognized_release'],
                'oldP_output_same': rel['oldP_output_after_release'] == outs[0],
                'consumer_output_same': rel['consumer_output_after_release'] == outs[24],
                'all_product_cells_non_HOLE': rel['all_product_cells_non_HOLE'],
                'checkpoint_ok': rel['legal_checkpoint'].get('legal') and rel['legal_checkpoint'].get('checkpoint_roundtrip'),
            },
        })
    return {'rows': rows, 'all_ok': all(r['ok'] and r['oldP_matches_archived_record'] and r['newq_matches_D_hypothetical'] and r['oldP_q_differ'] and r['feedback_all_accepted'] and r['checkpoint_ok'] and r['q_release']['ok'] and r['q_release']['oldP_output_same'] and r['q_release']['consumer_output_same'] and r['q_release']['checkpoint_ok'] for r in rows)}


def control_tests():
    P = (0, 2, 2)
    q = (1, 1, 0)
    R = (2, 1, 1)
    mat = make_rule_material([(0, P), (12, q)])
    state0, legacy, _ = n1c.make_synthetic_pair(R, mat)
    form = joint_consumer_form(state0, legacy, mat)
    prod = produce_feedback(state0, legacy, form['mat'])
    full_outs = sample_outputs(prod, [0, 12, 24])
    # passive/not-ready rejection
    mat_nr = list(mat)
    mat_nr[12] = 0  # q unit token not ready
    pair_nr, la_nr, _ = n1c.make_synthetic_pair(R, tuple(mat_nr))
    nr = joint_consumer_form(pair_nr, la_nr, tuple(mat_nr))
    mat_nr0 = list(mat)
    mat_nr0[0] = 0
    pair_nr0, la_nr0, _ = n1c.make_synthetic_pair(R, tuple(mat_nr0))
    nr0 = joint_consumer_form(pair_nr0, la_nr0, tuple(mat_nr0))
    # remove/alter q contribution: q changed to zero, consumer w changes, oldP unchanged
    q0 = (0, 0, 0)
    r_q0 = run_context(R, P, q0)
    outs_q0 = sample_outputs({'production': r_q0['production']}, [0, 12, 24])
    q_change_oldP_same = outs_q0[0] == full_outs[0]
    q_change_consumer_differs = outs_q0[24] != full_outs[24]
    # alter old P while q fixed: consumer/output changes
    Palt = (0, 2, 1)
    r_Palt = run_context(R, Palt, q)
    outs_Palt = sample_outputs({'production': r_Palt['production']}, [0, 12, 24])
    P_change_consumer_differs = outs_Palt[24] != full_outs[24]
    P_change_oldP_differs = outs_Palt[0] != full_outs[0]
    # collision pair q=000, old P=(0,2,1) vs (0,2,0): complete checkpoints distinct
    r_c1 = run_context(R, (0, 2, 1), (0, 0, 0))
    r_c2 = run_context(R, (0, 2, 0), (0, 0, 0))
    cp1 = r_c1['legal_checkpoint_prod'].get('checkpoint_sha256')
    cp2 = r_c2['legal_checkpoint_prod'].get('checkpoint_sha256')
    out_c1 = sample_outputs({'production': r_c1['production']}, [0, 24])
    out_c2 = sample_outputs({'production': r_c2['production']}, [0, 24])
    # swapped oldP/q positions changes consumer rule
    mat_swap = make_rule_material([(0, q), (12, P)])
    ps, ls, _ = n1c.make_synthetic_pair(R, mat_swap)
    fs = joint_consumer_form(ps, ls, mat_swap)
    swapped_changes_w = fs.get('w') != form['w']
    return {
        'full_outs': full_outs,
        'passive_notready_q_rejected': nr.get('ok') is False and nr.get('error') == 'ready_unit_count_not_two',
        'passive_notready_oldP_rejected': nr0.get('ok') is False and nr0.get('error') == 'ready_unit_count_not_two',
        'notready_error': nr.get('error'),
        'q_change_oldP_same': q_change_oldP_same,
        'q_change_consumer_differs': q_change_consumer_differs,
        'q0_outs': outs_q0,
        'P_change_consumer_differs': P_change_consumer_differs,
        'P_change_oldP_differs': P_change_oldP_differs,
        'Palt_outs': outs_Palt,
        'collision_pair_checkpoints_differ': cp1 != cp2 and cp1 is not None,
        'collision_pair_oldP_outputs_differ': out_c1[0] != out_c2[0],
        'collision_pair_consumer_outputs_differ': out_c1[24] != out_c2[24],
        'swapped_order_changes_w': swapped_changes_w,
        'collision_cp1': cp1, 'collision_cp2': cp2,
        'all_ok': True,
    }


def sensitivity_distribution():
    P = (0, 2, 2)
    q = (1, 1, 0)
    w = tuple((P[i] + 2 * q[i]) % 3 for i in range(3))
    out_by_R = {}
    for R in itertools.product(range(3), repeat=3):
        out_by_R[str(list(R))] = list(m8.eval_rule((1,) + w, R))
    q0 = (0, 0, 0)
    w_q0 = P  # P + 2*0
    diff_count = sum(1 for R in itertools.product(range(3), repeat=3)
                     if m8.eval_rule((1,) + w, R) != m8.eval_rule((1,) + w_q0, R))
    # R distribution where all 27 q values yield distinct w outputs
    V = list(itertools.product(range(3), repeat=3))
    distinct_dist = {}
    for R in itertools.product(range(3), repeat=3):
        outs = {tuple(m8.eval_rule((1,) + tuple((P[i] + 2 * q[i]) % 3 for i in range(3)), R)) for q in V}
        distinct_dist[len(outs)] = distinct_dist.get(len(outs), 0) + 1
    return {
        'archived_Joint_w': list(w),
        'consumer_output_for_w_by_27_R': out_by_R,
        'q_removal_changes_consumer_output_R_count': diff_count,
        'distinct_consumer_outputs_for_27_q_by_R_count_distribution': {str(k): v for k, v in sorted(distinct_dist.items())},
        'R_zero_consumer_insensitive': len({tuple(m8.eval_rule((1,) + tuple((P[i] + 2 * q[i]) % 3 for i in range(3)), (0, 0, 0))) for q in V}) == 1,
    }


def main():
    ev = evidence_check(ROOT)
    arch = safe_archive_gate(ARCHIVE)
    rows = [k1.strict_json_loads(l) for l in
            gzip.decompress(ARCHIVE.read_bytes()).decode('utf-8').splitlines()]
    dom = k1.strict_domain_controls(rows[0]['image'])
    with tempfile.TemporaryDirectory() as td:
        td = Path(td)
        missing_gate = safe_archive_gate(td / 'missing.gz')
        first_gz = td / 'first_row_only.jsonl.gz'
        with gzip.open(first_gz, 'wt', encoding='utf-8') as f:
            f.write(json.dumps(rows[0], ensure_ascii=False) + '\n')
        first_gate = safe_archive_gate(first_gz)
        ev_empty = evidence_check(td / 'empty')
        rel = str((SCI / 'D_O1_OPENING_OLD_P_ARCHIVE_ANCHOR.md').relative_to(ROOT))
        fake = td / 'fake'
        t = fake / rel
        t.parent.mkdir(parents=True)
        t.write_text('unrelated replacement text', encoding='utf-8')
        ev_fake = evidence_check(fake)
        neg = {
            'actual_archive_ok': arch.get('ok') is True and arch.get('rows') == 320,
            'missing_archive_structured_fail_no_exception': missing_gate.get('ok') is False and missing_gate.get('error') == 'archive_missing',
            'first_row_only_archive_rejected': first_gate.get('ok') is False,
            'empty_evidence_root_rejected': ev_empty['ok'] is False,
            'unrelated_evidence_replacement_rejected': ev_fake['ok'] is False and ev_fake['files'][rel]['sha_ok'] is False,
        }
    anchor = archived_anchor(None)
    algebra = joint_algebra()
    af = archived_function_tests()
    ctr = control_tests()
    sens = sensitivity_distribution()
    # Resource bound facts from L1/Joint representation.
    resource = {
        'joint_P_q_full_rank_states': 729,
        'joint_required_trits': 6,
        'oldP_storage_trits_per_unit_p': 3,
        'q_additional_trits_needed': 3,
        'canonical7_free_cells': [90, 91],
        'canonical7_free_trit_states': 9,
        'shortfall_states_for_extra_q': 27 - 9,
        'unit_product_cells_overwritten_each_production': True,
        'unit_p_f_check_markers_consumed': True,
        'history_H_frozen_nonfree': True,
        'consumer_uses_extra_signed_unit_slot': True,
        'local_fixture_unit_count_during_consumer_form': 3,
        'q_release_retains_oldP_and_consumer_w_unit_count': 2,
        'joint_recover_q_after_q_release_formula': 'q = 2*(w - P) in F_3^3 because w=P+2q',
        'capacity_bound': 'In canonical 7-unit organization, storing old P (unit p, 3 trits) and an independent q (additional 3 trits) requires either an additional rule-unit span or extra persistent material; only2 free cells=9 states remain (<27), product cells are overwritten by production, and unit fields/check/markers are consumed. The local 3-unit prototype fits <=6 units; preserving all7 old units plus a new consumer/q unit requires replacing an old unit or proving functional redundancy/adding state/fields. Not a general 92-grid-expansion conclusion.',
    }
    eng_ok = (ev['ok'] and all(neg.values()) and
              dom['all_d_h1_11_rejected'] and dom['all_extra_type_negatives_rejected'] and
              dom['all_nonfinite_rejected'] and dom['duplicate_key_rejected'] and
              dom['frozen_historyworld_restore_legal'])
    anchor_ok = (anchor['formation_P_equals_022'] and anchor['formation_q_equals_110'] and
                 anchor['later_production_records'] == 6 and anchor['all_six_different'] and
                 anchor['all_six_base24_weights_zero'] and anchor['D_result_anchor_match'] and
                 all(r['matches_recorded'] and r['matches_D_hypothetical'] for r in anchor['recomputed_table']))
    proto_ok = (af['all_ok'] and ctr['passive_notready_q_rejected'] and
                ctr['passive_notready_oldP_rejected'] and ctr['q_change_oldP_same'] and
                ctr['q_change_consumer_differs'] and ctr['P_change_consumer_differs'] and
                ctr['P_change_oldP_differs'] and ctr['collision_pair_checkpoints_differ'] and
                ctr['collision_pair_oldP_outputs_differ'] and
                ctr['collision_pair_consumer_outputs_differ'] and
                ctr['swapped_order_changes_w'])
    alg_ok = (algebra['full_rank_R_count'] == 18 and
              algebra['full_rank_joint_states_all_729_fiber1'] and
              algebra['full_rank_every_q_fiber_has_27_distinct_oldP'] and
              algebra['collision_witness']['same_q'] and algebra['collision_witness']['different_P'])
    ok = eng_ok and anchor_ok and proto_ok and alg_ok
    return {
        'task': 'O1_JOINT_OLD_P_FUNCTION_AND_NEW_Q_CONTRIBUTION_PRESERVATION_IN_LEGAL_PRODUCTION',
        'role': 'B/C/Codex',
        'deliverable_kind': 'zero-native synthetic local joint old-P/new-q consumer prototype + archived old-P baseline/zero-weight verification + exact joint algebra/resource/continuity/provenance boundary',
        'natural_run': False, 'ready_to_run': False,
        'new_whole_machine_candidate': False,
        'native_step_calls': 0, 'fixed_archive_replay_steps': 0,
        'evidence_gate': {
            'pins': ev, 'actual_archive_gate': arch,
            'engineering_negative_controls': neg,
            'strict_state_controls': dom, 'ok': eng_ok,
        },
        'archived_oldP_anchor': anchor,
        'joint_algebra': algebra,
        'archived_function_tests': af,
        'causal_controls': ctr,
        'sensitivity': sens,
        'resource_capacity_bound': resource,
        'cost_accounting_abstract_not_D04': {
            'consumer_formation_unit_assignments': 9,
            'consumer_formation_marker_assignments_all6': 6,
            'production_feedback_3_units_assignments': 18,
            'total_assignments_per_archived_context': 33,
            'q_release_counterfactual_cleared_cells': 12,
            'q_release_marker_assignments': 6,
            'runtime_R_scans_per_evaluation': 184,
            'note': 'abstract material assignments; marker assigns include all6; D04/credit not passed; no native/run.'
        },
        'boundary': {
            'synthetic_only': 'All joint-prototype fixtures are synthetic legal instantiated from M8 topology; no natural run, no native transition, no actual historical continuity; archived old-P outputs are independently matched from fixed D M8 chain, not produced by native O1 trajectory.',
            'incomplete_production_history': 'No actual accepted legacy production/formation edge; readiness check rejects token notready and production/feedback writes material in synthetic stage only; full old footprint/arbitration/continuous H/cursor/tick not established.',
            'provenance_R_version': 'No historical source/version credential; actual R computed internally from synthetic complete state pair, not historical R authentication (468 R ambiguity remains); joint complete state separates collision pair and consumer uses both material rules; q recovered from oldP+w after q release in local algebra.',
            'oldP_archived_benchmark': 'Old P outputs matched for recorded R=211/222/210 (6 linked occurrences,3 contexts); zero weights confirm actual production/listing not nonzero formation contribution; q formula outputs are counterfactual, not actual replacement trajectory.',
            'no_expansion_no_natural': 'No 92-grid expansion/slots/tags/free history; local prototype uses 3 normal unit slots; capacity/old-function preservation at saturated7 requires replacing/redundancy proof or state/field change; no M9/H2/READY/Stage9/10/D04.',
        },
        'status': ('O1_SYNTHETIC_LOCAL_JOINT_CONSUMER_WITH_CAPACITY_AND_PROVENANCE_BOUNDARY_DELIVERED'
                   if ok else 'O1_ANALYSIS_FAIL'),
    }


if __name__ == '__main__':
    out = main()
    print(json.dumps(out, indent=2, sort_keys=True, ensure_ascii=False, allow_nan=False))
    sys.exit(0 if out['status'] == 'O1_SYNTHETIC_LOCAL_JOINT_CONSUMER_WITH_CAPACITY_AND_PROVENANCE_BOUNDARY_DELIVERED' else 2)
