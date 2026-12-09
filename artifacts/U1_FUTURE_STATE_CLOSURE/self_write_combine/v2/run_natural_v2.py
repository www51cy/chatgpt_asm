#!/usr/bin/env python3
"""§63 SELF-WRITE-COMBINE-V2 — candidate-bound natural comparison runner (NOT run this round).

This is the runner §63 HANDOFF asks Codex to SUBMIT (not execute): it reuses the
§60 constants, frozen raw material and frozen-base identity, and runs ONE candidate
arm of at most 68488 actual step attempts against the already-sealed §60 base
evidence (base is NOT rerun). Natural budget stays disabled until D issues an
exact READY_FOR_COMPARISON for this candidate+protocol; only then is a single
comparison permitted (0 base rerun, <=68488 candidate attempts, unchanged input,
no extension/search/intervention/restore/rerun).

Do NOT run this file in the §63 engineering round. It will only be invoked after
D admission. `python -m py_compile` is fine (zero machine step).

Two independent fresh instances would normally be base+candidate; here base is
reused from artifacts/.../register_relative_jump/runs/base_u1, so only the
candidate arm is executed:

  base      = frozen §60 base_u1 sealed evidence  (verified, not rerun)
  candidate = engineering.candidates.u1_self_write_combine_v2.SelfWriteCombinePoolV2
shared: seed 021200211200222202210201111101000121220222101102, blank44,
capacity=3, ttl=40000, input_law="widened", reference=False,
input_tape = frozen 68488-char shuffle51042 prefix (sha 12d8a9...).

Run from repository root (only after D admission):
  PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=mathematics:engineering/interfaces:bases/U1/G14J/source \
    python3 artifacts/U1_FUTURE_STATE_CLOSURE/self_write_combine/v2/run_natural_v2.py
"""
from __future__ import annotations
import gzip
import hashlib
import importlib.util
import json
import sys
import zipfile
from pathlib import Path

sys.dont_write_bytecode = True

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
for p in (ROOT, ROOT / "bases/U1/G14J/source", ROOT / "mathematics", ROOT / "engineering/interfaces"):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))

# ---- frozen comparison constants (identical to §60) ----
SEED = "021200211200222202210201111101000121220222101102"
BUDGET = 68488
CKPT_TICKS = (4096, 16384)
PREFIX = ROOT / "artifacts/U1_FUTURE_STATE_CLOSURE/register_relative_jump/input/u1_switch_shuffle51042_prefix68488.txt"
BASE_EVIDENCE = ROOT / "artifacts/U1_FUTURE_STATE_CLOSURE/register_relative_jump/runs/base_u1"
PROTOCOL = HERE / "natural_protocol.json"
RUNS = HERE / "runs"

# original package identity (Codex local) — same as §60
ZIP = Path("/tmp/asm_sync/ASM_RC16_M52B_selector_rule_joint_causality_complete_v1.zip")
FULL = Path("/tmp/asm_sync/x/ASM_RC16_M52B_selector_rule_joint_causality_complete_v1/tapes/u1_switch_shuffle51042.txt")
ZIP_SHA = "c449cd6273f0b3cb1228f4b357ac1b1088ab6934aac2ae5a205c5dee930062cc"
TAPE_SHA = "7dfbd435078cb49d5d9b30a99b7a28f5b0322c2dfa411eb06b12eb135569f021"
TAPE_CHARS = 100000
INPUT_SHA = "12d8a9194bc40351f4f2e504613622b84c18d55c6af76be77887d4de21b59b93"


def sha_bytes(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def sha_file(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def _load_verify_module():
    spec = importlib.util.spec_from_file_location("verify_g14j_e4i", ROOT / "tools" / "verify_g14j_e4i.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def preflight() -> dict:
    """Zero-step gate. Raises on any mismatch -> caller writes BLOCKED, no step taken."""
    r = {}
    pre = json.loads(PROTOCOL.read_text(encoding="utf-8"))

    # candidate / interface / matrix identity vs protocol pins
    src = pre["candidate"]
    for f, h in src["candidate_files_sha256"].items():
        if sha_file(ROOT / f) != h:
            raise RuntimeError(f"candidate file SHA drift: {f}")
    for f, h in src["interfaces_sha256"].items():
        if sha_file(ROOT / "engineering/interfaces" / f) != h:
            raise RuntimeError(f"interface SHA drift: {f}")
    if sha_file(ROOT / "mathematics" / "matrix_ops.py") != src["mathematics_matrix_ops_sha256"]:
        raise RuntimeError("matrix_ops SHA drift")
    r["candidate_interfaces_matrix"] = "MATCH protocol"

    # frozen comparison prefix
    pref_b = PREFIX.read_bytes()
    pref = pref_b.decode("utf-8")
    r["prefix_sha256"] = sha_bytes(pref_b)
    r["prefix_chars"] = len(pref)
    if r["prefix_sha256"] != INPUT_SHA or len(pref) != BUDGET:
        raise RuntimeError("comparison prefix SHA/length mismatch")

    # original package identity (only if present locally; §60 already bound it)
    if ZIP.exists():
        if sha_bytes(ZIP.read_bytes()) != ZIP_SHA:
            raise RuntimeError("original ZIP SHA mismatch")
        with zipfile.ZipFile(ZIP) as z:
            if sha_bytes(z.read("tapes/u1_switch_shuffle51042.txt")) != TAPE_SHA:
                raise RuntimeError("ZIP tape member SHA mismatch")
        r["original_zip"] = "MATCH"
    if FULL.exists():
        full = FULL.read_bytes().decode("utf-8")
        if sha_bytes(FULL.read_bytes()) != TAPE_SHA or len(full) != TAPE_CHARS or full[:BUDGET] != pref:
            raise RuntimeError("full tape identity/prefix mismatch")
        r["full_tape_prefix_eq"] = True

    # frozen 119 originals (pure SHA, no machine step)
    vr = _load_verify_module()
    vr.verify_base()
    r["frozen_base_119"] = "PASS"

    # reused §60 base evidence must exist and match the protocol binding (not rerun)
    base_json = json.loads((BASE_EVIDENCE / "base_u1.json").read_text(encoding="utf-8"))
    bind = pre["base_reuse"]
    if base_json["attempts"] != bind["attempts"]:
        raise RuntimeError("base attempts binding mismatch")
    if base_json["states_hash"] != bind["states_hash"]:
        raise RuntimeError("base states_hash binding mismatch")
    if base_json["events_hash"] != bind["events_hash"]:
        raise RuntimeError("base events_hash binding mismatch")
    if not (BASE_EVIDENCE / "base_u1_states.jsonl.gz").exists():
        raise RuntimeError("missing reused base per-tick states")
    r["base_reuse"] = "MATCH (not rerun)"
    return r


def ns(pool) -> list:
    return [[getattr(n, k) for k in n.__slots__] for _uid, n in sorted(pool.nodes.items())]


def run_candidate(pool) -> dict:
    from checkpoint import capture_checkpoint, write_checkpoint

    enc = lambda x: json.dumps(x, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    label = "candidate_swc_v2"
    outdir = RUNS / label
    outdir.mkdir(parents=True, exist_ok=True)
    (outdir / "ckpt").mkdir(exist_ok=True)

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
    init_len = {k: len(v) for k, v in vars(pool).items() if isinstance(v, list)}
    ckpt_ticks = set(CKPT_TICKS)

    states_sha = hashlib.sha256()
    attempts = 0
    last_t = None
    stop_reason = "budget_exhausted"
    live_node_ticks = 0
    with gzip.open(outdir / f"{label}_states.jsonl.gz", "wt", compresslevel=1) as f:
        try:
            for t in range(BUDGET):
                if sum(1 for n in pool.nodes.values() if n.live) == 0:
                    stop_reason = "no_live"
                    break
                pool.step(t)
                attempts += 1
                last_t = t
                line = enc([t, ns(pool)]) + "\n"
                f.write(line)
                states_sha.update(line.encode("utf-8"))
                live_node_ticks += sum(1 for n in pool.nodes.values() if n.live)
                if t in ckpt_ticks:
                    write_checkpoint(outdir / "ckpt" / f"cp_{t}.json", capture_checkpoint(pool, run_id=f"{label}@{t}"))
        except BaseException as exc:  # first exception -> stop, keep partial evidence
            stop_reason = f"exception:{type(exc).__name__}:{exc}"
            raise
        finally:
            logs = {k: v[init_len.get(k, 0):] for k, v in vars(pool).items() if isinstance(v, list)}
            with gzip.open(outdir / f"{label}_events.json.gz", "wt", compresslevel=1) as ef:
                ef.write(enc({"_stop_reason": stop_reason, **logs}))

    births = [list(e) for e in logs.get("events", [])
              if isinstance(e, (list, tuple)) and e and e[0] == "BIRTH"]
    summary = {
        "label": label, "entry": entry, "attempts": attempts,
        "last_completed_tick": last_t, "stop_reason": stop_reason,
        "input_cursor_end": pool._next_tick, "live_node_ticks": live_node_ticks,
        "states_hash": states_sha.hexdigest(),
        "events_hash": hashlib.sha256(enc(logs).encode("utf-8")).hexdigest(),
        "births": births, "n_births": len(births),
        "fetches": len(logs.get("trace", [])),
        "combine_writes": len(logs.get("combine_writes", [])),
        "ledger_sizes": {k: len(v) for k, v in logs.items()},
        "checkpoint_ticks": [t for t in ckpt_ticks if last_t is not None and t <= last_t],
        "terminal": ns(pool),
    }
    (outdir / f"{label}.json").write_text(enc(summary))
    return summary


def factual_paths(cand: dict) -> dict:
    """Factual state divergence between reused base arm and the candidate arm (no interpretation)."""
    def load_states(label, root):
        with gzip.open(root / f"{label}_states.jsonl.gz", "rt") as f:
            for line in f:
                yield json.loads(line)
    first_div = None
    diff_ticks = 0
    common = 0
    for (bt, bs), (ct, cs) in zip(load_states("base_u1", BASE_EVIDENCE),
                                  load_states(cand["label"], RUNS / cand["label"])):
        common += 1
        if bs != cs:
            diff_ticks += 1
            if first_div is None:
                first_div = bt
    return {"common_state_ticks": common, "first_state_divergence_tick": first_div,
            "state_diff_ticks": diff_ticks, "state_equal_ticks": common - diff_ticks}


def main() -> int:
    RUNS.mkdir(parents=True, exist_ok=True)
    try:
        pre = preflight(); pre["status"] = "PASS"
    except Exception as exc:  # BLOCKED: no machine step taken
        pre = {"status": "BLOCKED", "error": f"{type(exc).__name__}: {exc}"}
        (RUNS / "preflight.json").write_text(json.dumps(pre, indent=1, ensure_ascii=False))
        print("PREFLIGHT BLOCKED:", pre["error"], flush=True)
        return 2
    (RUNS / "preflight.json").write_text(json.dumps(pre, indent=1, ensure_ascii=False))

    from engineering.candidates.u1_self_write_combine_v2 import SelfWriteCombinePoolV2
    tape = PREFIX.read_text(encoding="utf-8")
    assert len(tape) == BUDGET
    kw = dict(capacity=3, ttl=40000, input_tape=tape, budget=BUDGET,
              input_law="widened", reference=False)
    cand_pool = SelfWriteCombinePoolV2(SEED, **kw)
    assert cand_pool._next_tick == 0

    cand = run_candidate(cand_pool)
    manifest = {
        "comparison": "§63 SELF-WRITE-COMBINE-V2 one candidate arm (base reused, not rerun)",
        "preflight": pre,
        "constants": {"seed": SEED, "budget": BUDGET, "capacity": 3, "ttl": 40000,
                      "input_law": "widened", "reference": False,
                      "input_tape_sha256": INPUT_SHA,
                      "candidate_profile": cand["entry"]["profile"]["profile"]},
        "base_reuse": {"label": "base_u1", "path": str(BASE_EVIDENCE.relative_to(ROOT)),
                       "rerun": False,
                       "states_hash": json.loads((BASE_EVIDENCE / "base_u1.json").read_text())["states_hash"]},
        "candidate": cand,
        "factual_paths": factual_paths(cand),
        "budget_used": {"candidate": cand["attempts"], "base_rerun": 0,
                        "total_new": cand["attempts"], "cap": BUDGET},
        "note": "Raw sealed evidence + factual counts only. combine_writes is candidate-only "
                "observation (never read back by dynamics). Functional interpretation "
                "(old role retained? new role formed? joint consumption?) is C's step; "
                "provenance/copy_checks cover the program region only.",
    }
    (RUNS / "comparison_manifest_v2.json").write_text(json.dumps(manifest, indent=1, ensure_ascii=False))
    print("\nMANIFEST ->", RUNS / "comparison_manifest_v2.json", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
