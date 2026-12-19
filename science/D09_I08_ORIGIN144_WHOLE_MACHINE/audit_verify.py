#!/usr/bin/env python3
"""D independent read-only audit verifier for the remote-mainline whole-machine
D04 + bounded resident-history candidate submitted at evidence commit 024353bb.

Reads only repository/archive files. Does not run natural ticks, 204/145, deploy,
modify frozen evidence/HANDOFF, or write into the audited artifact tree.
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
J = lambda x: json.dumps(x, ensure_ascii=False, separators=(',', ':')).encode()


def load(p):
    return json.loads(Path(p).read_bytes())


def git(repo, *args, check=True):
    p = subprocess.run(['git', '-C', str(repo), *args], capture_output=True)
    if check and p.returncode != 0:
        raise AssertionError('git failed: ' + ' '.join(args) + ' :: ' + p.stderr.decode(errors='replace'))
    return p.stdout


def verify_sums(layer, exact_gz=False):
    listed = {}
    for line in (layer / 'SHA256SUMS').read_text().splitlines():
        h, name = line.split('  ', 1)
        assert name not in listed, ('duplicate sums entry', name)
        listed[name] = h
        p = layer / name
        if p.is_file():
            data = p.read_bytes()
        else:
            gz = layer / (name + '.gz')
            assert gz.is_file(), ('missing listed file', str(gz))
            data = gzip.decompress(gz.read_bytes())
        assert H(data) == h, ('sums mismatch', str(layer), name)
    if exact_gz:
        gz_names = {p.name[:-3] for p in layer.glob('*.gz')}
        assert set(listed) == gz_names, ('gz coverage differs', str(layer), sorted(set(listed) ^ gz_names))
    return {'listed': len(listed), 'exact_gz_coverage': bool(exact_gz and set(listed) == {p.name[:-3] for p in layer.glob('*.gz')})}


def main(repo):
    repo = Path(repo).resolve()
    A = repo / 'artifacts/D09_I08_ORIGIN144'
    out = {}

    # ---- commit / object binding -----------------------------------------
    head = git(repo, 'rev-parse', 'HEAD').decode().strip()
    commits = {
        'primary_evidence': '024353bb667f4e8095b891dfdd3602b0acfd49c2',
        'metered_inherited': 'ba594054e31de5627c2ab39d2e642a303453a20f',
        'resident_inherited': '1cd8730171bbe9fff440e14ce63c969888ff3227',
        'submission_retarget': 'c29ffa69',
    }
    for name, commit in commits.items():
        git(repo, 'cat-file', '-e', commit + '^{commit}')
        if commit != head:
            git(repo, 'merge-base', '--is-ancestor', commit, 'HEAD')
    changed_after = git(repo, 'diff', '--name-only', commits['primary_evidence'], 'HEAD', '--',
                        str(A.relative_to(repo))).decode().splitlines()
    allowed = {
        'artifacts/D09_I08_ORIGIN144/HANDOFF.md',
        'artifacts/D09_I08_ORIGIN144/unified/D_SUBMISSION.md',
        'artifacts/D09_I08_ORIGIN144/unified/D_SUBMISSION_MANIFEST.json',
    }
    assert set(changed_after) <= allowed, ('primary object changed after 024353bb', changed_after)
    out['commit_binding'] = {
        'verified_head': head,
        'primary_evidence_commit': commits['primary_evidence'],
        'inherited_commits': [commits['metered_inherited'], commits['resident_inherited']],
        'paths_changed_after_primary_commit': changed_after,
        'primary_evidence_tree_unchanged': True,
    }

    # ---- submission manifest + pinned file hashes ------------------------
    manifest = load(A / 'unified/D_SUBMISSION_MANIFEST.json')
    assert manifest['format'] == 'd09-whole-machine-d-audit-submission-v2'
    po = manifest['primary_object']
    assert po['evidence_commit'] == commits['primary_evidence']
    assert po['inherits_commits'] == [commits['metered_inherited'], commits['resident_inherited']]
    for key in ('evidence_files_sha256', 'implementation_files_sha256'):
        for rel, h in po[key].items():
            assert H((A / rel).read_bytes()) == h, (key, rel)
    assert manifest['source_inputs']['m5_core_zip'] == H(
        (repo / 'local-archive/ASM_M5_ORIGIN128_complete_CORE.zip').read_bytes())
    run200 = repo / 'artifacts/U1_FUTURE_STATE_CLOSURE/coexisting_branch_condition/run200/SHA256SUMS'
    assert H(run200.read_bytes()) == manifest['source_inputs']['run200_sha256sums']
    out['manifest_hashes'] = {
        'evidence_files': len(po['evidence_files_sha256']),
        'implementation_files': len(po['implementation_files_sha256']),
        'm5_core_zip': manifest['source_inputs']['m5_core_zip'],
        'run200_sha256sums': manifest['source_inputs']['run200_sha256sums'],
        'all_pinned_hashes_match': True,
    }

    # ---- decompressed/compressed archive sums ----------------------------
    out['sha256sums'] = {
        'resident_history': verify_sums(A / 'resident_history', exact_gz=True),
        'metered': verify_sums(A / 'metered', exact_gz=True),
        'long': verify_sums(A / 'long', exact_gz=True),
        'unified': verify_sums(A / 'unified', exact_gz=False),
    }

    # ---- 217-file candidate + two patches --------------------------------
    um = load(A / 'unified/manifest.json')
    cf = um['candidate_files_sha256']
    assert len(cf) == 217
    tree = H('\n'.join(f'{cf[k]}  {k}' for k in sorted(cf)).encode())
    assert tree == manifest['baseline_layer']['candidate_tree_sha256'] == um['candidate_tree_sha256']
    assert H((A / 'unified/manifest.json').read_bytes()) == manifest['baseline_layer']['manifest_sha256']
    for name, h in cf.items():
        assert H((A / 'unified/candidate' / name).read_bytes()) == h, ('candidate', name)
    out['baseline_candidate'] = {
        'design_files': len(cf),
        'manifest_sha256': manifest['baseline_layer']['manifest_sha256'],
        'candidate_tree_sha256': tree,
        'patched_files': sorted(manifest['baseline_layer']['patched_files']),
        'all_217_match_manifest': True,
        'reference_only': True,
    }

    # ---- static source guards for audit boundaries -----------------------
    bridge = (A / 'long/bridge.js').read_text()
    ledger = (A / 'long/ledger.py').read_text()
    machine = (A / 'resident_history/machine.js').read_text()
    engine = (A / 'metered/engine.js').read_text()
    verify_py = (A / 'resident_history/verify.py').read_text()
    assert "A(!natural,'WAIT_D')" in bridge
    assert 'limit=natural?1164296:4352' in bridge
    assert "assert self.mode=='fixture' and self.index<self.limit" in ledger
    assert 'b7a63ddef61466e1ef6979e5598d7509da853783434f72f4fa3509043cba10a0' in ledger
    assert 'c3b5ebbbf4ae0ac0f5f8c2577a1a66b124d7812815f633d870e7bb1c673f4586' in ledger
    assert 'N=68488*17' in ledger and 'B=272' in ledger
    assert 'A.equal(bytes.length,2079)' in machine
    assert 'A(used<=fee)' in engine and 'const fee=active?4096:p===3?128:0' in engine
    assert 'import machine' not in verify_py and 'from machine' not in verify_py
    out['source_guards'] = {
        'root_natural_advance_node_forbidden': True,
        'root_natural_advance_python_fixture_only': True,
        'm5_authority_hashes_bound': True,
        'checkpoint_length_assertion_2079': True,
        'fee_and_used_cap_assertions': True,
        'independent_python_verifier_no_transition_import': True,
    }

    # ---- primary evidence cross-layer invariants -------------------------
    adm = load(A / 'metered/admission.json')
    sch = load(A / 'long/schedule.json')
    orig = load(A / 'resident_history/origin.json')
    res = load(A / 'long/result.json')
    d05 = load(A / 'metered/d05.json')
    d05root = json.loads((A / 'metered/d05-root.json').read_bytes())
    assert H(J(d05root)) == d05['root']
    assert adm['scalars'] == 68488
    assert adm['neededUnits'] == sch['n'] == 68488 * 17 == res['units'] == 4280 * 272 + 136
    assert adm['engine'] == sch['identity']['engine'] == d05root['identity']['engine']
    # root is a hash of the origin packet; origin.json carries digest
    assert adm['root'] == sch['root'] == orig['digest']
    assert d05root['identity']['engine'] == sch['identity']['engine']
    assert d05root['identity']['run'] == 'I08-closed-synthetic-256'
    assert H(J(d05root)) == d05['root']
    assert adm['input'] == sch['identity']['tape'] == orig['tape']
    assert orig['bytes'] == 2079 and orig['ticks'] == 0
    assert adm['syntheticLedgerLimit'] == 4352
    assert adm['usedNaturalUnits'] == 0 and adm['independentAdmission'] == 'OPEN' and adm['execution'] == 'NOT_AUTHORIZED'
    assert res['naturalUnits'] == 0
    assert res['origin']['u'] == res['origin']['a'] == res['origin']['v'] == 0
    assert res['origin']['unit'] == res['origin']['archive'] == '0574eb1c510e2a7a169b1b860564ce9f74674bb74d5841918e9fb9aceafbecbb'
    assert res['fixture']['u'] == res['fixture']['a'] == 4352 and res['fixture']['v'] == 2 * 4352 + 16
    assert res['segments'] == 4280 and res['tail'] == 136 and res['truncated'] == 'EOFError'
    assert res['interruptions'] == [[48, 'pending'], [272, 'archive'], [3536, 'archive'], [3585, 'observation'], [4352, 'archive']]

    cont = load(A / 'resident_history/continuous.json')
    ver = load(A / 'resident_history/verified.json')
    test = load(A / 'resident_history/test.json')
    rr = load(A / 'resident_history/replay.json')
    restart = load(A / 'resident_history/restart.json')
    assert cont['common']['units'] == 48 and cont['common']['grants'] == [[47, 0, 1, 1, 91, 0, 91]]
    assert cont['common']['seals'] == [[47, 0, 1]]
    assert cont['actual']['units'] == cont['removed']['units'] == 4304
    assert (cont['actual']['writes'], cont['actual']['fill'], cont['actual']['status'], cont['actual']['stride'], cont['actual']['fetchAfterBirth']) == (95, 92, 2, 53, 45)
    assert (cont['removed']['writes'], cont['removed']['fill'], cont['removed']['status'], cont['removed']['stride'], cont['removed']['fetchAfterBirth']) == (115, 1, 1, 0, 0)
    assert cont['actual']['grants'] == [[3584, 1, 2, 207, 55, 2, 53]] and cont['removed']['grants'] == []
    assert cont['actual']['end'] == res['last'] == d05['image']
    assert cont['common']['start'] == 'e823e277bcec547d8e177e049deecdf7c890c60d5af18478f136ae43a3f7f2ae'
    assert ver['actual'] == {'filled': 92, 'writes': 95, 'seals': [[3584, 1, 2]], 'grants': [[3584, 1, 2, 207, 55, 2, 53]], 'grandchild_ops': {'7': 24, '8': 7, '2': 7, '3': 7}, 'peak_charged_tick': 17233}
    assert ver['removed']['filled'] == 1 and ver['removed']['writes'] == 115 and ver['removed']['seals'] == [] and ver['removed']['grants'] == []
    assert ver['common']['filled'] == 0 and ver['common']['writes'] == 0
    assert test['consumed'] == 5 and test['restarts'] == 187 and test['corruptRejected'] == 2079
    assert [t['stride'] for t in test['trials']] == [91, 0, 1]
    assert [t['filled'] for t in test['trials']] == [6, 1, 6]
    assert [p[:2] for p in test['trials'][0]['targets']] == [[0, 3], [56, 3], [58, 3], [59, 3], [55, 3], [54, 3]]
    assert [p[:2] for p in test['trials'][2]['targets']] == [[0, 3], [56, 3], [58, 3], [59, 3], [60, 3], [61, 3]]
    assert test['ageCleared'] == 2 and test['reusedEpoch'] == 2 and test['sealedSurvived'] is True
    assert test['port'] == {'port': 36, 'plain': 126} and test['peerWrite'] is True and test['creditRejected'] is True and test['bound'] == 44144
    assert restart == {'restarted': 8656}

    join = load(A / 'long/join.json')
    prod = load(A / 'long/production.json')
    cause = load(A / 'long/cause.json')
    tail = load(A / 'long/tail.json')
    assert join['actual'] == {'start': cont['actual']['start'], 'end': cont['actual']['end'], 'writes': 95, 'addresses': 92, 'grants': [[3585, [207, 55, 2, 53]]]}
    assert join['removed'] == {'start': cont['removed']['start'], 'end': cont['removed']['end'], 'writes': 115, 'addresses': 1, 'grants': []}
    assert prod['edges'] == {'0@1>1@1': {'writes': 1, 'empty': 0, 'equal': 1}, '1@1>2@1': {'writes': 95, 'empty': 92, 'equal': 3}, '1@1>0@2': {'writes': 20, 'empty': 20, 'equal': 0}}
    assert prod['grants'] == [[48, '0@1', '1@1', 31, 91], [3585, '1@1', '2@1', 3534, 53]]
    assert [(p['start'], p['end'], p['historyDifferences']) for p in cause['pairs']] == [(31, 48, [516]), (3534, 3585, [1028]), (3568, 3585, [1028])]
    assert cause['pairs'][0]['actual'] == ['1', 91, 0, 91] and cause['pairs'][0]['control'] is None
    assert cause['pairs'][1]['actual'] == ['207', 55, 2, 53] and cause['pairs'][1]['control'] == ['205', 60, 1, 59]
    assert tail['transport_only'] is True and tail['manifest']['first'] == 1164161 and tail['manifest']['last'] == 1164296
    assert tail['anchor']['index'] == 1164160 and tail['end']['index'] == 1164296
    assert len(load(A / 'long/segments.json')) == 16

    rep = load(A / 'metered/replay.json')
    repl = load(A / 'resident_history/replay.json')
    cons = load(A / 'metered/consumption.json')
    ports = load(A / 'metered/ports.json')
    static = load(A / 'metered/static.json')
    archived = load(A / 'metered/archived.json')
    audit = load(A / 'metered/audit.json')
    roles = load(A / 'closure/roles.json')
    assert rep['n'] == repl['rows'] == 53660
    assert rep['grants'] == repl['grants'] == roles['grants']
    assert len(rep['grants']) == 6
    assert repl['preDiff'] == repl['postDiff'] == repl['ext'] == 0
    assert (repl['ptr'], repl['reg'], repl['restored'], repl['fills'], repl['hit'], repl['maxCost']) == (1032, 100, 1132, 1290, 1290, 4553)
    assert rep['max'] == {'4096': 1098} and rep['ext'] == 0
    assert rep['bounds'] == {'pre': {'locations': 1874, 'registers': 30, 'max': 1909}, 'post': {'locations': 644, 'registers': 27, 'max': 673}, 'age': {'locations': 121, 'registers': 3, 'max': 128}}
    assert cons['units'] == 767 and cons['otherDifferences'] == 0 and cons['receiptDifferences'] == 0
    assert cons['offset'] == 1571 and len(cons['fetch']) == 45 and cons['soft'] == 7 and cons['alloc'] == 0
    assert cons['otherParentWrites'] == cons['otherParentFirst'] == 20
    assert ports == {'age': 6, 'ageMax': 128, 'marked': 2376, 'regular': 19008, 'max': 190, 'peak': 32, 'cells': 66}
    assert static == {'pre': {'locations': 1874, 'reached': 1874, 'n': 1574}, 'post': {'locations': 644, 'reached': 644, 'n': 428}, 'age': {'locations': 121, 'reached': 121, 'n': 128}}
    assert archived['n'] == 8656 and archived['max'] == {'0': 0, '128': 69, '4096': 1030} and archived['grants'] == [] and archived['ext'] == 0
    assert audit == {'rows': 4352, 'maximum_unit_bytes': 4927, 'root': '9ce78c957ebecd066253dc79f47d0ee581367cac5862534461a8a9f18de55ea0', 'image': 'e6b88b1ba1791dd1759eeb29f4100eb8570d5237dab4a74354672ea564ec9ea1', 'segments': 16, 'grants': [[48, 1, 91, 0, 91], [3585, 207, 55, 2, 53]]}
    assert d05['final'] == {'u': 4352, 'a': 4352, 'v': 8720, 'unit': '7923ea8b6eca894b5cabd0a39cef020827c3f5f485270df294e0bf13ccda862a', 'archive': '67fa4053a9da2bbbba3c8026e697da1f9abe05e9e011f437d7fc1ac37e387e1b', 'locked': False}
    assert d05['faults'] == [[48, 'unit', 'before', 'PENDING'], [48, 'obs', 'before', 'OBSERVATION_INCOMPLETE'], [3585, 'unit', 'after', 'OBSERVATION_INCOMPLETE'], [3585, 'obs', 'after', 'READY']]
    assert d05['reopens'] == [272, 3536, 4352] and d05['segments'] == 16 and d05['bad'] == ['ValueError', 'JSONDecodeError'] and d05['requests'] == 8704
    assert d05['root'] == '9ce78c957ebecd066253dc79f47d0ee581367cac5862534461a8a9f18de55ea0' and d05['image'] == res['last']

    # ---- raw JSONL/CSV summaries -----------------------------------------
    with gzip.open(A / 'long/verified.jsonl.gz', 'rt') as f:
        rows = [json.loads(l) for l in f]
    assert len(rows) == 4352 and rows[0]['index'] == 1 and rows[-1]['index'] == 4352
    assert rows[-1]['after'] == tail['end']['state'] and rows[-1]['state']['digest'] == res['last']
    assert rows[-1]['state']['identity']['engine'] == sch['identity']['engine']
    assert rows[-1]['run'] == 'I08-fixture-v1' and rows[-1]['format'] == sch['identity']['journal']
    phases = [(0, 0)] + [(p, s) for p in range(1, 6) for s in range(3)] + [(6, 0)]
    for i, r in enumerate(rows, 1):
        assert r['index'] == i and (r['phase'], r['slot']) == phases[(i - 1) % 17] and r['tick'] == (i - 1) // 17
        rc = r['receipt']
        assert 0 <= rc['used'] <= rc['fee'] <= 4096 and 0 < rc['peak'] <= 32
        assert 0 <= rc['historyPeak'] <= 32 and 0 < rc['actions'] <= 32 * 4096
        assert 0 < rc['cost'] <= [1024, 32, 2048, 512, 6144, 1072, 1024][r['phase']]
    with gzip.open(A / 'long/controls.jsonl.gz', 'rt') as f:
        ctrl = [json.loads(l) for l in f]
    assert len(ctrl) == 88
    with gzip.open(A / 'long/offset.jsonl.gz', 'rt') as f:
        offs = [json.loads(l) for l in f]
    assert len(offs) == 136 and offs[0]['index'] == 1164161 and offs[-1]['index'] == 1164296
    # csv rows independently counted without importing csv
    with gzip.open(A / 'resident_history/replay.csv.gz', 'rt') as f:
        header = f.readline().strip().split(',')
        n_replay = sum(1 for _ in f)
    assert header == ['index', 'tick', 'uid', 'ext', 'pre_diff', 'post_diff', 'ptr', 'reg', 'fee', 'word_cost', 'history_sha256']
    assert n_replay == 53660
    with gzip.open(A / 'metered/d05.jsonl.gz', 'rt') as f:
        n_d05 = sum(1 for _ in f)
    assert n_d05 == 4352
    out['evidence_cross_checks'] = {
        'primary_units': res['units'],
        'schedule_indices': sch['n'],
        'segments': res['segments'],
        'tail_units': res['tail'],
        'natural_units': res['naturalUnits'],
        'origin_units': res['origin']['u'],
        'fixture_units': res['fixture']['u'],
        'fixture_image': d05['image'],
        'replay_rows': rep['n'],
        'replay_comparisons': cons['units'],
        'single_bit_corruptions_rejected': test['corruptRejected'],
        'restart_units': restart['restarted'],
        'schedule_phases': phases,
        'all_cross_checks_pass': True,
    }
    print(json.dumps(out, ensure_ascii=False, indent=2, sort_keys=True))


if __name__ == '__main__':
    main(sys.argv[1] if len(sys.argv) > 1 else Path(__file__).resolve().parents[2])
