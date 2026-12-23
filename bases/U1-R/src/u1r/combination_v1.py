"""Versioned U1-R base-combination candidate U1R-CLR-1 (not current u1r.step).

Candidate law: Consumable Latent Relation (CLR-1) combination history.
It inherits the complete frozen state/physics/relations/resources/observer
foundation and changes only how the existing HistoryWorld.history baseline is
interpreted and updated between transitions:

  * offered relations, activation (reads/write support), conflict/union
    composition, Q legality and all state/physics state-row schemas are the
    frozen U1-R laws;
  * a material-cell difference from the current history baseline is retained
    across ticks while it remains unconsumed, the slot status/epoch stays
    stable, and current X still differs from the retained baseline; it is not
    a promise to retain all processing history;
  * an accepted relation's read of a delta key clears that key from the
    latent baseline.  This is a *physical read-clear* rule, not a proof of
    effective functional consumption; no-op writes and write-target old-value
    reads are included explicitly and recorded separately;
  * new writes enter the next tick's delta only if the next physical
    preparation (INPUT/AGE/GATE) and lifecycle rules preserve them;
  * control/time fields and slots whose status or epoch changes reset to the
    current pre-composition snapshot, avoiding illegal mixed history rows;
  * the fixed candidate scan/retention cost LATENT_RETENTION_COST is charged
    on every transition (abstract envelope, not a D04 cost proof).

Execution identity is isolated: candidate checkpoints use schema
U1-R-G1-CLR1/v1 and restore to CLR1World, and candidate entry points require
CLR1World.  The legacy u1r.step requires a plain HistoryWorld, so a restored
candidate cannot be silently submitted to the wrong physical entry.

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
class CLR1World:
    """Candidate execution identity wrapping a complete legacy HistoryWorld."""
    inner: HistoryWorld

    def __post_init__(self):
        if type(self.inner) is not HistoryWorld:
            raise ValueError("CLR1World requires complete HistoryWorld")

    @property
    def base(self):
        return self.inner.base

    @property
    def history(self):
        return self.inner.history

    def image(self):
        return {
            "schema": CANDIDATE_CHECKPOINT_SCHEMA,
            "candidate_id": CANDIDATE_ID,
            "world": self.inner.image(),
        }

    def digest(self):
        return hashlib.sha256(_canon(self.image())).hexdigest()

    def checkpoint(self):
        return checkpoint_clr1(self)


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
    requested_cost: int
    charged_cost: int
    base_cost: int
    compare_cost: int
    latent_cost: int
    compare_cost_charged: bool
    delta: tuple
    support: tuple
    eligible: tuple
    cleared: tuple
    retained: tuple
    accepted_write_keys: tuple
    accepted_noop_write_keys: tuple
    history_before: tuple
    history_after: tuple
    rows_after: tuple


def law_spec():
    """Machine-readable description of the versioned candidate law."""
    return {
        "candidate_id": CANDIDATE_ID,
        "law_name": LAW_NAME,
        "entry": "u1r.combination_v1.step_latent",
        "legacy_entry": "u1r.step",
        "state_type": "u1r.combination_v1.CLR1World wrapping u1r.state.HistoryWorld",
        "candidate_execution_type": "u1r.combination_v1.CLR1World",
        "legacy_execution_type": "u1r.state.HistoryWorld",
        "checkpoint_schema": CANDIDATE_CHECKPOINT_SCHEMA,
        "inherits": [
            "u1r.state", "u1r.physics", "u1r.relations", "u1r.resources",
            "u1r.observe", "u1r.transition.prepare",
        ],
        "composition": "frozen derive/_compose_derived conflict/union/Q",
        "activation": "r.writes nonempty and (dom(reads(r)) union {actor:E}) intersects delta",
        "latent_clearing": (
            "a delta key is cleared from H' when any accepted relation's reads "
            "include it, including write-target old-value reads; this is "
            "physical read-clear, not a proof of effective functional consumption"
        ),
        "latent_retention": (
            "a material-cell delta key in a stable same-epoch/status slot is "
            "retained only while H[k] differs from current X[k], is not cleared, "
            "and no lifecycle/epoch reset applies; if current X later equals H[k], "
            "the latent difference disappears without being consumed"
        ),
        "history_scope": (
            "retains one baseline value per material cell, not the complete "
            "intermediate processing sequence"
        ),
        "new_write_delta": (
            "a changed material write enters the next delta only if next-tick "
            "physical preparation and lifecycle rules preserve it against H'; "
            "not an unconditional theorem"
        ),
        "reset_rule": "free/status-changed/epoch-changed slots reset whole row to current pre-composition X",
        "control_fields": "always copied from current pre-composition X; only 92 material cells retain",
        "new_fields": [],
        "new_opcodes": [],
        "latent_retention_cost": LATENT_RETENTION_COST,
        "cost_identity_normal": (
            "charged_cost == requested_cost == base_cost + FIXED_HISTORY_COST + "
            "compare_cost + LATENT_RETENTION_COST"
        ),
        "cost_identity_credit_reject": (
            "requested_cost = base + FIXED + compare + latent > GRANT; "
            "charged_cost = base + FIXED + latent (compare_cost_charged=False)"
        ),
        "cost_boundary": "276 is an abstract scan/retention charge, not D04 full cost refinement; rejection handling cost refinement remains OPEN",
        "checkpoint_state_rows_unchanged": True,
        "checkpoint_envelope_changed": True,
        "execution_world_type_isolated": True,
        "current_u1r_step_changed": False,
        "natural_run_authorized": False,
    }


def _canon(value):
    return json.dumps(value, separators=(",", ":"), sort_keys=True).encode()


def checkpoint_clr1(w):
    """Candidate-versioned complete checkpoint; distinct from legacy G1 schema."""
    if type(w) is not CLR1World:
        raise ValueError("complete CLR1World required")
    payload = _canon(w.image())
    return (b'{"image":' + payload + b',"sha256":"' +
            hashlib.sha256(payload).hexdigest().encode() + b'"}')


def restore_clr1(data):
    """Restore a CLR-1 candidate checkpoint; legacy checkpoints are refused."""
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
        return CLR1World(HistoryWorld(base, tuple(tuple(r) for r in hist)))
    except (TypeError, KeyError, ValueError, UnicodeError,
            RecursionError, json.JSONDecodeError) as exc:
        raise ValueError("invalid CLR-1 checkpoint") from exc


def _delta_dict(h_rows, x_rows):
    return {(j, k): (h, x)
            for j in range(C)
            for k, (h, x) in enumerate(zip(h_rows[j], x_rows[j]))
            if h != x}


def _latent_history(h_rows, x_rows, delta, cleared):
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
            if key in delta and key not in cleared and h[k] != x[k]:
                row[k] = h[k]
                retained.append(key)
        out.append(tuple(row))
    return tuple(out), tuple(sorted(retained))


def _evolve_latent(w, reverse=False, record=True):
    if type(w) is not CLR1World:
        raise ValueError("complete CLR1World required")
    hw = w.inner
    b = hw.base
    t = b.tick
    X, token, active, occ, after_input, releases, gates, rels, base_cost = prepare(
        b, reverse)
    compare_cost = sum(1 + len(r.reads) for r in rels)
    delta_map = _delta_dict(hw.history, X)
    support = []
    eligible = []
    requested_cost = (base_cost + FIXED_HISTORY_COST + compare_cost +
                      LATENT_RETENTION_COST)
    if requested_cost > GRANT:
        charged_cost = base_cost + FIXED_HISTORY_COST + LATENT_RETENTION_COST
        if charged_cost > GRANT:
            raise ValueError("candidate latent envelope")
        compare_cost_charged = False
        rows = X
        accepted = ()
        conflict = ()
        status = "CREDIT_REJECT"
        cleared = frozenset()
    else:
        charged_cost = requested_cost
        compare_cost_charged = True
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
        # Explicitly read-clear only; this is narrower than functional use.
        cleared = frozenset(
            {key for r in accepted for key, _ in r.reads if key in delta_map} |
            {(r.actor, E) for r in accepted if (r.actor, E) in delta_map}
        )
    h_rows, retained = _latent_history(hw.history, X, delta_map, cleared)
    after_inner = HistoryWorld(
        b._successor(rows, GRANT - charged_cost), h_rows)
    after = CLR1World(after_inner)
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
    write_map = {}
    for rel in accepted:
        for key, value in rel.writes:
            write_map[key] = value
    accepted_write_keys = tuple(sorted(write_map))
    accepted_noop_write_keys = tuple(sorted(
        key for key, value in write_map.items()
        if key[0] < C and key[1] < 102 and X[key[0]][key[1]] == value
    ))
    trace = LatentTrace(
        token=token, active=active, occupied=occ, after_input=after_input,
        releases=releases, gates=gates, pre_rel=X,
        offered=tuple(rels), accepted=tuple(accepted),
        conflict=tuple(conflict), status=status,
        requested_cost=requested_cost, charged_cost=charged_cost,
        base_cost=base_cost, compare_cost=compare_cost,
        latent_cost=LATENT_RETENTION_COST,
        compare_cost_charged=compare_cost_charged,
        delta=tuple((k, *v) for k, v in sorted(delta_map.items())),
        support=tuple(sorted(support)), eligible=tuple(eligible),
        cleared=tuple(sorted(cleared)), retained=retained,
        accepted_write_keys=accepted_write_keys,
        accepted_noop_write_keys=accepted_noop_write_keys,
        history_before=hw.history, history_after=h_rows, rows_after=rows_after,
    )
    charged_components = {
        "base_cost": base_cost,
        "history_fixed_cost": FIXED_HISTORY_COST,
        "compare_cost": compare_cost if compare_cost_charged else 0,
        "latent_retention_cost": LATENT_RETENTION_COST,
    }
    requested_components = {
        "base_cost": base_cost,
        "history_fixed_cost": FIXED_HISTORY_COST,
        "compare_cost": compare_cost,
        "latent_retention_cost": LATENT_RETENTION_COST,
    }
    event = {
        "candidate_id": CANDIDATE_ID,
        "law": LAW_NAME,
        "profile": b.profile,
        "tick": t,
        "token": token,
        "before": w.digest(),
        "after": after.digest(),
        "requested_cost": requested_cost,
        "charged_cost": charged_cost,
        "cost": charged_cost,
        "cost_components_requested": requested_components,
        "cost_components_charged": charged_components,
        "uncharged_requested_cost": requested_cost - charged_cost,
        "compare_cost_charged": compare_cost_charged,
        "compare_cost": compare_cost,
        "latent_retention_cost": LATENT_RETENTION_COST,
        "base_cost": base_cost,
        "history_fixed_cost": FIXED_HISTORY_COST,
        "cost_ledger_boundary": (
            "normal path requested==charged; CREDIT_REJECT charges "
            "base+fixed+latent without compare; 276 is abstract, rejection "
            "handling and full cost refinement remain OPEN"
        ),
        "active": active,
        "occupied": occ,
        "history_before": hw.history,
        "history_after": h_rows,
        "pre_rel": X,
        "delta": trace.delta,
        "latent_cleared": trace.cleared,
        "latent_retained": trace.retained,
        "latent_clearing_boundary": (
            "accepted_read_delta_key_clear only; not proof of effective "
            "functional consumption"
        ),
        "accepted_write_keys": trace.accepted_write_keys,
        "accepted_noop_write_keys": trace.accepted_noop_write_keys,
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
    """Candidate transition + read-only observation; requires CLR1World."""
    return _evolve_latent(w, reverse, record=True)


def advance_latent(w, reverse=False):
    """Candidate transition without constructing the observation dictionary."""
    return _evolve_latent(w, reverse, record=False)
