"""Reusable evidence checker for E6-U1-SEMANTICS effective-execution runs.

Operates on plain dictionaries (no engine import, no machine step). It enforces
the evidence schema and failure rules of
``science/U1_EFFECTIVE_EXECUTION_CONTRACT.json``:

* identity / profile / MRO / tape / fixture pinning;
* unique slot keys ``(run_id, arm, tick, uid)`` and required-field presence
  (absent -> OPEN, never a silent PASS);
* DIRECT vs DERIVED provenance separation (UNKNOWN never passes);
* gate preimage recomputation and trigger -> write/block consistency;
* append-only suffix discipline on native ledgers;
* a battery of tampering cases (EVIDENCE_NEGATIVES) that must be rejected.

Each finding is machine-readable: ``{code, status, detail}``. Status is one of
PASS / CONDITIONAL / NOT_REACHED / OPEN / FAIL. ``code`` follows the contract's
``failure_rules`` vocabulary.
"""
from __future__ import annotations

import effective_execution as ee

# ---- failure codes (contract evidence_schema.failure_rules) -------------------
IDENTITY_MISMATCH = "IDENTITY_MISMATCH"
SCHEMA_INVALID_OR_DUPLICATE_KEY = "SCHEMA_INVALID_OR_DUPLICATE_KEY"
BUDGET_OR_CURSOR_VIOLATION = "BUDGET_OR_CURSOR_VIOLATION"
NATIVE_SUFFIX_OR_BOUNDARY_MISMATCH = "NATIVE_SUFFIX_OR_BOUNDARY_MISMATCH"
HASH_MISMATCH = "HASH_MISMATCH"
REQUIRED_OBSERVATION_ABSENT = "REQUIRED_OBSERVATION_ABSENT"
PATH_NOT_EXERCISED = "PATH_NOT_EXERCISED"
PARTIAL_EXCEPTION = "PARTIAL_EXCEPTION"
DERIVED_AS_DIRECT = "DERIVED_AS_DIRECT"

FAIL_STOP = "FAIL_STOP"
# Core required slot fields (subset of contract slot_fields that a completed
# normal slot must expose as DIRECT observations).
CORE_SLOT_FIELDS = (
    "runnable_index", "eligible_at_turn", "raw_word", "raw_op", "raw_arg",
    "effective_word", "effective_op", "effective_arg", "native_stream",
    "pc_pre", "ptr_pre", "reg_pre", "child_pre", "pc_post", "ptr_post",
    "reg_post", "outcome", "provenance",
)
PROVENANCE_ENUM = frozenset({"DIRECT", "DERIVED", "UNKNOWN", "NOT_APPLICABLE"})

# Budget envelope fixed by the contract (science/U1_EFFECTIVE_EXECUTION_CONTRACT.json
# budgets.Codex): <=128 total step attempts, <=16 per arm, <=8 arms, <=81 fetches.
TOTAL_STEP_CAP = 128
PER_ARM_STEP_CAP = 16
MAX_ARMS = 8
FETCH_CAP = 81


def _finding(code, status, detail):
    return {"code": code, "status": status, "detail": detail}


def check_identity(identity: dict, expected: dict) -> list:
    """Verify pinned identity fields. Missing/inequal -> FAIL_STOP findings."""
    out = []
    for key, want in expected.items():
        if key not in identity:
            out.append(_finding(IDENTITY_MISMATCH, "FAIL", f"identity missing {key!r}"))
            continue
        got = identity[key]
        if got != want:
            out.append(_finding(IDENTITY_MISMATCH, "FAIL",
                                f"identity {key!r}: {got!r} != expected {want!r}"))
    if not out:
        out.append(_finding("IDENTITY", "PASS", "all pinned identity fields match"))
    return out


def check_slots(slots: list) -> list:
    """Unique keys + required fields + provenance enum + no DERIVED-as-DIRECT."""
    out = []
    seen = set()
    dup = []
    missing = []
    bad_prov = []
    unknown = []
    for idx, s in enumerate(slots):
        key = (s.get("run_id"), s.get("arm"), s.get("tick"), s.get("uid"))
        if None in key:
            out.append(_finding(SCHEMA_INVALID_OR_DUPLICATE_KEY, "FAIL",
                                f"slot[{idx}] incomplete key {key}"))
            continue
        if key in seen:
            dup.append(key)
        seen.add(key)
        for f in CORE_SLOT_FIELDS:
            if f not in s:
                missing.append((key, f))
        prov = s.get("provenance")
        if prov not in PROVENANCE_ENUM:
            bad_prov.append((key, prov))
        elif prov == "DERIVED" and s.get("claimed_direct"):
            out.append(_finding(DERIVED_AS_DIRECT, "FAIL",
                                f"slot {key} DERIVED value asserted as direct"))
        elif prov == "UNKNOWN":
            # "unknown never a passing observation" — cannot count as complete
            unknown.append(key)
            out.append(_finding(REQUIRED_OBSERVATION_ABSENT, "OPEN",
                                f"slot {key} provenance UNKNOWN"))
    if dup:
        out.append(_finding(SCHEMA_INVALID_OR_DUPLICATE_KEY, "FAIL",
                            f"duplicate slot keys: {dup[:5]}"))
    if missing:
        out.append(_finding(REQUIRED_OBSERVATION_ABSENT, "OPEN",
                            f"{len(missing)} required fields absent, e.g. {missing[:5]}"))
    if bad_prov:
        out.append(_finding(SCHEMA_INVALID_OR_DUPLICATE_KEY, "FAIL",
                            f"illegal provenance labels: {bad_prov[:5]}"))
    if not (dup or missing or bad_prov or unknown):
        out.append(_finding("SLOT_SCHEMA", "PASS", f"{len(slots)} unique, complete slots"))
    return out


def check_gate_records(gate_records: list) -> dict:
    """Recompute each gate preimage; verify consistency and outcome/e evidence.

    Returns {findings, triggered, changed, blocked, untriggered, mismatch}.
    """
    findings = []
    mismatch = 0
    triggered = changed = blocked = untriggered = 0
    for idx, g in enumerate(gate_records):
        state48 = g.get("state48_before")
        if state48 is None:
            findings.append(_finding(REQUIRED_OBSERVATION_ABSENT, "OPEN",
                                     f"gate[{idx}] missing state48_before (preimage)"))
            continue
        f = ee.gate_fields(state48)
        if g.get("digest") is not None and g["digest"] != f["digest"]:
            mismatch += 1
            findings.append(_finding(HASH_MISMATCH, "FAIL",
                                     f"gate[{idx}] digest recompute != recorded"))
        if g.get("trigger") is not None and bool(g["trigger"]) != f["trigger"]:
            mismatch += 1
            findings.append(_finding(NATIVE_SUFFIX_OR_BOUNDARY_MISMATCH, "FAIL",
                                     f"gate[{idx}] trigger disagree"))
        if g.get("address") is not None and g["address"] != f["address"]:
            mismatch += 1
            findings.append(_finding(NATIVE_SUFFIX_OR_BOUNDARY_MISMATCH, "FAIL",
                                     f"gate[{idx}] address disagree"))
        if g.get("value") is not None and g["value"] != f["value"]:
            mismatch += 1
            findings.append(_finding(NATIVE_SUFFIX_OR_BOUNDARY_MISMATCH, "FAIL",
                                     f"gate[{idx}] value disagree"))
        if not f["trigger"]:
            untriggered += 1
            if g.get("outcome") not in (None, "NO_TRIGGER"):
                mismatch += 1
                findings.append(_finding(NATIVE_SUFFIX_OR_BOUNDARY_MISMATCH, "FAIL",
                                         f"gate[{idx}] untriggered but outcome {g.get('outcome')!r}"))
            continue
        triggered += 1
        outcome = g.get("outcome")
        if outcome == "BLOCKED":
            blocked += 1
            if g.get("write_native_ordinal") is not None:
                findings.append(_finding(NATIVE_SUFFIX_OR_BOUNDARY_MISMATCH, "FAIL",
                                         f"gate[{idx}] BLOCKED but also wrote"))
        elif outcome in ("CHANGED", "SAME_VALUE"):
            changed += 1
            if outcome == "CHANGED" and g.get("write_native_ordinal") is None:
                findings.append(_finding(NATIVE_SUFFIX_OR_BOUNDARY_MISMATCH, "FAIL",
                                         f"gate[{idx}] CHANGED but no write ordinal"))
        elif outcome is None:
            findings.append(_finding(REQUIRED_OBSERVATION_ABSENT, "OPEN",
                                     f"gate[{idx}] triggered but outcome unrecorded"))
    if mismatch == 0 and not any(fd["status"] in ("FAIL", "OPEN") for fd in findings):
        findings.append(_finding("GATE_PREIMAGE", "PASS",
                                 f"triggered={triggered} blocked={blocked} "
                                 f"changed={changed} untriggered={untriggered}"))
    return {"findings": findings, "triggered": triggered, "blocked": blocked,
            "changed": changed, "untriggered": untriggered, "mismatch": mismatch}


def check_suffix(before_len: int, after: list, endpoint_suffix: list) -> list:
    """Append-only ledger: after[before_len:] must equal the recorded suffix."""
    out = []
    if before_len < 0 or before_len > len(after):
        out.append(_finding(NATIVE_SUFFIX_OR_BOUNDARY_MISMATCH, "FAIL",
                            f"before_len {before_len} outside [0,{len(after)}]"))
        return out
    got = after[before_len:]
    if got != endpoint_suffix:
        out.append(_finding(NATIVE_SUFFIX_OR_BOUNDARY_MISMATCH, "FAIL",
                            "ledger suffix does not match endpoint native ledger"))
    else:
        out.append(_finding("SUFFIX", "PASS", f"suffix length {len(got)} reconciled"))
    return out


def check_budget(evidence: dict, *, total_cap: int = TOTAL_STEP_CAP,
                 per_arm_cap: int = PER_ARM_STEP_CAP, max_arms: int = MAX_ARMS,
                 fetch_cap: int = FETCH_CAP) -> list:
    """Reject over-budget step counts / cursors / fetches / arm counts.

    Reads optional ``evidence['budgets']`` = {total_steps, per_arm:{arm:n},
    fetches, arms} and ``evidence['attempts']`` = list of attempt dicts with
    ``attempt_ordinal``/``tick`` for cursor monotonicity. Absent -> nothing to
    check (the caller's fixture simply declares none). Present and exceeding
    the frozen envelope -> FAIL (BUDGET_OR_CURSOR_VIOLATION).
    """
    out = []
    b = evidence.get("budgets")
    if b:
        total = b.get("total_steps")
        if total is not None and total > total_cap:
            out.append(_finding(BUDGET_OR_CURSOR_VIOLATION, "FAIL",
                                f"total_steps {total} > cap {total_cap}"))
        fetches = b.get("fetches")
        if fetches is not None and fetches > fetch_cap:
            out.append(_finding(BUDGET_OR_CURSOR_VIOLATION, "FAIL",
                                f"fetches {fetches} > cap {fetch_cap}"))
        arms = b.get("arms")
        if arms is not None and arms > max_arms:
            out.append(_finding(BUDGET_OR_CURSOR_VIOLATION, "FAIL",
                                f"arms {arms} > cap {max_arms}"))
        per_arm = b.get("per_arm") or {}
        for arm, n in per_arm.items():
            if n > per_arm_cap:
                out.append(_finding(BUDGET_OR_CURSOR_VIOLATION, "FAIL",
                                    f"arm {arm!r} steps {n} > cap {per_arm_cap}"))
    attempts = evidence.get("attempts")
    if attempts:
        last = None
        for a in attempts:
            cur = a.get("attempt_ordinal")
            if cur is not None:
                if last is not None and cur <= last:
                    out.append(_finding(BUDGET_OR_CURSOR_VIOLATION, "FAIL",
                                        f"attempt ordinal not increasing: {cur} <= {last}"))
                last = cur
    if not out and (b or attempts):
        out.append(_finding("BUDGET", "PASS", "within frozen step/fetch/arm envelope"))
    return out


def check_status_claims(evidence: dict, gate: dict) -> list:
    """A 'dynamic release'/'gate-order' PASS claim with zero gate triggers is
    NOT obtainable evidence: downgrade to OPEN (never a silent PASS)."""
    out = []
    notes = evidence.get("status_notes") or {}
    triggered = gate.get("triggered", 0)
    claims = {k: v for k, v in notes.items()
              if isinstance(v, str) and v.upper() == "PASS"}
    if claims and triggered == 0:
        out.append(_finding(REQUIRED_OBSERVATION_ABSENT, "OPEN",
                            f"PASS claim without gate trigger: {sorted(claims)}"))
    return out


def _rollup(findings) -> str:
    statuses = [f["status"] for f in findings]
    if "FAIL" in statuses:
        return "FAIL"
    if "OPEN" in statuses:
        return "OPEN"
    if "NOT_REACHED" in statuses:
        return "NOT_REACHED"
    if "CONDITIONAL" in statuses:
        return "CONDITIONAL"
    return "PASS"


def validate_run(evidence: dict, expected_identity: dict) -> dict:
    """Run the full validation over one evidence bundle.

    ``evidence`` keys: identity, slots, gate_records, streams
    (``{name: {before_len, after, endpoint_suffix}}``), status_notes.
    Returns {status, findings, gate}.
    """
    findings = []
    findings += check_identity(evidence.get("identity", {}), expected_identity)
    findings += check_slots(evidence.get("slots", []))
    findings += check_budget(evidence)
    gate = check_gate_records(evidence.get("gate_records", []))
    findings += gate["findings"]
    findings += check_status_claims(evidence, gate)
    for name, s in (evidence.get("streams") or {}).items():
        findings += check_suffix(s["before_len"], s["after"], s["endpoint_suffix"])
    return {"status": _rollup(findings), "findings": findings, "gate": gate}


def is_rejected(report: dict) -> bool:
    """A tampered bundle is 'rejected' iff validation yields FAIL or OPEN."""
    return report["status"] in ("FAIL", "OPEN")


# ---- tamper battery (EVIDENCE_NEGATIVES) --------------------------------------

def _good_bundle():
    """A minimal self-consistent bundle used as the negative-test baseline."""
    word = ee.decode_effective("2101")
    slot = {
        "run_id": "neg", "arm": "A", "tick": 0, "uid": 0,
        "runnable_index": 0, "eligible_at_turn": True, "raw_word": "2101",
        "raw_op": word["op"], "raw_arg": word["raw_arg"],
        "effective_word": word["effective_word"], "effective_op": word["op"],
        "effective_arg": word["effective_arg"], "native_stream": word["native_stream"],
        "pc_pre": 1, "ptr_pre": 0, "reg_pre": 0, "child_pre": -1,
        "pc_post": 3, "ptr_post": 0, "reg_post": 0, "outcome": "SUCCESS",
        "provenance": "DIRECT",
    }
    ident = {"schema_version": "1", "task_id": "E6-U1-SEMANTICS", "arm": "A"}
    return {"identity": ident, "slots": [slot], "gate_records": [], "streams": {}}


def negative_battery(expected_identity: dict) -> dict:
    """Apply each tamper and report whether the checker rejects it."""
    import copy
    results = {}

    def run(name, mutate):
        b = _good_bundle()
        b["identity"].update({k: expected_identity.get(k) for k in expected_identity})
        mutate(b)
        rep = validate_run(b, expected_identity)
        results[name] = {"rejected": is_rejected(rep), "status": rep["status"]}

    # baseline must NOT be rejected
    run("baseline_good", lambda b: None)

    def dup(b):
        b["slots"].append(copy.deepcopy(b["slots"][0]))
    run("duplicate_slot", dup)

    def miss(b):
        del b["slots"][0]["reg_post"]
    run("missing_field", miss)

    def wrong_sha(b):
        # gate preimage all-zero; recorded digest is arbitrary -> recompute mismatch
        b["gate_records"].append({"state48_before": [0] * 48, "digest": "00" * 32,
                                  "trigger": True, "address": 0, "value": 0})
    run("wrong_gate_digest", wrong_sha)

    def inflate(b):
        s = copy.deepcopy(b["slots"][0]); s["tick"] = 1
        b["slots"].append(s); b["slots"].append(copy.deepcopy(s))  # duplicate key
    run("inflation_duplicate", inflate)

    def false_release(b):
        # claimed PASS with no gate trigger/stream evidence -> must not pass silently
        b["status_notes"] = {"actual_dynamic_release": "PASS"}
    run("false_dynamic_release", false_release)

    def cursor(b):
        b["budgets"] = {"total_steps": 999}
    run("over_budget", cursor)

    def partial(b):
        b["slots"][0]["provenance"] = "DERIVED"; b["slots"][0]["claimed_direct"] = True
    run("derived_as_direct", partial)

    def profile(b):
        b["identity"]["task_id"] = "WRONG-TASK"
    run("identity_mismatch", profile)

    return results
