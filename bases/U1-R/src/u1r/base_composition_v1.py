"""Versioned U1-R base-combination candidate U1-R-CB-1 v2 (not current step).

Only finite ternary material cells (fields M..BORN-1, 92 cells) can undergo
same-target distinct-value composition; non-material fields (controls, registers,
epoch/status/ownership/time) preserve the frozen conflict-rejection law and any
relation touching a conflicting non-material key is rejected entirely.

For a material target field with distinct proposed values V:
  |V|==1 -> that value (idempotent, unchanged);
  |V|>1  -> sum(V) mod 3 in Z3.
The operation is commutative/idempotent on distinct values but NOT associative;
no arbitrary regrouping/recursion is claimed.  Composition is a one-step set
function over same-snapshot proposals.  Raw relation proposals, participating
relations, attempted composed values, committed composed values, committed
writes and per-relation raw-write realization are reported separately.

Frozen state rows, physics, derive, reads∩delta activation, H'=X history,
GRANT abstraction and observer projection remain unchanged.  No new state fields,
opcodes, target-specific D/K or templates are introduced.  Execution requires
independent D admission and explicit user authorization.
"""
from dataclasses import dataclass
from collections import defaultdict, Counter
import hashlib
import json

from .state import (C, E, S, M, BORN, GRANT, HistoryWorld, World,
                    _unique_object, field_key, patch, legal)
from .transition import prepare, FIXED_HISTORY_COST
from .relations import _exact_relation
from .observe import _relation_image

CANDIDATE_ID = "U1-R-CB-1"
LAW_NAME = "conflict-composition-z3-material-only-v4"
CANDIDATE_CHECKPOINT_SCHEMA = "U1-R-G1-CB1/v4"
COMPOSE_FIELD_COST = 4
COMPOSE_VALUE_COST = 2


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
    attempted_participating: tuple
    committed_participating: tuple
    conflict: tuple
    nonmaterial_conflict: tuple
    nonternary_material_conflict: tuple
    rejected_noncomposable_conflict: tuple
    composed_attempted: tuple
    composed_committed: tuple
    committed_writes: tuple
    raw_write_realization: tuple
    necessary_contributors: tuple
    status: str
    requested_cost: int
    charged_cost: int
    base_cost: int
    compare_cost: int
    composition_cost_requested: int
    composition_cost_charged: int
    compare_cost_charged: bool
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
        "history_update": "H'=X (frozen U1-R; CLR-1 latent history excluded)",
        "material_domain": {"fields": [M, BORN - 1], "count": BORN - M,
                            "meaning": "92 ternary material cells only"},
        "nonmaterial_domain": ("fields 0..8,101 preserve frozen conflict rejection; "
                               "a relation writing a conflicting non-material key is rejected entirely"),
        "hole_domain": ("HOLE=3 is absence, not a Z3 value; any material conflict set containing a value outside {0,1,2} "
                        "is non-composable and all relations writing that key are rejected entirely; singleton HOLE writes keep frozen behavior"),
        "history_information_boundary": ("set-based/idempotent composition loses raw multiplicity and order; "
                                          "single committed value cannot recover repeated composition history; no accumulation claim"),
        "composition": ("distinct material-value set V: |V|=1 idempotent value; "
                        "|V|>1 sum(V) mod 3 in Z3"),
        "algebra_boundary": ("commutative/idempotent on distinct values, NOT associative; "
                             "no regrouping/recursive accumulation claim"),
        "semantics_split": ["eligible relations", "attempted participating relations",
                            "committed participating relations", "raw proposed writes",
                            "composed attempts", "committed composed values",
                            "committed writes", "per-relation raw realization",
                            "necessary contributors per conflict field"],
        "new_fields": [],
        "new_opcodes": [],
        "cost_rule": "composition_cost = sum(4 + 2*len(V) for each composed material conflict field)",
        "cost_boundary": ("abstract work envelope; requested/charged/compare/composition and "
                          "attempted vs committed are reported separately; not D04 proof"),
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
        raise ValueError("invalid CB1 checkpoint") from exc


def _is_material(k):
    return field_key(k) and k[1] >= M and k[1] < BORN


def _delta_dict(h_rows, x_rows):
    return {(j, k): (h, x) for j in range(C)
            for k, (h, x) in enumerate(zip(h_rows[j], x_rows[j]))
            if h != x}


def _collect_values(rows, rels):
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


def _prepare_composition(rows, rels):
    """Separate non-material/non-ternary conflicts from Z3 material composition."""
    rels, values = _collect_values(rows, rels)
    nonmat_conflict = tuple(sorted(
        k for k, vs in values.items()
        if len(vs) > 1 and not _is_material(k)))
    nonternary_conflict = tuple(sorted(
        k for k, vs in values.items()
        if len(vs) > 1 and _is_material(k)
        and any(type(v) is not int or v not in (0, 1, 2) for v in vs)))
    blocked_keys = set(nonmat_conflict) | set(nonternary_conflict)
    rejected = tuple(r for r in rels
                     if any(k in blocked_keys for k, _ in r.writes))
    rejected_ids = {(r.actor, r.address) for r in rejected}
    participating = tuple(r for r in rels
                           if (r.actor, r.address) not in rejected_ids)
    _, pvalues = _collect_values(rows, participating)
    material_conflicts = sorted(
        k for k, vs in pvalues.items()
        if len(vs) > 1 and _is_material(k) and
        all(type(v) is int and v in (0, 1, 2) for v in vs))
    composition_cost = sum(COMPOSE_FIELD_COST + COMPOSE_VALUE_COST * len(pvalues[k])
                           for k in material_conflicts)
    return (rels, nonmat_conflict, nonternary_conflict, rejected, participating,
            pvalues, material_conflicts, composition_cost)


def _compose_cb1(rows, participating, pvalues, material_conflicts, t):
    union = {}
    composed = []
    for k, vs in pvalues.items():
        if len(vs) == 1:
            val = next(iter(vs))
        else:
            val = sum(vs) % 3
            composed.append({"field": [k[0], k[1]],
                             "values": sorted(vs), "result": val})
        union[k] = val
    resulting = patch(rows, union)
    if not legal(resulting, t):
        return (rows, participating, (), tuple(composed), (), (), (), (),
                "Q_REJECT")
    # Raw-write realization and necessary contributors for material conflicts.
    value_counts = {k: Counter()
                    for k in material_conflicts}
    for r in participating:
        for k, v in r.writes:
            if k in value_counts:
                value_counts[k][v] += 1
    necessary = []
    for r in participating:
        for k, v in r.writes:
            if k in value_counts:
                necessary.append({
                    "field": [k[0], k[1]],
                    "actor": r.actor, "address": r.address,
                    "raw_value": v,
                    "necessary": bool(value_counts[k][v] == 1 and v != 0),
                })
    realization = []
    for r in participating:
        fields = []
        for k, v in r.writes:
            committed = union[k]
            fields.append({"field": [k[0], k[1]], "raw": v,
                           "committed": committed, "realized": v == committed})
        realization.append({"actor": r.actor, "address": r.address,
                            "writes": fields})
    committed_writes = tuple((k, union[k]) for k in sorted(union))
    return (resulting, participating, participating, tuple(composed),
            tuple(composed), committed_writes, tuple(realization),
            tuple(necessary), "COMMIT")


def _evolve_cb1(w, reverse=False, record=True):
    if type(w) is not CB1World:
        raise ValueError("complete CB1World required")
    hw = w.inner
    b = hw.base
    t = b.tick
    X, token, active, occ, after_input, releases, gates, rels, base_cost = prepare(
        b, reverse)
    offered_all = tuple(rels)
    compare_cost = sum(1 + len(r.reads) for r in rels)
    delta = _delta_dict(hw.history, X)
    support = []
    eligible = []
    raw_total = base_cost + FIXED_HISTORY_COST + compare_cost
    composed_attempted = ()
    composed_committed = ()
    committed_writes = ()
    realization = ()
    necessary = ()
    nonmat_conflict = ()
    nonternary_conflict = ()
    rejected = ()
    attempted_participating = ()
    committed_participating = ()
    composition_cost = 0
    if raw_total > GRANT:
        requested_cost = raw_total
        charged_cost = base_cost + FIXED_HISTORY_COST
        if charged_cost > GRANT:
            raise ValueError("CB-1 envelope")
        rows = X
        conflict = ()
        attempted_participating = ()
        committed_participating = ()
        status = "CREDIT_REJECT"
        compare_cost_charged = False
        composition_cost_charged = 0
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
        (rels, nonmat_conflict, nonternary_conflict, rejected, participating,
         pvalues, material_conflicts, composition_cost) = _prepare_composition(
            X, eligible)
        conflict = tuple(sorted(set(nonmat_conflict) | set(nonternary_conflict)))
        requested_cost = raw_total + composition_cost
        if requested_cost > GRANT:
            charged_cost = base_cost + FIXED_HISTORY_COST
            rows = X
            status = "CREDIT_REJECT"
            compare_cost_charged = False
            composition_cost_charged = 0
            attempted_participating = tuple(participating)
            committed_participating = ()
        else:
            charged_cost = requested_cost
            compare_cost_charged = True
            composition_cost_charged = composition_cost
            (rows, attempted_participating, committed_participating,
             composed_attempted, composed_committed, committed_writes,
             realization, necessary, status) = _compose_cb1(
                X, participating, pvalues, material_conflicts, t)
    after_inner = HistoryWorld(b._successor(rows, GRANT - charged_cost), X)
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
        token, active, occ, after_input, releases, gates, X, offered_all,
        tuple(attempted_participating), tuple(committed_participating),
        tuple(conflict), tuple(nonmat_conflict), tuple(nonternary_conflict),
        tuple(rejected), tuple(composed_attempted), tuple(composed_committed),
        tuple(committed_writes), tuple(realization), tuple(necessary),
        status, requested_cost, charged_cost, base_cost, compare_cost,
        composition_cost, composition_cost_charged, compare_cost_charged,
        tuple((k, *v) for k, v in sorted(delta.items())),
        tuple(sorted(support)), tuple(eligible))
    event = {
        "candidate_id": CANDIDATE_ID, "law": LAW_NAME,
        "profile": b.profile, "tick": t, "token": token,
        "before": w.digest(), "after": after.digest(),
        "before_inner": hw.digest(),
        "requested_cost": requested_cost, "charged_cost": charged_cost,
        "cost": charged_cost, "base_cost": base_cost,
        "history_fixed_cost": FIXED_HISTORY_COST,
        "compare_cost": compare_cost,
        "compare_cost_charged": compare_cost_charged,
        "composition_cost_requested": composition_cost,
        "composition_cost_charged": composition_cost_charged,
        "uncharged_requested_cost": requested_cost - charged_cost,
        "cost_components_requested": {
            "base_cost": base_cost, "history_fixed_cost": FIXED_HISTORY_COST,
            "compare_cost": compare_cost,
            "composition_cost": composition_cost},
        "cost_components_charged": {
            "base_cost": base_cost, "history_fixed_cost": FIXED_HISTORY_COST,
            "compare_cost": compare_cost if compare_cost_charged else 0,
            "composition_cost": composition_cost_charged},
        "active": active, "occupied": occ,
        "history": hw.history, "pre_rel": X, "delta": trace.delta,
        "input_changes": [
            (j, k, x, y) for j in range(C)
            for k, (x, y) in enumerate(zip(
                b.rows[j][M:M + 48], after_input[j][M:M + 48])) if x != y],
        "age_releases": list(releases),
        "gate": [list(e) for e in gates],
        "offered": [_relation_image(r) for r in sorted(
            offered_all, key=lambda r: (r.actor, r.address))],
        "activation": list(trace.support),
        "activated": [_relation_image(r) for r in sorted(
            eligible, key=lambda r: (r.actor, r.address))],
        "attempted_participating": [_relation_image(r) for r in sorted(
            attempted_participating, key=lambda r: (r.actor, r.address))],
        "committed_participating": [
            _relation_image(r) for r in sorted(
                committed_participating,
                key=lambda r: (r.actor, r.address))],
        "rejected_noncomposable_conflict": [
            {"actor": r.actor, "address": r.address} for r in rejected],
        "nonmaterial_conflict": list(nonmat_conflict),
        "nonternary_material_conflict": list(nonternary_conflict),
        "conflict": list(conflict),
        "composed_conflicts_attempted": [dict(x) for x in composed_attempted],
        "composed_conflicts_committed": [dict(x) for x in composed_committed],
        "committed_writes": [
            {"field": [k[0], k[1]], "value": v} for k, v in committed_writes],
        "raw_write_realization": [dict(x) for x in realization],
        "necessary_contributors": [dict(x) for x in necessary],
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
