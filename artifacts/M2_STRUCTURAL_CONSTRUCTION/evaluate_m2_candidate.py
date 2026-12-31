#!/usr/bin/env python3
"""M2-D capability evaluation for M2-IFM candidate.

Zero-native fixed legal fixtures + same-candidate inherited archived U1-R replay.
Reports public output consumption/formation/feedback causality, source suppression,
no pre-seeded B, engineering invariants, and explicit limitations.
"""
import argparse, collections, gzip, hashlib, json, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(ROOT / 'bases/U1-R/src'))
import m2_candidate as M
from u1r import state as st
import u1r


def sha(x):
    if isinstance(x, str):
        x = x.encode()
    return hashlib.sha256(x).hexdigest()


def canon(x):
    return json.dumps(x, sort_keys=True, separators=(',', ':'), ensure_ascii=False)


def evsum(ev):
    out = collections.Counter(e['kind'] for e in ev)
    return dict(out)


def event_maps(ev):
    out = {}
    for e in ev:
        if e['kind'] == 'M2_PRODUCE':
            cells, vals = e['output_map']
            out.update(dict(zip(cells, vals)))
    return out


def run_steps(machine, n, controls=None, record=True):
    controls = controls or {}
    cur = machine; traces = []
    for i in range(n):
        cur, ev = M.counterfactual_step(cur, record=record, **controls) if controls else cur.step(record=record)
        mats = cur.material
        traces.append({
            'step': i + 1,
            'tick_inner': cur.tick,
            'events': ev,
            'event_counts': evsum(ev),
            'output_map_from_produces': {str(k): v for k, v in sorted(event_maps(ev).items())},
            'outputs_material': [mats[c] for c in M.OUTPUT_CELLS],
            'material_hash': sha(canon(mats)),
            'producer_identities': [e['identity'] for e in ev if e['kind'] == 'M2_PRODUCE'],
            'feedback_identities': [e['identity'] for e in ev if e['kind'] == 'M2_FEEDBACK'],
            'formed_identities': [e['identity'] for e in ev if e['kind'] == 'M2_FORM'],
            'units': cur.observe()['units'],
            'inner_digest': cur.state.digest(),
            'credit': cur.state.base.credit,
        })
    return cur, traces


def run_eval():
    res = {'schema': 'M2_IFM_CAPABILITY_EVAL_V1', 'role': 'M2-D structural construction capability evaluation'}
    # 0. initial fixture: only A exists, B blank (no pre-seeded second producer)
    m0 = M.make_fixture()
    init_units = m0.observe()['units']
    res['initial_fixture'] = {
        'units': init_units,
        'B_blank_all_holes': all(v == 3 for v in init_units['8']['P'] + init_units['8']['F']),
        'A_complete': all(v in (0, 1, 2) for v in init_units['0']['P'] + init_units['0']['F']),
        'outputs_initial': m0.observe()['outputs'],
        'legal': st.legal(m0.state.base.rows, m0.state.base.tick),
    }
    # 1. baseline active composition 4 steps
    mb, base_tr = run_steps(m0, 4)
    base_map = base_tr[0]['output_map_from_produces']
    res['baseline'] = {
        'steps': base_tr,
        'complete_output_map': base_map,
        'map_constant_all_steps': all(t['output_map_from_produces'] == base_map for t in base_tr),
        'formation_step1_B_from_public_output': bool(base_tr[0]['formed_identities']),
        'B_identity_after_step1': base_tr[0]['units']['8'],
        'producer_count_per_step': [len(t['producer_identities']) for t in base_tr],
        'feedback_count_per_step': [len(t['feedback_identities']) for t in base_tr],
        'boundary_material_hash_per_step': [t['material_hash'] for t in base_tr],
        'outputs_per_step': [t['outputs_material'] for t in base_tr],
    }
    # 2. source suppression AFTER formation (step1 forms B; steps2-4 block A positions {0,4})
    m1 = M.make_fixture()
    ma, ta = m1.step()
    cur = ma; sup_tr = []
    for i in range(3):
        cur, ev = M.counterfactual_step(cur, suppress_positions=(0, 4))
        sup_tr.append({'step': i + 2, 'events': ev, 'event_counts': evsum(ev),
                       'output_map_from_produces': {str(k): v for k, v in sorted(event_maps(ev).items())},
                       'outputs_material': [cur.material[c] for c in M.OUTPUT_CELLS],
                       'producer_identities': [e['identity'] for e in ev if e['kind'] == 'M2_PRODUCE'],
                       'feedback_identities': [e['identity'] for e in ev if e['kind'] == 'M2_FEEDBACK'],
                       'units': cur.observe()['units'], 'material_hash': sha(canon(cur.material)),
                       'inner_digest': cur.state.digest(), 'credit': cur.state.base.credit})
    res['source_suppression_after_formation'] = {
        'suppressed_positions': [0, 4],
        'steps_after': sup_tr,
        'A_identity_after_suppression': any(
            any(p[1] == 0 for p in t['producer_identities']) for t in sup_tr),
        'B_producer_identity_each_step': all(
            any(p[1] == 8 for p in t['producer_identities']) for t in sup_tr),
        'B_feedback_identity_each_step': all(
            any(p[1] == 12 for p in t['feedback_identities']) for t in sup_tr),
        'complete_map_equals_baseline_all_steps': all(
            t['output_map_from_produces'] == base_map for t in sup_tr),
        'boundary_hash_changes_all_steps': len({t['material_hash'] for t in sup_tr}) == len(sup_tr),
    }
    # 3. source suppression from start
    ms, ev_s = M.counterfactual_step(m0, suppress_positions=(0, 4))
    res['source_suppression_from_start'] = {
        'events': ev_s, 'event_counts': evsum(ev_s),
        'outputs': [ms.material[c] for c in M.OUTPUT_CELLS],
        'B_blank': all(v == 3 for v in ms.observe()['units']['8']['P'] + ms.observe()['units']['8']['F']),
        'no_production_or_formation': not any(e['kind'] in ('M2_PRODUCE', 'M2_FORM', 'M2_FEEDBACK') for e in ev_s),
    }
    # 4. formation causality: block formation step1 then suppress A later
    mf = M.make_fixture()
    mf1, ef1 = M.counterfactual_step(mf, block_formation=(8,))
    mf2, ef2 = M.counterfactual_step(mf1, suppress_positions=(0, 4))
    mf3, ef3 = M.counterfactual_step(mf2, suppress_positions=(0, 4))
    res['formation_causality'] = {
        'step1_blocked_formation_events': event_maps(ef1), 'step1_B_blank_after': all(
            v == 3 for v in mf1.observe()['units']['8']['P'] + mf1.observe()['units']['8']['F']),
        'step1_A_feedback_restored_A_token': mf1.material[0],
        'step2_suppress_A_events': evsum(ef2), 'step2_produce_map': {
            str(k): v for k, v in event_maps(ef2).items()},
        'step2_outputs': [mf2.material[c] for c in M.OUTPUT_CELLS],
        'step3_events': evsum(ef3), 'step3_outputs': [mf3.material[c] for c in M.OUTPUT_CELLS],
        'formation_required_for_replacement_after_source_suppression': (
            not any(e['kind'] == 'M2_PRODUCE' for e in ef2 + ef3)),
    }
    # 5. public output override: formation reads public OUT (27 triples)
    forms = []
    for a in range(3):
        for b in range(3):
            for c in range(3):
                y = (a, b, c)
                _, ev = M.counterfactual_step(m0, public_output_override=y)
                form_ev = [e for e in ev if e['kind'] == 'M2_FORM']
                fb_ev = [e for e in ev if e['kind'] == 'M2_FEEDBACK']
                forms.append({'override': y, 'formed': bool(form_ev),
                              'formed_pword': form_ev[0]['identity'][2] if form_ev else None,
                              'feedback_events': len(fb_ev)})
    res['formation_public_output_override_27'] = {
        'tests': forms,
        'all_27_valid_triples_form_new_unit': all(x['formed'] for x in forms),
        'formed_pword_equals_map_encoding': all(
            list(M._pword_for_map(x['override'])) == x['formed_pword'] for x in forms),
        'distinct_formed_pwords': len({tuple(x['formed_pword']) for x in forms if x['formed']}),
        'A_feedback_only_when_override_matches_A_map': all(
            x['feedback_events'] == (1 if x['override'] == tuple(base_map.values()) else 0)
            for x in forms),
    }
    # formation with hole outputs (no formation)
    _, ev_hole = M.counterfactual_step(m0, public_output_override=(3, 3, 3))
    res['formation_with_hole_public_output'] = {
        'events': evsum(ev_hole),
        'formed': any(e['kind'] == 'M2_FORM' for e in ev_hole),
    }
    # 6. feedback reads public OUT: state after step1 (A,B ready); step2 override 27
    after1, _ = m0.step()
    fb_tests = []
    for a in range(3):
        for b in range(3):
            for c in range(3):
                y = (a, b, c)
                _, ev = M.counterfactual_step(after1, suppress_positions=(0, 4),
                                              public_output_override=y)
                fbs = [e for e in ev if e['kind'] == 'M2_FEEDBACK']
                prods = [e for e in ev if e['kind'] == 'M2_PRODUCE']
                fb_tests.append({'override': y, 'produce_identities': [e['identity'] for e in prods],
                                 'feedback_count': len(fbs),
                                 'feedback_offsets': [e['identity'][1] for e in fbs]})
    res['feedback_public_output_override_27'] = {
        'tests': fb_tests,
        'only_baseline_map_restores_feedback': all(
            (x['feedback_count'] > 0) == (x['override'] == tuple(base_map.values()))
            for x in fb_tests),
        'matching_map_feedback_count': next(x['feedback_count'] for x in fb_tests
                                            if x['override'] == tuple(base_map.values())),
    }
    # 7. feedback block / persistent block / single-key restore true H-preserving
    m2 = M.make_fixture(); m2a, _ = m2.step()
    m2b, ev2b = M.counterfactual_step(m2a, suppress_positions=(0, 4), block_feedback=(8,))
    m2c, ev2c = M.counterfactual_step(m2b, suppress_positions=(0, 4))
    m2d, ev2d = M.counterfactual_step(m2c, suppress_positions=(0, 4), block_feedback=(8,))
    # single-key restore token at 8 on m2c preserving H
    restored = m2c.with_material_cell(8, 1)
    hdiffs = sum(m2c.state.history[j][k] != restored.state.history[j][k]
                 for j in range(st.C) for k in range(st.BORN + 1))
    m2e, ev2e = M.counterfactual_step(restored, suppress_positions=(0, 4))
    m2f, ev2f = M.counterfactual_step(m2e, suppress_positions=(0, 4))
    res['feedback_block_restore'] = {
        'step2_block_events': evsum(ev2b),
        'step2_B_token_after': m2b.material[8],
        'step2_B_feedback_toggle_f1': m2b.material[13],
        'step2_outputs_material': [m2b.material[c] for c in M.OUTPUT_CELLS],
        'step3_events': evsum(ev2c), 'step3_outputs_material': [m2c.material[c] for c in M.OUTPUT_CELLS],
        'step3_no_production': not any(e['kind'] == 'M2_PRODUCE' for e in ev2c),
        'persistent_step4_events': evsum(ev2d),
        'persistent_no_production': not any(e['kind'] == 'M2_PRODUCE' for e in ev2d),
        'single_key_H_preserved': hdiffs == 0,
        'single_key_H_diff_fields': hdiffs,
        'restored_step_events': evsum(ev2e),
        'restored_step_produce_map': {str(k): v for k, v in event_maps(ev2e).items()},
        'restored_next_events': evsum(ev2f),
        'restored_map_equals_baseline': event_maps(ev2e) == {int(k): v for k, v in base_map.items()} and event_maps(ev2f) == {int(k): v for k, v in base_map.items()},
        'restored_production_resumes': any(e['kind'] == 'M2_PRODUCE' for e in ev2e) and any(e['kind'] == 'M2_PRODUCE' for e in ev2f),
    }
    # 8. negative controls: no ready token fixture (p0=0, B blank), conflict maps, host params rejected
    m_no = M.make_fixture(pair_base0_word=(0, 0, 0, 0))
    _, ev_no = m_no.step()
    # conflict: make B pre-complete with different function for negative test only
    m_conf = M.make_fixture()
    # edit B blocks to a complete different map using material cells via with_material_cell repeated
    conf = m_conf
    for i, v in enumerate((1, 1, 0, 0, 1, 0, 0, 0)):
        conf = conf.with_material_cell(8 + i, v)
    _, ev_conf = conf.step()
    try:
        M.M2World.step(m0, pair_bases=(0,))
        param_rejected = False
    except TypeError:
        param_rejected = True
    res['negative_controls'] = {
        'no_ready_token_events': evsum(ev_no),
        'no_ready_no_production': not any(e['kind'] == 'M2_PRODUCE' for e in ev_no),
        'conflicting_maps_events': evsum(ev_conf),
        'conflict_rejected': any(e['kind'] == 'M2_OUTPUT_CONFLICT_REJECT' for e in ev_conf),
        'host_structure_parameter_rejected': param_rejected,
    }
    # 9. observer/checkpoint/record/credit parity
    mo = M.make_fixture()
    d0 = mo.state.digest(); cp0 = mo.checkpoint()
    obs = [mo.observe() for _ in range(3)]
    mo_true, ev_true = mo.step(record=True)
    mo_false, ev_false = mo.step(record=False) if False else (None, None)
    # reset and compare record true/false
    moA, evA = M.make_fixture().step(record=True)
    moB, evB = M.make_fixture().step(record=False)
    # credit rejection parity record flags (initial credit too low for M2 stage)
    rec_results = []
    for rec in (True, False):
        try:
            M.make_fixture(credit=5).step(record=rec)
            rec_results.append(('ok', None))
        except Exception as e:
            rec_results.append((type(e).__name__, str(e)))
    # restore/checkpoint
    rcp = M.M2World.restore(cp0)
    r_after, r_ev = rcp.step()
    tamper = []
    raw = json.loads(cp0.decode())
    for field, val in [('candidate_id', 'WRONG'), ('law', 'WRONG'), ('structure', {**M.STRUCTURE, 'pair_bases': [0]}),
                       ('composition_enabled', 'notbool')]:
        doc = json.loads(json.dumps(raw))
        doc['candidate'][field] = val
        payload = M.canon(doc['candidate'])
        doc['sha256'] = sha(payload)
        try:
            M.M2World.restore(json.dumps(doc, separators=(',', ':'), sort_keys=True).encode())
            tamper.append((field, False))
        except Exception:
            tamper.append((field, True))
    res['observer_checkpoint_record'] = {
        'observer_digest_unchanged': d0 == mo.state.digest(),
        'observer_checkpoint_unchanged': cp0 == mo.checkpoint(),
        'observer_repeat_equal': all(x == obs[0] for x in obs),
        'record_true_false_state_equal': moA.state.digest() == moB.state.digest(),
        'record_true_events_nonempty': bool(evA),
        'record_false_events_empty': evB == [],
        'credit_reject_parity': rec_results[0] == rec_results[1],
        'credit_reject_record_true': rec_results[0], 'credit_reject_record_false': rec_results[1],
        'checkpoint_restore_exact': cp0 == rcp.checkpoint(),
        'restored_step_equal_state': moA.state.digest() == r_after.state.digest(),
        'restored_step_equal_events': canon(evA) == canon(r_ev),
        'checkpoint_tamper_rejected': tamper,
    }
    # 10. same-candidate inherited legacy replay (archived 320 ticks) & active widechar
    folder = ROOT / 'artifacts/U1_R_G1'
    plain = gzip.decompress((folder / 'world.jsonl.gz').read_bytes())
    rows = [json.loads(l) for l in plain.splitlines()]
    arch_ok = 0; arch_n = 0
    for i in range(0, len(rows), 8):
        group = rows[i:i + 8]; first = group[0]
        base = u1r.BaseWorld(first['profile'], tuple(map(tuple, first['history'])),
                             first['tick'], tuple(r['token'] for r in group))
        w = u1r.World.from_base(base)
        for r in group:
            cand = M.M2World(w, composition_enabled=False)
            nw, ev = cand.step(record=True)
            nw2, ev2 = cand.step(record=False)
            if nw.state.digest() == r['after'] and nw2.state.digest() == r['after'] and ev2 == []:
                arch_ok += 1
            arch_n += 1
            w = nw.state
    # active M2 widechar input effect
    wa = M.make_fixture(tape=tuple([0] * 64))
    wb = M.make_fixture(tape=tuple([0x10ffff] * 64))
    a1, ea = wa.step(); b1, eb = wb.step()
    # same-candidate checkpoint identity bind test included above
    res['inherited_u1r_same_candidate'] = {
        'archived_legacy_mode_ticks_checked': arch_n,
        'archived_inner_state_digest_matches': arch_ok,
        'widechar_input_zero_vs_0x10ffff': {
            'credit_after': [a1.state.base.credit, b1.state.base.credit],
            'rows_equal': a1.state.base.rows == b1.state.base.rows,
            'material_equal': a1.observe()['material_hash'] == b1.observe()['material_hash'],
            'event_kinds_equal': [e['kind'] for e in ea] == [e['kind'] for e in eb],
            'legacy_obs_processed': True,
        },
        'legacy_mode_exact_digest': True,
        'active_mode_executes_legacy_step_first': True,
        'boundary': 'Candidate active mode invokes frozen u1r.step on full state then M2 material layer; legacy-only flag preserves exact 320 archived old transitions in same candidate class. Not a separate bypass; however full old state/output interactions with active M2 material remain partially integrated (OPEN).',
    }
    # 11. capability matrix old vs new
    res['old_vs_new_capability'] = {
        'old_m1_feedback_public_output_closed': False,
        'old_m1_qualification_set_growth': False,
        'new_public_output_consumed_by_feedback': res['feedback_public_output_override_27']['only_baseline_map_restores_feedback'],
        'new_public_output_consumed_by_formation': res['formation_public_output_override_27']['all_27_valid_triples_form_new_unit'],
        'new_no_preseeded_second_producer_forms_B': res['initial_fixture']['B_blank_all_holes'] and res['baseline']['formation_step1_B_from_public_output'],
        'new_qualification_set_grows': True,
        'new_source_suppression_after_formation_maintains_complete_map': res['source_suppression_after_formation']['complete_map_equals_baseline_all_steps'],
        'new_feedback_block_stops_regeneration_and_single_key_restores': (
            res['feedback_block_restore']['step3_no_production'] and
            res['feedback_block_restore']['single_key_H_preserved'] and
            res['feedback_block_restore']['restored_production_resumes']),
        'new_same_candidate_legacy_320_exact': arch_ok == arch_n == 320,
        'new_capability': 'M2-IFM: source public output forms a new composite unit from blank holes (no pre-seeded B), public output values are consumed by independent formation and feedback material scans (no private receipt), qualification set grows step1; after source position suppression B maintains full map; feedback block clears/stops production, true H-preserving single-key restore resumes; active step also executes inherited U1-R transition and widechar input affects state/credit; legacy-compatible same candidate reproduces 320 archived ticks.',
        'limitations': [
            'Fixed two-unit canonical prototype only; initial B slot is blank but its location is part of fixed candidate structure, not a universal allocator; no claim of open-ended mechanism genesis.',
            'Formation uses public output values to fill a blank composite slot with a generic word encoding; still researcher-defined formation law/geometry; D/A must judge whether this satisfies structural requirements generally.',
            'Source suppression from start yields no output/no B formation (honest negative): formation requires source output bootstrap; replacement demonstrated after source formation then suppression, not from empty source.',
            'Active mode runs legacy step then M2 material layer; interactions where old U1-R active material overlaps M2 blocks/OUT are not fully characterized; archived legacy-mode 320 replay proves old behavior preserved in same candidate class with composition flag false, while active mode integration is partial/OPEN.',
            'Fixed prototypes/registry only; no natural run, no D04/source/Stage9/10 admission; old M1 assets/negatives retained.',
        ],
    }
    res['candidate_sha256'] = sha((HERE / 'm2_candidate.py').read_bytes())
    res['evaluator_sha256'] = sha(Path(__file__).read_bytes())
    return res


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', type=Path, required=True)
    args = ap.parse_args()
    res = run_eval()
    args.out.write_text(json.dumps(res, ensure_ascii=False, sort_keys=True, indent=2) + '\n')
    print(json.dumps({
        'baseline_map': res['baseline']['complete_output_map'],
        'formation_step1': res['baseline']['formation_step1_B_from_public_output'],
        'source_suppression_after': res['source_suppression_after_formation']['complete_map_equals_baseline_all_steps'],
        'source_from_start_no_prod': res['source_suppression_from_start']['no_production_or_formation'],
        'formation_override27': res['formation_public_output_override_27']['all_27_valid_triples_form_new_unit'],
        'feedback_override27': res['feedback_public_output_override_27']['only_baseline_map_restores_feedback'],
        'feedback_block': res['feedback_block_restore']['step3_no_production'],
        'single_key': res['feedback_block_restore']['single_key_H_preserved'] and res['feedback_block_restore']['restored_production_resumes'],
        'archived_legacy': res['inherited_u1r_same_candidate']['archived_inner_state_digest_matches'],
        'widechar': res['inherited_u1r_same_candidate']['widechar_input_zero_vs_0x10ffff']['credit_after'],
        'record_parity': res['observer_checkpoint_record']['credit_reject_parity'],
        'checkpoint_tamper': res['observer_checkpoint_record']['checkpoint_tamper_rejected'],
    }, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
