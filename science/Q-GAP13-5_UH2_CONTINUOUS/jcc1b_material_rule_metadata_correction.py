#!/usr/bin/env python3
"""Append-only correction for AUD-1049 metadata defect in audited result
7c7aeeb3; does not modify the audited files."""
from pathlib import Path
import hashlib, json
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
AUDITED = HERE / 'jcc1b_material_rule_consumption_analysis_result.json'
D_AUDIT = HERE / 'JCC1B_MATERIAL_RULE_FORMATION_INDEPENDENT_AUDIT.md'
assert hashlib.sha256(AUDITED.read_bytes()).hexdigest() == '53ed39d1f197c152a92039ff4fcd90dac3fb1fefc7a6e807921e09abb4177297'
assert hashlib.sha256(D_AUDIT.read_bytes()).hexdigest() == '479768c5726b48b57dce4443439c7304a9685197e794c07e25d0e02a0fe01a0f'
d = json.loads(AUDITED.read_bytes())
r4 = d['stage_records'][4]
r5 = d['stage_records'][5]
assert r4['word_addr8'] == [2, 1, 0, 0]
assert r4['word_addr20'] == [0, 1, 0, 0]
assert [0, 17, 2, 0] in r4['material_changes']
assert r5['word_addr8'] == [0, 1, 0, 0]
assert d['new_material_and_rules']['stage4_word_addr8'] == [0, 1, 0, 0]
assert d['new_material_and_rules']['stage4_word_addr8'] == r4['word_addr20']
out = {
    'schema': 'Q-GAP13-5-UH2-material-rule-metadata-correction/v1',
    'audited_commit': '7c7aeeb38c9a3114bf67961a339ea4df1df7a398',
    'audited_result_sha256': hashlib.sha256(AUDITED.read_bytes()).hexdigest(),
    'd_audit_commit': '2e2e0fe3453cb2dfb96db42ff501fe6292dbf463',
    'd_audit_sha256': hashlib.sha256(D_AUDIT.read_bytes()).hexdigest(),
    'defect_path': 'new_material_and_rules.stage4_word_addr8',
    'defect': 'copied records[4][word_addr20] instead of distinguishing stage4 addr8 pre/post word',
    'corrected_metadata': {
        'stage4_pre_word_addr8': r4['word_addr8'],
        'stage4_after_field17_write_word_addr8': [0, 1, 0, 0],
        'stage5_pre_word_addr8': r5['word_addr8'],
        'stage4_pre_word_addr20': r4['word_addr20'],
        'stage4_after_field17_write_word_addr20': r4['word_addr20'],
    },
    'preservation': 'audited program/result/CURRENT/HANDOFF not modified; this JSON is appended correction evidence',
    'canonical_claim': 'stage_records were already correct; only summary metadata path/source was wrong',
}
(HERE / 'jcc1b_material_rule_metadata_correction.json').write_bytes(
    json.dumps(out, sort_keys=True, separators=(',', ':'), allow_nan=False).encode() + b'\n')
print('correction written', out['corrected_metadata'])
