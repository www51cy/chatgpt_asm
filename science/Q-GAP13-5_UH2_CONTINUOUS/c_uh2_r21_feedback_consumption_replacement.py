#!/usr/bin/env python3
"""R21 zero-native feedback consumption and developmental replacement test.

Inherits unchanged R20 SMC candidate law (no tuning/expansion) and D R20's
12 fixed archived source-separated dual-input join cases. Primary question:
after a newly formed rule version's accepted productive output exists, can a
next accepted rule actually declare-GET the committed changed material value
and productively change its own target, and does its output causally feed back
to modify an upstream producing rule word/version and maintain or replace the
production function after persistent suppression of the original source
writers/seeds?

Targeted scope only:
  * fixed archived 18 starts, same candidate SMC; extend observation from D's
    4 steps to step 5/6 ONLY for the 12 D fixed join cases to resolve the 9
    right-censored step-4 outputs and observe one feedback effect step.
  * no new starts/candidate/roles/windows beyond this censoring resolution;
    no natural run; strict World/HistoryWorld; explicit archive to workers.
All outcomes including absence of maintained/replaced production reported.
"""
import argparse, collections, concurrent.futures, gzip, hashlib, json, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import c_uh2_r20_smc_consumed_reformation as R20

C = R20.C
R = R20.R
st = C.st
R20_SCRIPT_SHA = '9cce615a7fc44c60d3b0f0109bb996b8a04b6e115c38fcbce874490c59a4a0e9'
R20_RESULT_SHA = '7f9299d36d44429273878b9e3e9d7a8c044a8b749c9ff09105d1293b6ab49f60'
D_JOIN_GZ_SHA = 'ef8daaf82f7fde55eb9a798396e2d1f9c04c7233791a76c17c685f6818ce54bb'
D_ORIGINS_GZ_SHA = '42d2f66b76d4d869114be29be3d3dce3e9319cc0d79a70e300c75bc578eec889'
D_JOIN_LOGICAL_SHA = '8be5a95649e401d6be33dae846fea51e082ed8c9c6e3493ed642541553ba7257'
D_ORIGINS_LOGICAL_SHA = '4b8e6f2c3f649878625932f77a5e5e505b8efa2f349530c726647c894d70d483'
R18_SHA = R20.R18_SHA
R12_SHA = R20.R12_SHA
CORE_SHA = R20.CORE_SHA
D_R9_SHA = R20.D_R9_SHA
FIXTURES = R20.FIXTURES
_WORKER_ARCHIVE = None


def sha_file(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def init_worker(archive):
    global _WORKER_ARCHIVE
    R20.init_worker(archive)
    _WORKER_ARCHIVE = archive


def load_d_inputs():
    jp = HERE / 'd_r20_join_result.json.gz'
    op = HERE / 'd_r20_origins_result.json.gz'
    assert sha_file(jp) == D_JOIN_GZ_SHA
    assert sha_file(op) == D_ORIGINS_GZ_SHA
    jraw = gzip.decompress(jp.read_bytes())
    oraw = gzip.decompress(op.read_bytes())
    assert hashlib.sha256(jraw).hexdigest() == D_JOIN_LOGICAL_SHA
    assert hashlib.sha256(oraw).hexdigest() == D_ORIGINS_LOGICAL_SHA
    return json.loads(jraw), json.loads(oraw)


def join_for_origin(join_records, orec):
    fx, sb, rd, rstep = orec['fixture'], orec['branch'], orec['reader'], orec['reader_step']
    roff, rword = rd[2], rd[3]
    matches = []
    for j in join_records:
        if j['fixture'] != fx or j['branch'] != sb:
            continue
        for e in j['edges']:
            er = e['reader']
            if er[2] == roff and er[3] == rword and e['reader_step'] == rstep:
                matches.append(j)
                break
    uniq = []
    for j in matches:
        if j not in uniq:
            uniq.append(j)
    if len(uniq) != 1:
        raise RuntimeError('join mapping ambiguous/missing')
    return uniq[0]


def _run_steps(state, nsteps, exclude_by_step=None):
    exclude_by_step = exclude_by_step or {}
    cur = state
    steps = []
    for k in range(1, nsteps + 1):
        ex = exclude_by_step.get(k, set())
        ns, res = R20.model_step(cur, 'SMC', ex if ex else None)
        steps.append((cur, res, ns))
        cur = ns
    return steps, cur


def _role_info(res, actor, offset, word=None):
    out = []
    for r in res['accepted_token_obj']:
        if r.kind != 'SMC' or r.actor != actor or r.address - st.M != offset:
            continue
        if word is not None and list(r.word) != list(word):
            continue
        writes = []
        for kk, v in r.writes:
            kk = tuple(kk)
            writes.append({'key': [kk[0], kk[1]], 'offset': kk[1] - st.M,
                           'value': int(v), 'old': int(res['X'][kk[0]][kk[1]]),
                           'new': int(res['rows_out'][kk[0]][kk[1]])})
        out.append({'actor': r.actor, 'offset': r.address - st.M,
                    'word': list(r.word), 'writes': writes,
                    'reads': [[list(k), int(v)] for k, v in r.reads]})
    return out


def _actual_get_followers(res, key_abs, value):
    """Accepted SMC relations whose declared reads contain key=actual value."""
    out = []
    if res is None:
        return out
    for r in res['accepted_token_obj']:
        if r.kind != 'SMC':
            continue
        hit = None
        for k, v in r.reads:
            if tuple(k) == tuple(key_abs) and int(v) == int(value):
                hit = int(v)
                break
        if hit is None:
            continue
        writes = []
        for kk, v in r.writes:
            kk = tuple(kk)
            writes.append({'key': [kk[0], kk[1]], 'offset': kk[1] - st.M,
                           'value': int(v), 'old': int(res['X'][kk[0]][kk[1]]),
                           'new': int(res['rows_out'][kk[0]][kk[1]]),
                           'productive': int(res['X'][kk[0]][kk[1]]) != int(res['rows_out'][kk[0]][kk[1]])})
        out.append({
            'actor': r.actor, 'offset': r.address - st.M, 'word': list(r.word),
            'reads_key_value': hit, 'writes': writes,
            'productive': any(w['productive'] for w in writes),
            'identity': [r.actor, r.address - st.M, list(r.word), 'SMC'],
        })
    return out


def _upstream_words(join_rec):
    """Collect unique upstream producer rule-word spans/roles from D join record."""
    words = {}
    def add(tag, step, ident):
        # ident [actor, epoch, offset, word, kind]
        actor, epoch, off, word = ident[0], ident[1], ident[2], ident[3]
        key = (actor, off, tuple(word))
        if key not in words:
            words[key] = {'tags': [], 'steps': [], 'actor': actor,
                          'offset': off, 'word': list(word)}
        if tag not in words[key]['tags']:
            words[key]['tags'].append(tag)
        if step not in words[key]['steps']:
            words[key]['steps'].append(step)
    for g in join_rec['antecedents']:
        for a in g:
            add('antecedent_source_writer', a['writer_step'], a['writer'])
            add('antecedent_new_writer', a['reader_step'], a['reader'])
    for e in join_rec['edges']:
        add('edge_writer', e['writer_step'], e['writer'])
        add('edge_reader_consumer', e['reader_step'], e['reader'])
    return list(words.values())


def task_case(item):
    C.install_guard()
    orec, jrec = item
    archive = _WORKER_ARCHIVE
    fx, sb = orec['fixture'], orec['branch']
    rstep = orec['reader_step']
    rd = orec['reader']
    ractor, roff, rword = rd[0], rd[2], rd[3]
    base_start = R20.candidate_start(fx, sb, archive)
    # baseline steps 1..6
    base_steps, _ = _run_steps(base_start, 6)
    pre_r, res_r, post_r = base_steps[rstep - 1]
    # validate reader and output
    rin = _role_info(res_r, ractor, roff, rword)
    if not rin:
        raise RuntimeError('D12 reader missing in replay')
    outw = rin[0]['writes'][0]
    key = tuple(outw['key'])
    oldv, newv = outw['old'], outw['new']
    # verify committed post value
    if int(post_r['rows'][key[0]][key[1]]) != newv:
        raise RuntimeError('committed output mismatch')
    # D join edge target checks
    edge_targets = {tuple(e['target']) for e in jrec['edges'] if e['reader'] == rd}
    record = {
        'fixture': fx, 'branch': sb, 'reader_step': rstep,
        'reader': rd, 'output_key': [key[0], key[1] - st.M],
        'output_key_abs': list(key), 'output_old': oldv, 'output_new': newv,
        'd_join_edge_target_match': key in edge_targets,
        'right_censored_in_d': bool(jrec.get('right_censored')),
        'following_actual_GET_in_d': orec.get('following_actual_GET'),
    }
    # immediate next step baseline
    next_step = base_steps[rstep] if rstep < len(base_steps) else None
    pre_next, res_next, post_next = next_step
    followers = _actual_get_followers(res_next, key, newv) if res_next else []
    record['pre_next_key_value'] = int(pre_next['rows'][key[0]][key[1]])
    record['immediate_followers'] = followers
    record['immediate_follower_count'] = len(followers)
    record['immediate_productive_follower_count'] = sum(1 for f in followers if f['productive'])
    # upstream words and feedback classification
    ups = _upstream_words(jrec)
    fb_hits = []
    for fi, f in enumerate(followers):
        for w in f['writes']:
            tgt = tuple(w['key'])
            toff = tgt[1] - st.M
            for u in ups:
                if u['actor'] == tgt[0] and u['offset'] <= toff <= u['offset'] + 3:
                    fb_hits.append({
                        'follower_index': fi,
                        'follower_identity': f['identity'],
                        'follower_productive': f['productive'],
                        'follower_write': w,
                        'upstream': u,
                        'word_cell_old': int(pre_next['rows'][tgt[0]][tgt[1]]),
                        'word_cell_new': int(post_next['rows'][tgt[0]][tgt[1]]),
                        'word_cell_changed': int(pre_next['rows'][tgt[0]][tgt[1]]) != int(post_next['rows'][tgt[0]][tgt[1]]),
                    })
    record['feedback_to_upstream_word_hits'] = fb_hits
    record['has_feedback_to_upstream_word'] = bool(fb_hits)
    # ---- causal tests for consumer output consumption ----
    consumer_excl = {(ractor, roff, tuple(rword), 'SMC')}
    stepsD, _ = _run_steps(pre_r, 2, {1: consumer_excl})
    preD_r, resD_r, postD_r = stepsD[0]
    preD_next, resD_next, postD_next = stepsD[1]
    followers_D = _actual_get_followers(resD_next, key, newv) if resD_next else []
    followers_D_key = _actual_get_followers(resD_next, key, int(preD_next['rows'][key[0]][key[1]])) if resD_next else []
    record['consumer_removal'] = {
        'legal_post': C.is_legal_state(postD_r) and C.is_legal_state(postD_next),
        'key_after_removal': int(postD_r['rows'][key[0]][key[1]]),
        'baseline_new_value_actual_get_followers': len(followers_D),
        'followers_reading_removed_value': len(followers_D_key),
        'baseline_followers_count': len(followers),
        'follower_identities_removed': [f['identity'] for f in followers_D],
        'targets_baseline': [w['key'] for f in followers for w in f['writes']],
        'targets_removed': [w['key'] for f in followers_D_key for w in f['writes']],
    }
    # output value replacement / hole blocking on post_r before next step
    vtests = []
    for nv in range(4):
        if nv == newv:
            continue
        rows = [list(r) for r in post_r['rows']]
        rows[key[0]][key[1]] = nv
        sv = dict(post_r, rows=tuple(tuple(r) for r in rows))
        legal = C.is_legal_state(sv)
        if not legal:
            vtests.append({'new_value': nv, 'legal': False})
            continue
        ns, resv = R20.model_step(sv)
        fvt = _actual_get_followers(resv, key, nv)
        vtests.append({
            'new_value': nv, 'legal': True, 'legal_output': C.is_legal_state(ns),
            'actual_get_followers': fvt,
            'follower_count': len(fvt),
            'productive_follower_count': sum(1 for f in fvt if f['productive']),
            'same_baseline_follower_identities': [
                f['identity'] for f in fvt if f['identity'] in [x['identity'] for x in followers]],
            'target_values': [{'key': w['key'], 'old': w['old'], 'new': w['new']}
                              for f in fvt for w in f['writes']],
        })
    record['output_value_interventions'] = {
        'baseline_new': newv, 'baseline_follower_count': len(followers),
        'tests': vtests,
    }
    # exact follower removal at next step
    f_removal = []
    for f in followers:
        excl = {(f['actor'], f['offset'], tuple(f['word']), 'SMC')}
        ns, resf = R20.model_step(pre_next, 'SMC', excl)
        tgt_w = f['writes'][0]
        f_removal.append({
            'follower_identity': f['identity'],
            'baseline_target_new': tgt_w['new'],
            'removed_target_value': int(ns['rows'][tgt_w['key'][0]][tgt_w['key'][1]]),
            'target_changed_by_removal': int(ns['rows'][tgt_w['key'][0]][tgt_w['key'][1]]) != tgt_w['new'],
            'legal': C.is_legal_state(ns),
        })
    record['exact_follower_removal'] = f_removal
    # ---- feedback causal effect on upstream producer word and next step ----
    fb_tests = []
    for fi_global, f in enumerate(followers):
        rel = [(h['upstream'], h['follower_identity']) for h in fb_hits if h['follower_index'] == fi_global]
        if not rel:
            continue
        excl = {(f['actor'], f['offset'], tuple(f['word']), 'SMC')}
        post_no, res_no = R20.model_step(pre_next, 'SMC', excl)
        # next step baseline rstep+2 vs no follower
        if rstep + 2 <= 6:
            pre_b2, res_b2, post_b2 = base_steps[rstep + 1]
            pre_n2 = post_no
            post_n2, res_n2 = R20.model_step(post_no)
        else:
            pre_b2 = res_b2 = post_b2 = pre_n2 = res_n2 = post_n2 = None
        rows_changed = [x for x in C.diff(post_next['rows'], post_no['rows'])
                        if st.M <= x[1] < st.BORN]
        for u, _ in rel:
            uoff = u['offset']
            # word content baseline vs no-follower at post_next
            idx0 = st.M + uoff
            word_b = tuple(int(post_next['rows'][u['actor']][idx0 + i]) for i in range(4))
            word_n = tuple(int(post_no['rows'][u['actor']][idx0 + i]) for i in range(4))
            acc_b = _role_info(res_b2, u['actor'], uoff) if res_b2 is not None else []
            acc_n = _role_info(res_n2, u['actor'], uoff) if res_n2 is not None else []
            # X-only restore rows baseline, keep no-follower history
            Xrestore = None
            if pre_n2 is not None:
                sx = dict(pre_n2, rows=pre_b2['rows'])
                if C.is_legal_state(sx):
                    nsx, resx = R20.model_step(sx)
                    Xrestore = {
                        'legal': True, 'legal_output': C.is_legal_state(nsx),
                        'accepted_upstream_offset': _role_info(resx, u['actor'], uoff),
                    }
                else:
                    Xrestore = {'legal': False}
            fb_tests.append({
                'upstream': u,
                'follower_identity': f['identity'],
                'follower_productive': f['productive'],
                'post_next_rows_changed_count': len(rows_changed),
                'upstream_word_with_follower': list(word_b),
                'upstream_word_without_follower': list(word_n),
                'word_changed_by_follower': word_b != word_n,
                'next_step_upstream_accepted_with': acc_b,
                'next_step_upstream_accepted_without': acc_n,
                'next_step_upstream_processing_changed': acc_b != acc_n,
                'X_only_restore': Xrestore,
                'legal_no_follower': C.is_legal_state(post_no),
            })
    record['feedback_causal_tests'] = fb_tests
    # ---- persistent source/source-group suppression test ----
    source_ids = []
    for g in jrec['antecedents']:
        for a in g:
            wr = a['writer']
            source_ids.append((wr[0], wr[2], tuple(wr[3]), 'SMC'))
    source_ids = sorted(set(source_ids))
    # exclude source identities on every step from source writer step onward/all 1..6
    suppress = {k: set(source_ids) for k in range(1, 7)}
    stepsS, _ = _run_steps(base_start, 6, suppress)
    preS_r, resS_r, postS_r = stepsS[rstep - 1]
    preS_next, resS_next, postS_next = stepsS[rstep] if rstep < 6 else (None, None, None)
    consS = _role_info(resS_r, ractor, roff)
    consS_same = _role_info(resS_r, ractor, roff, rword)
    # any replacement accepted at consumer offset/output key at rstep
    accepted_r_roles = []
    replacement_writes = []
    replacement_idents = []
    for r in resS_r['accepted_token_obj']:
        if r.kind != 'SMC':
            continue
        writes = []
        for kk, v in r.writes:
            kk = tuple(kk)
            recw = {'key': [kk[0], kk[1]], 'offset': kk[1] - st.M,
                    'value': int(v), 'old': int(resS_r['X'][kk[0]][kk[1]]),
                    'new': int(resS_r['rows_out'][kk[0]][kk[1]])}
            writes.append(recw)
            if kk == key and recw['old'] != recw['new'] and recw['new'] == newv:
                replacement_writes.append({'offset': r.address - st.M,
                                           'word': list(r.word), 'write': recw})
                replacement_idents.append((r.actor, r.address - st.M, tuple(r.word), 'SMC'))
        accepted_r_roles.append({'offset': r.address - st.M, 'word': list(r.word),
                                 'writes': writes})
    followers_S = _actual_get_followers(resS_next, key, int(preS_next['rows'][key[0]][key[1]])) if resS_next else []
    followers_S_new = [f for f in followers_S if f['reads_key_value'] == newv]
    # replacement exact removal from suppressed trajectory at rstep
    repl_removal = []
    for repl_id in sorted(set(replacement_idents)):
        # rerun suppressed pre-rstep state before rstep (need state before rstep)
        # stepsS[rstep-1] is step rstep; pre state = stepsS[rstep-1][0]
        pre_sr = stepsS[rstep - 1][0]
        excl = {repl_id}
        pD, rD = R20.model_step(pre_sr, 'SMC', set(source_ids) | excl)
        if rstep < 6:
            # next step under persistent source suppression
            nD, resDn = R20.model_step(pD, 'SMC', set(source_ids))
            fD = _actual_get_followers(resDn, key, int(pD['rows'][key[0]][key[1]]))
            fD_new = [f for f in fD if f['reads_key_value'] == newv]
        else:
            fD, fD_new = [], []
        repl_removal.append({
            'replacement_identity': [repl_id[0], repl_id[1], list(repl_id[2]), repl_id[3]],
            'legal': C.is_legal_state(pD),
            'key_after_removal': int(pD['rows'][key[0]][key[1]]),
            'followers_reading_new_value_after_removal': len(fD_new),
            'followers_reading_after_removal_any_value': len(fD),
        })
    # followers feedback into replacement producer word spans
    repl_words = [(w['offset'], tuple(w['word'])) for w in replacement_writes]
    repl_feedback = []
    if rstep < 6 and resS_next is not None:
        for fi, f in enumerate(followers_S_new):
            for w in f['writes']:
                toff = w['key'][1] - st.M
                for off, word in repl_words:
                    if off <= toff <= off + 3:
                        repl_feedback.append({'follower_identity': f['identity'],
                                              'follower_productive': f['productive'],
                                              'write': w, 'replacement_producer_offset': off,
                                              'replacement_producer_word': list(word)})
    # later steps under suppression: output key writers and replacement offsets
    later = []
    for idx in range(rstep, 6):  # steps rstep+1 .. 6
        preL, resL, postL = stepsS[idx]
        stepno = idx + 1
        wkey = []
        atoffs = []
        for r in resL['accepted_token_obj']:
            if r.kind != 'SMC':
                continue
            for kk, v in r.writes:
                kk = tuple(kk)
                if kk == key:
                    wkey.append({'offset': r.address - st.M, 'word': list(r.word),
                                 'value': int(v), 'old': int(resL['X'][kk[0]][kk[1]]),
                                 'new': int(resL['rows_out'][kk[0]][kk[1]])})
            if repl_words and any(r.address - st.M == off for off, word in repl_words):
                atoffs.append({'offset': r.address - st.M, 'word': list(r.word),
                               'writes': [{'key': [tuple(kk)[0], tuple(kk)[1]],
                                           'value': int(v)} for kk, v in r.writes]})
        into_repl = []
        for r in resL['accepted_token_obj']:
            if r.kind != 'SMC':
                continue
            for kk, v in r.writes:
                kk = tuple(kk)
                toff = kk[1] - st.M
                for off, word in repl_words:
                    if off <= toff <= off + 3:
                        into_repl.append({
                            'writer_identity': [r.actor, r.address - st.M, list(r.word), 'SMC'],
                            'write': {'key': [kk[0], kk[1]],
                                      'offset': toff, 'value': int(v),
                                      'old': int(resL['X'][kk[0]][kk[1]]),
                                      'new': int(resL['rows_out'][kk[0]][kk[1]])},
                            'replacement_producer_offset': off,
                            'replacement_producer_word': list(word),
                            'word_changed': int(preL['rows'][kk[0]][kk[1]]) != int(postL['rows'][kk[0]][kk[1]]),
                        })
        causal_repl_feedback = []
        if into_repl and repl_words:
            # exact remove each distinct feedback writer at this step and compare producer word content
            for write_rec in into_repl:
                wid = tuple(write_rec['writer_identity'])
                pre_this = stepsS[idx][0]  # state before step stepno
                ex = set(source_ids) | {(wid[0], wid[1], tuple(wid[2]), 'SMC')}
                p_no, r_no = R20.model_step(pre_this, 'SMC', ex)
                off = write_rec['replacement_producer_offset']
                idx0 = st.M + off
                wb = tuple(int(postL['rows'][1][idx0 + i]) for i in range(4))
                wn = tuple(int(p_no['rows'][1][idx0 + i]) for i in range(4))
                causal_repl_feedback.append({
                    'writer_identity': list(write_rec['writer_identity']),
                    'step': stepno,
                    'producer_word_with': list(wb),
                    'producer_word_without': list(wn),
                    'producer_word_changed_by_writer': wb != wn,
                    'legal': C.is_legal_state(p_no),
                })
        later.append({'step': stepno, 'key_value': int(postL['rows'][key[0]][key[1]]),
                      'key_writers': wkey, 'accepted_at_replacement_offsets': atoffs,
                      'writers_into_replacement_word_spans': into_repl,
                      'writers_into_replacement_word_causal': causal_repl_feedback})
    record['persistent_source_suppression'] = {
        'source_identities': [[a, b, list(c), d] for a, b, c, d in source_ids],
        'legal_all_steps': all(C.is_legal_state(stp[2]) for stp in stepsS),
        'commit_steps': sum(1 for stp in stepsS if stp[1]['status'] == 'COMMIT'),
        'consumer_steps_after_suppression': {
            'rstep': rstep,
            'same_consumer_present': bool(consS_same),
            'consumer_at_offset_anyword': consS,
            'accepted_roles_at_rstep': accepted_r_roles,
            'output_key_value': int(postS_r['rows'][key[0]][key[1]]),
            'baseline_output_new': newv,
            'replacement_writes_at_output_key': replacement_writes,
            'production_maintained_or_replaced_at_output':
                bool(consS_same) or bool(replacement_writes),
        },
        'immediate_follower_after_suppression': followers_S,
        'followers_reading_new_value_after_suppression': followers_S_new,
        'replacement_removal_tests': repl_removal,
        'followers_feedback_to_replacement_producer_word': repl_feedback,
        'later_steps_after_suppression': later,
        'same_consumer_and_follower_maintained':
            bool(consS_same) and len(followers_S) > 0,
        'production_function_maintained_via_feedback':
            bool(consS_same) and len(followers_S) > 0,
    }
    record['native_calls'] = tuple(C.NATIVE_GUARD)
    return record


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--archive', type=Path, default=C.ARCHIVE_DEFAULT)
    ap.add_argument('--d-r9', type=Path, default=HERE / 'd_r9_increment_result.json')
    ap.add_argument('--workers', type=int, default=8)
    ap.add_argument('--out', type=Path, required=True)
    args = ap.parse_args()
    if sha_file(HERE / 'c_uh2_r20_smc_consumed_reformation.py') != R20_SCRIPT_SHA:
        raise RuntimeError('R20 script SHA mismatch')
    if sha_file(HERE / 'c_uh2_r20_smc_consumed_reformation_result.json') != R20_RESULT_SHA:
        raise RuntimeError('R20 result SHA mismatch')
    if sha_file(HERE / 'c_uh2_r18_dual_role_conflict_composition.py') != R18_SHA:
        raise RuntimeError('R18 SHA mismatch')
    if sha_file(HERE / 'c_uh2_r12_musc1_prototype.py') != R12_SHA:
        raise RuntimeError('R12 SHA mismatch')
    if sha_file(HERE / 'c_uh2_mcl1_r9_core.py') != CORE_SHA:
        raise RuntimeError('core SHA mismatch')
    if sha_file(args.d_r9) != D_R9_SHA:
        raise RuntimeError('D R9 SHA mismatch')
    D9 = json.loads(args.d_r9.read_bytes())
    C.install_guard()
    join_records, origins = load_d_inputs()
    jrs = join_records['records']
    ors = origins['records']
    if len(jrs) != 12 or len(ors) != 12:
        raise RuntimeError('D12 input count mismatch')
    items = []
    for o in ors:
        items.append((o, join_for_origin(jrs, o)))
    archive = str(args.archive)
    all_native = []
    with concurrent.futures.ProcessPoolExecutor(max_workers=args.workers,
                                                initializer=init_worker,
                                                initargs=(archive,)) as ex:
        case_records = list(ex.map(task_case, items, chunksize=1))
    for r in case_records:
        all_native.extend(r.get('native_calls', ()))
    # fixed 4-step summary + label erasure via R20 unchanged task_branch
    branch_args = [(fx, sb, archive) for fx in FIXTURES for sb in ('F', 'C')]
    with concurrent.futures.ProcessPoolExecutor(max_workers=args.workers,
                                                initializer=init_worker,
                                                initargs=(archive,)) as ex:
        branch_results = list(ex.map(R20.task_branch, branch_args, chunksize=1))
    fixed4 = collections.Counter()
    label = collections.Counter()
    for r in branch_results:
        fixed4.update({k: v for k, v in r['summary'].items()
                       if k not in ('max_requested_cost', 'max_charged_cost', 'min_charged_cost')})
        fixed4['max_requested_cost'] = max(fixed4.get('max_requested_cost', 0),
                                           r['summary'].get('max_requested_cost', 0))
        fixed4['max_charged_cost'] = max(fixed4.get('max_charged_cost', 0),
                                         r['summary'].get('max_charged_cost', 0))
        fixed4['min_charged_cost'] = (min(fixed4['min_charged_cost'], r['summary']['min_charged_cost'])
                                      if 'min_charged_cost' in fixed4 else r['summary']['min_charged_cost'])
        label.update(r['label_erasure'])
        all_native.extend(r.get('native_calls', ()))
    reg_summary, reg_records = R20.firstfill_regression(D9, args.archive)
    # aggregate
    summary = collections.Counter()
    for rec in case_records:
        summary['cases'] += 1
        summary['right_censored_d12'] += int(rec['right_censored_in_d'])
        summary['observable_d12'] += int(not rec['right_censored_in_d'])
        fc = rec['immediate_follower_count']
        summary['cases_with_immediate_actual_get_follower'] += int(fc > 0)
        summary['immediate_followers_total'] += fc
        summary['immediate_productive_followers_total'] += rec['immediate_productive_follower_count']
        summary['cases_with_feedback_upstream_word'] += int(rec['has_feedback_to_upstream_word'])
        summary['feedback_hits_total'] += len(rec['feedback_to_upstream_word_hits'])
        summary['feedback_productive_hits'] += sum(1 for h in rec['feedback_to_upstream_word_hits'] if h['follower_productive'])
        cr = rec['consumer_removal']
        summary['consumer_removal_legal'] += int(cr['legal_post'])
        summary['consumer_removal_baseline_new_followers'] += cr['baseline_new_value_actual_get_followers']
        summary['consumer_removal_removed_value_followers'] += cr['followers_reading_removed_value']
        summary['consumer_removal_cases_with_followers_affected'] += int(
            cr['baseline_followers_count'] > 0 and
            cr['baseline_new_value_actual_get_followers'] == 0)
        for vt in rec['output_value_interventions']['tests']:
            if not vt.get('legal'):
                summary['value_illegal'] += 1
                continue
            summary['value_tests_total'] += 1
            summary['value_tests_legal'] += 1
            if rec['immediate_follower_count'] > 0:
                summary['value_tests_on_follower_cases'] += 1
                if vt['follower_count'] > 0:
                    summary['value_tests_followers_present'] += 1
                if vt['productive_follower_count'] > 0:
                    summary['value_tests_productive_followers'] += 1
                if vt['same_baseline_follower_identities']:
                    summary['value_tests_same_baseline_follower'] += 1
        for fr in rec['exact_follower_removal']:
            summary['follower_removals_tested'] += 1
            summary['follower_removals_legal'] += int(fr['legal'])
            summary['follower_removals_change_target'] += int(fr['target_changed_by_removal'])
        for ft in rec['feedback_causal_tests']:
            summary['feedback_causal_tests'] += 1
            summary['feedback_word_changed_by_follower'] += int(ft['word_changed_by_follower'])
            summary['feedback_next_upstream_processing_changed'] += int(ft['next_step_upstream_processing_changed'])
            summary['feedback_legal'] += int(ft['legal_no_follower'])
        ps = rec['persistent_source_suppression']
        summary['source_suppression_legal_all'] += int(ps['legal_all_steps'])
        summary['source_suppression_consumer_same_present'] += int(
            ps['consumer_steps_after_suppression']['same_consumer_present'])
        summary['source_suppression_production_output_maintained_or_replaced'] += int(
            ps['consumer_steps_after_suppression']['production_maintained_or_replaced_at_output'])
        summary['source_suppression_followers_after'] += len(ps['immediate_follower_after_suppression'])
        summary['source_suppression_production_maintained_via_feedback'] += int(
            ps['production_function_maintained_via_feedback'])
        summary['source_suppression_same_consumer_and_follower_maintained'] += int(
            ps['same_consumer_and_follower_maintained'])
        summary['source_suppression_replacement_writer_cases'] += int(
            bool(ps['consumer_steps_after_suppression']['replacement_writes_at_output_key']))
        summary['source_suppression_followers_reading_new_value'] += len(
            ps['followers_reading_new_value_after_suppression'])
        summary['source_suppression_feedback_to_replacement_producer'] += len(
            ps['followers_feedback_to_replacement_producer_word'])
        summary['source_suppression_later_feedback_to_replacement_producer'] += sum(
            len(x['writers_into_replacement_word_spans'])
            for x in ps['later_steps_after_suppression'])
        summary['source_suppression_later_feedback_causal_word_changes'] += sum(
            1 for x in ps['later_steps_after_suppression']
            for y in x['writers_into_replacement_word_causal']
            if y['producer_word_changed_by_writer'])
        for rt in ps['replacement_removal_tests']:
            summary['source_suppression_replacement_removal_tests'] += 1
            summary['source_suppression_replacement_removal_legal'] += int(rt['legal'])
            summary['source_suppression_replacement_removal_removes_new_followers'] += int(
                rt['followers_reading_new_value_after_removal'] < len(
                    ps['followers_reading_new_value_after_suppression']))
    out = {
        'schema': 'C_UH2_R21_FEEDBACK_CONSUMPTION_REPLACEMENT_V1',
        'role': 'B/C R21 zero-native feedback consumption / developmental replacement test; pending independent D audit and A adjudication',
        'status': 'R21_ZERO_NATIVE_SUBMITTED_FOR_INDEPENDENT_D_AUDIT',
        'inputs': {
            'r20_script_sha256': R20_SCRIPT_SHA,
            'r20_result_sha256': R20_RESULT_SHA,
            'd_r20_join_gzip_sha256': D_JOIN_GZ_SHA,
            'd_r20_join_logical_sha256': D_JOIN_LOGICAL_SHA,
            'd_r20_origins_gzip_sha256': D_ORIGINS_GZ_SHA,
            'd_r20_origins_logical_sha256': D_ORIGINS_LOGICAL_SHA,
            'r18_sha256': R18_SHA, 'r12_sha256': R12_SHA,
            'core_sha256': CORE_SHA, 'd_r9_sha256': D_R9_SHA,
            'input_commit': '4766747240b3037e7be7cd2e117ad7220b1dee02',
        },
        'candidate_contract': {
            'candidate': 'unchanged R20 SMC law (no tuning/new roles/windows)',
            'targeted_scope': 'fixed archived 18 starts; extend D R20 observation to steps 5/6 only to resolve the 9 step-4 right-censored D12 join outputs and observe one feedback-effect step on upstream mechanism; no new starts/candidate/horizon beyond this censoring resolution',
            'R21_question': 'actual accepted declared-GET productive downstream consumption of newly formed output, causal feedback to upstream producing rule word/version, and maintenance/replacement after persistent source suppression',
        },
        'summary': {
            'd12_cases': dict(summary),
            'fixed4_trajectory': dict(fixed4),
            'label_erasure': dict(label),
            'regression_60_firstfill': reg_summary,
            'grant': int(st.GRANT),
        },
        'case_records': case_records,
        'regression_records': reg_records,
        'boundary': [
            'Zero-native only; unchanged SMC meta-law and fixed archived starts; no natural run/READY/old budget reuse/D04/source/Stage9/10.',
            'Step 5/6 targeted extension only for D R20 12 fixed joins to resolve 9 right-censored outputs and observe one feedback effect; not general horizon expansion or new search/target blind candidate.',
            'Immediate followers counted only by actual accepted declared GET of the committed changed output value; productive requires actual downstream target material change; nonproductive follower and all absences reported.',
            'Feedback to upstream words only when follower target falls inside an upstream producer rule-word span from D join antecedents/edges; causal effect requires word content change and/or next-step upstream accepted processing change; all unmet cases reported.',
            'Persistent source suppression excludes the D join antecedent source writer identities on every step; maintained/replaced production requires consumer/follower actual output or function after suppression; failure recorded NEGATIVE.',
            'All cases are fixed archived counterfactuals, not natural independent mechanisms or historical genesis; fusion/label negative controls inherited from R20 and label 72/72; no irreducibility claim.',
        ],
        'native_calls': sorted(set(all_native)),
    }
    args.out.write_text(json.dumps(out, ensure_ascii=False, sort_keys=True, indent=2) + '\n')
    print(json.dumps({'summary': out['summary'], 'native_calls': out['native_calls']},
                     ensure_ascii=False, sort_keys=True, indent=2, default=str))


if __name__ == '__main__':
    main()
