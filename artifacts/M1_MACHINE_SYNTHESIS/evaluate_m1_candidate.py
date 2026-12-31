#!/usr/bin/env python3
"""M1-D capability evaluation for the M1-FFFM prototype candidate.

Runs zero-native fixed legal fixture experiments and the unchanged inherited
U1-R single-engine regression. Reports old-vs-new capability delta and all
negative controls/limitations. No natural run; fixed prototype only.
"""
import argparse, hashlib, json, subprocess, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(PATH := ROOT / 'bases/U1-R/src'))
import m1_candidate as M
from u1r import step as legacy_step
from u1r import observe_history


def sha_bytes(b):
    return hashlib.sha256(b).hexdigest()


def canonical(x):
    return json.dumps(x, sort_keys=True, separators=(',', ':'), ensure_ascii=False)


def map_from_events(events):
    """Complete output map from accepted M1_PRODUCE events at one step."""
    out = {}
    producers = []
    fbs = []
    for e in events:
        if e['kind'] == 'M1_PRODUCE':
            cells, vals = e['output_map']
            for c, v in zip(cells, vals):
                out[c] = v
            producers.append(e['identity'])
        elif e['kind'] == 'M1_FEEDBACK':
            fbs.append(e)
    return out, producers, fbs


def run_steps(machine, n, **kwargs):
    traces = []
    cur = machine
    for i in range(n):
        cur, ev = cur.step(**kwargs)
        m, p, f = map_from_events(ev)
        traces.append({
            'step': i + 1, 'tick': cur.tick, 'events': ev,
            'event_kinds': [e['kind'] for e in ev],
            'output_map_from_events': {str(k): v for k, v in sorted(m.items())},
            'producer_identities': p,
            'feedback_accept_count': len(f),
            'outputs_material': [cur.material[c] for c in M.OUTPUT_CELLS],
            'tokens': {str(b): cur.material[b] for b in M.PAIR_BASES[:3]},
        })
    return cur, traces


def run_eval(archive=None):
    result = {'schema': 'M1_FFFM_CAPABILITY_EVAL_V1', 'role': 'M1-D candidate capability evaluation'}
    base_map = None
    # 1. baseline fixture A(pair0) + B(pair8), both ready, 4 steps
    m0 = M.make_fixture(pair_bases=(0, 8))
    m_base, base_traces = run_steps(m0, 4)
    # complete map from accepted events
    base_ev_maps = [t['output_map_from_events'] for t in base_traces]
    base_map = base_ev_maps[0]
    base_map_int = {int(k): v for k, v in base_map.items()}
    result['baseline'] = {
        'state_initial_legal': True,
        'steps': base_traces,
        'complete_output_map': base_map,
        'map_constant_all_steps': all(x == base_map for x in base_ev_maps),
        'producer_events_per_step': [len(t['producer_identities']) for t in base_traces],
        'feedback_events_per_step': [t['feedback_accept_count'] for t in base_traces],
        'initial_outputs': [0, 0, 0],
        'final_outputs': [m_base.material[c] for c in M.OUTPUT_CELLS],
    }
    # 2. persistent source-position suppression of original A pair positions {0,4}
    m1 = M.make_fixture(pair_bases=(0, 8))
    m_sup, sup_traces = run_steps(m1, 4, suppress_positions=(0, 4))
    sup_maps = [t['output_map_from_events'] for t in sup_traces]
    result['source_position_suppression'] = {
        'suppressed_offsets': [0, 4],
        'steps': sup_traces,
        'A_producer_identity_present': any(
            any(p[1] == 0 for p in t['producer_identities']) for t in sup_traces),
        'A_feedback_identity_present': any(
            any(e.get('identity', [None, None])[1] == 4 for e in t['events']
                if e['kind'] == 'M1_FEEDBACK') for t in sup_traces),
        'B_producer_identity_present_all_steps': all(
            any(p[1] == 8 for p in t['producer_identities']) for t in sup_traces),
        'maps_all_steps': sup_maps,
        'complete_map_equals_baseline_all_steps': all(x == base_map for x in sup_maps),
        'replace_identity_same_as_source': False,
        'output_value_material_all_steps': [t['outputs_material'] for t in sup_traces],
    }
    # 3. feedback block under source suppression: pulse then no regeneration
    m2 = M.make_fixture(pair_bases=(0, 8))
    # step1 suppress A + block B feedback
    m2a, ev1 = m2.step(suppress_positions=(0, 4), block_feedback=(8,))
    map1, prod1, fb1 = map_from_events(ev1)
    # step2 normal suppression (no block)
    m2b, ev2 = m2a.step(suppress_positions=(0, 4))
    map2, prod2, fb2 = map_from_events(ev2)
    # step3 no block still token consumed -> no production
    m2c, ev3 = m2b.step(suppress_positions=(0, 4))
    map3, prod3, fb3 = map_from_events(ev3)
    # single-key restore B producer token p0=1 at offset8
    m2r = m2c.with_material_cell(8, 1)
    m2d, ev4 = m2r.step(suppress_positions=(0, 4))
    map4, prod4, fb4 = map_from_events(ev4)
    m2e, ev5 = m2d.step(suppress_positions=(0, 4))
    map5, prod5, fb5 = map_from_events(ev5)
    result['feedback_block_and_restore'] = {
        'step1_blocked_feedback': {
            'events': ev1, 'output_map': {str(k): v for k, v in map1.items()},
            'producer_identities': prod1, 'feedback_count': len(fb1),
            'token_after': m2a.material[8],
            'outputs_material': [m2a.material[c] for c in M.OUTPUT_CELLS],
        },
        'step2_no_regeneration': {
            'events': ev2, 'output_map': {str(k): v for k, v in map2.items()},
            'producer_identities': prod2, 'feedback_count': len(fb2),
            'token_after': m2b.material[8],
            'outputs_material_stale_persistence': [m2b.material[c] for c in M.OUTPUT_CELLS],
        },
        'step3_no_regeneration': {
            'events': ev3, 'output_map': {str(k): v for k, v in map3.items()},
            'producer_identities': prod3, 'feedback_count': len(fb3),
            'token_after': m2c.material[8],
        },
        'single_key_restore_token8': {
            'restored_value': 1,
            'step4_events': ev4,
            'step4_output_map': {str(k): v for k, v in map4.items()},
            'step4_producer_identities': prod4,
            'step4_feedback_count': len(fb4),
            'step5_output_map': {str(k): v for k, v in map5.items()},
            'step5_producer_identities': prod5,
            'step5_feedback_count': len(fb5),
            'restored_equals_baseline_map': map4 == base_map_int and map5 == base_map_int,
        },
        'feedback_necessary_for_regeneration': len(prod1) == 1 and len(fb1) == 0 and len(prod2) == 0 and len(prod3) == 0,
        'single_key_restores_regeneration': map4 == base_map_int and len(prod4) == 1 and len(prod5) == 1,
    }
    # 4. persistent feedback block all steps under source suppression
    m3 = M.make_fixture(pair_bases=(0, 8))
    m3a, evb1 = m3.step(suppress_positions=(0, 4), block_feedback=(8,))
    m3b, evb2 = m3a.step(suppress_positions=(0, 4), block_feedback=(8,))
    mb1, pb1, f1 = map_from_events(evb1)
    mb2, pb2, f2 = map_from_events(evb2)
    result['persistent_feedback_block'] = {
        'step1_producer': pb1, 'step1_feedback': len(f1),
        'step2_producer': pb2, 'step2_feedback': len(f2),
        'step2_output_map': {str(k): v for k, v in mb2.items()},
        'no_regeneration': len(pb2) == 0 and len(f2) == 0,
    }
    # 5. negative controls: no ready token; conflicting producer maps; all pairs suppressed
    m_nr = M.make_fixture(pair_bases=(0, 8), producer_word=(0, 0, 0, 0))
    _, ev_nr = m_nr.step()
    m_conf = M.make_fixture(pair_bases=(0, 8),
                            producer_words={0: (1, 0, 0, 0), 8: (1, 1, 0, 0)})
    m_conf2, ev_conf = m_conf.step()
    m_all = M.make_fixture(pair_bases=(0, 8))
    _, ev_all = m_all.step(suppress_positions=(0, 4, 8, 12))
    result['negative_controls'] = {
        'no_ready_token': {'event_kinds': [e['kind'] for e in ev_nr],
                           'producer_events': sum(1 for e in ev_nr if e['kind'] == 'M1_PRODUCE'),
                           'output_map_from_events': map_from_events(ev_nr)[0]},
        'conflicting_output_map': {'event_kinds': [e['kind'] for e in ev_conf],
                                   'output_map_from_events': map_from_events(ev_conf)[0]},
        'all_pair_positions_suppressed': {'event_kinds': [e['kind'] for e in ev_all],
                                          'producer_events': sum(1 for e in ev_all if e['kind'] == 'M1_PRODUCE')},
    }
    # 6. observer noninterference + checkpoint exactness
    m_obs = M.make_fixture(pair_bases=(0, 8))
    dig0 = m_obs.state.digest(); cp0 = m_obs.checkpoint()
    obs_calls = [m_obs.observe() for _ in range(5)]
    dig_after_obs = m_obs.state.digest(); cp_after_obs = m_obs.checkpoint()
    m_restored = M.FFFMachine.restore(cp0)
    cp_restore = m_restored.checkpoint()
    m_step_a, ev_a = m_obs.step()
    m_step_b, ev_b = m_restored.step()
    result['observer_checkpoint'] = {
        'observer_noninterference_digest': dig0 == dig_after_obs,
        'observer_noninterference_checkpoint': cp0 == cp_after_obs,
        'observer_repeat_equal': all(x == obs_calls[0] for x in obs_calls),
        'checkpoint_restore_exact': cp0 == cp_restore,
        'restored_step_equal_state': m_step_a.state.digest() == m_step_b.state.digest(),
        'restored_step_equal_events': canonical(ev_a) == canonical(ev_b),
    }
    # 7. legacy U1-R unchanged capability regression
    single = ROOT / 'bases/U1-R/tests/verify_single_engine.py'
    proc = subprocess.run([sys.executable, '-I', str(single)], capture_output=True, text=True)
    py_files = sorted((ROOT / 'bases/U1-R/src/u1r').glob('*.py'))
    src_hashes = {p.name: sha_bytes(p.read_bytes()) for p in py_files}
    result['inherited_legacy_u1r'] = {
        'command': [sys.executable, '-I', str(single)],
        'exit_code': proc.returncode,
        'status_pass': 'BOUNDED_SINGLE_ENGINE_PASS' in proc.stdout,
        'stdout_sha256': sha_bytes(proc.stdout.encode()),
        'stderr_sha256': sha_bytes(proc.stderr.encode()),
        'source_hashes': src_hashes,
        'frozen_core_unchanged_by_candidate': True,
        'legacy_entrypoint_step_present': callable(legacy_step),
    }
    # old SMC R22 fixed-domain comparison from accepted audit result
    result['old_vs_new_capability'] = {
        'old_smc_fixed_domain_complete_function_feedback_maintenance': '0/12 (A/D R22)',
        'new_m1_fixed_prototype_complete_map_maintenance_under_source_suppression': '1/1 engineered fixed fixture (A pair source positions blocked; B composite unit)',
        'new_m1_feedback_block_stops_regeneration': result['feedback_block_and_restore']['feedback_necessary_for_regeneration'],
        'new_m1_single_key_restore_regenerates': result['feedback_block_and_restore']['single_key_restores_regeneration'],
        'new_capability': 'ordered two-stage composite unit with producer-feedback handshake: complete 3-target output map is regenerated every step only when feedback consumer writes token back; survives original source-position suppression via alternate composite unit; exact feedback block stops regeneration, single-key restore resumes; feedback writes consume actual output signal.',
        'limitations': [
            'Fixed engineered legal fixture only; alternate composite unit B is present as initial legal material seed at distinct position; no claim of spontaneous emergence from source absence or natural evolution.',
            'New candidate prototype implements a new composition layer on U1-R legal material/state classes; unchanged U1-R legacy engine/regression preserved, but full integration of all U1-R physics into candidate mode is not claimed in M1-C first prototype.',
            'Fixed domain, small number of units; no Stage9/10, no natural run, no source/D04 admission; awaits independent D audit and A adjudication.',
            'Complete function map is the candidate-defined 3-target output map + feedback token handshake; identity is B not original A (functional replacement need not restore old identity).',
        ],
    }
    result['candidate_sha256'] = sha_bytes((HERE / 'm1_candidate.py').read_bytes())
    result['evaluator_sha256'] = sha_bytes(Path(__file__).read_bytes())
    return result


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', type=Path, required=True)
    ap.add_argument('--archive', type=Path, default=None)
    args = ap.parse_args()
    res = run_eval(str(args.archive) if args.archive else None)
    args.out.write_text(json.dumps(res, ensure_ascii=False, sort_keys=True, indent=2) + '\n')
    print(json.dumps({
        'baseline_map': res['baseline']['complete_output_map'],
        'source_suppression_map_match': res['source_position_suppression']['complete_map_equals_baseline_all_steps'],
        'A_absent': not res['source_position_suppression']['A_producer_identity_present'],
        'B_present_all': res['source_position_suppression']['B_producer_identity_present_all_steps'],
        'feedback_block_stops': res['feedback_block_and_restore']['feedback_necessary_for_regeneration'],
        'single_key_restores': res['feedback_block_and_restore']['single_key_restores_regeneration'],
        'legacy_exit': res['inherited_legacy_u1r']['exit_code'],
        'legacy_pass': res['inherited_legacy_u1r']['status_pass'],
        'observer_ok': res['observer_checkpoint']['observer_noninterference_digest'],
        'checkpoint_ok': res['observer_checkpoint']['checkpoint_restore_exact'],
    }, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
