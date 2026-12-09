"""Strict evidence-admission checker v2 — task E6-GATE-FIX (§54).

Independent, *pure-software* hardening of ``effective_execution_checker``. It was
authored to close the concrete validator counterexamples D filed against the §53
checker (``science/U1_EFFECTIVE_EXECUTION_AUDIT.md``): an empty bundle passing,
partial slot validation, untriggered gate records without an outcome passing,
missing budget silently skipped, and "dynamic release" conflated with "gate
trigger".

Differences from the §53 checker (all deliberate, all tested):

* an **empty expected contract** is FAIL — no caller-constant self-attestation;
* mandatory **identity pins** (fixture / tape / source-manifest SHA256, 64-hex)
  are required in both expected and observed identity and must match;
* a **scope declaration** is required: a claim with no ``requires`` set is FAIL;
* every slot's ``raw_word -> effective`` is *recomputed* with the pure decoder
  (illegal word or inconsistent op/arg/effective = FAIL);
* ``provenance == DIRECT`` requires a bound ``direct_source``; fabricated
  DIRECT (or a ``reconstructed`` slot claiming DIRECT) = OPEN/FAIL;
* gate records require a complete preimage *and* a legal outcome; an
  **untriggered record with no outcome is OPEN** (the §53 hole);
* budget requires an **attempts ledger** whose ``1..N`` ordinals reconcile with
  ``total_steps`` and fetch count;
* **dynamic release is validated against release evidence, independent of the
  gate-trigger count** — no longer inferred from triggers;
* admission = **full PASS only**; OPEN / CONDITIONAL / NOT_REACHED never admit.

Pure: imports only the pure decoder (``effective_execution``) and the stdlib.
Never imports ``asm_core`` / ``bases`` and never calls the engine: zero step.
"""
from __future__ import annotations

import re

import effective_execution as ee

# ---- failure-code vocabulary (aligned to §53 checker + gate-fix additions) ----
IDENTITY_MISMATCH = "IDENTITY_MISMATCH"
EMPTY_CONTRACT = "EMPTY_CONTRACT"
IDENTITY_CONTRACT_UNBOUND = "IDENTITY_CONTRACT_UNBOUND"
SCHEMA_INVALID_OR_DUPLICATE_KEY = "SCHEMA_INVALID_OR_DUPLICATE_KEY"
ILLEGAL_WORD = "ILLEGAL_WORD"
RAW_EFFECTIVE_INCONSISTENT = "RAW_EFFECTIVE_INCONSISTENT"
REQUIRED_OBSERVATION_ABSENT = "REQUIRED_OBSERVATION_ABSENT"
FABRICATED_DIRECT = "FABRICATED_DIRECT"
DERIVED_AS_DIRECT = "DERIVED_AS_DIRECT"
NATIVE_SUFFIX_OR_BOUNDARY_MISMATCH = "NATIVE_SUFFIX_OR_BOUNDARY_MISMATCH"
HASH_MISMATCH = "HASH_MISMATCH"
FORGED_OUTCOME = "FORGED_OUTCOME"
ILLEGAL_OUTCOME = "ILLEGAL_OUTCOME"
OPPORTUNITY_COUNT_MISMATCH = "OPPORTUNITY_COUNT_MISMATCH"
NO_SCOPE = "NO_SCOPE"
BUDGET_ABSENT = "BUDGET_ABSENT"
ATTEMPTS_ABSENT = "ATTEMPTS_ABSENT"
BUDGET_OR_CURSOR_VIOLATION = "BUDGET_OR_CURSOR_VIOLATION"
COUNT_INCONSISTENT = "COUNT_INCONSISTENT"
CLAIM_WITHOUT_EVIDENCE = "CLAIM_WITHOUT_EVIDENCE"

# Mandatory identity pins. These are source/fixture/tape identities, not caller
# constants: they must be real 64-hex digests (see ``_HEX64``).
MANDATORY_IDENTITY_KEYS = (
    "task_id", "schema_version",
    "fixture_sha256", "tape_sha256", "source_manifest_sha256",
)
_HEX64 = re.compile(r"^[0-9a-f]{64}$")
_HEX_PIN_KEYS = ("fixture_sha256", "tape_sha256", "source_manifest_sha256")

CORE_SLOT_FIELDS = (
    "runnable_index", "eligible_at_turn", "raw_word", "raw_op", "raw_arg",
    "effective_word", "effective_op", "effective_arg", "pc_pre", "ptr_pre",
    "reg_pre", "child_pre", "pc_post", "ptr_post", "reg_post", "outcome",
    "provenance",
)
PROVENANCE_ENUM = frozenset({"DIRECT", "DERIVED", "UNKNOWN", "NOT_APPLICABLE"})
LEGAL_GATE_OUTCOMES = frozenset({"BLOCKED", "SAME_VALUE", "CHANGED", "NO_TRIGGER"})
GATE_PREIMAGE_FIELDS = ("state48_before", "digest", "trigger", "address", "value")

# Frozen envelope (contract budgets). Same numbers; now enforced *before* charge
# in ``budget_gate`` too, but the checker also re-derives from the ledger.
TOTAL_STEP_CAP = 128
PER_ARM_STEP_CAP = 16
MAX_ARMS = 8
FETCH_CAP = 81


def _f(code, status, detail):
    return {"code": code, "status": status, "detail": detail}


# ---- scope --------------------------------------------------------------------

def check_scope(evidence: dict) -> tuple:
    """Require a concrete scope declaration. Returns (findings, requires).

    ``requires`` is the set of evidence categories the claim obliges the bundle
    to contain (e.g. ``slots``, ``gate``, ``streams``). An empty/absent scope is
    FAIL: a bundle that claims nothing cannot be a complete PASS.
    """
    out = []
    scope = evidence.get("scope")
    if not isinstance(scope, dict) or not scope.get("claim"):
        out.append(_f(NO_SCOPE, "FAIL",
                      "missing scope{claim,requires}; a bundle must declare what it claims"))
        return out, set()
    req = scope.get("requires")
    if not isinstance(req, dict) or not req:
        out.append(_f(NO_SCOPE, "FAIL", "scope.requires empty; nothing is obliged"))
        return out, set()
    requires = {k for k, v in req.items() if v}
    return out, requires


# ---- identity -----------------------------------------------------------------

def check_identity(identity: dict, expected: dict) -> list:
    """Strict identity binding. Empty expected = FAIL; pins must match & be hex."""
    out = []
    if not expected:
        out.append(_f(EMPTY_CONTRACT, "FAIL",
                      "empty expected identity: caller-constant self-attestation refused"))
        return out
    missing_expected = [k for k in MANDATORY_IDENTITY_KEYS if k not in expected]
    if missing_expected:
        out.append(_f(IDENTITY_CONTRACT_UNBOUND, "FAIL",
                      f"expected contract missing mandatory pins {missing_expected}"))
        return out
    for k in _HEX_PIN_KEYS:
        if not (isinstance(expected[k], str) and _HEX64.match(expected[k])):
            out.append(_f(IDENTITY_CONTRACT_UNBOUND, "FAIL",
                          f"expected[{k!r}] is not a 64-hex digest: {expected[k]!r}"))
    for k in MANDATORY_IDENTITY_KEYS:
        if k not in identity:
            out.append(_f(IDENTITY_MISMATCH, "FAIL", f"identity missing pin {k!r}"))
        elif identity[k] != expected[k]:
            out.append(_f(IDENTITY_MISMATCH, "FAIL",
                          f"identity[{k!r}] {identity[k]!r} != expected {expected[k]!r}"))
    if not any(f["status"] == "FAIL" for f in out):
        out.append(_f("IDENTITY", "PASS", "mandatory identity pins bound and matched"))
    return out


# ---- slots --------------------------------------------------------------------

def _check_one_slot(idx, s, seen, dup, findings):
    key = (s.get("run_id"), s.get("arm"), s.get("tick"), s.get("uid"))
    if None in key:
        findings.append(_f(SCHEMA_INVALID_OR_DUPLICATE_KEY, "FAIL",
                           f"slot[{idx}] incomplete key {key}"))
        return
    if key in seen:
        dup.append(key)
    seen.add(key)

    missing = [fld for fld in CORE_SLOT_FIELDS if fld not in s]
    if missing:
        findings.append(_f(REQUIRED_OBSERVATION_ABSENT, "OPEN",
                           f"slot {key} missing {missing[:6]}"))
        # cannot fully validate arithmetic without the word fields
    # --- raw word legality + recomputation ---
    raw = s.get("raw_word")
    if raw is not None:
        try:
            ee.validate_word(raw)
        except ee.DecodeError as exc:
            findings.append(_f(ILLEGAL_WORD, "FAIL", f"slot {key} raw_word: {exc}"))
            raw = None
        if raw is not None:
            op, raw_arg = ee.decode_raw(raw)
            dec = ee.decode_effective(raw)
            if s.get("raw_op") != op or s.get("raw_arg") != raw_arg:
                findings.append(_f(RAW_EFFECTIVE_INCONSISTENT, "FAIL",
                                   f"slot {key} raw_op/arg != decode({raw}) = ({op},{raw_arg})"))
            if s.get("effective_op") != dec["op"]:
                findings.append(_f(RAW_EFFECTIVE_INCONSISTENT, "FAIL",
                                   f"slot {key} effective_op != {dec['op']}"))
            if s.get("effective_word") != dec["effective_word"]:
                findings.append(_f(RAW_EFFECTIVE_INCONSISTENT, "FAIL",
                                   f"slot {key} effective_word != {dec['effective_word']}"))
            if s.get("effective_arg") != dec["effective_arg"]:
                findings.append(_f(RAW_EFFECTIVE_INCONSISTENT, "FAIL",
                                   f"slot {key} effective_arg != {dec['effective_arg']}"))
            if "native_stream" in s and s.get("native_stream") != ee.native_stream(op):
                findings.append(_f(NATIVE_SUFFIX_OR_BOUNDARY_MISMATCH, "FAIL",
                                   f"slot {key} native_stream != {ee.native_stream(op)}"))

    prov = s.get("provenance")
    if prov not in PROVENANCE_ENUM:
        findings.append(_f(SCHEMA_INVALID_OR_DUPLICATE_KEY, "FAIL",
                           f"slot {key} illegal provenance {prov!r}"))
    elif prov == "UNKNOWN":
        findings.append(_f(REQUIRED_OBSERVATION_ABSENT, "OPEN",
                           f"slot {key} provenance UNKNOWN (cannot be a passing observation)"))
    elif prov == "DIRECT":
        if s.get("reconstructed"):
            findings.append(_f(DERIVED_AS_DIRECT, "FAIL",
                               f"slot {key} reconstructed value asserted DIRECT"))
        src = s.get("direct_source")
        if not src:
            findings.append(_f(FABRICATED_DIRECT, "OPEN",
                               f"slot {key} DIRECT without a bound direct_source"))
    elif prov == "DERIVED" and s.get("claimed_direct"):
        findings.append(_f(DERIVED_AS_DIRECT, "FAIL",
                           f"slot {key} DERIVED asserted as direct"))


def check_slots(slots: list, requires: set) -> list:
    out = []
    if not slots:
        if "slots" in requires:
            out.append(_f(REQUIRED_OBSERVATION_ABSENT, "OPEN",
                          "scope requires slots but bundle has none"))
        return out
    seen, dup = set(), []
    for idx, s in enumerate(slots):
        _check_one_slot(idx, s, seen, dup, out)
    if dup:
        out.append(_f(SCHEMA_INVALID_OR_DUPLICATE_KEY, "FAIL",
                      f"duplicate slot keys {dup[:5]}"))
    return out


# ---- gate records -------------------------------------------------------------

def check_gate_records(records: list, requires: set, opportunities) -> dict:
    findings = []
    if not records:
        if "gate" in requires:
            findings.append(_f(REQUIRED_OBSERVATION_ABSENT, "OPEN",
                               "scope requires gate records but bundle has none"))
        return {"findings": findings, "triggered": 0, "admitted_complete": False}
    if "gate" in requires and opportunities is None:
        findings.append(_f(OPPORTUNITY_COUNT_MISMATCH, "OPEN",
                           "scope claims gate but does not declare opportunity count"))
    if opportunities is not None and len(records) != opportunities:
        findings.append(_f(OPPORTUNITY_COUNT_MISMATCH, "FAIL",
                           f"{len(records)} gate records != declared {opportunities} opportunities"))

    triggered = 0
    for idx, g in enumerate(records):
        missing = [fld for fld in GATE_PREIMAGE_FIELDS if g.get(fld) is None]
        if missing:
            findings.append(_f(REQUIRED_OBSERVATION_ABSENT, "OPEN",
                               f"gate[{idx}] missing preimage fields {missing[:6]}"))
            continue
        state48 = g["state48_before"]
        try:
            f = ee.gate_fields(state48)
        except ValueError as exc:
            findings.append(_f(ILLEGAL_WORD, "FAIL", f"gate[{idx}] bad state48: {exc}"))
            continue
        if g["digest"] != f["digest"]:
            findings.append(_f(HASH_MISMATCH, "FAIL", f"gate[{idx}] digest != recompute"))
        if bool(g["trigger"]) != f["trigger"]:
            findings.append(_f(NATIVE_SUFFIX_OR_BOUNDARY_MISMATCH, "FAIL",
                               f"gate[{idx}] trigger != recompute"))
        if g["address"] != f["address"]:
            findings.append(_f(NATIVE_SUFFIX_OR_BOUNDARY_MISMATCH, "FAIL",
                               f"gate[{idx}] address != recompute"))
        if g["value"] != f["value"]:
            findings.append(_f(NATIVE_SUFFIX_OR_BOUNDARY_MISMATCH, "FAIL",
                               f"gate[{idx}] value != recompute"))

        outcome = g.get("outcome")
        if f["trigger"]:
            triggered += 1
            if outcome is None:
                findings.append(_f(REQUIRED_OBSERVATION_ABSENT, "OPEN",
                                   f"gate[{idx}] triggered but outcome unrecorded"))
            elif outcome == "NO_TRIGGER":
                findings.append(_f(FORGED_OUTCOME, "FAIL",
                                   f"gate[{idx}] trigger True but outcome NO_TRIGGER"))
            elif outcome not in LEGAL_GATE_OUTCOMES:
                findings.append(_f(ILLEGAL_OUTCOME, "FAIL",
                                   f"gate[{idx}] illegal outcome {outcome!r}"))
            else:
                if outcome == "BLOCKED" and g.get("write_native_ordinal") is not None:
                    findings.append(_f(NATIVE_SUFFIX_OR_BOUNDARY_MISMATCH, "FAIL",
                                       f"gate[{idx}] BLOCKED but wrote"))
                if outcome == "CHANGED" and g.get("write_native_ordinal") is None:
                    findings.append(_f(NATIVE_SUFFIX_OR_BOUNDARY_MISMATCH, "FAIL",
                                       f"gate[{idx}] CHANGED but no write ordinal"))
        else:
            if outcome is None:
                findings.append(_f(REQUIRED_OBSERVATION_ABSENT, "OPEN",
                                   f"gate[{idx}] untriggered and outcome absent (§53 hole)"))
            elif outcome != "NO_TRIGGER":
                findings.append(_f(FORGED_OUTCOME, "FAIL",
                                   f"gate[{idx}] untriggered but outcome {outcome!r}"))

    admitted = not any(fd["status"] in ("FAIL", "OPEN") for fd in findings)
    return {"findings": findings, "triggered": triggered, "admitted_complete": admitted}


# ---- budget + attempts --------------------------------------------------------

def check_budget(evidence: dict) -> list:
    out = []
    b = evidence.get("budgets")
    if not isinstance(b, dict) or not b:
        out.append(_f(BUDGET_ABSENT, "OPEN", "budgets absent; cannot be a complete PASS"))
    else:
        for fld in ("total_steps", "fetches", "arms"):
            if fld not in b:
                out.append(_f(BUDGET_ABSENT, "OPEN", f"budgets missing {fld!r}"))
        total = b.get("total_steps")
        if total is not None and total > TOTAL_STEP_CAP:
            out.append(_f(BUDGET_OR_CURSOR_VIOLATION, "FAIL",
                          f"total_steps {total} > cap {TOTAL_STEP_CAP}"))
        fetches = b.get("fetches")
        if fetches is not None and fetches > FETCH_CAP:
            out.append(_f(BUDGET_OR_CURSOR_VIOLATION, "FAIL",
                          f"fetches {fetches} > cap {FETCH_CAP}"))
        arms = b.get("arms")
        if arms is not None and arms > MAX_ARMS:
            out.append(_f(BUDGET_OR_CURSOR_VIOLATION, "FAIL", f"arms {arms} > cap {MAX_ARMS}"))
        for arm, n in (b.get("per_arm") or {}).items():
            if n > PER_ARM_STEP_CAP:
                out.append(_f(BUDGET_OR_CURSOR_VIOLATION, "FAIL",
                              f"arm {arm!r} steps {n} > cap {PER_ARM_STEP_CAP}"))

    attempts = evidence.get("attempts")
    if not isinstance(attempts, list) or not attempts:
        out.append(_f(ATTEMPTS_ABSENT, "OPEN", "attempts ledger absent"))
        return out
    ords = [a.get("attempt_ordinal") for a in attempts]
    if any(o is None for o in ords) or ords != list(range(1, len(attempts) + 1)):
        out.append(_f(BUDGET_OR_CURSOR_VIOLATION, "FAIL",
                      f"attempt ordinals not 1..N: {ords[:8]}"))
    if isinstance(b, dict):
        total = b.get("total_steps")
        if total is not None and total != len(attempts):
            out.append(_f(COUNT_INCONSISTENT, "FAIL",
                          f"total_steps {total} != attempts {len(attempts)}"))
        fetches = b.get("fetches")
        n_fetch = sum(1 for a in attempts if a.get("kind") == "fetch")
        if fetches is not None and fetches != n_fetch:
            out.append(_f(COUNT_INCONSISTENT, "FAIL",
                          f"declared fetches {fetches} != fetch attempts {n_fetch}"))
    return out


# ---- status claims (dynamic release INDEPENDENT of trigger) --------------------

def check_status_claims(evidence: dict, gate_triggered: int) -> list:
    out = []
    notes = evidence.get("status_notes") or {}
    releases = evidence.get("releases") or []
    for key, val in notes.items():
        if not (isinstance(val, str) and val.upper() == "PASS"):
            continue
        low = key.lower()
        if "release" in low:
            # dynamic release is a distinct transition from a gate trigger; a PASS
            # claim requires release evidence, never inferred from trigger count
            if not releases:
                out.append(_f(CLAIM_WITHOUT_EVIDENCE, "OPEN",
                              f"release PASS claimed ({key!r}) but no release evidence"))
        elif "gate" in low or "order" in low or "sequence" in low:
            if gate_triggered == 0:
                out.append(_f(CLAIM_WITHOUT_EVIDENCE, "OPEN",
                              f"gate-order PASS claimed ({key!r}) with 0 triggers"))
    return out


# ---- streams ------------------------------------------------------------------

def check_streams(streams: dict, requires: set) -> list:
    out = []
    if "streams" in requires and not streams:
        out.append(_f(REQUIRED_OBSERVATION_ABSENT, "OPEN",
                      "scope requires stream suffix but streams empty"))
        return out
    for name, s in (streams or {}).items():
        before = s.get("before_len")
        after = s.get("after")
        suffix = s.get("endpoint_suffix")
        if not isinstance(before, int) or not isinstance(after, list) or not isinstance(suffix, list):
            out.append(_f(REQUIRED_OBSERVATION_ABSENT, "OPEN",
                          f"stream {name!r} malformed"))
            continue
        if before < 0 or before > len(after):
            out.append(_f(NATIVE_SUFFIX_OR_BOUNDARY_MISMATCH, "FAIL",
                          f"stream {name!r} before_len {before} outside [0,{len(after)}]"))
        elif after[before:] != suffix:
            out.append(_f(NATIVE_SUFFIX_OR_BOUNDARY_MISMATCH, "FAIL",
                          f"stream {name!r} suffix mismatch"))
    return out


# ---- rollup + admission -------------------------------------------------------

def _rollup(findings) -> str:
    st = [f["status"] for f in findings]
    if "FAIL" in st:
        return "FAIL"
    if "OPEN" in st:
        return "OPEN"
    if "NOT_REACHED" in st:
        return "NOT_REACHED"
    if "CONDITIONAL" in st:
        return "CONDITIONAL"
    return "PASS"


def validate_run(evidence: dict, expected_identity: dict) -> dict:
    """Strict full validation. PASS is the only admitting status."""
    scope_findings, requires = check_scope(evidence)
    findings = list(scope_findings)
    findings += check_identity(evidence.get("identity", {}), expected_identity)
    findings += check_slots(evidence.get("slots", []), requires)
    gate = check_gate_records(evidence.get("gate_records", []), requires,
                              evidence.get("gate_opportunities"))
    findings += gate["findings"]
    findings += check_budget(evidence)
    findings += check_status_claims(evidence, gate["triggered"])
    findings += check_streams(evidence.get("streams", {}), requires)
    return {"status": _rollup(findings), "findings": findings, "gate": gate}


def admit(report: dict) -> bool:
    """Admission requires a *complete* PASS; OPEN/NOT_REACHED/CONDITIONAL never admit."""
    return report["status"] == "PASS"


def status_codes(report: dict) -> set:
    return {f["code"] for f in report["findings"]}


# ---- adapters for the real §53 E6 evidence bundle -----------------------------

def validate_old_e6_evidence(evidence_path: str, *, task_id: str = "E6-U1-SEMANTICS") -> dict:
    """Run the strict checker against the real §53 ``evidence.json`` artifact.

    The old bundle predates this contract: it has **no top-level scope**, its
    identity lives under ``summary.identity``, it carries **no attempts ledger**,
    its gate records have **no ``outcome`` field**, and every slot is labelled
    DIRECT without a bound ``direct_source``. The strict checker must therefore
    return FAIL/OPEN, never PASS. This is a pure read of a JSON file (no engine).
    """
    import json
    with open(evidence_path, "r", encoding="utf-8") as fh:
        ev = json.load(fh)
    bundle = {
        "scope": ev.get("scope"),                       # None -> NO_SCOPE FAIL
        "identity": ev.get("identity", {}),             # absent -> empty -> FAIL
        "slots": ev.get("slots", []),                   # absent at top level
        "gate_records": ev.get("gate_records", []),
        "budgets": (ev.get("summary") or {}).get("budget"),
        "attempts": ev.get("attempts"),                 # absent -> OPEN
        "streams": ev.get("streams", {}),
        "status_notes": ev.get("status_notes"),
        "releases": ev.get("releases"),
    }
    # The old bundle stores arms separately; surface its slots/gates for a fair read.
    arms = ev.get("arms") or {}
    flat_slots, flat_gates = [], []
    for _name, arm in arms.items():
        flat_slots.extend(arm.get("slots") or [])
        flat_gates.extend(arm.get("gate_records") or [])
    if not bundle["slots"]:
        bundle["slots"] = flat_slots
    if not bundle["gate_records"]:
        bundle["gate_records"] = flat_gates
    expected = {"task_id": task_id}  # deliberately incomplete: must not self-attest
    report = validate_run(bundle, expected)
    report["old_bundle_summary"] = {
        "has_top_level_scope": ev.get("scope") is not None,
        "has_top_level_identity": "identity" in ev,
        "has_attempts": ev.get("attempts") is not None,
        "gate_records_without_outcome": sum(1 for g in flat_gates if "outcome" not in g),
        "slots_direct_without_source": sum(
            1 for s in flat_slots
            if s.get("provenance") == "DIRECT" and not s.get("direct_source")),
    }
    return report
