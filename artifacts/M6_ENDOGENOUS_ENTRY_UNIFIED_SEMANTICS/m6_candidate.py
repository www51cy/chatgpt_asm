#!/usr/bin/env python3
"""M6 zero-native foundational candidate.

Three core changes beyond M5:
  * Endogenous ordinary material entry: no researcher GENESIS/SINGLE label.
    A unit is qualified only after real ordinary frozen accepted processing
    fills a core cell from HOLE to ternary (provenance kind OLD_FILL) or after
    a real candidate formation writes its core (kind FORM). Plain INIT-only
    complete words do not qualify. No special seed provenance exists.
  * Unified post-old current subject/version snapshot: frozen step executes
    first; actual accepted writes (incl same-value/multi-writer) update
    versioned provenance; qualification is computed ONLY on the post-old
    current material/provenance, and only row1 S=1 (allocated child) is
    eligible. Old core writes changing signature/SEAL S1->S2 therefore cannot
    execute stale pre-old units or alter newborn/live subjects.
  * Strict bounded version domain/current production certificate: provenance
    cells are fixed 5-tuples (tick<=state.tick, 0<seq<=MAX_SEQ, known int kind,
    fixed MAX_WRITERS tuple sorted positive codes padded -1, value==material).
    Restore rejects negative/future ticks, negative/out-of-range seq, unknown
    kind, empty source, invalid value/mismatch, overflowing writers.
    Formation/feedback require actual accepted production in THIS transition
    plus matching current version/identity/value; forged provenance in a stored
    state grants no feedback without current production.

Uniform state/history-derived organization remains: aligned scan positions and
content-dependent product spans/first blank span, rule coefficients decoded by
eval_rule(P,R); formation uses effective current products and provenance writer
mix. No side tables/hidden selector/preloaded role/channel tables.
"""
from __future__ import annotations
import base64, hashlib, json, sys
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
U1R = ROOT / 'bases/U1-R/src'
if str(U1R) not in sys.path:
    sys.path.insert(0, str(U1R))
from u1r import state as st
import u1r

CANDIDATE_ID = 'M6-EUS-v1'
LAW_ID = 'M6-ENDOGENOUS-ENTRY-UNIFIED-SUBJECT-VERSION-v1'
UNIT_ALIGN = 4
SPAN_LEN = 11
UNIT_BASES = tuple(range(0, 82, UNIT_ALIGN))
MAX_WRITERS = 8
MAX_SEQ = 4096
MAX_WRITER_CODE = 999_999_999
HOLE = 3
TOKEN_READY = 1
ACK_READY = 1

KIND_INIT = 0
KIND_OLD_WRITE = 1
KIND_OLD_FILL = 2
KIND_OLD_CHANGE = 3
KIND_FORM = 4
KIND_PRODUCE = 5
KIND_FEEDBACK = 6
KIND_SINGLE = 7
KIND_NAMES = {
    KIND_INIT: 'INIT', KIND_OLD_WRITE: 'OLD_ACCEPTED_WRITE',
    KIND_OLD_FILL: 'OLD_ACCEPTED_FILL', KIND_OLD_CHANGE: 'OLD_STATE_CHANGE',
    KIND_FORM: 'M6_FORM', KIND_PRODUCE: 'M6_PRODUCE',
    KIND_FEEDBACK: 'M6_FEEDBACK', KIND_SINGLE: 'SINGLE_KEY',
}
VALID_KINDS = set(KIND_NAMES)

SCAN_COST = 1
PRODUCER_COST = 4
FORMATION_COST = 4
FEEDBACK_COST = 2
ARBITRATION_COST = 1
VERSION_UPDATE_COST = 1
CONFLICT_COST = 1
COMMIT_COST = 2
STRUCTURE = {
    'unit_align': UNIT_ALIGN,
    'span_len': SPAN_LEN,
    'scan_bases': list(UNIT_BASES),
    'product_offset': 8,
    'max_writers': MAX_WRITERS,
    'max_seq': MAX_SEQ,
    'max_writer_code': MAX_WRITER_CODE,
    'costs': {
        'scan_per_base': SCAN_COST, 'producer': PRODUCER_COST,
        'formation': FORMATION_COST, 'feedback': FEEDBACK_COST,
        'arbitration_per_group': ARBITRATION_COST,
        'version_update_per_cell': VERSION_UPDATE_COST,
        'conflict_per_rejected_group': CONFLICT_COST,
        'commit': COMMIT_COST,
    },
}
CANDIDATE_SHA = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
CORE_PINS = list(getattr(u1r, '_LOADED_CORE_PINS', ()))


def canon(x):
    return json.dumps(x, sort_keys=True, separators=(',', ':'), ensure_ascii=False).encode()


def sha(x):
    if isinstance(x, str):
        x = x.encode()
    return hashlib.sha256(x).hexdigest()


def _row(E=0, S=0, mat=None, parent=0, child=0):
    vals = [E, S, 0, 0, 0, 0, parent, child, 0]
    vals.extend([HOLE] * 92 if mat is None else mat)
    vals.append(0)
    return tuple(vals)


def _complete(block):
    return len(block) == 4 and all(v in (0, 1, 2) for v in block)


def sig_a(p):
    return (2 * p[1] + p[2] + 1) % 3


def sig_b(p):
    return (p[2] + 2 * p[3] + 2) % 3


def fword_for_p(p, ack=0):
    return (1, ack, sig_a(p), sig_b(p))


def _unit_signed(p, f):
    if not (_complete(p) and _complete(f)):
        return False
    if p[0] not in (0, 1) or f[0] != 1:
        return False
    return f[2] == sig_a(p) and f[3] == sig_b(p)


def eval_rule(p, R):
    a, b, c = p[1], p[2], p[3]
    r0, r1, r2 = R
    return ((a * r0 + b * r1 + c * r2 + r0 + 1) % 3,
            (b * r0 + c * r1 + a * r2 + r1 + 2) % 3,
            (c * r0 + a * r1 + b * r2 + r2 + 1) % 3)


def _pword_from_trits(p):
    return int(p[0]) * 27 + int(p[1]) * 9 + int(p[2]) * 3 + int(p[3])


def _fword_from_trits(f):
    return int(f[0]) * 27 + int(f[1]) * 9 + int(f[2]) * 3 + int(f[3])


def unit_writer_code(base, p, f):
    code = 500_000_000 + (int(base) % 100) * 1_000_000 + \
           _pword_from_trits(p) * 1_000 + _fword_from_trits(f) * 10 + 3
    if not (1 <= code <= MAX_WRITER_CODE):
        raise ValueError('writer code out of bounds')
    return code


def old_writer_code(rel, field, value):
    actor = int(rel.get('actor', 0)) % 256
    addr = int(rel.get('address', 0)) % 512
    word = rel.get('word', (0, 0, 0, 0))
    wc = 0
    for x in word:
        wc = wc * 3 + int(x) % 3
    wc %= 81
    kind = rel.get('kind', '')
    kc = sum(ord(ch) for ch in str(kind)) % 8
    row, col = int(field[0]), int(field[1])
    half = int(col) % 128
    code = 1 + (((((actor * 512 + addr) * 3 + row) * 128 + half) * 81 + wc) * 8 + kc)
    if code > MAX_WRITER_CODE:
        code = 1 + (code % (MAX_WRITER_CODE - 1))
    code += int(value) % 3
    return min(code, MAX_WRITER_CODE)


def old_change_writer_code(cell):
    return 400_000_000 + int(cell) * 1000 + 7


def single_writer_code(cell):
    return 900_000_000 + int(cell) * 100 + 7


def pack_writers(codes):
    uniq = sorted({int(c) for c in codes if int(c) > 0})
    if not uniq:
        raise ValueError('empty writer set')
    if len(uniq) > MAX_WRITERS:
        raise ValueError('writer set exceeds fixed bound')
    return tuple(uniq) + tuple(-1 for _ in range(MAX_WRITERS - len(uniq)))


def init_prov(mat):
    w = (0,) + tuple(-1 for _ in range(MAX_WRITERS - 1))
    return tuple((0, 0, KIND_INIT, w, int(v)) for v in mat)


def _validate_entry(c, e, mat_value, state_tick):
    if type(e) is not tuple or len(e) != 5:
        raise ValueError('provenance entry schema')
    tick, seq, kind, writers, value = e
    if any(type(x) is not int for x in (tick, seq, kind, value)):
        raise ValueError('provenance scalar type')
    if type(writers) is not tuple or len(writers) != MAX_WRITERS:
        raise ValueError('provenance writers schema')
    if any(type(x) is not int for x in writers):
        raise ValueError('provenance writer type')
    if not (0 <= value <= 3) or value != mat_value:
        raise ValueError('provenance value/material mismatch')
    if tick < 0 or tick > state_tick:
        raise ValueError('provenance tick domain')
    if seq < 0 or seq > MAX_SEQ:
        raise ValueError('provenance seq domain')
    if kind not in VALID_KINDS:
        raise ValueError('provenance kind domain')
    if kind == KIND_INIT:
        if tick != 0 or seq != 0 or writers[0] != 0 or any(x != -1 for x in writers[1:]):
            raise ValueError('INIT provenance schema')
        return
    # Non-init: first writer positive; remaining positive sorted then -1 pad.
    if writers[0] < 1 or writers[0] > MAX_WRITER_CODE:
        raise ValueError('provenance writer empty/invalid')
    seen_pad = False
    prev = 0
    for w in writers:
        if w == -1:
            seen_pad = True
            continue
        if seen_pad or type(w) is not int or w < 1 or w > MAX_WRITER_CODE or w <= prev:
            raise ValueError('provenance writer canonical/domain')
        prev = w
    if kind == KIND_SINGLE:
        if tick < 0 or tick > state_tick or seq < 1:
            raise ValueError('SINGLE provenance domain')
    else:
        if tick < 1 or tick > state_tick or seq < 1:
            raise ValueError('processed provenance tick/seq domain')


def _writers_codes(writers):
    return [w for w in writers if w >= 0]


def _unit_core_qualifies(prov, b):
    core = (b + 1, b + 2, b + 3, b + 4, b + 6, b + 7)
    kinds = [prov[c][2] for c in core]
    if any(k == KIND_SINGLE for k in kinds):
        return False
    return any(k in (KIND_OLD_FILL, KIND_FORM) for k in kinds)


def recognize_units(mat, prov):
    units = []
    invalid = []
    reserved = set()
    if len(prov) != 92:
        return units, invalid
    for b in UNIT_BASES:
        span = range(b, b + SPAN_LEN)
        if any(c in reserved for c in span):
            continue
        p = tuple(int(x) for x in mat[b:b + 4])
        f = tuple(int(x) for x in mat[b + 4:b + 8])
        if _unit_signed(p, f) and _unit_core_qualifies(prov, b):
            units.append({
                'base': b, 'block': list(range(b, b + 8)),
                'product': [b + 8, b + 9, b + 10],
                'p': p, 'f': f, 'rule_coeffs': list(p[1:4]),
                'core_kinds': [KIND_NAMES[prov[c][2]]
                               for c in (b + 1, b + 2, b + 3, b + 4, b + 6, b + 7)],
                'writer_code': unit_writer_code(b, p, f),
                'token_ready': p[0] == TOKEN_READY,
                'ack_ready': f[0] == ACK_READY,
            })
            reserved.update(span)
        elif _complete(p) and _complete(f) and f[0] == 1 and _unit_core_qualifies(prov, b):
            invalid.append({'base': b, 'p': p, 'f': f,
                            'reason': 'signature_mismatch'})
    return units, invalid


def find_blank_span(mat, units):
    reserved = set()
    for u in units:
        reserved.update(range(u['base'], u['base'] + SPAN_LEN))
    for b in UNIT_BASES:
        span = range(b, b + SPAN_LEN)
        if any(c in reserved for c in span):
            continue
        if all(mat[b + i] == HOLE for i in range(SPAN_LEN)):
            return b
    return None


def runtime_operand(state0, legacy_after, prov):
    token = state0.base.tape[state0.base.cursor]
    tok = int(token) % 3
    mat = legacy_after.base.rows[1][st.M:st.BORN]
    mat_sum = sum(int(v) for v in mat if v in (0, 1, 2)) % 3
    prov_sum = sum((e[0] + e[1] + e[2] + _writers_codes(e[3])[0] + e[4])
                   for e in prov) % 3
    tick = legacy_after.base.tick
    R = (tok, (mat_sum + prov_sum) % 3, tick % 3)
    return R, {
        'token_mod3': tok, 'material_trit_sum': mat_sum,
        'provenance_history_sum': prov_sum, 'tick_mod3': tick % 3,
        'operand_R': list(R),
    }


def _charge_credit(available, cost):
    if type(available) is not int or type(cost) is not int or available < 0 or cost < 0:
        raise ValueError('M6 credit accounting type')
    if cost > available:
        raise ValueError('M6 credit insufficient')
    return available - cost


@dataclass(frozen=True)
class M6World:
    state: st.HistoryWorld
    prov: tuple

    def __post_init__(self):
        if type(self.state) is not st.HistoryWorld:
            raise ValueError('M6 requires complete HistoryWorld')
        if type(self.prov) is not tuple or len(self.prov) != 92:
            raise ValueError('M6 provenance tuple required')
        mat = self.state.base.rows[1][st.M:st.BORN]
        for c, e in enumerate(self.prov):
            _validate_entry(c, e, int(mat[c]), self.state.base.tick)

    @classmethod
    def from_history(cls, hw):
        mat = list(hw.base.rows[1][st.M:st.BORN])
        return cls(hw, init_prov(mat))

    @property
    def tick(self):
        return self.state.base.tick

    @property
    def material(self):
        return tuple(int(x) for x in self.state.base.rows[1][st.M:st.BORN])

    def complete_image(self):
        return {'inner': self.state.image(),
                'provenance': [list(e[:4]) + [e[4]] for e in self.prov]}

    def complete_digest(self):
        return sha(canon(self.complete_image()))

    def inner_digest(self):
        return self.state.digest()

    def observe(self):
        mat = self.material
        units, invalid = recognize_units(mat, self.prov)
        return {
            'candidate_id': CANDIDATE_ID, 'law': LAW_ID, 'tick': self.tick,
            'inner_digest': self.inner_digest(),
            'complete_digest': self.complete_digest(),
            'material': list(mat),
            'provenance': [[e[0], e[1], KIND_NAMES[e[2]], list(e[3]), e[4]]
                           for e in self.prov],
            'recognized_units': units, 'invalid_blocks': invalid,
        }

    def checkpoint(self):
        inner = self.state.checkpoint()
        doc = {
            'candidate_id': CANDIDATE_ID, 'law': LAW_ID,
            'structure': STRUCTURE,
            'candidate_source_sha256': CANDIDATE_SHA,
            'core_pins': [list(x) for x in CORE_PINS],
            'u1r_checkpoint_b64': base64.b64encode(inner).decode('ascii'),
            'provenance': [[e[0], e[1], e[2], list(e[3]), e[4]] for e in self.prov],
        }
        payload = canon(doc)
        return b'{"candidate":' + payload + b',"sha256":"' + sha(payload).encode() + b'"}'

    @classmethod
    def restore(cls, data):
        if type(data) not in (bytes, str, bytearray):
            raise ValueError('checkpoint type')
        outer = json.loads(data.decode() if isinstance(data, (bytes, bytearray)) else data)
        if type(outer) is not dict or set(outer) != {'candidate', 'sha256'}:
            raise ValueError('checkpoint envelope')
        doc = outer['candidate']
        if type(doc) is not dict or outer['sha256'] != sha(canon(doc)):
            raise ValueError('checkpoint hash')
        if doc.get('candidate_id') != CANDIDATE_ID or doc.get('law') != LAW_ID:
            raise ValueError('candidate identity')
        if doc.get('structure') != STRUCTURE:
            raise ValueError('structure mismatch')
        if doc.get('candidate_source_sha256') != CANDIDATE_SHA:
            raise ValueError('candidate source mismatch')
        if doc.get('core_pins') != [list(x) for x in CORE_PINS]:
            raise ValueError('frozen core/source pins mismatch')
        inner = st.HistoryWorld.restore(base64.b64decode(doc['u1r_checkpoint_b64']))
        prov_raw = doc.get('provenance')
        if type(prov_raw) is not list or len(prov_raw) != 92:
            raise ValueError('provenance schema')
        prov = []
        for e in prov_raw:
            if type(e) is not list or len(e) != 5 or type(e[3]) is not list:
                raise ValueError('provenance entry schema')
            if any(type(x) is not int for x in (e[0], e[1], e[2], e[4])):
                raise ValueError('provenance scalar type')
            if type(e[3]) is not list or len(e[3]) != MAX_WRITERS:
                raise ValueError('provenance writers length')
            if any(type(x) is not int for x in e[3]):
                raise ValueError('provenance writer type')
            prov.append((e[0], e[1], e[2], tuple(e[3]), e[4]))
        return cls(inner, tuple(prov))

    def with_material_cell(self, offset, value):
        if type(offset) is not int or not 0 <= offset < 92 or value not in (0, 1, 2, 3):
            raise ValueError('invalid material cell')
        rows = [list(r) for r in self.state.base.rows]
        rows[1][st.M + offset] = int(value)
        new_rows = tuple(tuple(r) for r in rows)
        if not st.legal(new_rows, self.tick):
            raise ValueError('edited state illegal')
        base = self.state.base
        nb = st.World(base.profile, new_rows, base.tick, base.tape, base.cursor, base.credit)
        next_seq = max(e[1] for e in self.prov) + 1
        if next_seq > MAX_SEQ:
            raise ValueError('M6 seq exceeds bound')
        prov = list(self.prov)
        prov[offset] = (self.tick, next_seq, KIND_SINGLE,
                        pack_writers([single_writer_code(offset)]), int(value))
        return M6World(st.HistoryWorld(nb, self.state.history), tuple(prov))

    def step(self, record=True):
        return _step_impl(self, record=record)


def counterfactual_step(machine, *, record=True, block_production=(),
                        block_formation=False, block_feedback=()):
    return _step_impl(machine, record=record,
                      block_production=frozenset(int(x) for x in block_production),
                      block_formation=bool(block_formation),
                      block_feedback=frozenset(int(x) for x in block_feedback))


def make_endogenous_fixture(source_base=52, producer_p=(1, 0, 0, 0),
                            tape=None, credit=None, tick=0,
                            product_init=None):
    """Ordinary legal state: all-INIT provenance, partial signed P/F missing
    F[2] hole; real frozen parent WRITE fills F[2] (accepted relation). No
    privileged seed label anywhere."""
    if source_base not in UNIT_BASES or source_base + SPAN_LEN > 92:
        raise ValueError('source base invalid')
    p = tuple(int(x) for x in producer_p)
    if not _complete(p) or p[0] != TOKEN_READY:
        raise ValueError('producer P complete ready required')
    f = fword_for_p(p, 0)
    fill_target = source_base + 6  # F[2] starts HOLE
    fill_value = f[2]
    mat = [HOLE] * 92
    for i, v in enumerate(p):
        mat[source_base + i] = v
    # partial F: F0=1,F1=0,F2=HOLE,F3=sig_b
    mat[source_base + 4] = 1
    mat[source_base + 5] = 0
    mat[source_base + 6] = HOLE
    mat[source_base + 7] = f[3]
    if product_init is not None:
        for i, v in enumerate(product_init):
            mat[source_base + 8 + i] = int(v)
    e0 = e1 = 1
    row0 = list(st.free(e0)); row0[st.S] = 2; row0[st.CHILD] = st.handle(1, e1)
    row0[st.M:st.BORN] = [2, 1, 0, 0] * 23
    row0[st.M + 48:st.M + 52] = [0, 2, 0, 0]  # real WRITE even arg child
    row0[st.P0] = fill_target
    row0[st.R0] = fill_value
    row1 = list(_row(E=e1, S=1, mat=mat, parent=st.handle(0, e0)))
    row2 = list(st.free(0))
    rows = (tuple(row0), tuple(row1), tuple(row2))
    h = [list(r) for r in rows]
    h[0][st.R0] = (fill_value + 1) % 3  # history R0 difference activates real WRITE
    h = tuple(tuple(r) for r in h)
    tape = (st.ABSENT,) * 64 if tape is None else tuple(tape)
    base = st.World('compat', rows, tick, tape, 0,
                    st.GRANT if credit is None else int(credit))
    hw = st.HistoryWorld(base, h)
    return M6World(hw, init_prov(mat))


def _old_footprint_update(state0, legacy_after, legacy_obs, prov, tick_new):
    mat0 = state0.base.rows[1][st.M:st.BORN]
    mat_after = legacy_after.base.rows[1][st.M:st.BORN]
    prov = list(prov)
    seq = max(e[1] for e in prov) + 1
    protected = set()
    old_fields = []
    old_material_writes = []
    writes_by_cell = {}
    for rel in legacy_obs.get('accepted', []):
        for field, val in rel.get('writes', []):
            j, col = int(field[0]), int(field[1])
            wcode = old_writer_code(rel, field, val)
            rec = {'actor': rel.get('actor'), 'address': rel.get('address'),
                   'word': rel.get('word'), 'kind': rel.get('kind'),
                   'field': [j, col], 'value': val, 'writer_code': wcode}
            old_fields.append(rec)
            if j == 1 and st.M <= col < st.BORN:
                off = col - st.M
                protected.add(off)
                writes_by_cell.setdefault(off, []).append((int(val), wcode))
                old_material_writes.append({**rec, 'cell': off,
                                            'same_value': int(mat0[off]) == int(val)})
    for off in sorted(writes_by_cell):
        entries = writes_by_cell[off]
        val = int(mat_after[off])
        # If accepted writes disagree with frozen final value, preserve final
        # value and record all writer codes for transparency (frozen comp law
        # already resolves acceptance).
        writers = pack_writers([wc for _, wc in entries])
        prev_kind = int(prov[off][2])
        prev_val = int(prov[off][4])
        if int(mat0[off]) == HOLE and val in (0, 1, 2):
            kind = KIND_OLD_FILL
        elif val == int(mat0[off]) and val == prev_val and prev_kind in (KIND_OLD_FILL, KIND_FORM):
            # Same-value real old rewrite preserves already-qualified core lineage.
            kind = prev_kind
        else:
            kind = KIND_OLD_WRITE
        if seq > MAX_SEQ:
            raise ValueError('M6 old provenance seq bound exceeded')
        prov[off] = (tick_new, seq, kind, writers, val)
        seq += 1
    for off in range(92):
        if off in protected:
            continue
        if int(mat_after[off]) != int(mat0[off]):
            protected.add(off)
            if seq > MAX_SEQ:
                raise ValueError('M6 old state-change seq bound exceeded')
            prov[off] = (tick_new, seq, KIND_OLD_CHANGE,
                         pack_writers([old_change_writer_code(off)]),
                         int(mat_after[off]))
            seq += 1
    return (protected, old_fields, old_material_writes, tuple(prov),
            legacy_obs.get('firstfill', []), writes_by_cell)


def _step_impl(machine, record, block_production=frozenset(),
               block_formation=False, block_feedback=frozenset()):
    state0 = machine.state
    legacy_after, legacy_obs = u1r.step(state0)
    tick_new = legacy_after.base.tick
    protected, old_fields, old_material_writes, prov_post_old, old_firstfill, old_writes_by_cell = \
        _old_footprint_update(state0, legacy_after, legacy_obs, machine.prov, tick_new)

    # Unified current scope: only post-old row1 S=1 allocated child is
    # eligible. Old SEAL to S2/newborn/live skips candidate entirely.
    scope_ok = (legacy_after.base.rows[1][st.S] == 1)
    if not scope_ok:
        new_machine = M6World(legacy_after, prov_post_old)
        if record:
            obs = {
                'candidate_id': CANDIDATE_ID, 'law': LAW_ID,
                'tick': state0.base.tick,
                'legacy_observation': legacy_obs, 'm6_events': [],
                'commit': {
                    'trigger': False, 'scope_s1_post_old': False,
                    'post_old_row_s': legacy_after.base.rows[1][st.S],
                    'inner_digest': new_machine.inner_digest(),
                    'complete_digest': new_machine.complete_digest(),
                    'legacy_intermediate_after_digest': legacy_after.digest(),
                    'final_inner_digest': new_machine.inner_digest(),
                    'old_accepted_footprint': old_fields,
                    'old_material_writes_including_same_value': old_material_writes,
                    'protected_old_material_offsets': sorted(protected),
                    'old_firstfill': old_firstfill,
                    'cost_total': 0,
                    'credit_after': new_machine.state.base.credit,
                },
            }
            return new_machine, [], obs
        return new_machine, [], None

    mat = [int(x) for x in legacy_after.base.rows[1][st.M:st.BORN]]
    prov = list(prov_post_old)
    units, invalid_units = recognize_units(mat, prov)
    trigger = bool(units)
    if not trigger:
        new_machine = M6World(legacy_after, prov_post_old)
        if record:
            old_final_checks = []
            for of in old_fields:
                j, col = of['field']
                old_final_checks.append({
                    **of,
                    'final_value': new_machine.state.base.rows[j][col],
                    'end_to_end_preserved':
                        new_machine.state.base.rows[j][col] == of['value'],
                })
            obs = {
                'candidate_id': CANDIDATE_ID, 'law': LAW_ID,
                'tick': state0.base.tick,
                'legacy_observation': legacy_obs, 'm6_events': [],
                'commit': {
                    'trigger': False, 'scope_s1_post_old': True,
                    'inner_digest': new_machine.inner_digest(),
                    'complete_digest': new_machine.complete_digest(),
                    'legacy_intermediate_after_digest': legacy_after.digest(),
                    'final_inner_digest': new_machine.inner_digest(),
                    'old_accepted_footprint': old_final_checks,
                    'old_material_writes_including_same_value': old_material_writes,
                    'protected_old_material_offsets': sorted(protected),
                    'old_firstfill': old_firstfill,
                    'old_writes_by_cell': {str(k): [list(x) for x in v]
                                           for k, v in sorted(old_writes_by_cell.items())},
                    'organization_start': [], 'organization_final': [],
                    'provenance_updates_old': [
                        [off, list(e[:3]) + [list(e[3]), e[4]]]
                        for off, e in ((o, prov_post_old[o]) for o in sorted(protected))],
                    'cost_total': 0,
                    'credit_after': new_machine.state.base.credit,
                },
            }
            return new_machine, [], obs
        return new_machine, [], None

    R, R_info = runtime_operand(state0, legacy_after, prov)
    events = []
    proposals = []
    arbitration = []
    applied = []
    accepted_production = {}
    effective_products = []
    rejected_groups = 0
    produced_count = formation_count = feedback_count = 0
    cost_items = {
        'scan_per_base': SCAN_COST * len(UNIT_BASES),
        'producer': 0, 'formation': 0, 'feedback': 0,
        'arbitration_per_group': 0,
        'old_version_update_per_cell': VERSION_UPDATE_COST * len(protected),
        'version_update_per_cell': 0,
        'conflict_per_rejected_group': 0, 'commit': COMMIT_COST,
    }

    def add_event(ev):
        events.append(ev)

    def stage_group(fields, stage, kind, writers, meta):
        """fields: list (cell,value). Precommit group arbitration against
        actual old footprint. Successful fields get versioned provenance with
        writer set writers (codes)."""
        nonlocal rejected_groups
        wr = pack_writers(writers)
        props = [{'cell': c, 'value': int(v)} for c, v in fields]
        proposals.append({'stage': stage, 'fields': props,
                          'writer_codes': list(wr), 'meta': meta})
        cost_items['arbitration_per_group'] += ARBITRATION_COST
        conflict = [c for c, _ in fields if c in protected]
        if conflict:
            rejected_groups += 1
            cost_items['conflict_per_rejected_group'] += CONFLICT_COST
            decision = {'stage': stage, 'accepted': False,
                        'reason': 'protected_old_accepted_footprint',
                        'fields': props, 'conflicting_cells': conflict,
                        'writer_codes': list(wr), 'meta': meta}
            arbitration.append(decision)
            add_event({'kind': 'M6_ARBITRATION_REJECT', **decision})
            return False
        seq_base = max(e[1] for e in prov) + 1
        if seq_base + len(fields) - 1 > MAX_SEQ:
            raise ValueError('M6 seq bound exceeded')
        for idx, (cell, val) in enumerate(fields):
            val = int(val)
            mat[cell] = val
            prov[cell] = (tick_new, seq_base + idx, kind, wr, val)
            applied.append({'cell': cell, 'value': val, 'stage': stage,
                            'kind': KIND_NAMES[kind],
                            'writer_codes': list(wr),
                            'version': [tick_new, seq_base + idx]})
        cost_items['version_update_per_cell'] += VERSION_UPDATE_COST * len(fields)
        arbitration.append({'stage': stage, 'accepted': True,
                            'reason': 'disjoint_from_protected_old_footprint',
                            'fields': props, 'writer_codes': list(wr), 'meta': meta})
        return True

    for inv in invalid_units:
        add_event({'kind': 'M6_INVALID_SIGNATURE_REJECT', **inv})

    # Stage 1: production by post-old currently qualified units.
    for u in units:
        b = u['base']
        if b in block_production:
            add_event({'kind': 'M6_PRODUCTION_BLOCKED', 'base': b})
            continue
        if not u['token_ready']:
            continue
        out = eval_rule(u['p'], R)
        wcode = u['writer_code']
        fields = [(u['product'][0], out[0]), (u['product'][1], out[1]),
                  (u['product'][2], out[2]), (b, 0)]
        meta = {'base': b, 'product_cells': u['product'],
                'output_map': list(out), 'rule_coeffs': u['rule_coeffs'],
                'current_core_kinds': u['core_kinds']}
        ok = stage_group(fields, 'produce', KIND_PRODUCE, [wcode], meta)
        if ok:
            produced_count += 1
            prod_rec = {'base': b, 'writer_code': wcode,
                        'product_cells': u['product'],
                        'output_map': list(out)}
            accepted_production[b] = prod_rec
            # effective current product: exact current production + current
            # version/value/source identity (no tag-only trust).
            wr_expected = pack_writers([wcode])
            if all(prov[c][0] == tick_new and prov[c][1] > 0
                   and prov[c][2] == KIND_PRODUCE
                   and prov[c][3] == wr_expected and prov[c][4] == out[j]
                   and mat[c] == out[j]
                   for j, c in enumerate(u['product'])):
                effective_products.append({
                    'base': b, 'writer_code': wcode,
                    'product_cells': u['product'], 'output_map': list(out),
                    'provenance_versions': [list(prov[c][:2]) for c in u['product']],
                    'actual_production_occurrence': True,
                })
            add_event({'kind': 'M6_PRODUCE', 'base': b,
                       'identity': [b, list(u['p']), list(u['f'])],
                       'core_kinds': u['core_kinds'],
                       'rule_coeffs': u['rule_coeffs'],
                       'runtime_operand': list(R), 'output_map': list(out),
                       'product_cells': u['product'], 'writer_code': wcode,
                       'writes': [list(f) for f in fields]})
        else:
            add_event({'kind': 'M6_PRODUCTION_ARBITRATED_REJECT', 'base': b,
                       'product_cells': u['product']})

    # Stage 2: uniform internal formation from current accepted effective
    # products; provenance carries all contributing producer writer codes.
    if block_formation:
        add_event({'kind': 'M6_FORMATION_BLOCKED'})
    else:
        blank = find_blank_span(mat, units)
        if blank is not None and not effective_products:
            full = []
            for u in units:
                vals = [mat[c] for c in u['product']]
                if all(v in (0, 1, 2) for v in vals):
                    full.append({'base': u['base'], 'product_cells': u['product'],
                                 'material': vals,
                                 'provenance': [list(v[:3]) + [list(v[3]), v[4]]
                                                for v in (prov[c] for c in u['product'])],
                                 'attributed_to_current_producer': False})
            if full:
                add_event({'kind': 'M6_RAW_INVENTORY_NOT_EFFECTIVE_PRODUCT',
                           'channels': full})
        if blank is not None and effective_products:
            eff = sorted(effective_products, key=lambda x: x['base'])
            ysum = tuple(sum((i + 1) * ep['output_map'][j]
                             for i, ep in enumerate(eff)) % 3 for j in range(3))
            producer_bases = {ep['base'] for ep in eff}
            coeff_sum = tuple(sum(u['p'][j] for u in units
                                  if u['base'] in producer_bases) % 3
                              for j in (1, 2, 3))
            writer_mix = sum(ep['writer_code'] for ep in eff) % 3
            new_p = (TOKEN_READY,
                     (ysum[0] + coeff_sum[0] + R[0] + writer_mix + 1) % 3,
                     (ysum[1] + coeff_sum[1] + 2 * R[1] + writer_mix + 2) % 3,
                     (ysum[2] + coeff_sum[2] + R[2] + 2 * writer_mix + 1) % 3)
            new_f = fword_for_p(new_p, 0)
            newvals = list(new_p) + list(new_f)
            src_writers = [ep['writer_code'] for ep in eff]
            form_writers = src_writers  # provenance binds contributing rules
            meta = {'base': blank,
                    'source_bases': [ep['base'] for ep in eff],
                    'payload_ysum': list(ysum), 'coeff_sum': list(coeff_sum),
                    'writer_mix_mod3': writer_mix,
                    'new_p': list(new_p), 'new_f': list(new_f),
                    'product_cells': [blank + 8, blank + 9, blank + 10]}
            fields = [(blank + i, newvals[i]) for i in range(8)]
            ok = stage_group(fields, 'form', KIND_FORM, form_writers, meta)
            if ok:
                formation_count += 1
                add_event({'kind': 'M6_FORM', 'base': blank,
                           'reads_effective_products': eff,
                           'payload_ysum': list(ysum),
                           'coeff_sum': list(coeff_sum),
                           'writer_mix_mod3': writer_mix,
                           'new_p': list(new_p), 'new_f': list(new_f),
                           'form_writers': list(form_writers),
                           'writes': [list(f) for f in fields]})
            else:
                add_event({'kind': 'M6_FORMATION_ARBITRATED_REJECT',
                           'base': blank,
                           'source_bases': [ep['base'] for ep in eff]})

    # Stage 3: feedback requires actual current accepted production occurrence
    # AND exact current version/source/value certificate.
    for u in units:
        b = u['base']
        p_now = tuple(int(x) for x in mat[b:b + 4])
        f_now = tuple(int(x) for x in mat[b + 4:b + 8])
        if not _unit_signed(p_now, f_now):
            continue
        if p_now[0] != 0 or f_now[0] != ACK_READY:
            continue
        if b in block_feedback:
            add_event({'kind': 'M6_FEEDBACK_BLOCKED', 'base': b})
            continue
        feedback_count += 1
        expected = eval_rule(u['p'], R)
        actual = tuple(int(mat[c]) for c in u['product'])
        prod_occ = accepted_production.get(b)
        wr_expected = pack_writers([prod_occ['writer_code']]) if prod_occ else None
        cert_ok = (
            prod_occ is not None
            and prod_occ['output_map'] == list(expected)
            and actual == expected
            and all(
                prov[c][0] == tick_new and prov[c][1] > 0
                and prov[c][2] == KIND_PRODUCE
                and prov[c][3] == wr_expected
                and prov[c][4] == actual[j]
                for j, c in enumerate(u['product'])
            )
        )
        if not cert_ok:
            add_event({'kind': 'M6_FEEDBACK_SOURCE_INVALID', 'base': b,
                       'expected': list(expected), 'actual_material': list(actual),
                       'accepted_production_this_transition': prod_occ is not None,
                       'provenance': [list(prov[c][:3]) + [list(prov[c][3]), prov[c][4]]
                                      for c in u['product']],
                       'attributed_to_current_producer': False})
            continue
        fields = [(b, TOKEN_READY), (b + 5, (f_now[1] + 1) % 3)]
        ok = stage_group(fields, 'feedback', KIND_FEEDBACK,
                         [prod_occ['writer_code']],
                         {'base': b, 'product_cells': u['product'],
                          'actual_material': list(actual)})
        if ok:
            add_event({'kind': 'M6_FEEDBACK', 'base': b,
                       'reads_actual_material': [u['product'], list(actual)],
                       'expected': list(expected),
                       'actual_production_occurrence': True,
                       'writes': [list(f) for f in fields]})
        else:
            add_event({'kind': 'M6_FEEDBACK_ARBITRATED_REJECT', 'base': b})

    cost_items['producer'] = PRODUCER_COST * produced_count
    cost_items['formation'] = FORMATION_COST * formation_count
    cost_items['feedback'] = FEEDBACK_COST * feedback_count
    total_cost = sum(cost_items.values())
    credit = _charge_credit(int(legacy_after.base.credit), total_cost)
    if any(mat[off] != int(legacy_after.base.rows[1][st.M + off]) for off in protected):
        raise AssertionError('protected old material modified')
    rows = [list(r) for r in legacy_after.base.rows]
    rows[1][st.M:st.BORN] = mat
    new_rows = tuple(tuple(r) for r in rows)
    if not st.legal(new_rows, tick_new):
        raise ValueError('M6 successor illegal')
    base = st.World(legacy_after.base.profile, new_rows, tick_new,
                    legacy_after.base.tape, legacy_after.base.cursor, credit)
    new_hw = st.HistoryWorld(base, legacy_after.history)
    new_machine = M6World(new_hw, tuple(prov))
    if not record:
        return new_machine, [], None
    old_final_checks = []
    for of in old_fields:
        j, col = of['field']
        old_final_checks.append({
            **of,
            'final_value': new_machine.state.base.rows[j][col],
            'end_to_end_preserved':
                new_machine.state.base.rows[j][col] == of['value'],
        })
    old_ff_checks = []
    for ff in old_firstfill:
        rr, addr, val = int(ff[0]), int(ff[1]), int(ff[2])
        final_val = new_machine.state.base.rows[rr][st.M + addr]
        old_ff_checks.append({'raw': list(ff), 'final_material_value': final_val,
                              'end_to_end_preserved': final_val == val})
    obs = {
        'candidate_id': CANDIDATE_ID, 'law': LAW_ID,
        'tick': state0.base.tick,
        'legacy_observation': legacy_obs, 'm6_events': events,
        'commit': {
            'trigger': True, 'scope_s1_post_old': True,
            'inner_digest': new_machine.inner_digest(),
            'complete_digest': new_machine.complete_digest(),
            'legacy_intermediate_after_digest': legacy_after.digest(),
            'legacy_observation_after_digest': legacy_obs.get('after'),
            'old_accepted_footprint': old_final_checks,
            'old_accepted_footprint_all_preserved':
                all(x['end_to_end_preserved'] for x in old_final_checks),
            'old_material_writes_including_same_value': old_material_writes,
            'old_writes_by_cell': {str(k): [list(x) for x in v]
                                   for k, v in sorted(old_writes_by_cell.items())},
            'protected_old_material_offsets': sorted(protected),
            'old_protected_values_final': {str(off): new_machine.material[off]
                                           for off in sorted(protected)},
            'old_firstfill': old_ff_checks,
            'old_firstfill_all_preserved':
                all(x['end_to_end_preserved'] for x in old_ff_checks),
            'provenance_updates_old': [
                [off, [prov_post_old[off][0], prov_post_old[off][1],
                       KIND_NAMES[prov_post_old[off][2]],
                       list(prov_post_old[off][3]), prov_post_old[off][4]]]
                for off in sorted(protected)],
            'organization_post_old': units,
            'organization_final': recognize_units(new_machine.material,
                                                  new_machine.prov)[0],
            'runtime_operand': R_info,
            'proposals': proposals, 'arbitration': arbitration,
            'accepted_production': {
                str(k): {**v, 'writer_codes': [v['writer_code']]}
                for k, v in sorted(accepted_production.items())},
            'candidate_writes_applied': applied,
            'effective_products': effective_products,
            'cost_items': cost_items, 'cost_total': total_cost,
            'credit_after': credit,
            'record_false_state_identical': True,
        },
    }
    return new_machine, events, obs


if __name__ == '__main__':
    mm = make_endogenous_fixture()
    print(json.dumps(mm.observe(), indent=2)[:2000])
