#!/usr/bin/env python3
"""G1 concrete cross-structure composition candidate.

New structure: three subject capsules, each a split (control9, material92,
tail1) cell array, plus history capsule array, external tape/cursor/credit and
an explicit scheduler priority permutation priority[0..2].  The law executes
the frozen transition on the priority-decoded legacy ordering and re-encodes
results into capsules; priority is part of complete state, never implicit.
For identity priority the law is exact E1 projection to frozen successor.
For nonidentity priority with mapping R_priority (graph of encode_priority),
the law is an exact closed dynamic simulation under subject/capsule renaming
and explicit scheduling reparameterization; observation/action output is the
mapped frozen observation.

This is a concrete capability-preserving structural/scheduling re-expression,
NOT a new organization/generation mechanism and not a natural trajectory.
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

CANDIDATE_ID = 'G1-CSCS-v1'
LAW_ID = 'G1-CAPSULE-PRIORITY-CLOSED-SIMULATION-v1'
CORE_PINS = list(getattr(u1r, '_LOADED_CORE_PINS', ()))
CANDIDATE_SHA = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
STRUCTURE = {
    'capsules': 3,
    'row_layout': ['control9', 'material92', 'tail1'],
    'scheduler_priority_in_state': True,
    'mapping_scope': 'per-priority encode graph R_priority; identity=E1 exact',
}


def canon(x):
    return json.dumps(x, sort_keys=True, separators=(',', ':'), ensure_ascii=False).encode()


def sha(x):
    if isinstance(x, str):
        x = x.encode()
    return hashlib.sha256(x).hexdigest()


def split_row(row):
    return (tuple(int(x) for x in row[:9]),
            tuple(int(x) for x in row[9:101]),
            (int(row[101]),))


def join_row(capsule):
    ctrl, mat, tail = capsule
    if len(ctrl) != 9 or len(mat) != 92 or len(tail) != 1:
        raise ValueError('capsule layout mismatch')
    return tuple(ctrl) + tuple(mat) + tuple(tail)


def _remap_handles(row, slot_map):
    vals = list(row)
    for field in (st.PARENT, st.CHILD):
        h = vals[field]
        if h:
            if type(h) is not int or h & 1 == 0:
                raise ValueError('bad handle in state')
            old_slot = (h >> 1) & 255
            if old_slot not in slot_map:
                raise ValueError('handle slot outside map')
            vals[field] = st.handle(slot_map[old_slot], h >> 9)
    return tuple(vals)


def _validate_priority(priority):
    if (type(priority) is not tuple or len(priority) != 3
            or sorted(priority) != [0, 1, 2]
            or any(type(x) is not int for x in priority)):
        raise ValueError('priority permutation required')


def encode_old(hw, priority=(0, 1, 2)):
    """Map legacy HistoryWorld state to G1 capsule structure with priority.
    Old logical slot i is stored in capsule label priority[i]; handles are
    renamed old j -> priority[j]."""
    if type(hw) is not st.HistoryWorld:
        raise ValueError('HistoryWorld required')
    priority = tuple(priority)
    _validate_priority(priority)
    old_to_new = {i: priority[i] for i in range(3)}
    new_to_old = {priority[i]: i for i in range(3)}
    rows_new = [None] * 3
    hist_new = [None] * 3
    for i in range(3):
        new_label = priority[i]
        rows_new[new_label] = split_row(_remap_handles(hw.base.rows[i], old_to_new))
        hist_new[new_label] = split_row(_remap_handles(hw.history[i], old_to_new))
    b = hw.base
    return G1World(tuple(rows_new), tuple(hist_new), b.profile, b.tick,
                   tuple(b.tape), b.cursor, b.credit, priority), new_to_old


@dataclass(frozen=True)
class G1World:
    capsules: tuple
    history_capsules: tuple
    profile: str
    tick: int
    tape: tuple
    cursor: int
    credit: int
    priority: tuple

    def __post_init__(self):
        _validate_priority(self.priority)
        if type(self.capsules) is not tuple or len(self.capsules) != 3:
            raise ValueError('three capsules required')
        if type(self.history_capsules) is not tuple or len(self.history_capsules) != 3:
            raise ValueError('three history capsules required')
        # Validate via frozen legal state reconstruction.
        self.to_legacy()

    def to_legacy(self):
        priority = tuple(self.priority)
        new_to_old = {priority[i]: i for i in range(3)}
        rows_old = [None] * 3
        hist_old = [None] * 3
        for old_i in range(3):
            new_label = priority[old_i]
            rows_old[old_i] = _remap_handles(join_row(self.capsules[new_label]),
                                             new_to_old)
            hist_old[old_i] = _remap_handles(join_row(self.history_capsules[new_label]),
                                             new_to_old)
        base = st.World(self.profile, tuple(rows_old), self.tick, tuple(self.tape),
                        self.cursor, self.credit)
        return st.HistoryWorld(base, tuple(hist_old))

    def checkpoint(self):
        doc = {
            'candidate_id': CANDIDATE_ID, 'law': LAW_ID, 'structure': STRUCTURE,
            'candidate_source_sha256': CANDIDATE_SHA,
            'core_pins': [list(x) for x in CORE_PINS],
            'profile': self.profile, 'tick': self.tick, 'tape': list(self.tape),
            'cursor': self.cursor, 'credit': self.credit,
            'priority': list(self.priority),
            'capsules': [[list(c[0]), list(c[1]), list(c[2])] for c in self.capsules],
            'history_capsules': [[list(c[0]), list(c[1]), list(c[2])]
                                 for c in self.history_capsules],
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
        required = {'candidate_id', 'law', 'structure', 'candidate_source_sha256',
                    'core_pins', 'profile', 'tick', 'tape', 'cursor', 'credit',
                    'priority', 'capsules', 'history_capsules'}
        if set(doc) != required:
            raise ValueError('checkpoint schema')
        if doc['candidate_id'] != CANDIDATE_ID or doc['law'] != LAW_ID:
            raise ValueError('candidate identity')
        if doc['structure'] != STRUCTURE or doc['candidate_source_sha256'] != CANDIDATE_SHA:
            raise ValueError('structure/source identity')
        if doc['core_pins'] != [list(x) for x in CORE_PINS]:
            raise ValueError('frozen pins mismatch')
        def dec_caps(cs):
            if type(cs) is not list or len(cs) != 3:
                raise ValueError('capsule count')
            out = []
            for c in cs:
                if type(c) is not list or len(c) != 3 or any(type(x) is not list for x in c):
                    raise ValueError('capsule format')
                out.append((tuple(int(x) for x in c[0]),
                            tuple(int(x) for x in c[1]),
                            tuple(int(x) for x in c[2])))
            return tuple(out)
        return cls(dec_caps(doc['capsules']), dec_caps(doc['history_capsules']),
                   str(doc['profile']), int(doc['tick']),
                   tuple(int(x) for x in doc['tape']), int(doc['cursor']),
                   int(doc['credit']), tuple(int(x) for x in doc['priority']))

    def step(self, record=True):
        """Closed simulation transition: decode legacy ordering, execute frozen
        transition once (no extra natural/system run; fixed archived/legal test
        state), re-encode with the same priority. Observation is mapped frozen
        observation (same old actor/address indices after decode)."""
        legacy = self.to_legacy()
        if record:
            after, obs = u1r.step(legacy)
        else:
            after = u1r.advance_state(legacy)
            obs = None
        new_state, _ = encode_old(after, self.priority)
        return new_state, obs

    def with_priority(self, new_priority):
        """Explicit scheduling reparameterization while preserving old state."""
        legacy = self.to_legacy()
        return encode_old(legacy, tuple(new_priority))[0]


def make_from_legacy(hw, priority=(0, 1, 2)):
    return encode_old(hw, priority)[0]


def closed_relation_check(old_state_loader, hws, priority):
    """Check R_priority graph closure for a sequence of legacy states/actions:
    decode(step(encode(s))) == frozen_step(s) for all steps, and observation
    equality. Returns per-step records. Does not create new natural run."""
    records = []
    for i, hw in enumerate(hws):
        g = encode_old(hw, priority)[0]
        assert g.to_legacy().digest() == hw.digest()
        legacy_after, obs_old = u1r.step(hw)
        g_after, obs_new = g.step(True)
        assert g_after.to_legacy().digest() == legacy_after.digest()
        assert canon(obs_new) == canon(obs_old)
        # record=False closure and checkpoint closure
        g_after_f, obs_f = g.step(False)
        assert obs_f is None and g_after_f.to_legacy().digest() == legacy_after.digest()
        assert G1World.restore(g_after.checkpoint()).to_legacy().digest() == legacy_after.digest()
        records.append({'digest_before': hw.digest(), 'digest_after': legacy_after.digest(),
                        'priority': list(priority)})
    return records


if __name__ == '__main__':
    print(CANDIDATE_ID, CANDIDATE_SHA)
