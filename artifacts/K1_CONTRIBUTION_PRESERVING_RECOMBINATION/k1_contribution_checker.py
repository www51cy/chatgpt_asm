#!/usr/bin/env python3
"""K1 contribution-preserving recombination reachability/consumer checker.

Fixed-evidence, zero-new-step analysis of the D-J1-03 nonzero-weight
cancellation conditions R=(2,0,0)/(1,0,0), M8 exact conditional algebra,
archived runtime-operand observations, and a strict conditional refutation
for a P-only downstream consumer.  No machine step is called; no natural run,
no candidate machine, no READY_TO_RUN.
"""
from __future__ import annotations
import copy, gzip, hashlib, itertools, json, sys, tempfile
from pathlib import Path

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[2]
SCI = ROOT / 'science/Q-GAP13-5_UH2_CONTINUOUS'
U1R_SRC = ROOT / 'bases/U1-R/src'
M8_DIR = ROOT / 'artifacts/M8_MINIMAL_UNIT_WHOLE_COMPOSITION'
if str(U1R_SRC) not in sys.path:
    sys.path.insert(0, str(U1R_SRC))
if str(M8_DIR) not in sys.path:
    sys.path.insert(0, str(M8_DIR))
from u1r import state as st
import m8_candidate as m8

ARCHIVE = ROOT / 'artifacts/U1_R_G1/world.jsonl.gz'
ARCHIVE_GZ = '4b938e583df5334783964badc241ccb0b234dada79842f7012c4936964fab04c'
ARCHIVE_LOG = '519b0ad2ba027f3aaaaa5a7f233427808ce6cf781aeae931a89763293747fa80'
M8_SOURCE = 'artifacts/M8_MINIMAL_UNIT_WHOLE_COMPOSITION/m8_candidate.py'
M8_SOURCE_SHA = '7fe42daf6385034915a2b37033641b5f487115edcd0f8c4078ace8e9e6445282'
M8_SOURCE_BLOB = '65b4558367ee412b437b9eff155e55bcaafaf2e1'
M8_STAGES = (
    ('M1', 'D_M1_FFFM_INDEPENDENT_AUDIT.md', 'd_m1_independent_result.json'),
    ('M2', 'D_M2_IFM_STRUCTURAL_INDEPENDENT_AUDIT.md', 'd_m2_independent_result.json.gz'),
    ('M3', 'D_M3_UNIFIED_ACTIVE_INDEPENDENT_AUDIT.md', 'd_m3_independent_result.json.gz'),
    ('M4', 'D_M4_JOINT_PRODUCTION_INDEPENDENT_AUDIT.md', 'd_m4_independent_result.json.gz'),
    ('M5', 'D_M5_ACCEPTED_WRITE_VERSIONED_INDEPENDENT_AUDIT.md', 'd_m5_independent_result.json.gz'),
    ('M6', 'D_M6_ENDOGENOUS_ENTRY_UNIFIED_INDEPENDENT_AUDIT.md', 'd_m6_independent_result.json.gz'),
    ('M7', 'D_M7_COMMON_STATE_BLANK_ORIGIN_INDEPENDENT_AUDIT.md', 'd_m7_independent_result.json.gz'),
    ('M8', 'D_M8_MATERIAL_LIFECYCLE_INDEPENDENT_AUDIT.md', 'd_m8_independent_result.json.gz'),
)
PINS = {
    SCI / 'D_M1_FFFM_INDEPENDENT_AUDIT.md':
        'e44b87bdcb62ca44bd8c17b42ec60383814f86c5b024e2eb24580ac3e83c9129',
    SCI / 'd_m1_independent_result.json':
        '006073dde38cf3b47478b04f62692008a5138aa353549a607559c4b9eb28bb4c',
    SCI / 'D_M2_IFM_STRUCTURAL_INDEPENDENT_AUDIT.md':
        '576fa1d33711a1623b5f00b46167a42b8f9eacb4493acc259f460ff73fd8fb96',
    SCI / 'd_m2_independent_result.json.gz':
        'dead47f1293145ea165d437e7ce0da4d378b2704f8e1e1a4f0a10ac71ab838ed',
    SCI / 'D_M3_UNIFIED_ACTIVE_INDEPENDENT_AUDIT.md':
        '7622fb1c12dc1b311833ec9746aa5244dce29f6332ee3fb09169348a26b2e3b0',
    SCI / 'd_m3_independent_result.json.gz':
        '00bee97e8a05216b477e586156ef49edbc95a3a57a27266252ae1323d63217a9',
    SCI / 'D_M4_JOINT_PRODUCTION_INDEPENDENT_AUDIT.md':
        'b0cb9091df91d4f41b7f78662210d8ad0b9394f72ff4e937fa5a031d79fc7fd7',
    SCI / 'd_m4_independent_result.json.gz':
        'edb38b8906bcb55fb4cd9a567d736517169a317d9f84b57637c5124b04d3f91f',
    SCI / 'D_M5_ACCEPTED_WRITE_VERSIONED_INDEPENDENT_AUDIT.md':
        '198a4e211e065762fdefe776e2797c79ff4ddcf8d33e4df5b36de3890cf51409',
    SCI / 'd_m5_independent_result.json.gz':
        '3460f1134dff00003cec79dbf7979f6f415cd2aab6d2f01995043d0a54ad5f0e',
    SCI / 'D_M6_ENDOGENOUS_ENTRY_UNIFIED_INDEPENDENT_AUDIT.md':
        '63cf61b381b1c9bf627934e432906867b247edf2072e6b3064392b35359f1993',
    SCI / 'd_m6_independent_result.json.gz':
        '97a6f1849b6aca2dc5ec5ac5cdb3e99efc42eddb1d7f40058044cbf4b2116d09',
    SCI / 'D_M7_COMMON_STATE_BLANK_ORIGIN_INDEPENDENT_AUDIT.md':
        '757a82422f87a2542532d5ea1493247fe1dd1590aefab9a5ba18a5da215bb17d',
    SCI / 'd_m7_independent_result.json.gz':
        'b65a9a03cc0026f85ce9abece0deb4d3ea27a77b748f9b196ff6491a96461163',
    SCI / 'D_M8_MATERIAL_LIFECYCLE_INDEPENDENT_AUDIT.md':
        'c8d60495c0d0321623e443746cba748845dcec47c2514dfe1c2856bee9420abe',
    SCI / 'd_m8_independent_result.json.gz':
        'ad6584ac2938c1ffdaa2b53129476f5fdf2551649cb8b4267bf3983b98557258',
    SCI / 'D_F1_UNIFIED_PHYSICS_FOUNDATION_INDEPENDENT_AUDIT.md':
        'e1e69ac0b69234f24dbae3e29d9e047e0cb3c5db1360b36ba0d62b6ad45759ee',
    SCI / 'd_f1_independent_result.json.gz':
        '81a63901047bde76d1aa468e10587ed214e0959c983efcd2cfb6142639742672',
    SCI / 'D_F2_INHERITANCE_EQUIVALENCE_FOUNDATION_INDEPENDENT_AUDIT.md':
        'c0b986f3f7e28034d7e9f9628e5acde1980f8867f355aa715ff01f34f496a336',
    SCI / 'd_f2_independent_result.json.gz':
        'f322149155281de1ab22587578c19fbe346562018c38d5a81db748babc21038d',
    SCI / 'D_G1_CROSS_STRUCTURE_CLOSED_SIMULATION_INDEPENDENT_AUDIT.md':
        '2bc8c8337276c0d8c1f773d2cff2a5d8611a80f18d112d2669bff247680a1ddd',
    SCI / 'd_g1_independent_result.json':
        '78246c4616eb56bc0061ac05803151d100af1054344d6cb9a0b23446748d00ab',
    SCI / 'D_H1_MINIMAL_UNIT_STRUCTURAL_REFUTATION_INDEPENDENT_AUDIT.md':
        '41e7d68e622fb9e51be91d29cda6c96532b5887c3ab18f44ee82181de4d8e896',
    SCI / 'd_h1_independent_result.json':
        'fa94bdecc5c3cb5d459264326382c57061fde4195b610692f6e92ffb1100c00f',
    SCI / 'D_J1_SPECIFIC_RELATION_REACHABILITY_INDEPENDENT_AUDIT.md':
        '21a8f7f413cc0df9f542bf97874047e8bfee2bdf6ffde7c9810b4fecf1c28fca',
    SCI / 'verify_j1_independent.py':
        '128725b0d61288041b0ad6ae2f4da75f58c82e0b3b4fe92ef1cfeacf4e16e613',
    SCI / 'd_j1_independent_result.json':
        '84696d589e66fd7a691c15178102fc3fd6b894f7c1fa0a34b57d585e04d28a58',
    SCI / 'D_J1_SHA256SUMS':
        'f5114060ed066ef6a6fb5acf152ba20e2082d03a78211f14d2ce79f57e3f7d5f',
    ROOT / M8_SOURCE: M8_SOURCE_SHA,
}


def canon(x):
    return json.dumps(x, sort_keys=True, separators=(',', ':'), ensure_ascii=False)


def sha_bytes(b):
    return hashlib.sha256(b).hexdigest()


def git_blob_sha(b):
    return hashlib.sha1(b'blob ' + str(len(b)).encode() + b'\0' + b).hexdigest()


class StrictJSONError(ValueError):
    pass


def _reject_constant(x):
    raise StrictJSONError('non-finite JSON constant: ' + str(x))


def strict_json_loads(s):
    def hook(pairs):
        d = {}
        for k, v in pairs:
            if k in d:
                raise StrictJSONError('duplicate key: ' + str(k))
            d[k] = v
        return d
    return json.loads(s, object_pairs_hook=hook, parse_constant=_reject_constant)


def load_strict_json(path):
    raw = Path(path).read_bytes()
    if Path(path).suffix == '.gz':
        raw = gzip.decompress(raw)
    return strict_json_loads(raw.decode('utf-8'))


def freeze_deep(x):
    if isinstance(x, dict):
        return {k: freeze_deep(v) for k, v in x.items()}
    if isinstance(x, (list, tuple)):
        return tuple(freeze_deep(v) for v in x)
    return x


def strict_restore_image_text(text):
    obj = strict_json_loads(text)
    frozen = freeze_deep(obj)
    return st.HistoryWorld.restore(st._checkpoint(frozen))


def check_archive(path=None):
    """Structured archive gate: missing/empty/unrelated are structured FAIL."""
    p = Path(path) if path is not None else ARCHIVE
    out = {'path': str(p), 'present': False, 'ok': False}
    try:
        if not p.is_file():
            out['error'] = 'archive_missing'
            return out
        out['present'] = True
        raw = p.read_bytes()
        out['bytes'] = len(raw)
        if len(raw) == 0:
            out['error'] = 'archive_empty'
            return out
        out['gzip_sha_ok'] = sha_bytes(raw) == ARCHIVE_GZ
        if not out['gzip_sha_ok']:
            out['error'] = 'archive_gzip_sha_mismatch'
            return out
        logical = gzip.decompress(raw)
        out['logical_sha_ok'] = sha_bytes(logical) == ARCHIVE_LOG
        if not out['logical_sha_ok']:
            out['error'] = 'archive_logical_sha_mismatch'
            return out
        rows = [strict_json_loads(l) for l in logical.decode('utf-8').splitlines()]
        keys = {(r['tick'], r['before'], r['after']) for r in rows}
        out['rows'] = len(rows)
        out['unique_keys'] = len(keys)
        out['ok'] = len(rows) == 320 and len(keys) == 320
        if not out['ok']:
            out['error'] = 'archive_count_or_unique_keys'
        return out
    except Exception as e:  # structured failure, never an uncaught archive error
        out['error'] = type(e).__name__ + ': ' + str(e)
        out['ok'] = False
        return out


def evidence_root_check(root):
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
        ok = bool(exists and size > 0 and sha == pin)
        files[rel] = {'exists_nonempty': bool(exists and size > 0),
                      'sha_ok': sha == pin, 'ok': ok}
    return {'ok': all(v['ok'] for v in files.values()),
            'file_count': len(files), 'files': files}


def m1_m8_bindings(evidence):
    stages = []
    for stage, audit_name, result_name in M8_STAGES:
        audit_rel = str((SCI / audit_name).relative_to(ROOT))
        result_rel = str((SCI / result_name).relative_to(ROOT))
        a = evidence['files'][audit_rel]
        r = evidence['files'][result_rel]
        stages.append({'stage': stage, 'audit': audit_rel, 'result': result_rel,
                       'audit_ok': a['ok'], 'result_ok': r['ok'],
                       'ok': bool(a['ok'] and r['ok'])})
    return {'ok': all(s['ok'] for s in stages), 'stages': stages,
            'binding': 'each M1-M8 stage requires nonempty real audit and result file with exact SHA256'}


def strict_domain_controls(base_img):
    valid_text = canon(base_img)
    try:
        valid_state = strict_restore_image_text(valid_text)
        valid_ok = valid_state is not None
    except Exception:
        valid_ok = False

    def run_mut(name, fn):
        img = copy.deepcopy(base_img)
        try:
            fn(img)
            strict_restore_image_text(canon(img))
            return {'case': name, 'rejected': False}
        except Exception as e:
            return {'case': name, 'rejected': True, 'error': type(e).__name__}

    def row_by_status(img, pred):
        for row in img['base']['rows']:
            if pred(row):
                return row
        return img['base']['rows'][0]

    cases = []
    cases.append(run_mut('negative_token', lambda im: im['base']['tape'].__setitem__(0, -1)))
    cases.append(run_mut('surrogate_token', lambda im: im['base']['tape'].__setitem__(0, 0xD800)))
    cases.append(run_mut('out_of_range_token', lambda im: im['base']['tape'].__setitem__(0, 0x110001)))
    cases.append(run_mut('cursor_gt_eof', lambda im: im['base'].__setitem__('cursor', len(im['base']['tape']) + 1)))
    cases.append(run_mut('credit_gt_GRANT', lambda im: im['base'].__setitem__('credit', st.GRANT + 1)))
    cases.append(run_mut('tick_overflow', lambda im: im['base'].__setitem__('tick', 2 ** 64)))
    cases.append(run_mut('illegal_S', lambda im: im['base']['rows'][0].__setitem__(st.S, 4)))
    cases.append(run_mut('negative_BORN', lambda im: im['base']['rows'][0].__setitem__(st.BORN, -1)))

    def live_hole(im):
        row = row_by_status(im, lambda r: r[st.S] in (2, 3))
        row[st.M] = 3
    cases.append(run_mut('live_HOLE', live_hole))
    cases.append(run_mut('epoch_overflow', lambda im: im['base']['rows'][0].__setitem__(st.E, st.MAX_EPOCH + 1)))

    def free_nonhole(im):
        for row in im['base']['rows']:
            if row[st.S] == 0:
                row[st.M] = 0
                return
        raise ValueError('no free row')
    cases.append(run_mut('free_nonhole', free_nonhole))
    extra = []
    extra.append(run_mut('tick_bool', lambda im: im['base'].__setitem__('tick', True)))
    extra.append(run_mut('credit_float', lambda im: im['base'].__setitem__('credit', 5.0)))
    extra.append(run_mut('token_float', lambda im: im['base']['tape'].__setitem__(0, 1.0)))
    extra.append(run_mut('profile_list', lambda im: im['base'].__setitem__('profile', ['compat'])))
    extra.append(run_mut('row_bool', lambda im: im['base']['rows'][0].__setitem__(st.S, True)))

    nonfinite = {}
    for name, token in [('NaN', 'NaN'), ('Infinity', 'Infinity'), ('-Infinity', '-Infinity')]:
        txt = valid_text.replace('"credit":' + str(base_img['base']['credit']),
                                 '"credit":' + token, 1)
        try:
            strict_restore_image_text(txt)
            nonfinite[name] = False
        except Exception:
            nonfinite[name] = True
    dup_text = valid_text.replace(
        '"profile":' + json.dumps(base_img['base']['profile']),
        '"profile":' + json.dumps(base_img['base']['profile']) +
        ',"profile":' + json.dumps(base_img['base']['profile']), 1)
    try:
        strict_restore_image_text(dup_text)
        dup_rejected = False
    except Exception:
        dup_rejected = True
    img = copy.deepcopy(base_img)
    frozen = freeze_deep(img)
    img['base']['rows'][0][st.S] = 9
    frozen_isolated = frozen['base']['rows'][0][st.S] != 9
    restored_frozen_ok = False
    try:
        rs = st.HistoryWorld.restore(st._checkpoint(frozen))
        restored_frozen_ok = type(rs).__name__ == 'HistoryWorld' and type(rs.base.rows) is tuple
    except Exception:
        restored_frozen_ok = False
    return {
        'valid_base_restored': valid_ok,
        'd_h1_11_state_negatives': cases,
        'all_d_h1_11_rejected': valid_ok and all(c['rejected'] for c in cases),
        'extra_type_negatives': extra,
        'all_extra_type_negatives_rejected': all(c['rejected'] for c in extra),
        'nonfinite_rejected': nonfinite,
        'all_nonfinite_rejected': all(nonfinite.values()),
        'duplicate_key_rejected': dup_rejected,
        'deep_freeze_isolated': frozen_isolated,
        'frozen_historyworld_restore_legal': restored_frozen_ok,
    }


# ---- F_3 algebra (pure, copied from pinned M8 source formulas) ----
def mv(A, v):
    return tuple(sum(A[i][j] * v[j] for j in range(3)) % 3 for i in range(3))


def add3(u, v):
    return tuple((u[i] + v[i]) % 3 for i in range(3))


def A_R(R):
    r0, r1, r2 = R
    return ((r0, r1, r2), (r2, r0, r1), (r1, r2, r0))


def D_R(R):
    r0, r1, r2 = R
    return ((r0 + 1) % 3, (r1 + 2) % 3, (r2 + 1) % 3)


def C_R(R):
    r0, r1, r2 = R
    return ((r0 + 1) % 3, (2 * r1 + 2) % 3, (r2 + 1) % 3)


def rank_f3(M):
    M = [list(r) for r in M]
    r = 0
    for c in range(3):
        piv = next((i for i in range(r, 3) if M[i][c] % 3), None)
        if piv is None:
            continue
        M[r], M[piv] = M[piv], M[r]
        inv = 1 if M[r][c] % 3 == 1 else 2
        M[r] = [(x * inv) % 3 for x in M[r]]
        for i in range(3):
            if i != r and M[i][c] % 3:
                f = M[i][c] % 3
                M[i] = [(M[i][j] - f * M[r][j]) % 3 for j in range(3)]
        r += 1
    return r


def plus_identity(M, scale=1):
    return tuple(tuple((scale * M[i][j] + (1 if i == j else 0)) % 3 for j in range(3))
                 for i in range(3))


def m8_actual_x_y_p(R, a, b):
    A = A_R(R)
    d = D_R(R)
    x = add3(mv(A, a), d)
    y = add3(mv(A, b), d)
    c = C_R(R)
    P = tuple((x[j] + 2 * y[j] + a[j] + b[j] + c[j]) % 3 for j in range(3))
    return x, y, P


def all_vectors():
    return list(itertools.product(range(3), repeat=3))


def algebra_analysis():
    V = all_vectors()
    all_R = list(itertools.product(range(3), repeat=3))
    groups = {}
    cancel_cases = {}
    coeff_kernel = {}
    total_pairs = 0
    for R in all_R:
        A = A_R(R)
        d = D_R(R)
        c = C_R(R)
        rankA = rank_f3(A)
        rank_ap = rank_f3(plus_identity(A, 1))
        rank_2ap = rank_f3(plus_identity(A, 2))
        products = set()
        by_p = {}
        for a in V:
            x = add3(mv(A, a), d)
            for b in V:
                y = add3(mv(A, b), d)
                total_pairs += 1
                products.add((x, y))
                P = tuple((x[j] + 2 * y[j] + a[j] + b[j] + c[j]) % 3 for j in range(3))
                by_p.setdefault(P, set()).add((x, y))
        stats = (rankA, len(products), len(by_p),
                 min(len(v) for v in by_p.values()),
                 max(len(v) for v in by_p.values()))
        key = 'R%s' % (R,)
        groups[key] = {'R': list(R), 'rank_A_R': rankA,
                       'rank_A_plus_I': rank_ap, 'rank_2A_plus_I': rank_2ap,
                       'distinct_product_pairs': len(products),
                       'formed_P_states': len(by_p),
                       'min_distinct_pairs_per_P': stats[3],
                       'max_distinct_pairs_per_P': stats[4]}
        if R == (2, 0, 0):
            bfix = (1, 1, 1)
            Ps, xs, ys = set(), set(), set()
            for a in V:
                x, y, P = m8_actual_x_y_p(R, a, bfix)
                Ps.add(P); xs.add(x); ys.add(y)
            cancel_cases['R=(2,0,0)'] = {
                'fixed_other_source_coeffs': list(bfix),
                'varied_source_index': 0,
                'distinct_varied_source_products': len(xs),
                'distinct_P_formed': len(Ps),
                'formed_P_value': list(next(iter(Ps))) if len(Ps) == 1 else None,
                'fixed_other_product_count': len(ys),
            }
        if R == (1, 0, 0):
            afix = (1, 1, 1)
            Ps, xs, ys = set(), set(), set()
            for b in V:
                x, y, P = m8_actual_x_y_p(R, afix, b)
                Ps.add(P); xs.add(x); ys.add(y)
            cancel_cases['R=(1,0,0)'] = {
                'fixed_other_source_coeffs': list(afix),
                'varied_source_index': 1,
                'distinct_varied_source_products': len(ys),
                'distinct_P_formed': len(Ps),
                'formed_P_value': list(next(iter(Ps))) if len(Ps) == 1 else None,
                'fixed_other_product_count': len(xs),
            }
        coeff_kernel[key] = {'R': list(R), 'rank_A_plus_I': rank_ap,
                             'rank_2A_plus_I': rank_2ap,
                             'kernel_dim_source0_P_map': 3 - rank_ap,
                             'kernel_dim_source1_P_map': 3 - rank_2ap}
    summary_counter = {}
    for v in groups.values():
        k = (v['rank_A_R'], v['distinct_product_pairs'], v['formed_P_states'],
             v['min_distinct_pairs_per_P'], v['max_distinct_pairs_per_P'])
        summary_counter[k] = summary_counter.get(k, 0) + 1
    expected = {(0, 1, 27, 1, 1): 1, (1, 9, 27, 3, 3): 2,
                (2, 81, 27, 9, 9): 6, (3, 729, 27, 27, 27): 18}
    kernel_counts0 = {}
    kernel_counts1 = {}
    complete0 = []
    complete1 = []
    for v in coeff_kernel.values():
        k0 = v['kernel_dim_source0_P_map']
        k1 = v['kernel_dim_source1_P_map']
        kernel_counts0[k0] = kernel_counts0.get(k0, 0) + 1
        kernel_counts1[k1] = kernel_counts1.get(k1, 0) + 1
        if v['rank_A_plus_I'] == 0:
            complete0.append(v['R'])
        if v['rank_2A_plus_I'] == 0:
            complete1.append(v['R'])

    # Product-only sensitivity with fixed coefficients/R: P = x + 2y + const.
    base_R = (0, 0, 0)
    a0 = (1, 1, 1)
    b0 = (1, 1, 1)
    c0 = C_R(base_R)
    const = tuple((a0[j] + b0[j] + c0[j]) % 3 for j in range(3))
    V = all_vectors()
    interventions = 0
    changed = 0
    fibers = {}
    outputs = set()
    recover_y = 0
    for x in V:
        for y in V:
            P = tuple((x[j] + 2 * y[j] + const[j]) % 3 for j in range(3))
            outputs.add(P)
            fibers.setdefault(P, set()).add((x, y))
            y_rec = tuple((2 * (P[j] - x[j] - const[j])) % 3 for j in range(3))
            if y_rec == y:
                recover_y += 1
            for xi in range(3):
                for delta in (1, 2):
                    xn = list(x); xn[xi] = (xn[xi] + delta) % 3
                    Pn = tuple((xn[j] + 2 * y[j] + const[j]) % 3 for j in range(3))
                    interventions += 1
                    changed += int(Pn != P)
            for yi in range(3):
                for delta in (1, 2):
                    yn = list(y); yn[yi] = (yn[yi] + delta) % 3
                    Pn = tuple((x[j] + 2 * yn[j] + const[j]) % 3 for j in range(3))
                    interventions += 1
                    changed += int(Pn != P)
    product_only = {
        'fixed_R': list(base_R), 'fixed_source_coeffs': [list(a0), list(b0)],
        'interventions': interventions, 'changed': changed,
        'outputs': len(outputs),
        'fiber_sizes': sorted({len(s) for s in fibers.values()}),
        'recover_y_given_P_and_x': recover_y,
        'scope': 'product-only override map with fixed source coefficients/R; not full actual coefficient-conditioned formation',
    }

    # Actual coefficient-conditioned observability at the two cancellation R.
    obs = {}
    for R in ((2, 0, 0), (1, 0, 0)):
        maps = {'P': set(), 'P_x': set(), 'P_y': set(), 'P_x_y': set()}
        for a in V:
            for b in V:
                x, y, P = m8_actual_x_y_p(R, a, b)
                maps['P'].add(P)
                maps['P_x'].add((P, x))
                maps['P_y'].add((P, y))
                maps['P_x_y'].add((P, x, y))
        obs['R%s' % (R,)] = {
            'distinct_P': len(maps['P']),
            'distinct_P_x': len(maps['P_x']),
            'distinct_P_y': len(maps['P_y']),
            'distinct_P_x_y': len(maps['P_x_y']),
            'total_coefficient_pairs': 729,
        }

    return {
        'evaluated_R_times_coefficient_pairs': total_pairs,
        'groups_rank_A_product_pairs_Pstates_minmax': [
            {'rank_A_R': k[0], 'R_count': n, 'distinct_product_pairs': k[1],
             'formed_P_states': k[2], 'min_distinct_pairs_per_P': k[3],
             'max_distinct_pairs_per_P': k[4]}
            for k, n in sorted(summary_counter.items())
        ],
        'groups_match_D_J1_expected': summary_counter == expected,
        'cancellation_cases': cancel_cases,
        'coefficient_kernel_summary': {
            'source0_A_plus_I_rank_counts': {
                str(r): sum(1 for v in coeff_kernel.values() if v['rank_A_plus_I'] == r)
                for r in range(4)},
            'source1_2A_plus_I_rank_counts': {
                str(r): sum(1 for v in coeff_kernel.values() if v['rank_2A_plus_I'] == r)
                for r in range(4)},
            'source0_complete_cancellation_R': complete0,
            'source1_complete_cancellation_R': complete1,
            'source0_kernel_dim_counts': {str(k): v for k, v in sorted(kernel_counts0.items())},
            'source1_kernel_dim_counts': {str(k): v for k, v in sorted(kernel_counts1.items())},
            'note': 'P dependence on source coefficients is linear maps A_R+I (source0) and 2A_R+I (source1); complete zero maps only R=(2,0,0)/(1,0,0), other singular R give partial coefficient kernels.',
        },
        'product_only_sensitivity': product_only,
        'actual_consumer_observability': obs,
        'per_R_ranks': list(coeff_kernel.values()),
    }


def m8_chain_evidence():
    d8 = load_strict_json(SCI / 'd_m8_independent_result.json.gz')
    chain = d8['nine_step_chain']
    Rs = {}
    formation_events = []

    def walk(x, path=''):
        if isinstance(x, dict):
            ro = x.get('runtime_operand')
            if isinstance(ro, list) and len(ro) == 3:
                key = tuple(ro)
                Rs[key] = Rs.get(key, 0) + 1
            kind = x.get('kind')
            if kind in ('M8_FORM', 'M8_FORM_REPLACE'):
                srcs = x.get('reads_effective_products')
                if not isinstance(srcs, list):
                    srcs = []
                formation_events.append({
                    'path': path, 'kind': kind, 'source_count': len(srcs),
                    'new_p': x.get('new_p'), 'mode': x.get('mode'),
                })
            for k, v in x.items():
                walk(v, path + '/' + str(k))
        elif isinstance(x, list):
            for i, v in enumerate(x):
                walk(v, path + '/' + str(i))
    walk(chain, '/nine_step_chain')
    dual = [e for e in formation_events if e['source_count'] == 2]
    return {
        'chain_steps': len(chain),
        'runtime_operand_counts': {str(list(k)): v for k, v in sorted(Rs.items())},
        'runtime_operands': sorted([list(k) for k in Rs]),
        'formation_event_count': len(formation_events),
        'dual_source_formation_events': dual,
        'dual_source_count': len(dual),
        'cancellation_R_in_chain_runtime_operands': any(
            k in ((2, 0, 0), (1, 0, 0)) for k in Rs),
    }


def archive_reachability(path=None):
    base = check_archive(path)
    out = {'ok': False, 'archive_gate': base}
    if not base.get('ok'):
        out['error'] = base.get('error', 'archive_gate_failed')
        return out
    try:
        rows = [strict_json_loads(l) for l in
                gzip.decompress(Path(path or ARCHIVE).read_bytes()).decode('utf-8').splitlines()]
        counts = {}
        hits = {(2, 0, 0): [], (1, 0, 0): []}
        units_states = []
        scope_ok_count = 0
        scope_ok_with_units = 0
        for idx, r in enumerate(rows):
            tok = r['token']
            hist = r['history']
            img = r['image']
            hrow = hist[1][st.M:st.BORN]
            mrow = img['base']['rows'][1][st.M:st.BORN]
            if type(tok) is not int:
                raise StrictJSONError('archive token type')
            R = (tok % 3,
                 (sum(int(v) for v in hrow if v in (0, 1, 2)) +
                  sum(int(v) for v in mrow if v in (0, 1, 2))) % 3,
                 int(img['base']['tick']) % 3)
            counts[R] = counts.get(R, 0) + 1
            S_after = int(img['base']['rows'][1][st.S])
            scope_ok = S_after in (1, 2)
            scope_ok_count += int(scope_ok)
            units = m8.recognize_units(tuple(int(v) for v in mrow))
            if units:
                units_states.append({
                    'record_index': idx, 'tick': r['tick'], 'R': list(R),
                    'S_after': S_after, 'scope_ok': scope_ok,
                    'units_count': len(units),
                    'token_ready': [bool(u['token_ready']) for u in units],
                })
            if scope_ok and units:
                scope_ok_with_units += 1
            if R in hits:
                hits[R].append({
                    'record_index': idx, 'tick': r['tick'], 'S_after': S_after,
                    'scope_ok': scope_ok, 'units_count': len(units),
                    'token_ready': [bool(u['token_ready']) for u in units],
                })
        all27 = set(itertools.product(range(3), repeat=3))
        missing = sorted([list(x) for x in all27 - set(counts)])
        out = {
            'ok': True,
            'archive_gate': base,
            'records': len(rows),
            'distinct_R_count': len(counts),
            'distinct_R': sorted([list(k) for k in counts]),
            'missing_R': missing,
            'R_counts': {str(list(k)): v for k, v in sorted(counts.items())},
            'cancellation_hits': {
                'R=(2,0,0)': hits[(2, 0, 0)],
                'R=(1,0,0)': hits[(1, 0, 0)],
            },
            'cancellation_counts': {
                'R=(2,0,0)': len(hits[(2, 0, 0)]),
                'R=(1,0,0)': len(hits[(1, 0, 0)]),
            },
            'scope_ok_count': scope_ok_count,
            'states_with_recognized_units': units_states,
            'states_with_recognized_units_count': len(units_states),
            'scope_ok_and_units_count': scope_ok_with_units,
            'note': 'R evaluated by M8 runtime_operand formula on archived legacy transitions using archived history and after-material; not an M8 trigger/formation event log.',
        }
        return out
    except Exception as e:
        out['ok'] = False
        out['error'] = type(e).__name__ + ': ' + str(e)
        return out


def d_crosscheck(algebra, reach, chain):
    d = load_strict_json(SCI / 'd_j1_independent_result.json')
    d_h1 = load_strict_json(SCI / 'd_h1_independent_result.json')
    d_sum = {(x['R_count'], x['product_pairs'], x['max_product_pairs_per_P']): x
             for x in d['conditional_summary']}
    our_groups = {}
    for g in algebra['groups_rank_A_product_pairs_Pstates_minmax']:
        our_groups[(g['R_count'], g['distinct_product_pairs'],
                    g['max_distinct_pairs_per_P'])] = g
    summary_match = set(d_sum) == set(our_groups) and all(
        d_sum[k]['formed_coeff_states'] == 27 and
        our_groups[k]['min_distinct_pairs_per_P'] == our_groups[k]['max_distinct_pairs_per_P'] == k[2]
        for k in d_sum)
    d_cancel = {tuple(x['R']): x for x in d['actual_formation_cancellation']}
    cancel_match = (
        d_cancel[(2, 0, 0)]['distinct_formed_coeffs'] == 1 and
        d_cancel[(2, 0, 0)]['distinct_source_products'] == 27 and
        d_cancel[(2, 0, 0)]['formed_coeff'] ==
            algebra['cancellation_cases']['R=(2,0,0)']['formed_P_value'] and
        d_cancel[(1, 0, 0)]['distinct_formed_coeffs'] == 1 and
        d_cancel[(1, 0, 0)]['distinct_source_products'] == 27 and
        d_cancel[(1, 0, 0)]['formed_coeff'] ==
            algebra['cancellation_cases']['R=(1,0,0)']['formed_P_value'])
    wp = d['weighted_product_only']
    prod = algebra['product_only_sensitivity']
    product_match = (
        wp['changed'] == prod['changed'] == 8748 and
        wp['interventions'] == prod['interventions'] == 8748 and
        wp['outputs'] == prod['outputs'] == 27 and
        wp['fiber_sizes'] == prod['fiber_sizes'] == [27] and
        wp['recover_y_given_P_and_x'] == prod['recover_y_given_P_and_x'] == 729)
    d_dual = d['archived_two_source_formation_events']
    dual_ok = (len(d_dual) == 1 and chain['dual_source_count'] == 1 and
               d_dual[0]['producers'] == 2 and
               d_dual[0]['new_p'] == chain['dual_source_formation_events'][0]['new_p'] and
               d_dual[0]['runtime_operands'] == [[2, 2, 0]] and
               not chain['cancellation_R_in_chain_runtime_operands'])
    source = (ROOT / M8_SOURCE).read_bytes()
    source_ok = (sha_bytes(source) == M8_SOURCE_SHA and
                 git_blob_sha(source) == M8_SOURCE_BLOB == d['actual_M8_source_blob'])
    h1 = d_h1.get('actual_schema_keys')
    return {
        'd_j1_conditional_summary_match': summary_match,
        'd_j1_actual_formation_cancellation_match': cancel_match,
        'd_j1_weighted_product_only_match': product_match,
        'd_j1_archived_dual_source_event_match': dual_ok,
        'd_j1_fixed_R_coefficient_pairs_evaluated_19683':
            d.get('fixed_R_coefficient_pairs_evaluated') == 19683,
        'd_j1_native_step_calls_zero': d.get('native_step_calls') == 0,
        'm8_source_blob_and_sha_match': source_ok,
        'd_h1_exact_schema_keys_4347_not_function_identity': h1 == 4347,
        'd_j1_archived_two_source_events': d_dual,
    }


def consumer_refutation(algebra):
    cc = algebra['cancellation_cases']
    obs = algebra['actual_consumer_observability']
    theorem = {
        'id': 'K1-P-ONLY-CONSUMER',
        'domain': {
            'R': [[2, 0, 0], [1, 0, 0]],
            'source_coefficients': 'a,b in F_3^3 (27 each)',
            'formation': 'actual M8 formula P=(A_R+I)a+(2A_R+I)b+c(R), x=A_R a+d(R), y=A_R b+d(R)',
            'consumer_restriction': 'deterministic downstream transition whose only input depending on the two-source formation is formed word P (fixed context outside formation)',
        },
        'hypothesis_verified': {
            'R=(2,0,0)_fixed_b_varied_a': cc['R=(2,0,0)'],
            'R=(1,0,0)_fixed_a_varied_b': cc['R=(1,0,0)'],
            'note': 'P is constant while the varied source product takes 27 values.',
        },
        'conclusion': 'At R=(2,0,0) a P-only consumer has zero causal dependence on source-0 coefficient/product across all 27 fixed-b variations; at R=(1,0,0) zero causal dependence on source-1 coefficient/product across all 27 fixed-a variations. P-only consumption silently annihilates that declared source contribution.',
        'kernel_form': 'source-0 coefficient map A_R+I; source-1 coefficient map 2A_R+I; complete zero maps only at R=(2,0,0)/(1,0,0), with additional partial singular kernels at 8 R per source',
        'actual_consumer_observability': obs,
        'side_information_boundary': (
            'In the pure product-only map with fixed coefficients, (P,x) recovers y for 729/729 pairs. '
            'In actual coefficient-conditioned formation, (P,x) is injective on 729 coefficient pairs at R=(2,0,0) '
            'but has only 27 distinct values at R=(1,0,0) (27-to-1), whereas (P,y) is injective at R=(1,0,0) '
            'and 27-to-1 at R=(2,0,0). No fixed single extra product works for both cancellation R; (P,x,y) is injective at both. '
            'This is formal observability only: no retained readable material, legal consumer relation, storage, access or cost is installed or assumed free.'),
        'required_changes_any_one_or_more': [
            'C1: a legal downstream consumer relation reads a real retained observable depending on the canceled source (for the complete cases source-0 product x at R=(2,0,0), source-1 product y at R=(1,0,0), or both products/versioned source material), with explicit access/storage/cost and traceability, and actually uses it in downstream production/function.',
            'C2: change the combination relation/carrier semantics so no source-dependent variation lies in the cancellation kernels for legal two-source R, and prove contribution preservation on the new specified domain (not a weight tweak alone).',
            'C3: restrict legal two-source formation to R with no kernel and prove actual unreachability of cancellation R in legal production; archived runtime R values alone do not prove this.',
            'C4: if suppression/turning is intended, make an explicit traceable arbitration/blocking decision visible to the consumer; silent algebraic cancellation is not allowed.',
        ],
        'not_claimed': [
            'no global impossibility for all possible combination/consumer semantics',
            'no new machine candidate or installed consumer',
            'no claim that P-only full joint-source identity is required',
            'no claim old trajectories must be identical; allowed extensions may create new trajectories/observations while preserving old valid functions/contributions in the extended inheritance domain',
        ],
    }
    checks = (
        cc['R=(2,0,0)']['distinct_varied_source_products'] == 27 and
        cc['R=(2,0,0)']['distinct_P_formed'] == 1 and
        cc['R=(1,0,0)']['distinct_varied_source_products'] == 27 and
        cc['R=(1,0,0)']['distinct_P_formed'] == 1 and
        obs['R(2, 0, 0)']['distinct_P'] == 27 and
        obs['R(2, 0, 0)']['distinct_P_x'] == 729 and
        obs['R(2, 0, 0)']['distinct_P_y'] == 27 and
        obs['R(1, 0, 0)']['distinct_P'] == 27 and
        obs['R(1, 0, 0)']['distinct_P_x'] == 27 and
        obs['R(1, 0, 0)']['distinct_P_y'] == 729 and
        obs['R(2, 0, 0)']['distinct_P_x_y'] == 729 and
        obs['R(1, 0, 0)']['distinct_P_x_y'] == 729)
    return {'ok': checks, 'theorem': theorem}


def main():
    archive = archive_reachability()
    reach = archive if archive.get('ok') else {'ok': False, 'error': archive.get('error')}
    evidence = evidence_root_check(ROOT)
    m1_m8 = m1_m8_bindings(evidence)
    alg = algebra_analysis()
    chain = m8_chain_evidence()
    cross = d_crosscheck(alg, reach, chain)
    cons = consumer_refutation(alg)

    # Structured engineering negative controls (no natural run).
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        miss = archive_reachability(tmp / 'missing.gz')
        empty = tmp / 'empty.gz'
        empty.write_bytes(b'')
        empty_res = archive_reachability(empty)
        unrelated = tmp / 'unrelated.gz'
        unrelated.write_text('unrelated text', encoding='utf-8')
        unrelated_res = archive_reachability(unrelated)
        ev_empty = evidence_root_check(tmp / 'empty_root')
        ev_unrelated_root = tmp / 'unrelated_root'
        rel_m1 = str((SCI / 'D_M1_FFFM_INDEPENDENT_AUDIT.md').relative_to(ROOT))
        target = ev_unrelated_root / rel_m1
        target.parent.mkdir(parents=True)
        target.write_text('unrelated replacement text', encoding='utf-8')
        ev_unrelated = evidence_root_check(ev_unrelated_root)
        neg = {
            'missing_archive_structured_fail': {
                'ok': miss.get('ok') is False,
                'error': miss.get('error'),
                'raised': False,
            },
            'empty_archive_structured_fail': {
                'ok': empty_res.get('ok') is False,
                'error': empty_res.get('error'),
            },
            'unrelated_archive_structured_fail': {
                'ok': unrelated_res.get('ok') is False,
                'error': unrelated_res.get('error'),
            },
            'empty_evidence_root_rejected': {'ok': ev_empty['ok'] is False},
            'unrelated_replacement_evidence_rejected': {
                'ok': ev_unrelated['ok'] is False and
                      ev_unrelated['files'][rel_m1]['sha_ok'] is False,
            },
        }
        neg['all_ok'] = all(v['ok'] for v in neg.values() if isinstance(v, dict))
    neg['all_ok'] = all(v['ok'] for k, v in neg.items() if isinstance(v, dict))

    # Strict JSON/state/domain controls from archive row 0 image.
    rows = [strict_json_loads(l) for l in
            gzip.decompress(ARCHIVE.read_bytes()).decode('utf-8').splitlines()]
    dom = strict_domain_controls(rows[0]['image'])

    reachability_determination = {
        'runtime_R_condition_observed_in_archived_legacy_transitions': {
            'R=(2,0,0)': reach.get('cancellation_counts', {}).get('R=(2,0,0)', 0),
            'R=(1,0,0)': reach.get('cancellation_counts', {}).get('R=(1,0,0)', 0),
            'observed_boolean': reach.get('cancellation_counts', {}).get('R=(2,0,0)', 0) > 0 and
                                reach.get('cancellation_counts', {}).get('R=(1,0,0)', 0) > 0,
        },
        'existing_M8_recorded_two_source_formation': {
            'event_count': chain['dual_source_count'],
            'events': chain['dual_source_formation_events'],
            'runtime_operands_in_nine_step_chain': chain['runtime_operands'],
            'cancellation_R_present': chain['cancellation_R_in_chain_runtime_operands'],
        },
        'actual_M8_two_source_formation_and_consumer_at_cancellation_R':
            'UNOBSERVED_EVIDENCE_GAP_NOT_PROVEN_UNREACHABLE',
        'interpretation': (
            'Both cancellation R occur as M8 runtime_operand values on archived legacy transitions '
            '(28 for R=(1,0,0), 1 for R=(2,0,0)), but this is only runtime-condition occurrence, not an M8 '
            'two-source formation or consumer event. Existing M8 recorded two-source formation archive has '
            'one event at R=(2,2,0); the nine-step chain runtime operands contain no cancellation R. '
            'Existing evidence therefore neither proves legal two-source formation/consumption reachability '
            'at cancellation R nor proves unreachability. No new step/natural run was performed.'),
        'evidence_gap_required_to_resolve': (
            'A separate authorized fixed preimage/formation/consumer evidence package binding a legal state '
            'with two recognized ready sources, R=(2,0,0) or (1,0,0), accepted formation event and a real '
            'downstream consumer transition, with hashes; or a proof from already archived fixed data. '
            'No such evidence is created here.'),
        'archive_scope_warning': reach.get('note'),
    }

    engineering_ok = (
        reach.get('ok') is True and evidence['ok'] and m1_m8['ok'] and
        neg['all_ok'] and
        dom['valid_base_restored'] and dom['all_d_h1_11_rejected'] and
        dom['all_extra_type_negatives_rejected'] and
        dom['all_nonfinite_rejected'] and dom['duplicate_key_rejected'] and
        dom['deep_freeze_isolated'] and dom['frozen_historyworld_restore_legal'])
    algebra_ok = (
        alg['groups_match_D_J1_expected'] and
        alg['evaluated_R_times_coefficient_pairs'] == 19683 and
        alg['cancellation_cases']['R=(2,0,0)']['formed_P_value'] == [2, 1, 0] and
        alg['cancellation_cases']['R=(1,0,0)']['formed_P_value'] == [1, 1, 0] and
        alg['product_only_sensitivity']['changed'] == 8748 and
        alg['product_only_sensitivity']['interventions'] == 8748 and
        alg['product_only_sensitivity']['recover_y_given_P_and_x'] == 729 and
        cons['ok'])
    cross_ok = all(v is True for k, v in cross.items()
                   if k != 'd_j1_archived_two_source_events')
    reachability_ok = (
        reach.get('ok') is True and reach.get('distinct_R_count') == 26 and
        reach.get('cancellation_counts') == {'R=(2,0,0)': 1, 'R=(1,0,0)': 28} and
        chain['dual_source_count'] == 1 and
        chain['cancellation_R_in_chain_runtime_operands'] is False)
    ok = engineering_ok and algebra_ok and cross_ok and reachability_ok
    return {
        'task': 'K1_CONTRIBUTION_PRESERVING_RECOMBINATION_REALIZABILITY_AND_CONSUMER_CAUSALITY',
        'role': 'B/C/Codex',
        'deliverable_kind': 'zero-new-step reachability determination + strict bounded P-only consumer refutation + side-information necessity + embedded evidence/state gates',
        'new_machine_candidate': False,
        'natural_run': False,
        'ready_to_run': False,
        'native_step_calls': 0,
        'fixed_archive_replay_steps': 0,
        'evidence_gate': {
            'archive': reach.get('archive_gate', archive.get('archive_gate')),
            'pins': evidence,
            'm1_m8_binding': m1_m8,
            'engineering_negative_controls': neg,
            'ok': engineering_ok,
        },
        'embedded_engineering_controls': dom,
        'archive_reachability': reach,
        'm8_chain_evidence': chain,
        'algebra_analysis': alg,
        'd_j1_crosscheck': cross,
        'consumer_refutation': cons,
        'reachability_determination': reachability_determination,
        'inheritance_and_boundary': {
            'no_machine_modification': True,
            'old_valid_functions_contributions': 'unchanged by this read-only analysis; no new machine candidate is installed; future extension must preserve old valid functions/contributions in the extended inheritance domain (F1/F2/G1/H1) while allowing new trajectories/observations',
            'f1_f2_g1_h1_j1_constraints_used': [
                'D exact 4,347 schema keys are schema keys, not function identity',
                'multi-source L1-L4 / actual contribution, not only product sensitivity',
                'complete frozen state/resource/cost/D04 boundary not expanded',
                'no weight tuning, carrier length change, extra 92-grid cells, labels, cache or free side information',
                'no general-impossibility extrapolation beyond specified bounded relation',
            ],
            'stopping_route': 'If actual formation/consumer reachability at cancellation R or a concrete installed contribution-preserving consumer relation is required, return to A for separate authorization; this result is a bounded conditional refutation plus formal necessity, not M9/H2/READY/Stage9/10.',
        },
        'status': ('K1_CONDITIONAL_REFUTATION_AND_REACHABILITY_GAP_DELIVERED'
                   if ok else 'K1_ANALYSIS_FAIL'),
    }


if __name__ == '__main__':
    out = main()
    print(json.dumps(out, indent=2, sort_keys=True, ensure_ascii=False, allow_nan=False))
    sys.exit(0 if out['status'] == 'K1_CONDITIONAL_REFUTATION_AND_REACHABILITY_GAP_DELIVERED' else 2)
