#!/usr/bin/env python3
"""U1H1 zero-native historical forensics on U1-R G0/G1 original archives.

Reads only fixed archived world.jsonl.gz/result.json/SHA/RESULT files; does not
invoke u1r.step, replay machine transitions, create synthetic fixtures, or rerun
old algebra. Verifies two concrete event chains and their accumulation-loss
physical transitions.
"""
from __future__ import annotations
import gzip, hashlib, json, sys
from pathlib import Path

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
PINS = {
    'artifacts/U1_R_G0/world.jsonl.gz':
        'c054d05c856fa869903b08b65f613a41cfd8d62c45049bdb0afa5e8462958ba2',
    'artifacts/U1_R_G1/world.jsonl.gz':
        '4b938e583df5334783964badc241ccb0b234dada79842f7012c4936964fab04c',
    'artifacts/U1_R_G0/result.json':
        '75ec5708866ac043fac7820de6bf591d0fcd1a78a156a6dfd261b8b4b1071690',
    'artifacts/U1_R_G1/result.json':
        '5d4542170b862d62750501ca11d9599f720025286e845a1e26f4ebee9264c4ce',
    'artifacts/U1_R_G0/SHA256SUMS':
        'f8c3f52818fe51ce28fcf25e00d615091cf6c2355f95755ca3886d28fe08bb73',
    'artifacts/U1_R_G1/SHA256SUMS':
        '3bcef59b31fb83f9b4fbeac284c3316849150240f06dee2c53fc464269100dd9',
    'artifacts/U1_R_G0/RESULT.md':
        '338d7f2166f9c3a84ac4342da1a7c2d59ee755ac168ba1c1f7339a0af0955d7e',
    'artifacts/U1_R_G1/RESULT.md':
        '8af4297d9cd9c140c54e14cd03bb430889d84a0415946bd24853fa9897dabc34',
}


def sha(b):
    return hashlib.sha256(b).hexdigest()


def strict_loads(s):
    def hook(pairs):
        d = {}
        for k, v in pairs:
            if k in d:
                raise ValueError('duplicate key')
            d[k] = v
        return d
    def bad(x):
        raise ValueError('nonfinite')
    return json.loads(s, object_pairs_hook=hook, parse_constant=bad)


def check_pins():
    out = {}
    for rel, exp in PINS.items():
        p = ROOT / rel
        ok = p.is_file() and sha(p.read_bytes()) == exp
        out[rel] = {'exists': p.is_file(), 'sha_ok': ok}
    return {'ok': all(v['sha_ok'] for v in out.values()), 'files': out}


def load_archive(rel, version):
    raw = (ROOT / rel).read_bytes()
    logical = gzip.decompress(raw)
    rows = [strict_loads(l) for l in logical.decode('utf-8').splitlines()]
    return rows, sha(logical)


def rows_of(r, version):
    img = r['image']
    return img['rows'] if version == 'G0' else img['base']['rows']


def material_word(r, version, row=0, offset=0, length=4):
    return rows_of(r, version)[row][9 + offset:9 + offset + length]


def accepted_writes(r, actor=None, kind=None, field=None):
    out = []
    for rel in r.get('accepted', []):
        if actor is not None and rel.get('actor') != actor:
            continue
        if kind is not None and rel.get('kind') != kind:
            continue
        for f, v in rel.get('writes', []):
            if field is None or f == field:
                out.append({'actor': rel['actor'], 'address': rel['address'],
                            'kind': rel['kind'], 'word': rel['word'],
                            'field': f, 'value': v})
    return out


def any_accepted_reads_value(rows_from, rows_to, field, value):
    """Check later accepted relations reading field==value (excluding target
    old reads of a WRITE to the same field where value is just old target)."""
    hits = []
    for idx in range(rows_from, rows_to):
        r = records_gateway['current'][idx]
        fields_written = {tuple(w[0]) for rel in r.get('accepted', []) for w in rel.get('writes', [])}
        for rel in r.get('accepted', []):
            reads = dict((tuple(k), v) for k, v in rel.get('reads', []))
            if tuple(field) in reads and reads[tuple(field)] == value:
                is_target_old = (rel.get('kind') == 'WRITE' and
                                 tuple(field) in {tuple(w[0]) for w in rel.get('writes', [])})
                hits.append({'step_index': idx, 'tick': r.get('tick'),
                             'actor': rel.get('actor'), 'address': rel.get('address'),
                             'kind': rel.get('kind'), 'word': rel.get('word'),
                             'target_old_write_read': is_target_old})
    return hits


records_gateway = {'current': []}


def verify_instance_A(G0, G1, result1):
    """Formed material rule word -> SET0 P0=17 -> immediate HALT/lifecycle loss."""
    out = {}
    for version, recs in (('G0', G0), ('G1', G1)):
        r296, r297, r298 = recs[296], recs[297], recs[298]
        key = {
            'segment': r296.get('segment'),
            'source_boundary': r296.get('source_boundary'),
            'profile': r296.get('profile'),
            'tick_296_4449': r296.get('tick'),
            'tick_297_4450': r297.get('tick'),
            'tick_298_4451': r298.get('tick'),
            'word_before_296_off0_3': material_word(r296, version),
            'word_after_296_off0_3': material_word(r296, version),
        }
        # Note: material_word on r296 gives after image; pre_rel gives before relation.
        pre296 = r296['pre_rel'][0][9:13]
        aft296 = rows_of(r296, version)[0][9:13]
        pre297 = r297['pre_rel'][0][9:13]
        aft297 = rows_of(r297, version)[0][9:13]
        accepted_w296 = accepted_writes(r296, actor=0, kind='WRITE', field=[0, 9])
        accepted_set0_297 = accepted_writes(r297, actor=0, kind='SET0', field=[0, 2])
        accepted_halt_297 = accepted_writes(r297, actor=0, kind='HALT', field=[0, 1])
        halt_old = None
        for rel in r297.get('accepted', []):
            if rel.get('actor') == 0 and rel.get('kind') == 'HALT' and rel.get('address') == 36:
                for k, v in rel.get('reads', []):
                    if k == [0, 1]:
                        halt_old = v
        out[version] = {
            'halt_old_S_row0': halt_old,
            'record_indices': [296, 297, 298],
            'ticks': [r296['tick'], r297['tick'], r298['tick']],
            'profile': r296.get('profile'),
            'segment': r296.get('segment'),
            'source_boundary': r296.get('source_boundary'),
            'pre_rel_word_296': pre296,
            'after_word_296': aft296,
            'pre_rel_word_297': pre297,
            'after_word_297': aft297,
            'write_296_actor0_addr36_field_0_9_value1': accepted_w296,
            'set0_297_actor0_addr0_writes_0_2_17': accepted_set0_297,
            'halt_297_actor0_addr36_writes_0_1_3': accepted_halt_297,
            'after_S_296': [row[1] for row in rows_of(r296, version)],
            'after_S_297': [row[1] for row in rows_of(r297, version)],
            'after_P0_297': rows_of(r297, version)[0][2],
            'accepted_298_count': len(r298.get('accepted', [])),
            'pre_rel_word_298': r298['pre_rel'][0][9:13],
            'later_accepted_302_298_303': [len(recs[i].get('accepted', [])) for i in range(298, 304)],
            'end_S_303': [row[1] for row in rows_of(recs[303], version)],
            'end_live_count': sum(1 for row in rows_of(recs[303], version) if row[1] == 2),
        }
        out[version]['word_formed'] = (pre296 == [0, 0, 0, 1] and aft296 == [1, 0, 0, 1])
        out[version]['rule_executed_successor'] = (pre297 == [1, 0, 0, 1] and
            bool(accepted_set0_297) and accepted_set0_297[0]['value'] == 17)
        out[version]['carrier_halted_same_transition'] = bool(accepted_halt_297) and out[version]['after_S_297'][0] == 3
        out[version]['no_further_accepted_relations'] = all(x == 0 for x in out[version]['later_accepted_302_298_303'])
        out[version]['output_17_unconsumed'] = not any(
            any(tuple(f) == (0, 2) for f, v in rel.get('reads', []))
            for i in range(298, 304) for rel in recs[i].get('accepted', []))
        out[version]['rule_state_not_same_next_pre'] = (out[version]['pre_rel_word_298'] != [1, 0, 0, 1])
        out[version]['no_live_endpoint'] = out[version]['end_live_count'] == 0
    # G1 result counterfactual witness for field [0,9] at tick4450 unified
    wit = [w for w in result1.get('witnesses', []) if w.get('tick') == 4450 and
           w.get('profile') == 'unified' and w.get('field') == [0, 9]]
    out['G1_result_witnesses_matching'] = wit
    out['counterfactual_actual1_reverted0_removes_P0_17'] = (
        len(wit) == 1 and wit[0].get('actual') == 1 and wit[0].get('reverted') == 0 and
        [[0, 2], 17] in wit[0].get('effect_lost', []) and
        [[0, 4], 1] in wit[0].get('effect_lost', []))
    out['all_ok'] = all(out[v]['word_formed'] and out[v]['rule_executed_successor'] and
                        out[v]['halt_old_S_row0'] == 2 and
                        out[v]['carrier_halted_same_transition'] and
                        out[v]['no_further_accepted_relations'] and
                        out[v]['output_17_unconsumed'] and
                        out[v]['rule_state_not_same_next_pre'] and
                        out[v]['no_live_endpoint'] for v in ('G0', 'G1')) and \
                        out['counterfactual_actual1_reverted0_removes_P0_17']
    return out


def verify_instance_B(G1, result1):
    """Supply-chain value R0=2 -> firstfill=2, then overwritten next tick."""
    out = {}
    for idx, tick in ((241, 354), (242, 355), (243, 356), (247, 360)):
        r = G1[idx]
        out[str(idx)] = {
            'tick': r['tick'], 'segment': r.get('segment'),
            'source_boundary': r.get('source_boundary'), 'profile': r.get('profile'),
            'pre_rel_R0': r['pre_rel'][0][4],
            'after_R0': rows_of(r, 'G1')[0][4],
            'pre_rel_row1_off0': r['pre_rel'][1][9],
            'after_row1_off0': rows_of(r, 'G1')[1][9],
            'firstfill': r.get('firstfill'),
            'accepted_write_R0': accepted_writes(r, field=[0, 4]),
            'accepted_write_row1_off0': accepted_writes(r, field=[1, 9]),
            'after_S': [row[1] for row in rows_of(r, 'G1')],
        }
    out['step_354_writes_R0_2'] = any(w['value'] == 2 for w in out['241']['accepted_write_R0']) and out['241']['after_R0'] == 2
    out['step_355_consumes_R0_2_writes_firstfill_2'] = (
        out['242']['pre_rel_R0'] == 2 and out['242']['after_row1_off0'] == 2 and
        out['242']['firstfill'] == [[1, 0, 2]] and
        any(w['value'] == 2 for w in out['242']['accepted_write_row1_off0']))
    out['step_356_overwrites_firstfill_2_to_1'] = (
        out['243']['pre_rel_row1_off0'] == 2 and out['243']['after_row1_off0'] == 1 and
        any(w['value'] == 1 for w in out['243']['accepted_write_row1_off0']) and
        out['243']['firstfill'] == [] and
        G1[243].get('relation_changes') == [[[1, 9], 2, 1]])
    # result witness actual2/reverted0 changes firstfill2->0
    wit = [w for w in result1.get('witnesses', []) if w.get('tick') == 355 and
           w.get('profile') == 'compat' and w.get('field') == [0, 4]]
    out['G1_result_witness_355'] = wit
    out['counterfactual_R0_2_to_0_changes_firstfill'] = (
        len(wit) == 1 and wit[0].get('actual') == 2 and wit[0].get('reverted') == 0 and
        [[[1, 9], 2]] == wit[0].get('effect_lost') and
        [[1, 1, 0, 2]] == wit[0].get('firstfill_lost') and
        [[1, 1, 0, 0]] == wit[0].get('firstfill_gained'))
    out['old_value2_used_by_nontarget_consumer_after_356'] = [
        h for h in any_accepted_reads_value(244, 248, [1, 9], 2) if not h['target_old_write_read']]
    out['no_nontarget_consumer_uses_value2'] = len(out['old_value2_used_by_nontarget_consumer_after_356']) == 0
    out['row1_stays_pending_S1_at_window_end'] = out['247']['after_S'][1] == 1
    out['all_ok'] = all([out['step_354_writes_R0_2'],
                         out['step_355_consumes_R0_2_writes_firstfill_2'],
                         out['step_356_overwrites_firstfill_2_to_1'],
                         out['counterfactual_R0_2_to_0_changes_firstfill'],
                         out['no_nontarget_consumer_uses_value2'],
                         out['row1_stays_pending_S1_at_window_end']])
    return out


def main():
    pins = check_pins()
    G0, g0_log = load_archive('artifacts/U1_R_G0/world.jsonl.gz', 'G0')
    G1, g1_log = load_archive('artifacts/U1_R_G1/world.jsonl.gz', 'G1')
    res0 = strict_loads((ROOT / 'artifacts/U1_R_G0/result.json').read_text())
    res1 = strict_loads((ROOT / 'artifacts/U1_R_G1/result.json').read_text())
    archive_ok = (
        len(G0) == 320 and len(G1) == 320 and
        g0_log == res0.get('ledger_raw_sha256') and
        g1_log == res1.get('ledger_raw_sha256') and
        len({(r['tick'], r['before'], r['after']) for r in G0}) == 320 and
        len({(r['tick'], r['before'], r['after']) for r in G1}) == 320
    )
    records_gateway['current'] = G1
    A = verify_instance_A(G0, G1, res1)
    B = verify_instance_B(G1, res1)
    ok = pins['ok'] and archive_ok and A['all_ok'] and B['all_ok']
    return {
        'task': 'U1H1_HISTORICAL_EFFECTIVE_MECHANISM_ORIGIN_AND_ACCUMULATION_LOSS_FORENSICS',
        'role': 'B/C/Codex',
        'deliverable_kind': 'zero-native historical event-chain forensics on fixed U1-R G0/G1 archives; no step/run/synthetic/algebra replay',
        'natural_run': False, 'ready_to_run': False, 'native_step_calls': 0,
        'evidence_pins': pins,
        'archive_integrity': {
            'ok': archive_ok, 'g0_rows': len(G0), 'g1_rows': len(G1),
            'g0_logical_sha': g0_log, 'g1_logical_sha': g1_log,
            'unique_keys': [len({(r['tick'], r['before'], r['after']) for r in G0}),
                            len({(r['tick'], r['before'], r['after']) for r in G1})],
        },
        'instance_A_material_rule_origin_set0_halt_loss': A,
        'instance_B_R0_firstfill_overwrite_loss': B,
        'historical_evidence_class': {
            'G0_G1_archive_kind': 'fixed U1-R engineering history over original stored segments/preimages; not natural lineage, not synthetic fixture; archived complete transition ledgers',
            'instance_A_seen_in_G0_and_G1': True,
            'instance_B_G1_counterfactual_witness_from_fixed_result': True,
            'no_new_machine_run': True,
            'no_old_algebra_or_synthetic_fixture': True,
        },
        'derived_structural_constraints': {
            'C1_live_carrier_and_reentry': 'A newly formed material rule mechanism needs a legally live carrier or successor read path after executing; in Instance A SET0 executes at tick4450 while actor0 HALT writes S2->3 in same transition; tick4451 input mutates rule cells and no accepted relation executes despite occupied S3; output P0=17 unconsumed, no live endpoint. Physical transition: accepted HALT field[0,1] 2->3 and lifecycle gate S!=2 blocks derive; loss of accumulation through carrier death/no re-entry.',
            'C2_output_consumption_or_persistent_state': 'Instance B: joint READ/LOAD at tick354 writes R0=2; tick355 accepted WRITE consumes R0=2 and first-fills row1 offset0=2; G1 counterfactual witness actual2/reverted0 removes firstfill2->0; tick356 accepted WRITE overwrites same cell 2->1 and no non-target consumer ever reads old value2; row1 remains pending S1 to window end. Physical transition: next accepted WRITE field[1,9] 2->1 without consumer/retention path; contribution lost by overwrite.',
            'C3_transient_material_rule_identity': 'Material word at row0 offsets0..3 changed [0,0,0,1] -> [1,0,0,1] by accepted WRITE field[0,9]=1; next pre_rel word [1,0,0,1] supports SET0; tick4451 pre_rel word [1,1,0,1] after input mutation no longer same; without live access/preservation, rule identity is transient material coincidence rather than accumulated mechanism state.',
            'D_T1_01_comparison': 'Real history exhibits a different loss mechanism than abstract rectangle-band first/last selection: formed rule executes once then carrier lifecycle HALT blocks future relation derivation (A); supply value produces firstfill then next accepted write overwrites with no consumer (B). It supports T1 kernel/path constraints as necessary but shows concrete physical loss sites are lifecycle/eligibility, overwrite without consumption, and transient rule carrier; not proof all designs impossible.'
        },
        'falsifiable_predictions_for_future_machine': [
            'Any candidate preserving formed rule function must keep a legally readable/live carrier or successor path across the transition after formation; if carrier is HALTed without successor, rule prediction is one-shot and cannot accumulate.',
            'Any new material/register product must be consumed by a live reader or retained in readable state before the next overwriting transition; otherwise overwrite prediction holds (firstfill2->1 loss).',
            'A future machine that passes these two physical conditions on analogous histories should retain the actual P0=17/firstfill2 contribution across at least next live relation, unlike G0/G1 records; conversely failure to do so reproduces observed loss.',
            'No 92-grid expansion/more labels required by these records; requirements are legal carrier/lifecycle continuation, readable persistence/version, and consumer/re-entry path with cost.'
        ],
        'boundaries': {
            'not_natural_lineage': True,
            'not_machine_implementation': True,
            'no_92grid_conclusion': True,
            'no_full_history_identity': True,
            'stage9_10_not_passed': True,
        },
        'status': ('U1H1_HISTORICAL_MECHANISM_AND_LOSS_TRANSITIONS_VERIFIED'
                   if ok else 'U1H1_FORENSICS_FAIL'),
    }


if __name__ == '__main__':
    out = main()
    print(json.dumps(out, indent=2, sort_keys=True, ensure_ascii=False, allow_nan=False))
    sys.exit(0 if out['status'] == 'U1H1_HISTORICAL_MECHANISM_AND_LOSS_TRANSITIONS_VERIFIED' else 2)
