#!/usr/bin/env python3
"""M2 prototype candidate: M2-IFM (Independent material-output consumption /
formation from blank composite units, integrated with legacy U1-R step).

Same candidate mode:
  * Every M2World step first invokes the unchanged frozen U1-R `u1r.step` on
    its full HistoryWorld (open widechar inputs, AGE/GATE/TTL/lifecycle,
    material/relations/resources/history execution inherited in the same
    transition). If composition_enabled is False, the wrapper returns exactly
    the legacy successor (used for same-machine archived regression).
  * When composition_enabled is True, after the legacy step a new composition
    layer acts on ordinary material cells of allocated unit row 1 using fixed
    canonical composite unit bases (0,8) and public output channels OUT=(80,81,82).
    No pair_bases or structure configuration is accepted by production `step`;
    structure is part of candidate law/checkpoint identity.
Composition layer ordered stages (material-derived, no host active_prop loop):
  0. Public output clearance: previous OUT material is consumed/cleared to HOLE.
  1. Producer stage: any complete unit P/F with p0=1,f0=1 proposes output map
     Y=((p1+1)%3,(p2+2)%3,(p3+1)%3); conflicting proposals fail closed; writes
     public OUT=Y, consumes p0:1->0.
  2. Formation stage: for any canonical blank unit slot (all 8 cells HOLE) and
     post-producer public OUT a complete ternary triple Y, builds a new complete
     composite unit directly from the *public output material* (no internal
     signal copy), P word encoding Y, F word (1,0,0,0). This is the new mechanism
     formation channel; no second producer is pre-seeded.
  3. Feedback stage: scans existing complete units with p0=0,f0=1 and compares
     their content function map to the actual public OUT material cells; on
     exact match writes token p0=0->1 and advances F ack digit f1; reads public
     OUT cells (not any private P signal copy). Feedback-block control omits
     this stage; public output override control mutates OUT between producer and
     downstream stages for counterfactual tests only.

All state remains frozen U1-R HistoryWorld; checkpoint wraps candidate ID/law/
structure/flag + inner checkpoint bytes and validates identity.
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

CANDIDATE_ID = 'M2-IFM-v1'
LAW_ID = 'M2-ORDER-PUBLIC-OUTPUT-FORMATION-v1'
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
}


def canon(x):
    return json.dumps(x, sort_keys=True, separators=(',', ':'), ensure_ascii=False).encode()


def sha(x):
    return hashlib.sha256(x).hexdigest()


def _row(E=0, S=0, mat=None, parent=0, child=0):
    vals = [E, S, 0, 0, 0, 0, parent, child, 0]
    vals.extend([3] * 92 if mat is None else mat)
    vals.append(0)
    return tuple(vals)


def make_fixture(pair_base0_word=(1, 0, 0, 0), feedback0_word=(1, 0, 0, 0),
                 blank_slot_base=8, output_init=(3, 3, 3), tape=None, credit=None,
                 tick=0):
    """Strict legal M2 fixture: source composite unit at base0, blank slot at
    base8 (all HOLE), no pre-seeded second producer. Unit0 is active S=2,
    unit1 allocated S=1 carrying material layout, unit2 free."""
    mat = [3] * 92
    b0 = 0
    p0 = tuple(int(x) for x in pair_base0_word)
    f0 = tuple(int(x) for x in feedback0_word)
    if len(p0) != 4 or len(f0) != 4 or any(3 in p0 or 3 in f0 for _ in [0]):
        raise ValueError('base unit words must be complete ternary 4-tuples')
    for i, v in enumerate(p0):
        mat[b0 + i] = v
    for i, v in enumerate(f0):
        mat[b0 + 4 + i] = v
    # blank_slot_base and +4 remain HOLE (3)
    for j, v in enumerate(output_init):
        mat[OUTPUT_CELLS[j]] = int(v)
    e0 = e1 = 1
    row0 = list(st.free(e0))
    row0[st.S] = 2
    row0[st.CHILD] = st.handle(1, e1)
    row0[st.M:st.BORN] = [0] * 92
    row1 = list(_row(E=e1, S=1, mat=mat, parent=st.handle(0, e0)))
    row2 = list(st.free(0))
    rows = (tuple(row0), tuple(row1), tuple(row2))
    if not st.legal(rows, tick):
        raise ValueError('fixture illegal')
    tape = (0,) * 64 if tape is None else tuple(tape)
    base = st.World('unified', rows, tick, tape, 0, st.GRANT if credit is None else int(credit))
    hw = st.HistoryWorld(base, base.rows)
    return M2World(hw)


def material(state_hw):
    return list(state_hw.base.rows[1][st.M:st.BORN])


def _complete(block):
    return len(block) == 4 and all(v in (0, 1, 2) for v in block)


def _map_of(pword):
    _, p1, p2, p3 = pword
    return ((p1 + 1) % 3, (p2 + 2) % 3, (p3 + 1) % 3)


def _pword_for_map(y):
    y0, y1, y2 = y
    return (1, (y0 - 1) % 3, (y1 - 2) % 3, (y2 - 1) % 3)


@dataclass(frozen=True)
class M2World:
    state: st.HistoryWorld
    composition_enabled: bool = True

    @property
    def tick(self):
        return self.state.base.tick

    @property
    def material(self):
        return tuple(self.state.base.rows[1][st.M:st.BORN])

    def observe(self):
        """Read-only observation; no state/credit/RNG/counter changes."""
        return {
            'candidate_id': CANDIDATE_ID,
            'law': LAW_ID,
            'composition_enabled': self.composition_enabled,
            'tick': self.tick,
            'inner_digest': self.state.digest(),
            'material_hash': sha(canon(self.material)),
            'outputs': [int(self.material[c]) for c in OUTPUT_CELLS],
            'units': {str(b): {
                'P': [int(x) for x in self.material[b:b + 4]],
                'F': [int(x) for x in self.material[b + 4:b + 8]],
            } for b in PAIR_BASES},
        }

    def checkpoint(self):
        inner = self.state.checkpoint()
        doc = {
            'candidate_id': CANDIDATE_ID,
            'law': LAW_ID,
            'structure': STRUCTURE,
            'composition_enabled': bool(self.composition_enabled),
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
            raise ValueError('candidate structure/params mismatch')
        if type(doc.get('composition_enabled')) is not bool:
            raise ValueError('composition flag')
        inner = st.HistoryWorld.restore(base64.b64decode(doc['u1r_checkpoint_b64']))
        return cls(inner, composition_enabled=doc['composition_enabled'])

    def with_material_cell(self, offset, value):
        """True single-key X-only edit: change one material cell, preserve H unchanged."""
        if type(offset) is not int or not 0 <= offset < 92 or value not in (0, 1, 2, 3):
            raise ValueError('invalid material cell')
        rows = [list(r) for r in self.state.base.rows]
        rows[1][st.M + offset] = int(value)
        new_rows = tuple(tuple(r) for r in rows)
        if not st.legal(new_rows, self.tick):
            raise ValueError('edited rows illegal')
        base = self.state.base
        new_base = st.World(base.profile, new_rows, base.tick, base.tape,
                            base.cursor, base.credit)
        # preserve exact history rows (single-key X only)
        new_hw = st.HistoryWorld(new_base, self.state.history)
        return M2World(new_hw, composition_enabled=self.composition_enabled)

    def step(self, record=True):
        """Production step: fixed law, no mutable structure/control parameters."""
        return _step_impl(self, record=record, suppress_positions=frozenset(),
                          block_feedback=frozenset(), block_formation=frozenset(),
                          public_output_override=None)

    def observe_after_legacy(self, legacy_after):
        """Read-only view of the full U1-R successor (for same-candidate checks)."""
        return {
            'candidate_id': CANDIDATE_ID,
            'law': LAW_ID,
            'inner_after_digest': legacy_after.digest(),
        }


def counterfactual_step(machine, *, record=True, suppress_positions=(),
                        block_feedback=(), block_formation=(),
                        public_output_override=None):
    """External counterfactual intervention API, never used by production step.
    It shares fixed canonical structure/law; controls are explicit test
    interventions (source-position suppression, feedback/formation block,
    between-stage public-output substitution)."""
    return _step_impl(machine, record=record,
                      suppress_positions=frozenset(int(x) for x in suppress_positions),
                      block_feedback=frozenset(int(x) for x in block_feedback),
                      block_formation=frozenset(int(x) for x in block_formation),
                      public_output_override=public_output_override)


def _step_impl(machine, record, suppress_positions, block_feedback,
               block_formation, public_output_override):
    state0 = machine.state
    if type(state0) is not st.HistoryWorld:
        raise TypeError('M2World requires HistoryWorld')
    # Always run unchanged legacy U1-R transition in the same candidate mode.
    if record:
        legacy_after, legacy_obs = u1r.step(state0)
    else:
        legacy_after = u1r.advance_state(state0)
    if not machine.composition_enabled:
        # Same-candidate legacy-compatible mode returns exact U1-R successor.
        if record:
            return M2World(legacy_after, False), [{'kind': 'M2_LEGACY_ONLY',
                                                   'tick': legacy_after.base.tick}]
        return M2World(legacy_after, False), []
    mat = material(legacy_after)
    original_mat = list(mat)
    events = []
    cost = 0
    feedback_count = 0

    def add(ev):
        if record:
            events.append(ev)

    # Stage 0: public output clearance (consume/remove previous output material)
    cleared = [c for c in OUTPUT_CELLS if mat[c] != HOLE]
    for c in OUTPUT_CELLS:
        mat[c] = HOLE
    if cleared:
        add({'kind': 'M2_CLEAR_PUBLIC_OUTPUT', 'cleared_cells': cleared,
             'tick': legacy_after.base.tick})

    # Stage 1: producers derived only from material unit blocks
    proposals = []
    for b in PAIR_BASES:
        if b in suppress_positions or (b + 4) in suppress_positions:
            continue
        pword = tuple(mat[b:b + 4])
        fword = tuple(mat[b + 4:b + 8])
        if not (_complete(pword) and _complete(fword)):
            continue
        if pword[0] != TOKEN_READY or fword[0] != ACK_READY:
            continue
        y = _map_of(pword)
        proposals.append({'base': b, 'pword': pword, 'fword': fword, 'y': y,
                          'identity': [1, b, list(pword), 'M2_P']})
    conflict = bool(proposals) and len({p['y'] for p in proposals}) > 1
    active = [] if conflict else proposals
    if conflict:
        add({'kind': 'M2_OUTPUT_CONFLICT_REJECT',
             'proposals': [p['identity'] for p in proposals]})
    for p in active:
        b = p['base']; y = p['y']
        for j, c in enumerate(OUTPUT_CELLS):
            mat[c] = y[j]
        mat[b] = 0
        add({'kind': 'M2_PRODUCE', 'step_tick': legacy_after.base.tick,
             'identity': p['identity'], 'output_map': [list(OUTPUT_CELLS), list(y)],
             'token_old': 1, 'token_new': 0,
             'reads': {'P': list(p['pword']), 'F': list(p['fword'])},
             'writes': [{'cell': c, 'value': y[j]} for j, c in enumerate(OUTPUT_CELLS)] +
                       [{'cell': b, 'value': 0}]})
    # optional between-stage public-output counterfactual substitution
    if public_output_override is not None:
        for j, v in enumerate(public_output_override):
            mat[OUTPUT_CELLS[j]] = int(v)
        add({'kind': 'M2_COUNTERFACTUAL_PUBLIC_OUTPUT_OVERRIDE',
             'values': [int(x) for x in public_output_override]})
    # Stage 2: formation from blank canonical slots using public OUT material
    out_tuple = tuple(mat[c] for c in OUTPUT_CELLS)
    for b in PAIR_BASES:
        if b in suppress_positions or (b + 4) in suppress_positions:
            continue
        if b in block_formation:
            add({'kind': 'M2_FORMATION_BLOCKED', 'base': b})
            continue
        slot = mat[b:b + 8]
        if len(slot) == 8 and all(v == HOLE for v in slot) and all(v in (0, 1, 2) for v in out_tuple):
            pnew = _pword_for_map(out_tuple)
            fnew = (1, 0, 0, 0)
            newvals = list(pnew) + list(fnew)
            for i, v in enumerate(newvals):
                mat[b + i] = v
            cost += FORMATION_COST
            add({'kind': 'M2_FORM',
                 'identity': [1, b, list(pnew), 'M2_FORM'],
                 'reads_public_outputs': [list(OUTPUT_CELLS), list(out_tuple)],
                 'writes': [{'cell': b + i, 'value': v} for i, v in enumerate(newvals)]})
    # Stage 3: feedback reads actual public OUT material, restores matching units
    out_tuple = tuple(mat[c] for c in OUTPUT_CELLS)
    for b in PAIR_BASES:
        if b in suppress_positions or (b + 4) in suppress_positions:
            continue
        if b in block_feedback:
            add({'kind': 'M2_FEEDBACK_BLOCKED', 'base': b})
            continue
        pword = tuple(mat[b:b + 4])
        fword = tuple(mat[b + 4:b + 8])
        if not (_complete(pword) and _complete(fword)):
            continue
        if pword[0] != 0 or fword[0] != ACK_READY:
            continue
        if tuple(_map_of(pword)) != out_tuple:
            add({'kind': 'M2_FEEDBACK_MISMATCH', 'base': b,
                 'function_map': list(_map_of(pword)),
                 'public_outputs': list(out_tuple)})
            continue
        old_f1 = fword[1]
        new_f1 = (old_f1 + 1) % 3
        mat[b] = TOKEN_READY
        mat[b + 5] = new_f1
        feedback_count += 1
        add({'kind': 'M2_FEEDBACK',
             'identity': [1, b + 4, list(fword), 'M2_F'],
             'reads_public_outputs': [list(OUTPUT_CELLS), list(out_tuple)],
             'reads_producer_word': list(pword),
             'writes': [{'cell': b, 'value': TOKEN_READY},
                        {'cell': b + 5, 'value': new_f1}],
             'token_old': 0, 'token_new': TOKEN_READY})
    cost += PRODUCER_COST * len(active) + FEEDBACK_COST * feedback_count
    # Credit check is unconditional and identical regardless record flag.
    rem_credit = min(int(legacy_after.base.credit), int(state0.base.credit))
    if cost > rem_credit:
        raise ValueError('M2 credit insufficient')
    # Build final HistoryWorld with same tick/cursor from legacy successor.
    rows = [list(r) for r in legacy_after.base.rows]
    rows[1][st.M:st.BORN] = mat
    new_rows = tuple(tuple(r) for r in rows)
    if not st.legal(new_rows, legacy_after.base.tick):
        raise ValueError('M2 successor illegal')
    base = st.World(legacy_after.base.profile, new_rows, legacy_after.base.tick,
                    legacy_after.base.tape, legacy_after.base.cursor,
                    rem_credit - cost)
    # History retains pre-M2 legacy material rows as latent previous state.
    new_hw = st.HistoryWorld(base, legacy_after.base.rows)
    new_machine = M2World(new_hw, True)
    if record:
        return new_machine, events
    return new_machine, []


if __name__ == '__main__':
    m = make_fixture()
    print(json.dumps({'observe0': m.observe()}, indent=2))
