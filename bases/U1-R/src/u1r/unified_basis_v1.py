"""Versioned U1-R unified-basis candidate UB-1 (not current public u1r.step).

Candidate law: material-defined window composition (MDWC), v1.

Inherited unchanged from frozen U1-R:
  * complete 3-slot x 102-field state schema, legality/epochs/ownership;
  * physics INPUT/AGE/GATE, derive relation words, reads/writes;
  * history H'=X and reads-intersection-delta activation;
  * resource/GRANT accounting, observation projection, G0/G1 checkpoints.

Candidate-only difference (material conflicts):
  * Non-material conflicts and material conflicts containing a non-ternary
    value keep frozen whole-writer rejection.
  * For a material field (a,f) with distinct proposed ternary values V
    (|V|>1), the result is NOT computed by a host arithmetic formula.
    The four material cells of the aligned four-cell window containing f,
    read from the pre-relation snapshot X[a], are the local composition table.
    The non-singleton ternary subsets index trits 0..3 in sorted order:
      {0,1}->0, {0,2}->1, {1,2}->2, {0,1,2}->3;
    result = X[a][M + base + index].  The table is ordinary mutable material:
    normal machine writes can change it, changing later composition outcomes.
    If the selected table trit is not ternary (e.g. HOLE), the conflict is
    rejected whole-writer like a non-composable conflict.
  * No new fields, cells, opcodes, target-specific addresses, templates, or
    Python formula-selection interpreter are added.  With profile='unified',
    inherited derive scans material windows 0..88, so ordinary material
    content also generates the relation organization itself; under 'compat'
    the frozen 48..88 program-window policy is retained.

The candidate is a falsifiable hypothesis/engineering construction, not a
claim that unified natural formation, old-F preservation, or recursive
accumulation has been proved.  Execution requires independent D pre-admission
and explicit user authorization.
"""
from dataclasses import dataclass
from collections import defaultdict
import hashlib
import json

from .state import (C, E, S, M, BORN, GRANT, HistoryWorld, World,
                    _unique_object, field_key, patch, legal)
from .transition import prepare, FIXED_HISTORY_COST
from .relations import _exact_relation
from .observe import _relation_image

CANDIDATE_ID = "U1-R-UB-1"
LAW_NAME = "material-defined-window-composition-v1"
CANDIDATE_CHECKPOINT_SCHEMA = "U1-R-G1-UB1/v1"
COMPOSE_FIELD_COST = 4
COMPOSE_VALUE_COST = 2

# Fixed indexing of the four non-singleton subsets of the ternary alphabet.
TABLE_INDEX = {
    (0, 1): 0,
    (0, 2): 1,
    (1, 2): 2,
    (0, 1, 2): 3,
}


@dataclass(frozen=True)
class UB1World:
    inner: HistoryWorld

    def __post_init__(self):
        if type(self.inner) is not HistoryWorld:
            raise ValueError("UB1World requires complete HistoryWorld")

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
        return checkpoint_ub1(self)


@dataclass(frozen=True)
class UB1Trace:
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
    invalid_table_conflict: tuple
    rejected_noncomposable_conflict: tuple
    composed_attempted: tuple
    composed_committed: tuple
    table_lookups: tuple
    committed_writes: tuple
    raw_write_realization: tuple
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
        "entry": "u1r.unified_basis_v1.step_ub1",
        "legacy_entry": "u1r.step",
        "state_type": "u1r.unified_basis_v1.UB1World wrapping u1r.state.HistoryWorld",
        "checkpoint_schema": CANDIDATE_CHECKPOINT_SCHEMA,
        "inherits": ["state", "physics", "relations.derive", "resources",
                     "transition.prepare", "history H'=X", "reads∩delta activation",
                     "observe projection"],
        "material_domain": {"fields": [M, BORN - 1], "count": BORN - M},
        "nonmaterial_domain": ("fields 0..8,101 keep frozen conflict rejection; "
                               "all writers of a conflicting non-material key are rejected"),
        "nonternary_boundary": ("HOLE=3 is absence, not a ternary value; any material "
                                "conflict containing a value outside {0,1,2} is non-composable "
                                "and rejects all writers of that key"),
        "composition": ("For material conflict key (a,f), distinct ternary values V, |V|>1: "
                        "aligned window base=4*((f-M)//4); table_word=X[a][M+base:M+base+4]; "
                        "index=TABLE_INDEX[tuple(sorted(V))]; result=table_word[index]. "
                        "Single-value writes stay idempotent; no host arithmetic combination."),
        "table_index": {str(sorted(k)): v for k, v in TABLE_INDEX.items()},
        "content_dependence": ("The table is ordinary material in the same state rows and can be "
                               "changed by ordinary derived WRITE relations. In profile='unified', "
                               "all 92 material cells also form rule windows via inherited derive; "
                               "in 'compat', program windows 48..88 keep frozen policy. No formula "
                               "selector or special cache is introduced."),
        "history_boundary": ("H'=X frozen; composed values participate in next-tick history delta "
                             "only if preserved by physical preparation; no persistent latent cache"),
        "semantics_split": ["offered relations", "eligible relations", "attempted participating",
                            "committed participating", "raw writes", "composed attempts/commits",
                            "table lookup evidence", "committed writes", "raw realization"],
        "new_fields": [],
        "new_opcodes": [],
        "new_addresses": [],
        "cost_rule": "composition_cost = sum(4 + 2*len(V) for each composed material conflict field)",
        "cost_boundary": "abstract work envelope; requested/charged/compare/composition separate; not D04 proof",
        "checkpoint_state_rows_unchanged": True,
        "checkpoint_envelope_changed": True,
        "current_u1r_step_changed": False,
        "natural_run_authorized": False,
    }


def _canon(value):
    return json.dumps(value, separators=(",", ":"), sort_keys=True).encode()


def checkpoint_ub1(w):
    if type(w) is not UB1World:
        raise ValueError("complete UB1World required")
    payload = _canon(w.image())
    return (b'{"image":' + payload + b',"sha256":"' +
            hashlib.sha256(payload).hexdigest().encode() + b'"}')


def restore_ub1(data):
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
        return UB1World(HistoryWorld(base, tuple(tuple(r) for r in hist)))
    except (TypeError, KeyError, ValueError, UnicodeError,
            RecursionError, json.JSONDecodeError) as exc:
        raise ValueError("invalid UB1 checkpoint") from exc


def _is_material(k):
    return field_key(k) and M <= k[1] < BORN


def _delta_dict(h_rows, x_rows):
    return {(j, k): (h, x)
            for j in range(C)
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


def _table_lookup(rows, key, values):
    a, f = key
    base = ((f - M) // 4) * 4
    if not (0 <= base <= 88):
        raise ValueError("material table window outside material span")
    word = tuple(int(rows[a][M + base + i]) for i in range(4))
    ordered = tuple(sorted(values))
    if ordered not in TABLE_INDEX:
        raise ValueError("unsupported table value set")
    index = TABLE_INDEX[ordered]
    return {
        "field": [a, f],
        "values": list(ordered),
        "table_window": [a, base],
        "table_word": list(word),
        "table_index": index,
        "result": word[index],
    }


def _prepare_composition(rows, rels):
    """Classify conflicts and resolve ternary material ones by local table."""
    rels, values = _collect_values(rows, rels)
    nonmat_conflict = tuple(sorted(
        k for k, vs in values.items()
        if len(vs) > 1 and not _is_material(k)))
    nonternary_conflict = tuple(sorted(
        k for k, vs in values.items()
        if len(vs) > 1 and _is_material(k) and
        any(type(v) is not int or v not in (0, 1, 2) for v in vs)))
    invalid_table = []
    for k, vs in sorted(values.items()):
        if len(vs) <= 1 or not _is_material(k):
            continue
        if any(type(v) is not int or v not in (0, 1, 2) for v in vs):
            continue
        lookup = _table_lookup(rows, k, vs)
        if lookup["result"] not in (0, 1, 2):
            invalid_table.append(k)
    invalid_table_conflict = tuple(sorted(invalid_table))
    blocked_keys = (set(nonmat_conflict) | set(nonternary_conflict) |
                    set(invalid_table_conflict))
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
    table_lookups = tuple(_table_lookup(rows, k, pvalues[k])
                          for k in material_conflicts)
    composition_cost = sum(COMPOSE_FIELD_COST + COMPOSE_VALUE_COST * len(pvalues[k])
                           for k in material_conflicts)
    return (rels, nonmat_conflict, nonternary_conflict, invalid_table_conflict,
            rejected, participating, pvalues, material_conflicts,
            table_lookups, composition_cost)


def _compose_ub1(rows, participating, pvalues, material_conflicts,
                 table_lookups, t):
    lookup_by_key = {tuple(x["field"]): x for x in table_lookups}
    union = {}
    composed = []
    for k, vs in pvalues.items():
        if len(vs) == 1:
            val = next(iter(vs))
        else:
            entry = lookup_by_key[k]
            val = entry["result"]
            if val not in (0, 1, 2):
                raise ValueError("non-ternary material table result")
            composed.append(dict(entry))
        union[k] = val
    resulting = patch(rows, union)
    if not legal(resulting, t):
        return (rows, participating, (), tuple(composed), (), tuple(table_lookups),
                (), (), "Q_REJECT")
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
            tuple(composed), tuple(table_lookups), committed_writes,
            tuple(realization), "COMMIT")


def _evolve_ub1(w, reverse=False, record=True):
    if type(w) is not UB1World:
        raise ValueError("complete UB1World required")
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
    table_lookups = ()
    committed_writes = ()
    realization = ()
    nonmat_conflict = ()
    nonternary_conflict = ()
    invalid_table_conflict = ()
    rejected = ()
    attempted_participating = ()
    committed_participating = ()
    composition_cost = 0
    if raw_total > GRANT:
        requested_cost = raw_total
        charged_cost = base_cost + FIXED_HISTORY_COST
        if charged_cost > GRANT:
            raise ValueError("UB-1 envelope")
        rows = X
        conflict = ()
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
        (rels, nonmat_conflict, nonternary_conflict, invalid_table_conflict,
         rejected, participating, pvalues, material_conflicts,
         table_lookups, composition_cost) = _prepare_composition(X, eligible)
        conflict = tuple(sorted(set(nonmat_conflict) | set(nonternary_conflict) |
                                set(invalid_table_conflict)))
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
             composed_attempted, composed_committed, table_lookups,
             committed_writes, realization, status) = _compose_ub1(
                X, participating, pvalues, material_conflicts,
                table_lookups, t)
    after_inner = HistoryWorld(b._successor(rows, GRANT - charged_cost), X)
    after = UB1World(after_inner)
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
    trace = UB1Trace(
        token, active, occ, after_input, releases, gates, X, offered_all,
        tuple(attempted_participating), tuple(committed_participating),
        tuple(conflict), tuple(nonmat_conflict), tuple(nonternary_conflict),
        tuple(invalid_table_conflict), tuple(rejected),
        tuple(composed_attempted), tuple(composed_committed),
        tuple(table_lookups), tuple(committed_writes), tuple(realization),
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
        "invalid_table_conflict": list(invalid_table_conflict),
        "conflict": list(conflict),
        "composed_conflicts_attempted": [dict(x) for x in composed_attempted],
        "composed_conflicts_committed": [dict(x) for x in composed_committed],
        "material_table_lookups": [dict(x) for x in table_lookups],
        "committed_writes": [
            {"field": [k[0], k[1]], "value": v} for k, v in committed_writes],
        "raw_write_realization": [dict(x) for x in realization],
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


def step_ub1(w, reverse=False):
    """Candidate transition + read-only observation; requires UB1World."""
    return _evolve_ub1(w, reverse, record=True)


def advance_ub1(w, reverse=False):
    """Candidate transition without constructing observation dictionary."""
    return _evolve_ub1(w, reverse, record=False)
