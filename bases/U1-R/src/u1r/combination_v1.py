"""Versioned U1-R base-combination candidate U1R-CLR-1 (not current u1r.step).

Candidate law: Consumable Latent Relation (CLR-1) combination history.
It inherits the complete frozen state/physics/relations/resources/observer
foundation and changes only how the existing HistoryWorld.history baseline is
interpreted and updated between transitions:

  * offered relations, activation (reads/write support), conflict/union
    composition, Q legality and all state/physics/checkpoint schemas are the
    frozen U1-R laws;
  * a material-cell difference from the current history baseline remains
    latent across ticks until an accepted relation reads/consumes that key;
  * accepted relations consume the delta keys they read; their own writes
    become fresh delta keys on the next tick through the normal
    history-before-composition update;
  * control/time fields and slots whose status or epoch changes reset to the
    current pre-composition snapshot, avoiding illegal mixed history rows;
  * the fixed candidate scan/retention cost LATENT_RETENTION_COST is charged
    on every transition (abstract envelope, not a D04 cost proof).

No new fields, cells, instructions, host semantics or observer writes are
introduced.  The candidate is versioned by module SHA and exposed only through
this module; the current public u1r.step entry is untouched.  Execution of
this candidate is forbidden until independent D admission and explicit user
authorization.
"""
from dataclasses import dataclass
import hashlib
import json

from .state import C, E, S, M, BORN, GRANT, HistoryWorld, World, _unique_object
from .transition import prepare, FIXED_HISTORY_COST
from .relations import _compose_derived
from .observe import _relation_image

CANDIDATE_ID = "U1-R-CLR-1"
LAW_NAME = "consumable-latent-relation-history-v1"
CANDIDATE_CHECKPOINT_SCHEMA = "U1-R-G1-CLR1/v1"
# 3 slots * 92 material cells, one abstract scan/retention unit per cell.
LATENT_RETENTION_COST = C * (BORN - M)


@dataclass(frozen=True)
class LatentTrace:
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
    status: str
    cost: int
    base_cost: int
    compare_cost: int
    latent_cost: int
    delta: tuple
    support: tuple
    eligible: tuple
    consumed: tuple
    retained: tuple
    history_before: tuple
    history_after: tuple
    rows_after: tuple


def law_spec():
    """Machine-readable description of the versioned candidate law."""
    return {
        "candidate_id": CANDIDATE_ID,
        "law_name": LAW_NAME,
        "entry": "u1r.combination_v1.step_latent",
        "state_type": "u1r.state.HistoryWorld with CLR-1 semantics",
        "checkpoint_schema": CANDIDATE_CHECKPOINT_SCHEMA,
        "inherits": [
            "u1r.state", "u1r.physics", "u1r.relations", "u1r.resources",
            "u1r.observe", "u1r.transition.prepare",
        ],
        "composition": "frozen derive/_compose_derived conflict/union/Q",
        "activation": "r.writes nonempty and (dom(reads(r)) union {actor:E}) intersects delta",
        "latent_consumption": "accepted relations consume delta keys in their read sets",
        "latent_retention": "unconsumed material-cell delta keys in stable same-epoch/status slots retain prior H value",
        "reset_rule": "free/status-changed/epoch-changed slots reset whole row to current pre-composition X",
        "control_fields": "always copied from current pre-composition X; only 92 material cells retain",
        "new_fields": [],
        "new_opcodes": [],
        "latent_retention_cost": LATENT_RETENTION_COST,
        "cost_identity": "base_cost + FIXED_HISTORY_COST + compare_cost + LATENT_RETENTION_COST",
        "checkpoint_state_rows_unchanged": True,
        "checkpoint_envelope_changed": True,
        "current_u1r_step_changed": False,
        "natural_run_authorized": False,
    }


def _canon(value):
    return json.dumps(value, separators=(",", ":"), sort_keys=True).encode()


def checkpoint_clr1(w):
    """Candidate-versioned complete checkpoint; distinct from legacy G1 schema."""
    if type(w) is not HistoryWorld:
        raise ValueError("complete U1-R HistoryWorld required")
    image = {
        "schema": CANDIDATE_CHECKPOINT_SCHEMA,
        "candidate_id": CANDIDATE_ID,
        "world": w.image(),
    }
    payload = _canon(image)
    return (b'{"image":' + payload + b',"sha256":"' +
            hashlib.sha256(payload).hexdigest().encode() + b'"}')


def restore_clr1(data):
    """Restore a CLR-1 candidate checkpoint; legacy G1 checkpoints are refused."""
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
        return HistoryWorld(base, tuple(tuple(r) for r in hist))
    except (TypeError, KeyError, ValueError, UnicodeError,
            RecursionError, json.JSONDecodeError) as exc:
        raise ValueError("invalid CLR-1 checkpoint") from exc


def _delta_dict(h_rows, x_rows):
    return {(j, k): (h, x)
            for j in range(C)
            for k, (h, x) in enumerate(zip(h_rows[j], x_rows[j]))
            if h != x}


def _latent_history(h_rows, x_rows, delta, consumed):
    """Build legal H' and report material keys retained as latent."""
    out = []
    retained = []
    for j in range(C):
        h = h_rows[j]
        x = x_rows[j]
        # Never mix old material into a slot whose status/epoch changed or
        # which is free; this keeps H' a legal row and bounds epoch drift.
        if x[S] == 0 or h[S] == 0 or h[E] != x[E] or h[S] != x[S]:
            out.append(tuple(x))
            continue
        row = list(x)
        for k in range(M, BORN):
            key = (j, k)
            if key in delta and key not in consumed:
                row[k] = h[k]
                retained.append(key)
        out.append(tuple(row))
    return tuple(out), tuple(sorted(retained))


def _evolve_latent(w, reverse=False, record=True):
    if type(w) is not HistoryWorld:
        raise ValueError("complete U1-R HistoryWorld required")
    b = w.base
    t = b.tick
    X, token, active, occ, after_input, releases, gates, rels, base_cost = prepare(
        b, reverse)
    compare_cost = sum(1 + len(r.reads) for r in rels)
    delta_map = _delta_dict(w.history, X)
    support = []
    eligible = []
    charged_total = (base_cost + FIXED_HISTORY_COST + compare_cost +
                     LATENT_RETENTION_COST)
    if charged_total > GRANT:
        cost = base_cost + FIXED_HISTORY_COST + LATENT_RETENTION_COST
        if cost > GRANT:
            raise ValueError("candidate latent envelope")
        rows = X
        accepted = ()
        conflict = ()
        status = "CREDIT_REJECT"
        consumed = frozenset()
    else:
        cost = charged_total
        for r in rels:
            reads = {k for k, _ in r.reads} | {(r.actor, E)}
            keys = reads.intersection(delta_map)
            decision = bool(r.writes and keys)
            if record:
                causes = tuple((key, *delta_map[key]) for key in sorted(keys))
                support.append((r.actor, r.address, causes, decision))
            if decision:
                eligible.append(r)
        rows, accepted, conflict, status = _compose_derived(X, eligible, t)
        consumed = frozenset(
            {key for r in accepted for key, _ in r.reads if key in delta_map} |
            {(r.actor, E) for r in accepted if (r.actor, E) in delta_map}
        )
    h_rows, retained = _latent_history(w.history, X, delta_map, consumed)
    after = HistoryWorld(b._successor(rows, GRANT - cost), h_rows)
    if not record:
        return after
    rows_after = after.base.rows
    changed = [((j, k), x, y)
               for j in range(C)
               for k, (x, y) in enumerate(zip(X[j], rows_after[j]))
               if x != y]
    fills = [(j, k, rows_after[j][M + k])
             for j in range(C)
             if X[j][S] == 1 and rows_after[j][E] == X[j][E] and
             rows_after[j][S] != 0
             for k in range(92)
             if X[j][M + k] == 3 and rows_after[j][M + k] != 3]
    trace = LatentTrace(
        token=token, active=active, occupied=occ, after_input=after_input,
        releases=releases, gates=gates, pre_rel=X,
        offered=tuple(rels), accepted=tuple(accepted),
        conflict=tuple(conflict), status=status, cost=cost,
        base_cost=base_cost, compare_cost=compare_cost,
        latent_cost=LATENT_RETENTION_COST,
        delta=tuple((k, *v) for k, v in sorted(delta_map.items())),
        support=tuple(sorted(support)), eligible=tuple(eligible),
        consumed=tuple(sorted(consumed)), retained=retained,
        history_before=w.history, history_after=h_rows, rows_after=rows_after,
    )
    event = {
        "candidate_id": CANDIDATE_ID,
        "law": LAW_NAME,
        "profile": b.profile,
        "tick": t,
        "token": token,
        "before": w.digest(),
        "after": after.digest(),
        "cost": cost,
        "base_cost": base_cost,
        "history_fixed_cost": FIXED_HISTORY_COST,
        "compare_cost": compare_cost,
        "latent_retention_cost": LATENT_RETENTION_COST,
        "active": active,
        "occupied": occ,
        "history_before": w.history,
        "history_after": h_rows,
        "pre_rel": X,
        "delta": trace.delta,
        "latent_consumed": trace.consumed,
        "latent_retained": trace.retained,
        "input_changes": [
            (j, k, x, y)
            for j in range(C)
            for k, (x, y) in enumerate(zip(
                b.rows[j][M:M + 48], after_input[j][M:M + 48]))
            if x != y
        ],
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
        "status": status,
        "firstfill": fills,
        "relation_changes": changed,
        "allocation": [j for j in range(C)
                       if X[j][S] == 0 and rows_after[j][S] == 1],
        "seal": [j for j in range(C)
                 if X[j][S] == 1 and rows_after[j][S] == 2 and
                 rows_after[j][E] == X[j][E]],
        "released": [j for j in range(C)
                     if X[j][S] != 0 and rows_after[j][S] == 0],
        "image": after.image(),
    }
    return after, event


def step_latent(w, reverse=False):
    """Candidate transition + read-only observation; not current u1r.step."""
    return _evolve_latent(w, reverse, record=True)


def advance_latent(w, reverse=False):
    """Candidate transition without constructing the observation dictionary."""
    return _evolve_latent(w, reverse, record=False)
