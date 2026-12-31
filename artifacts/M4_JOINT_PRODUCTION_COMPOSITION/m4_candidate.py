#!/usr/bin/env python3
"""M4 zero-native engineering candidate.

Joint committed production composition:
  * Frozen U1-R transition runs first as an authoritative old commit for the
    tick (complete HistoryWorld; all old relations/input/age/gate/resource/
    history/observation).
  * Candidate material processing is an explicit ownership-aware commit layer
    over that complete old commit: material cells changed by frozen old
    transition are PROTECTED old committed values and are never cleared or
    overwritten by candidate stages. Candidate writes only unprotected cells.
    A unified commit observation reports intermediate frozen digest, final
    digest, protected old material cells, old accepted/firstfill ledger, new
    writes/conflicts, and explicit candidate costs.
  * Three fixed canonical unit roles occupy bases (0,8,16):
      base 0  source A  -> product channel P_A=(60,61,62)
      base 8  formed B  -> product channel P_B=(64,65,66)
      base 16 combo C   -> product channel P_C=(68,69,70)
    Legacy public cells (80,81,82) are READ-ONLY runtime context material for
    the candidate layer (never cleared/written by it).
  * Recognized unit (per-unit enforced): complete P/F, p0 in {0,1}, f0=1,
    F[2]=sig2(map(P)), F[3]=sig3(map(P)). Invalid signatures neither execute
    nor receive feedback.
  * Runtime context: ctx = (input_token % 3 + sum(valid ternary legacy public
    cells (80,81,82))) % 3. Processing function of any ready unit:
      proc(M,ctx)=((M0+ctx+1)%3,(M1+2ctx+2)%3,(M2+ctx)%3)
    (context-dependent, never identity).
  * Ordered candidate stages (no disabling switch):
      0 ownership scan / protected old cells preserved; clear candidate
        product channels only if no cell in that channel is protected.
      1 all recognized ready units (different channels) produce simultaneously
        into their own channels, consume p0:1->0; invalid signature rejected;
        ownership-blocked channel produces nothing.
      2 formation from actual committed product material:
          base8 blank + valid P_A -> B map = propagate(P_A,ctx), dynamic sig
          base16 blank + valid P_A,P_B -> C map = combine(P_A,P_B,ctx),
            genuine two-mechanism runtime composition, dynamic sig
      3 feedback for recognized p0=0 units compares own expected proc(map,ctx)
        with actual committed material in its channel; match restores p0=1 and
        advances F ack f1; mismatch no write.
      4 commit final material rows disjoint from protected old cells; validate
        frozen legal(state); deduct explicit candidate cost from frozen
        successor credit symmetrically record True/False; preserve frozen
        legacy history H exactly (candidate writes appear in next tick's frozen
        history delta since base rows carry them).
No side tables, no external selector, no preloaded semantics, no natural run.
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

CANDIDATE_ID = 'M4-JPC-v1'
LAW_ID = 'M4-JOINT-OWNED-COMMIT-RUNTIME-RECOMBINATION-v1'
UNIT_BASES = (0, 8, 16)
TRIGGER_BASES = (0, 8, 16)
PRODUCT_BY_BASE = {
    0: (60, 61, 62),
    8: (64, 65, 66),
    16: (68, 69, 70),
}
LEGACY_CONTEXT_CELLS = (80, 81, 82)
HOLE = 3
TOKEN_READY = 1
ACK_READY = 1
SCAN_COST = 1
OWNERSHIP_CHECK_COST = 1
CLEAR_COST = 1
PRODUCER_COST = 4
FORMATION_COST = 4
FEEDBACK_COST = 2
CONFLICT_COST = 1
COMMIT_COST = 2
STRUCTURE = {
    'unit_bases': list(UNIT_BASES),
    'trigger_bases': list(TRIGGER_BASES),
    'product_by_base': {str(k): list(v) for k, v in PRODUCT_BY_BASE.items()},
    'legacy_context_cells': list(LEGACY_CONTEXT_CELLS),
    'block_len': 4,
    'token_ready': TOKEN_READY,
    'ack_ready': ACK_READY,
    'costs': {
        'scan': SCAN_COST,
        'ownership_check': OWNERSHIP_CHECK_COST,
        'clear': CLEAR_COST,
        'producer': PRODUCER_COST,
        'formation': FORMATION_COST,
        'feedback': FEEDBACK_COST,
        'conflict': CONFLICT_COST,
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


def _map_of(pword):
    _, p1, p2, p3 = pword
    return ((p1 + 1) % 3, (p2 + 2) % 3, (p3 + 1) % 3)


def _pword_for_map(y):
    y0, y1, y2 = y
    return (1, (y0 - 1) % 3, (y1 - 2) % 3, (y2 - 1) % 3)


def proc_map(m, ctx):
    """Runtime input/material-conditioned processing (never identity)."""
    return ((m[0] + ctx + 1) % 3,
            (m[1] + 2 * ctx + 2) % 3,
            (m[2] + ctx) % 3)


def propagate_map(y, ctx):
    """Form new B function from actual A product + runtime context."""
    return ((y[0] + ctx) % 3,
            (y[1] + 2 * ctx + 1) % 3,
            (y[2] + 2 * ctx + 2) % 3)


def combine_map(ya, yb, ctx):
    """Combine two independent product mechanisms + runtime context."""
    return ((ya[0] + 2 * yb[0] + ctx + 1) % 3,
            (2 * ya[1] + yb[1] + 2 * ctx + 2) % 3,
            (ya[2] + yb[2] + 2 * ctx) % 3)


def sig2(y):
    return (2 * y[0] + y[1] + 1) % 3


def sig3(y):
    return (y[1] + 2 * y[2]) % 3


def fword_for_map(y, ack=0):
    return (1, ack, sig2(y), sig3(y))


def _complete(block):
    return len(block) == 4 and all(v in (0, 1, 2) for v in block)


def _is_recognized_unit(p, f):
    if not (_complete(p) and _complete(f)):
        return False
    if p[0] not in (0, 1) or f[0] != 1:
        return False
    y = _map_of(p)
    return f[2] == sig2(y) and f[3] == sig3(y)


def make_fixture(producer_word=(1, 0, 0, 0), tape=None, credit=None, tick=0,
                 legacy_public_init=(HOLE, HOLE, HOLE)):
    p0 = tuple(int(x) for x in producer_word)
    if not _complete(p0):
        raise ValueError('producer word complete ternary required')
    f0 = fword_for_map(_map_of(p0), 0)
    mat = [HOLE] * 92
    for i, v in enumerate(p0):
        mat[i] = v
    for i, v in enumerate(f0):
        mat[4 + i] = v
    for j, c in enumerate(LEGACY_CONTEXT_CELLS):
        mat[c] = int(legacy_public_init[j])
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
    return M4World(st.HistoryWorld(base, base.rows))


def material(state_hw):
    return list(state_hw.base.rows[1][st.M:st.BORN])


def is_candidate_state(state_hw):
    row = state_hw.base.rows[1]
    if row[st.S] != 1:
        return False
    mat = [int(x) for x in row[st.M:st.BORN]]
    for b in TRIGGER_BASES:
        p = tuple(mat[b:b + 4])
        f = tuple(mat[b + 4:b + 8])
        if _is_recognized_unit(p, f):
            return True
    return False


def runtime_context(legacy_after, token):
    vals = [int(legacy_after.base.rows[1][st.M + c]) for c in LEGACY_CONTEXT_CELLS]
    trit_sum = sum(v for v in vals if v in (0, 1, 2)) % 3
    token_mod = int(token) % 3
    return (token_mod + trit_sum) % 3, {
        'token_mod3': token_mod,
        'legacy_public_values': vals,
        'legacy_public_trit_sum': trit_sum,
        'ctx': (token_mod + trit_sum) % 3,
    }


def _charge_credit(available, cost):
    if type(available) is not int or type(cost) is not int or available < 0 or cost < 0:
        raise ValueError('M4 credit accounting type')
    if cost > available:
        raise ValueError('M4 credit insufficient')
    return available - cost


@dataclass(frozen=True)
class M4World:
    state: st.HistoryWorld

    @property
    def tick(self):
        return self.state.base.tick

    @property
    def material(self):
        return tuple(self.state.base.rows[1][st.M:st.BORN])

    def observe(self):
        return {
            'candidate_id': CANDIDATE_ID,
            'law': LAW_ID,
            'tick': self.tick,
            'inner_digest': self.state.digest(),
            'material_hash': sha(canon(self.material)),
            'legacy_public': [int(self.material[c]) for c in LEGACY_CONTEXT_CELLS],
            'products': {str(b): [int(self.material[c]) for c in PRODUCT_BY_BASE[b]]
                         for b in UNIT_BASES},
            'units': {str(b): [int(self.material[b + i]) for i in range(8)]
                      for b in UNIT_BASES},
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
        return M4World(st.HistoryWorld(nb, self.state.history))

    def step(self, record=True):
        return _step_impl(self, record=record)


def counterfactual_step(machine, *, record=True, product_override=None,
                        block_production=(), block_formation=(),
                        block_feedback=()):
    return _step_impl(machine, record=record,
                      product_override=product_override,
                      block_production=frozenset(int(x) for x in block_production),
                      block_formation=frozenset(int(x) for x in block_formation),
                      block_feedback=frozenset(int(x) for x in block_feedback))


def _protected_old_material(state0, legacy_after):
    """Deterministic record-independent protected set: material cells whose
    value changes under the frozen authoritative old transition."""
    m0 = state0.base.rows[1][st.M:st.BORN]
    m1 = legacy_after.base.rows[1][st.M:st.BORN]
    return {off for off in range(92) if m0[off] != m1[off]}


def _step_impl(machine, record, product_override=None,
               block_production=frozenset(), block_formation=frozenset(),
               block_feedback=frozenset()):
    state0 = machine.state
    if type(state0) is not st.HistoryWorld:
        raise TypeError('M4World requires HistoryWorld')
    trigger = is_candidate_state(state0)
    token = None
    if trigger:
        if state0.base.cursor >= len(state0.base.tape):
            # frozen step will raise EOF; keep exception authority there
            token = None
        else:
            token = state0.base.tape[state0.base.cursor]
    if record:
        legacy_after, legacy_obs = u1r.step(state0)
    else:
        legacy_after = u1r.advance_state(state0)
        legacy_obs = None
    if not trigger:
        new_machine = M4World(legacy_after)
        if record:
            obs = {
                'candidate_id': CANDIDATE_ID,
                'law': LAW_ID,
                'tick': state0.base.tick,
                'legacy_observation': legacy_obs,
                'm4_events': [],
                'commit': {
                    'trigger': False,
                    'legacy_exact_successor': True,
                    'final_digest': new_machine.state.digest(),
                    'cost': 0,
                    'candidate_writes': [],
                    'old_protected_material_cells': [],
                },
            }
            return new_machine, [], obs
        return new_machine, [], None
    if legacy_after.base.rows[1][st.S] != 1:
        new_machine = M4World(legacy_after)
        if record:
            obs = {
                'candidate_id': CANDIDATE_ID, 'law': LAW_ID,
                'tick': state0.base.tick,
                'legacy_observation': legacy_obs,
                'm4_events': [{'kind': 'M4_SKIPPED_ROW_NOT_S1',
                               'row_s': legacy_after.base.rows[1][st.S]}],
                'commit': {'trigger': True, 'final_digest': new_machine.state.digest(),
                           'cost': 0, 'candidate_writes': [],
                           'old_protected_material_cells': []},
            }
            return new_machine, obs['m4_events'], obs
        return new_machine, [], None
    protected = _protected_old_material(state0, legacy_after)
    mat = material(legacy_after)
    old_material = list(mat)
    ctx, ctx_info = runtime_context(legacy_after, token)
    events = []
    cost_items = {
        'scan': SCAN_COST * len(UNIT_BASES),
        'ownership_check': OWNERSHIP_CHECK_COST * len(UNIT_BASES),
        'clear': 0,
        'producer': 0,
        'formation': 0,
        'feedback': 0,
        'conflict': 0,
        'commit': COMMIT_COST,
    }
    candidate_writes = []
    conflicts = []
    produced = {}
    evaluated_feedback = 0

    def add(ev):
        if record:
            events.append(ev)

    def write_cell(off, value, stage, identity=None):
        nonlocal mat
        if off in protected:
            raise AssertionError('internal: attempted protected old cell overwrite')
        if mat[off] == value:
            return False
        mat[off] = value
        rec = {'cell': off, 'value': value, 'stage': stage,
               'identity': identity}
        candidate_writes.append(rec)
        return True

    # Stage 0: ownership-aware clear of candidate product channels.
    channel_blocked = {}
    for b in UNIT_BASES:
        ch = PRODUCT_BY_BASE[b]
        if protected.intersection(ch):
            channel_blocked[b] = True
            cost_items['conflict'] += CONFLICT_COST
            conflicts.append({'kind': 'PRODUCT_CHANNEL_PROTECTED_OLD_COMMIT',
                              'base': b, 'channel': list(ch),
                              'protected_cells': sorted(protected.intersection(ch))})
            add({'kind': 'M4_OWNERSHIP_BLOCK', 'reason': 'product_channel_protected_old',
                 'base': b, 'channel': list(ch),
                 'protected_cells': sorted(protected.intersection(ch))})
            continue
        channel_blocked[b] = False
        cost_items['clear'] += CLEAR_COST
        cleared = [c for c in ch if mat[c] != HOLE]
        for c in ch:
            write_cell(c, HOLE, 'clear')
        if cleared:
            add({'kind': 'M4_CLEAR_PRODUCT', 'base': b, 'channel': list(ch),
                 'cleared': cleared, 'tick': legacy_after.base.tick})

    # Stage 1: simultaneous production by all recognized ready units on
    # separate owned channels; per-unit signature enforced.
    for b in UNIT_BASES:
        ch = PRODUCT_BY_BASE[b]
        p = tuple(mat[b:b + 4]); f = tuple(mat[b + 4:b + 8])
        if not (_complete(p) and _complete(f)):
            continue
        if not _is_recognized_unit(p, f):
            if f[0] == 1:
                add({'kind': 'M4_INVALID_SIGNATURE_REJECT', 'base': b,
                     'P': list(p), 'F': list(f), 'stage': 'production'})
            continue
        if b in block_production:
            add({'kind': 'M4_PRODUCTION_BLOCKED', 'base': b})
            continue
        if p[0] != TOKEN_READY:
            continue
        if protected.intersection(range(b, b + 8)) or protected.intersection({b, b + 5}):
            conflicts.append({'kind': 'UNIT_PROTECTED_OLD_COMMIT', 'base': b})
            cost_items['conflict'] += CONFLICT_COST
            add({'kind': 'M4_OWNERSHIP_BLOCK', 'reason': 'unit_token_or_block_protected_old',
                 'base': b})
            continue
        if channel_blocked[b]:
            # old committed material owns this channel; stage0 already recorded
            # and charged the ownership conflict; do not write or consume token.
            continue
        y = proc_map(_map_of(p), ctx)
        writes = []
        for j, c in enumerate(ch):
            change = write_cell(c, y[j], 'produce', [1, b, list(p), 'M4_P'])
            writes.append({'cell': c, 'value': y[j], 'changed': change})
        change_tok = write_cell(b, 0, 'produce', [1, b, list(p), 'M4_P'])
        writes.append({'cell': b, 'value': 0, 'changed': change_tok})
        cost_items['producer'] += PRODUCER_COST
        produced[b] = y
        add({'kind': 'M4_PRODUCE', 'base': b,
             'identity': [1, b, list(p), 'M4_P'],
             'reads_P': list(p), 'reads_F': list(f),
             'runtime_ctx': ctx_info,
             'output_map': list(y), 'channel': list(ch),
             'token_old': 1, 'token_new': 0, 'writes': writes})

    # Optional exact counterfactual override of actual committed channel
    # material between production and downstream formation/feedback.
    if product_override:
        for b, vals in sorted(product_override.items()):
            b = int(b)
            if b not in PRODUCT_BY_BASE:
                raise ValueError('unknown override base')
            ch = PRODUCT_BY_BASE[b]
            if protected.intersection(ch):
                raise ValueError('cannot override protected old channel')
            for j, c in enumerate(ch):
                write_cell(c, int(vals[j]), 'counterfactual_override')
            add({'kind': 'M4_COUNTERFACTUAL_CHANNEL_OVERRIDE', 'base': b,
                 'channel': list(ch), 'values': [int(x) for x in vals]})

    # Stage 2: formation/combination reads actual committed product material.
    for b, required, form_fn, kind in (
            (8, (0,), propagate_map, 'M4_FORM_PROPAGATE'),
            (16, (0, 8), combine_map, 'M4_COMBINE_FORM')):
        if b in block_formation:
            add({'kind': 'M4_FORMATION_BLOCKED', 'base': b})
            continue
        if protected.intersection(range(b, b + 8)):
            conflicts.append({'kind': 'FORMATION_SLOT_PROTECTED_OLD_COMMIT', 'base': b})
            cost_items['conflict'] += CONFLICT_COST
            add({'kind': 'M4_OWNERSHIP_BLOCK', 'reason': 'formation_slot_protected_old',
                 'base': b})
            continue
        if not all(v == HOLE for v in mat[b:b + 8]):
            continue
        channel_vals = [tuple(mat[c] for c in PRODUCT_BY_BASE[r]) for r in required]
        if not all(all(v in (0, 1, 2) for v in vv) for vv in channel_vals):
            continue
        if len(required) == 1:
            new_map = form_fn(channel_vals[0], ctx)
        else:
            new_map = form_fn(channel_vals[0], channel_vals[1], ctx)
        pnew = _pword_for_map(new_map)
        fnew = fword_for_map(new_map, 0)
        newvals = list(pnew) + list(fnew)
        writes = []
        for i, v in enumerate(newvals):
            change = write_cell(b + i, v, 'formation', [1, b, list(pnew), 'M4_P'])
            writes.append({'cell': b + i, 'value': v, 'changed': change})
        cost_items['formation'] += FORMATION_COST
        ev = {'kind': kind, 'base': b,
              'identity': [1, b, list(pnew), 'M4_P'],
              'reads_channels': {str(r): list(PRODUCT_BY_BASE[r]) for r in required},
              'reads_actual_material': [list(vv) for vv in channel_vals],
              'runtime_ctx': ctx_info,
              'new_function_map': list(new_map),
              'writes': writes}
        if len(required) == 2:
            ev['composes_independent_maps'] = [list(channel_vals[0]), list(channel_vals[1])]
            ev['combine_depends_on_both'] = True
        add(ev)

    # Stage 3: feedback reads actual committed public channel material.
    for b in UNIT_BASES:
        p = tuple(mat[b:b + 4]); f = tuple(mat[b + 4:b + 8])
        if not (_complete(p) and _complete(f)):
            continue
        if not _is_recognized_unit(p, f):
            if p[0] == 0 and f[0] == 1:
                add({'kind': 'M4_INVALID_SIGNATURE_REJECT', 'base': b,
                     'P': list(p), 'F': list(f), 'stage': 'feedback'})
            continue
        if b in block_feedback:
            if p[0] == 0 and f[0] == 1:
                add({'kind': 'M4_FEEDBACK_BLOCKED', 'base': b})
            continue
        if p[0] != 0 or f[0] != ACK_READY:
            continue
        if protected.intersection({b, b + 5}):
            conflicts.append({'kind': 'FEEDBACK_TOKEN_PROTECTED_OLD_COMMIT', 'base': b})
            cost_items['conflict'] += CONFLICT_COST
            add({'kind': 'M4_OWNERSHIP_BLOCK', 'reason': 'feedback_token_protected_old',
                 'base': b})
            continue
        evaluated_feedback += 1
        cost_items['feedback'] += FEEDBACK_COST
        ch = PRODUCT_BY_BASE[b]
        expected = proc_map(_map_of(p), ctx)
        actual = tuple(mat[c] for c in ch)
        if actual != expected:
            add({'kind': 'M4_FEEDBACK_MISMATCH', 'base': b,
                 'identity': [1, b + 4, list(f), 'M4_F'],
                 'channel': list(ch), 'actual_public_material': list(actual),
                 'expected_runtime_output': list(expected),
                 'runtime_ctx': ctx_info})
            continue
        old_f1 = f[1]; new_f1 = (old_f1 + 1) % 3
        w1 = write_cell(b, TOKEN_READY, 'feedback', [1, b + 4, list(f), 'M4_F'])
        w2 = write_cell(b + 5, new_f1, 'feedback', [1, b + 4, list(f), 'M4_F'])
        add({'kind': 'M4_FEEDBACK', 'base': b,
             'identity': [1, b + 4, list(f), 'M4_F'],
             'reads_actual_material': [list(ch), list(actual)],
             'expected_runtime_output': list(expected),
             'channel_protected_by_old': bool(protected.intersection(ch)),
             'runtime_ctx': ctx_info,
             'writes': [{'cell': b, 'value': TOKEN_READY, 'changed': w1},
                        {'cell': b + 5, 'value': new_f1, 'changed': w2}],
             'token_old': 0, 'token_new': TOKEN_READY})

    # Stage 4: final end-to-end commit, disjoint from protected old cells.
    if any(mat[off] != old_material[off] for off in protected):
        raise AssertionError('internal: protected old material changed')
    total_cost = sum(cost_items.values())
    credit = _charge_credit(int(legacy_after.base.credit), total_cost)
    rows = [list(r) for r in legacy_after.base.rows]
    rows[1][st.M:st.BORN] = mat
    new_rows = tuple(tuple(r) for r in rows)
    if not st.legal(new_rows, legacy_after.base.tick):
        raise ValueError('M4 successor illegal')
    base = st.World(legacy_after.base.profile, new_rows, legacy_after.base.tick,
                    legacy_after.base.tape, legacy_after.base.cursor, credit)
    new_hw = st.HistoryWorld(base, legacy_after.history)
    new_machine = M4World(new_hw)
    protected_record = [[off, old_material[off], mat[off]] for off in sorted(protected)]
    if any(o != f for _, o, f in protected_record):
        raise AssertionError('internal: old protected value not final')
    if record:
        legacy_old_writes = legacy_obs.get('accepted', [])
        old_write_fields_final = []
        for rel in legacy_old_writes:
            for field, val in rel.get('writes', []):
                j, col = int(field[0]), int(field[1])
                final_val = new_rows[j][col]
                old_write_fields_final.append({
                    'actor': rel.get('actor'), 'address': rel.get('address'),
                    'field': [j, col], 'accepted_value': val,
                    'final_committed_value': final_val,
                    'end_to_end_preserved': final_val == val,
                })
        old_firstfill_final = []
        for ff in legacy_obs.get('firstfill', []):
            if len(ff) >= 3:
                rr, addr, val = int(ff[0]), int(ff[1]), int(ff[2])
                final_val = new_rows[rr][st.M + addr] if rr == 1 and 0 <= addr < 92 else None
                old_firstfill_final.append({
                    'raw': list(ff), 'final_material_value': final_val,
                    'end_to_end_preserved': final_val == val,
                })
        initial_mat = [int(x) for x in state0.base.rows[1][st.M:st.BORN]]
        final_material_delta = []
        for off in range(92):
            if initial_mat[off] != mat[off]:
                final_material_delta.append({
                    'cell': off, 'initial': initial_mat[off],
                    'after_frozen_stage': old_material[off], 'final': mat[off],
                    'owner': ('old_protected' if off in protected else 'candidate'),
                })
        obs = {
            'candidate_id': CANDIDATE_ID,
            'law': LAW_ID,
            'tick': state0.base.tick,
            'legacy_observation': legacy_obs,
            'm4_events': events,
            'commit': {
                'trigger': True,
                'final_digest': new_machine.state.digest(),
                'legacy_intermediate_after_digest': legacy_after.digest(),
                'legacy_observation_after_digest': legacy_obs.get('after'),
                'old_protected_material_cells': protected_record,
                'old_accepted_relations': legacy_old_writes,
                'old_accepted_write_fields_final': old_write_fields_final,
                'old_accepted_write_fields_end_to_end_preserved':
                    all(x['end_to_end_preserved'] for x in old_write_fields_final),
                'old_firstfill': legacy_obs.get('firstfill'),
                'old_firstfill_final': old_firstfill_final,
                'old_firstfill_end_to_end_preserved':
                    all(x['end_to_end_preserved'] for x in old_firstfill_final),
                'old_committed_material_preserved':
                    all(o == f for _, o, f in protected_record),
                'unified_final_material_delta': final_material_delta,
                'candidate_writes': candidate_writes,
                'conflicts': conflicts,
                'runtime_ctx': ctx_info,
                'cost_items': cost_items,
                'cost_total': total_cost,
                'credit_after': credit,
                'record_false_state_identical': True,
            },
        }
        return new_machine, events, obs
    return new_machine, [], None


if __name__ == '__main__':
    mm = make_fixture()
    print(json.dumps(mm.observe(), indent=2))
