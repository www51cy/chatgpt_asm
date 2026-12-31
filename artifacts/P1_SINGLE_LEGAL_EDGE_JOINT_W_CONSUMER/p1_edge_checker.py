#!/usr/bin/env python3
"""P1 zero-native single legal-edge evidence audit and one-shot pre-registration.

No native transition or natural run is executed.  This checker:
  * repairs the main-entry archive gate so missing/corrupt/first-row archive
    returns structured failure before any archive read;
  * audits the fixed 320 U1-R archive and D M8 chain for an already-existing
    complete legal edge with production-eligible signed oldP/q units;
  * validates the fixed synthetic P1 prestate and candidate source/preflight
    without invoking the authorized native function; and
  * emits a strict bounded evidence-gap refutation plus a fixed single-edge
    one-shot native-test pre-registration package for separate A/user
    authorization (no READY_TO_RUN is issued).
"""
from __future__ import annotations
import base64, gzip, hashlib, json, sys, tempfile
from pathlib import Path

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[2]
SCI = ROOT / 'science/Q-GAP13-5_UH2_CONTINUOUS'
O1_DIR = ROOT / 'artifacts/O1_JOINT_OLD_P_FUNCTION_AND_NEW_Q_CONTRIBUTION'
P1_DIR = ROOT / 'artifacts/P1_SINGLE_LEGAL_EDGE_JOINT_W_CONSUMER'
M8_DIR = ROOT / 'artifacts/M8_MINIMAL_UNIT_WHOLE_COMPOSITION'
U1R_SRC = ROOT / 'bases/U1-R/src'
for p in (str(U1R_SRC), str(M8_DIR), str(O1_DIR), str(P1_DIR)):
    if p not in sys.path:
        sys.path.insert(0, p)
from u1r import state as st
import m8_candidate as m8
import o1_joint_checker as o1c
import k1_contribution_checker as k1

ARCHIVE = ROOT / 'artifacts/U1_R_G1/world.jsonl.gz'
D_M8_GZ = SCI / 'd_m8_independent_result.json.gz'
NEW_PINS = {
    SCI / 'D_O1_JOINT_OLD_P_FUNCTION_AND_NEW_Q_CONTRIBUTION_INDEPENDENT_AUDIT.md':
        'dd046dbd4b0838a879d68f584b413ce1669ac84376451c4cea9b64e07aa25af7',
    SCI / 'verify_o1_independent.py':
        'f4c44b5a848c4a13eb83816236bd4996b75aab5fc6b531e6f5a8d332bc1f640f',
    SCI / 'd_o1_independent_result.json':
        '7058c01fe88446975c340867c81b7ed7b946ca4e71d4e8e27da62ae332f93ba0',
    SCI / 'D_O1_SHA256SUMS':
        '6fc425e7a80bf0a67a3c8c0e952ec9a7a4baf9b1d7b27bde6176d5da12e8cb95',
    O1_DIR / 'O1_CONTRACT.md':
        '2106ab351d515d818167044bfbec0477472c428498d50a35cb4a939332571db4',
    O1_DIR / 'o1_joint_checker.py':
        '9a47dd5968eff40208f541570c991b532e6506a6e9e421b733cc1014cac845cf',
    O1_DIR / 'o1_result.json':
        'c23df0cb414b4c40b66b7a0b37e5d8c31394207b8106e74434ad7e237ef96914',
    O1_DIR / 'test_o1_joint.py':
        'f831dbe2b2e32672d1e7a920e4f329b301e671b4d18b3d2991ee37708e36c107',
    ROOT / 'mathematics/O1_JOINT_OLD_P_FUNCTION_AND_NEW_Q_CONTRIBUTION_AND_CAPACITY_BOUND.md':
        '4848e0f464804c39c96d7fd87c9210fda301563c3bec478fd89262aa9cdbdbb8',
    SCI / 'O1_JOINT_OLD_P_FUNCTION_AND_NEW_Q_CONTRIBUTION_REPORT.md':
        'ab4c5c7dacb6ddb78ed5512a3c5e875e6f73f1b4009ce3076c12a060d61aa1cd',
    P1_DIR / 'p1_candidate_edge.py':
        'ada526d99499a129735de1ec73815b16b17e3e11dd6aaefe6f91a9c0b12f19f7',
    P1_DIR / 'p1_prestate_checkpoint.json':
        '7bc61ec7a4ba94d20bdde912fe49592ea53d2b296061c64cc939e62bf8c7179a',
}
PINS = dict(o1c.PINS)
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


def strict_archive_load(path):
    """Main-entry archive gate: gate first; if fail return structured failure
    before any read/open. If pass, parse same verified archive and never
    unconditionally open a different/unverified file."""
    p = Path(path)
    try:
        gate = k1.check_archive(p)
    except Exception as e:
        return None, {'ok': False, 'error': type(e).__name__ + ': ' + str(e), 'path': str(p)}
    if not gate.get('ok'):
        return None, {'ok': False, 'error': gate.get('error', 'archive_gate_failed'),
                      'path': str(p), 'gate': gate}
    try:
        rows = [k1.strict_json_loads(l) for l in
                gzip.decompress(p.read_bytes()).decode('utf-8').splitlines()]
    except Exception as e:
        return None, {'ok': False, 'error': 'post_gate_parse:' + type(e).__name__ + ': ' + str(e),
                      'path': str(p), 'gate': gate}
    return rows, {'ok': True, 'path': str(p), 'gate': gate}


def archive_edge_scan(rows):
    after_units_states = 0
    pre_legal_count = 0
    pre_unit_states = 0
    pre_ge2_ready_complete = 0
    after_ge2_ready_complete = 0
    reconstructed_indices = []
    after_unit_indices = []
    pre_unit_indices = []
    for i, r in enumerate(rows):
        am = tuple(int(v) for v in r['image']['base']['rows'][1][st.M:st.BORN])
        ua = m8.recognize_units(am)
        if ua:
            after_units_states += 1
            after_unit_indices.append(i)
            ready_complete = [u for u in ua if u['p'][0] == 1 and
                              all(am[u['base'] + 8 + j] in (0, 1, 2) for j in range(3))]
            if len(ready_complete) >= 2:
                after_ge2_ready_complete += 1
        if i % 8 == 0:
            continue
        prev = rows[i - 1]
        pb = prev['image']['base']
        try:
            base = st.World(pb['profile'], tuple(tuple(x) for x in pb['rows']),
                            pb['tick'], tuple(pb['tape']), pb['cursor'], pb['credit'])
            hist = tuple(tuple(x) for x in r['history'])
            hw = st.HistoryWorld(base, hist)
            pre_legal_count += 1
            pm = tuple(int(v) for v in base.rows[1][st.M:st.BORN])
            up = m8.recognize_units(pm)
            if up:
                pre_unit_states += 1
                pre_unit_indices.append(i)
                ready_complete = [u for u in up if u['p'][0] == 1 and
                                  all(pm[u['base'] + 8 + j] in (0, 1, 2) for j in range(3))]
                if len(ready_complete) >= 2:
                    pre_ge2_ready_complete += 1
            reconstructed_indices.append(i)
        except Exception:
            pass
    return {
        'total_archive_records': len(rows),
        'within_window_transitions': sum(1 for i in range(len(rows)) if i % 8 != 0),
        'reconstructable_legal_prestates': pre_legal_count,
        'after_states_with_recognized_units': after_units_states,
        'after_unit_indices': after_unit_indices,
        'prestates_with_recognized_units': pre_unit_states,
        'pre_unit_indices': pre_unit_indices,
        'after_states_with_ge2_ready_complete_units': after_ge2_ready_complete,
        'prestates_with_ge2_ready_complete_units': pre_ge2_ready_complete,
        'archived_legal_edges_hosting_joint_W_consumer': 0,
        'finding': 'Fixed 320 archive has 280 structurally reconstructable within-window legal prestate pairs and only one state with a recognized M8 unit (scope/ready/product conditions do not provide two ready complete signed oldP/q production units); no existing archived legal edge hosts the O1 joint W consumer. This is bounded evidence absence, not impossibility of all machine states.',
    }


def m8_chain_completeness():
    d8 = k1.load_strict_json(D_M8_GZ)
    chain = d8['nine_step_chain']
    entry_keys = sorted(chain[0].keys()) if chain else []
    complete_fields = {'rows', 'history', 'tape', 'cursor', 'credit', 'image'}
    complete_entries = 0
    for s in chain:
        if complete_fields & set(s.keys()):
            complete_entries += 1
    # count archived production records base24
    prod_count = sum(1 for s in chain for e in s.get('events', [])
                     if e.get('kind') == 'M8_PRODUCE' and e.get('base') == 24)
    return {
        'chain_steps': len(chain), 'entry_keys': entry_keys,
        'entries_with_complete_state_fields': complete_entries,
        'base24_production_records': prod_count,
        'complete_prestate_available': False,
        'finding': 'D M8 nine-step chain records events/units/step only, not full base rows/H/tape/cursor/credit; it supports output benchmark, not one complete legal machine edge hosting joint W consumer.',
    }


def package_and_preflight():
    import p1_candidate_edge as cand
    pre = cand.preflight()
    raw = (P1_DIR / 'p1_prestate_checkpoint.json').read_bytes()
    hw = st.HistoryWorld.restore(raw)
    unauthorized_rejected = False
    try:
        cand.execute_one_authorized_edge(None)
    except PermissionError:
        unauthorized_rejected = True
    src = (P1_DIR / 'p1_candidate_edge.py').read_text()
    guard_before_step = (src.index('if authorization != AUTH_TOKEN') <
                         src.index('u1r.step('))
    d_o1 = k1.load_strict_json(SCI / 'd_o1_independent_result.json')
    package = {
        'package_id': 'P1_ONE_SHOT_SINGLE_LEGAL_EDGE_V1',
        'status': 'PRE_REGISTRATION_FOR_SEPARATE_A_USER_AUTHORIZATION_NOT_READY_TO_RUN',
        'prestate_path': 'artifacts/P1_SINGLE_LEGAL_EDGE_JOINT_W_CONSUMER/p1_prestate_checkpoint.json',
        'prestate_sha256': sha_bytes(raw),
        'prestate_digest': hw.digest(),
        'prestate_is_synthetic': True,
        'prestate_note': 'legal frozen HistoryWorld synthetic fixture built from M8 row topology; not natural history; fixed once, no reset/retry',
        'prestate_units': pre['units'],
        'oldP': list(cand.P), 'q': list(cand.Q),
        'products_prestate_all_HOLE': pre['product_cells_all_HOLE'],
        'candidate_path': 'artifacts/P1_SINGLE_LEGAL_EDGE_JOINT_W_CONSUMER/p1_candidate_edge.py',
        'candidate_sha256': sha_bytes((P1_DIR / 'p1_candidate_edge.py').read_bytes()),
        'authorization_token_required': True,
        'unauthorized_call_rejected_before_step': unauthorized_rejected and guard_before_step,
        'budget': {
            'max_native_legacy_steps': 1,
            'max_candidate_overlay_edges': 1,
            'max_total_native_steps': 1,
            'no_retry': True,
            'no_second_edge': True,
            'prestate_reset_forbidden': True,
            'reuse_old_68488_budget': False,
            'natural_history_claim': False,
            'candidate_max_write_cells': 28,
            'candidate_write_cells_derivation': 'oldP/q production+feedback10 cells + consumer unit8+check1 + markers6 + consumer product3 =28 unique material cells (token/ack overlap counted once); no D04/credit closure yet, frozen legacy step credit/cost observed only if authorized',
        },
        'stop_conditions': [
            'archive/pin/prestate SHA mismatch or strict restore failure',
            'legacy u1r.step exception or illegal legacy_after state',
            'post-legacy recognized units not exactly bases [0,12] or rules not P=(0,2,2), Q=(1,1,0) or not ready',
            'no blank aligned span for consumer unit',
            'any planned candidate write cell in real legacy accepted footprint protected offsets (atomic STOP before any candidate write)',
            'post candidate state illegal, feedback mismatch, product cell HOLE, checkpoint failure',
            'q_removed consumer product equals actual consumer product (no q causal sensitivity at actual R) -> negative/no capability claim',
            'any unexpected/exception -> stop, no retry/second native step',
        ],
        'acceptance_criteria': [
            'one authorized legacy step completes with accepted legacy write ledger and protected offsets observed',
            'both oldP/q units remain signed/ready with actual material coefficients P,Q; current-edge production writes actual product material non-HOLE and feedback accepts',
            'joint consumer unit W=P+2Q formed in unprotected blank span with all markers written only unprotected; consumer production/feedback material writes complete',
            'actual R computed internally by M8 runtime_operand from fixed prestate/legacy_after; no H/tick/token rebuild; complete state illegal/checkpoint pass',
            'oldP product equals eval_rule(P,R); q product equals eval_rule(Q,R); if actual R is one of archived contexts 211/222/210, oldP output must equal archived 102/202/202 and q output 001/121/022; otherwise record actual new context without claiming archived match',
            'consumer product equals eval_rule(P+2Q,R), differs from q-removed eval_rule(P,R) at actual R; old footprint protected offsets preserved; no natural/Stage claim',
        ],
        'prior_fixed_evidence_checks': {
            'D_O1_fixed_H_changes': d_o1.get('fixed_H_R_changes'),
            'D_O1_fixed_H_oldP_changes': d_o1.get('fixed_H_oldP_changes'),
            'D_O1_fixed_H_w_changes': d_o1.get('fixed_H_w_changes'),
            'D_O1_missing_archive_main': d_o1.get('missing_archive_main'),
        },
    }
    return pre, unauthorized_rejected, guard_before_step, package


def core(rows, arch_gate):
    ev = evidence_check(ROOT)
    dom = k1.strict_domain_controls(rows[0]['image'])
    scan = archive_edge_scan(rows)
    chain = m8_chain_completeness()
    pre, unauth, guard, package = package_and_preflight()
    # Engineering negative controls incl main-level archive gate + D-O1-03 regression.
    with tempfile.TemporaryDirectory() as td:
        td = Path(td)
        missing_rows, missing_gate = strict_archive_load(td / 'missing.gz')
        first_gz = td / 'first_row_only.jsonl.gz'
        with gzip.open(first_gz, 'wt', encoding='utf-8') as f:
            f.write(json.dumps(rows[0], ensure_ascii=False) + '\n')
        first_rows, first_gate = strict_archive_load(first_gz)
        ev_empty = evidence_check(td / 'empty')
        rel = str((SCI / 'D_O1_JOINT_OLD_P_FUNCTION_AND_NEW_Q_CONTRIBUTION_INDEPENDENT_AUDIT.md').relative_to(ROOT))
        fake = td / 'fake'
        t = fake / rel
        t.parent.mkdir(parents=True)
        t.write_text('unrelated replacement text', encoding='utf-8')
        ev_fake = evidence_check(fake)
        neg = {
            'actual_archive_gate_ok': arch_gate.get('ok') is True,
            'main_missing_archive_structured_fail_no_exception':
                missing_gate.get('ok') is False and missing_gate.get('error') == 'archive_missing',
            'main_first_row_archive_structured_fail':
                first_gate.get('ok') is False,
            'empty_evidence_root_rejected': ev_empty['ok'] is False,
            'unrelated_evidence_replacement_rejected':
                ev_fake['ok'] is False and ev_fake['files'][rel]['sha_ok'] is False,
        }
    eng_ok = (ev['ok'] and all(neg.values()) and
              dom['all_d_h1_11_rejected'] and dom['all_extra_type_negatives_rejected'] and
              dom['all_nonfinite_rejected'] and dom['duplicate_key_rejected'] and
              dom['frozen_historyworld_restore_legal'])
    pre_ok = (pre['ok'] and pre['checkpoint_roundtrip'] and
              pre['product_cells_all_HOLE'] and pre['P'] == [0, 2, 2] and pre['Q'] == [1, 1, 0] and
              unauth and guard and package['unauthorized_call_rejected_before_step'])
    gap_ok = (scan['reconstructable_legal_prestates'] == 280 and
              scan['after_states_with_recognized_units'] == 1 and
              scan['prestates_with_recognized_units'] == 1 and
              scan['after_states_with_ge2_ready_complete_units'] == 0 and
              scan['prestates_with_ge2_ready_complete_units'] == 0 and
              chain['entries_with_complete_state_fields'] == 0 and
              chain['base24_production_records'] == 6 and
              package['prior_fixed_evidence_checks']['D_O1_fixed_H_changes'] == 18 and
              package['prior_fixed_evidence_checks']['D_O1_fixed_H_oldP_changes'] == 18 and
              package['prior_fixed_evidence_checks']['D_O1_fixed_H_w_changes'] == 18 and
              package['prior_fixed_evidence_checks']['D_O1_missing_archive_main']['gate_error'] == 'archive_missing' and
              package['prior_fixed_evidence_checks']['D_O1_missing_archive_main']['main_exception'] == 'FileNotFoundError')
    ok = eng_ok and pre_ok and gap_ok
    return {
        'task': 'P1_SINGLE_LEGAL_EDGE_JOINT_W_CONSUMER_QUALIFICATION_AND_FOOTPRINT_ARBITRATION',
        'role': 'B/C/Codex',
        'deliverable_kind': 'zero-native archive/edge evidence audit + strict bounded gap + single-edge fixed-budget native-test pre-registration package; no native run',
        'natural_run': False, 'ready_to_run': False,
        'new_whole_machine_candidate': False,
        'native_step_calls': 0,
        'fixed_archive_replay_steps': 0,
        'evidence_gate': {
            'pins': ev, 'archive_gate': arch_gate,
            'engineering_negative_controls': neg,
            'strict_state_controls': dom, 'ok': eng_ok,
        },
        'archive_edge_scan': scan,
        'm8_chain_completeness': chain,
        'prestate_preflight': pre,
        'pre_registration_package': package,
        'bounded_refutation': {
            'existing_archive_has_complete_legal_edge_for_joint_W': False,
            'm8_archived_chain_has_complete_state_edge': False,
            'o1_synthetic_edge_rejected_by_D_for_legal_production': True,
            'zero_native_legal_edge_deliverable_possible_from_fixed_evidence': False,
            'reason': 'No existing fixed complete legal state/edge contains the two signed ready oldP/q production units under current accepted production and old-footprint rules; D O1 synthetic fixtures had fixed-H/HOLE/protected-marker defects. Zero-native can only deliver this strict evidence gap and a fixed one-shot pre-registration package; it cannot certify a legal production edge without separately authorized native legacy step.',
            'not_general_impossibility': True,
        },
        'boundary': {
            'synthetic_prestate': 'Fixed prestate is a synthetic legal HistoryWorld fixture, not natural history; requested one-shot native test would validate one legacy edge/old footprint/candidate writes only, not natural lineage/Stage9/10.',
            'A_or_user_authorization_required': True,
            'no_old_budget_reuse': True,
            'no_natural_run_performed': True,
            'main_archive_gate_fix': 'strict_archive_load gates first and returns structured failure before any read; D-O1-03 missing/first-row regression tested through main-level loader.',
            'cost_resource': 'candidate planned max28 material cells + one legacy step; observed legacy cost/credit only if separately authorized; D04/credit not closed; no 92-grid expansion/slots/tags/free history.',
        },
        'status': ('P1_STRICT_GAP_AND_ONE_SHOT_PREREGISTRATION_DELIVERED'
                   if ok else 'P1_ANALYSIS_FAIL'),
    }


def main_with_archive(path):
    rows, gate = strict_archive_load(path)
    if rows is None:
        return {
            'task': 'P1_SINGLE_LEGAL_EDGE_JOINT_W_CONSUMER_QUALIFICATION_AND_FOOTPRINT_ARBITRATION',
            'role': 'B/C/Codex',
            'natural_run': False, 'ready_to_run': False,
            'native_step_calls': 0,
            'archive_gate': gate,
            'status': 'P1_ARCHIVE_GATE_FAIL',
        }
    return core(rows, gate)


def main():
    return main_with_archive(ARCHIVE)


if __name__ == '__main__':
    out = main()
    print(json.dumps(out, indent=2, sort_keys=True, ensure_ascii=False, allow_nan=False))
    sys.exit(0 if out['status'] == 'P1_STRICT_GAP_AND_ONE_SHOT_PREREGISTRATION_DELIVERED' else 2)
