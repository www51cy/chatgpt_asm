#!/usr/bin/env python3
"""Static structural validator for the C U1 phase-state contract.

This validator does NOT run the machine and never edits the contract. It checks
structural identity (source paths/blobs/symbols), the 41-stage index, the field
classification, and performs *targeted* checks for the eight D-adjudicated
BLOCKERs. For an unresolved BLOCKER it reports OPEN with a revision
recommendation instead of forcing green.

Exit code is 0 when the validator itself ran; that is NOT a claim that the
contract is complete. The machine-readable ``status`` field distinguishes
``STRUCTURAL_PASS`` from ``CONDITIONAL_OPEN``.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import pathlib
import re
import sys

EXPECTED_IDS = [
    "C0.init", "C0.law", "C0.local", "C0.mix", "C0.encode",
    "C1.ttl", "C1.order",
    "C2.batch", "C2.explore", "C2.entry", "C2.key", "C2.fullkey",
    "C2.block", "C2.gate", "C2.veto",
    "C3.slot", "C3.fetch", "C3.normalize", "C3.dispatch", "C3.invalid",
    "C4.next", "C4.branch", "C4.read", "C4.load", "C4.halt",
    "C5.reuse", "C5.alloc",
    "C6.write", "C6.live_child",
    "C7.trace", "C7.consume", "C7.wrap",
    "C8.seal", "C8.snapshot",
    "C9.step", "C9.exception", "C9.run", "C9.observe", "C9.capture",
    "C9.restore", "C9.delta",
]

# D independent admission audit verdicts (science/U1_FUTURE_STATE_CLOSURE_AUDIT.md §2).
D_VERDICT = {
    "C0.init": "BLOCKER", "C0.law": "PASS", "C0.local": "BLOCKER",
    "C0.mix": "PASS", "C0.encode": "PASS", "C1.ttl": "PASS",
    "C1.order": "CONDITIONAL", "C2.batch": "CONDITIONAL",
    "C2.explore": "CONDITIONAL", "C2.entry": "CONDITIONAL",
    "C2.key": "PASS", "C2.fullkey": "PASS", "C2.block": "PASS",
    "C2.gate": "PASS", "C2.veto": "CONDITIONAL", "C3.slot": "PASS",
    "C3.fetch": "CONDITIONAL", "C3.normalize": "PASS",
    "C3.dispatch": "PASS", "C3.invalid": "CONDITIONAL", "C4.next": "PASS",
    "C4.branch": "PASS", "C4.read": "CONDITIONAL", "C4.load": "CONDITIONAL",
    "C4.halt": "CONDITIONAL", "C5.reuse": "PASS", "C5.alloc": "CONDITIONAL",
    "C6.write": "BLOCKER", "C6.live_child": "BLOCKER", "C7.trace": "CONDITIONAL",
    "C7.consume": "PASS", "C7.wrap": "PASS", "C8.seal": "BLOCKER",
    "C8.snapshot": "PASS", "C9.step": "PASS", "C9.exception": "CONDITIONAL",
    "C9.run": "PASS", "C9.observe": "CONDITIONAL", "C9.capture": "BLOCKER",
    "C9.restore": "BLOCKER", "C9.delta": "BLOCKER",
}

REQUIRED_STAGE_FIELDS = (
    "id", "stage", "after", "source", "symbol", "call_path",
    "read_set", "write_set", "guards", "outputs",
)
CLASSIFICATION_KEYS = (
    "X_dyn", "X_api", "Y_future_control", "Y_identity", "Y_records",
    "inert", "UNKNOWN",
)


def git_blob_sha(path):
    data = path.read_bytes()
    return hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest()


def _refs(stage):
    yield "stage", stage
    for key in ("read_set", "write_set"):
        for entry in stage.get(key) or []:
            yield key, entry


def _field_names(stage, key):
    return [e.get("field") for e in (stage.get(key) or []) if isinstance(e, dict)]


def delta_evidence(root):
    """Static evidence for C9.delta: production cross-checks AND regression tests.

    Returns a dict with ``production_guards``, ``test_evidence``, and ``ok`` (both
    present). Kept module-level so tests can feed synthetic roots with
    independent correct/wrong samples.
    """
    root = pathlib.Path(root)
    inc = root / "engineering/interfaces/incremental_checkpoint.py"
    code = inc.read_text() if inc.exists() else ""
    prod = {
        "runid": ('manifest["run_id"]' in code or "manifest.get(\"run_id\")" in code
                  or "manifest['run_id']" in code or "manifest.get('run_id')" in code),
        "rows": ("row count disagrees" in code or
                 re.search(r"rows\s*!=\s*item\[.rows.\]", code) is not None),
        "endpoints": ("endpoints disagree" in code or
                      re.search(r"pair\s*!=\s*\(", code) is not None),
        "ordinals": "ordinals are not contiguous" in code,
        "final": ("current_next_tick" in code and "reconstructed" in code.lower()),
    }
    prod_ok = all(prod.values())

    tfile = root / "engineering/interfaces/test_incremental_checkpoint.py"
    tcode = tfile.read_text() if tfile.exists() else ""
    test = {
        "runid": "run_id" in tcode and "ManifestMetadataTamperTests" in tcode,
        "endpoints": "endpoints disagree" in tcode,
        "rows": "row count disagrees" in tcode,
        "multi_group": ("multi_group" in tcode or "multi-group" in tcode)
                       and "replay_from_manifest" in tcode,
    }
    test_ok = all(test.values())
    return {"production_guards": prod, "test_evidence": test,
            "ok": bool(prod_ok and test_ok)}


def validate(contract, root):
    root = pathlib.Path(root)
    checks = []

    def check(name, ok, detail, status=None):
        checks.append({
            "check": name,
            "status": status or ("PASS" if ok else "OPEN"),
            "ok": bool(ok),
            "detail": detail,
        })

    stages = contract.get("stages") or []
    ids = [s.get("id") for s in stages]

    # 1. 41 unique IDs match expected set
    ids_ok = ids == EXPECTED_IDS and len(set(ids)) == len(ids)
    check("stage_ids_41_unique_in_order", ids_ok,
          {"count": len(ids), "unique": len(set(ids)),
           "missing": sorted(set(EXPECTED_IDS) - set(ids)),
           "extra": sorted(set(ids) - set(EXPECTED_IDS))})

    # 2. required fields per stage
    missing_fields = []
    for s in stages:
        for f in REQUIRED_STAGE_FIELDS:
            if f not in s:
                missing_fields.append([s.get("id"), f])
    check("required_stage_fields_present", not missing_fields,
          {"missing": missing_fields})

    # 3. every field ref is complete: a dict with a source that carries BOTH a
    # path and a git blob. A missing path/blob is recorded, never skipped.
    incomplete_refs = []
    for s in stages:
        for kind, entry in _refs(s):
            if kind == "stage":
                src = s.get("source")
                if not isinstance(src, dict) or not src.get("path") or not src.get("blob"):
                    incomplete_refs.append([s.get("id"), "stage", "missing_source_path_or_blob"])
                continue
            if not isinstance(entry, dict):
                incomplete_refs.append([s.get("id"), kind, "field_ref_not_dict"])
                continue
            src = entry.get("source")
            if not isinstance(src, dict):
                incomplete_refs.append([s.get("id"), kind, entry.get("field")])
                continue
            if not src.get("path"):
                incomplete_refs.append([s.get("id"), kind, entry.get("field"), "no_path"])
            if not src.get("blob"):
                incomplete_refs.append([s.get("id"), kind, entry.get("field"), "no_blob"])
    check("source_refs_complete", not incomplete_refs, {"incomplete": incomplete_refs})

    # 4. source identity: path exists, git blob matches (no silent skip on a
    # missing path -- it is recorded as missing, not continued past).
    missing_paths, blob_mismatch, ref_total = [], [], 0
    paths = set()
    for s in stages:
        for kind, entry in _refs(s):
            if not isinstance(entry, dict) or kind == "stage":
                continue
            src = entry.get("source") or {}
            p = src.get("path")
            ref_total += 1
            if p is None:
                missing_paths.append(entry.get("field"))
                continue
            paths.add(p)
            fp = root / p
            if not fp.exists():
                missing_paths.append(p)
                continue
            expected = src.get("blob")
            if expected and git_blob_sha(fp) != expected:
                blob_mismatch.append({"path": p, "expected": expected,
                                      "actual": git_blob_sha(fp)})
    # 4a. every referenced source path resolves on disk (independent of pins).
    check("source_refs_resolve", not missing_paths,
          {"total_refs": ref_total, "unique_paths": len(paths),
           "missing": sorted(map(str, set(missing_paths)))})
    # 4b. every referenced source blob still matches the pinned git blob.
    # A resolved path can still fail this after an authorized source edit: the
    # contract pins pre-fix bytes, so an engineering fix to the pinned file shows
    # up here as a stale pin the contract owner must re-pin. Reported, never
    # forced green (and never bound to a specific path -- C may re-pin any file).
    check("source_refs_identity", not blob_mismatch,
          {"total_refs": ref_total, "unique_paths": len(paths),
           "missing": sorted(map(str, set(missing_paths))),
           "blob_mismatches": blob_mismatch})

    # 5. symbol structure: each referenced symbol must resolve to an actual
    # definition/assignment in the file (``def NAME(`` / ``class NAME`` /
    # ``NAME =``), not merely appear as a substring somewhere.
    def _defined(text, token):
        return bool(
            re.search(r"\bdef\s+%s\s*\(" % re.escape(token), text)
            or re.search(r"\bclass\s+%s\b" % re.escape(token), text)
            or re.search(r"\b%s\s*=" % re.escape(token), text)
        )

    symbol_absent = []
    for s in stages:
        for kind, entry in _refs(s):
            if not isinstance(entry, dict) or kind == "stage":
                continue
            sym, src = entry.get("symbol"), entry.get("source") or {}
            p = src.get("path")
            if not sym or not p or not (root / p).exists():
                continue
            token = sym.split(".")[-1]
            if not _defined((root / p).read_text(errors="replace"), token):
                symbol_absent.append({"symbol": sym, "path": p})
    seen = {(d["symbol"], d["path"]) for d in symbol_absent}
    check("symbol_definitions_present", not seen, {"absent": sorted(seen)})

    # 5. field classification covers required categories
    cls = contract.get("classification") or {}
    missing_cls = [k for k in CLASSIFICATION_KEYS if k not in cls]
    check("classification_keys_present", not missing_cls,
          {"missing": missing_cls, "keys": list(cls)})

    by_id = {s.get("id"): s for s in stages}

    # BLOCKER-targeted checks -------------------------------------------------
    # C0.init: write set must be exhaustive or explicitly marked as a summary.
    c0i = by_id.get("C0.init", {})
    c0i_writes = _field_names(c0i, "write_set")
    c0i_text = json.dumps({k: c0i.get(k) for k in ("write_set", "unknown", "guards")},
                          ensure_ascii=False).lower()
    foundational = {"founders", "parent_map", "events", "provenance", "removed",
                    "rng", "alloc_band", "trace", "ledgers"}
    write_blob = " ".join(str(f) for f in c0i_writes).lower()
    misses = [f for f in foundational if f not in write_blob]
    marked_summary = any(t in c0i_text for t in ("summary", "not exhaustive", "未穷尽",
                                                 "transitive", "传递摘要"))
    c0i_ok = not misses or marked_summary
    check("C0_init_write_set_exhaustive_or_summary", c0i_ok,
          {"writes": c0i_writes, "missing_foundational": sorted(misses),
           "marked_summary": marked_summary,
           "note": "Bootstrap __init__ spans all MRO layers; 8 fields are not the "
                   "full write set. Must expand or mark as transitive summary."})

    # C0.local: input class must expose BOTH the strict residue (n mod 2187) AND
    # the bit length b. Residue alone is insufficient: law.local uses (1<<b)*w[i].
    c0l = by_id.get("C0.local", {})
    reads = " ".join(str(f) for f in _field_names(c0l, "read_set"))
    has_residue = bool(re.search(
        r"(n[_ ]?mod[_ ]?2187|n[_ ]?mod[_ ]?3\*\*7|residue|n\s*%\s*2187)", reads, re.I))
    has_bitlen = bool(re.search(r"\b(b|bit_len|bitlength|bit-length)\b", reads, re.I))
    input_class_ok = has_residue and has_bitlen
    check("C0_local_input_class_is_residue_and_bitlen", input_class_ok,
          {"read_fields": _field_names(c0l, "read_set"),
           "has_residue": has_residue, "has_bitlen": has_bitlen,
           "note": "law.local uses (1<<b)*w[i]; sufficient class is (n mod 2187, b). "
                   "Contract must read both residue and bit length, not opaque 'ch'."})

    # C6.write / C8.seal: must read the OLD max_nodes bound AND len(nodes) -- BOTH,
    # not either. A capacity guard reads both the pre-update limit and the current
    # occupancy; recording only one leaves the guard unverifiable.
    def reads_old_max_nodes_and_len_nodes(sid):
        s = by_id.get(sid, {})
        rd = " ".join(str(f) for f in _field_names(s, "read_set"))
        wr = _field_names(s, "write_set")
        reads_max = bool(re.search(r"\bmax_nodes\b", rd))
        reads_len = bool(
            re.search(r"len\s*\(\s*nodes\s*\)", rd)
            or re.search(r"\blen_nodes\b", rd))
        writes_max = any("max_nodes" in str(f) for f in wr)
        ok = reads_max and reads_len
        return ok, {"reads": _field_names(s, "read_set"),
                    "reads_max_nodes": reads_max, "reads_len_nodes": reads_len,
                    "writes": wr, "writes_max_nodes": writes_max}
    ok6, d6 = reads_old_max_nodes_and_len_nodes("C6.write")
    check("C6_write_reads_old_max_nodes_and_len_nodes", ok6, d6)
    ok8, d8 = reads_old_max_nodes_and_len_nodes("C8.seal")
    check("C8_seal_reads_old_max_nodes_and_len_nodes", ok8, d8)

    # C6.live_child: analysis predicates must not be FACT_STATIC direct reads.
    c6lc = by_id.get("C6.live_child", {})
    analysis_fields = {"target.live", "local.runnable", "local.slot_index"}
    bad_evidence = []
    for e in c6lc.get("read_set") or []:
        if isinstance(e, dict) and e.get("field") in analysis_fields \
                and e.get("evidence") == "FACT_STATIC":
            bad_evidence.append(e.get("field"))
    check("C6_live_child_analysis_not_fact_static", not bad_evidence,
          {"misclassified_fact_static": bad_evidence,
           "note": "target.live/runnable/slot_index are analysis predicates, "
                   "not direct Pool WRITE reads."})

    # C9.capture: the guard must be an explicit double negation -- "not stepping
    # AND not ran". The ambiguous phrase "not stepping or ran" is rejected, and
    # both negations must be stated positively so the AND (not OR) is unambiguous.
    c9cap = by_id.get("C9.capture", {})
    guard_text = str(c9cap.get("guards", ""))
    low = guard_text.lower()
    ambiguous = "not stepping or ran" in low
    not_stepping = "not stepping" in low or "not _stepping" in low
    not_ran = "not ran" in low or "not _ran" in low
    capture_ok = (not ambiguous) and not_stepping and not_ran
    check("C9_capture_guard_double_negation", capture_ok,
          {"guards": guard_text, "ambiguous_phrase": ambiguous,
           "states_not_stepping": not_stepping, "states_not_ran": not_ran,
           "note": "Actual code requires NOT stepping AND NOT ran "
                   "(capture_checkpoint raises on either); 'or' is ambiguous."})

    # C9.restore: must declare failure non-atomicity / discard target.
    c9r = by_id.get("C9.restore", {})
    rtext = json.dumps({k: c9r.get(k) for k in ("guards", "outputs", "unknown")},
                       ensure_ascii=False).lower()
    declares = any(t in rtext for t in ("rollback", "atomic", "discard", "not restored",
                                        "partial", "非原子", "不回滚", "丢弃"))
    check("C9_restore_declares_failure_semantics", declares,
          {"guards": c9r.get("guards"),
           "note": "restore mutates pool.__dict__ then runs post-checks; failure "
                   "does not roll back. Must declare 'discard target on failure'."})

    # C9.delta: PASS is bound to ACTUAL test evidence, not a code string heuristic
    # alone. The production replay must cross-check manifest run_id / segment
    # endpoints / row counts / final boundary, AND the regression test file must
    # carry the tamper tests asserting those specific guard messages (including
    # the multi-group replay case). A string in production code is not enough.
    ev = delta_evidence(root)
    check("C9_delta_replay_checks_manifest_semantics", ev["ok"],
          {"production_guards": ev["production_guards"],
           "test_evidence": ev["test_evidence"],
           "note": "PASS requires both the production cross-checks and the actual "
                   "tamper/multi-group regression tests asserting their messages."})

    blockers = [cid for cid in EXPECTED_IDS if D_VERDICT.get(cid) == "BLOCKER"]
    open_checks = [c["check"] for c in checks if c["status"] == "OPEN"]
    source_repoint_required = sorted({m["path"] for m in blob_mismatch})

    # Per-stage acceptance matrix: D verdict + which structural checks touch it.
    check_to_stage = {
        "C0_init_write_set_exhaustive_or_summary": "C0.init",
        "C0_local_input_class_is_residue_and_bitlen": "C0.local",
        "C6_write_reads_old_max_nodes_and_len_nodes": "C6.write",
        "C6_live_child_analysis_not_fact_static": "C6.live_child",
        "C8_seal_reads_old_max_nodes_and_len_nodes": "C8.seal",
        "C9_capture_guard_double_negation": "C9.capture",
        "C9_restore_declares_failure_semantics": "C9.restore",
        "C9_delta_replay_checks_manifest_semantics": "C9.delta",
    }
    opens_by_stage = {}
    for c in checks:
        sid = check_to_stage.get(c["check"])
        if sid:
            opens_by_stage.setdefault(sid, []).append(c["status"])
    acceptance_matrix = [
        {
            "id": sid,
            "d_verdict": D_VERDICT.get(sid),
            "targeted_check": "OPEN" if "OPEN" in opens_by_stage.get(sid, []) else
                              ("PASS" if sid in opens_by_stage else "none"),
        }
        for sid in EXPECTED_IDS
    ]

    status = "STRUCTURAL_PASS" if not open_checks else "CONDITIONAL_OPEN"
    return {
        "contract_path": str(contract.get("_path", "")),
        "contract_version": contract.get("contract_version"),
        "input_head": contract.get("input_head"),
        "stage_count": len(stages),
        "blockers": blockers,
        "source_repoint_required": source_repoint_required,
        "checks": checks,
        "open_checks": open_checks,
        "acceptance_matrix": acceptance_matrix,
        "status": status,
        "note": "Static structural validation only; no machine run, no semantic "
                "completeness proof. OPEN checks require C revision or, for "
                "C9.delta, an engineering manifest-check fix.",
    }


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--contract", default="science/U1_PHASE_STATE_CONTRACT.json")
    ap.add_argument("--root", default=".")
    ap.add_argument("--out", default=None)
    args = ap.parse_args(argv)
    contract = json.loads(pathlib.Path(args.contract).read_text(encoding="utf-8"))
    contract["_path"] = args.contract
    report = validate(contract, args.root)
    text = json.dumps(report, ensure_ascii=False, indent=2)
    if args.out:
        pathlib.Path(args.out).write_text(text + "\n", encoding="utf-8")
    print(text)
    print("\nSUMMARY status=%s stages=%d blockers=%d open_checks=%d" % (
        report["status"], report["stage_count"], len(report["blockers"]),
        len(report["open_checks"])), file=sys.stderr)
    for c in report["checks"]:
        mark = "PASS" if c["status"] == "PASS" else "OPEN"
        print("  [%s] %s" % (mark, c["check"]), file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
