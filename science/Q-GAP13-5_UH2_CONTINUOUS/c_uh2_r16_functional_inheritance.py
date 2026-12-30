#!/usr/bin/env python3
"""R16 zero-native RWEL functional inheritance and external-processing analysis.

Uses D-authenticated R15 sidecars plus R15 fixed prototype functions to:
  * analyze all 501 new-version accepted rule relations and 149 causal successor
    links (ALL external-word vs OWN self-modification, target/address categories);
  * verify alias/action mapping classes (ALL 81 distinct targets; OWN 4 classes);
  * independently trace all 66 historical-regression snapshots (33/arm):
    recompute candidate composition, verify non-target material diffs, trace
    same-step and one fixed successor-step real GET consumption and differences;
  * record functional preservation/change/loss indicators without claiming
    natural reachability or full old-function proof.
Zero-native; no natural run; strict state interface retained.
"""
import argparse, collections, hashlib, json, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import c_uh2_mcl1_r9_core as C
import c_uh2_r12_musc1_prototype as R
import c_uh2_r15_rule_version_execution as R15

R15_SCRIPT_SHA = '1921c52bf59094dc8cdf0fc10c918815400fbb3a3a451c52b576acce048fc88c'
D_VERSION_GZ_SHA = '4980f2c1f0d6da9496f4cbe729a9acfd537e0cf009bf35528e995c4096318a45'
D_VERSION_RAW_SHA = '862eb32ee8c8adf85c02482dc27317933356fa9e361489867f1299eefc370e93'
D_LINEAGE_GZ_SHA = '2c6b2aafb24eb7d298bad0f8c94a2361d11377df4b903ec5153f613e99ba200e'
D_LINEAGE_RAW_SHA = '7634581bdb29eecd7909edf18c5c7e6d3ed7d87e6c1682020d1a1c0c19530bc4'
st = C.st


def sha(b):
    return hashlib.sha256(b).hexdigest()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--d-version', type=Path, default=HERE / 'd_r15_version_causality_result.json.gz')
    ap.add_argument('--d-lineage', type=Path, default=HERE / 'd_r15_lineage_and_regression_result.json.gz')
    ap.add_argument('--archive', type=Path, default=C.ARCHIVE_DEFAULT)
    ap.add_argument('--out', type=Path, required=True)
    args = ap.parse_args()
    if sha((HERE / 'c_uh2_r15_rule_version_execution.py').read_bytes()) != R15_SCRIPT_SHA:
        raise RuntimeError('R15 script SHA mismatch')
    if sha(args.d_version.read_bytes()) != D_VERSION_GZ_SHA:
        raise RuntimeError('D version gz SHA mismatch')
    vraw = __import__('gzip').decompress(args.d_version.read_bytes())
    if sha(vraw) != D_VERSION_RAW_SHA:
        raise RuntimeError('D version raw SHA mismatch')
    if sha(args.d_lineage.read_bytes()) != D_LINEAGE_GZ_SHA:
        raise RuntimeError('D lineage gz SHA mismatch')
    lraw = __import__('gzip').decompress(args.d_lineage.read_bytes())
    if sha(lraw) != D_LINEAGE_RAW_SHA:
        raise RuntimeError('D lineage raw SHA mismatch')
    VC = json.loads(vraw)
    LR = json.loads(lraw)
    C.install_guard()

    # 1. Analyze all 501 accepted new-version events and own-word/outside-word action.
    events = VC['version_events']
    stats = collections.defaultdict(collections.Counter)
    event_by_key = {}
    for ev in events:
        arm = ev['arm']
        u, epoch, offset, word = ev['version']
        target_u, target_field = ev['target']
        mat_ti = target_field - st.M
        inside_own = (target_u == u and offset <= mat_ti < offset + 4)
        causal = bool(ev.get('single_remove_material_diff'))
        stats[arm]['events'] += 1
        stats[arm]['causal_material'] += int(causal)
        stats[arm]['causal_outside_own_word'] += int(causal and not inside_own)
        stats[arm]['causal_inside_own_word'] += int(causal and inside_own)
        stats[arm]['noncausal'] += int(not causal)
        stats[arm]['history_only'] += int(bool(ev.get('single_remove_history_diff')) and not causal)
        stats[arm]['formed_prior_parent'] += int(bool(ev.get('formed_with_prior_new_rule_parents')))
        event_by_key[(arm, int(ev['fixture']), int(ev['step']), tuple(ev['version'][0:1] + ev['version'][1:2] + [ev['version'][2]] + [tuple(ev['version'][3])]))] = ev
    # simpler map by arm/fixture/step/version tuple serialized
    ev_map = {(e['arm'], e['fixture'], e['step'], json.dumps(e['version'])): e for e in events}

    # 2. Analyze causal successor links (all links, and child-material-causal subset).
    links = VC['causal_version_links']
    link_stats = collections.defaultdict(collections.Counter)
    link_records = []
    for lk in links:
        arm = lk['arm']
        child = lk['accepted_version']
        child_effect = lk.get('child_removal_material_effect') or []
        child_ev = ev_map.get((arm, int(lk['fixture']), int(lk['step']), json.dumps(child)))
        child_target = child_ev['target'] if child_ev else None
        child_own_outside = None
        if child_ev:
            u, epoch, offset, word = child
            tu, tf = child_target
            child_own_outside = not (tu == u and offset <= tf - st.M < offset + 4)
        parents = lk.get('prior_causal_parents', [])
        parent_offsets = [p[2] for p in parents]
        child_offset = child[2]
        same_offset_parent = any(po == child_offset for po in parent_offsets)
        link_stats[arm]['links_total'] += 1
        link_stats[arm]['child_material_causal'] += int(bool(child_effect))
        link_stats[arm]['same_offset_parent'] += int(same_offset_parent)
        link_stats[arm]['different_offset_parent'] += int(not same_offset_parent)
        link_stats[arm]['child_outside_own_word'] += int(bool(child_own_outside))
        if child_effect and child_own_outside:
            link_stats[arm]['causal_child_outside_own_word'] += 1
        link_records.append({
            'arm': arm, 'fixture': lk['fixture'], 'step': lk['step'], 'child': child,
            'child_target': child_target, 'child_effect': child_effect,
            'child_outside_own_word': child_own_outside,
            'parents': parents, 'same_offset_parent': same_offset_parent,
        })

    # 3. Operation target mapping / alias and replacement controls.
    def word_from_code(code):
        # code = w0 + 3*w1 + 9*w2 + 27*w3
        return tuple((code // (3 ** i)) % 3 for i in range(4))
    mapping = {}
    for arm in ('RWEL_ALL', 'RWEL_OWN'):
        targets = []
        for code in range(81):
            b = 10
            ti = ((b + code) % 92) if arm == 'RWEL_ALL' else (b + (code % 4))
            targets.append(ti)
        mapping[arm] = {'distinct_targets': len(set(targets)),
                        'target_counts': dict(collections.Counter(targets)),
                        'sample_code_to_target': {str(c): targets[c] for c in range(12)}}
    # alias/replacement classes for OWN
    own_targets = {c: (10 + (c % 4)) for c in range(81)}
    classes = collections.defaultdict(list)
    for c, t in own_targets.items():
        classes[t].append(c)
    controls = {
        'word_code_mapping': mapping,
        'OWN_equivalence_classes': {str(k): len(v) for k, v in sorted(classes.items())},
        'OWN_alias_example': {
            'codes': classes[10][:3],
            'words': [list(word_from_code(c)) for c in classes[10][:3]],
            'same_target': len({own_targets[c] for c in classes[10][:3]}) == 1,
        },
        'OWN_action_replacement_example': {
            'code_a': classes[10][0], 'code_b': classes[11][0],
            'word_a': list(word_from_code(classes[10][0])),
            'word_b': list(word_from_code(classes[11][0])),
            'target_a': own_targets[classes[10][0]], 'target_b': own_targets[classes[11][0]],
            'target_changed': own_targets[classes[10][0]] != own_targets[classes[11][0]],
        },
    }

    # 4. Independent trace of all 66 regression snapshots (33 per arm).
    reg = LR['regression_differences']
    reg_summary = collections.defaultdict(collections.Counter)
    reg_records = []
    event_cache = {}
    def load(step):
        if step not in event_cache:
            event_cache[step] = C.load_event(step, args.archive)
        return event_cache[step]
    for rec in reg:
        arm = rec['arm']; step = int(rec['step']); target = rec['target']
        e = load(step)
        X = tuple(map(tuple, e['pre_rel']))
        H = tuple(map(tuple, e['history_before']))
        t = int(e['tick'])
        active = tuple(j for j, r in enumerate(X) if r[st.S] in (2, 3))
        occ = tuple(j for j, r in enumerate(X) if r[st.S])
        base_rels = []
        gets = {}
        for j in active:
            for k in range(0, 92, 4):
                aud = {}
                rr = C.rel.derive(X, j, k, t, occ, active, audit=aud)
                if rr is not None:
                    base_rels.append(rr)
                    gets[rr] = {tuple(key) for key, _ in aud['consumed']}
        base_rels = tuple(sorted(base_rels, key=lambda r: (r.actor, r.address)))
        base_cost = C.resources.work_cost(active, occ, int(e['token']), range(0, 92, 4))
        res = R15.compose_r15(X, H, t, base_rels, gets, base_cost, arm)
        frozen_rows = tuple(tuple(r) for r in e['image']['world']['base']['rows'])
        diff = C.diff(frozen_rows, res['rows_out'])
        mat_diff = [[j, k, v, w] for j, k, v, w in diff if st.M <= k < st.BORN]
        other_keys = {(j, k) for j, k, v, w in mat_diff if not (j == target[0] and k == target[1])}
        # actual same-step GET on other_keys by accepted relations
        same_reads = collections.Counter()
        for r in res['accepted_obj']:
            getset = res.get('gets', {}).get(r, set())
            hit = [k for k in other_keys if k in getset]
            if hit:
                kind = 'token' if r in set(res['token_relations']) else 'base'
                same_reads[kind] += 1
                same_reads['keys_' + kind] += len(hit)
        # build candidate post state using event image skeleton and candidate charged/credit
        b = e['image']['world']['base']
        cand_post = {
            'rows': tuple(tuple(r) for r in res['rows_out']),
            'history': tuple(tuple(r) for r in res['history_out']),
            'tick': int(b['tick']), 'tape': tuple(int(x) for x in b['tape']),
            'cursor': int(b['cursor']), 'credit': st.GRANT - int(res['charged_cost']),
            'profile': b['profile'],
        }
        next_reads = collections.Counter()
        next_diff_vs_frozen = False
        next_legal = C.is_legal_state(cand_post)
        next_status = None
        if next_legal:
            try:
                ns2, inf2, _ = R15.model_step_r15(cand_post, arm)
                next_status = inf2['status']
                for r in inf2['accepted_obj']:
                    getset = inf2.get('gets', {}).get(r, set())
                    hit = [k for k in other_keys if k in getset]
                    if hit:
                        kind = 'token' if r in set(inf2['token_relations']) else 'base'
                        next_reads[kind] += 1
                        next_reads['keys_' + kind] += len(hit)
                # compare one fixed step vs frozen successor from frozen post
                fp = C.state_from_event_post(e)
                ns_f, inf_f, _ = R15.model_step_r15(fp, 'frozen')
                acc_c = sorted((r.actor, r.address, r.kind) for r in inf2['accepted_obj'])
                acc_f = sorted((r.actor, r.address, r.kind) for r in inf_f['accepted_obj'])
                next_diff_vs_frozen = (acc_c != acc_f or
                                       len(inf2['material_changed']) != len(inf_f['material_changed']) or
                                       inf2['rows_out'] != ns_f['rows'])
            except Exception as ex:
                next_status = 'ERR:' + type(ex).__name__ + ':' + str(ex)
        reg_summary[arm].update({
            'snapshots': 1,
            'row_diff_snapshots': int(bool(diff)),
            'other_material_keys_total': len(other_keys),
            'same_step_read_snapshots': int(bool(same_reads)),
            'same_step_token_read_relations': same_reads['token'],
            'same_step_base_read_relations': same_reads['base'],
            'next_step_legal': int(next_legal),
            'next_step_read_snapshots': int(bool(next_reads)),
            'next_step_token_read_relations': next_reads['token'],
            'next_step_base_read_relations': next_reads['base'],
            'next_step_differs_from_frozen': int(bool(next_diff_vs_frozen)),
            'no_same_or_next_read_snapshots': int(not same_reads and not next_reads),
        })
        reg_records.append({
            'arm': arm, 'step': step, 'target': target,
            'row_diff_count': len(mat_diff), 'other_material_keys': sorted([list(k) for k in other_keys]),
            'same_step_reads': dict(same_reads), 'next_legal': next_legal,
            'next_status': next_status, 'next_reads': dict(next_reads),
            'next_differs_from_frozen': bool(next_diff_vs_frozen),
        })

    # summary of preserved/replaced/lost indicators (bounded, not full natural proof)
    res = {
        'schema': 'C_UH2_R16_FUNCTIONAL_INHERITANCE_V1',
        'role': 'B/C R16 zero-native functional inheritance analysis; pending independent D audit and A adjudication',
        'inputs': {'r15_script_sha256': R15_SCRIPT_SHA,
                   'd_r15_version_gz_sha256': D_VERSION_GZ_SHA,
                   'd_r15_version_raw_sha256': D_VERSION_RAW_SHA,
                   'd_r15_lineage_gz_sha256': D_LINEAGE_GZ_SHA,
                   'd_r15_lineage_raw_sha256': D_LINEAGE_RAW_SHA},
        'new_version_event_stats': {a: dict(v) for a, v in stats.items()},
        'causal_link_stats': {a: dict(v) for a, v in link_stats.items()},
        'causal_link_records_sample': link_records[:80],
        'alias_action_controls': controls,
        'regression_trace_summary': {a: dict(v) for a, v in reg_summary.items()},
        'regression_trace_records': reg_records,
        'boundary': [
            'fixed zero-native analysis only; one successor probe from candidate post state is counterfactual, not natural history',
            'real GET uses decoded relation reads; same-step/next-step consumption counts bounded; no universal function preservation proof',
            'RWEL operation remains researcher-defined old+1 mod3 meta-law; no endogenous new operation claim',
            'strict state/material table/60 regression retained; source auth/full D04 after candidate selection; no natural run/READY',
        ],
        'native_calls': list(C.NATIVE_GUARD),
    }
    args.out.write_text(json.dumps(res, ensure_ascii=False, sort_keys=True, indent=2) + '\n')
    print(json.dumps({'new_version_event_stats': res['new_version_event_stats'],
                      'causal_link_stats': res['causal_link_stats'],
                      'alias_controls': controls,
                      'regression_trace_summary': res['regression_trace_summary'],
                      'native_calls': res['native_calls']}, ensure_ascii=False, sort_keys=True, indent=2))


if __name__ == '__main__':
    main()
