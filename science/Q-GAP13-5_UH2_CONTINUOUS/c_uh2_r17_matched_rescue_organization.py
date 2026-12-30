#!/usr/bin/env python3
"""R17 zero-native RWEL_ALL matched material/history rescue and organization reuse.

Uses D-authenticated R16 ALL parent-child edge records (23 edges) and R15
fixed prototype on the same 9x2 fixed starts/horizon4. For every parent edge:
  * reproduce baseline child acceptance and parent-removal loss;
  * perform matched rescue by restoring material rows X only, history H only,
    or both from baseline into parent-removed post-state (same law/state domain);
  * trace dual/triple rule roles, dynamic same-target alias availability,
    complementary target effects, and existing-horizon child-to-grandchild
    causal links.
No external persistent token side table; strict legal states; no natural run.
"""
import argparse, collections, gzip, hashlib, json, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import c_uh2_mcl1_r9_core as C
import c_uh2_r12_musc1_prototype as R
import c_uh2_r15_rule_version_execution as R15

R15_SHA = '1921c52bf59094dc8cdf0fc10c918815400fbb3a3a451c52b576acce048fc88c'
D_R16_GZ_SHA = 'e7dfe50ebbc8b4f26eb2ca111fdf11dd7b05cab933639ff51fe4891bd67b3881'
D_R16_RAW_SHA = 'e3b9c02f225763bc3f2cbfa5b0ffcc8f79d3a6c1b71f40763ddf41c9a42c47ea'
D_R15_VC_GZ_SHA = '4980f2c1f0d6da9496f4cbe729a9acfd537e0cf009bf35528e995c4096318a45'
D_R15_VC_RAW_SHA = '862eb32ee8c8adf85c02482dc27317933356fa9e361489867f1299eefc370e93'
FIXTURES = [692, 1294, 5448, 6392, 6599, 24402, 28309, 36592, 37016]
HORIZON = 4
st = C.st


def sha(b):
    return hashlib.sha256(b).hexdigest()


def step_filtered(state, arm='RWEL_ALL', exclude_ident=None, remove_cwr_write=False):
    """Use frozen R15 model step with a per-call token relation filter."""
    orig = R15.build_tokens_r15
    def wrapped(X, H, a):
        toks, det = orig(X, H, a)
        if exclude_ident is not None:
            toks = tuple(r for r in toks if (r.actor, r.address - st.M, tuple(r.word)) != exclude_ident)
        if remove_cwr_write:
            toks = tuple(r for r in toks if r.kind != 'CWR_WRITE')
        return toks, det
    R15.build_tokens_r15 = wrapped
    try:
        return R15.model_step_r15(state, arm)
    finally:
        R15.build_tokens_r15 = orig


def accepted_identity(info, ident):
    for r in info.get('accepted_token_obj', ()):
        if (r.actor, r.address - st.M, tuple(r.word)) == ident:
            return True
    return False


def token_target(info, ident):
    for r in info.get('accepted_token_obj', ()):
        if (r.actor, r.address - st.M, tuple(r.word)) == ident:
            return [list(r.writes[0][0]), list(r.writes)[0][1] if False else r.writes[0][1]]
    return None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--d-r16', type=Path, default=HERE / 'd_r16_independent_result.json.gz')
    ap.add_argument('--d-r15-vc', type=Path, default=HERE / 'd_r15_version_causality_result.json.gz')
    ap.add_argument('--archive', type=Path, default=C.ARCHIVE_DEFAULT)
    ap.add_argument('--out', type=Path, required=True)
    args = ap.parse_args()
    if sha((HERE / 'c_uh2_r15_rule_version_execution.py').read_bytes()) != R15_SHA:
        raise RuntimeError('R15 script SHA mismatch')
    if sha(args.d_r16.read_bytes()) != D_R16_GZ_SHA:
        raise RuntimeError('D R16 gz SHA mismatch')
    r16raw = gzip.decompress(args.d_r16.read_bytes())
    if sha(r16raw) != D_R16_RAW_SHA:
        raise RuntimeError('D R16 raw SHA mismatch')
    if sha(args.d_r15_vc.read_bytes()) != D_R15_VC_GZ_SHA:
        raise RuntimeError('D R15 VC gz SHA mismatch')
    vcraw = gzip.decompress(args.d_r15_vc.read_bytes())
    if sha(vcraw) != D_R15_VC_RAW_SHA:
        raise RuntimeError('D R15 VC raw SHA mismatch')
    D16 = json.loads(r16raw)
    VC = json.loads(vcraw)
    C.install_guard()

    # Load starts and precompute baseline RWEL_ALL trajectories.
    traj = {}
    for fx in FIXTURES:
        e = C.load_event(fx, args.archive)
        fs = C.state_from_event_post(e)
        cs, _, _ = C.candidate_post_state_from_event(e)
        for sb, start in (('F', fs), ('C', cs)):
            states = [start]
            infos = []
            for k in range(HORIZON):
                ns, info, _ = R15.model_step_r15(states[-1], 'RWEL_ALL')
                states.append(ns)
                infos.append(info)
            traj[(fx, sb)] = (states, infos)

    # Map existing ALL child version -> links where it is a parent (within D R15 sidecar).
    child_to_links = collections.defaultdict(list)
    for lk in VC['causal_version_links']:
        if lk['arm'] != 'RWEL_ALL':
            continue
        child_key = json.dumps(lk['accepted_version'])
        for par in lk.get('prior_causal_parents', []):
            child_to_links[(lk['fixture'], lk['branch'], child_key)].append(lk['step'])

    summary = collections.Counter()
    edge_records = []
    alias_records = []
    for rec in D16['ALL_link_records']:
        fx = int(rec['fixture'])
        sb = rec['branch']
        child_step = int(rec['step'])
        parent_step = child_step - 1
        parent_ident = (int(rec['parent'][0]), int(rec['parent'][2]), tuple(rec['parent'][3]))
        child_ident = (int(rec['child'][0]), int(rec['child'][2]), tuple(rec['child'][3]))
        target = rec['target']
        states, infos = traj[(fx, sb)]
        pidx = parent_step - fx - 1  # state index before parent step
        state_before_parent = states[pidx]
        # baseline parent/child results from cached traj
        # state after parent is states[pidx+1], info index pidx
        info_parent_B = infos[pidx]
        state_after_parent_B = states[pidx + 1]
        # baseline child info index child_step - fx -1 = pidx+1
        if child_step - fx - 1 >= len(infos):
            summary['child_outside_cached_traj'] += 1
            continue
        info_child_B = infos[child_step - fx - 1]
        # parent removed at parent step
        state_D, info_parent_D, pre_parent = step_filtered(state_before_parent, exclude_ident=parent_ident)
        _, info_child_D, _ = R15.model_step_r15(state_D, 'RWEL_ALL')
        # parent baseline accepted?
        parent_present_B = accepted_identity(info_parent_B, parent_ident)
        child_present_B = accepted_identity(info_child_B, child_ident)
        child_present_D = accepted_identity(info_child_D, child_ident)
        # parent removal diff at parent post state
        rowdiff_B_D = C.diff(state_D['rows'], state_after_parent_B['rows'])
        histdiff_B_D = C.diff(state_D['history'], state_after_parent_B['history'])
        # rescue states: restore X rows only, H history only, both
        rescue_states = {
            'X_only': dict(state_D, rows=state_after_parent_B['rows']),
            'H_only': dict(state_D, history=state_after_parent_B['history']),
            'XH': state_after_parent_B,
            'removed': state_D,
        }
        resc = {}
        base_target_value = int(info_child_B['rows_out'][target[0]][target[1]])
        removed_target_value = int(info_child_D['rows_out'][target[0]][target[1]])
        for label, stt in rescue_states.items():
            legal = C.is_legal_state(stt)
            rinfo = None
            child_acc = False
            target_val = None
            if legal:
                nsr, rinfo, _ = R15.model_step_r15(stt, 'RWEL_ALL')
                child_acc = accepted_identity(rinfo, child_ident)
                target_val = int(rinfo['rows_out'][target[0]][target[1]])
            resc[label] = {'legal': legal, 'child_accepted': bool(child_acc),
                           'target_value': target_val,
                           'target_matches_baseline': target_val == base_target_value if target_val is not None else False}
        summary['edges'] += 1
        summary['baseline_child_accepted'] += int(child_present_B)
        summary['parent_present_baseline'] += int(parent_present_B)
        summary['removed_child_accepted'] += int(child_present_D)
        summary['removed_child_absent_matches'] += int(not child_present_D)
        summary['X_only_legal'] += int(resc['X_only']['legal'])
        summary['H_only_legal'] += int(resc['H_only']['legal'])
        summary['X_only_child_rescued'] += int(resc['X_only']['child_accepted'])
        summary['H_only_child_rescued'] += int(resc['H_only']['child_accepted'])
        summary['XH_child_rescued'] += int(resc['XH']['child_accepted'])
        summary['X_only_target_restored'] += int(resc['X_only']['target_matches_baseline'])
        summary['H_only_target_restored'] += int(resc['H_only']['target_matches_baseline'])
        summary['XH_target_restored'] += int(resc['XH']['target_matches_baseline'])
        summary['removed_target_changed'] += int(base_target_value != removed_target_value)
        # dynamic alias availability at parent pre-state
        base, H, t, X, active, occ, base_rels, base_gets, base_cost = pre_parent
        toks, det = R15.build_tokens_r15(X, H, 'RWEL_ALL')
        parent_rel = next((r for r in toks if (r.actor, r.address - st.M, tuple(r.word)) == parent_ident), None)
        if parent_rel is None:
            summary['parent_token_missing'] += 1
            alt_same_target = 0
            alt_same_target_diff_value = 0
        else:
            pkey = tuple(parent_rel.writes[0][0])
            pval = int(parent_rel.writes[0][1])
            alt = [r for r in toks if r is not parent_rel and any(tuple(k) == pkey for k, v in r.writes)]
            alt_same_val = [r for r in alt if any(tuple(k) == pkey and int(v) == pval for k, v in r.writes)]
            alt_same_target = len(alt)
            alt_same_target_diff_value = len(alt) - len(alt_same_val)
            alias_records.append({
                'fixture': fx, 'branch': sb, 'child_step': child_step, 'parent': parent_ident,
                'parent_target': list(pkey), 'parent_value': pval,
                'other_tokens_same_target': alt_same_target,
                'other_tokens_same_target_same_value': len(alt_same_val),
                'other_tokens_same_target_diff_value': alt_same_target_diff_value,
                'child_missing_under_parent_removal': not child_present_D,
                'natural_alias_present_but_child_not_preserved': bool(alt_same_target > 0 and not child_present_D),
            })
        # existing-horizon child-as-parent continuations from D sidecar
        child_key = json.dumps(rec['child'])
        next_steps = child_to_links.get((fx, sb, child_key), [])
        summary['child_has_existing_horizon_successor'] += int(bool(next_steps))
        edge_records.append({
            'fixture': fx, 'branch': sb, 'child_step': child_step,
            'parent': rec['parent'], 'child': rec['child'], 'target': target,
            'parent_present_baseline': parent_present_B,
            'baseline_child_accepted': child_present_B,
            'removed_child_accepted': child_present_D,
            'child_absent_after_parent_removal': not child_present_D,
            'parent_removal_rowdiff_fields': len(rowdiff_B_D),
            'parent_removal_histdiff_fields': len(histdiff_B_D),
            'base_target_value': base_target_value,
            'removed_target_value': removed_target_value,
            'rescues': resc,
            'parent_target_key': list(parent_rel.writes[0][0]) if parent_rel is not None else None,
            'other_same_target_tokens': alt_same_target if parent_rel is not None else 0,
            'child_successor_steps_existing_horizon': next_steps,
            'child_successor_count': len(next_steps),
        })
    # Low-level dynamic same-target alias / action replacement control on an isolated legal word pair.
    base_e = C.load_event(5448, args.archive)
    base_state, _, _ = C.candidate_post_state_from_event(base_e)
    def make_words(words_at_offsets):
        rows = [list(r) for r in base_state['rows']]
        hist = [list(r) for r in base_state['history']]
        for b in range(92):
            rows[1][st.M + b] = 3
            hist[1][st.M + b] = 3
        for off, word4 in words_at_offsets:
            for i, v in enumerate(word4):
                rows[1][st.M + off + i] = v
                hist[1][st.M + off + i] = v
        # ensure target cell for writes is nonhole at some index in each word; choose word targets? set all nonhole? only words nonhole; token skips if target hole
        s = dict(base_state, rows=tuple(tuple(r) for r in rows), history=tuple(tuple(r) for r in hist))
        if not C.is_legal_state(s):
            raise RuntimeError('control illegal')
        return s
    # choose isolated single words and compute token count/target; check whether target exists nonhole
    def analyze_isolated(off, word4):
        s = make_words([(off, word4)])
        toks, det = R15.build_tokens_r15(s['rows'], s['history'], 'RWEL_ALL')
        rows = [list(r) for r in s['rows']]
        return {'token_count': len(toks), 'details': det,
                'target': det[0]['target'] if det and det[0].get('kind') == 'RWEL_RULE' else None,
                'code': det[0].get('code') if det else None}
    # find two isolated words with same target via code search in a harmless full non-hole? use code target search only, then construct state with target included nonhole
    # For code c and offset off, target=(off+c) mod92; to make target nonhole we place word at off and target may inside word if off<=target<off+4
    controls = {}
    # OWN alias words code0/4/8 at off10 target10 inside own word? off10 covers10..13; yes
    for label, off, word4 in [('OWN_code0_alias', 10, [0, 0, 0, 0]), ('OWN_code4_alias', 10, [1, 1, 0, 0]),
                              ('OWN_code1_replacement', 10, [1, 0, 0, 0])]:
        controls[label] = analyze_isolated(off, word4)
    out = {
        'schema': 'C_UH2_R17_MATCHED_RESCUE_ORGANIZATION_V1',
        'role': 'B/C R17 zero-native matched rescue/organization test; pending independent D audit and A adjudication',
        'inputs': {'r15_script_sha256': R15_SHA, 'd_r16_gz_sha256': D_R16_GZ_SHA,
                   'd_r16_raw_sha256': D_R16_RAW_SHA, 'd_r15_vc_gz_sha256': D_R15_VC_GZ_SHA,
                   'd_r15_vc_raw_sha256': D_R15_VC_RAW_SHA},
        'summary': dict(summary),
        'edge_records': edge_records,
        'dynamic_alias_records': alias_records,
        'isolated_alias_controls': controls,
        'boundary': [
            'Fixed RWEL_ALL 4-step horizon and 23 authenticated parent edges; matched rescue restores X rows or H or both state fields, same law retained; not natural history.',
            'X/H rescue may restore more than a single parent effect; activation/composition/H/resource co-vary; report as matched state-field rescue not isolated single-field mediation proof unless exact diff keys limited.',
            'No external side table; strict state validation; no natural run/READY_TO_RUN.',
            'If no independent reusable processing/reproduction beyond fixed old+1 mod3 address/self-rewrite, recommend closing RWEL next-gen route.'
        ],
        'native_calls': list(C.NATIVE_GUARD),
    }
    args.out.write_text(json.dumps(out, ensure_ascii=False, sort_keys=True, indent=2) + '\n')
    print(json.dumps({'summary': out['summary'], 'alias_records': alias_records,
                      'controls': controls, 'native_calls': out['native_calls']},
                     ensure_ascii=False, sort_keys=True, indent=2))


if __name__ == '__main__':
    main()
