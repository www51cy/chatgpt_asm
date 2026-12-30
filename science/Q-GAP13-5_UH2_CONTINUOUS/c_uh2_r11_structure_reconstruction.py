#!/usr/bin/env python3
"""R11 zero-native minimal-unit composition structure reconstruction dossier.

Synthesizes certified D R10 / R9 evidence into structural constraints, token
instances and candidate architecture hypotheses for the next composition law.
Does not execute any machine transition and does not claim candidate validation.
"""
import argparse, collections, gzip, hashlib, json, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]

D_R10_GZ_SHA = '5d32e1c671359efefc397fc3d9a7a631b0169c4daad6ce1bff001087e5e92ad8'
D_R10_RAW_SHA = '614060757af2b4e32ad02e02d3601210a1fca33c7f3f40f3d92ac0848839312c'
D_R10_GUARD_SHA = 'e0ef9a82984a91239b94db18effc624bf0656d9c316504d92d5333b176bbab71'
D_R10_REPORT_SHA = '6223ebad35b3f49e10d69206e1d26bdb5e31ae5c887f1739f29b9a94ecaa02ec'
A_MANIFEST_SHA = '9a4896d46032589a99c0b19ec0053628ea6e2e1a4e16ddf074bf6f88d8ddb864'


def sha(b):
    return hashlib.sha256(b).hexdigest()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--d-r10-gz', type=Path, default=HERE / 'd_r10_mechanism_result.json.gz')
    ap.add_argument('--d-guard', type=Path, default=HERE / 'd_r10_guard_probe_result.json')
    ap.add_argument('--d-report', type=Path, default=HERE / 'D_UH2_MCL1_R10_MECHANISM_CLOSURE_AUDIT.md')
    ap.add_argument('--manifest', type=Path, default=HERE / 'UH2_ORIGIN200_MINIMAL_COMPOSITION_REQUIREMENTS_V1.json')
    ap.add_argument('--out', type=Path, required=True)
    args = ap.parse_args()
    if sha(args.d_r10_gz.read_bytes()) != D_R10_GZ_SHA:
        raise RuntimeError('D R10 gz SHA mismatch')
    raw = gzip.decompress(args.d_r10_gz.read_bytes())
    if sha(raw) != D_R10_RAW_SHA:
        raise RuntimeError('D R10 raw SHA mismatch')
    if sha(args.d_guard.read_bytes()) != D_R10_GUARD_SHA:
        raise RuntimeError('D R10 guard SHA mismatch')
    if sha(args.d_report.read_bytes()) != D_R10_REPORT_SHA:
        raise RuntimeError('D R10 report SHA mismatch')
    if sha(args.manifest.read_bytes()) != A_MANIFEST_SHA:
        raise RuntimeError('manifest SHA mismatch')
    D = json.loads(raw)
    G = json.loads(args.d_guard.read_bytes())
    M = json.loads(args.manifest.read_bytes())

    # 1. Extract structural constraints from certified D R10 result.
    pairs = D['pairs']
    initial_holes = sorted({int(p['initial_holes']) for p in pairs})
    end_f = sorted({int(p['end_holes']) for p in pairs if p['branch'] == 'F'})
    end_c = sorted({int(p['end_holes']) for p in pairs if p['branch'] == 'C'})
    windows = []
    for t in D['targets']:
        fixture = int(t['fixture'])
        key = t['key']
        for b in ('F', 'C'):
            for w in t['branches'][b]['windows']:
                if w.get('complete_word'):
                    windows.append({'fixture': fixture, 'target_key': key, 'branch': b,
                                    'step': int(w['step']), 'word_start': int(w['word_start']),
                                    'word': [int(x) for x in w['word']], 'value': int(w['value']),
                                    'child_status': int(w['child_status'])})
    # unique candidate/frozen t+3 windows (window identity fixture,branch,word_start)
    def window_identity_set(step_offset=3, branch=None):
        s = {}
        for x in windows:
            if branch is not None and x['branch'] != branch:
                continue
            # target windows recorded at t+3 and t+6; use per-fixture step = fixture+3
            if x['step'] != x['fixture'] + step_offset:
                continue
            s[(x['fixture'], x['branch'], x['word_start'])] = x['word']
        return s
    cand_t3 = window_identity_set(3, 'C')
    frozen_t3 = window_identity_set(3, 'F')
    frozen_window_ids = {(k[0], k[2]) for k in frozen_t3}
    new_t3 = {k: v for k, v in cand_t3.items() if (k[0], k[2]) not in frozen_window_ids}
    # 2. Guard-path tokens from D guard probe.
    guard_cases = []
    for c in G['cases']:
        guard_cases.append({
            'f11': int(c['f11']), 'read_child_material_keys': int(c['read_child_material_keys']),
            'first_hole': [int(x) for x in c['first_hole']],
            'offered': bool(c['offered']), 'reason': c['reason'],
            'consumed_child_keys': [[int(k[0]), int(k[1])] for k, v in c['consumed'] if k[0] == 1],
        })
    # 3. Supply/version accounting from D target writer records.
    supply = collections.Counter()
    target_changes = {'F': set(), 'C': set()}
    for t in D['targets']:
        fixture = int(t['fixture'])
        for b in ('F', 'C'):
            br = t['branches'][b]
            for w in br['writers']:
                supply[b + '_writers'] += 1
                if w['changed']:
                    supply[b + '_changed_writer_occurrences'] += 1
                    target_changes[b].add((fixture, tuple(t['key'])))
                if w['R0_effective_origin_in_fixture'] is None:
                    supply[b + '_origin_unknown'] += 1
                else:
                    supply[b + '_origin_visible_in_fixture'] += 1
                if w.get('other_written_keys'):
                    supply[b + '_writers_with_other_keys'] += 1
            for g in br.get('failed_attempt_GET', []):
                supply[b + '_failed_guard_target_GET'] += 1
    # 4. Mechanism chain evidence matrix from D/R10 accepted audit results.
    seal_by_branch = collections.Counter()
    all_child_s1 = True
    for p in pairs:
        for tl in p['timeline']:
            seal_by_branch[p['branch']] += len(tl.get('seal_failed', []))
            if 'child_status' in tl and any(int(x) != 1 for x in tl['child_status']):
                all_child_s1 = False
    chain_evidence = {
        'material_formation_targets': {'F': len(target_changes['F']), 'C': len(target_changes['C'])},
        'accepted_R0_target_writes': D['totals']['target_actual_R0_writes'],
        'visible_effective_R0_origin_writes': supply['F_origin_visible_in_fixture'] + supply['C_origin_visible_in_fixture'],
        'pre_window_unknown_R0_origin_writes': supply['F_origin_unknown'] + supply['C_origin_unknown'],
        'complete_words_t3_candidate': {f'{k[0]}:{k[1]}:{k[2]}': v for k, v in sorted(cand_t3.items())},
        'complete_words_t3_frozen': {f'{k[0]}:{k[1]}:{k[2]}': v for k, v in sorted(frozen_t3.items())},
        'complete_words_t3_new_vs_frozen': {f'{k[0]}:{k[1]}:{k[2]}': v for k, v in sorted(new_t3.items())},
        'complete_words_executed': 0,
        'guard_failure_attempts': {'F': int(seal_by_branch['F']), 'C': int(seal_by_branch['C']), 'total': int(D['totals']['derive_seal-guard'])},
        'child_status_post_all_S1': all_child_s1,
        'failed_guard_target_GET': {'F': supply['F_failed_guard_target_GET'], 'C': supply['C_failed_guard_target_GET']},
        'child_active_states': int(D['totals']['child_active_post'] + D['totals']['child_active_pre'] + D['totals']['child_active_prerel']),
        'actor1_offered': int(D['totals']['actor1_offered']),
        'holes_initial': initial_holes, 'holes_end_frozen': end_f, 'holes_end_candidate': end_c,
        'full_birth_requires': 92,
    }

    # 5. Candidate structure axes and hypotheses (design only; not validated).
    four_questions = [
        'Q1_how_ordinary_historical_material_forms_consumable_rules',
        'Q2_how_local_material_production_changes_generation_conditions',
        'Q3_how_formed_mechanism_participates_successor_processing',
        'Q4_how_effective_processing_maintains_recombines_reproduces',
    ]
    candidates = [
        {
            'id': 'CPR_condition_prefix_rule_layer',
            'name': 'Guard-Prefix Condition Rule Layer',
            'principle': 'Expose deterministic local condition token from material occupancy/guard prefix (prefix length, first hole, checked material words) without lowering the frozen birth/SEAL guard; token can parameterize or gate a bounded set of existing composition choices.',
            'answers': {
                'Q1': 'ordinary material fills change prefix word -> emits condition token; token is read as rule/condition, not just barrier',
                'Q2': 'prefix length/first-hole token directly changes generation-condition checking and eligible composition choices',
                'Q3': 'token must be consumed by non-self relation/control decision causing committed output change beyond activation',
                'Q4': 'new writes create next prefix/complete word; lineage/next-unit tokens inherit/restructure condition progression',
            },
            'preserves': ['frozen birth/SEAL guard', 'legal ternary material table', 'strict World/HistoryWorld state domain', '60-cell historical local production regression'],
            'new_physics_required': ['token read/write interface into composition; no change to frozen base in zero-native prototype'],
            'falsifiable_tests': [
                'use fixed guard token 5448 f11: f11=0/1/2 read7/first_hole15 vs HOLE read3/first_hole11; require token consumed by a real relation and changes non-target committed processing',
                'reject if token is external selection, if birth guard semantics changed, or if only target/guard path changes without accepted output',
            ],
        },
        {
            'id': 'CWR_complete_window_rule_coupling',
            'name': 'Complete-Window Rule Coupling',
            'principle': 'A complete non-hole 4-cell material word in an allocated/produced unit becomes an addressable local rule token for the owning/parent composer; full birth remains unchanged. No fixed 92-grid requirement for rule token existence.',
            'answers': {
                'Q1': 'four-cell words are minimal rule units when non-hole; ordinary writes complete a word and thereby create a rule',
                'Q2': 'new complete words (e.g. 5448 new unique window) alter offered/control parameterization of subsequent composition/guard checks',
                'Q3': 'rule token read must change non-target accepted writes or successor production; current complete words are not executed (0/4) -> direct negative target',
                'Q4': 'word tokens can be copied/recombined/extended by material writes into successor/other units; reproduction measured by new executable tokens, not birth alone',
            },
            'preserves': ['legal ternary table composition', 'strict legal state interface', '60-cell historical local production regression as inert baseline when no token consumed'],
            'new_physics_required': ['token→request/control interface; explicit rule read and commit semantics'],
            'falsifiable_tests': [
                'candidate t+3 complete words: 5448 word_start9 [0,0,1,0]; 24402 [1,1,0,2]; 36592 [0,0,2,2]; 37016 [2,1,2,2]; require at least one real non-self rule/supply GET and non-target accepted output change',
                'all four words currently child_status1/actor1 offered0; reject claim if implementation only reads metadata, increases fill counts, or bypasses strict state validation',
            ],
        },
        {
            'id': 'RLC_rule_lineage_composition',
            'name': 'Rule-Lineage / Unit Redesign (not fixed 92-grid)',
            'principle': 'Reconstruct minimal unit as a lineage of formed rule words/condition tokens rather than a single 92-cell slot with full-coverage birth gate; unit inheritance composes parent-produced words and child material; frozen 92-grid remains only regression reference, not universal structure.',
            'answers': {
                'Q1': 'rule word formation is the unit of content; historical material resolved into explicit rule-word lineage',
                'Q2': 'local production changes parent/lineage token set and next-unit generation conditions directly',
                'Q3': 'formed rules are read by successor unit processing and alter committed production',
                'Q4': 'lineage passes formed words/conditions to descendants, recombines them, and produces new executable words (actual mechanism reproduction)',
            },
            'preserves': ['strict state interface', 'legal ternary table semantics', '60-cell production correspondence as external regression target, not fixed next-machine grid'],
            'new_physics_required': ['new state/unit/lineage representation and rule-word execution layer; separate A/D authorization before any natural run'],
            'falsifiable_tests': [
                'define small legal fixed fixture with parent token formation -> child/parent processing -> new token reproduction; require C1-C6 layered evidence',
                'reject if it merely renames slots, depends on external target choice, or fails to preserve 60-cell functional regression correspondence',
            ],
        },
    ]
    recommended = {
        'scaffold_id': 'MUSC-1_Local_Token_Coupling_SCAFFOLD',
        'composition': 'Start from CPR + CWR layered design; RLC is the broader structure axis if fixed-slot/92-cell structures fail regression or mechanism chain.',
        'why': 'CPR/CWR directly inherit observed guard-prefix and completed-word material evidence without lowering birth guard; they provide concrete, small falsifiable fixtures; RLC remains fallback if next-unit lineage requires state redesign.',
        'status': 'PROPOSED_ONLY_NOT_IMPLEMENTED_NOT_VALIDATED',
        'first_legal_fixture_seeds': {
            'guard_prefix': {'fixture': 5448, 'step': 5450, 'branch': 'C', 'relation': [0, 24], 'f11_paths': guard_cases},
            'complete_words_t3_candidate': {f'{k[0]}:{k[1]}:{k[2]}': v for k, v in sorted(cand_t3.items())},
            'frozen_regression': '60-cell historical local production regression + legal material table must remain pass',
        },
        'required_acceptance_layers': ['material formation', 'complete word/window formation', 'condition participation (guard GET)',
                                       'real rule/supply GET (non-self)', 'committed non-target execution change',
                                       'successor processing', 'actual inheritable reproduction/again production'],
        'provenance_and_cost_post_selection': [
            'bind external trusted production commit/root/manifest/CLOSE anchors; reject self-consistent forged archive',
            'full path cost including all offered O*D masks, actual storage, tape validation/authenticated reuse, helper internals',
        ],
        'authorization': {'natural_run_authorized': False, 'ready_to_run': False, 'stage9_passed': False, 'stage10_passed': False},
    }
    out = {
        'schema': 'C_UH2_R11_STRUCTURE_RECONSTRUCTION_V1',
        'role': 'B/C R11 zero-native structure reconstruction dossier; pending independent D audit and A adjudication',
        'inputs': {'d_r10_mechanism_gz_sha256': D_R10_GZ_SHA,
                   'd_r10_mechanism_uncompressed_sha256': D_R10_RAW_SHA,
                   'd_r10_guard_probe_sha256': D_R10_GUARD_SHA,
                   'd_r10_report_sha256': D_R10_REPORT_SHA,
                   'a_r11_manifest_sha256': A_MANIFEST_SHA},
        'structural_constraints_from_certified_evidence': {
            'fixed_fixtures': sorted({int(p['fixture']) for p in pairs}),
            'branch_pairs': len(pairs),
            'initial_holes_range': [min(initial_holes), max(initial_holes)],
            'frozen_end_holes_range': [min(end_f), max(end_f)],
            'candidate_end_holes_range': [min(end_c), max(end_c)],
            'full_birth_requires_holes': 0,
            'complete_word_windows_t3_candidate_count': len(cand_t3),
            'complete_word_windows_t3_frozen_count': len(frozen_t3),
            'new_complete_windows_vs_frozen': len(new_t3),
            'guard_probe_cases': guard_cases,
            'supply_origin': dict(supply),
            'chain_evidence': chain_evidence,
        },
        'four_questions': four_questions,
        'candidate_structure_hypotheses': candidates,
        'recommended_scaffold': recommended,
        'boundary': [
            'zero-native evidence synthesis and design proposal; no new machine transition or natural run',
            'proposed structures are not implemented/validated candidates; no claim of effective function or birth',
            'C1-C6 are layered research targets, not universal boolean verifier; no fixed 92-cell/3-slot universal structure',
            'source authentication and D04 closure deferred until a next candidate is selected; 60-cell regression/material table/strict state interface retained',
        ],
    }
    args.out.write_text(json.dumps(out, ensure_ascii=False, sort_keys=True, indent=2) + '\n')
    print(json.dumps({
        'constraints': out['structural_constraints_from_certified_evidence'],
        'recommended': recommended['scaffold_id'], 'candidate_ids': [x['id'] for x in candidates],
    }, ensure_ascii=False, sort_keys=True, indent=2))


if __name__ == '__main__':
    main()
