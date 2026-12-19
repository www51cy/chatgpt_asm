#!/usr/bin/env python3
"""D independent read-only re-review verifier for the F4 remediation package
artifacts/D09_I08_F4_RECOVERY (submitted at commit e5992406).

Reads only repository files. Does not run natural ticks, 204/145, deploy,
modify frozen evidence, old audit records, or CURRENT/HANDOFF.
"""
import gzip
import hashlib
import json
import subprocess
import sys
from pathlib import Path

if not __debug__:
    raise RuntimeError('assertions required')

H = lambda b: hashlib.sha256(b).hexdigest()


def load(p):
    return json.loads(Path(p).read_bytes())


def git(repo, *args, check=True):
    p = subprocess.run(['git', '-C', str(repo), *args], capture_output=True)
    if check and p.returncode != 0:
        raise AssertionError('git failed: ' + ' '.join(args) + ' :: ' + p.stderr.decode(errors='replace'))
    return p.stdout.decode()


def check_zero_natural(obj, where):
    """Recursively assert every naturalUnits field present is 0."""
    if isinstance(obj, dict):
        if 'naturalUnits' in obj:
            assert obj['naturalUnits'] == 0, (where, 'naturalUnits')
        for k, v in obj.items():
            check_zero_natural(v, where + '.' + str(k))
    elif isinstance(obj, list):
        for i, v in enumerate(obj):
            check_zero_natural(v, f'{where}[{i}]')


def main(repo):
    repo = Path(repo).resolve()
    P = repo / 'artifacts/D09_I08_F4_RECOVERY'
    A = repo / 'artifacts/D09_I08_ORIGIN144'
    out = {}

    # ---- commit / object binding -----------------------------------------
    head = git(repo, 'rev-parse', 'HEAD').strip()
    submission = 'e59924061cd53a9b35e4b48be8e57692229b7538'
    primary_commit = '024353bb667f4e8095b891dfdd3602b0acfd49c2'
    prior_audit_commit = '3056c18d0f8872a0f9a9d5c5b1f8b5b6a5e8f5f0'  # prefix check below
    git(repo, 'cat-file', '-e', submission + '^{commit}')
    git(repo, 'cat-file', '-e', primary_commit + '^{commit}')
    prior_audit = git(repo, 'rev-parse', '3056c18d').strip()
    git(repo, 'cat-file', '-e', prior_audit + '^{commit}')
    for c in (submission, prior_audit, primary_commit):
        if c != head:
            git(repo, 'merge-base', '--is-ancestor', c, 'HEAD')
    added = [l for l in git(repo, 'show', '--name-status', '--format=', submission).splitlines() if l.strip()]
    expected_added = sorted('A\tartifacts/D09_I08_F4_RECOVERY/' + n for n in (
        'RESULT.md', 'SHA256SUMS', 'authority.json', 'authority_matrix.py',
        'checkpoint.json', 'checkpoint_contract.js', 'crash.json', 'crash_matrix.py',
        'port.json', 'port_semantics.js', 'reproduce.sh', 'service.py',
        'storage.json', 'storage_matrix.py'))
    assert sorted(added) == expected_added, ('submission adds unexpected files', added)
    changed_pkg_after = git(repo, 'diff', '--name-only', submission, 'HEAD', '--',
                            'artifacts/D09_I08_F4_RECOVERY').splitlines()
    assert changed_pkg_after == [], ('package changed after submission', changed_pkg_after)
    # primary evidence untouched since 024353bb except allowed submission docs
    changed_primary = git(repo, 'diff', '--name-only', primary_commit, 'HEAD', '--',
                          'artifacts/D09_I08_ORIGIN144').splitlines()
    allowed = {
        'artifacts/D09_I08_ORIGIN144/HANDOFF.md',
        'artifacts/D09_I08_ORIGIN144/unified/D_SUBMISSION.md',
        'artifacts/D09_I08_ORIGIN144/unified/D_SUBMISSION_MANIFEST.json',
    }
    assert set(changed_primary) <= allowed, ('primary evidence changed after 024353bb', changed_primary)
    # prior audit record and CURRENT/HANDOFF untouched by remediation commit
    changed_prior = git(repo, 'diff', '--name-only', prior_audit, submission, '--',
                        'science/D09_I08_ORIGIN144_WHOLE_MACHINE').splitlines()
    assert changed_prior == [], ('old audit modified', changed_prior)
    changed_handoff = git(repo, 'diff', '--name-only', prior_audit, submission, '--',
                          'CURRENT.md', 'artifacts/D09_I08_ORIGIN144/HANDOFF.md').splitlines()
    assert changed_handoff == [], ('CURRENT/HANDOFF modified', changed_handoff)
    out['commit_binding'] = {
        'verified_head': head,
        'submission_commit': submission,
        'primary_evidence_commit': primary_commit,
        'prior_audit_commit': prior_audit,
        'submission_files_added': len(added),
        'package_unchanged_after_submission': True,
        'primary_evidence_tree_unchanged_except_allowed_submission_docs': True,
        'prior_audit_and_current_handoff_untouched': True,
    }

    # ---- package hash list ------------------------------------------------
    sums = {}
    for line in (P / 'SHA256SUMS').read_text().splitlines():
        h, name = line.split('  ', 1)
        assert name not in sums, ('duplicate sums entry', name)
        sums[name] = h
        assert H((P / name).read_bytes()) == h, ('package sums mismatch', name)
    expected_names = {'RESULT.md', 'authority.json', 'authority_matrix.py', 'checkpoint.json',
                      'checkpoint_contract.js', 'crash.json', 'crash_matrix.py', 'port.json',
                      'port_semantics.js', 'reproduce.sh', 'service.py', 'storage.json',
                      'storage_matrix.py'}
    assert set(sums) == expected_names, ('package file set mismatch', sorted(set(sums) ^ expected_names))
    out['package_sums'] = {'files': len(sums), 'all_match_sha256sums': True}

    # ---- frozen source hashes + submission manifest binding ----------------
    authority_sha = 'b7a63ddef61466e1ef6979e5598d7509da853783434f72f4fa3509043cba10a0'
    archive_sha = 'c3b5ebbbf4ae0ac0f5f8c2577a1a66b124d7812815f633d870e7bb1c673f4586'
    assert H((repo / 'engineering/d09/authority.py').read_bytes()) == authority_sha
    assert H((repo / 'design/d04_stream_archive.py').read_bytes()) == archive_sha
    manifest = load(A / 'unified/D_SUBMISSION_MANIFEST.json')
    po = manifest['primary_object']
    assert po['evidence_commit'] == primary_commit
    for key in ('evidence_files_sha256', 'implementation_files_sha256'):
        for rel, h in po[key].items():
            assert H((A / rel).read_bytes()) == h, ('manifest pin mismatch', key, rel)
    assert manifest['baseline_layer']['candidate_tree_sha256'] == \
        '122462a95759516f208f7cd3a699d9c71fcaf0613d822f92a0eda01cbc02cda4'
    assert H((A / 'unified/manifest.json').read_bytes()) == \
        manifest['baseline_layer']['manifest_sha256']
    out['frozen_bindings'] = {
        'authority_py_sha256': authority_sha,
        'stream_archive_py_sha256': archive_sha,
        'primary_evidence_files': len(po['evidence_files_sha256']),
        'primary_implementation_files': len(po['implementation_files_sha256']),
        'all_pinned_hashes_match': True,
    }

    # ---- independent primary fixture / history recomputation --------------
    fixture_bytes = (A / 'long/fixture.json').read_bytes()
    fixture_root = '591586ca88f731899a7fed4f35db47bfa38eac364f0d3c4d3917270e38e7ac9b'
    assert len(fixture_bytes) == 3123 and H(fixture_bytes) == fixture_root
    hist_bytes = gzip.decompress((A / 'long/verified.jsonl.gz').read_bytes())
    history_sha = '21a66f22eed943ea73c1d949f5df91c783040674117f6973f22c882d1cc479a3'
    assert H(hist_bytes) == history_sha
    assert len(hist_bytes.splitlines()) == 4352
    primary_res = load(A / 'long/result.json')
    assert primary_res['naturalUnits'] == 0
    assert primary_res['fixture'] == {
        'u': 4352, 'a': 4352, 'v': 8720,
        'unit': '9bc43238c9f34e07f04d603911527327a331270c90a6ef5aee444551457572e2',
        'archive': '6829ad90790017c385d59615cb53f788d5b88a4b07008a1e2772cbc348908ee4',
        'locked': False,
    }
    assert primary_res['origin'] == {
        'u': 0, 'a': 0, 'v': 0,
        'unit': '0574eb1c510e2a7a169b1b860564ce9f74674bb74d5841918e9fb9aceafbecbb',
        'archive': '0574eb1c510e2a7a169b1b860564ce9f74674bb74d5841918e9fb9aceafbecbb',
        'locked': False,
    }
    out['independent_primary_recompute'] = {
        'fixture_bytes': len(fixture_bytes), 'fixture_root_sha256': fixture_root,
        'history_rows': 4352, 'history_sha256': history_sha,
        'fixture_final_state': primary_res['fixture'],
        'origin_state': primary_res['origin'],
    }

    # ---- load remediation JSONs and enforce zero-natural scope ------------
    authority = load(P / 'authority.json')
    crash = load(P / 'crash.json')
    storage = load(P / 'storage.json')
    checkpoint = load(P / 'checkpoint.json')
    port = load(P / 'port.json')
    for name, obj in (('authority', authority), ('crash', crash), ('storage', storage),
                      ('checkpoint', checkpoint), ('port', port)):
        check_zero_natural(obj, name)
        assert 'zero natural ticks' in obj['scope'], (name, 'scope')
    out['zero_natural_scope'] = {
        'all_naturalUnits_fields_zero': True,
        'all_scopes_declare_zero_natural_ticks': True,
        'natural_run_data_created': False,
    }

    # ---- authority matrix invariants --------------------------------------
    s = authority['serve']
    assert s['frozen_serve_used'] is True and s['service'] is True
    assert s['fixture_rows'] == s['units'] == s['observes_checked'] == 4352
    assert s['prepare'] == {'checked': 4352, 'rows': 4352, 'index': 4352,
                            'digest': '9bc43238c9f34e07f04d603911527327a331270c90a6ef5aee444551457572e2'}
    assert s['fixture_root'] == fixture_root and s['history_sha'] == history_sha
    assert s['initial'] == {'u': 0, 'a': 0, 'v': 0, 'locked': False,
                            'unit': fixture_root, 'archive': fixture_root}
    assert s['segments'] == 16 and len(s['manifests']) == 16
    assert [(m['first'], m['last']) for m in s['manifests']] == \
        [(1 + 272 * k, 272 * (k + 1)) for k in range(16)]
    assert s['manifests'][-1]['lastDigest'] == primary_res['fixture']['unit']
    assert s['reopens'] == [[272, 'READY', 272, 272], [3536, 'READY', 3536, 3536]]
    assert s['final_recover']['status'] == 'BUDGET_END'
    assert (s['final_recover']['u'], s['final_recover']['d']) == (4352, 4352)
    assert s['final_recover']['token'] == primary_res['fixture']
    assert s['final_recover']['missing'] is False
    assert s['exclusive'] == 'BlockingIOError' and s['epoch_error'] == 'epoch'
    assert sorted(s['faults']) == sorted([
        'unconfirmed_reclaim', 'archive_order', 'overlap', 'request_conflict',
        'stale', 'locked', 'locked_after_reopen'])
    for k, v in s['faults_detail'].items():
        assert v.startswith('ValueError: '), (k, v)
    # final state reflects the last locked negative request; token recover stays clean
    assert s['final']['u'] == s['final']['a'] == 4352 and s['final']['v'] == 8721
    assert s['final']['locked'] is True
    lg = authority['long']
    assert lg['full_state'] == primary_res['fixture']
    assert lg['boundary272'] == 272 and lg['boundary_reopen'] is True
    assert lg['exclusive'] == 'BlockingIOError' and lg['epoch_error'] == 'epoch'
    assert sorted(lg['faults']) == sorted([
        'request_conflict', 'stale', 'overlap', 'source_differs', 'publish_source'])
    assert sorted(lg['small_faults']) == sorted([
        'request_conflict', 'stale', 'unconfirmed_archive', 'unconfirmed_reclaim',
        'archive_order', 'locked'])
    assert lg['recover_locked'] == 'AssertionError'
    legacy = authority['legacy']
    assert legacy['substitute_confirm_bound_only'] is True
    assert legacy['frozen_recover_has_dense_bounds'] == [134, 200, 209, 210, 226, 234, 235]
    assert len(legacy['hardcoded_1217_1215_lines']) == 7
    assert 'frozen recover/prepare not claimed' in legacy['whole_machine_recovery']
    out['authority_matrix'] = {
        'serve_path_units': s['units'], 'segments': s['segments'],
        'serve_negative_faults': len(s['faults']),
        'long_full_state_matches_primary_fixture': True,
        'long_negative_faults': len(lg['faults']) + len(lg['small_faults']),
        'frozen_confirm_bound_substituted_only': True,
        'frozen_recover_prepare_not_claimed': True,
    }

    # ---- crash matrix invariants -----------------------------------------
    stages = sorted(crash['archive'])
    expected_stages = sorted([
        'publish_temp_partial', 'publish_before_scan', 'publish_body_link_before',
        'publish_body_link_after', 'publish_manifest_link_before',
        'publish_manifest_link_after', 'publish_before_readback',
        'publish_after_return_before_ack', 'confirm_cut_before', 'confirm_cut_after',
        'reclaim_mid_unlink', 'reclaim_last_unlink_after'])
    assert stages == expected_stages, ('crash stages', stages)
    postcommit = {'confirm_cut_after', 'reclaim_mid_unlink', 'reclaim_last_unlink_after'}
    pending_expected = {
        'publish_temp_partial': {'body': 15662},
        'publish_before_scan': {'body': 51495},
        'publish_body_link_before': {'body': 51495},
        'publish_body_link_after': {'body': 51495},
        'publish_manifest_link_before': {'body': 51495, 'manifest': 517},
        'publish_manifest_link_after': {'body': 51495, 'manifest': 517},
        'publish_before_readback': {'body': 51495},
    }
    for name in stages:
        v = crash['archive'][name]
        assert v['naturalUnits'] == 0
        assert v['history_before_resume_units'] == 272
        assert v['resumed_row_matches'] is True
        assert v['final_state_matches_baseline'] is True
        assert v['canonical_matches_baseline'] is True
        assert v['manifest1_matches_baseline'] is True
        assert v['spool_after'] == ['000000000273.unit']
        assert v['obs_after'] == ['000000000273.unit']
        assert len(v['canonical_after_crash']) <= 2
        if name in postcommit:
            assert v['recovered_state'] == {
                'u': 272, 'a': 272, 'v': 545, 'locked': False,
                'unit': 'c212bd7577c8bfb6a0c41651bb06c01e19a1e26229bf06b6ae20a20d1387f8f4',
                'archive': '9fc2a6df42d13f20792c57e839a0bb97905a3dcd9907209c93e488847056a1f8'}
            assert v['canonical_after_crash'] and len(v['canonical_after_crash']) == 2
        else:
            assert v['recovered_state'] == {
                'u': 272, 'a': 0, 'v': 544, 'locked': False,
                'unit': 'c212bd7577c8bfb6a0c41651bb06c01e19a1e26229bf06b6ae20a20d1387f8f4',
                'archive': fixture_root}
        exp = pending_expected.get(name, {})
        assert v['pending_before']['sizes'] == exp, (name, v['pending_before'])
        assert sorted(v['pending_before']['kinds']) == sorted(exp.keys()), (name, v['pending_before'])
        assert v['cleanup']['sizes'] == exp and v['cleanup']['count'] == len(exp)
    # reclaim progress recorded
    assert crash['archive']['reclaim_mid_unlink']['spool_units_before'] == 136
    assert crash['archive']['reclaim_last_unlink_after']['spool_units_before'] == 0
    assert crash['stages'] == []
    origin = crash['origin']
    assert sorted(origin) == sorted([
        'origin_create_before_root_put', 'origin_create_root_temp_partial',
        'origin_create_root_linked_before_db', 'origin_after_db_before_recover',
        'origin_cold_open_recover_kill', 'origin_cold_open_twice'])
    origin_unit = primary_res['origin']['unit']
    uncommitted = {'origin_create_before_root_put', 'origin_create_root_temp_partial',
                   'origin_create_root_linked_before_db'}
    for name, v in origin.items():
        assert v['naturalUnits'] == 0 and v['units'] == 0
        assert v['recovered_state'] == {'u': 0, 'a': 0, 'v': 0, 'locked': False,
                                        'unit': origin_unit, 'archive': origin_unit}, name
        if name in uncommitted:
            assert v['db_exists'] is False and v['recovery'] == 'discard_uncommitted_and_recreate'
            assert v['root_matches_baseline'] is True
        else:
            if 'db_exists' in v:
                assert v['db_exists'] is True and v['history_units'] == 0
                assert v['root_matches_baseline'] is True
            else:
                assert v['opens'] == 2
    assert origin['origin_create_root_temp_partial']['tmp_partial_bytes'] == [1561]
    assert origin['origin_create_root_linked_before_db']['root_exists'] is True
    assert origin['origin_create_before_root_put']['root_exists'] is False
    assert origin['origin_cold_open_twice']['opens'] == 2
    out['crash_matrix'] = {
        'archive_crash_stages': len(stages),
        'origin_scenarios': len(origin),
        'precommit_rollback_state_matches': True,
        'postcommit_resume_state_matches': True,
        'pending_residue_rule_explicit': True,
        'origin_zero_transition': True,
    }

    # ---- storage matrix invariants ---------------------------------------
    inj = storage['injected']
    assert sorted(inj) == sorted([
        'unit_put_fsync_enospc', 'publish_body_fsync_enospc',
        'publish_body_link_erofs', 'publish_partial_body_write_enospc'])
    expected_post = {
        'unit_put_fsync_enospc': {'u': 271, 'a': 0, 'v': 542},
        'publish_body_fsync_enospc': {'u': 272, 'a': 0, 'v': 544},
        'publish_body_link_erofs': {'u': 272, 'a': 0, 'v': 544},
        'publish_partial_body_write_enospc': {'u': 272, 'a': 0, 'v': 544},
    }
    expected_errno = {
        'unit_put_fsync_enospc': ('ENOSPC', 28),
        'publish_body_fsync_enospc': ('ENOSPC', 28),
        'publish_body_link_erofs': ('EROFS', 30),
        'publish_partial_body_write_enospc': ('ENOSPC', 28),
    }
    for name, v in inj.items():
        code, num = expected_errno[name]
        assert v['injected_errno'] == code and v['error']['errno'] == v['error']['expected_errno'] == num
        assert v['injected_count'] == 1
        for k, val in expected_post[name].items():
            assert v['post_failure_state'][k] == val, (name, k)
        assert v['post_failure_canonical'] == [] and v['post_failure_residue'] == []
        assert v['post_failure_spool_units'] == expected_post[name]['u']
        assert v['retry_matches_baseline'] is True
        assert v['final_state'] == {
            'u': 273, 'a': 272, 'v': 547, 'locked': False,
            'unit': 'e159bcd43aa17f8cd95ca2a6dc31825fe4e0423b14675c4971a49f18efa8b462',
            'archive': '9fc2a6df42d13f20792c57e839a0bb97905a3dcd9907209c93e488847056a1f8'}
        assert v['final_spool'] == v['final_obs'] == ['000000000273.unit']
    corr = storage['corruption']
    expected_corr = {
        'archive_body_bitflip': 'ValueError',
        'archive_body_truncated': 'EOFError',
        'archive_manifest_corrupt': 'ValueError',
        'archive_manifest_missing': 'FileNotFoundError',
        'obs_tail_corrupt': 'AssertionError',
        'obs_tail_missing': 'FileNotFoundError',
        'spool_tail_corrupt': 'ValueError',
    }
    assert sorted(corr) == sorted(expected_corr)
    for name, v in corr.items():
        assert v['rejected'] is True and v['exception'] == expected_corr[name]
        assert v['restored_recovery_matches'] is True
    boundaries = ' '.join(storage['model_boundaries'])
    assert 'I1' in boundaries and 'ENOSPC/EROFS' in boundaries
    assert 'not by filling or remounting' in boundaries
    assert len(storage['storage_contract']) == 5
    assert storage['storage_contract'][0].startswith('OSError from unit/archive/obs writes propagates')
    out['storage_matrix'] = {
        'injected_fault_scenarios': len(inj),
        'injected_errors': ['ENOSPC', 'ENOSPC', 'EROFS', 'ENOSPC'],
        'retry_converges_to_baseline': True,
        'corruption_rejection_cases': len(corr),
        'corruption_exceptions': expected_corr,
        'explicit_model_boundaries': len(storage['model_boundaries']),
    }

    # ---- checkpoint contract invariants ----------------------------------
    assert checkpoint['engineHeader'] == {
        'bytes': 2079, 'headerBytes': 64, 'historyBytes': 3 * 512,
        'stateBytes': 479,
        'engine': 'c21372a96d111d01d169c5c4db7f62de46b9aa43527e1508687fcf2e996815f7',
        'tapeSha': 'a4ef4afc685f29dc56d6f43b38b1820dccb773863a3b73440cf1fa3f5a74ff9e'}
    assert checkpoint['legalRoundtrip']['ok'] is True
    assert checkpoint['truncation'] == {'tested': 2079, 'rejected': 2079}
    assert checkpoint['singleByteFlip'] == {'tested': 2079, 'rejected': 2079}
    ident = checkpoint['identity']
    for k in ('headerByteWithRecomputedDigest', 'crossTapeWithRecomputedDigest',
              'crossRunDigestMismatch'):
        assert ident[k]['rejected'] is True and ident[k]['exception'] == 'AssertionError'
    assert ident['runIdentityBinding']['restoreHasRunArgument'] is False
    assert ident['runIdentityBinding']['boundDirectlyByHeader'] == ['engine', 'tape.sha']
    assert len(checkpoint['maliciousStructure']) == 6
    assert all(v['rejected'] for v in checkpoint['maliciousStructure'].values())
    assert len(checkpoint['malformedState']) == 2
    assert all(v['rejected'] for v in checkpoint['malformedState'].values())
    assert checkpoint['semanticMutation']['accepted'] is True
    assert 'trusted precondition' in checkpoint['semanticMutation']['implication']
    assert 'trustedDigestPrecondition' in checkpoint['contract']
    assert 'trusted record' in checkpoint['contract']['trustedDigestPrecondition']
    out['checkpoint_contract'] = {
        'checkpoint_bytes': 2079,
        'truncation_rejected': '2079/2079',
        'single_byte_flip_rejected': '2079/2079',
        'identity_rejections_with_recomputed_digest': 3,
        'malicious_structure_rejected': '6/6',
        'malformed_state_rejected': '2/2',
        'semantic_mutation_accepted_demonstrates_trusted_digest_precondition': True,
    }

    # ---- port semantics invariants ---------------------------------------
    assert port['grid'] == {'pairs': 6, 'pcs': 11, 'masks': 4, 'words': 81,
                            'total': 21384, 'marked': 2376, 'regular': 19008}
    assert port['selection'] == {
        'matched': 21384, 'selectedCoreMatchesClassic': 2376,
        'candidateCoreMatchesUnmarked': 19008, 'unmarkedMatchesCandidate': 19008}
    sm = port['selectedMarked']
    assert (sm['marked'], sm['postEqual'], sm['postDiff'], sm['coreReceiptEqual'],
            sm['coreReceiptDiff']) == (2376, 0, 2376, 0, 2376)
    assert sorted(sm['byOp']) == ['1', '2', '3', '5']
    for op, b in sm['byOp'].items():
        assert b['cases'] == 594 and b['postEqual'] == 0 and b['postDiff'] == 594
        assert b['receiptEqual'] == 0 and b['receiptDiff'] == 594
        assert b['rawArgs'] == list(range(9))
        assert b['diffRawN'] == sorted(int(op) * 9 + a for a in range(9))
    assert port['allCasesCoreDifference'] == {
        'postEqual': 0, 'postDiff': 21384, 'receiptDiff': 21384}
    acc = port['acceptanceDecision']
    assert acc['id'] == 'F4-PORT-FALLBACK-BOUNDED-ACCEPTANCE'
    assert acc['status'] == 'RECORDED_BY_IMPLEMENTER_FOR_D_REVIEW'
    assert 'not an equivalence claim' in acc['equivalence']
    assert 'count marker triggers' in acc['decision']
    assert port['historicalSample']['triggerCountInSyntheticGridOnly'] == 2376
    out['port_semantics'] = {
        'grid_total': 21384, 'marked': 2376, 'regular': 19008,
        'marked_all_differ_from_unified_candidate': '2376/2376',
        'acceptance_decision_status': acc['status'],
        'decision_recorded_not_formally_adopted_by_d': True,
    }

    # ---- remediation source guards / reproducibility ------
    service = (P / 'service.py').read_text()
    crash_src = (P / 'crash_matrix.py').read_text()
    repro = (P / 'reproduce.sh').read_text()
    assert authority_sha in service and archive_sha in service
    assert "'1<=i<=1217' -> '1<=i<=MAX_UNIT'" in service or \
        ('1<=i<=1217' in service and '1<=i<=MAX_UNIT' in service)
    assert "def cleanup_pending" in crash_src and '.pending-' in crash_src
    for script in ('authority_matrix.py', 'crash_matrix.py', 'storage_matrix.py'):
        assert script in repro
    for js in ('checkpoint_contract.js', 'port_semantics.js'):
        assert js in repro
    for j in ('authority.json', 'crash.json', 'storage.json', 'checkpoint.json', 'port.json'):
        assert j in repro
    assert 'diff -q' in repro and 'sha256sum -c SHA256SUMS' in repro
    assert 'mktemp -d' in repro and 'trap' in repro
    assert "assert self.mode=='fixture' and self.index<self.limit" in \
        (A / 'long/ledger.py').read_text()
    assert "A(!natural,'WAIT_D')" in (A / 'long/bridge.js').read_text()
    out['source_guards'] = {
        'frozen_hashes_asserted_in_service': True,
        'confirm_bound_substitution_only': True,
        'explicit_pending_cleanup_rule_in_crash_matrix': True,
        'reproduce_runs_five_tests_diffs_and_checks_sums': True,
        'root_natural_advance_forbidden': True,
        'reproduce_isolation': 'mktemp -d copy, scripts and outputs outside repo, trap cleanup',
    }
    out['all_cross_checks_pass'] = True
    print(json.dumps(out, ensure_ascii=False, indent=2, sort_keys=True))


if __name__ == '__main__':
    main(sys.argv[1] if len(sys.argv) > 1 else Path(__file__).resolve().parents[2])
