"""Versioned U1-R base-combination candidate U1-R-CB-1 (not current u1r.step).

This candidate isolates one base-composition law question: what happens when
several eligible offered relations write different trit values to the same
material/field key in one transition?  Frozen U1-R rejects all conflicting
writes.  CB-1 retains the frozen state rows, physics, derive, activation,
resources, history update H'=X and observer projection, and changes only the
field-wise target composition:

  * one distinct write value stays that value (idempotent, same as frozen);
  * distinct values V on one target field compose as sum(V) mod 3 in Z3.

The composition is task-agnostic (no target, D, K, relation template, new
field or opcode is preloaded); it is grounded in the shared Z3/BR-W algebra
and uses existing material cells, so a composed value can be read by a later
material/program rule.  CB-1 is a candidate version, not a claim of natural
formation, old-F preservation, capability, or a replacement for U1-R.
Execution is forbidden before independent D admission and explicit user
authorization.  The frozen seven core files and current u1r.step are untouched.
"""
from dataclasses import dataclass
from collections import defaultdict
import hashlib
import json

from .state import (C, E, S, M, BORN, GRANT, HistoryWorld, World,
                    _unique_object, field_key, patch)
from .transition import prepare, FIXED_HISTORY_COST
from .relations import _exact_relation
from .observe import _relation_image

CANDIDATE_ID = "U1-R-CB-1"
LAW_NAME = "conflict-composition-z3-v1"
CANDIDATE_CHECKPOINT_SCHEMA = "U1-R-G1-CB1/v1"
CONFLICT_COMPOSE_COST = 4  # abstract per composed conflict field


@dataclass(frozen=True)
class CB1World:
    inner: HistoryWorld

    def __post_init__(self):
        if type(self.inner) is not HistoryWorld:
            raise ValueError("CB1World requires complete HistoryWorld")

    @property
    def base(self):
        return self.inner.base

    @property
    def history(self):
        return self.inner.history

    def image(self):
        return {"schema": CANDIDATE_CHECKPOINT_SCHEMA,
                "candidate_id": CANDIDATE_ID,
                "world": self.inner.image()}

    def digest(self):
        return hashlib.sha256(_canon(self.image())).hexdigest()

    def checkpoint(self):
        return checkpoint_cb1(self)


@dataclass(frozen=True)
class CB1Trace:
    token: int
    active: tuple
    occupied: tuple
    after_input: tuple
    releases: tuple
    gates: tuple
    pre_rel: tuple
    offered: tuple
    accepted: tuple
    conflict: tuple
    claimed_conflicts: tuple
    composed: tuple
    status: str
    cost: int
    base_cost: int
    compare_cost: int
    compose_cost: int
    delta: tuple
    support: tuple
    eligible: tuple


def law_spec():
    return {
        "candidate_id": CANDIDATE_ID,
        "law_name": LAW_NAME,
        "entry": "u1r.base_composition_v1.step_cb1",
        "legacy_entry": "u1r.step",
        "state_type": "u1r.base_composition_v1.CB1World wrapping u1r.state.HistoryWorld",
        "checkpoint_schema": CANDIDATE_CHECKPOINT_SCHEMA,
        "inherits": ["state", "physics", "relations.derive", "resources",
                     "transition.prepare", "observe projection"],
        "history_update": "H'=X (frozen U1-R; CLR-1 latent history not included)",
        "activation": "frozen reads intersect delta; writes nonempty",
        "unchanged_union": "single distinct value per target remains idempotent",
        "conflict_rule": "distinct target values V compose to sum(V) mod 3 in Z3; all eligible relations accepted unless Q illegal",
        "new_fields": [],
        "new_opcodes": [],
        "conflict_compose_cost": CONFLICT_COMPOSE_COST,
        "cost_identity": "base_cost + FIXED_HISTORY_COST + compare_cost + compose_cost",
        "checkpoint_state_rows_unchanged": True,
        "checkpoint_envelope_changed": True,
        "current_u1r_step_changed": False,
        "natural_run_authorized": False,
    }


def _canon(value):
    return json.dumps(value, separators=(",", ":"), sort_keys=True).encode()


def checkpoint_cb1(w):
    if type(w) is not CB1World:
        raise ValueError("complete CB1World required")
    payload = _canon(w.image())
    return (b'{"image":' + payload + b',"sha256":"' +
            hashlib.sha256(payload).hexdigest().encode() + b'"}')


def restore_cb1(data):
    try:
        if type(data) not in (bytes, str, bytearray):
            raise ValueError("checkpoint type")
        doc = json.loads(data, object_pairs_hook=_unique_object)
        if type(doc) is not dict or set(doc) != {"image", "sha256"}:
            raise ValueError("candidate checkpoint envelope")
        image = doc["image"]
        if type(image) is not dict or set(image) != {
                "schema", "candidate_id", "world"}:
            raise ValueError("candidate checkpoint image")
        if (image["schema"] != CANDIDATE_CHECKPOINT_SCHEMA or
                image["candidate_id"] != CANDIDATE_ID):
            raise ValueError("candidate checkpoint identity")
        if doc["sha256"] != hashlib.sha256(_canon(image)).hexdigest():
            raise ValueError("candidate checkpoint hash")
        wi = image["world"]
        if type(wi) is not dict or set(wi) != {
                "schema", "base", "history"} or wi["schema"] != "U1-R-G1/v1":
            raise ValueError("candidate world image")
        base = World._from_image(wi["base"])
        hist = wi["history"]
        if type(hist) is not list or any(type(r) is not list for r in hist):
            raise ValueError("candidate history rows")
        return CB1World(HistoryWorld(base, tuple(tuple(r) for r in hist)))
    except (TypeError, KeyError, ValueError, UnicodeError,
            RecursionError, json.JSONDecodeError) as exc:
        raise ValueError("invalid CB-1 checkpoint") from exc


def _delta_dict(h_rows, x_rows):
    return {(j, k): (h, x) for j in range(C)
            for k, (h, x) in enumerate(zip(h_rows[j], x_rows[j]))
            if h != x}


def _collect_values(rows, rels):
    """Validate relation reads/writes and collect distinct proposed values."""
    rels = tuple(sorted(rels, key=lambda r: (r.actor, r.address)))
    values = defaultdict(set)
    for r in rels:
        if not _exact_relation(r):
            raise ValueError("invalid relation")
        for k, v in r.reads:
            if not field_key(k) or type(v) is not int or rows[k[0]][k[1]] != v:
                raise ValueError("invalid or stale relation read")
        for k, v in r.writes:
            if not field_key(k) or type(v) is not int:
                raise ValueError("invalid relation write")
            values[k].add(v)
    return rels, values


def _compose_cb1(rows, rels, t):
    rels, values = _collect_values(rows, rels)
    union = {}
    composed = []
    for k, vs in values.items():
        if len(vs) == 1:
            val = next(iter(vs))
        else:
            val = sum(vs) % 3
            composed.append({"field": [k[0], k[1]],
                             "values": sorted(vs), "result": val})
        union[k] = val
    result = patch(rows, union)
    if not _legal(result, t):
        return rows, (), (), (), tuple(composed), "Q_REJECT"
    return result, rels, (), (), tuple(composed), "COMMIT"


def _legal(rows, t):
    from .state import legal
    return legal(rows, t)


def _evolve_cb1(w, reverse=False, record=True):
    if type(w) is not CB1World:
        raise ValueError("complete CB1World required")
    hw = w.inner
    b = hw.base
    t = b.tick
    X, token, active, occ, after_input, releases, gates, rels, base_cost = prepare(
        b, reverse)
    compare_cost = sum(1 + len(r.reads) for r in rels)
    delta = _delta_dict(hw.history, X)
    support = []
    eligible = []
    raw_total = base_cost + FIXED_HISTORY_COST + compare_cost
    composed = ()
    claimed = ()
    if raw_total > GRANT:
        cost = base_cost + FIXED_HISTORY_COST
        if cost > GRANT:
            raise ValueError("CB-1 envelope")
        rows = X
        accepted = ()
        conflict = ()
        status = "CREDIT_REJECT"
        compose_cost = 0
    else:
        for r in rels:
            reads = {k for k, _ in r.reads} | {(r.actor, E)}
            keys = reads.intersection(delta)
            decision = bool(r.writes and keys)
            if record:
                causes = tuple((key, *delta[key]) for key in sorted(keys))
                support.append((r.actor, r.address, causes, decision))
            if decision:
                eligible.append(r)
        _, values = _collect_values(X, eligible)
        nconf = sum(1 for vs in values.values() if len(vs) > 1)
        compose_cost = CONFLICT_COMPOSE_COST * nconf
        total = raw_total + compose_cost
        if total > GRANT:
            cost = base_cost + FIXED_HISTORY_COST
            rows = X
            accepted = ()
            conflict = ()
            status = "CREDIT_REJECT"
            composed = ()
            compose_cost = 0
        else:
            cost = total
            rows, accepted, conflict, claimed, composed, status = _compose_cb1(
                X, eligible, t)
    after_inner = HistoryWorld(b._successor(rows, GRANT - cost), X)
    after = CB1World(after_inner)
    if not record:
        return after
    changed = [((j, k), x, y)
               for j in range(C)
               for k, (x, y) in enumerate(zip(X[j], rows[j])) if x != y]
    fills = [(j, k, rows[j][M + k])
             for j in range(C)
             if X[j][S] == 1 and rows[j][E] == X[j][E] and rows[j][S] != 0
             for k in range(92)
             if X[j][M + k] == 3 and rows[j][M + k] != 3]
    trace = CB1Trace(
        token, active, occ, after_input, releases, gates, X, tuple(rels),
        tuple(accepted), tuple(conflict), tuple(claimed), tuple(composed),
        status, cost, base_cost, compare_cost, compose_cost,
        tuple((k, *v) for k, v in sorted(delta.items())),
        tuple(sorted(support)), tuple(eligible))
    event = {
        "candidate_id": CANDIDATE_ID, "law": LAW_NAME,
        "profile": b.profile, "tick": t, "token": token,
        "before": hw.digest(), "after": after.digest(),
        "cost": cost, "base_cost": base_cost,
        "history_fixed_cost": FIXED_HISTORY_COST,
        "compare_cost": compare_cost,
        "conflict_compose_cost": compose_cost,
        "active": active, "occupied": occ,
        "history": hw.history, "pre_rel": X, "delta": trace.delta,
        "input_changes": [
            (j, k, x, y) for j in range(C)
            for k, (x, y) in enumerate(zip(
                b.rows[j][M:M + 48], after_input[j][M:M + 48])) if x != y],
        "age_releases": list(releases),
        "gate": [list(e) for e in gates],
        "offered": [_relation_image(r) for r in sorted(
            rels, key=lambda r: (r.actor, r.address))],
        "activation": list(trace.support),
        "activated": [_relation_image(r) for r in sorted(
            eligible, key=lambda r: (r.actor, r.address))],
        "accepted": [_relation_image(r) for r in sorted(
            accepted, key=lambda r: (r.actor, r.address))],
        "conflict": list(conflict),
        "claimed_conflicts": [list(c) for c in claimed],
        "composed_conflicts": [dict(c) for c in composed],
        "status": status,
        "firstfill": fills, "relation_changes": changed,
        "allocation": [j for j in range(C)
                       if X[j][S] == 0 and rows[j][S] == 1],
        "seal": [j for j in range(C)
                 if X[j][S] == 1 and rows[j][S] == 2 and
                 rows[j][E] == X[j][E]],
        "released": [j for j in range(C)
                     if X[j][S] != 0 and rows[j][S] == 0],
        "image": after.image(),
    }
    return after, event


def step_cb1(w, reverse=False):
    """Candidate transition + read-only observation; requires CB1World."""
    return _evolve_cb1(w, reverse, record=True)


def advance_cb1(w, reverse=False):
    """Candidate transition without constructing observation dictionary."""
    return _evolve_cb1(w, reverse, record=False)
