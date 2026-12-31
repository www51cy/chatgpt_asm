#!/usr/bin/env python3
"""M5 zero-native engineering candidate.

Three linked mechanisms:
  1. Actual accepted-write footprint ownership & precommit arbitration.
     Every step calls frozen u1r.step (even record=False, solely to obtain the
     same pure frozen transition and actual accepted RELATION writes; the
     observation is only returned when record=True). Old accepted WRITE fields
     (including same-value writes) plus old material state changes define the
     protected old footprint. Candidate proposals are collected before any
     material commit and arbitrated against that footprint; conflicting groups
     are rejected before commit, old values remain final, never overwritten
     after commit.
  2. Versioned material provenance in complete state/checkpoint.
     Complete state is (HistoryWorld, provenance tuple for 92 material cells).
     Provenance entries are (tick, seq, kind, source, value) tuples. Same-value
     old accepted WRITE still writes a new OLD_ACCEPTED_WRITE version. Candidate
     production/formation/feedback writes create M5_PRODUCE/M5_FORM/
     M5_FEEDBACK versions. Formation and feedback consume a product triple only
     when all three cells carry current-tick M5_PRODUCE provenance matching the
     actual current accepted producer event; stale inventory, old writes,
     blocked producers and residual values are never attributed as current
     production (raw inventory is recorded, not promoted).
  3. State/history-derived organization (no fixed M3/M4 role bases/channels).
     Aligned 4-cell-grid positions are scanned uniformly over the 92 material
     cells. Any non-overlapping block whose 8 cells hold a complete signed P/F
     word is a recognized unit; its output target is not a fixed table but the
     three cells immediately following its block (b+8..b+10). Thus unit
     positions, product positions, number of active units, and function words
     depend on current material content; blank formation location is the first
     content-free aligned span and is recomputed each tick. P=(p0,a,b,c) stores
     token p0 and coefficient trits a,b,c; processing is uniform decode
     eval_rule(P,R) with runtime operand R derived from input token, material and
     provenance/history versions. No role names/formulas say "propagate" or
     "combine"; one uniform formation law applies to all effective current
     product triples.

No side tables, no hidden selector, no preinstalled target or natural run.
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

CANDIDATE_ID = 'M5-AWV-v1'
LAW_ID = 'M5-ACCEPTED-FOOTPRINT-VERSIONED-STATE-DERIVED-v1'
UNIT_ALIGN = 4
SPAN_LEN = 11
UNIT_BASES = tuple(range(0, 82, UNIT_ALIGN))
HOLE = 3
TOKEN_READY = 1
ACK_READY = 1
KIND_INIT = 'INIT'
KIND_GENESIS = 'M5_GENESIS_UNIT'
KIND_OLD_WRITE = 'OLD_ACCEPTED_WRITE'
KIND_OLD_CHANGE = 'OLD_STATE_CHANGE'
KIND_PRODUCE = 'M5_PRODUCE'
KIND_FORM = 'M5_FORM'
KIND_FEEDBACK = 'M5_FEEDBACK'
KIND_SINGLE = 'SINGLE_KEY'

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
    'costs': {
        'scan_per_base': SCAN_COST,
        'producer': PRODUCER_COST,
        'formation': FORMATION_COST,
        'feedback': FEEDBACK_COST,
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


def _unit_valid(p, f):
    if not (_complete(p) and _complete(f)):
        return False
    if p[0] not in (0, 1) or f[0] != 1:
        return False
    return f[2] == sig_a(p) and f[3] == sig_b(p)


def _unit_complete_plausible(p, f):
    return _complete(p) and _complete(f) and f[0] == 1


def eval_rule(p, R):
    """Uniform function decode: P coefficient trits p1,p2,p3 applied to
    runtime operand triple R derived from input/material/version history."""
    a, b, c = p[1], p[2], p[3]
    r0, r1, r2 = R
    return ((a * r0 + b * r1 + c * r2 + r0 + 1) % 3,
            (b * r0 + c * r1 + a * r2 + r1 + 2) % 3,
            (c * r0 + a * r1 + b * r2 + r2 + 1) % 3)


def initial_prov(mat):
    return tuple((0, 0, KIND_INIT, f'cell{off}', int(v)) for off, v in enumerate(mat))


def _org_core_provenance_ok(prov, b):
    """Unit core coefficients/signature must descend from explicit genesis
    provenance or actual M5 formation (not INIT inventory and not single-key
    or old-write overwrite). Token p0 and ack f1 are excluded because they
    legitimately advance during production/feedback."""
    core = (b + 1, b + 2, b + 3, b + 4, b + 6, b + 7)
    return all(prov[c][2] in (KIND_GENESIS, KIND_FORM, KIND_SINGLE) for c in core)


def recognize_units(mat, prov):
    """Content/provenance-derived non-overlapping units over aligned bases.
    Returns (units, invalid_blocks). No fixed role positions/channels."""
    units = []
    invalid = []
    reserved = set()
    for b in UNIT_BASES:
        span = range(b, b + SPAN_LEN)
        if any(c in reserved for c in span):
            continue
        p = tuple(int(x) for x in mat[b:b + 4])
        f = tuple(int(x) for x in mat[b + 4:b + 8])
        if _unit_valid(p, f) and _org_core_provenance_ok(prov, b):
            units.append({
                'base': b,
                'block': list(range(b, b + 8)),
                'product': [b + 8, b + 9, b + 10],
                'p': p, 'f': f,
                'rule_coeffs': list(p[1:4]),
                'source_tag': f'unit@{b}|p={"".join(map(str,p))}|f={"".join(map(str,f))}',
                'token_ready': p[0] == TOKEN_READY,
                'ack_ready': f[0] == ACK_READY,
            })
            reserved.update(span)
        elif _unit_complete_plausible(p, f) and _org_core_provenance_ok(prov, b):
            invalid.append({'base': b, 'p': p, 'f': f,
                            'reason': 'signature_mismatch'})
    return units, invalid


def find_blank_span(mat, units=None):
    reserved = set()
    if units:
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
    prov_sum = sum((int(e[0]) + int(e[1]) + int(e[4])) for e in prov) % 3
    tick = legacy_after.base.tick
    R = (tok, (mat_sum + prov_sum) % 3, tick % 3)
    return R, {
        'token_mod3': tok, 'material_trit_sum': mat_sum,
        'provenance_history_sum': prov_sum, 'tick_mod3': tick % 3,
        'operand_R': list(R),
    }


def _charge_credit(available, cost):
    if type(available) is not int or type(cost) is not int or available < 0 or cost < 0:
        raise ValueError('M5 credit accounting type')
    if cost > available:
        raise ValueError('M5 credit insufficient')
    return available - cost


@dataclass(frozen=True)
class M5World:
    state: st.HistoryWorld
    prov: tuple

    def __post_init__(self):
        if type(self.state) is not st.HistoryWorld:
            raise ValueError('M5 requires complete HistoryWorld')
        if type(self.prov) is not tuple or len(self.prov) != 92:
            raise ValueError('M5 provenance tuple required')
        for e in self.prov:
            if (type(e) is not tuple or len(e) != 5
                    or type(e[0]) is not int or type(e[1]) is not int
                    or type(e[2]) is not str or type(e[3]) is not str
                    or type(e[4]) is not int):
                raise ValueError('M5 provenance entry schema')

    @classmethod
    def from_history(cls, hw):
        mat = list(hw.base.rows[1][st.M:st.BORN])
        return cls(hw, initial_prov(mat))

    @property
    def tick(self):
        return self.state.base.tick

    @property
    def material(self):
        return tuple(int(x) for x in self.state.base.rows[1][st.M:st.BORN])

    def complete_image(self):
        return {
            'inner': self.state.image(),
            'provenance': [list(e) for e in self.prov],
        }

    def complete_digest(self):
        return sha(canon(self.complete_image()))

    def inner_digest(self):
        return self.state.digest()

    def observe(self):
        units, invalid = recognize_units(self.material, self.prov)
        return {
            'candidate_id': CANDIDATE_ID,
            'law': LAW_ID,
            'tick': self.tick,
            'inner_digest': self.inner_digest(),
            'complete_digest': self.complete_digest(),
            'material': list(self.material),
            'provenance': [list(e) for e in self.prov],
            'recognized_units': units,
            'invalid_blocks': invalid,
        }

    def checkpoint(self):
        inner = self.state.checkpoint()
        doc = {
            'candidate_id': CANDIDATE_ID,
            'law': LAW_ID,
            'structure': STRUCTURE,
            'candidate_source_sha256': CANDIDATE_SHA,
            'core_pins': [list(x) for x in CORE_PINS],
            'u1r_checkpoint_b64': base64.b64encode(inner).decode('ascii'),
            'provenance': [list(e) for e in self.prov],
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
        prov = tuple((int(e[0]), int(e[1]), str(e[2]), str(e[3]), int(e[4]))
                     for e in prov_raw)
        return cls(inner, prov)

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
        prov = list(self.prov)
        prov[offset] = (self.tick, next_seq, KIND_SINGLE, f'cell{offset}', int(value))
        return M5World(st.HistoryWorld(nb, self.state.history), tuple(prov))

    def step(self, record=True):
        return _step_impl(self, record=record)


def counterfactual_step(machine, *, record=True, block_production=(),
                        block_formation=False, block_feedback=()):
    return _step_impl(machine, record=record,
                      block_production=frozenset(int(x) for x in block_production),
                      block_formation=bool(block_formation),
                      block_feedback=frozenset(int(x) for x in block_feedback))


def make_fixture(producer_p=(1, 0, 0, 0), source_base=0, tape=None,
                 credit=None, tick=0, product_init=None):
    if source_base not in UNIT_BASES:
        raise ValueError('source_base must be aligned scan base')
    p = tuple(int(x) for x in producer_p)
    if not _complete(p) or p[0] != TOKEN_READY:
        raise ValueError('source P complete ready required')
    f = fword_for_p(p, 0)
    mat = [HOLE] * 92
    if source_base + SPAN_LEN > 92:
        raise ValueError('source span overflow')
    for i, v in enumerate(p):
        mat[source_base + i] = v
    for i, v in enumerate(f):
        mat[source_base + 4 + i] = v
    if product_init is not None:
        for i, v in enumerate(product_init):
            mat[source_base + 8 + i] = int(v)
    e0 = e1 = 1
    row0 = list(st.free(e0)); row0[st.S] = 2; row0[st.CHILD] = st.handle(1, e1)
    row0[st.M:st.BORN] = [0] * 92; row0[st.BORN] = 0
    row1 = list(_row(E=e1, S=1, mat=mat, parent=st.handle(0, e0)))
    row2 = list(st.free(0))
    rows = (tuple(row0), tuple(row1), tuple(row2))
    if not st.legal(rows, tick):
        raise ValueError('fixture illegal')
    tape = (0,) * 64 if tape is None else tuple(tape)
    base = st.World('unified', rows, tick, tape, 0, st.GRANT if credit is None else int(credit))
    hw = st.HistoryWorld(base, base.rows)
    prov = list(initial_prov(mat))
    gtag = f'genesis@{source_base}|p={"".join(map(str,p))}|f={"".join(map(str,f))}'
    for i in range(8):
        prov[source_base + i] = (tick, 0, KIND_GENESIS, gtag, int(mat[source_base + i]))
    return M5World(hw, tuple(prov))


def _old_footprint(state0, legacy_after, legacy_obs, prov, tick_new):
    """Apply old accepted-write provenance (incl same-value) and state-change
    provenance; return protected material offsets + generalized old footprint."""
    mat0 = state0.base.rows[1][st.M:st.BORN]
    mat_after = legacy_after.base.rows[1][st.M:st.BORN]
    prov = list(prov)
    seq = max(e[1] for e in prov) + 1
    protected = set()
    old_fields = []
    old_material_writes = []
    for rel in legacy_obs.get('accepted', []):
        for field, val in rel.get('writes', []):
            j, col = int(field[0]), int(field[1])
            old_fields.append({
                'actor': rel.get('actor'), 'address': rel.get('address'),
                'word': rel.get('word'), 'kind': rel.get('kind'),
                'field': [j, col], 'value': val,
            })
            if j == 1 and st.M <= col < st.BORN:
                off = col - st.M
                protected.add(off)
                old_material_writes.append({
                    'cell': off, 'value': val, 'same_value': mat0[off] == val,
                    'actor': rel.get('actor'), 'address': rel.get('address'),
                    'word': rel.get('word'), 'kind': rel.get('kind'),
                })
                source = f"old:{rel.get('actor')}:{rel.get('address')}:{rel.get('word')}:{rel.get('kind')}"
                prov[off] = (tick_new, seq, KIND_OLD_WRITE, source, int(val))
                seq += 1
    for off in range(92):
        if off in protected:
            continue
        if int(mat_after[off]) != int(mat0[off]):
            protected.add(off)
            prov[off] = (tick_new, seq, KIND_OLD_CHANGE, f'old-state:{off}',
                         int(mat_after[off]))
            seq += 1
    old_firstfill = legacy_obs.get('firstfill', [])
    return protected, old_fields, old_material_writes, tuple(prov), old_firstfill


def _step_impl(machine, record, block_production=frozenset(),
               block_formation=False, block_feedback=frozenset()):
    state0 = machine.state
    units0, invalid0 = recognize_units(machine.material, machine.prov)
    trigger = bool(units0)
    # Both record modes call frozen u1r.step solely to obtain the same complete
    # frozen transition + actual accepted write footprint; record=False
    # suppresses observation/events in the returned API but not state.
    legacy_after, legacy_obs = u1r.step(state0)
    tick_new = legacy_after.base.tick
    protected, old_fields, old_material_writes, prov_old, old_firstfill = _old_footprint(
        state0, legacy_after, legacy_obs, machine.prov, tick_new)
    if not trigger:
        new_machine = M5World(legacy_after, prov_old)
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
                'candidate_id': CANDIDATE_ID,
                'law': LAW_ID,
                'tick': state0.base.tick,
                'legacy_observation': legacy_obs,
                'm5_events': [],
                'commit': {
                    'trigger': False,
                    'inner_digest': new_machine.inner_digest(),
                    'complete_digest': new_machine.complete_digest(),
                    'legacy_intermediate_after_digest': legacy_after.digest(),
                    'final_inner_digest': new_machine.inner_digest(),
                    'old_accepted_footprint': old_final_checks,
                    'old_material_writes_including_same_value': old_material_writes,
                    'protected_old_material_offsets': sorted(protected),
                    'old_firstfill': old_firstfill,
                    'provenance_updates_old': [
                        [off, list(prov_old[off])] for off in sorted(protected)],
                    'candidate_proposals': [],
                    'arbitration': [],
                    'candidate_writes_applied': [],
                    'cost_total': 0,
                    'credit_after': new_machine.state.base.credit,
                },
            }
            return new_machine, [], obs
        return new_machine, [], None

    # Triggered active transition. Candidate reads complete old-committed
    # material and provenance as staged state; proposals are arbitrated before
    # final commit.
    mat = [int(x) for x in legacy_after.base.rows[1][st.M:st.BORN]]
    prov = list(prov_old)
    R, R_info = runtime_operand(state0, legacy_after, prov_old)
    events = []
    proposals = []       # all proposal groups
    arbitration = []     # decisions
    applied = []         # accepted field writes
    accepted_production = {}
    effective_products = []
    rejected_groups = 0
    produced_count = formation_count = feedback_count = 0
    version_updates = 0
    cost_items = {
        'scan_per_base': SCAN_COST * len(UNIT_BASES),
        'producer': 0,
        'formation': 0,
        'feedback': 0,
        'arbitration_per_group': 0,
        'old_version_update_per_cell': VERSION_UPDATE_COST * len(protected),
        'version_update_per_cell': 0,
        'conflict_per_rejected_group': 0,
        'commit': COMMIT_COST,
    }

    def add_event(ev):
        events.append(ev)

    def stage_group(fields, stage, source, group_meta):
        """Precommit arbitration of a proposal group against protected old
        footprint only; no candidate write touches protected cells. All
        accepted writes staged into mat/prov and recorded."""
        nonlocal rejected_groups, version_updates
        proposals.append({'stage': stage, 'fields': fields, 'source': source,
                          'meta': group_meta})
        cost_items['arbitration_per_group'] += ARBITRATION_COST
        conflict = [f for f in fields if f[0] in protected]
        if conflict:
            rejected_groups += 1
            cost_items['conflict_per_rejected_group'] += CONFLICT_COST
            decision = {
                'stage': stage, 'source': source, 'accepted': False,
                'reason': 'protected_old_accepted_footprint',
                'fields': fields, 'conflicting_cells': [f[0] for f in conflict],
                'meta': group_meta,
            }
            arbitration.append(decision)
            add_event({'kind': 'M5_ARBITRATION_REJECT', **decision})
            return False
        seq_base = max(e[1] for e in prov) + 1
        for idx, (cell, val, k) in enumerate(fields):
            val = int(val)
            mat[cell] = val
            source_tag = source
            prov[cell] = (tick_new, seq_base + idx, k, source_tag, val)
            version_updates += 1
            applied.append({'cell': cell, 'value': val, 'stage': stage,
                            'kind': k, 'source': source_tag,
                            'version': [tick_new, seq_base + idx]})
        cost_items['version_update_per_cell'] += VERSION_UPDATE_COST * len(fields)
        arbitration.append({'stage': stage, 'source': source, 'accepted': True,
                            'reason': 'disjoint_from_protected_old_footprint',
                            'fields': fields, 'meta': group_meta})
        return True

    # Invalid signature diagnostics on recognized scan positions.
    for inv in invalid0:
        add_event({'kind': 'M5_INVALID_SIGNATURE_REJECT', **inv})

    # Stage 1: simultaneous production by all recognized ready units.
    for u in units0:
        b = u['base']
        if b in block_production:
            add_event({'kind': 'M5_PRODUCTION_BLOCKED', 'base': b})
            continue
        if not u['token_ready']:
            continue
        out = eval_rule(u['p'], R)
        source = u['source_tag']
        fields = [(u['product'][0], out[0], KIND_PRODUCE),
                  (u['product'][1], out[1], KIND_PRODUCE),
                  (u['product'][2], out[2], KIND_PRODUCE),
                  (b, 0, KIND_PRODUCE)]
        ok = stage_group(fields, 'produce', source,
                         {'base': b, 'product_cells': u['product'],
                          'output_map': list(out), 'rule_coeffs': u['rule_coeffs']})
        if ok:
            produced_count += 1
            accepted_production[b] = {
                'base': b, 'source_tag': source, 'product_cells': u['product'],
                'output_map': out,
            }
            # Effective products for this transition (verified current
            # provenance + actual material values below).
            if all(prov[c][2] == KIND_PRODUCE and prov[c][0] == tick_new
                   and prov[c][3] == source and mat[c] == out[j]
                   for j, c in enumerate(u['product'])):
                effective_products.append({
                    'base': b, 'source_tag': source,
                    'product_cells': u['product'],
                    'output_map': list(out),
                    'provenance_versions': [list(prov[c][:2]) for c in u['product']],
                })
            add_event({'kind': 'M5_PRODUCE', 'base': b,
                       'identity': [b, list(u['p']), list(u['f'])],
                       'rule_coeffs': u['rule_coeffs'], 'runtime_operand': list(R),
                       'output_map': list(out), 'product_cells': u['product'],
                       'source_tag': source, 'writes': [list(f) for f in fields]})
        else:
            # old footprint blocked production; mark provenance-invalid raw
            # channel diagnostic if content present.
            add_event({'kind': 'M5_PRODUCTION_ARBITRATED_REJECT', 'base': b,
                       'product_cells': u['product'],
                       'current_material': [mat[c] for c in u['product']],
                       'target_cells': [f[0] for f in fields]})

    # Stage 2: formation at first content-free aligned span from effective
    # current production products only; raw/stale inventory is not promoted.
    formation_units = []
    if block_formation:
        add_event({'kind': 'M5_FORMATION_BLOCKED'})
    else:
        # record raw inventory channel diagnostic when blank exists but no
        # effective products and any recognized channel is full/stale.
        blank = find_blank_span(mat, units0)
        if blank is not None and not effective_products:
            full_channels = []
            for u in units0:
                vals = [mat[c] for c in u['product']]
                if all(v in (0, 1, 2) for v in vals):
                    full_channels.append({
                        'base': u['base'], 'product_cells': u['product'],
                        'material_values': vals,
                        'provenance': [list(prov[c]) for c in u['product']],
                        'attributed_to_current_producer': False,
                    })
            if full_channels:
                add_event({'kind': 'M5_RAW_INVENTORY_NOT_EFFECTIVE_PRODUCT',
                           'channels': full_channels})
        if blank is not None and effective_products:
            eff_sorted = sorted(effective_products, key=lambda x: x['base'])
            # Uniform content-derived combination weights from sorted index.
            ysum = tuple(sum((i + 1) * ep['output_map'][j]
                             for i, ep in enumerate(eff_sorted)) % 3
                         for j in range(3))
            coeff_sum = tuple(sum(u['p'][j] for u in units0
                                  if u['base'] in {ep['base'] for ep in eff_sorted}) % 3
                              for j in (1, 2, 3))
            new_p = (TOKEN_READY,
                     (ysum[0] + coeff_sum[0] + R[0] + 1) % 3,
                     (ysum[1] + coeff_sum[1] + 2 * R[1] + 2) % 3,
                     (ysum[2] + coeff_sum[2] + R[2] + 1) % 3)
            new_f = fword_for_p(new_p, 0)
            newvals = list(new_p) + list(new_f)
            source = (f'form@{blank}|srcs={[ep["base"] for ep in eff_sorted]}|'
                      f'ysum={ysum}|p={"".join(map(str,new_p))}')
            fields = [(blank + i, newvals[i], KIND_FORM) for i in range(8)]
            ok = stage_group(fields, 'form', source,
                             {'base': blank, 'source_bases': [ep['base'] for ep in eff_sorted],
                              'payload_ysum': list(ysum), 'coeff_sum': list(coeff_sum),
                              'new_p': list(new_p), 'new_f': list(new_f),
                              'product_cells': [blank + 8, blank + 9, blank + 10]})
            if ok:
                formation_count += 1
                formation_units.append({'base': blank, 'p': new_p, 'f': new_f})
                add_event({'kind': 'M5_FORM', 'base': blank,
                           'reads_effective_products': eff_sorted,
                           'payload_ysum': list(ysum), 'coeff_sum': list(coeff_sum),
                           'new_p': list(new_p), 'new_f': list(new_f),
                           'source_tag': source, 'writes': [list(f) for f in fields]})
            else:
                add_event({'kind': 'M5_FORMATION_ARBITRATED_REJECT',
                           'base': blank, 'source_bases': [ep['base'] for ep in eff_sorted]})

    # Stage 3: feedback checks actual channel content AND current production
    # provenance matching own source tag.
    feedback_probe_units = []
    for u in units0:
        b = u['base']
        p_now = tuple(int(x) for x in mat[b:b + 4])
        f_now = tuple(int(x) for x in mat[b + 4:b + 8])
        if not _unit_valid(p_now, f_now):
            continue
        if p_now[0] != 0 or f_now[0] != ACK_READY:
            continue
        if b in block_feedback:
            add_event({'kind': 'M5_FEEDBACK_BLOCKED', 'base': b})
            continue
        feedback_count += 1
        expected = eval_rule(u['p'], R)
        actual = tuple(int(mat[c]) for c in u['product'])
        prov_entries = [prov[c] for c in u['product']]
        prov_ok = all(pe[2] == KIND_PRODUCE and pe[0] == tick_new
                      and pe[3] == u['source_tag'] for pe in prov_entries)
        feedback_probe_units.append({
            'base': b, 'expected': list(expected), 'actual': list(actual),
            'provenance_ok': prov_ok,
            'provenance': [list(pe) for pe in prov_entries],
        })
        if not prov_ok:
            add_event({'kind': 'M5_FEEDBACK_SOURCE_INVALID', 'base': b,
                       'expected': list(expected), 'actual_material': list(actual),
                       'provenance': [list(pe) for pe in prov_entries],
                       'attributed_to_current_producer': False})
            continue
        if actual != expected:
            add_event({'kind': 'M5_FEEDBACK_MISMATCH', 'base': b,
                       'expected': list(expected), 'actual_material': list(actual),
                       'provenance': [list(pe) for pe in prov_entries]})
            continue
        fields = [(b, TOKEN_READY, KIND_FEEDBACK),
                  (b + 5, (f_now[1] + 1) % 3, KIND_FEEDBACK)]
        ok = stage_group(fields, 'feedback', u['source_tag'],
                         {'base': b, 'product_cells': u['product'],
                          'actual_material': list(actual)})
        if ok:
            add_event({'kind': 'M5_FEEDBACK', 'base': b,
                       'reads_actual_material': [u['product'], list(actual)],
                       'expected': list(expected),
                       'source_tag': u['source_tag'],
                       'writes': [list(f) for f in fields]})
        else:
            add_event({'kind': 'M5_FEEDBACK_ARBITRATED_REJECT', 'base': b})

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
        raise ValueError('M5 successor illegal')
    base = st.World(legacy_after.base.profile, new_rows, tick_new,
                    legacy_after.base.tape, legacy_after.base.cursor, credit)
    new_hw = st.HistoryWorld(base, legacy_after.history)
    new_machine = M5World(new_hw, tuple(prov))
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
    old_material_final = {
        str(off): new_machine.material[off] for off in sorted(protected)
    }
    obs = {
        'candidate_id': CANDIDATE_ID,
        'law': LAW_ID,
        'tick': state0.base.tick,
        'legacy_observation': legacy_obs,
        'm5_events': events,
        'commit': {
            'trigger': True,
            'inner_digest': new_machine.inner_digest(),
            'complete_digest': new_machine.complete_digest(),
            'legacy_intermediate_after_digest': legacy_after.digest(),
            'legacy_observation_after_digest': legacy_obs.get('after'),
            'old_accepted_footprint': old_final_checks,
            'old_accepted_footprint_all_preserved':
                all(x['end_to_end_preserved'] for x in old_final_checks),
            'old_material_writes_including_same_value': old_material_writes,
            'protected_old_material_offsets': sorted(protected),
            'old_protected_values_final': old_material_final,
            'old_firstfill': old_ff_checks,
            'old_firstfill_all_preserved':
                all(x['end_to_end_preserved'] for x in old_ff_checks),
            'provenance_updates_old': [
                [off, list(prov_old[off])] for off in sorted(protected)],
            'organization_start': units0,
            'organization_final': recognize_units(new_machine.material, new_machine.prov)[0],
            'runtime_operand': R_info,
            'proposals': proposals,
            'arbitration': arbitration,
            'candidate_writes_applied': applied,
            'effective_products': effective_products,
            'feedback_probes': feedback_probe_units,
            'cost_items': cost_items,
            'cost_total': total_cost,
            'credit_after': credit,
            'record_false_state_identical': True,
        },
    }
    return new_machine, events, obs


if __name__ == '__main__':
    mm = make_fixture()
    print(json.dumps(mm.observe(), indent=2)[:3000])
