#!/usr/bin/env python3
"""M1 prototype candidate: Feedback-Function Composite Units (FFFM).

This is an independent versioned composition candidate that inherits the frozen
U1-R state domain/checkpoint classes (u1r.state.World/HistoryWorld) and keeps
the legacy U1-R entry untouched. It replaces the flat overlapping-word rewrite
composition with ordered composite units of two disjoint 4-cell blocks:
  P-block at offset b (producer word [token, a, b, c])
  F-block at offset b+4 (feedback consumer word [ack, signal0, signal1, signal2])
on canonical pair bases b=0,8,16,24,32,40 inside allocated material row u=1.

One candidate transition step is an ordered two-stage composite operation:
  Stage P (producer): if P is complete non-hole, p0 == 1 (ready token), F is
    complete non-hole and f0 == 1, compute the multi-target output map
      Y = ((p1+1)%3, (p2+2)%3, (p3+1)%3)
    and propose writes: output cells OUT=(80,81,82)=Y; P token 1->0;
    F signal cells f1..f3=Y. If active producers propose conflicting output
    values, all producer proposals are rejected fail-closed.
  Stage F (feedback consumer): reads the material actually written by the P
    stage in the same composite unit; if F word is (1,Y0,Y1,Y2), it is active,
    consumes the actual output signal, and writes feedback token p0: 0->1.
The producer output map is therefore regenerated only when feedback token is
written back; exact feedback blocking consumes P token and stops next-step
production, while single-key restoration of p0=1 resumes it. All writes are
ordinary ternary material cells; no side table/hidden selector.

Counterfactual controls:
  * suppress_positions: block every composite unit whose P or F block offset is
    in the set (all possible words at the original source positions).
  * block_feedback: omit Stage F for selected pair bases at this step.
No natural run, no Stage 9/10/admission claim; fixed legal prototype only.
"""
from __future__ import annotations
import hashlib, json, sys
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
U1R = ROOT / 'bases/U1-R/src'
if str(U1R) not in sys.path:
    sys.path.insert(0, str(U1R))
from u1r import state as st  # frozen state legality/checkpoint classes

PAIR_BASES = tuple(range(0, 48, 8))  # 0,8,16,24,32,40: disjoint 8-cell composite units
OUTPUT_CELLS = (80, 81, 82)
TOKEN_READY = 1
ACK_READY = 1
PRODUCER_COST = 4
FEEDBACK_COST = 2
CANDIDATE_ID = 'M1-FFFM-v1'


def canon(x):
    return json.dumps(x, sort_keys=True, separators=(',', ':'), ensure_ascii=False).encode()


def sha(x):
    return hashlib.sha256(x).hexdigest()


def _row(E=0, S=0, mat=None):
    vals = [E, S, 0, 0, 0, 0, 0, 0, 0]
    vals.extend([3] * 92 if mat is None else mat)
    vals.append(0)
    return tuple(vals)


def make_fixture(pair_bases=(0, 8), producer_word=(1, 0, 0, 0),
                 feedback_word=(1, 0, 0, 0), output_init=(0, 0, 0),
                 producer_words=None, feedback_words=None, tape_len=64, credit=None):
    """Create a strictly legal U1-R HistoryWorld used as fixed candidate fixture.

    Unit0 is an active owner S=2; unit1 is an allocated child S=1 carrying the
    candidate material layout; unit2 is free. All material outside pairs and
    output cells is HOLE. Candidate pair bases are explicit fixture parameters;
    producer/feedback words are ordinary material content.
    """
    pair_bases = tuple(pair_bases)
    if producer_words is None:
        producer_words = {b: tuple(producer_word) for b in pair_bases}
    if feedback_words is None:
        feedback_words = {b: tuple(feedback_word) for b in pair_bases}
    mat = [3] * 92
    for b in pair_bases:
        pw = tuple(int(x) for x in producer_words[b])
        fw = tuple(int(x) for x in feedback_words[b])
        if len(pw) != 4 or len(fw) != 4 or 3 in pw or 3 in fw:
            raise ValueError('words must be complete ternary 4-tuples')
        for i, v in enumerate(pw):
            mat[b + i] = v
        for i, v in enumerate(fw):
            mat[b + 4 + i] = v
    for j, v in enumerate(output_init):
        mat[OUTPUT_CELLS[j]] = int(v)
    e0 = e1 = 1
    h01 = st.handle(1, e1)
    h10 = st.handle(0, e0)
    row0 = list(st.free(e0))
    row0[st.S] = 2
    row0[st.CHILD] = h01
    row0[st.M:st.BORN] = [0] * 92
    row0[st.BORN] = 0
    row1 = _row(E=e1, S=1, mat=mat)
    row1 = list(row1)
    row1[st.PARENT] = h10
    row1[st.BORN] = 0
    row2 = list(st.free(0))
    rows = (tuple(row0), tuple(row1), tuple(row2))
    if not st.legal(rows, 0):
        raise ValueError('constructed fixture illegal')
    tape = (0,) * max(1, tape_len)
    base = st.World('unified', rows, 0, tape, 0, st.GRANT if credit is None else int(credit))
    hw = st.HistoryWorld(base, base.rows)
    return FFFMachine(hw)


def material_row(hw):
    return list(hw.base.rows[1][st.M:st.BORN])


def _complete(block):
    return len(block) == 4 and all(v in (0, 1, 2) for v in block)


def _map_of(word):
    _, p1, p2, p3 = word
    return ((p1 + 1) % 3, (p2 + 2) % 3, (p3 + 1) % 3)


@dataclass(frozen=True)
class FFFMachine:
    state: st.HistoryWorld

    @property
    def rows(self):
        return self.state.base.rows

    @property
    def tick(self):
        return self.state.base.tick

    @property
    def material(self):
        return tuple(self.state.base.rows[1][st.M:st.BORN])

    def observe(self):
        """Read-only observation; must not mutate or consume RNG/counters."""
        return {
            'candidate_id': CANDIDATE_ID,
            'tick': self.tick,
            'digest': self.state.digest(),
            'material_hash': sha(canon(self.material)),
            'outputs': [int(self.material[c]) for c in OUTPUT_CELLS],
            'producer_tokens': {str(b): int(self.material[b]) for b in PAIR_BASES},
            'feedback_tokens': {str(b + 4): int(self.material[b + 4]) for b in PAIR_BASES},
        }

    def checkpoint(self):
        return self.state.checkpoint()

    @classmethod
    def restore(cls, data):
        return cls(st.HistoryWorld.restore(data))

    def with_material_cell(self, offset, value):
        """Build a new legal machine with one material cell changed (for single-key controls)."""
        if type(offset) is not int or not 0 <= offset < 92 or value not in (0, 1, 2, 3):
            raise ValueError('invalid material cell')
        rows = [list(r) for r in self.rows]
        rows[1][st.M + offset] = int(value)
        new_rows = tuple(tuple(r) for r in rows)
        if not st.legal(new_rows, self.tick):
            raise ValueError('edited state illegal')
        base = st.World(self.state.base.profile, new_rows, self.tick,
                        self.state.base.tape, self.state.base.cursor, self.state.base.credit)
        return FFFMachine(st.HistoryWorld(base, new_rows))

    def step(self, suppress_positions=(), block_feedback=(), pair_bases=None, record=True):
        """One candidate composite-unit transition (ordered P then F within unit)."""
        suppress_positions = set(int(x) for x in suppress_positions)
        block_feedback = set(int(x) for x in block_feedback)
        bases = tuple(PAIR_BASES if pair_bases is None else pair_bases)
        base_w = self.state.base
        if base_w.cursor >= len(base_w.tape):
            raise EOFError('candidate tape exhausted')
        mat = material_row(self.state)
        original = list(mat)
        events = []
        # Stage P: gather producer proposals for complete eligible composite units.
        proposals = []
        for b in bases:
            if b in suppress_positions or (b + 4) in suppress_positions:
                continue
            pword = tuple(mat[b:b + 4])
            fword = tuple(mat[b + 4:b + 8])
            if not (_complete(pword) and _complete(fword)):
                continue
            if pword[0] != TOKEN_READY or fword[0] != ACK_READY:
                continue
            y = _map_of(pword)
            proposals.append({'base': b, 'pword': pword, 'fword': fword,
                              'y': y, 'identity': [1, b, list(pword), 'M1_P']})
        # Fail-closed output conflict: multiple active producers must agree on map.
        conflict = bool(proposals) and len({p['y'] for p in proposals}) > 1
        if conflict:
            events.append({'kind': 'M1_OUTPUT_CONFLICT_REJECT', 'proposals': [p['identity'] for p in proposals]})
        active_prop = [] if conflict else proposals
        # Apply producer writes in deterministic base order.
        for p in active_prop:
            b = p['base']; y = p['y']; pw = p['pword']; fw = p['fword']
            for j, cell in enumerate(OUTPUT_CELLS):
                mat[cell] = y[j]
            mat[b] = 0  # consume ready token
            mat[b + 5:b + 8] = list(y)  # signal written into feedback block cells
            if record:
                events.append({
                    'kind': 'M1_PRODUCE', 'step': self.tick + 1,
                    'identity': p['identity'], 'output_map': [list(OUTPUT_CELLS), list(y)],
                    'token_old': TOKEN_READY, 'token_new': 0,
                    'feedback_signal_cells': [b + 5, b + 6, b + 7],
                    'reads': {'producer_word': list(pw), 'feedback_word': list(fw)},
                    'writes': [{'cell': c, 'value': y[j]} for j, c in enumerate(OUTPUT_CELLS)] +
                              [{'cell': b, 'value': 0}] +
                              [{'cell': b + 5 + j, 'value': y[j]} for j in range(3)],
                })
        # Stage F: after P writes, feedback consumer reads actual material and acks.
        events_f = []
        for p in active_prop:
            b = p['base']; y = p['y']
            if b in block_feedback:
                if record:
                    events.append({'kind': 'M1_FEEDBACK_BLOCKED', 'base': b,
                                   'feedback_identity': [1, b + 4, list(mat[b + 4:b + 8]), 'M1_F'],
                                   'expected_map': list(y)})
                continue
            # read actual material after P stage
            p_after = tuple(mat[b:b + 4])
            f_after = tuple(mat[b + 4:b + 8])
            signal = tuple(f_after[1:4])
            if p_after[0] == 0 and f_after[0] == ACK_READY and signal == y:
                old = mat[b]
                mat[b] = TOKEN_READY
                events_f.append({
                    'kind': 'M1_FEEDBACK', 'step': self.tick + 1,
                    'identity': [1, b + 4, list(f_after), 'M1_F'],
                    'consumed_signal': list(signal),
                    'writes': [{'cell': b, 'value': TOKEN_READY}],
                    'token_old': old, 'token_new': TOKEN_READY,
                    'producer_identity': p['identity'],
                })
        if record:
            events.extend(events_f)
        cost = PRODUCER_COST * len(active_prop) + FEEDBACK_COST * len(events_f)
        if cost > base_w.credit:
            # fail closed: no material change, no events; advance with credit-consuming rejected no-op? keep state no write and return machine unchanged tick? Use explicit rejected marker without state mutation.
            if record:
                return self, [{'kind': 'M1_CREDIT_REJECT', 'requested_cost': cost,
                               'credit': base_w.credit, 'status': 'CREDIT_REJECT'}]
        rows = [list(r) for r in self.rows]
        # Only allocated row1 material changes; other fields/rows preserved.
        rows[1][st.M:st.BORN] = mat
        new_rows = tuple(tuple(r) for r in rows)
        if not st.legal(new_rows, self.tick + 1):
            raise ValueError('candidate successor illegal')
        new_base = st.World(base_w.profile, new_rows, self.tick + 1,
                            base_w.tape, base_w.cursor + 1, base_w.credit - cost)
        # Inherit U1-R latent history domain: H is previous pre-step material state.
        new_h = st.HistoryWorld(new_base, self.rows)
        new_machine = FFFMachine(new_h)
        return new_machine, events


def transition_with_events(machine, **kwargs):
    return machine.step(**kwargs)


if __name__ == '__main__':
    m = make_fixture()
    print(json.dumps({'observe': m.observe(), 'checkpoint_sha': sha(m.checkpoint())}, indent=2))
