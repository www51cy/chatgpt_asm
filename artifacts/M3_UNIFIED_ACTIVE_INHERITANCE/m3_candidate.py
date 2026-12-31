#!/usr/bin/env python3
"""M3 prototype: unified ACTIVE legacy U1-R + public-material formation /
new-function-type recombination. No compatibility disable switch.

Active law (always on):
  1. Detect candidate material units from state content on allocated S=1 row:
     canonical bases (0,8), complete P/F where F[0]=1, F[2]=sig2(map(P)),
     F[3]=sig3(map(P)); ack F[1] is free. Old archive preimages match 0/320.
  2. Always execute unchanged legacy U1-R transition on the full HistoryWorld
     first (u1r.step/advance_state: inputs/lifecycle/relations/resources/ledger).
     On states without recognised candidate material units, return exact legacy
     successor, original legacy H, credit and full legacy observation unchanged.
     Thus active mode preserves all 320 archived preimage successors/ledgers.
  3. On recognised candidate states (legacy successor row1 S=1 preserved),
     apply ordered material stages:
       0 clear public OUT material (consume lifecycle)
       1 producer(s) from complete P/F ready tokens write public OUT=map(P),
         consume token, conflict fail-closed
       2 formation from blank canonical slot reads actual public OUT material Y;
         creates new P word encoding NEW composed function map Z=T(Y) and
         dynamic F word signature(Z) (not source-P copy, not fixed template)
       3 feedback scans complete units p0=0,f0=1 whose own map(P) equals actual
         public OUT material; restores token and advances F ack f1.
     Candidate layer keeps legacy_after.history (original legacy latent history)
     unmodified; returns full legacy observation ledger separately from M3
     events; deducts explicit M3 cost from legacy successor credit (old refresh
     semantics), fail-closed identically record True/False.
Checkpoint binds candidate/law/structure/FROZEN U1-R source+ROM pins/candidate
source hash; restore rejects identity/source tamper.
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

CANDIDATE_ID = 'M3-UNIFIED-v1'
LAW_ID = 'M3-ACTIVE-PUBLIC-FORMATION-RECOMBINATION-v1'
PAIR_BASES = (0, 8)
OUTPUT_CELLS = (80, 81, 82)
TOKEN_READY = 1
ACK_READY = 1
HOLE = 3
PRODUCER_COST = 4
FEEDBACK_COST = 2
FORMATION_COST = 4
STRUCTURE = {
    'pair_bases': list(PAIR_BASES),
    'output_cells': list(OUTPUT_CELLS),
    'block_len': 4,
    'token_ready': TOKEN_READY,
    'ack_ready': ACK_READY,
    'costs': {'producer': PRODUCER_COST, 'formation': FORMATION_COST,
              'feedback': FEEDBACK_COST},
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
    vals.extend([3] * 92 if mat is None else mat)
    vals.append(0)
    return tuple(vals)


def _map_of(pword):
    _, p1, p2, p3 = pword
    return ((p1 + 1) % 3, (p2 + 2) % 3, (p3 + 1) % 3)


def _pword_for_map(y):
    y0, y1, y2 = y
    return (1, (y0 - 1) % 3, (y1 - 2) % 3, (y2 - 1) % 3)


def compose_new_map(y):
    # Fixed linear composition operator (det=2 != 0 mod 3, injective) with
    # constant (0,1,0): no fixed point on the 27 ternary maps, so every
    # formed function type is distinguishable from its public source Y.
    y0, y1, y2 = y
    return ((y1 + y2) % 3,
            (y0 + 2 * y2 + 1) % 3,
            (2 * y0 + y1) % 3)


def sig2(y):
    return (2 * y[0] + y[1] + 1) % 3


def sig3(y):
    return (y[1] + 2 * y[2]) % 3


def fword_for_map(y, ack=0):
    return (1, ack, sig2(y), sig3(y))


def _is_recognized_unit(pword, fword):
    if not (_complete(pword) and _complete(fword)):
        return False
    if pword[0] not in (0, 1) or fword[0] != 1:
        return False
    y = _map_of(pword)
    return fword[2] == sig2(y) and fword[3] == sig3(y)


def _complete(block):
    return len(block) == 4 and all(v in (0, 1, 2) for v in block)


def make_fixture(producer_word=(1, 0, 0, 0), blank_slot_base=8,
                 output_init=(3, 3, 3), tape=None, credit=None, tick=0):
    """Legal U1-R fixture: source candidate unit A complete with signature F,
    blank canonical base8 all HOLE (no pre-seeded second producer)."""
    p0 = tuple(int(x) for x in producer_word)
    if not _complete(p0):
        raise ValueError('producer word complete ternary required')
    f0 = fword_for_map(_map_of(p0), 0)
    mat = [3] * 92
    for i, v in enumerate(p0):
        mat[i] = v
    for i, v in enumerate(f0):
        mat[4 + i] = v
    for j, v in enumerate(output_init):
        mat[OUTPUT_CELLS[j]] = int(v)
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
    return M3World(st.HistoryWorld(base, base.rows))


def material(state_hw):
    return list(state_hw.base.rows[1][st.M:st.BORN])


def is_candidate_state(state_hw):
    """Material-content trigger: allocated S=1 and a recognized canonical unit."""
    row = state_hw.base.rows[1]
    if row[st.S] != 1:
        return False
    mat = [int(x) for x in row[st.M:st.BORN]]
    for b in PAIR_BASES:
        p = tuple(mat[b:b + 4])
        f = tuple(mat[b + 4:b + 8])
        if _is_recognized_unit(p, f):
            return True
    return False


@dataclass(frozen=True)
class M3World:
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
            'outputs': [int(self.material[c]) for c in OUTPUT_CELLS],
            'units': {str(b): [int(x) for x in self.material[b:b + 8]] for b in PAIR_BASES},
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
        """True single-key X-only: one material cell, exact H/credit preserved."""
        if type(offset) is not int or not 0 <= offset < 92 or value not in (0, 1, 2, 3):
            raise ValueError('invalid material cell')
        rows = [list(r) for r in self.state.base.rows]
        rows[1][st.M + offset] = int(value)
        new_rows = tuple(tuple(r) for r in rows)
        if not st.legal(new_rows, self.tick):
            raise ValueError('edited state illegal')
        base = self.state.base
        nb = st.World(base.profile, new_rows, base.tick, base.tape, base.cursor, base.credit)
        return M3World(st.HistoryWorld(nb, self.state.history))

    def step(self, record=True):
        return _step_impl(self, record=record, suppress_positions=frozenset(),
                          block_feedback=frozenset(), block_formation=frozenset(),
                          public_output_override=None)


def _charge_credit(available, cost):
    if type(available) is not int or type(cost) is not int or cost < 0 or available < 0:
        raise ValueError('M3 credit accounting type')
    if cost > available:
        raise ValueError('M3 credit insufficient')
    return available - cost


def counterfactual_step(machine, *, record=True, suppress_positions=(),
                        block_feedback=(), block_formation=(),
                        public_output_override=None):
    return _step_impl(machine, record=record,
                      suppress_positions=frozenset(int(x) for x in suppress_positions),
                      block_feedback=frozenset(int(x) for x in block_feedback),
                      block_formation=frozenset(int(x) for x in block_formation),
                      public_output_override=public_output_override)


def _step_impl(machine, record, suppress_positions, block_feedback,
               block_formation, public_output_override):
    state0 = machine.state
    if type(state0) is not st.HistoryWorld:
        raise TypeError('M3World requires HistoryWorld')
    # Active trigger derived solely from material content of current legal state.
    trigger = is_candidate_state(state0)
    if record:
        legacy_after, legacy_obs = u1r.step(state0)
    else:
        legacy_after = u1r.advance_state(state0)
        legacy_obs = None
    # Non-candidate old states: exact legacy successor/H/credit/ledger unchanged.
    if not trigger:
        if record:
            return M3World(legacy_after), [], legacy_obs
        return M3World(legacy_after), [], None
    # Candidate layer only on allocated S=1 row1; if legacy changed S/alloc, skip safely.
    if legacy_after.base.rows[1][st.S] != 1:
        if record:
            return M3World(legacy_after), [{'kind': 'M3_SKIPPED_ROW_NOT_S1',
                                            'row_s': legacy_after.base.rows[1][st.S]}], legacy_obs
        return M3World(legacy_after), [], None
    mat = material(legacy_after)
    events = []
    cost = 0
    feedback_count = 0

    def add(ev):
        if record:
            events.append(ev)

    # Stage 0: consume/clear old public output lifecycle
    cleared = [c for c in OUTPUT_CELLS if mat[c] != HOLE]
    for c in OUTPUT_CELLS:
        mat[c] = HOLE
    if cleared:
        add({'kind': 'M3_CLEAR_PUBLIC_OUTPUT', 'cleared_cells': cleared,
             'tick': legacy_after.base.tick})
    # Stage 1: producers
    proposals = []
    for b in PAIR_BASES:
        if b in suppress_positions or (b + 4) in suppress_positions:
            continue
        p = tuple(mat[b:b + 4]); f = tuple(mat[b + 4:b + 8])
        if not (_complete(p) and _complete(f)):
            continue
        if p[0] != TOKEN_READY or f[0] != ACK_READY:
            continue
        y = _map_of(p)
        proposals.append({'base': b, 'p': p, 'f': f, 'y': y,
                          'identity': [1, b, list(p), 'M3_P']})
    conflict = bool(proposals) and len({p['y'] for p in proposals}) > 1
    active = [] if conflict else proposals
    if conflict:
        add({'kind': 'M3_OUTPUT_CONFLICT_REJECT',
             'proposals': [p['identity'] for p in proposals]})
    for p in active:
        b = p['base']; y = p['y']
        for j, c in enumerate(OUTPUT_CELLS):
            mat[c] = y[j]
        mat[b] = 0
        add({'kind': 'M3_PRODUCE', 'step_tick': legacy_after.base.tick,
             'identity': p['identity'], 'output_map': [list(OUTPUT_CELLS), list(y)],
             'token_old': 1, 'token_new': 0,
             'reads': {'P': list(p['p']), 'F': list(p['f'])},
             'writes': [{'cell': c, 'value': y[j]} for j, c in enumerate(OUTPUT_CELLS)] +
                       [{'cell': b, 'value': 0}]})
    if public_output_override is not None:
        for j, v in enumerate(public_output_override):
            mat[OUTPUT_CELLS[j]] = int(v)
        add({'kind': 'M3_COUNTERFACTUAL_PUBLIC_OUTPUT_OVERRIDE',
             'values': [int(x) for x in public_output_override]})
    # Stage 2: formation from blank canonical slot using public OUT,
    # creating a NEW function map Z=compose_new_map(Y), dynamic F signature.
    out_tuple = tuple(mat[c] for c in OUTPUT_CELLS)
    for b in PAIR_BASES:
        if b in suppress_positions or (b + 4) in suppress_positions:
            continue
        if b in block_formation:
            add({'kind': 'M3_FORMATION_BLOCKED', 'base': b})
            continue
        slot = mat[b:b + 8]
        if len(slot) == 8 and all(v == HOLE for v in slot) and all(v in (0, 1, 2) for v in out_tuple):
            z = compose_new_map(out_tuple)
            pnew = _pword_for_map(z)
            fnew = fword_for_map(z, 0)
            newvals = list(pnew) + list(fnew)
            for i, v in enumerate(newvals):
                mat[b + i] = v
            cost += FORMATION_COST
            add({'kind': 'M3_FORM',
                 'identity': [1, b, list(pnew), 'M3_FORM'],
                 'reads_public_outputs': [list(OUTPUT_CELLS), list(out_tuple)],
                 'composed_new_function_map': list(z),
                 'source_function_map': list(out_tuple),
                 'new_is_copy_of_source': list(z) == list(out_tuple),
                 'writes': [{'cell': b + i, 'value': v} for i, v in enumerate(newvals)]})
    # Stage 3: feedback scans units, compares own map to actual public OUT
    out_tuple = tuple(mat[c] for c in OUTPUT_CELLS)
    for b in PAIR_BASES:
        if b in suppress_positions or (b + 4) in suppress_positions:
            continue
        if b in block_feedback:
            add({'kind': 'M3_FEEDBACK_BLOCKED', 'base': b})
            continue
        p = tuple(mat[b:b + 4]); f = tuple(mat[b + 4:b + 8])
        if not (_complete(p) and _complete(f)):
            continue
        if p[0] != 0 or f[0] != ACK_READY:
            continue
        own_map = tuple(_map_of(p))
        if own_map != out_tuple:
            add({'kind': 'M3_FEEDBACK_MISMATCH', 'base': b,
                 'function_map': list(own_map), 'public_outputs': list(out_tuple)})
            continue
        old_f1 = f[1]
        new_f1 = (old_f1 + 1) % 3
        mat[b] = TOKEN_READY
        mat[b + 5] = new_f1
        feedback_count += 1
        add({'kind': 'M3_FEEDBACK',
             'identity': [1, b + 4, list(f), 'M3_F'],
             'reads_public_outputs': [list(OUTPUT_CELLS), list(out_tuple)],
             'reads_producer_word': list(p),
             'writes': [{'cell': b, 'value': TOKEN_READY},
                        {'cell': b + 5, 'value': new_f1}],
             'token_old': 0, 'token_new': TOKEN_READY})
    cost += PRODUCER_COST * len(active) + FEEDBACK_COST * feedback_count
    rem = _charge_credit(int(legacy_after.base.credit), cost)
    rows = [list(r) for r in legacy_after.base.rows]
    rows[1][st.M:st.BORN] = mat
    new_rows = tuple(tuple(r) for r in rows)
    if not st.legal(new_rows, legacy_after.base.tick):
        raise ValueError('M3 successor illegal')
    base = st.World(legacy_after.base.profile, new_rows, legacy_after.base.tick,
                    legacy_after.base.tape, legacy_after.base.cursor, rem)
    # Preserve original legacy latent history H unchanged (not post-state rows).
    new_hw = st.HistoryWorld(base, legacy_after.history)
    new_machine = M3World(new_hw)
    if record:
        return new_machine, events, legacy_obs
    return new_machine, [], None


if __name__ == '__main__':
    m = make_fixture()
    print(json.dumps(m.observe(), indent=2))
