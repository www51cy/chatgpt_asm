#!/usr/bin/env python3
"""C9.restore / C9.capture engineering boundary fixtures (real BootstrapPool).

Two D-adjudicated BLOCKERs are demonstrated against the real frozen machine:

C9.capture rejection matrix -- capture is accepted only on a fresh pool between
ticks; it is refused while _stepping (mid-tick) and after a failed tick (_ran),
and refused for an empty run_id.

C9.restore failure-after-mutation -- restore_checkpoint mutates pool.__dict__
and only THEN runs post-checks (profile_record / cursor). A checkpoint whose
pool_state is tampered on a profile-bearing field (capacity) passes the
pre-mutation target-profile check, mutates the target, then fails the
post-mutation profile check. The target is therefore left in the mutated
(discarded) state: restore is non-atomic and does not roll back.

All results are ENGINEERING_FIXTURE evidence.
"""
from __future__ import annotations

import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[3]
BASE = ROOT / "bases/U1/G14J"
for entry in (ROOT / "engineering/interfaces", BASE, BASE / "source"):
    sys.path.insert(0, str(entry))

from asm_core.bootstrap import BootstrapPool  # noqa: E402
from checkpoint import capture_checkpoint, restore_checkpoint  # noqa: E402
from incremental_checkpoint import checkpoint_sha256  # noqa: E402

STATE = "0" * 48
TAPE = "乙丙丁甲" * 20


def build():
    return BootstrapPool(STATE, capacity=3, budget=len(TAPE), ttl=20000,
                         input_tape=TAPE, input_law="historical")


def capture_matrix():
    outcomes = {}
    pool = build()  # fresh, next_tick == 0
    try:
        capture_checkpoint(pool, run_id="fresh")
    except Exception as exc:  # noqa: BLE001
        outcomes["fresh_between_ticks"] = "REFUSED:%s" % type(exc).__name__
    else:
        outcomes["fresh_between_ticks"] = "ACCEPTED"

    pool.step(0)
    pool._stepping = True
    try:
        capture_checkpoint(pool, run_id="stepping")
    except Exception as exc:  # noqa: BLE001
        outcomes["while_stepping"] = "REFUSED:%s" % type(exc).__name__
    else:
        outcomes["while_stepping"] = "ACCEPTED"
    pool._stepping = False

    pool._ran = True
    try:
        capture_checkpoint(pool, run_id="ran")
    except Exception as exc:  # noqa: BLE001
        outcomes["after_failed_tick_ran"] = "REFUSED:%s" % type(exc).__name__
    else:
        outcomes["after_failed_tick_ran"] = "ACCEPTED"
    pool._ran = False

    try:
        capture_checkpoint(pool, run_id="")
    except Exception as exc:  # noqa: BLE001
        outcomes["empty_run_id"] = "REFUSED:%s" % type(exc).__name__
    else:
        outcomes["empty_run_id"] = "ACCEPTED"

    ok = (outcomes["fresh_between_ticks"] == "ACCEPTED"
          and outcomes["while_stepping"].startswith("REFUSED")
          and outcomes["after_failed_tick_ran"].startswith("REFUSED")
          and outcomes["empty_run_id"].startswith("REFUSED"))
    return {"status": "PASS" if ok else "FAIL", "outcomes": outcomes}


def restore_failure_after_mutation():
    source = build()
    for tick in range(5):
        source.step(tick)
    checkpoint = capture_checkpoint(source, run_id="restore-fam")
    payload = checkpoint["payload"]
    # pool_state is a type-tagged dict: {"__asm_type__": "dict", "items": [[k,v],...]}.
    items = payload["pool_state"]["items"]
    cap_index = next(i for i, (k, _) in enumerate(items) if k == "capacity")
    original_capacity = items[cap_index][1]

    tampered = json.loads(json.dumps(checkpoint))  # deep copy
    tampered_items = tampered["payload"]["pool_state"]["items"]
    tampered_items[cap_index][1] = original_capacity + 1
    tampered["sha256"] = checkpoint_sha256(tampered["payload"])

    target = build()
    fresh_capacity = target.capacity
    raised = None
    try:
        restore_checkpoint(target, tampered)
    except Exception as exc:  # noqa: BLE001 - expected post-mutation failure
        raised = "%s: %s" % (type(exc).__name__, exc)
    mutated_after = target.capacity
    cursor_after = target._next_tick
    # Failure happened after mutation: target carries the tampered capacity, not
    # the fresh default, and its cursor reached the checkpoint boundary. There is
    # no rollback -- the caller must discard the target.
    discarded = (mutated_after == original_capacity + 1
                 and cursor_after == payload["next_tick"]
                 and fresh_capacity != mutated_after)
    ok = bool(raised) and discarded
    return {
        "status": "PASS" if ok else "FAIL",
        "raised": raised,
        "fresh_capacity": fresh_capacity,
        "tampered_capacity": original_capacity + 1,
        "target_capacity_after_failure": mutated_after,
        "target_next_tick_after_failure": cursor_after,
        "atomic_rollback": not discarded,
        "declared_semantics": "non-atomic restore; discard target on failure",
    }


def main():
    results = {
        "C9_capture_rejection_matrix": capture_matrix(),
        "C9_restore_failure_after_mutation": restore_failure_after_mutation(),
    }
    overall = "PASS" if all(r["status"] == "PASS" for r in results.values()) else "FAIL"
    report = {"fixture": "ENGINEERING_FIXTURE",
              "profile": "U1/G14-J/historical-bootstrap-path-b",
              "checks": results, "overall": overall}
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0 if overall == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
