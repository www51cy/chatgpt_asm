#!/usr/bin/env python3
"""§68 RESULT-RELAY — Codex ONE natural comparison (A-authorized once).

A decision: artifacts/U1_FUTURE_STATE_CLOSURE/result_relay/MANAGER_68.md
prereg:     artifacts/U1_FUTURE_STATE_CLOSURE/result_relay/natural68.json
D audit:    science/RESULT_RELAY/AUDIT.md (LIMITED_ENGINEERING_PASS /
            CUMULATIVE_BUDGET_NOT_CERTIFIED; does NOT authorize this run — A
            makes a separate manager risk decision for one new natural budget).

This is one fresh, independent two-arm comparison from the opening state:
  base      = asm_core.bootstrap.BootstrapPool            (frozen U1 widened)
  candidate = engineering.candidates.u1_result_relay.ResultRelayPool
shared:  the exact sealed §60 repository prefix
         (artifacts/.../register_relative_jump/input/u1_switch_shuffle51042_prefix68488.txt),
         seed 021200211200222202210201111101000121220222101102, blank44,
         capacity=3, ttl=40000, input_law="widened", reference=False.
Each arm <= 68488 actual step attempts; total <= 136976; one invocation.

Rules honoured (MANAGER_68):
  - zero-step preflight FIRST: frozen 119 via verify_base, exact candidate /
    interface / manifest hashes, tape hash+length, actual class/MRO/step_fn/
    profile and blank origin. Any mismatch -> BLOCKED, no machine step.
  - exclusive output dir runs68 (exist_ok=False); old runner never invoked.
  - prepare source before first step; no dynamic smoke.
  - before the candidate arm, the base arm's state/event digests MUST equal the
    sealed §60 base_u1 digest under identical serialization; mismatch -> BLOCKED
    and the candidate arm is not run.
  - source is observed by pure delegation of the instance ``_update_states``
    (exactly one original call per tick); native y / mask / delta are derived
    from the SAME pre-state, no extra fetch, no state mutation. The expected
    post-law is compared to the actual post-state; any mismatch stops the arm.
  - no live / first exception / identity mismatch -> stop; no retry, restore,
    extra smoke, parameter or input search, extension or intervention.
  - failures are preserved (attempt ledger is attempt-before / done-after,
    flushed; partial residue sealed); nothing is overwritten.
  - Codex seals factual evidence only. C interprets, D independently audits,
    A decides. No 9b/10 promotion, no causal claim from counts.

Run from the repository root:
  python3 artifacts/U1_FUTURE_STATE_CLOSURE/result_relay/run_natural68.py --preflight-only
  python3 artifacts/U1_FUTURE_STATE_CLOSURE/result_relay/run_natural68.py
"""
from __future__ import annotations
import gzip
import hashlib
import importlib.util
import json
import os
import sys
import traceback
from pathlib import Path

sys.dont_write_bytecode = True

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
for _p in (ROOT, ROOT / "bases/U1/G14J/source", ROOT / "mathematics",
           ROOT / "engineering/interfaces"):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

PREREG = HERE / "natural68.json"
RUNS = HERE / "runs68"
EVIDENCE = HERE / "evidence"
SEALED_BASE = ROOT / "artifacts/U1_FUTURE_STATE_CLOSURE/register_relative_jump/runs/base_u1/base_u1.json"
CKPT_TICKS = (4096, 16384)
SEALED_COMPARE_KEYS = ("states_hash", "events_hash", "attempts",
                       "last_completed_tick", "n_births", "input_cursor_end",
                       "ledger_sizes")


def enc(x) -> str:
    return json.dumps(x, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def sha_file(p: Path) -> str:
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def ns(pool) -> list:
    return [[getattr(n, k) for k in n.__slots__] for _uid, n in sorted(pool.nodes.items())]


def _load_verify_module():
    spec = importlib.util.spec_from_file_location("verify_g14j_e4i", ROOT / "tools" / "verify_g14j_e4i.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


# ---------------------------------------------------------------- zero-step gate
def do_preflight(pre: dict):
    """Static zero-step identity gate. Raises on any mismatch."""
    r = {"prereg_id": pre["id"], "prereg_status": pre["status"],
         "audit_commit": pre.get("audit_commit"),
         "engineering_commit": pre.get("engineering_commit")}

    tape_path = ROOT / pre["input"]["path"]
    tb = tape_path.read_bytes()
    tape = tb.decode("utf-8")
    r["tape_path"] = str(tape_path.relative_to(ROOT))
    r["tape_sha256"] = hashlib.sha256(tb).hexdigest()
    r["tape_chars"] = len(tape)
    r["tape_utf8_bytes"] = len(tb)
    if r["tape_sha256"] != pre["input"]["sha256"]:
        raise RuntimeError(f"tape SHA mismatch: {r['tape_sha256']}")
    if r["tape_chars"] != pre["input"]["chars"]:
        raise RuntimeError(f"tape char length mismatch: {r['tape_chars']}")
    if r["tape_utf8_bytes"] != pre["input"]["utf8_bytes"]:
        raise RuntimeError(f"tape utf8 byte length mismatch: {r['tape_utf8_bytes']}")

    _load_verify_module().verify_base()
    r["frozen_base_119"] = "PASS"

    cand = pre["candidate_source_sha256"]
    for f, h in cand.items():
        got = sha_file(ROOT / f)
        if got != h:
            raise RuntimeError(f"candidate source SHA drift: {f} {got}")
    r["candidate_source_sha256_verified"] = len(cand)

    ifaces = pre["interfaces_sha256"]
    for f, h in ifaces.items():
        got = sha_file(ROOT / "engineering/interfaces" / f)
        if got != h:
            raise RuntimeError(f"interface SHA drift: {f} {got}")
    r["interfaces_sha256_verified"] = len(ifaces)

    manifest_sha = sha_file(ROOT / "bases/U1/G14J_mirror.sha256")
    if manifest_sha != pre["frozen_manifest_sha256"]:
        raise RuntimeError(f"frozen manifest SHA mismatch: {manifest_sha}")
    r["frozen_manifest_sha256"] = manifest_sha
    return r, tape


def build_and_check_arms(pre: dict, tape: str):
    """Instantiate both fresh arms (zero machine steps) and bind their identity."""
    from asm_core.bootstrap import BootstrapPool
    from asm_core.state import candidate_step as widened_step
    from engineering.candidates.u1_result_relay import (
        ResultRelayPool, relay_step, PROFILE)

    shared = pre["shared"]
    seed = shared["seed"]
    cap, ttl = int(shared["capacity"]), int(shared["ttl"])
    budget = int(pre["budget"]["per_arm_attempts"])
    if (len(tape) != budget or cap != 3 or ttl != 40000
            or pre["budget"]["total_attempts"] != 2 * budget
            or pre["budget"]["invocations"] != 1):
        raise RuntimeError("frozen budget/cap/ttl/tape invariants not met")

    kw = dict(capacity=cap, ttl=ttl, input_tape=tape, budget=budget,
              input_law="widened", reference=False)
    base_pool = BootstrapPool(seed, **kw)
    cand_pool = ResultRelayPool(seed, **kw)

    def arm_id(pool):
        return f"{type(pool).__module__}:{type(pool).__qualname__}"

    def fn_id(fn):
        return f"{getattr(fn, '__module__', '')}:{getattr(fn, '__qualname__', '')}"

    info = {}
    for label, pool, expected in (
            ("base_u1", base_pool, pre["arms"][0]),
            ("candidate_relay", cand_pool, pre["arms"][1])):
        p0 = pool.nodes[min(pool.nodes)]
        prog = list(p0.mem[48:92])
        rec = {
            "class": arm_id(pool),
            "mro": [f"{c.__module__}:{c.__qualname__}" for c in type(pool).mro()],
            "step_fn": fn_id(pool.step_fn),
            "profile": pool.profile_record(),
            "input_law": pool.input_law,
            "reference": pool.reference,
            "budget": pool.budget,
            "capacity": pool.capacity,
            "ttl": pool.ttl,
            "next_tick": pool._next_tick,
            "input_tape_sha256": pool.input_tape_sha256,
            "initial_state": "".join(map(str, pool.initial_state)),
            "initial_state_len": len(pool.initial_state),
            "founder_uid": p0.uid,
            "founder_live": p0.live,
            "program_len": len(prog),
            "program_all_zero": all(x == 0 for x in prog),
            "mem_len": len(p0.mem),
        }
        if rec["class"] != expected["class"]:
            raise RuntimeError(f"{label}: class mismatch {rec['class']}")
        if rec["step_fn"] != expected["step_fn"]:
            raise RuntimeError(f"{label}: step_fn mismatch {rec['step_fn']}")
        if rec["initial_state"] != seed or rec["initial_state_len"] != 48:
            raise RuntimeError(f"{label}: opening state != prereg seed")
        if rec["program_len"] != 44 or not rec["program_all_zero"]:
            raise RuntimeError(f"{label}: opening program is not blank44")
        if rec["mem_len"] != 92:
            raise RuntimeError(f"{label}: memory is not 92 trits")
        if rec["next_tick"] != 0:
            raise RuntimeError(f"{label}: not at opening cursor")
        if rec["input_tape_sha256"] != pre["input"]["sha256"]:
            raise RuntimeError(f"{label}: input tape hash mismatch")
        if rec["input_law"] != "widened" or rec["reference"] is not False:
            raise RuntimeError(f"{label}: law/reference mismatch")
        if rec["budget"] != budget or rec["capacity"] != 3 or rec["ttl"] != 40000:
            raise RuntimeError(f"{label}: budget/cap/ttl mismatch")
        info[label] = rec

    # frozen widened base: exact BootstrapPool MRO; candidate adds one class only
    base_mro = [f"{c.__module__}:{c.__qualname__}" for c in BootstrapPool.__mro__]
    if info["base_u1"]["mro"] != base_mro:
        raise RuntimeError("base MRO != BootstrapPool MRO")
    if info["base_u1"]["step_fn"] != fn_id(widened_step):
        raise RuntimeError("base step_fn != widened candidate_step")
    if [c for c in info["candidate_relay"]["mro"]
            if not c.endswith("ResultRelayPool")] != base_mro:
        raise RuntimeError("candidate MRO minus ResultRelayPool != BootstrapPool MRO")
    if info["candidate_relay"]["step_fn"] != fn_id(relay_step):
        raise RuntimeError("candidate step_fn != relay_step")

    brec, crec = info["base_u1"]["profile"], info["candidate_relay"]["profile"]
    if brec.get("profile") != "historical-bootstrap-path-b" or brec.get("input_law") != "widened":
        raise RuntimeError("base profile != historical-bootstrap-path-b/widened")
    if (crec.get("profile") != PROFILE
            or crec.get("parent_profile") != "historical-bootstrap-path-b"
            or crec.get("input_law") != "widened"
            or crec.get("configuration_matches_defaults") is not False):
        raise RuntimeError("candidate profile binding mismatch")
    return info, base_pool, cand_pool


# -------------------------------------------------------------------- observation
def install_observer(pool, tape: str, kind: str, obs_fh, relay_fh):
    """Pure delegating observation of the instance ``_update_states``.

    Exactly one original call per tick. Pre-state, input char and actual
    post-state are recorded per live UID; native y / mask / delta are derived
    from the SAME pre-state (no extra fetch, no state mutation). The expected
    outcome (base: native; candidate: native+relay) is compared to the actual
    post-state. Returns the mutable stats dict.
    """
    from asm_core.state import candidate_step, unpack, flat

    orig = pool._update_states
    stats = {"kind": kind, "ticks": 0, "live_updates": 0, "mismatch": 0,
             "relay_ticks": 0, "relay_updates": 0}

    def wrapper(t):
        ch = tape[t]
        live = [n for n in pool.nodes.values() if n.live]
        pre = {n.uid: list(n.mem[:48]) for n in live}
        orig(t)  # the one original phase-law call
        rows, tick_mismatch, tick_relay = [], 0, 0
        for n in live:
            p48 = pre[n.uid]
            post = list(n.mem[:48])
            old = unpack(tuple(p48))
            nat = candidate_step(old, ch)
            nat48 = flat(nat)
            y = [nat.base.sec[i][6] for i in range(3)]
            mask = [int(old.base.T[i] == old.rule[i] == 2) for i in range(3)]
            delta = [mask[i] * y[(i + 1) % 3] for i in range(3)]
            if kind == "base":
                exp48 = tuple(nat48)
            else:
                e = list(nat48)
                for i in range(3):
                    e[14 * i + 6] = (y[i] + delta[i]) % 3
                    e[42 + i] = (nat.base.T[i] + delta[i]) % 3
                exp48 = tuple(e)
            ok = (tuple(post) == exp48)
            if not ok:
                tick_mismatch += 1
            if any(mask):
                tick_relay += 1
            rows.append([n.uid, p48, post, y, mask, delta, 1 if ok else 0])
        line = enc([t, ch, rows]) + "\n"
        obs_fh.write(line)
        stats["ticks"] += 1
        stats["live_updates"] += len(live)
        stats["mismatch"] += tick_mismatch
        if tick_relay:
            stats["relay_ticks"] += 1
            stats["relay_updates"] += tick_relay
            relay_fh.write(enc([t, ch,
                                [[r[0], r[3], r[4], r[5], r[6]]
                                 for r in rows if any(r[4])]]) + "\n")
    pool._update_states = wrapper
    return stats


def capture_clean(pool, run_id: str):
    """Checkpoint with the observer instance attribute temporarily detached."""
    from checkpoint import capture_checkpoint
    saved = pool.__dict__.pop("_update_states", None)
    try:
        return capture_checkpoint(pool, run_id=run_id)
    finally:
        if saved is not None:
            pool.__dict__["_update_states"] = saved


# ------------------------------------------------------------------------ arm run
def run_arm(label: str, pool, tape: str, kind: str, budget: int) -> dict:
    from checkpoint import write_checkpoint

    outdir = RUNS / label
    outdir.mkdir(parents=True, exist_ok=False)
    (outdir / "ckpt").mkdir(exist_ok=False)

    entry = {
        "label": label,
        "entry_class": f"{type(pool).__module__}:{type(pool).__qualname__}",
        "mro": [f"{c.__module__}:{c.__qualname__}" for c in type(pool).mro()],
        "step_fn": f"{getattr(pool.step_fn, '__module__', '')}:{getattr(pool.step_fn, '__qualname__', '')}",
        "profile": pool.profile_record(),
        "input_law": pool.input_law, "reference": pool.reference,
        "budget": pool.budget, "capacity": pool.capacity, "ttl": pool.ttl,
        "input_cursor_start": pool._next_tick,
        "input_tape_sha256": pool.input_tape_sha256,
        "one_time_invocation": True,
    }

    attempts_issued = 0
    attempts_done = 0
    last_t = None
    live_node_ticks = 0
    status = "NOT_STARTED"
    failure = None
    checkpoint_ticks = []

    # initial recoverable checkpoint, captured on the fresh arm before any step
    try:
        write_checkpoint(outdir / "ckpt" / "cp_initial.json",
                         capture_clean(pool, run_id=f"{label}@initial"))
        checkpoint_ticks.append(0)
    except Exception as exc:
        failure = {"phase": "initial_checkpoint",
                   "error": f"{type(exc).__name__}: {exc}"}
        status = "CHECKPOINT_FAILED"

    init_len = {k: len(v) for k, v in vars(pool).items() if isinstance(v, list)}
    states_sha = hashlib.sha256()
    obs_sha = hashlib.sha256()
    relay_sha = hashlib.sha256()

    ledger = open(outdir / f"{label}_attempts.jsonl", "w", encoding="utf-8")

    def emit(obj, sync=False):
        ledger.write(enc(obj) + "\n")
        ledger.flush()
        if sync:
            try:
                os.fsync(ledger.fileno())
            except OSError:
                pass

    states_fh = gzip.open(outdir / f"{label}_states.jsonl.gz", "wt", compresslevel=1)
    obs_fh = gzip.open(outdir / f"{label}_observer.jsonl.gz", "wt", compresslevel=1)
    relay_fh = gzip.open(outdir / f"{label}_relay_active.jsonl.gz", "wt", compresslevel=1)

    stats = {"kind": kind, "ticks": 0, "live_updates": 0, "mismatch": 0,
             "relay_ticks": 0, "relay_updates": 0}
    if status == "NOT_STARTED":
        stats = install_observer(pool, tape, kind, obs_fh, relay_fh)
        prev_mismatch = 0
        try:
            for t in range(budget):
                if sum(1 for n in pool.nodes.values() if n.live) == 0:
                    status = "NO_LIVE"
                    break
                attempts_issued += 1
                emit({"event": "attempt", "label": label, "tick": t,
                      "attempt": attempts_issued})
                try:
                    pool.step(t)
                except BaseException as exc:
                    status = "EXCEPTION"
                    failure = {"phase": "step", "tick": t,
                               "attempt": attempts_issued,
                               "error": f"{type(exc).__name__}: {exc}",
                               "traceback": traceback.format_exc()[-4000:]}
                    emit({"event": "failure", "label": label, "tick": t,
                          "attempt": attempts_issued, "error": failure["error"]},
                         sync=True)
                    (outdir / f"{label}_failure_residue.json").write_text(
                        enc({"tick": t, "nodes": ns(pool)}), encoding="utf-8")
                    break
                attempts_done += 1
                last_t = t
                line = enc([t, ns(pool)]) + "\n"
                states_fh.write(line)
                states_sha.update(line.encode("utf-8"))
                live_node_ticks += sum(1 for n in pool.nodes.values() if n.live)
                emit({"event": "done", "label": label, "tick": t,
                      "attempt": attempts_issued}, sync=(t in CKPT_TICKS))
                if stats["mismatch"] > prev_mismatch:
                    prev_mismatch = stats["mismatch"]
                    status = "OBSERVER_MISMATCH"
                    failure = {"phase": "observation", "tick": t,
                               "mismatch_total": stats["mismatch"]}
                    emit({"event": "observer_mismatch", "label": label,
                          "tick": t, "count": stats["mismatch"]}, sync=True)
                    break
                if t in CKPT_TICKS:
                    try:
                        write_checkpoint(outdir / "ckpt" / f"cp_{t}.json",
                                         capture_clean(pool, run_id=f"{label}@{t}"))
                        checkpoint_ticks.append(t)
                    except Exception as exc:
                        status = "CHECKPOINT_FAILED"
                        failure = {"phase": "checkpoint", "tick": t,
                                   "error": f"{type(exc).__name__}: {exc}"}
                        emit({"event": "checkpoint_failure", "label": label,
                              "tick": t, "error": failure["error"]}, sync=True)
                        break
            else:
                status = "BUDGET_COMPLETE"
        finally:
            pool.__dict__.pop("_update_states", None)
            states_fh.close()
            obs_fh.close()
            relay_fh.close()
    else:
        # initial checkpoint failed: nothing stepped, seal empty streams honestly
        for fh in (states_fh, obs_fh, relay_fh):
            fh.close()

    # end recoverable checkpoint (only if the pool is still a valid boundary)
    if not getattr(pool, "_ran", False) and not getattr(pool, "_stepping", False):
        try:
            write_checkpoint(outdir / "ckpt" / "cp_end.json",
                             capture_clean(pool, run_id=f"{label}@end"))
            checkpoint_ticks.append("end")
        except Exception as exc:
            failure = failure or {"phase": "end_checkpoint",
                                  "error": f"{type(exc).__name__}: {exc}"}
            (outdir / f"{label}_end_checkpoint_failure.json").write_text(
                enc(failure), encoding="utf-8")
    else:
        (outdir / f"{label}_end_checkpoint_skipped.json").write_text(
            enc({"ran": getattr(pool, "_ran", None),
                 "stepping": getattr(pool, "_stepping", None),
                 "reason": "pool not a valid boundary after stop"}), encoding="utf-8")

    # native appended ledgers (identical serialization to §60)
    logs = {k: v[init_len.get(k, 0):] for k, v in vars(pool).items() if isinstance(v, list)}
    raw = enc(logs)
    with gzip.open(outdir / f"{label}_events.json.gz", "wt", compresslevel=1) as f:
        f.write(raw)
    events_hash = hashlib.sha256(raw.encode("utf-8")).hexdigest()

    births = [list(e) for e in logs.get("events", [])
              if isinstance(e, (list, tuple)) and e and e[0] == "BIRTH"]

    emit({"event": "arm_end", "label": label, "status": status,
          "attempts_issued": attempts_issued, "attempts_done": attempts_done,
          "last_completed_tick": last_t}, sync=True)
    ledger.close()

    summary = {
        "label": label,
        "entry": entry,
        "status": status,
        "attempts": attempts_done,
        "attempts_issued": attempts_issued,
        "last_completed_tick": last_t,
        "input_cursor_end": pool._next_tick,
        "live_node_ticks": live_node_ticks,
        "states_hash": states_sha.hexdigest(),
        "events_hash": events_hash,
        "births": births,
        "n_births": len(births),
        "fetches": len(logs.get("trace", [])),
        "flow_events": len(logs.get("flow_events", [])),
        "ledger_sizes": {k: len(v) for k, v in logs.items()},
        "checkpoint_ticks": checkpoint_ticks,
        "observer": dict(stats, observer_sha256=obs_sha.hexdigest(),
                         relay_active_sha256=relay_sha.hexdigest()),
        "failure": failure,
        "terminal": ns(pool),
    }
    (outdir / f"{label}.json").write_text(enc(summary), encoding="utf-8")
    print(f"[{label}] status={status} attempts={attempts_done}/{attempts_issued} "
          f"last_tick={last_t} births={len(births)} "
          f"relay_ticks={stats.get('relay_ticks', 0)} "
          f"obs_mismatch={stats.get('mismatch', 0)} "
          f"states_sha={summary['states_hash'][:16]} "
          f"events_sha={events_hash[:16]}", flush=True)
    return summary


def compare_to_sealed(base: dict) -> dict:
    sealed = json.loads(SEALED_BASE.read_text(encoding="utf-8"))
    cmp = {}
    for k in SEALED_COMPARE_KEYS:
        s, a = sealed.get(k), base.get(k)
        cmp[k] = {"sealed": s, "actual": a, "match": s == a}
    cmp["all_match"] = all(v["match"] for v in cmp.values())
    cmp["sealed_path"] = str(SEALED_BASE.relative_to(ROOT))
    cmp["serialization"] = ("§60 identical: enc=json sort_keys separators; "
                            "states=[t,ns(pool)] lines; events=list-attr diff; sha256")
    return cmp


def factual_state_divergence(base_label: str, cand_label: str) -> dict:
    def load(label):
        p = RUNS / label / f"{label}_states.jsonl.gz"
        with gzip.open(p, "rt") as f:
            for line in f:
                yield json.loads(line)

    first_div = None
    diff_ticks = 0
    common = 0
    for (bt, bs), (_ct, cs) in zip(load(base_label), load(cand_label)):
        common += 1
        if bs != cs:
            diff_ticks += 1
            if first_div is None:
                first_div = bt
    return {"common_state_ticks": common,
            "first_state_divergence_tick": first_div,
            "state_diff_ticks": diff_ticks,
            "state_equal_ticks": common - diff_ticks}


def main(argv) -> int:
    preflight_only = "--preflight-only" in argv
    pre = json.loads(PREREG.read_text(encoding="utf-8"))
    budget = int(pre["budget"]["per_arm_attempts"])

    try:
        report, tape = do_preflight(pre)
        identity, base_pool, cand_pool = build_and_check_arms(pre, tape)
        report["arm_identity"] = identity
        report["status"] = "PASS"
    except Exception as exc:
        report = {"status": "BLOCKED",
                  "error": f"{type(exc).__name__}: {exc}"}
        EVIDENCE.mkdir(parents=True, exist_ok=True)
        (EVIDENCE / "preflight68.json").write_text(
            json.dumps(report, indent=1, ensure_ascii=False), encoding="utf-8")
        print("PREFLIGHT BLOCKED:", report["error"], flush=True)
        return 2

    if preflight_only:
        EVIDENCE.mkdir(parents=True, exist_ok=True)
        (EVIDENCE / "preflight68.json").write_text(
            json.dumps(report, indent=1, ensure_ascii=False), encoding="utf-8")
        print("PREFLIGHT-ONLY PASS; zero machine steps taken; runs68 not created.")
        print(f"evidence -> {EVIDENCE / 'preflight68.json'}")
        return 0

    # one-shot exclusive output directory; never overwrite prior output
    try:
        RUNS.mkdir(parents=True, exist_ok=False)
    except FileExistsError:
        print(f"BLOCKED: {RUNS} already exists; no overwrite, no rerun.", flush=True)
        return 3
    (RUNS / "preflight.json").write_text(
        json.dumps(report, indent=1, ensure_ascii=False), encoding="utf-8")

    base = run_arm("base_u1", base_pool, tape, "base", budget)
    seal = compare_to_sealed(base)
    (RUNS / "base_seal_comparison.json").write_text(
        json.dumps(seal, indent=1, ensure_ascii=False), encoding="utf-8")

    if not seal["all_match"] or base["status"] != "BUDGET_COMPLETE":
        manifest = {
            "comparison": "§68 RESULT-RELAY one natural comparison (A-authorized once)",
            "prereg": pre["id"], "status": "BLOCKED_BASE_SEAL_MISMATCH",
            "preflight": report, "base_seal_comparison": seal, "base": base,
            "note": "Native base digest did not equal the sealed §60 base_u1 "
                    "under identical serialization, or the base arm did not "
                    "complete the budget. Candidate arm NOT run. No rerun.",
        }
        (RUNS / "comparison_manifest.json").write_text(
            json.dumps(manifest, indent=1, ensure_ascii=False), encoding="utf-8")
        print("BLOCKED: base arm does not match sealed §60 baseline. "
              "Candidate arm not run. No rerun.", flush=True)
        return 4

    cand = run_arm("candidate_relay", cand_pool, tape, "candidate", budget)
    div = factual_state_divergence("base_u1", "candidate_relay")

    manifest = {
        "comparison": "§68 RESULT-RELAY one natural comparison (A-authorized once)",
        "prereg": pre["id"], "prereg_status": pre["status"],
        "audit_commit": pre.get("audit_commit"),
        "engineering_commit": pre.get("engineering_commit"),
        "status": ("COMPLETED" if base["status"] == "BUDGET_COMPLETE"
                   and cand["status"] == "BUDGET_COMPLETE" else "CANDIDATE_STOPPED"),
        "preflight": report,
        "base_seal_comparison": seal,
        "constants": {
            "seed": pre["shared"]["seed"], "budget_per_arm": budget,
            "capacity": pre["shared"]["capacity"], "ttl": pre["shared"]["ttl"],
            "input_law": "widened", "reference": False,
            "input_tape_sha256": pre["input"]["sha256"],
            "input_tape_chars": pre["input"]["chars"],
            "blank_program": "44 zero trits",
            "base": pre["arms"][0], "candidate": pre["arms"][1],
        },
        "base": base,
        "candidate": cand,
        "factual_state_divergence": div,
        "budget_used": {"base": base["attempts"], "candidate": cand["attempts"],
                        "total": base["attempts"] + cand["attempts"],
                        "cap": pre["budget"]["total_attempts"]},
        "observer": {"base": base["observer"], "candidate": cand["observer"],
                     "note": "actual phase-law output captured by delegation of "
                             "_update_states; native y/mask/delta derived from the "
                             "same pre-state; observed live paths only."},
        "note": "Factual sealed evidence only. C interprets the natural output; "
                "D independently audits; A decides. No stage9b/10 promotion, no "
                "causal claim from counts, no intervention, no rerun.",
    }
    (RUNS / "comparison_manifest.json").write_text(
        json.dumps(manifest, indent=1, ensure_ascii=False), encoding="utf-8")
    print("\nMANIFEST ->", RUNS / "comparison_manifest.json", flush=True)
    print(json.dumps({"status": manifest["status"],
                      "base": {k: base[k] for k in ("attempts", "n_births", "states_hash")},
                      "candidate": {k: cand[k] for k in ("attempts", "n_births", "states_hash")},
                      "factual_state_divergence": div,
                      "budget_used": manifest["budget_used"]},
                     ensure_ascii=False), flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
