#!/usr/bin/env python3
"""M8 zero-native candidate: stateless common frozen state, no mutable
provenance labels, frozen-derived full legal writer domain, no cumulative
sequence cap, formation from blank ordinary material via real old accepted
writes, material-only organization persistence, current-transition production
certificate.

Complete candidate state is exactly frozen HistoryWorld (same 3 rows/92
material cells/H); no per-cell provenance tags, writer tuples, or cumulative
sequence counters are stored. Restore validates strict frozen legal state plus
candidate identity/source pins; extra provenance-like checkpoint fields are
rejected as schema errors. Therefore:
  * all legal frozen old transitions accepted, arbitrary legal accepted writer
    multiplicity (8/9/10/11/... bounded only by frozen relation structure);
  * complete state size independent of history length; no lifetime sequence
    cap; old tick domain inherited;
  * no editable origin labels to forge/relabel; qualification is a deterministic
    invariant of the current complete frozen state material (signed P/F blocks)
    plus current-transition actual accepted production for formation/feedback;
    formation/feedback cannot use passive inventory.
Entry fixture starts from legal ordinary all-HOLE row1 material; real frozen
old accepted WRITE supply/action provides actual material result; candidate
uniform formation law synthesizes signed rule block in first content-free
aligned span (no preloaded rule body). Subsequent formed units operate from
state-derived content positions, form further units, maintain feedback, and
saturate within fixed frozen material space without cumulative caps.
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

CANDIDATE_ID = 'M8-MUWC-v1'
LAW_ID = 'M8-MINIMAL-UNIT-MATERIAL-LIFECYCLE-v1'
UNIT_ALIGN = 4
SPAN_LEN = 12
UNIT_BASES = tuple(range(0, 81, UNIT_ALIGN))
HOLE = 3
ORG_MARKER_CELLS = tuple(range(84, 90))
TOKEN_READY = 1
ACK_READY = 1

SCAN_COST = 1
PRODUCER_COST = 4
FORMATION_COST = 4
FEEDBACK_COST = 2
ARBITRATION_COST = 1
CONFLICT_COST = 1
FOOTPRINT_COST = 1
COMMIT_COST = 2
STRUCTURE = {
    'unit_align': UNIT_ALIGN,
    'span_len': SPAN_LEN,
    'scan_bases': list(UNIT_BASES),
    'product_offset': 8,
    'check_offset': 11,
    'complete_state': 'frozen HistoryWorld only; no added provenance/writer/sequence state',
    'costs': {
        'scan_per_base': SCAN_COST, 'producer': PRODUCER_COST,
        'formation': FORMATION_COST, 'feedback': FEEDBACK_COST,
        'arbitration_per_group': ARBITRATION_COST,
        'conflict_per_rejected_group': CONFLICT_COST,
        'old_footprint_check_per_field': FOOTPRINT_COST,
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


def unit_check(p, f, base):
    # Stable rule signature check: excludes mutable token p0 and ack f1.
    return (int(p[1]) + 2 * int(p[2]) + 3 * int(p[3])
            + int(f[0]) + 2 * int(f[2]) + 3 * int(f[3])
            + int(base // UNIT_ALIGN)) % 3


def eval_rule(p, R):
    a, b, c = p[1], p[2], p[3]
    r0, r1, r2 = R
    return ((a * r0 + b * r1 + c * r2 + r0 + 1) % 3,
            (b * r0 + c * r1 + a * r2 + r1 + 2) % 3,
            (c * r0 + a * r1 + b * r2 + r2 + 1) % 3)


def _row(E=0, S=0, mat=None, parent=0, child=0):
    vals = [E, S, 0, 0, 0, 0, parent, child, 0]
    vals.extend([HOLE] * 92 if mat is None else mat)
    vals.append(0)
    return tuple(vals)


def _stable_digits(base, p, f):
    return [int(base // UNIT_ALIGN) % 3, int(p[1]), int(p[2]), int(p[3]),
            int(f[0]), int(f[2]), int(f[3])]


def org_markers(stable_units):
    digits = []
    for base, p, f in stable_units:
        digits.extend(_stable_digits(base, p, f))
    out = []
    for k in range(len(ORG_MARKER_CELLS)):
        val = sum((i + 1 + k) * d for i, d in enumerate(digits)) % 3
        out.append((val + k) % 3)
    return out


def _stable_from_units(units):
    return [(u['base'], tuple(u['p']), tuple(u['f'])) for u in units]


def recognize_units(mat):
    units = []
    reserved = set()
    for b in UNIT_BASES:
        span = range(b, b + SPAN_LEN)
        if any(c in reserved for c in span):
            continue
        p = tuple(int(x) for x in mat[b:b + 4])
        f = tuple(int(x) for x in mat[b + 4:b + 8])
        if not _unit_signed(p, f):
            continue
        if int(mat[b + 11]) != unit_check(p, f, b):
            continue
        units.append({
            'base': b, 'block': list(range(b, b + 8)),
            'product': [b + 8, b + 9, b + 10], 'check_cell': b + 11,
            'p': p, 'f': f, 'rule_coeffs': list(p[1:4]),
            'token_ready': p[0] == TOKEN_READY,
            'ack_ready': f[0] == ACK_READY,
        })
        reserved.update(span)
    if units:
        stable = _stable_from_units(units)
        exp = org_markers(stable)
        if any(int(mat[c]) != exp[i] for i, c in enumerate(ORG_MARKER_CELLS)):
            return []
    return units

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


def _old_footprint(state0, legacy_after, legacy_obs):
    """Ephemeral per-transition actual old accepted write footprint. No state
    storage, so no writer-count capacity and no cumulative sequence."""
    m0 = state0.base.rows[1][st.M:st.BORN]
    m1 = legacy_after.base.rows[1][st.M:st.BORN]
    protected = {off for off in range(92) if int(m0[off]) != int(m1[off])}
    old_fields = []
    old_material_writes = []
    writers_by_cell = {}
    for rel in legacy_obs.get('accepted', []):
        for field, val in rel.get('writes', []):
            j, col = int(field[0]), int(field[1])
            rec = {'actor': rel.get('actor'), 'address': rel.get('address'),
                   'word': rel.get('word'), 'kind': rel.get('kind'),
                   'field': [j, col], 'value': val}
            old_fields.append(rec)
            if j == 1 and st.M <= col < st.BORN:
                off = col - st.M
                protected.add(off)
                old_material_writes.append({**rec, 'cell': off,
                                            'same_value': int(m0[off]) == int(val)})
                writers_by_cell.setdefault(off, []).append(rec)
    return protected, old_fields, old_material_writes, writers_by_cell


def runtime_operand(state0, legacy_after):
    token = state0.base.tape[state0.base.cursor]
    tok = int(token) % 3
    mat = legacy_after.base.rows[1][st.M:st.BORN]
    mat_sum = sum(int(v) for v in mat if v in (0, 1, 2)) % 3
    hmat = state0.history[1][st.M:st.BORN]
    h_sum = sum(int(v) for v in hmat if v in (0, 1, 2)) % 3
    tick = legacy_after.base.tick
    R = (tok, (mat_sum + h_sum) % 3, tick % 3)
    return R, {'token_mod3': tok, 'material_trit_sum': mat_sum,
               'history_trit_sum': h_sum, 'tick_mod3': tick % 3,
               'operand_R': list(R)}


def _charge_credit(available, cost):
    if type(available) is not int or type(cost) is not int or available < 0 or cost < 0:
        raise ValueError('M8 credit accounting type')
    if cost > available:
        raise ValueError('M8 credit insufficient')
    return available - cost


@dataclass(frozen=True)
class M8World:
    state: st.HistoryWorld

    def __post_init__(self):
        if type(self.state) is not st.HistoryWorld:
            raise ValueError('M8 requires complete frozen HistoryWorld')

    @classmethod
    def from_history(cls, hw):
        return cls(hw)

    @property
    def tick(self):
        return self.state.base.tick

    @property
    def material(self):
        return tuple(int(x) for x in self.state.base.rows[1][st.M:st.BORN])

    def complete_image(self):
        return {'inner': self.state.image()}

    def complete_digest(self):
        return sha(canon(self.complete_image()))

    def inner_digest(self):
        return self.state.digest()

    def observe(self):
        return {
            'candidate_id': CANDIDATE_ID, 'law': LAW_ID, 'tick': self.tick,
            'inner_digest': self.inner_digest(),
            'complete_digest': self.complete_digest(),
            'material': list(self.material),
            'recognized_units': recognize_units(self.material),
        }

    def checkpoint(self):
        inner = self.state.checkpoint()
        doc = {
            'candidate_id': CANDIDATE_ID, 'law': LAW_ID,
            'structure': STRUCTURE,
            'candidate_source_sha256': CANDIDATE_SHA,
            'core_pins': [list(x) for x in CORE_PINS],
            'u1r_checkpoint_b64': base64.b64encode(inner).decode('ascii'),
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
        if set(doc) != {'candidate_id', 'law', 'structure',
                        'candidate_source_sha256', 'core_pins',
                        'u1r_checkpoint_b64'}:
            raise ValueError('candidate document schema (no unexpected provenance fields)')
        if doc.get('candidate_id') != CANDIDATE_ID or doc.get('law') != LAW_ID:
            raise ValueError('candidate identity')
        if doc.get('structure') != STRUCTURE:
            raise ValueError('structure mismatch')
        if doc.get('candidate_source_sha256') != CANDIDATE_SHA:
            raise ValueError('candidate source mismatch')
        if doc.get('core_pins') != [list(x) for x in CORE_PINS]:
            raise ValueError('frozen core/source pins mismatch')
        inner = st.HistoryWorld.restore(base64.b64decode(doc['u1r_checkpoint_b64']))
        return cls(inner)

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
        return M8World(st.HistoryWorld(nb, self.state.history))

    def step(self, record=True):
        return _step_impl(self, record=record)


def counterfactual_step(machine, *, record=True, block_production=(),
                        block_formation=False, block_feedback=(),
                        product_override=None):
    return _step_impl(machine, record=record,
                      block_production=frozenset(int(x) for x in block_production),
                      block_formation=bool(block_formation),
                      block_feedback=frozenset(int(x) for x in block_feedback),
                      product_override=product_override)


def make_blank_origin_fixture(target=90, value=1, tape=None, credit=None, tick=0):
    """Legal ordinary blank candidate-material fixture: row1 all HOLE, legacy
    parent WRITE supplies real accepted material action/value. No candidate
    rule word or metadata preloaded."""
    mat = [HOLE] * 92
    e0 = e1 = 1
    row0 = list(st.free(e0)); row0[st.S] = 2; row0[st.CHILD] = st.handle(1, e1)
    row0[st.M:st.BORN] = [2, 1, 0, 0] * 23
    row0[st.M + 48:st.M + 52] = [0, 2, 0, 0]  # real WRITE even arg child
    row0[st.P0] = int(target); row0[st.R0] = int(value)
    row1 = list(_row(E=e1, S=1, mat=mat, parent=st.handle(0, e0)))
    row2 = list(st.free(0))
    rows = (tuple(row0), tuple(row1), tuple(row2))
    h = [list(r) for r in rows]
    h[0][st.R0] = (int(value) + 1) % 3
    h = tuple(tuple(r) for r in h)
    tape = (st.ABSENT,) * 64 if tape is None else tuple(tape)
    base = st.World('compat', rows, tick, tape, 0,
                    st.GRANT if credit is None else int(credit))
    return M8World(st.HistoryWorld(base, h))


def _step_impl(machine, record, block_production=frozenset(),
               block_formation=False, block_feedback=frozenset(),
               product_override=None):
    state0 = machine.state
    legacy_after, legacy_obs = u1r.step(state0)
    protected, old_fields, old_mat_writes, old_writers_by_cell = _old_footprint(
        state0, legacy_after, legacy_obs)
    scope_ok = legacy_after.base.rows[1][st.S] in (1, 2)
    if not scope_ok:
        nm = M8World(legacy_after)
        if record:
            obs = {
                'candidate_id': CANDIDATE_ID, 'law': LAW_ID,
                'tick': state0.base.tick,
                'legacy_observation': legacy_obs, 'm7_events': [],
                'commit': {
                    'trigger': False, 'scope_allocated_live_post_old': False,
                    'post_old_row_s': legacy_after.base.rows[1][st.S],
                    'inner_digest': nm.inner_digest(),
                    'complete_digest': nm.complete_digest(),
                    'legacy_intermediate_after_digest': legacy_after.digest(),
                    'old_accepted_footprint': old_fields,
                    'old_material_writes': old_mat_writes,
                    'old_writers_by_cell': {str(k): v for k, v in old_writers_by_cell.items()},
                    'protected_old_material_offsets': sorted(protected),
                    'old_firstfill': legacy_obs.get('firstfill', []),
                    'cost_total': 0,
                    'credit_after': nm.state.base.credit,
                },
            }
            return nm, [], obs
        return nm, [], None

    mat = [int(x) for x in legacy_after.base.rows[1][st.M:st.BORN]]
    units = recognize_units(mat)
    pre_material = [int(x) for x in state0.base.rows[1][st.M:st.BORN]]
    blank_origin = all(v == HOLE for v in pre_material)
    old_material_net_writes = []
    seen_old = set()
    for om in old_mat_writes:
        key = (om['cell'], int(om['value']))
        if key not in seen_old:
            seen_old.add(key)
            old_material_net_writes.append({'cell': om['cell'],
                                            'value': int(om['value']),
                                            'actor': om.get('actor'),
                                            'address': om.get('address'),
                                            'word': om.get('word'),
                                            'kind': om.get('kind')})
    old_material_net_writes.sort(key=lambda x: (x['cell'], x['value']))
    # Rule-formation substrate: actual old accepted material action in the
    # frozen program half (offsets 48..91); content half old writes do not
    # trigger rule synthesis. This is a structural material-region law, not a
    # specific target selector (any program-region offset/value works).
    program_old_writes = [w for w in old_material_net_writes if w['cell'] >= 48]
    can_origin_form = blank_origin and not units and bool(program_old_writes)
    trigger = bool(units) or can_origin_form
    if not trigger:
        nm = M8World(legacy_after)
        if record:
            old_final = []
            for of in old_fields:
                j, col = of['field']
                old_final.append({**of, 'final_value': nm.state.base.rows[j][col],
                                  'end_to_end_preserved':
                                      nm.state.base.rows[j][col] == of['value']})
            old_ff_nt = []
            for ff in legacy_obs.get('firstfill', []):
                rr, addr, val = int(ff[0]), int(ff[1]), int(ff[2])
                final_val = nm.state.base.rows[rr][st.M + addr]
                old_ff_nt.append({'raw': list(ff), 'final_material_value': final_val,
                                  'end_to_end_preserved': final_val == val})
            obs = {
                'candidate_id': CANDIDATE_ID, 'law': LAW_ID,
                'tick': state0.base.tick,
                'legacy_observation': legacy_obs, 'm7_events': [],
                'commit': {
                    'trigger': False, 'scope_allocated_live_post_old': True,
                    'inner_digest': nm.inner_digest(),
                    'complete_digest': nm.complete_digest(),
                    'legacy_intermediate_after_digest': legacy_after.digest(),
                    'old_accepted_footprint': old_final,
                    'old_accepted_footprint_all_preserved':
                        all(x['end_to_end_preserved'] for x in old_final),
                    'old_material_writes': old_mat_writes,
                    'old_writers_by_cell': {str(k): v for k, v in old_writers_by_cell.items()},
                    'protected_old_material_offsets': sorted(protected),
                    'old_firstfill': old_ff_nt,
                    'old_firstfill_all_preserved':
                        all(x['end_to_end_preserved'] for x in old_ff_nt),
                    'cost_total': 0,
                    'credit_after': nm.state.base.credit,
                },
            }
            return nm, [], obs
        return nm, [], None

    R, R_info = runtime_operand(state0, legacy_after)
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
        'conflict_per_rejected_group': 0,
        'old_footprint_check_per_field': FOOTPRINT_COST * len(old_fields),
        'commit': COMMIT_COST,
    }

    def add_event(ev):
        events.append(ev)

    def stage_group(fields, stage, meta):
        nonlocal rejected_groups
        props = [{'cell': int(c), 'value': int(v)} for c, v in fields]
        proposals.append({'stage': stage, 'fields': props, 'meta': meta})
        cost_items['arbitration_per_group'] += ARBITRATION_COST
        conflict = [c for c, _ in fields if c in protected]
        if conflict:
            rejected_groups += 1
            cost_items['conflict_per_rejected_group'] += CONFLICT_COST
            dec = {'stage': stage, 'accepted': False,
                   'reason': 'protected_old_accepted_footprint',
                   'fields': props, 'conflicting_cells': conflict, 'meta': meta}
            arbitration.append(dec)
            add_event({'kind': 'M8_ARBITRATION_REJECT', **dec})
            return False
        for cell, val in fields:
            mat[int(cell)] = int(val)
            applied.append({'cell': int(cell), 'value': int(val), 'stage': stage})
        arbitration.append({'stage': stage, 'accepted': True,
                            'reason': 'disjoint_from_protected_old_footprint',
                            'fields': props, 'meta': meta})
        return True

    # Stage 1: production by all post-old recognized ready units.
    for u in units:
        b = u['base']
        if b in block_production:
            add_event({'kind': 'M8_PRODUCTION_BLOCKED', 'base': b})
            continue
        if not u['token_ready']:
            continue
        out = eval_rule(u['p'], R)
        fields = [(u['product'][0], out[0]), (u['product'][1], out[1]),
                  (u['product'][2], out[2]), (b, 0)]
        meta = {'base': b, 'product_cells': u['product'],
                'output_map': list(out), 'rule_coeffs': u['rule_coeffs']}
        ok = stage_group(fields, 'produce', meta)
        if ok:
            produced_count += 1
            rec = {'base': b, 'product_cells': u['product'],
                   'output_map': list(out), 'actual_current_event': True}
            accepted_production[b] = rec
            if all(mat[c] == out[j] for j, c in enumerate(u['product'])):
                effective_products.append({**rec, 'material_matches': True})
            add_event({'kind': 'M8_PRODUCE', 'base': b,
                       'identity': [b, list(u['p']), list(u['f'])],
                       'rule_coeffs': u['rule_coeffs'],
                       'runtime_operand': list(R), 'output_map': list(out),
                       'product_cells': u['product'],
                       'writes': [list(f) for f in fields]})
        else:
            add_event({'kind': 'M8_PRODUCTION_ARBITRATED_REJECT', 'base': b})

    if product_override:
        for b, vals in sorted(product_override.items()):
            b = int(b)
            ch = b + 8, b + 9, b + 10
            if any(c in protected for c in ch):
                raise ValueError('cannot override protected channel')
            for j, c in enumerate(ch):
                mat[c] = int(vals[j])
                applied.append({'cell': c, 'value': int(vals[j]),
                                'stage': 'counterfactual_override'})
            add_event({'kind': 'M8_COUNTERFACTUAL_CHANNEL_OVERRIDE',
                       'base': b, 'channel': list(ch), 'values': [int(x) for x in vals]})

    # Stage 2: uniform formation from current accepted effective products or
    # (blank-origin only) from real current old accepted material writes.
    formed_this_step = False
    if block_formation:
        add_event({'kind': 'M8_FORMATION_BLOCKED'})
    else:
        blank = find_blank_span(mat, units)
        effective_products = []
        for pb, rec0 in sorted(accepted_production.items()):
            ch0 = rec0['product_cells']
            actual0 = tuple(int(mat[c]) for c in ch0)
            if all(v in (0, 1, 2) for v in actual0):
                effective_products.append({
                    'base': pb, 'product_cells': ch0,
                    'actual_material': list(actual0),
                    'output_map': list(actual0),
                    'accepted_production_output_map': list(rec0['output_map']),
                    'current_material_differs_from_event':
                        list(actual0) != list(rec0['output_map']),
                    'actual_production_occurrence': True,
                })
        if blank is not None and units and not effective_products:
            full = []
            for u in units:
                vals = [mat[c] for c in u['product']]
                if all(v in (0, 1, 2) for v in vals):
                    full.append({'base': u['base'], 'product_cells': u['product'],
                                 'material': vals,
                                 'attributed_to_current_producer': False})
            if full:
                add_event({'kind': 'M8_RAW_INVENTORY_NOT_EFFECTIVE_PRODUCT',
                           'channels': full})
        if blank is not None and effective_products:
            eff = sorted(effective_products, key=lambda x: x['base'])
            ysum = tuple(sum((i + 1) * ep['output_map'][j]
                             for i, ep in enumerate(eff)) % 3 for j in range(3))
            pb = {ep['base'] for ep in eff}
            coeff_sum = tuple(sum(u['p'][j] for u in units if u['base'] in pb) % 3
                              for j in (1, 2, 3))
            new_p = (TOKEN_READY,
                     (ysum[0] + coeff_sum[0] + R[0] + 1) % 3,
                     (ysum[1] + coeff_sum[1] + 2 * R[1] + 2) % 3,
                     (ysum[2] + coeff_sum[2] + R[2] + 1) % 3)
            new_f = fword_for_p(new_p, 0)
            newvals = list(new_p) + list(new_f)
            chk = unit_check(new_p, new_f, blank)
            meta = {'base': blank, 'mode': 'current_effective_products',
                    'source_bases': [ep['base'] for ep in eff],
                    'payload_ysum': list(ysum), 'coeff_sum': list(coeff_sum),
                    'new_p': list(new_p), 'new_f': list(new_f), 'check_value': chk,
                    'product_cells': [blank + 8, blank + 9, blank + 10]}
            new_stable = [(u['base'], tuple(u['p']), tuple(u['f'])) for u in units]
            new_stable.append((blank, tuple(new_p), tuple(new_f)))
            markers = org_markers(new_stable)
            fields = [(blank + i, newvals[i]) for i in range(8)] + [(blank + 11, chk)] + [
                (c, markers[i]) for i, c in enumerate(ORG_MARKER_CELLS)]
            meta['org_markers'] = markers
            if stage_group(fields, 'form_products', meta):
                formation_count += 1
                formed_this_step = True
                add_event({'kind': 'M8_FORM', 'mode': 'current_effective_products',
                           'base': blank, 'reads_effective_products': eff,
                           'payload_ysum': list(ysum), 'coeff_sum': list(coeff_sum),
                           'new_p': list(new_p), 'new_f': list(new_f),
                           'writes': [list(f) for f in fields]})
            else:
                add_event({'kind': 'M8_FORMATION_ARBITRATED_REJECT', 'base': blank})
        elif blank is not None and can_origin_form:
            # Uniform synthesis from actual frozen old accepted material write
            # action; blank initial material has no preloaded rule word.
            payload = []
            for j in range(3):
                payload.append(sum((i + 1) * ((w['value'] + ((w['cell'] + j) % 3)) % 3)
                                   for i, w in enumerate(old_material_net_writes)) % 3)
            new_p = (TOKEN_READY,
                     (payload[0] + R[0] + 1) % 3,
                     (payload[1] + 2 * R[1] + 2) % 3,
                     (payload[2] + R[2] + 1) % 3)
            new_f = fword_for_p(new_p, 0)
            newvals = list(new_p) + list(new_f)
            chk = unit_check(new_p, new_f, blank)
            meta = {'base': blank, 'mode': 'ordinary_old_material_origin',
                    'reads_old_material_writes': old_material_net_writes,
                    'payload': payload, 'new_p': list(new_p), 'new_f': list(new_f),
                    'check_value': chk,
                    'product_cells': [blank + 8, blank + 9, blank + 10]}
            new_stable = [(blank, tuple(new_p), tuple(new_f))]
            markers = org_markers(new_stable)
            fields = [(blank + i, newvals[i]) for i in range(8)] + [(blank + 11, chk)] + [
                (c, markers[i]) for i, c in enumerate(ORG_MARKER_CELLS)]
            meta['org_markers'] = markers
            if stage_group(fields, 'form_old_origin', meta):
                formation_count += 1
                formed_this_step = True
                add_event({'kind': 'M8_FORM_OLD_MATERIAL_ORIGIN',
                           'mode': 'ordinary_old_material_origin', 'base': blank,
                           'reads_old_material_writes': old_material_net_writes,
                           'payload': payload, 'new_p': list(new_p),
                           'new_f': list(new_f),
                           'writes': [list(f) for f in fields]})
            else:
                add_event({'kind': 'M8_FORMATION_ARBITRATED_REJECT', 'base': blank})

    # Stage 2b: finite-space saturation update/replacement.
    if (not block_formation) and not formed_this_step and find_blank_span(mat, units) is None and units and effective_products:
        rb = min(u['base'] for u in units)
        eff = sorted(effective_products, key=lambda x: x['base'])
        ysum = tuple(sum((i + 1) * ep['output_map'][j]
                         for i, ep in enumerate(eff)) % 3 for j in range(3))
        pb = {ep['base'] for ep in eff}
        coeff_sum = tuple(sum(u['p'][j] for u in units if u['base'] in pb) % 3
                          for j in (1, 2, 3))
        new_p = (TOKEN_READY,
                 (ysum[0] + coeff_sum[0] + R[0] + 1) % 3,
                 (ysum[1] + coeff_sum[1] + 2 * R[1] + 2) % 3,
                 (ysum[2] + coeff_sum[2] + R[2] + 1) % 3)
        new_f = fword_for_p(new_p, 0)
        newvals = list(new_p) + list(new_f)
        chk = unit_check(new_p, new_f, rb)
        meta = {'base': rb, 'mode': 'saturation_replacement', 'replaces_base': rb,
                'source_bases': [ep['base'] for ep in eff],
                'payload_ysum': list(ysum), 'coeff_sum': list(coeff_sum),
                'new_p': list(new_p), 'new_f': list(new_f), 'check_value': chk}
        rep_stable = []
        for u in units:
            if u['base'] == rb:
                rep_stable.append((rb, tuple(new_p), tuple(new_f)))
            else:
                rep_stable.append((u['base'], tuple(u['p']), tuple(u['f'])))
        markers = org_markers(rep_stable)
        fields = [(rb + i, newvals[i]) for i in range(8)] + [(rb + 11, chk)] + [
            (c, markers[i]) for i, c in enumerate(ORG_MARKER_CELLS)]
        meta['org_markers'] = markers
        if stage_group(fields, 'replace_form', meta):
            formation_count += 1
            add_event({'kind': 'M8_FORM_REPLACE', 'mode': 'saturation_replacement',
                       'base': rb, 'reads_effective_products': eff,
                       'payload_ysum': list(ysum), 'coeff_sum': list(coeff_sum),
                       'new_p': list(new_p), 'new_f': list(new_f),
                       'writes': [list(f) for f in fields]})
        else:
            add_event({'kind': 'M8_REPLACEMENT_ARBITRATED_REJECT', 'base': rb})

    # Stage 3: feedback requires current-transition accepted production event,
    # actual material matches expected output; no stored tag acceptance.
    for u in units:
        b = u['base']
        p_now = tuple(int(x) for x in mat[b:b + 4])
        f_now = tuple(int(x) for x in mat[b + 4:b + 8])
        if not _unit_signed(p_now, f_now):
            continue
        if p_now[0] != 0 or f_now[0] != ACK_READY:
            continue
        if b in block_feedback:
            add_event({'kind': 'M8_FEEDBACK_BLOCKED', 'base': b})
            continue
        feedback_count += 1
        expected = eval_rule(u['p'], R)
        actual = tuple(int(mat[c]) for c in u['product'])
        prod_occ = accepted_production.get(b)
        cert_ok = (prod_occ is not None and prod_occ['output_map'] == list(expected)
                   and actual == expected)
        if not cert_ok:
            add_event({'kind': 'M8_FEEDBACK_SOURCE_INVALID', 'base': b,
                       'expected': list(expected), 'actual_material': list(actual),
                       'accepted_production_this_transition': prod_occ is not None,
                       'attributed_to_current_producer': False})
            continue
        fields = [(b, TOKEN_READY), (b + 5, (f_now[1] + 1) % 3)]
        if stage_group(fields, 'feedback', {'base': b,
                                            'product_cells': u['product'],
                                            'actual_material': list(actual)}):
            add_event({'kind': 'M8_FEEDBACK', 'base': b,
                       'reads_actual_material': [u['product'], list(actual)],
                       'expected': list(expected),
                       'actual_production_occurrence': True,
                       'writes': [list(f) for f in fields]})
        else:
            add_event({'kind': 'M8_FEEDBACK_ARBITRATED_REJECT', 'base': b})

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
    if not st.legal(new_rows, tick_new := legacy_after.base.tick):
        raise ValueError('M8 successor illegal')
    base = st.World(legacy_after.base.profile, new_rows, tick_new,
                    legacy_after.base.tape, legacy_after.base.cursor, credit)
    nm = M8World(st.HistoryWorld(base, legacy_after.history))
    if not record:
        return nm, [], None
    old_final = []
    for of in old_fields:
        j, col = of['field']
        old_final.append({**of, 'final_value': nm.state.base.rows[j][col],
                          'end_to_end_preserved':
                              nm.state.base.rows[j][col] == of['value']})
    old_ff = []
    for ff in legacy_obs.get('firstfill', []):
        rr, addr, val = int(ff[0]), int(ff[1]), int(ff[2])
        final_val = nm.state.base.rows[rr][st.M + addr]
        old_ff.append({'raw': list(ff), 'final_material_value': final_val,
                       'end_to_end_preserved': final_val == val})
    obs = {
        'candidate_id': CANDIDATE_ID, 'law': LAW_ID,
        'tick': state0.base.tick,
        'legacy_observation': legacy_obs, 'm7_events': events,
        'commit': {
            'trigger': True, 'scope_allocated_live_post_old': True,
            'inner_digest': nm.inner_digest(),
            'complete_digest': nm.complete_digest(),
            'legacy_intermediate_after_digest': legacy_after.digest(),
            'legacy_observation_after_digest': legacy_obs.get('after'),
            'old_accepted_footprint': old_final,
            'old_accepted_footprint_all_preserved':
                all(x['end_to_end_preserved'] for x in old_final),
            'old_material_writes': old_mat_writes,
            'old_writers_by_cell': {str(k): v for k, v in old_writers_by_cell.items()},
            'protected_old_material_offsets': sorted(protected),
            'old_firstfill': old_ff,
            'old_firstfill_all_preserved': all(x['end_to_end_preserved'] for x in old_ff),
            'blank_origin_pre_state': blank_origin,
            'organization_post_old': units,
            'organization_final': recognize_units(nm.material),
            'runtime_operand': R_info,
            'proposals': proposals, 'arbitration': arbitration,
            'accepted_production': accepted_production,
            'effective_products': effective_products,
            'candidate_writes_applied': applied,
            'cost_items': cost_items, 'cost_total': total_cost,
            'credit_after': credit,
            'record_false_state_identical': True,
        },
    }
    return nm, events, obs


if __name__ == '__main__':
    x = make_blank_origin_fixture()
    print(json.dumps(x.observe(), indent=2)[:2000])
