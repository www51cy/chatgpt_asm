"""Versioned U1-R unified-substrate candidate US-1 (not current u1r.step).

Candidate hypothesis: material, relations, conditions and history can use one
material substrate without adding a host composition formula or a dedicated
condition-table module.

Inherited frozen law (unchanged):
  * canonical 3-slot x 102-field rows, legality/epoch/ownership;
  * physics INPUT/AGE/GATE, derive relation words, conflict rejection;
  * history H'=X and reads-intersection-delta activation;
  * resource/GRANT accounting, observation projection and G0/G1 checkpoints.

Candidate protocol:
  * requires profile='unified': every aligned four-trit window in the 92
    material cells (offsets 0..88) is ordinary rule content, with no separate
    content/program partition in relation organization;
  * uses the frozen transition semantics with no new host arithmetic,
    formula selector, table lookup or special cache;
  * records a read-only dependency view separating all relation reads
    (condition/value/trigger inputs) from the actual delta causes that
    triggered activation and the output writes.  This documents the
    dependency distinction without making reads-delta the only possible
    activation principle;
  * old profile='compat' and public u1r.step remain untouched; legacy control
    arm is the frozen compat law on the same rows/history.

This is an executable hypothesis/protocol candidate, not a claim that unified
natural formation, old-F preservation or recursive accumulation is proved.
Execution requires independent D pre-admission and explicit user authorization.
"""
from dataclasses import dataclass
import hashlib
import json

from .state import HistoryWorld, _unique_object
from .transition import evolve_history
from .observe import observe_history

CANDIDATE_ID = "U1-R-US-1"
LAW_NAME = "unified-material-rule-substrate-v1"
CANDIDATE_CHECKPOINT_SCHEMA = "U1-R-G1-US1/v1"


@dataclass(frozen=True)
class US1World:
    inner: HistoryWorld

    def __post_init__(self):
        if type(self.inner) is not HistoryWorld:
            raise ValueError("US1World requires complete HistoryWorld")
        if self.inner.base.profile != "unified":
            raise ValueError("US1World requires profile='unified'")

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
        return checkpoint_us1(self)


def law_spec():
    return {
        "candidate_id": CANDIDATE_ID,
        "law_name": LAW_NAME,
        "entry": "u1r.unified_substrate_v1.step_us1",
        "legacy_entry": "u1r.step",
        "state_type": "u1r.unified_substrate_v1.US1World wrapping u1r.state.HistoryWorld",
        "checkpoint_schema": CANDIDATE_CHECKPOINT_SCHEMA,
        "profile_requirement": "unified",
        "inherits": ["state", "physics", "relations.derive",
                     "composition conflict rejection", "resources",
                     "transition.evolve_history", "history H'=X",
                     "reads∩delta activation", "observe projection"],
        "material_rule_windows": "all aligned 4-trit material windows at offsets 0..88 (23 per active slot)",
        "material_semantics": ("all 92 material cells can simultaneously serve as rule content, "
                               "condition/read material, product storage and previous-state history; "
                               "no host composition formula/table selector is added"),
        "dependency_view": ("event contains read-only dependencies: all relation read_keys, "
                            "actual trigger_causes/decision from history delta, and output_writes; "
                            "equal trigger and condition reads is not assumed as a universal axiom"),
        "history_boundary": "frozen H'=X; older differences not intersecting current reads are not causally distinguished",
        "new_fields": [],
        "new_opcodes": [],
        "new_addresses": [],
        "new_host_combination_law": False,
        "current_u1r_step_changed": False,
        "natural_run_authorized": False,
    }


def _canon(value):
    return json.dumps(value, separators=(",", ":"), sort_keys=True).encode()


def checkpoint_us1(w):
    if type(w) is not US1World:
        raise ValueError("complete US1World required")
    payload = _canon(w.image())
    return (b'{"image":' + payload + b',"sha256":"' +
            hashlib.sha256(payload).hexdigest().encode() + b'"}')


def restore_us1(data):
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
        from .state import World
        base = World._from_image(wi["base"])
        hist = wi["history"]
        if type(hist) is not list or any(type(r) is not list for r in hist):
            raise ValueError("candidate history rows")
        return US1World(HistoryWorld(base, tuple(tuple(r) for r in hist)))
    except (TypeError, KeyError, ValueError, UnicodeError,
            RecursionError, json.JSONDecodeError) as exc:
        raise ValueError("invalid US1 checkpoint") from exc


def _augment_event(event, w, after, reverse):
    out = dict(event)
    out["candidate_id"] = CANDIDATE_ID
    out["law"] = LAW_NAME
    out["reverse"] = bool(reverse)
    out["before"] = w.digest()
    out["after"] = after.digest()
    out["before_inner"] = w.inner.digest()
    support_by = {}
    for item in event.get("activation", []):
        actor, address, causes, decision = item
        support_by[(int(actor), int(address))] = (
            [[[int(k[0]), int(k[1])], int(h), int(x)] for k, h, x in causes],
            bool(decision))
    deps = []
    for rel in event.get("offered", []):
        actor = int(rel["actor"])
        address = int(rel["address"])
        causes, decision = support_by.get((actor, address), ([], False))
        deps.append({
            "actor": actor,
            "address": address,
            "kind": rel["kind"],
            "read_keys": [[int(k[0]), int(k[1])] for k, _ in rel["reads"]],
            "read_values": [[[int(k[0]), int(k[1])], int(v)] for k, v in rel["reads"]],
            "trigger_causes": causes,
            "decision": decision,
            "output_writes": [[[int(k[0]), int(k[1])], int(v)] for k, v in rel["writes"]],
        })
    out["dependencies"] = deps
    return out


def step_us1(w, reverse=False):
    """Candidate transition + observation; requires US1World (unified profile)."""
    if type(w) is not US1World:
        raise ValueError("complete US1World required")
    after_inner, *trace = evolve_history(w.inner, reverse)
    event = observe_history(w.inner, after_inner, trace)
    after = US1World(after_inner)
    return after, _augment_event(event, w, after, reverse)


def advance_us1(w, reverse=False):
    """Candidate transition without constructing observation dictionary."""
    if type(w) is not US1World:
        raise ValueError("complete US1World required")
    return US1World(evolve_history(w.inner, reverse, record=False)[0])
