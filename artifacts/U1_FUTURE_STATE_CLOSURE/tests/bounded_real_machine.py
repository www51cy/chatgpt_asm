#!/usr/bin/env python3
"""Bounded engineering tests on the real frozen U1 G14-J BootstrapPool.

Scope (decisions/U1_FUTURE_STATE_CLOSURE.md sec.27 step 4): fixed initial state,
fixed tape and config; no-observer vs PhaseObserverMixin pairing with per-tick
full-state equality; complete checkpoint capture/restore and incremental seal
replay; step-boundary recoverability; post-tick capture refusal matrix; TTL
deletion before/after restore; continuation/interrupt homomorphism. The observer
must not extra-fetch, advance RNG, or modify physics (asserted by full-state and
RNG-state equality each tick).

Budget: every arm is far below 1000 ticks; total engine steps are counted and
must stay below 10000. Results are ENGINEERING_FIXTURE evidence, not physics.

Run from the repository root:
    PYTHONPATH=engineering/interfaces:engineering/observation:bases/U1/G14J:bases/U1/G14J/source \
        python3 artifacts/U1_FUTURE_STATE_CLOSURE/tests/bounded_real_machine.py
"""
from __future__ import annotations

import json
import pathlib
import sys
import tempfile

ROOT = pathlib.Path(__file__).resolve().parents[3]
BASE = ROOT / "bases/U1/G14J"
for entry in (ROOT / "engineering/interfaces",
              ROOT / "engineering/observation",
              BASE, BASE / "source"):
    sys.path.insert(0, str(entry))

from asm_core.bootstrap import BootstrapPool  # noqa: E402
from phase_observer import PhaseObserverMixin, PHASES, attach_phase_sink, detach_phase_sink  # noqa: E402
from checkpoint import capture_checkpoint, restore_checkpoint, verify_checkpoint  # noqa: E402
from incremental_checkpoint import IncrementalCheckpointWriter, replay_from_manifest  # noqa: E402

STATE = "0" * 48
DYNAMIC_TAPE = "乙丙丁甲" * 100          # 400 trits, default ttl: stable occupancy
TTL_TAPE = "乙丙丁甲" * 100              # 400 trits, ttl=20: deletions at tick 20
TTL = 20

STEPS = {"count": 0}


class ObservedBootstrap(PhaseObserverMixin, BootstrapPool):
    pass


def build(tape, ttl, observer=False):
    cls = ObservedBootstrap if observer else BootstrapPool
    STEPS["count"] += 0
    return cls(STATE, capacity=3, budget=len(tape), ttl=ttl,
               input_tape=tape, input_law="historical")


def state_of(pool):
    nodes = {uid: tuple(getattr(n, f) for f in n.__slots__)
             for uid, n in pool.nodes.items()}
    snapshot = {}
    for key, value in vars(pool).items():
        if key == "nodes":
            snapshot[key] = nodes
        elif key == "rng":
            snapshot[key] = value.getstate()
        elif key == "step_fn":
            snapshot[key] = (value.__module__, value.__qualname__)
        else:
            snapshot[key] = value
    return snapshot


def equal_state(a, b):
    if set(a) != set(b):
        return False, "attribute set differs"
    for key in a:
        if a[key] != b[key]:
            return False, f"attribute {key!r} differs"
    return True, ""


def arm_noninterference():
    control = build(DYNAMIC_TAPE, 20000, observer=False)
    observed = build(DYNAMIC_TAPE, 20000, observer=True)
    calls = []
    attach_phase_sink(observed, lambda pool, tick, phase: calls.append((tick, phase)))
    try:
        for tick in range(300):
            control.step(tick)
            observed.step(tick)
            STEPS["count"] += 2
            ok, why = equal_state(state_of(control), state_of(observed))
            if not ok:
                return {"status": "FAIL", "tick": tick, "reason": why}
    finally:
        detach_phase_sink(observed)
    expected = [(t, p) for t in range(300) for p in PHASES]
    phases_ok = calls == expected
    no_extra_attrs = set(vars(control)) == set(vars(observed))
    ok, why = equal_state(state_of(control), state_of(observed))
    return {
        "status": "PASS" if (ok and phases_ok and no_extra_attrs) else "FAIL",
        "ticks": 300,
        "phase_callbacks": len(calls),
        "phase_sequence_ok": phases_ok,
        "no_extra_instance_attrs": no_extra_attrs,
        "final_state_equal": ok,
        "final_reason": why,
    }


def arm_checkpoint_continuation():
    source = build(DYNAMIC_TAPE, 20000)
    for tick in range(300):
        source.step(tick)
        STEPS["count"] += 1
    checkpoint = capture_checkpoint(source, run_id="bounded-continuation")
    boundary = verify_checkpoint(checkpoint)["next_tick"]
    restored = build(DYNAMIC_TAPE, 20000)
    restore_checkpoint(restored, checkpoint)
    ok, why = equal_state(state_of(source), state_of(restored))
    if not ok:
        return {"status": "FAIL", "stage": "restore", "reason": why}
    for tick in range(300, 400):
        source.step(tick)
        restored.step(tick)
        STEPS["count"] += 2
        ok, why = equal_state(state_of(source), state_of(restored))
        if not ok:
            return {"status": "FAIL", "stage": "continuation", "tick": tick, "reason": why}
    return {"status": "PASS", "boundary_next_tick": boundary,
            "continuation_ticks": 100, "homomorphism": True}


def arm_incremental_seal():
    source = build(DYNAMIC_TAPE, 20000)
    with tempfile.TemporaryDirectory() as tmp:
        out = pathlib.Path(tmp) / "inc"
        writer = IncrementalCheckpointWriter(out, checkpoint_every=40, flush_every=1)
        writer.start(source, run_id="bounded-seal")
        for tick in range(120):
            source.step(tick)
            STEPS["count"] += 1
            if (tick + 1) % 40 == 0:
                writer.record(source)
        writer.close()
        rebuilt = replay_from_manifest(out, checkpoint_index=0)
        expected = capture_checkpoint(source, run_id="bounded-seal")
        replay_ok = verify_checkpoint(rebuilt) == verify_checkpoint(expected)
        restored = build(DYNAMIC_TAPE, 20000)
        restore_checkpoint(restored, rebuilt)
        ok, why = equal_state(state_of(source), state_of(restored))
        manifest = json.loads((out / "manifest.json").read_text())
        return {
            "status": "PASS" if (replay_ok and ok) else "FAIL",
            "checkpoints": [c["next_tick"] for c in manifest["checkpoints"]],
            "segments": [(s["from_next_tick"], s["to_next_tick"]) for s in manifest["segments"]],
            "replay_equals_full_checkpoint": replay_ok,
            "restored_state_equal": ok,
            "reason": why,
        }


def arm_post_tick_refusal():
    # The engine sets _stepping=True in step() and clears it only in step()'s
    # finally, AFTER _step returns. The post_tick sink therefore fires while the
    # tick is still in progress, so capture from ANY phase sink (post_tick
    # included) is refused. The only capturable boundary is after step() returns.
    pool = build(DYNAMIC_TAPE, 20000, observer=True)
    outcomes = {}

    def sink(p, tick, phase):
        try:
            capture_checkpoint(p, run_id="probe-%s" % phase)
        except Exception as exc:  # noqa: BLE001 - record refusal reason
            outcomes[phase] = "REFUSED:%s" % type(exc).__name__
        else:
            outcomes[phase] = "ACCEPTED"

    attach_phase_sink(pool, sink)
    try:
        for tick in range(3):
            pool.step(tick)
            STEPS["count"] += 1
    finally:
        detach_phase_sink(pool)
    sink_all_refused = all(outcomes.get(p, "MISSING").startswith("REFUSED")
                           for p in PHASES)

    # Capturing at genuine step boundaries (after step returns) must succeed.
    boundary = build(DYNAMIC_TAPE, 20000)
    boundary_ok = []
    for tick in range(3):
        boundary.step(tick)
        STEPS["count"] += 1
        try:
            capture_checkpoint(boundary, run_id="boundary-%d" % tick)
        except Exception:  # noqa: BLE001
            boundary_ok.append(False)
        else:
            boundary_ok.append(True)
    ok = sink_all_refused and all(boundary_ok)
    return {"status": "PASS" if ok else "FAIL",
            "phase_sink_outcomes": outcomes,
            "all_phase_sink_capture_refused": sink_all_refused,
            "step_boundary_capture_ok": boundary_ok}


def arm_ttl_before_after_restore():
    source = build(TTL_TAPE, TTL)
    for tick in range(10):
        source.step(tick)
        STEPS["count"] += 1
    checkpoint = capture_checkpoint(source, run_id="bounded-ttl")
    restored = build(TTL_TAPE, TTL)
    restore_checkpoint(restored, checkpoint)
    for tick in range(10, 21):
        source.step(tick)
        restored.step(tick)
        STEPS["count"] += 2
        ok, why = equal_state(state_of(source), state_of(restored))
        if not ok:
            return {"status": "FAIL", "tick": tick, "reason": why}
    removed_match = source.removed == restored.removed
    ttl_fired = len(source.removed) > 0
    return {
        "status": "PASS" if (removed_match and ttl_fired) else "FAIL",
        "removed": source.removed,
        "ttl_deletion_occurred": ttl_fired,
        "removed_equal_after_restore": removed_match,
        "nodes_remaining": len(source.nodes),
    }


def main():
    results = {
        "noninterference": arm_noninterference(),
        "checkpoint_continuation": arm_checkpoint_continuation(),
        "incremental_seal": arm_incremental_seal(),
        "post_tick_refusal": arm_post_tick_refusal(),
        "ttl_before_after_restore": arm_ttl_before_after_restore(),
    }
    all_pass = all(r["status"] == "PASS" for r in results.values())
    budget_ok = STEPS["count"] <= 10000
    report = {
        "fixture": "ENGINEERING_FIXTURE",
        "profile": "U1/G14-J/historical-bootstrap-path-b",
        "state": STATE,
        "checks": results,
        "total_engine_steps": STEPS["count"],
        "budget_ok_le_10000": budget_ok,
        "overall": "PASS" if (all_pass and budget_ok) else "FAIL",
    }
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0 if report["overall"] == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
