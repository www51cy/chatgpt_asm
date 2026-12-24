"""Versioned U1-R candidate UH-2: unified history/condition/material law.

Prototype inside the single U1-R lineage (canonical 3x102 rows, frozen
prepare/derive/observer/resources).  One candidate transition combines three
previously demonstrated finite effects in one state law:
  1. unified material rule windows (profile='unified' scans 0..88);
  2. consumable latent history differences (material deltas retained while
     legal and unconsumed, read-cleared from the history baseline);
  3. material-defined composition for conflicting ternary material writes,
     reading the target aligned four-cell window as ordinary material table.
Nonmaterial / nonternary conflicts keep whole-writer rejection.
Checkpoint identity is isolated as U1-R-G1-UH2/v1.  Frozen u1r.step unchanged.
Abstract cost includes base+fixed+compare+latent(276)+table composition(4+2|V|).
This is a candidate hypothesis/prototype, not proven unified basic physics,
not old-F preservation and not natural formation/recursion.  Execution needs
independent D pre-admission and explicit user authorization.
"""
from dataclasses import dataclass
import hashlib
import json

from .state import C, E, S, M, BORN, GRANT, HistoryWorld, World, _unique_object, field_key
from .transition import prepare, FIXED_HISTORY_COST
from .combination_v1 import LATENT_RETENTION_COST, _latent_history
from .unified_basis_v1 import _prepare_composition, _compose_ub1, _delta_dict
from .observe import _relation_image

CANDIDATE_ID = "U1-R-UH-2"
LAW_NAME = "unified-latent-material-table-v2"
CANDIDATE_CHECKPOINT_SCHEMA = "U1-R-G1-UH2/v1"


@dataclass(frozen=True)
class UH2World:
    inner: HistoryWorld

    def __post_init__(self):
        if type(self.inner) is not HistoryWorld:
            raise ValueError("UH2World requires complete HistoryWorld")
        if self.inner.base.profile != "unified":
            raise ValueError("UH2World requires fixed profile='unified'")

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
        return checkpoint_uh2(self)


def law_spec():
    return {
        "candidate_id": CANDIDATE_ID,
        "law_name": LAW_NAME,
        "profile": "unified (required; fixed configuration)",
        "entry": "u1r.unified_history_v2.step_uh2",
        "checkpoint_schema": CANDIDATE_CHECKPOINT_SCHEMA,
        "inherits": ["canonical 3x102 state", "physics", "relations.derive",
                     "resources.GRANT", "observe projection"],
        "law": ("fixed unified configuration; effective native reads include actor E and every aligned table-window cell for each material write target; activation uses reads∩delta on these effective dependencies; material conflicts use aligned material table; accepted effective reads clear consumed delta from retained history baseline; one-step history baseline no stack truncation"),
        "latent_cost": LATENT_RETENTION_COST,
        "composition_cost": "4+2*|V| per resolved material conflict field",
        "abstract_cost_only": True,
        "old_u1r_changed": False,
        "natural_run_authorized": False,
    }


def _canon(value):
    return json.dumps(value, separators=(",", ":"), sort_keys=True).encode()


def checkpoint_uh2(w):
    if type(w) is not UH2World:
        raise ValueError("complete UH2World required")
    payload = _canon(w.image())
    return (b'{"image":' + payload + b',"sha256":"' +
            hashlib.sha256(payload).hexdigest().encode() + b'"}')


def restore_uh2(data):
    try:
        if type(data) not in (bytes, str, bytearray):
            raise ValueError("checkpoint type")
        doc = json.loads(data, object_pairs_hook=_unique_object)
        if type(doc) is not dict or set(doc) != {"image", "sha256"}:
            raise ValueError("checkpoint envelope")
        img = doc["image"]
        if type(img) is not dict or set(img) != {"schema", "candidate_id", "world"}:
            raise ValueError("checkpoint image")
        if img["schema"] != CANDIDATE_CHECKPOINT_SCHEMA or img["candidate_id"] != CANDIDATE_ID:
            raise ValueError("checkpoint identity")
        if doc["sha256"] != hashlib.sha256(_canon(img)).hexdigest():
            raise ValueError("checkpoint hash")
        wi = img["world"]
        if type(wi) is not dict or set(wi) != {"schema", "base", "history"} or wi["schema"] != "U1-R-G1/v1":
            raise ValueError("world image")
        base = World._from_image(wi["base"])
        hist = wi["history"]
        if type(hist) is not list or any(type(r) is not list for r in hist):
            raise ValueError("history rows")
        return UH2World(HistoryWorld(base, tuple(tuple(r) for r in hist)))
    except (TypeError, KeyError, ValueError, UnicodeError, RecursionError, json.JSONDecodeError) as exc:
        raise ValueError("invalid UH2 checkpoint") from exc


def _effective_reads(r):
    reads = {k for k, _ in r.reads}
    for k, _ in r.writes:
        if field_key(k) and M <= k[1] < BORN:
            base = ((k[1] - M) // 4) * 4
            reads |= {(k[0], M + base + i) for i in range(4)}
    reads.add((r.actor, E))
    return reads


def step_uh2(w, reverse=False):
    """Candidate transition + observation; requires UH2World."""
    return _evolve_uh2(w, reverse, record=True)


def advance_uh2(w, reverse=False):
    """Candidate transition without constructing observation."""
    return _evolve_uh2(w, reverse, record=False)


def _evolve_uh2(w, reverse=False, record=True):
    if type(w) is not UH2World:
        raise ValueError("complete UH2World required")
    hw = w.inner
    b = hw.base
    t = b.tick
    X, token, active, occ, after_input, releases, gates, rels, base_cost = prepare(b, reverse)
    offered_all = tuple(rels)
    compare_cost = sum(1 + len(_effective_reads(r)) for r in rels)
    delta_map = _delta_dict(hw.history, X)
    raw_total = base_cost + FIXED_HISTORY_COST + compare_cost + LATENT_RETENTION_COST
    support = []
    eligible = []
    composed_attempted = ()
    composed_committed = ()
    table_lookups = ()
    committed_writes = ()
    realization = ()
    nonmat = ()
    nontern = ()
    invalid_table = ()
    rejected = ()
    attempted = ()
    committed = ()
    composition_cost = 0
    conflict = ()
    cleared = frozenset()
    if raw_total > GRANT:
        requested = raw_total
        charged = base_cost + FIXED_HISTORY_COST + LATENT_RETENTION_COST
        if charged > GRANT:
            raise ValueError("UH2 envelope")
        rows = X
        status = "CREDIT_REJECT"
        compare_charged = False
        comp_charged = 0
    else:
        for r in rels:
            reads = _effective_reads(r)
            keys = reads.intersection(delta_map)
            decision = bool(r.writes and keys)
            if record:
                support.append((r.actor, r.address,
                                tuple((key, *delta_map[key]) for key in sorted(keys)), decision))
            if decision:
                eligible.append(r)
        (_, nonmat, nontern, invalid_table, rejected, participating,
         pvalues, material_conflicts, table_lookups, composition_cost) = _prepare_composition(X, eligible)
        conflict = tuple(sorted(set(nonmat) | set(nontern) | set(invalid_table)))
        requested = raw_total + composition_cost
        if requested > GRANT:
            charged = base_cost + FIXED_HISTORY_COST + LATENT_RETENTION_COST
            rows = X
            status = "CREDIT_REJECT"
            compare_charged = False
            comp_charged = 0
            attempted = tuple(participating)
        else:
            charged = requested
            compare_charged = True
            comp_charged = composition_cost
            (rows, attempted, committed, composed_attempted, composed_committed,
             table_lookups, committed_writes, realization, status) = _compose_ub1(
                X, participating, pvalues, material_conflicts, tuple(table_lookups), t)
            if status == "COMMIT":
                cleared = frozenset(
                    key for r in committed for key in _effective_reads(r)
                    if key in delta_map)
    h_new, retained = _latent_history(hw.history, X, delta_map, cleared)
    after_inner = HistoryWorld(b._successor(rows, GRANT - charged), h_new)
    after = UH2World(after_inner)
    if not record:
        return after
    changed = [((j, k), x, y) for j in range(C)
               for k, (x, y) in enumerate(zip(X[j], rows[j])) if x != y]
    event = {
        "candidate_id": CANDIDATE_ID, "law": LAW_NAME,
        "profile": b.profile, "tick": t, "token": token,
        "before": w.digest(), "after": after.digest(), "before_inner": hw.digest(),
        "requested_cost": requested, "charged_cost": charged, "cost": charged,
        "base_cost": base_cost, "history_fixed_cost": FIXED_HISTORY_COST,
        "compare_cost": compare_cost, "latent_retention_cost": LATENT_RETENTION_COST,
        "composition_cost_requested": composition_cost,
        "composition_cost_charged": comp_charged,
        "compare_cost_charged": compare_charged,
        "cost_components": {"base_cost": base_cost, "history_fixed_cost": FIXED_HISTORY_COST,
                            "compare_cost": compare_cost if compare_charged else 0,
                            "latent_retention_cost": LATENT_RETENTION_COST,
                            "composition_cost": comp_charged},
        "history_before": hw.history, "history_after": h_new, "pre_rel": X,
        "delta": tuple((k, *v) for k, v in sorted(delta_map.items())),
        "latent_cleared": tuple(sorted(cleared)), "latent_retained": retained,
        "offered": [_relation_image(r) for r in sorted(offered_all, key=lambda r: (r.actor, r.address))],
        "activation": list(support),
        "activated": [_relation_image(r) for r in sorted(eligible, key=lambda r: (r.actor, r.address))],
        "attempted_participating": [_relation_image(r) for r in sorted(attempted, key=lambda r: (r.actor, r.address))],
        "committed_participating": [_relation_image(r) for r in sorted(committed, key=lambda r: (r.actor, r.address))],
        "accepted": [_relation_image(r) for r in sorted(committed, key=lambda r: (r.actor, r.address))],
        "rejected_noncomposable_conflict": [{"actor": r.actor, "address": r.address} for r in rejected],
        "nonmaterial_conflict": list(nonmat),
        "nonternary_material_conflict": list(nontern),
        "invalid_table_conflict": list(invalid_table),
        "conflict": list(conflict),
        "composed_conflicts_attempted": [dict(x) for x in composed_attempted],
        "composed_conflicts_committed": [dict(x) for x in composed_committed],
        "material_table_lookups": [dict(x) for x in table_lookups],
        "committed_writes": [{"field": [k[0], k[1]], "value": v} for k, v in committed_writes],
        "raw_write_realization": [dict(x) for x in realization],
        "status": status, "relation_changes": changed,
        "input_changes": [(j, k, x, y) for j in range(C) for k, (x, y)
                          in enumerate(zip(b.rows[j][M:M + 48], after_input[j][M:M + 48])) if x != y],
        "age_releases": list(releases), "gate": [list(e) for e in gates],
        "image": after.image(),
    }
    return after, event


