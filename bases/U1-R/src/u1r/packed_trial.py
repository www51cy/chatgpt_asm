"""Private versioned U1-R unified candidate: shared ALLOC actions + fixed 64-bit table.

Trial-only integration inside the single u1r package.  It does not change
public u1r.step, state layout, GRANT, frozen bases or old evidence.  Normal and
formation-trial evolution use the same physical preparation, history-diff
activation, cost envelope and atomic legal/Q guard; dependency-audit and
consumed-trial paths delegate unchanged to the existing transition.
"""
from array import array
from collections import Counter

from .relations import Rel, derive
from .resources import arithmetic_usage, work_cost
from .state import C, E, M, S, GRANT, field_key, legal
from . import transition as _tr

# Canonical U1-R row field widths (9 control + 92 material + born_tick).
WIDTH = (32, 2, 7, 7, 2, 2, 41, 41, 1) + (2,) * 92 + (64,)
N_FIELDS = C * len(WIDTH)
VALUE_BITS = C * sum(WIDTH)
TAG_BITS = C * 2 * len(WIDTH)
BITS = VALUE_BITS + TAG_BITS
WORDS = (BITS + 63) // 64
WORDS_BITS = WORDS * 64
MASK = (1 << 64) - 1
EMPTY, SINGLE, CONFLICT, ACCEPTED = range(4)


class Table:
    """28 fixed 64-bit words: two-bit tags then canonical field values."""

    def __init__(self):
        self.words = array('Q', [0]) * WORDS
        assert self.words.itemsize == 8
        self.count = Counter({'word_clear_stores': WORDS})

    def load(self, i):
        assert 0 <= i < WORDS
        self.count['word_loads'] += 1
        return self.words[i]

    def store(self, i, v):
        assert 0 <= i < WORDS and 0 <= v <= MASK
        self.count['word_stores'] += 1
        self.words[i] = v

    @staticmethod
    def mask(n):
        assert 1 <= n <= 64
        return MASK >> (64 - n)

    def get(self, p, n):
        assert 0 <= p and 1 <= n <= 64 and p + n <= BITS
        i, d = divmod(p, 64)
        a = min(n, 64 - d)
        self.count['field_loads'] += 1
        v = (self.load(i) >> d) & self.mask(a)
        if a < n:
            self.count['cross_word_field_loads'] += 1
            v |= (self.load(i + 1) & self.mask(n - a)) << a
        assert 0 <= v <= MASK
        return v

    def put(self, p, n, v):
        assert 0 <= p and 1 <= n <= 64 and p + n <= BITS
        assert type(v) is int and 0 <= v <= self.mask(n)
        i, d = divmod(p, 64)
        a = min(n, 64 - d)
        self.count['field_stores'] += 1
        m = self.mask(a)
        self.store(i, (self.load(i) & (MASK ^ (m << d))) | ((v & m) << d))
        if a < n:
            self.count['cross_word_field_stores'] += 1
            m = self.mask(n - a)
            self.store(i + 1, (self.load(i + 1) & (MASK ^ m)) | ((v >> a) & m))

    def tag(self, k):
        j, f = k
        return self.get(2 * (j * len(WIDTH) + f), 2)

    def mark(self, k, v):
        j, f = k
        self.put(2 * (j * len(WIDTH) + f), 2, v)

    def value(self, k):
        j, f = k
        return self.get(TAG_BITS + j * sum(WIDTH) + sum(WIDTH[:f]), WIDTH[f])

    def write(self, k, v):
        j, f = k
        self.put(TAG_BITS + j * sum(WIDTH) + sum(WIDTH[:f]), WIDTH[f], v)

    def finish(self):
        assert len(self.words) == WORDS and all(0 <= x <= MASK for x in self.words)
        assert self.words[-1] >> (BITS % 64) == 0
        self.count['word_cleanup_stores'] = WORDS
        for i in range(WORDS):
            self.words[i] = 0
        assert not any(self.words)


def _bump(stats, prefix, counts):
    if stats is not None:
        for k, v in counts.items():
            key = prefix + k
            stats[key] = stats.get(key, 0) + v


def shared_prepare(w, reverse=False, *, dependencies=None, stats=None):
    """Prepare with immutable per-actor ALLOC write actions reused across windows."""
    if dependencies is not None:
        return _tr.prepare(w, reverse, dependencies=dependencies)
    rows, token, active, occ, after_input, releases, gates = _tr.physical(w)
    windows = range(48 if w.profile == 'compat' else 0, 92, 4)
    c = Counter()
    rels = []
    for j in active:
        template = None
        for k in windows:
            word = tuple(rows[j][M + k:M + k + 4])
            is_alloc = (rows[j][S] == 2 and word[:2] == (0, 0)
                        and all(v in (0, 1, 2) for v in word))
            if is_alloc and template is not None:
                common, writes = template
                reads = tuple(sorted(common + tuple(
                    ((j, M + k + i), v) for i, v in enumerate(word))))
                r = Rel(j, k, word, 'ALLOC', reads, writes)
                c['alloc_reused'] += 1
            else:
                r = derive(rows, j, k, w.tick, occ, active)
                c['derive_calls'] += 1
                if is_alloc:
                    assert r is not None and r.kind == 'ALLOC'
                    common = tuple((key, v) for key, v in r.reads
                                   if not (key[0] == j and M + k <= key[1] < M + k + 4))
                    template = (common, r.writes)
                    c['alloc_templates'] += 1
            if r is not None:
                rels.append(r)
    if reverse:
        rels.reverse()
    c['offers'] = len(rels)
    c['logical_writes'] = sum(len(r.writes) for r in rels)
    _bump(stats, 'prepare_', c)
    cost = work_cost(active, occ, token, windows)
    arithmetic_usage(active, token, releases)
    return (rows, token, active, occ, after_input, releases, gates,
            tuple(rels), cost)


def shared_compose(rows, rels, t, *, permit=None, stats=None):
    """Compose using fixed word table; all relation identity/reads/permit kept."""
    rels = tuple(sorted(rels, key=lambda r: (r.actor, r.address)))
    table = Table()
    c = table.count
    seen = [None] * C
    for r in rels:
        for k, v in r.reads:
            if not field_key(k) or type(v) is not int or rows[k[0]][k[1]] != v:
                raise ValueError('invalid or stale relation read')
            c['request_read_checks'] += 1
        c['logical_requests'] += len(r.writes)
        if r.kind == 'ALLOC' and seen[r.actor] is r.writes:
            c['aggregate_reused'] += 1
            continue
        if r.kind == 'ALLOC':
            seen[r.actor] = r.writes
        for k, v in r.writes:
            if not field_key(k) or type(v) is not int:
                raise ValueError('invalid relation write')
            if not 0 <= v <= table.mask(WIDTH[k[1]]):
                raise ValueError('outside derived-write domain')
            c['requests'] += 1
            tag = table.tag(k)
            if tag == EMPTY:
                table.write(k, v)
                table.mark(k, SINGLE)
            elif tag == SINGLE and table.value(k) != v:
                table.mark(k, CONFLICT)
                table.write(k, 0)
    seen = [None] * C
    bad = [False] * C
    marked = [False] * C
    accepted = []
    for r in rels:
        shared = r.kind == 'ALLOC' and seen[r.actor] is r.writes
        if shared:
            conflict = bad[r.actor]
            c['conflict_reused'] += 1
        else:
            conflict = any(table.tag(k) == CONFLICT for k, v in r.writes)
            if r.kind == 'ALLOC':
                seen[r.actor] = r.writes
                bad[r.actor] = conflict
                marked[r.actor] = False
        if conflict:
            continue
        if permit is not None and not permit(r):
            continue
        accepted.append(r)
        c['logical_accepted_requests'] += len(r.writes)
        if shared and marked[r.actor]:
            c['mark_reused'] += 1
            continue
        for k, v in r.writes:
            if table.tag(k) == SINGLE:
                table.mark(k, ACCEPTED)
            c['accepted_requests'] += 1
        if r.kind == 'ALLOC':
            marked[r.actor] = True
    out = []
    conflict = []
    for j in range(C):
        row = []
        for f in range(len(WIDTH)):
            k = (j, f)
            tag = table.tag(k)
            if tag == CONFLICT:
                conflict.append(k)
            row.append(table.value(k) if tag == ACCEPTED else rows[j][f])
        out.append(tuple(row))
    result = tuple(out)
    table.finish()
    c['relations'] = len(rels)
    c['conflict_fields'] = len(conflict)
    _bump(stats, 'compose_', c)
    if not legal(result, t):
        return rows, (), tuple(conflict), 'Q_REJECT'
    return result, tuple(accepted), tuple(conflict), 'COMMIT'


def evolve_history(w, reverse=False, *, record=True, dependencies=None,
                   consumed_trial=False, formation_trial=False, stats=None):
    """Private same-kernel evolution using shared_prepare and shared_compose."""
    if consumed_trial or dependencies is not None:
        return _tr.evolve_history(w, reverse, record=record, dependencies=dependencies,
                                  consumed_trial=consumed_trial,
                                  formation_trial=formation_trial)
    b = w.base
    t = b.tick
    (X, token, active, occ, after_input, releases, gates,
     rels, base_cost) = shared_prepare(b, reverse, stats=stats)
    compare_cost = sum(1 + len(r.reads) for r in rels)
    if formation_trial:
        compare_cost += _tr.FORMATION_PER_OFFER * len(rels)
    delta = {(j, k): (h, x) for j in range(C)
             for k, (h, x) in enumerate(zip(w.history[j], X[j])) if h != x}
    support = []
    eligible = []
    if base_cost + _tr.FIXED_HISTORY_COST + compare_cost > GRANT:
        cost = base_cost + _tr.FIXED_HISTORY_COST
        if cost > GRANT:
            raise ValueError('G1 history envelope')
        rows = X
        accepted = ()
        conflict = ()
        status = 'CREDIT_REJECT'
    else:
        cost = base_cost + _tr.FIXED_HISTORY_COST + compare_cost
        for r in rels:
            reads = {k for k, _ in r.reads} | {(r.actor, E)}
            keys = reads.intersection(delta)
            decision = bool(r.writes and keys)
            if record:
                causes = tuple((key, *delta[key]) for key in sorted(keys))
                support.append((r.actor, r.address, causes, decision))
            if decision:
                eligible.append(r)
        permit = None
        if formation_trial:
            permit = lambda r: _tr._formation_permit(w, X, after_input, gates, r)
        rows, accepted, conflict, status = shared_compose(
            X, eligible, t, permit=permit, stats=stats)
    after = type(w)(b._successor(rows, GRANT - cost), X)
    if not record:
        return (after,)
    trace = _tr.Trace(token, active, occ, after_input, tuple(releases), tuple(gates),
                      X, tuple(rels), accepted, conflict, status, cost)
    return (after, trace, base_cost, compare_cost, delta,
            tuple(support), tuple(eligible))
