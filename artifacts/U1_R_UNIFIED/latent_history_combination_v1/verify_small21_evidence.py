#!/usr/bin/env python3
"""Read-only extraction/verification of archived CLR-1 21-step evidence.

No transition is executed. Reconstructs complete candidate checkpoints from
archived event images, verifies digests, T5 read/delta causal isolation,
metadata correction, and derived unobserved-state equality evidence.
"""
if not __debug__:
    raise RuntimeError("assertions required; do not use -O")
import hashlib
import json
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[2]
RESULT = HERE / "small_validation_21_result.json"


def canon(v):
    return json.dumps(v, separators=(",", ":"), sort_keys=True).encode()


def make_checkpoint(image):
    payload = canon(image)
    return (b'{"image":' + payload + b',"sha256":"' +
            hashlib.sha256(payload).hexdigest().encode() + b'"}')


def delta_keys(ev):
    return {(int(k[0]), int(k[1])) for k, _h, _x in ev["delta"]}


def offered_reads(ev, actor, address):
    for rel in ev["offered"]:
        if rel["actor"] == actor and rel["address"] == address:
            return {(int(k[0]), int(k[1])) for k, _v in rel["reads"]}
    raise AssertionError(("offered not found", actor, address))


def main():
    sys.path.insert(0, str(ROOT / "bases/U1-R/src"))
    from u1r import state as st
    from u1r import combination_v1 as clr

    raw = RESULT.read_bytes()
    result_sha = hashlib.sha256(raw).hexdigest()
    data = json.loads(raw)
    assert data["state"] == "PASS_SMALL_VALIDATION_21"
    assert data["total_calls"] == 21
    assert len(data["events"]) >= 14

    # Extract complete T5 candidate checkpoints from archived event images.
    ev1 = data["events"]["T5_candidate"][0]
    ev2 = data["events"]["T5_candidate"][1]
    ck1 = make_checkpoint(ev1["image"])
    ck2 = make_checkpoint(ev2["image"])
    w1 = clr.restore_clr1(ck1)
    w2 = clr.restore_clr1(ck2)
    d1, d2 = data["states"]["T5_candidate_digests"]
    assert w1.digest() == d1 == ev1["after"]
    assert w2.digest() == d2 == ev2["after"]
    assert data["states"]["T7_restored_after_digest"] == d2
    assert w1.base.credit == 28435 and w2.base.credit == 28447
    assert w2.base.rows[0][st.M + 0] == 2

    (HERE / "small_validation_21_t5_after_step1_checkpoint.json").write_bytes(ck1 + b"\n")
    (HERE / "small_validation_21_t5_final_checkpoint.json").write_bytes(ck2 + b"\n")

    # T5 causal isolation from archived event data only.
    c_delta2 = delta_keys(ev2)
    l_ev2 = data["events"]["T5_legacy"][1]
    l_delta2 = delta_keys(l_ev2)
    c_reads = offered_reads(ev2, 0, 48)
    l_reads = offered_reads(l_ev2, 0, 48)
    c_inter = sorted([list(k) for k in (c_delta2 & c_reads)])
    l_inter = sorted([list(k) for k in (l_delta2 & l_reads)])
    assert c_inter == [[0, 9]]
    assert l_inter == []
    assert [r["kind"] for r in ev2["accepted"]] == ["WRITE"]
    assert [r["kind"] for r in l_ev2["accepted"]] == []
    assert ev2["relation_changes"] == [[[0, 9], 0, 2]]
    assert l_ev2["relation_changes"] == []
    assert ev2["image"] == data["events"]["T7_restored_event"]["image"]

    # T4 legacy fields that were recorded but not individually asserted.
    t4_leg = data["events"]["T4_legacy"][0]
    t4_leg_img = t4_leg["image"]
    t4_leg_credit = t4_leg_img["base"]["credit"]
    t4_leg_status = t4_leg["status"]
    assert t4_leg_status == "COMMIT"
    assert t4_leg_credit == 35379

    # Unobserved states: runner asserted state/credit equality to observed
    # reference; archived observed checkpoints are their complete equal state.
    # Label provenance explicitly as derived equality, not raw separate capture.
    unobs = {
        "schema": "u1r-clr1-unobserved-derived-evidence-v1",
        "provenance": "Not raw-captured as separate files by the frozen 21-step runner; runner asserted step1/step2 complete CLR1World digest and credit equality to T5 candidate observed reference. Because equality held in the run, the archived T5 checkpoints are the identical complete states.",
        "provenance_boundary": "Derived equality, not independent second capture; future runs should save unobserved states directly.",
        "step1": {"checkpoint_sha256": hashlib.sha256(ck1).hexdigest(), "digest": d1},
        "step2": {"checkpoint_sha256": hashlib.sha256(ck2).hexdigest(), "digest": d2},
        "checkpoint_files": ["small_validation_21_t5_after_step1_checkpoint.json",
                             "small_validation_21_t5_final_checkpoint.json"],
    }
    (HERE / "small_validation_21_unobserved_derived_checkpoints.json").write_text(
        json.dumps(unobs, sort_keys=True, indent=2) + "\n")

    meta = {
        "schema": "u1r-clr1-result-metadata-correction-v1",
        "original_result": "small_validation_21_result.json",
        "original_result_sha256": result_sha,
        "original_boundary_stale": data["boundary"],
        "original_prereg_sha256": data["prereg_sha256"],
        "corrected_boundary": "Actual fixed 21-transition candidate/legacy run completed on 2026-12-23 with PASS_SMALL_VALIDATION_21; no natural run; T8 25,880 old-domain run not executed. Original result boundary sentence was copied from exact v3 stale v2/zero-transition text and is superseded by this correction without altering the signed result file.",
        "note": "Original result JSON SHA remains immutable; this addendum corrects metadata wording only. The exact v3 prereg remained the execution-binding prereg SHA 6e1d0850...",
    }
    (HERE / "small_validation_21_metadata_correction.json").write_text(
        json.dumps(meta, sort_keys=True, indent=2) + "\n")

    ver = {
        "schema": "u1r-clr1-small21-evidence-verification-v1",
        "result_sha256": result_sha,
        "verified_without_transition": True,
        "checkpoint_extraction": {
            "step1_checkpoint_sha256": hashlib.sha256(ck1).hexdigest(),
            "step2_checkpoint_sha256": hashlib.sha256(ck2).hexdigest(),
            "step1_digest": d1, "step2_digest": d2,
            "restore_exact": True,
            "step2_A_cell0": 2,
            "T7_restored_event_image_equal": True,
        },
        "T5_causal_isolation": {
            "candidate_reads_delta_intersection": c_inter,
            "legacy_reads_delta_intersection": l_inter,
            "candidate_accepted_kinds": [r["kind"] for r in ev2["accepted"]],
            "legacy_accepted_kinds": [r["kind"] for r in l_ev2["accepted"]],
            "candidate_relation_changes": ev2["relation_changes"],
            "legacy_relation_changes": l_ev2["relation_changes"],
        },
        "T4_not_pre_asserted_legacy_fields": {
            "status": t4_leg_status, "credit_after": t4_leg_credit,
            "matches_expected_symmetric_legacy": True,
        },
        "unobserved_states": unobs,
        "metadata_correction": meta,
    }
    (HERE / "small_validation_21_evidence_verification.json").write_text(
        json.dumps(ver, sort_keys=True, indent=2) + "\n")
    print(json.dumps(ver, sort_keys=True, indent=2))


if __name__ == "__main__":
    main()
